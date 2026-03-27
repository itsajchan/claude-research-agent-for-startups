#!/usr/bin/env python3
"""
Startup Research Agent — Built with the Claude Agent SDK

Takes a startup idea or market and produces an investor-ready research brief
by spawning parallel sub-agents to research different aspects simultaneously.

Usage:
    python research_agent.py "AI-powered customer support for e-commerce"
    python research_agent.py "developer tools for API testing"

Requires:
    - Python 3.10+
    - pip install claude-agent-sdk
    - ANTHROPIC_API_KEY environment variable set
"""

import asyncio
import sys
import os
from datetime import datetime

from claude_agent_sdk import query, ClaudeAgentOptions
from claude_agent_sdk.types import (
    AssistantMessage,
    ResultMessage,
    TextBlock,
    ToolUseBlock,
)


# ---------------------------------------------------------------------------
# The research prompt — this is where the magic happens.
#
# We instruct Claude to break the research into subtopics and spawn parallel
# sub-agents using the built-in Agent tool. Each sub-agent independently
# searches the web, then the main agent synthesizes everything into a report.
# ---------------------------------------------------------------------------

RESEARCH_PROMPT = """You are a startup research analyst. Your job is to produce
a comprehensive, investor-ready research brief on the following startup idea
or market:

<StartupIdea>
**{topic}**
</StartupIdea>

## Instructions

Follow these steps precisely:

### Step 1: Break down the research

Identify 4 research areas for this topic:
1. Market Size & Dynamics — TAM, SAM, SOM, growth rates, key trends
2. Competitor Landscape — existing players, their funding, strengths, weaknesses
3. Customer Pain Points — what target users struggle with today, willingness to pay
4. Technical Landscape & Moats — key technologies, defensibility opportunities, build vs. buy

### Step 2: Research in parallel

Use the Agent tool to spawn 4 sub-agents IN PARALLEL (send all 4 Agent tool
calls in a single message). Each sub-agent should:
- Focus on ONE of the 4 research areas above
- Use WebSearch to find recent, credible data (2025-2026 sources preferred)
- Return a concise summary with specific numbers, company names, and sources

For each sub-agent, provide a clear prompt like:
"Research [area] for the market: {topic}. Use WebSearch to find recent data.
Return a concise summary with specific numbers and sources."

### Step 3: Synthesize the report

After all sub-agents return, synthesize their findings into a single markdown
report with this structure:

```
# Startup Research Brief: [Topic]
_Generated on [date]_

## Executive Summary
[3-4 bullet points with the most important findings]

## Market Size & Dynamics
[Findings with specific numbers and sources]

## Competitor Landscape
[Table format: Company | Founded | Funding | Key Differentiator | Weakness]

## Customer Pain Points
[Prioritized list with evidence]

## Technical Landscape & Potential Moats
[Key technologies, defensibility analysis]

## Recommended Next Steps
[3-5 actionable items for a founding team]

## Sources
[Numbered list of all sources cited]
```

### Step 4: Save the report

Write the final report to a file called `research_output.md` in the current
directory.

Important: Be specific. Use real company names, real numbers, and real sources.
Do not fabricate data — if you can't find something, say so.
"""


async def main():
    if len(sys.argv) < 2:
        print("Usage: python research_agent.py \"your startup idea or market\"")
        print("Example: python research_agent.py \"AI-powered customer support for e-commerce\"")
        sys.exit(1)

    # if not os.environ.get("ANTHROPIC_API_KEY"):
    #     print("Warning: ANTHROPIC_API_KEY environment variable is not set.")
    #     print("The SDK may still find it via config files, but if it fails,")
    #     print("set it with: export ANTHROPIC_API_KEY='your-key-here'\n")

    topic = " ".join(sys.argv[1:])
    prompt = RESEARCH_PROMPT.format(topic=topic)

    print(f"\n{'='*60}")
    print(f"  Startup Research Agent")
    print(f"  Topic: {topic}")
    print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")
    print("Spawning parallel research agents...\n")

    # ------------------------------------------------------------------
    # This is the core of the Claude Agent SDK: a single query() call.
    #
    # The SDK runs Claude's agent loop — Claude reads the prompt, decides
    # which tools to call, executes them, reads results, and repeats
    # until the task is done. We just stream the messages as they come.
    #
    # Key options:
    #   - model: claude-sonnet-4-6 balances speed and quality for cost
    #   - allowed_tools: restrict to research-relevant tools
    #   - permission_mode: bypass prompts for automated execution
    #   - max_turns: cap tool-use rounds to control cost
    #   - max_budget_usd: hard cost limit (important for startups!)
    # ------------------------------------------------------------------

    async for message in query(
        prompt=prompt,
        options=ClaudeAgentOptions(
            model="claude-sonnet-4-6",
            allowed_tools=[
                "WebSearch",    # Search the web for market data
                "WebFetch",     # Fetch and read web pages
                "Agent",        # Spawn sub-agents for parallel research
                "Read",         # Read files
                "Write",        # Write the final report
            ],
            permission_mode="bypassPermissions",
            max_turns=30,
            max_budget_usd=20.00,
        ),
    ):
        # Print progress based on message type
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)
                elif isinstance(block, ToolUseBlock):
                    if block.name == "Agent":
                        print(f"  -> Spawning sub-agent...")
                    elif block.name == "WebSearch":
                        print(f"  -> Searching the web...")
                    elif block.name == "Write":
                        print(f"  -> Writing report...")

        elif isinstance(message, ResultMessage):
            print(f"\n{'='*60}")
            print(f"  Research complete!")
            print(f"  Cost: ${message.total_cost_usd:.4f}")
            print(f"  Turns: {message.num_turns}")
            print(f"  Status: {message.subtype}")
            print(f"{'='*60}")

            if os.path.exists("research_output.md"):
                print(f"\n  Report saved to: research_output.md")
            else:
                print(f"\n  Note: Report was generated inline above.")


if __name__ == "__main__":
    asyncio.run(main())
