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

# region rule
host = CredentialMatch(host="graph.microsoft.com")
destination = CredentialDestination(match=[host])
graph = EntraCredentialRule(
    name="graph-read", identity="agent", mode="mask",
    resource="https://graph.microsoft.com",
    destinations=[destination],
)
# endregion rule
policy = EgressPolicy(credential_rules=[graph])


def hosted_agent(image: str) -> HostedAgentDefinition:
    return HostedAgentDefinition(
        cpu="0.5",
        memory="1Gi",
        container_configuration=ContainerConfiguration(image=image),
        protocol_versions=[
            # Egress rules need a 2.x protocol; 1.0.0 is rejected with
            # outbound_identity_requires_protocol_2.
            ProtocolVersionRecord(protocol="responses", version="2.0.0"),
        ],
        egress_policy=policy,
    )


if __name__ == "__main__":
    endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
    agent = os.environ["FOUNDRY_HOSTED_AGENT_NAME"]
    image = os.environ["FOUNDRY_AGENT_CONTAINER_IMAGE"]
    with (
        DefaultAzureCredential() as credential,
        AIProjectClient(endpoint, credential, allow_preview=True) as project,
    ):
        version = project.agents.create_version(
            agent_name=agent, definition=hosted_agent(image)
        )
        print(version.name, version.version)
