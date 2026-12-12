# azure-ai-projects==2.12.0 (preview: allow_preview=True)
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    ContainerConfiguration,
    CredentialDestination,
    CredentialMatch,
    EgressPolicy,
    EntraCredentialRule,
    HostedAgentDefinition,
    ProtocolVersionRecord,
)
from azure.identity import DefaultAzureCredential

endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
agent = os.environ["FOUNDRY_HOSTED_AGENT_NAME"]
image = os.environ["FOUNDRY_AGENT_CONTAINER_IMAGE"]

# region rule
graph = EntraCredentialRule(
    name="graph-read",
    resource="https://graph.microsoft.com",
    identity="agent",
    mode="mask",
    destinations=[
        CredentialDestination(
            match=[CredentialMatch(host="graph.microsoft.com")],
        ),
    ],
)
policy = EgressPolicy(credential_rules=[graph])
# endregion rule

definition = HostedAgentDefinition(
    cpu="0.5",
    memory="1Gi",
    container_configuration=ContainerConfiguration(image=image),
    protocol_versions=[
        ProtocolVersionRecord(protocol="responses", version="1.0.0"),
    ],
    egress_policy=policy,
)

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint, credential, allow_preview=True) as project,
):
    version = project.agents.create_version(
        agent_name=agent, definition=definition
    )
    print(version.name, version.version)
