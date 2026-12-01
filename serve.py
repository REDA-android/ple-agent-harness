"""PLE Competition Kit / Harbor HTTP server entrypoint using taskbridge."""

import asyncio
import os
from pathlib import Path

import openai
import taskbridge

from harness.context import ContextManager
from harness.router import route_task

MODEL = os.environ.get("MODEL_NAME", "google-cloud/gemini-3.1-pro-preview")
MAX_OUTPUT_TOKENS = int(os.environ.get("MAX_OUTPUT_TOKENS", "32000"))

SYSTEM_TEMPLATE = """You are a licensed {discipline} engineering agent working in a Linux container with no internet access.
Your tools act inside it, and bash starts in {workdir}.
Read the task and the files it points to before you start.
Compute with Python code, not by hand.
Write each deliverable exactly where and in the format the task asks, then verify it again before finishing.
When you are done, reply without calling a tool with a concise summary of each deliverable, its path, and key results."""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "bash",
            "description": "Run a bash command in the task container.",
            "parameters": {
                "type": "object",
                "properties": {"cmd": {"type": "string"}},
                "required": ["cmd"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read",
            "description": "Read a file in the task container.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write",
            "description": "Write content to a file in the task container.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                },
                "required": ["path", "content"],
            },
        },
    },
]


async def run_task(task: taskbridge.Task) -> str:
    """Handle a single PLE task via taskbridge."""
    profile = route_task(task.prompt, Path(task.workdir))
    ctx = ContextManager()
    ctx.pin_fact(f"Discipline: {profile.discipline.value}")

    client = openai.AsyncOpenAI(max_retries=5, timeout=1800)
    messages = [
        {
            "role": "system",
            "content": SYSTEM_TEMPLATE.format(
                discipline=profile.discipline.value,
                workdir=task.workdir,
            ),
        },
        {"role": "user", "content": task.prompt},
    ]

    for _ in range(60):
        messages = ctx.compact(messages)
        resp = await client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            max_tokens=MAX_OUTPUT_TOKENS,
        )
        msg = resp.choices[0].message
        if not msg.tool_calls:
            return msg.content or ""

        messages.append(msg.model_dump(exclude_none=True))
        for tc in msg.tool_calls:
            args = tc.function.arguments
            out = await task.call_tool(tc.function.name, args)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": str(out)[:20000],
                }
            )

    return "Max steps reached."


if __name__ == "__main__":
    asyncio.run(taskbridge.serve(run_task))
