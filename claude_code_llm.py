"""Use your local Claude Code login as the LLM behind a NOOA agent.

NOOA talks to models through a `UnifiedLLM` client. This one doesn't call an
API with a key: each request runs `claude -p` (Claude Code's headless mode),
so it uses whatever account the `claude` CLI is signed in to.

How a request is translated:
  - The chat history NOOA built is written out as a plain-text transcript.
  - Claude Code's own tools are turned off (`--tools ""`) and no settings,
    hooks or MCP servers are loaded, so Claude just answers.
  - `--json-schema` forces the reply into a shape NOOA understands:
      * PredictStrategy asks for a typed result -> the method's return schema
      * CodeAct offers tools (execute_python, return_result) -> a list of
        tool calls with their arguments
  - The JSON is turned back into an `LLMResponse` for NOOA.

Limits: slower than a direct API (one CLI process per LLM turn), no streaming,
images/media are not forwarded, and token counts are approximate.
This is plumbing for learning. Read agent.py first.
"""

from __future__ import annotations

import asyncio
import json
import os
import shutil
import subprocess
import tempfile
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, ValidationError

from nooa.llm_types import LLMResponse, LLMUsage, ToolCall
from nooa.unifiedllm.cache_policy import apply_cache_policy
from nooa.unifiedllm.replay_state import prepare_chat_messages
from nooa.unifiedllm.unifiedllm import Tool, UnifiedLLM

ADAPTER_RULES = """

---
You are being called as a plain model through an adapter. You have no tools of
your own. Your reply is captured as JSON matching the required schema."""

TOOL_RULES = """
To act, put one or more entries in "tool_calls"; each has "name" (one of the
tools listed below) and "arguments" (an object matching that tool's parameter
schema). Use "content" for any short message. Available tools:
"""


def _text_of(content: Any) -> str:
    """Flatten a chat message's content (string or list of parts) to text."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        out = []
        for part in content:
            if isinstance(part, dict):
                if part.get("type") == "text" or "text" in part:
                    out.append(str(part.get("text", "")))
                else:
                    out.append(f"[{part.get('type', 'attachment')} omitted]")
            else:
                out.append(str(part))
        return "\n".join(out)
    return str(content)


def _render(messages: list[dict[str, Any]]) -> tuple[str, str]:
    """Split chat messages into (system prompt, transcript)."""
    system: list[str] = []
    lines: list[str] = []
    for m in messages:
        role = m.get("role")
        text = _text_of(m.get("content"))
        if role in ("system", "developer"):
            system.append(text)
        elif role == "user":
            lines.append(f"<user>\n{text}\n</user>")
        elif role == "assistant":
            calls = m.get("tool_calls") or []
            body = text
            for c in calls:
                fn = c.get("function", c)
                body += f"\n[called tool {fn.get('name')} (id {c.get('id')}) with {fn.get('arguments')}]"
            lines.append(f"<assistant>\n{body.strip()}\n</assistant>")
        elif role == "tool":
            lines.append(f"<tool_result id=\"{m.get('tool_call_id')}\">\n{text}\n</tool_result>")
    return "\n\n".join(system), "\n\n".join(lines)


class ClaudeCodeLLM(UnifiedLLM):
    """A NOOA LLM client backed by the local `claude` CLI."""

    def __init__(self, model: str = "sonnet", *, timeout: float = 600, effort: str | None = None):
        super().__init__(model=f"claude-code/{model}", context_window=200_000)
        exe = shutil.which("claude")
        if exe is None:
            raise RuntimeError("The `claude` CLI was not found on PATH. Install Claude Code and sign in.")
        self._exe = exe
        self._cli_model = model
        self._timeout = timeout
        self._effort = effort

    # NOOA uses these for budgeting the context; a rough estimate is fine here.
    @property
    def context_window(self) -> int | None:
        return 200_000

    def count_tokens(self, text: str) -> int:
        return len(text) // 4 + 1

    # --- request building -------------------------------------------------

    def _build(self, messages, tools, output_model, kwargs) -> tuple[list[str], str, str]:
        call_config = self._prepare_call_config(kwargs)
        chat, _, _ = apply_cache_policy(
            prepare_chat_messages(self._prepare_media_messages(messages, call_config), None),
            None,
            responses=False,
        )
        system, transcript = _render(chat)
        system += ADAPTER_RULES

        if output_model is not None:
            schema = output_model.model_json_schema()
            instruction = "Reply with the final answer as a JSON object matching the schema."
        elif tools:
            names = [t.name for t in tools]
            schema = {
                "type": "object",
                "properties": {
                    "content": {"type": "string"},
                    "tool_calls": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string", "enum": names},
                                "arguments": {"type": "object"},
                            },
                            "required": ["name", "arguments"],
                        },
                    },
                },
                "required": ["content", "tool_calls"],
            }
            system += TOOL_RULES + "\n".join(
                f"- {t.name}: {t.description}\n  parameters: {json.dumps(t.get_parameter_schema())}"
                for t in tools
            )
            instruction = "Continue as the assistant: reply with content and any tool calls."
        else:
            schema = {"type": "object", "properties": {"content": {"type": "string"}}, "required": ["content"]}
            instruction = "Continue as the assistant: put your reply in content."

        prompt = f"{transcript}\n\n{instruction}"
        fd, sys_path = tempfile.mkstemp(suffix=".txt", prefix="nooa-claude-sys-")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(system)
        args = [
            self._exe, "-p",
            "--output-format", "json",
            "--json-schema", json.dumps(schema),
            "--system-prompt-file", sys_path,
            "--tools", "",
            "--strict-mcp-config",
            "--setting-sources", "",
            "--no-session-persistence",
            "--model", self._cli_model,
        ]
        if self._effort:
            args += ["--effort", self._effort]
        return args, prompt, sys_path

    # --- response parsing -------------------------------------------------

    def _parse(self, stdout: str, tools, output_model) -> LLMResponse:
        try:
            data = json.loads(stdout)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"claude CLI returned non-JSON output: {stdout[:500]}") from exc
        if data.get("is_error"):
            raise RuntimeError(f"claude CLI error: {data.get('result') or data}")

        obj = data.get("structured_output")
        if obj is None:
            try:
                obj = json.loads(data.get("result") or "{}")
            except json.JSONDecodeError:
                obj = {"content": data.get("result", "")}

        u = data.get("usage") or {}
        usage = LLMUsage(
            input_tokens=int(u.get("input_tokens", 0)) + int(u.get("cache_read_input_tokens", 0))
            + int(u.get("cache_creation_input_tokens", 0)),
            output_tokens=int(u.get("output_tokens", 0)),
            cached_input_tokens=int(u.get("cache_read_input_tokens", 0)),
            total_tokens=int(u.get("input_tokens", 0)) + int(u.get("output_tokens", 0)),
        )

        if output_model is not None:
            parsed: BaseModel | None
            try:
                parsed = output_model.model_validate(obj)
            except ValidationError:
                parsed = None  # NOOA validates `content` and sends feedback for a retry
            return LLMResponse(raw_response=data, content=json.dumps(obj), tool_calls=[],
                               finish_reason="stop", reasoning=None, usage=usage, parsed=parsed)

        calls = [
            ToolCall(id=f"call_{uuid4().hex[:12]}", name=c["name"], arguments=json.dumps(c.get("arguments", {})))
            for c in (obj.get("tool_calls") or [])
            if tools and isinstance(c, dict) and "name" in c
        ]
        return LLMResponse(raw_response=data, content=obj.get("content", ""), tool_calls=calls,
                           finish_reason="tool_calls" if calls else "stop", reasoning=None, usage=usage)

    # --- the two methods NOOA requires --------------------------------------

    async def _acall_once(self, messages, tools: list[Tool] | None = None,
                          output_model: type[BaseModel] | None = None, **kwargs: Any) -> LLMResponse:
        args, prompt, sys_path = self._build(messages, tools, output_model, kwargs)
        try:
            proc = await asyncio.create_subprocess_exec(
                *args, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            out, err = await asyncio.wait_for(proc.communicate(prompt.encode("utf-8")), self._timeout)
        finally:
            os.unlink(sys_path)
        if proc.returncode != 0 and not out:
            raise RuntimeError(f"claude CLI failed ({proc.returncode}): {err.decode('utf-8', 'replace')[:500]}")
        return self._parse(out.decode("utf-8", "replace"), tools, output_model)

    def _call_once(self, messages, tools: list[Tool] | None = None,
                   output_model: type[BaseModel] | None = None, **kwargs: Any) -> LLMResponse:
        args, prompt, sys_path = self._build(messages, tools, output_model, kwargs)
        try:
            proc = subprocess.run(args, input=prompt.encode("utf-8"), capture_output=True, timeout=self._timeout)
        finally:
            os.unlink(sys_path)
        if proc.returncode != 0 and not proc.stdout:
            raise RuntimeError(f"claude CLI failed ({proc.returncode}): {proc.stderr.decode('utf-8', 'replace')[:500]}")
        return self._parse(proc.stdout.decode("utf-8", "replace"), tools, output_model)
