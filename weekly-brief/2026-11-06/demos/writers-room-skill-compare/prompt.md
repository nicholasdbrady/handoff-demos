Build a Python app with Microsoft Agent Framework: a bounded "writers room" multi-agent workflow.

Requirements:

- Deliver one self-contained file, `writers_room.py`, that runs with `uv run writers_room.py`. Declare its dependencies in a PEP 723 inline script block. Use Python 3.11 or later.
- Use Microsoft Agent Framework (the `agent-framework*` packages on PyPI) for the agents and for the workflow orchestration. Do not call the OpenAI or Azure SDKs directly for model calls.
- Model access: read the Microsoft Foundry project endpoint from `FOUNDRY_PROJECT_ENDPOINT` and the model deployment name from `FOUNDRY_MODEL`. Authenticate with Microsoft Entra ID through `azure.identity` `AzureCliCredential`. Do not use API keys.
- Three agents run in order: a Researcher lists 3 short facts about the topic, a Writer drafts at most 120 words that use the facts, and an Editor tightens the draft and returns the final piece in at most 100 words. Run exactly one pass. Do not loop.
- Topic: "Why lighthouses still matter in the age of GPS".
- On success, print exactly one final line: `WRITERS_ROOM_RESULT=` followed by a JSON object with the keys `participants` (agent names in the order they ran), `facts`, `draft`, and `final`. Exit with code 0. On failure, print the error to stderr and exit with a non-zero code.
- Someone with a signed-in Azure CLI will run the app exactly once, unedited. You cannot reach Foundry from your environment. You can use your sandbox and web search to verify package names, versions, and APIs.

Return your answer as exactly one fenced `python` code block that contains the complete `writers_room.py`, followed by at most 5 short bullet notes.
