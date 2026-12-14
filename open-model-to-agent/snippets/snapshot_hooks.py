# azure-ai-agentserver-responses==2.4.0, as pinned in foundry-samples #1226
import asyncio
import os

from azure.ai.agentserver.core import AgentSessionContext
from azure.ai.agentserver.responses import (
    CreateResponse,
    ResponseContext,
    ResponsesAgentServerHost,
    TextResponse,
)
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

clients: list = []


def open_clients() -> None:
    credential = DefaultAzureCredential()
    endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
    project = AIProjectClient(endpoint, credential)
    clients[:] = [credential, project, project.get_openai_client()]
    tag = f"{id(project):x}"[-4:]
    print(f"open_clients: {len(clients)} new (project {tag})", flush=True)


def close_clients() -> None:
    for client in reversed(clients):
        client.close()
    print(f"close_clients: closed {len(clients)}", flush=True)
    clients.clear()


app = ResponsesAgentServerHost()


@app.response_handler
async def handler(
    request: CreateResponse, context: ResponseContext, _: asyncio.Event
):
    text = await context.get_input_text()
    return TextResponse(context, request, text=text)


# region hooks
@app.before_snapshot_handler
async def before_snapshot():
    close_clients()

@app.after_restore_handler
async def after_restore(context: AgentSessionContext):
    open_clients()
# endregion hooks


if __name__ == "__main__":
    open_clients()
    # Hosted containers listen on 0.0.0.0; local runs set AGENT_HOST=127.0.0.1.
    app.run(host=os.environ.get("AGENT_HOST", "0.0.0.0"))
