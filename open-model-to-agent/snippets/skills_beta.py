# azure-ai-projects==2.11.0
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import SkillInlineContent
from azure.identity import DefaultAzureCredential

endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
content = SkillInlineContent(
    description="Answer product support questions.",
    instructions="Answer briefly and cite the article.",
)

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint, credential) as project,
):
    skill = project.beta.skills.create(
        name="product-support", inline_content=content
    )
    print(skill.name, skill.version)
