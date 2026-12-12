# azure-ai-projects==2.12.0 (preview operations)
import os
import webbrowser

from azure.ai.projects import AIProjectClient
from azure.identity import InteractiveBrowserCredential

endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
agent = os.environ["FOUNDRY_AGENT_NAME"]
connection = os.environ["FOUNDRY_OAUTH_CONNECTION_NAME"]
blueprint = os.environ["AGENT_BLUEPRINT_CLIENT_ID"]

# region authorize
user = InteractiveBrowserCredential(
    tenant_id=os.environ["AZURE_TENANT_ID"],
    client_id=os.environ["CLIENT_APP_ID"],
)
scope = f"api://{blueprint}/access_agent"
with AIProjectClient(
    endpoint, user, credential_scopes=[scope]
) as project:
    agents = project.agents
    auth = agents.get_authorization(agent, connection)
    if auth.status == "authorization_required":
        grant = agents.grant_authorization(agent, connection)
        webbrowser.open(grant.url)  # never print or log the link
# endregion authorize
    print(auth.connection, auth.status)
