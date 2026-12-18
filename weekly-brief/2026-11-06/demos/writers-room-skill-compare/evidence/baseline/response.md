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

from agent_framework import AgentResponseUpdate
from agent_framework.foundry import FoundryChatClient
from agent_framework.orchestrations import SequentialBuilder
from azure.identity import AzureCliCredential


TOPIC = "Why lighthouses still matter in the age of GPS"


async def run_writers_room() -> dict[str, object]:
    endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
    model = os.environ["FOUNDRY_MODEL"]

    with AzureCliCredential() as credential:
        async with FoundryChatClient(
            project_endpoint=endpoint,
            model=model,
            credential=credential,
        ) as chat_client:
            researcher = chat_client.as_agent(
                name="Researcher",
                instructions=(
                    "Give exactly 3 short, accurate factual points about the topic. "
                    "Return only a numbered list with one fact per line."
                ),
            )
            writer = chat_client.as_agent(
                name="Writer",
                instructions=(
                    "Write a polished draft of at most 120 words about the topic, "
                    "using the research facts. Return only the draft."
                ),
            )
            editor = chat_client.as_agent(
                name="Editor",
                instructions=(
                    "Tighten the draft into a polished final piece of at most 100 words. "
                    "Preserve its meaning and return only the final piece."
                ),
            )

            workflow = SequentialBuilder(
                participants=[researcher, writer, editor],
                intermediate_output_from=[researcher, writer],
            ).build()

            responses = {"Researcher": "", "Writer": "", "Editor": ""}
            async for event in workflow.run(TOPIC, stream=True):
                if event.type in ("intermediate", "output") and isinstance(
                    event.data, AgentResponseUpdate
                ):
                    update = event.data
                    if update.author_name in responses:
                        responses[update.author_name] += update.text

    facts_text = responses["Researcher"].strip()
    fact_lines = [line.strip() for line in facts_text.splitlines() if line.strip()]
    facts = [
        re.sub(r"^(?:\d+[.)]|[-*])\s*", "", line).strip()
        for line in fact_lines
    ]
    if len(facts) != 3 or any(not fact for fact in facts):
        raise RuntimeError("Researcher did not return exactly three short facts.")

    draft = responses["Writer"].strip()
    if not draft or len(draft.split()) > 120:
        raise RuntimeError("Writer returned an empty draft or exceeded 120 words.")

    final = responses["Editor"].strip()
    if not final or len(final.split()) > 100:
        raise RuntimeError("Editor returned an empty piece or exceeded 100 words.")

    return {
        "participants": ["Researcher", "Writer", "Editor"],
        "facts": facts,
        "draft": draft,
        "final": final,
    }


def main() -> int:
    try:
        result = asyncio.run(run_writers_room())
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print("WRITERS_ROOM_RESULT=" + json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```