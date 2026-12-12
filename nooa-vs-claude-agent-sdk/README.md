# nooa vs. Claude Agent SDK: the same agent, built twice

One small expense-review agent, written twice with the same design, so you can
put the two files side by side and see what each framework does for you.

| File | Framework |
|---|---|
| [`nooa_agent.py`](nooa_agent.py) | [nooa](https://github.com/NVIDIA-NeMo/labs-OO-Agents) (object-oriented agents) |
| [`claude_sdk_agent.py`](claude_sdk_agent.py) | [Claude Agent SDK](https://pypi.org/project/claude-agent-sdk/) |
| [`shared.py`](shared.py) | Sample data, shared types and printing (used by both) |

## What the agent does

1. **Categorize** each expense (LLM, one shot, typed answer).
2. **Compute** totals per category and which ones are over budget (plain Python).
3. **Write advice** for the over-budget categories (LLM, using tools to look at the expenses).

Python decides the order of the steps and does all the math. The LLM only
categorizes and writes advice, so the numbers in the report are always exact.

## Run it

You need [uv](https://docs.astral.sh/uv/) and an [Anthropic API key](https://console.anthropic.com/).

```bash
git clone https://github.com/boriswaguia/my-first-nooa-agent.git
cd my-first-nooa-agent/nooa-vs-claude-agent-sdk
cp .env.example .env        # then put your ANTHROPIC_API_KEY in .env
uv sync

uv run python nooa_agent.py
uv run python claude_sdk_agent.py
```

Both use the same model (`MODEL` in `.env`, default `claude-sonnet-5-5`).
nooa supports Linux, macOS and WSL 2. On native Windows, set
`NOOA_SKIP_PLATFORM_CHECK=1` in `.env` (both examples here work on native Windows).

Both should print the same numbers (1330.55 total; transport, software and
dining over budget). The categories' wording and the advice will vary between runs.

## Compare

Open the two files side by side (in VS Code: right-click one → *Select for
Compare*, right-click the other → *Compare with Selected*).

| | nooa | Claude Agent SDK |
|---|---|---|
| Lines of code* | **76** | **118** |
| An LLM step is... | a method whose body is `...` | a `query()` call you configure |
| The prompt | the method's docstring | a string you build |
| Inputs to the LLM | method arguments, shown automatically | pasted into the prompt by hand |
| Typed output | the return type; nooa validates it and retries | a JSON schema you pass; you validate (no retry) |
| Tools | public methods on the agent, automatically | `@tool` functions on an in-process MCP server, allowed by name |
| Tool results | plain Python values | MCP content blocks (JSON text) |
| How tools are used | CodeAct: the LLM writes Python that calls methods | tool calls, one round trip each |
| One-shot vs. iterative | `@strategy(PredictStrategy())` vs. default CodeAct | `tools=[]` vs. adding the MCP server |
| What's hidden from the LLM | `_private` names, `@hidden`, `with hidden:` | anything not exposed as a tool |

\* Not counting blank lines, comments or the file's header docstring. Docstrings that are prompts *are* counted.

## The trade-off, as I see it

**nooa** is shorter and easier to read. Less glue code means fewer places for
bugs, and since Python orchestrates every step, the workflow is predictable.
The price is abstraction: prompts, argument rendering, validation and retries
happen inside the framework, so you can feel you've handed over some control.
(nooa's trace viewer, `nooa start-dev`, is how you get that visibility back.)

**The Claude Agent SDK** shows you all the wiring: every prompt, schema and tool
permission is right there in your code. That is more code to write and
maintain, but nothing is hidden. It also comes with Claude Code's built-in tools
(files, shell, web), permissions, hooks and sessions when you need them.

Also worth knowing: nooa's CodeAct runs the Python the LLM writes inside your
process, so what's visible to the LLM matters. The SDK only lets Claude call the
tools you allow.
