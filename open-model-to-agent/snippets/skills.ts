// @azure/ai-projects 2.12.0
import { AIProjectClient } from "@azure/ai-projects";
import { DefaultAzureCredential } from "@azure/identity";

const endpoint = process.env["FOUNDRY_PROJECT_ENDPOINT"] ?? "";
const project = new AIProjectClient(endpoint, new DefaultAzureCredential());

const skill = await project.skills.create("product-support", {
  inlineContent: {
    description: "Answer product support questions.",
    instructions: "Answer briefly and cite the article.",
  },
});
console.log(skill.name, skill.version);
