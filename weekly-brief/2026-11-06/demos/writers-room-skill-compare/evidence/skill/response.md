```python
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "agent-framework-foundry",
#   "agent-framework-orchestrations",
#   "azure-identity",
# ]
# ///

import asyncio
import json
import os
import re
import sys

from agent_framework import Agent, AgentResponseUpdate
from agent_framework.foundry import FoundryChatClient
from agent_framework.orchestrations import SequentialBuilder
from azure.identity import AzureCliCredential


TOPIC = "Why lighthouses still matter in the age of GPS"
PARTICIPANTS = ("Researcher", "Writer", "Editor")


def parse_facts(text: str) -> list[str]:
    facts: list[str] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        match = re.fullmatch(r"([1-3])[.)]\s+(.+)", line)
        if match is None or int(match.group(1)) != len(facts) + 1:
            raise ValueError("Researcher must return exactly three numbered facts.")
        facts.append(match.group(2).strip())

    if len(facts) != 3:
        raise ValueError("Researcher must return exactly three numbered facts.")
    return facts


def require_word_limit(text: str, limit: int, name: str) -> str:
    text = text.strip()
    if not text:
        raise ValueError(f"{name} returned empty text.")
    if len(text.split()) > limit:
        raise ValueError(f"{name} exceeded the {limit}-word limit.")
    return text


async def run_room() -> None:
    endpoint = os.environ.get("FOUNDRY_PROJECT_ENDPOINT")
    model = os.environ.get("FOUNDRY_MODEL")
    if not endpoint:
        raise ValueError("FOUNDRY_PROJECT_ENDPOINT is required.")
    if not model:
        raise ValueError("FOUNDRY_MODEL is required.")

    credential = AzureCliCredential()
    try:
        async with FoundryChatClient(
            project_endpoint=endpoint,
            model=model,
            credential=credential,
        ) as client:
            researcher = Agent(
                client=client,
                name="Researcher",
                instructions=(
                    "Research the user's topic using your knowledge. Return exactly "
                    "three short, accurate facts relevant to the topic, each on its "
                    "own line and numbered 1., 2., and 3. Do not add a heading or "
                    "any other text."
                ),
            )
            writer = Agent(
                client=client,
                name="Writer",
                instructions=(
                    "Write a clear, engaging draft about the user's topic using the "
                    "Researcher's three facts. Return only the draft, with at most "
                    "120 words."
                ),
            )
            editor = Agent(
                client=client,
                name="Editor",
                instructions=(
                    "Tighten the Writer's draft while preserving its key ideas and "
                    "the facts. Return only the final piece, with at most 100 words."
                ),
            )

            workflow = SequentialBuilder(
                participants=[researcher, writer, editor],
                intermediate_output_from=[researcher, writer],
            ).build()

            chunks: dict[str, list[str]] = {name: [] for name in PARTICIPANTS}
            async for event in workflow.run(TOPIC, stream=True):
                if event.type not in ("intermediate", "output"):
                    continue
                if not isinstance(event.data, AgentResponseUpdate):
                    continue
                author = event.data.author_name
                if author in chunks and event.data.text:
                    chunks[author].append(event.data.text)

        credential.close()
    except Exception:
        credential.close()
        raise

    facts = parse_facts("".join(chunks["Researcher"]))
    draft = require_word_limit("".join(chunks["Writer"]), 120, "Writer")
    final = require_word_limit("".join(chunks["Editor"]), 100, "Editor")

    result = {
        "participants": list(PARTICIPANTS),
        "facts": facts,
        "draft": draft,
        "final": final,
    }
    print("WRITERS_ROOM_RESULT=" + json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    try:
        asyncio.run(run_room())
    except Exception as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1) from None
```

- Run with `uv run writers_room.py` after signing in with `az login`.
- Set `FOUNDRY_PROJECT_ENDPOINT` and `FOUNDRY_MODEL` in the environment.