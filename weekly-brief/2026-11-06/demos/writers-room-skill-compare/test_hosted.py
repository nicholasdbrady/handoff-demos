"""Offline tests for the shared hosted writers-room adapter."""

import asyncio
import hashlib
import importlib.util
import io
import json
import zipfile
from enum import Enum
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
from azure.ai.agentserver.core import get_request_context

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("hosted_adapter", HERE / "hosted" / "main.py")
assert spec and spec.loader
hosted = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hosted)

experiment_spec = importlib.util.spec_from_file_location("hosted_experiment", HERE / "hosted" / "experiment.py")
assert experiment_spec and experiment_spec.loader
experiment = importlib.util.module_from_spec(experiment_spec)
experiment_spec.loader.exec_module(experiment)

ENVIRONMENT = {
    "FOUNDRY_PROJECT_ENDPOINT": "https://example.invalid/project",
    "AZURE_AI_MODEL_DEPLOYMENT_NAME": "test-model",
}
RESULT = {
    "participants": ["Researcher", "Writer", "Editor"],
    "facts": ["Fact one", "Fact two", "Fact three"],
    "draft": "A draft.",
    "final": "A café shines.",
}


class FakeStatus(str, Enum):
    ACTIVE = "active"


class FakeClient:
    def as_agent(self, **kwargs):
        return kwargs


def fake_module(variant, toolbox):
    module = SimpleNamespace(FoundryChatClient=FakeClient)
    if variant == "baseline":
        async def run_writers_room():
            researcher = module.FoundryChatClient().as_agent(name="Researcher", instructions="Research.")
            assert researcher["tools"] is toolbox
            assert researcher["instructions"] == "Research." + hosted.SEARCH_INSTRUCTION
            writer = module.FoundryChatClient().as_agent(name="Writer", instructions="Write.")
            assert "tools" not in writer
            return RESULT

        module.run_writers_room = run_writers_room
    else:
        module.Agent = lambda **kwargs: kwargs

        async def run_room():
            researcher = module.Agent(name="Researcher", instructions="Research.")
            assert researcher["tools"] is toolbox
            assert researcher["instructions"] == "Research." + hosted.SEARCH_INSTRUCTION
            module.print(hosted.RESULT_PREFIX + json.dumps(RESULT, ensure_ascii=False))

        module.run_room = run_room
    return module


@pytest.mark.parametrize("variant", ["baseline", "skill"])
def test_shared_adapter_runs_both_generated_entry_shapes(variant):
    toolbox = SimpleNamespace(search_calls=1)
    module = fake_module(variant, toolbox)
    result = asyncio.run(hosted.run_generated(module, toolbox, ENVIRONMENT))
    assert result == RESULT
    assert module.os.environ == {
        "FOUNDRY_PROJECT_ENDPOINT": ENVIRONMENT["FOUNDRY_PROJECT_ENDPOINT"],
        "FOUNDRY_MODEL": "test-model",
    }
    assert module.AzureCliCredential is hosted.DefaultAzureCredential


def test_shared_adapter_requires_observed_search_and_valid_unicode():
    toolbox = SimpleNamespace(search_calls=0)
    with pytest.raises(RuntimeError, match="did not complete a web_search"):
        asyncio.run(hosted.run_generated(fake_module("baseline", toolbox), toolbox, ENVIRONMENT))
    with pytest.raises(RuntimeError, match="Unicode replacement"):
        hosted.validate_result({**RESULT, "final": "broken \ufffd output"})


def test_shared_adapter_rejects_an_existing_researcher_tool():
    toolbox = SimpleNamespace(search_calls=0)
    module = fake_module("baseline", toolbox)
    hosted.configure_generated(module, toolbox, ENVIRONMENT)
    with pytest.raises(RuntimeError, match="Cannot safely attach"):
        module.FoundryChatClient().as_agent(name="Researcher", instructions="Research.", tools=["other"])


def test_toolbox_counts_completed_search_only(monkeypatch):
    async def call_tool(self, name, **kwargs):
        if name == "failed":
            raise RuntimeError("tool failed")
        return "ok"

    monkeypatch.setattr(hosted.FoundryToolbox, "__init__", lambda self, credential: None)
    monkeypatch.setattr(hosted.FoundryToolbox, "call_tool", call_tool)
    toolbox = hosted.CountingToolbox(object())

    async def exercise():
        await toolbox.call_tool("other")
        await toolbox.call_tool("web_search")
        with pytest.raises(RuntimeError, match="tool failed"):
            await toolbox.call_tool("failed")

    asyncio.run(exercise())
    assert toolbox.search_calls == 1


@pytest.mark.parametrize("variant", ["baseline", "skill"])
def test_real_generated_agent_accepts_the_shared_toolbox(variant, monkeypatch):
    monkeypatch.setenv("TOOLBOX_ENDPOINT", "https://example.invalid/toolbox")
    toolbox = hosted.CountingToolbox(object())
    module = hosted.load_generated(HERE / "evidence" / variant / "writers_room.py")
    configured = hosted.configure_generated(module, toolbox, ENVIRONMENT)
    client = module.FoundryChatClient(
        project_endpoint=ENVIRONMENT["FOUNDRY_PROJECT_ENDPOINT"],
        model="test-model",
        credential=object(),
    )
    if variant == "baseline":
        agent = client.as_agent(name="Researcher", instructions="Research.")
    else:
        agent = module.Agent(client=client, name="Researcher", instructions="Research.")
    assert configured == ["Researcher"]
    assert agent.mcp_tools == [toolbox]
    asyncio.run(toolbox.close())


def test_hosted_archives_differ_only_in_generated_code():
    archives = {}
    for variant in ("baseline", "skill"):
        with zipfile.ZipFile(io.BytesIO(experiment.archive_for(variant))) as archive:
            archives[variant] = {name: archive.read(name) for name in archive.namelist()}
    assert archives["baseline"].keys() == archives["skill"].keys()
    assert archives["baseline"]["writers_room.py"] != archives["skill"]["writers_room.py"]
    for name in ("main.py", "requirements.txt", "stream_dedupe.py"):
        assert archives["baseline"][name] == archives["skill"][name]


def test_hosted_archive_uses_selected_build_output(tmp_path):
    for variant in experiment.VARIANTS:
        source = tmp_path / variant
        source.mkdir()
        (source / "writers_room.py").write_text(f"# {variant} build", encoding="utf-8")
        with zipfile.ZipFile(io.BytesIO(experiment.archive_for(variant, tmp_path))) as archive:
            assert archive.read("writers_room.py").decode("utf-8") == f"# {variant} build"


def test_deploy_requires_a_fresh_output_directory(tmp_path):
    args = SimpleNamespace(out=tmp_path)
    with pytest.raises(FileExistsError):
        experiment.deploy(args)


def test_hosted_definition_keeps_the_approved_compute_and_runtime():
    definition = experiment.definition("gpt-6-luna", "test-toolbox").as_dict()
    assert definition["cpu"] == "0.5" and definition["memory"] == "1Gi"
    assert definition["session_configuration"]["idle_timeout_seconds"] == 120
    assert definition["code_configuration"] == {
        "runtime": "python_3_13",
        "entry_point": ["python", "main.py"],
        "dependency_resolution": "remote_build",
    }


def test_one_hosted_attempt_per_version_and_session_cleanup(tmp_path, monkeypatch):
    from azure.core.exceptions import ResourceNotFoundError

    output = tmp_path / "new"
    calls = []

    class FakeAgents:
        def get(self, name):
            raise ResourceNotFoundError("missing")

        def create_version_from_code(self, **kwargs):
            state = json.loads((output / "hosted-state.json").read_text(encoding="utf-8"))
            variant = experiment.VARIANTS[len(calls)]
            assert state["versions"][variant]["status"] == "create_pending"
            filename, payload, content_type = kwargs["code"]
            assert filename.endswith(".zip") and content_type == "application/zip"
            assert hashlib.sha256(payload).hexdigest() == kwargs["code_zip_sha256"]
            calls.append((variant, kwargs["definition"].as_dict(), payload))
            return SimpleNamespace(version=str(len(calls)), status=FakeStatus.ACTIVE)

        def update_details(self, name, agent_endpoint):
            rules = agent_endpoint.as_dict()["version_selector"]["version_selection_rules"]
            self.version = rules[0]["agent_version"]
            return SimpleNamespace(as_dict=lambda: {"agent_endpoint": agent_endpoint.as_dict()})

        def create_session(self, name, *, version_indicator, agent_session_id):
            variant = experiment.VARIANTS[int(self.version) - 1]
            state = json.loads((output / "hosted-state.json").read_text(encoding="utf-8"))
            assert state["runs"][variant]["status"] == "session_create_pending"
            assert state["runs"][variant]["session_id"] == agent_session_id
            assert version_indicator.as_dict()["agent_version"] == self.version
            return self.get_session(name, agent_session_id)

        def get_session(self, name, session_id):
            return {
                "agent_session_id": session_id,
                "status": FakeStatus.ACTIVE,
                "version_indicator": {"agent_version": self.version},
            }

        def get_session_log_stream(self, *args, **kwargs):
            return iter([b"event: log\ndata: test log\n\n"])

        def stop_session(self, name, session_id):
            stopped.append(session_id)

    class FakeProject:
        def __init__(self):
            self.agents = FakeAgents()

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def get_openai_client(self, **kwargs):
            assert kwargs["max_retries"] == 0
            project = self

            class Client:
                def __enter__(self):
                    self.responses = SimpleNamespace(with_raw_response=SimpleNamespace(create=self.create))
                    return self

                def __exit__(self, *args):
                    pass

                def create(self, **kwargs):
                    variant = experiment.VARIANTS[int(project.agents.version) - 1]
                    state = json.loads((output / "hosted-state.json").read_text(encoding="utf-8"))
                    assert state["runs"][variant]["status"] == "invocation_pending"
                    assert kwargs["input"] == experiment.TRIGGER
                    session_id = state["runs"][variant]["session_id"]
                    assert kwargs["extra_body"] == {"agent_session_id": session_id}
                    requests.append(variant)
                    text = (
                        experiment.RESULT_PREFIX + json.dumps(RESULT, ensure_ascii=False)
                        + "\n" + experiment.EVIDENCE_PREFIX + '{"web_search_calls": 1}'
                    )
                    payload = {"id": f"response-{variant}", "status": "completed", "agent_session_id": session_id}
                    response = SimpleNamespace(output_text=text, model_dump=lambda: payload)
                    return SimpleNamespace(headers={}, parse=lambda: response)

            return Client()

    requests, stopped = [], []
    project = FakeProject()
    monkeypatch.setattr(experiment, "project_client", lambda: project)
    args = SimpleNamespace(out=output, agent_name="new-agent", toolbox_name="test-toolbox", model="gpt-6-luna", timeout=1)
    assert experiment.deploy(args) == 0
    assert calls[0][1] == calls[1][1]
    for variant in experiment.VARIANTS:
        assert experiment.run(SimpleNamespace(out=output, variant=variant, timeout=1)) == 0
    with pytest.raises(RuntimeError, match="already been attempted"):
        experiment.run(SimpleNamespace(out=output, variant="baseline", timeout=1))
    state = json.loads((output / "hosted-state.json").read_text(encoding="utf-8"))
    assert requests == ["baseline", "skill"]
    assert stopped == [state["runs"][v]["session_id"] for v in experiment.VARIANTS]
    assert all(state["runs"][v]["success"] and state["runs"][v]["session_stopped"] for v in experiment.VARIANTS)


@pytest.mark.parametrize("failure", ["session", "request", "wrong_session"])
def test_hosted_attempt_failure_is_recorded_and_session_stopped(tmp_path, monkeypatch, failure):
    rec = experiment.Recorder(tmp_path)
    rec.state = {
        "agent": "agent",
        "versions": {"baseline": {"version": "1", "status": "active"}},
        "runs": {},
    }
    rec.save()
    requests, stopped = [], []

    class Agents:
        def update_details(self, name, agent_endpoint):
            return SimpleNamespace(as_dict=lambda: {"agent_endpoint": agent_endpoint.as_dict()})

        def create_session(self, name, *, version_indicator, agent_session_id):
            if failure == "session":
                raise TimeoutError("session creation uncertain")
            return self.get_session(name, agent_session_id)

        def get_session(self, name, session_id):
            return {
                "agent_session_id": session_id,
                "status": "active",
                "version_indicator": {"agent_version": "1"},
            }

        def get_session_log_stream(self, *args, **kwargs):
            return iter([])

        def stop_session(self, name, session_id):
            stopped.append(session_id)

    class Project:
        agents = Agents()

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def get_openai_client(self, **kwargs):
            class Client:
                def __enter__(self):
                    self.responses = SimpleNamespace(with_raw_response=SimpleNamespace(create=self.create))
                    return self

                def __exit__(self, *args):
                    pass

                def create(self, **kwargs):
                    requests.append(kwargs)
                    if failure == "request":
                        raise TimeoutError("response uncertain")
                    text = (
                        experiment.RESULT_PREFIX + json.dumps(RESULT)
                        + "\n" + experiment.EVIDENCE_PREFIX + '{"web_search_calls": 1}'
                    )
                    payload = {"id": "response", "status": "completed", "agent_session_id": "wrong-session"}
                    response = SimpleNamespace(output_text=text, model_dump=lambda: payload)
                    return SimpleNamespace(headers={}, parse=lambda: response)

            return Client()

    monkeypatch.setattr(experiment, "project_client", Project)
    args = SimpleNamespace(out=tmp_path, variant="baseline", timeout=1)
    assert experiment.run(args) == 1
    with pytest.raises(RuntimeError, match="already been attempted"):
        experiment.run(args)
    record = json.loads((tmp_path / "hosted-state.json").read_text(encoding="utf-8"))["runs"]["baseline"]
    assert len(requests) == (0 if failure == "session" else 1)
    assert stopped == [record["session_id"]]
    assert not record["success"] and record["session_stopped"]


def test_resume_verifies_recorded_version_without_recreating_it(tmp_path, monkeypatch):
    source = experiment.archive_for("baseline")
    rec = experiment.Recorder(tmp_path)
    rec.state = {
        "agent": "agent",
        "toolbox": "toolbox",
        "model": "gpt-6-luna",
        "versions": {
            "baseline": {
                "version": "1",
                "status": "AgentVersionStatus.ACTIVE",
                "source_sha256": hashlib.sha256(source).hexdigest(),
            }
        },
        "runs": {},
    }
    rec.save()
    created = []

    class Agents:
        def get_version(self, name, version):
            return SimpleNamespace(status=FakeStatus.ACTIVE, get=lambda key: None)

        def download_code(self, name, *, agent_version):
            assert agent_version == "1"
            return iter([source])

        def create_version_from_code(self, **kwargs):
            created.append(kwargs)
            return SimpleNamespace(version="2", status=FakeStatus.ACTIVE)

    project = SimpleNamespace(agents=Agents(), __enter__=lambda self: self, __exit__=lambda *args: None)

    class Context:
        def __enter__(self):
            return project

        def __exit__(self, *args):
            pass

    monkeypatch.setattr(experiment, "project_client", Context)
    assert experiment.resume_deploy(SimpleNamespace(out=tmp_path, timeout=1)) == 0
    state = json.loads((tmp_path / "hosted-state.json").read_text(encoding="utf-8"))
    assert state["versions"]["baseline"]["status"] == "active"
    assert state["versions"]["skill"]["version"] == "2"
    assert len(created) == 1


def test_resume_refuses_an_unconfirmed_create(tmp_path, monkeypatch):
    rec = experiment.Recorder(tmp_path)
    rec.state = {
        "agent": "agent", "toolbox": "toolbox", "model": "gpt-6-luna",
        "versions": {"baseline": {"status": "create_pending", "source_sha256": "unknown"}},
        "runs": {},
    }
    rec.save()

    class Context:
        def __enter__(self):
            return SimpleNamespace(agents=SimpleNamespace())

        def __exit__(self, *args):
            pass

    monkeypatch.setattr(experiment, "project_client", Context)
    assert experiment.resume_deploy(SimpleNamespace(out=tmp_path, timeout=1)) == 1
    state = json.loads((tmp_path / "hosted-state.json").read_text(encoding="utf-8"))
    assert state["versions"]["baseline"]["status"] == "create_failed_or_unconfirmed"


def test_responses_protocol_returns_utf8_and_preserves_platform_context(monkeypatch):
    async def fake_run():
        assert get_request_context().call_id == "test-call-id"
        return hosted.RESULT_PREFIX + json.dumps(RESULT, ensure_ascii=False)

    monkeypatch.setattr(hosted, "run_once", fake_run)

    async def request():
        transport = httpx.ASGITransport(app=hosted.app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/responses",
                headers={"x-agent-foundry-call-id": "test-call-id"},
                json={"input": "Run the writers room.", "model": "test", "store": False},
            )
            response.raise_for_status()
            return response.json()

    response = asyncio.run(request())
    assert response["status"] == "completed"
    assert "café" in response["output"][0]["content"][0]["text"]
