# Build a Startup Research Agent with the Claude Agent SDK

A CLI tool that takes a startup idea and produces an investor-ready research brief by spawning **4 parallel AI sub-agents** — each one independently searching the web for market size, competitors, customer pain points, and technical landscape.

~190 lines of Python. One file. No framework. No infrastructure.

**[See example output →](./example_output.md)**

---

## Quick Start

```bash
git clone git@github.com:itsajchan/claude-research-agent-for-startups.git
cd claude-research-agent-for-startups

python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export ANTHROPIC_API_KEY=sk-ant-...

python research_agent.py "AI-powered customer support for e-commerce"
```

Sub-agents spawn, web searches execute, and a research brief appears in `research_output.md` — typically in under 3 minutes.

---

## How It Works

The Claude Agent SDK's core is `query()` — one function that runs Claude's entire agent loop. Claude reads your prompt, decides which tools to call, executes them, reads results, and repeats until done.

```python
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, ResultMessage
from claude_agent_sdk.types import TextBlock, ToolUseBlock

async for message in query(
    prompt=prompt,
    options=ClaudeAgentOptions(
        model="claude-sonnet-4-6",
        allowed_tools=["WebSearch", "WebFetch", "Agent", "Read", "Write"],
        permission_mode="bypassPermissions",
        max_turns=30,
        max_budget_usd=20.00,
    ),
):
    if isinstance(message, AssistantMessage):
        for block in message.content:
            if isinstance(block, TextBlock):
                print(block.text)
            elif isinstance(block, ToolUseBlock):
                print(f"  -> {block.name}...")
    elif isinstance(message, ResultMessage):
        print(f"Cost: ${message.total_cost_usd:.4f} | Turns: {message.num_turns}")
```

The parallel magic happens in the prompt — you tell Claude to spawn 4 sub-agents, each focused on one research area, and it fires them all in a single message. No orchestration code needed. The `Agent` tool is built into the SDK.

The full script is in **[research_agent.py](./research_agent.py)** — heavily commented, ready to modify.

---

## Why the Claude Agent SDK?

- **Built-in tool execution.** Web search, file ops, bash, code editing — out of the box. No tool loop to implement.
- **Parallel sub-agents.** The `Agent` tool spawns independent Claude instances that work concurrently. No orchestration framework needed.
- **Hard cost limits.** `max_budget_usd` caps spend across all turns and sub-agents. Essential when you're pre-revenue.
- **One function, one loop.** `query()` → async generator. No classes, no callbacks, no state machines.

---

## What to Build Next

The same pattern works for anything that involves gathering info, processing in parallel, and synthesizing the result: customer feedback triage, competitive monitoring, code review, sales research, investor update drafting.

---

## Resources

- **[Claude Agent SDK Docs](https://platform.claude.com/docs/en/agent-sdk/overview)**
- **[Python SDK repo](https://github.com/anthropics/claude-agent-sdk-python)**
- **[Example agents](https://github.com/anthropics/claude-agent-sdk-demos)**
- **[Building Agents with the Claude Agent SDK](https://www.anthropic.com/engineering/building-agents-with-the-claude-agent-sdk)** — Anthropic engineering blog
- **[Boris Cherny's Workflow Tips](https://x.com/bcherny/status/2007179832300581177)**
- **[Thariq Shihipar's Agent SDK Workshop](https://x.com/trq212/status/2008229496244081070)**
