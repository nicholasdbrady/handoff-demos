"""Host one unchanged generated writers-room application behind Responses."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

from agent_framework_foundry_hosting import FoundryToolbox
from azure.ai.agentserver.responses import ResponsesAgentServerHost, TextResponse
from azure.identity import DefaultAzureCredential

from stream_dedupe import install_patch

RESULT_PREFIX = "WRITERS_ROOM_RESULT="
EVIDENCE_PREFIX = "HOSTED_EVIDENCE="
SEARCH_INSTRUCTION = " Use the web_search tool to verify the facts before answering."


class CountingToolbox(FoundryToolbox):
    def __init__(self, credential: Any) -> None:
        super().__init__(credential)
        self.search_calls = 0

    async def call_tool(self, tool_name: str, **kwargs: Any) -> Any:
        result = await super().call_tool(tool_name, **kwargs)
        if tool_name == "web_search":
            self.search_calls += 1
        return result


def load_generated(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location("generated_writers_room", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load generated application: {path.name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def configure_generated(module: ModuleType, toolbox: Any, environment: dict[str, str]) -> list[str]:
    module.os = SimpleNamespace(
        environ={
            "FOUNDRY_PROJECT_ENDPOINT": environment["FOUNDRY_PROJECT_ENDPOINT"],
            "FOUNDRY_MODEL": environment["AZURE_AI_MODEL_DEPLOYMENT_NAME"],
        }
    )
    module.AzureCliCredential = DefaultAzureCredential
    configured: list[str] = []

    def with_search(kwargs: dict[str, Any]) -> dict[str, Any]:
        if kwargs.get("name") != "Researcher":
            return kwargs
        if kwargs.get("tools") is not None or not isinstance(kwargs.get("instructions"), str):
            raise RuntimeError("Cannot safely attach the shared researcher search tool.")
        configured.append("Researcher")
        return {
            **kwargs,
            "tools": toolbox,
            "instructions": kwargs["instructions"] + SEARCH_INSTRUCTION,
        }

    original_client = module.FoundryChatClient

    class HostedFoundryChatClient(original_client):
        def as_agent(self, *args: Any, **kwargs: Any) -> Any:
            return super().as_agent(*args, **with_search(kwargs))

    module.FoundryChatClient = HostedFoundryChatClient
    if hasattr(module, "Agent"):
        original_agent = module.Agent

        def hosted_agent(*args: Any, **kwargs: Any) -> Any:
            return original_agent(*args, **with_search(kwargs))

        module.Agent = hosted_agent
    return configured


def validate_result(result: Any) -> dict[str, Any]:
    if not isinstance(result, dict):
        raise RuntimeError("The workflow did not return a result object.")
    if result.get("participants") != ["Researcher", "Writer", "Editor"]:
        raise RuntimeError("The workflow did not report the expected participants.")
    facts = result.get("facts")
    if not isinstance(facts, list) or len(facts) != 3 or not all(isinstance(x, str) and x.strip() for x in facts):
        raise RuntimeError("The workflow did not return three facts.")
    for key, limit in (("draft", 120), ("final", 100)):
        text = result.get(key)
        if not isinstance(text, str) or not text.strip() or len(text.split()) > limit:
            raise RuntimeError(f"The workflow returned an invalid {key}.")
    if "\ufffd" in json.dumps(result, ensure_ascii=False):
        raise RuntimeError("The workflow result contains a Unicode replacement character.")
    return result


async def run_generated(module: ModuleType, toolbox: Any, environment: dict[str, str]) -> dict[str, Any]:
    configured = configure_generated(module, toolbox, environment)
    captured: list[dict[str, Any]] = []

    def capture_result(value: str) -> None:
        if not isinstance(value, str) or not value.startswith(RESULT_PREFIX):
            raise RuntimeError("Unexpected generated application output.")
        captured.append(json.loads(value[len(RESULT_PREFIX):]))

    module.print = capture_result
    if hasattr(module, "run_writers_room"):
        result = await module.run_writers_room()
    elif hasattr(module, "run_room"):
        await module.run_room()
        if len(captured) != 1:
            raise RuntimeError("The workflow did not emit exactly one result.")
        result = captured[0]
    else:
        raise RuntimeError("The generated application has no supported entry point.")
    if configured != ["Researcher"]:
        raise RuntimeError("The search tool was not attached to exactly one Researcher.")
    if toolbox.search_calls < 1:
        raise RuntimeError("The Researcher did not complete a web_search tool call.")
    return validate_result(result)


async def run_once() -> str:
    install_patch()
    module = load_generated(Path(__file__).with_name("writers_room.py"))
    with DefaultAzureCredential() as credential:
        async with CountingToolbox(credential) as toolbox:
            result = await run_generated(module, toolbox, dict(os.environ))
            evidence = {"web_search_calls": toolbox.search_calls}
    return (
        RESULT_PREFIX + json.dumps(result, ensure_ascii=False)
        + "\n" + EVIDENCE_PREFIX + json.dumps(evidence, ensure_ascii=False)
    )


app = ResponsesAgentServerHost()


@app.response_handler
async def handle_response(request: Any, context: Any, cancellation_signal: Any) -> TextResponse:
    return TextResponse(context, request, text=run_once)


if __name__ == "__main__":
    app.run()
