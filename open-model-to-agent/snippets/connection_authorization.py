# azure-ai-projects==2.12.0 (preview operations)
import os
import webbrowser

from azure.ai.projects import AIProjectClient
from azure.identity import InteractiveBrowserCredential


def open_consent_page(url: str | None) -> None:
    if not url or not webbrowser.open(url):
        raise SystemExit("Could not open the consent page.")


endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
agent = os.environ["FOUNDRY_AGENT_NAME"]
conn = os.environ["FOUNDRY_OAUTH_CONNECTION_NAME"]
blueprint = os.environ["AGENT_BLUEPRINT_CLIENT_ID"]

user = InteractiveBrowserCredential(
    tenant_id=os.environ["AZURE_TENANT_ID"],
    client_id=os.environ["CLIENT_APP_ID"],
)
scope = f"api://{blueprint}/access_agent"
with user, AIProjectClient(endpoint, user, credential_scopes=[scope]) as project:
    agents = project.agents
    # region authorize
    auth = agents.get_authorization(agent, conn)
    if auth.status == "authorization_required":
        auth = agents.grant_authorization(agent, conn)
        if auth.status == "authorization_required":
            open_consent_page(auth.url)
    print(auth.status)
    # endregion authorize
