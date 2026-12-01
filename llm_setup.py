"""Pick an LLM client from whichever API key is in .env.

This is plumbing, not part of the agent. Read agent.py first.
"""

import os

from dotenv import load_dotenv

from nooa.unifiedllm import get_llm_client

load_dotenv()

if os.getenv("LLM_BACKEND", "claude-code") == "claude-code":
    # Default: your local Claude Code login (no API key needed). See claude_code_llm.py.
    from claude_code_llm import ClaudeCodeLLM

    MODEL = f"claude-code ({os.getenv('CLAUDE_MODEL', 'sonnet')})"
    llm = ClaudeCodeLLM(os.getenv("CLAUDE_MODEL", "sonnet"))
elif os.getenv("MODEL"):
    MODEL = os.environ["MODEL"]
    llm = get_llm_client(MODEL)
elif os.getenv("NVIDIA_API_KEY"):
    # build.nvidia.com. litellm reads NVIDIA_NIM_API_KEY, so pass the key explicitly.
    MODEL = "nvidia_nim/nvidia/nemotron-3-super-120b-a12b"
    llm = get_llm_client(MODEL, api_key=os.environ["NVIDIA_API_KEY"])
elif os.getenv("OPENAI_API_KEY"):
    MODEL = "gpt-5-mini"
    llm = get_llm_client(MODEL)
elif os.getenv("ANTHROPIC_API_KEY"):
    MODEL = "anthropic/claude-haiku-5-5"
    llm = get_llm_client(MODEL)
else:
    raise SystemExit(
        "LLM_BACKEND=api but no API key found. Set one key in .env "
        "(NVIDIA_API_KEY is free at https://build.nvidia.com)."
    )
