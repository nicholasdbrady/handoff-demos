"""Offline checks for the writers-room harness helpers and the exported slide data."""

import json
import re
from pathlib import Path

import asyncio
from types import SimpleNamespace

import compare
import pytest
import stream_dedupe

EXPORT = compare.DEFAULT_EXPORT


class FakeUpdate:
    def __init__(self, author, *texts, mode=None):
        self.author_name = author
        self.contents = [SimpleNamespace(type="text", text=t, merge_mode=mode) for t in texts]

    @property
    def text(self):
        return "".join(c.text for c in self.contents if c.type == "text")


def collect(events):
    """Mirror the generated scripts' append-only collector over the deduped stream."""

    async def source():
        for event in events:
            yield event

    async def consume():
        stream = stream_dedupe.DedupedStream(source(), stream_dedupe.StreamDeduper(), FakeUpdate)
        out = {}
        async for event in stream:
            if event.type in ("intermediate", "output") and isinstance(event.data, FakeUpdate):
                out[event.data.author_name] = out.get(event.data.author_name, "") + event.data.text
        return out

    return asyncio.run(consume())


def ev(update, kind="intermediate"):
    return SimpleNamespace(type=kind, data=update)


def test_dedupe_drops_final_replace_repeat_of_streamed_deltas():
    out = collect([
        ev(FakeUpdate("researcher")),
        ev(FakeUpdate("researcher", "1. A\n")),
        ev(FakeUpdate("researcher", "2. B\n3. C")),
        ev(FakeUpdate("researcher", "1. A\n2. B\n3. C", mode="replace")),
        ev(FakeUpdate("editor", "Draft ")),
        ev(FakeUpdate("editor", "done.")),
        ev(FakeUpdate("editor", "Draft done.", mode="replace"), kind="output"),
        ev(FakeUpdate(None), kind="output"),
    ])
    assert out == {"researcher": "1. A\n2. B\n3. C", "editor": "Draft done.", None: ""}


def test_dedupe_keeps_legitimate_repeats_and_tracks_authors_separately():
    out = collect([
        ev(FakeUpdate("writer", "ha")),
        ev(FakeUpdate("writer", "ha")),
        ev(FakeUpdate("editor", "haha")),
        ev(FakeUpdate("writer", "ha")),
    ])
    assert out == {"writer": "hahaha", "editor": "haha"}


def test_dedupe_passes_non_update_and_unmatched_replace_events():
    status = SimpleNamespace(type="status", data="running")
    deduper = stream_dedupe.StreamDeduper()
    assert stream_dedupe.dedupe_event(deduper, status, FakeUpdate)
    assert stream_dedupe.dedupe_event(deduper, ev(FakeUpdate("w", "x", mode="replace")), FakeUpdate)
    assert deduper.unmatched_replace == 1 and deduper.dropped == 0


def test_redact_removes_ids_and_tokens():
    text = (
        "sub 12345678-1234-1234-1234-123456789abc "
        "jwt eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.abcdefghijklmnop "
        'Authorization: Bearer abcdefghijklmnopqrstuvwxyz012345 api_key=ABCDEFGHIJKLMNOPQRST '
        '{"client_secret": "zyxwvutsrqponmlkjihg"} person@example.org'
    )
    out = compare.redact(text)
    assert "12345678-1234" not in out and "eyJhbGci" not in out
    assert "abcdefghijklmnopqrstuvwxyz012345" not in out and "ABCDEFGHIJKLMNOPQRST" not in out
    assert "zyxwvutsrqponmlkjihg" not in out and "person@example.org" not in out
    assert "[redacted-guid]" in out and "Bearer [redacted]" in out


def test_extract_code_takes_last_python_block():
    text = "```python\nfirst = 1\n```\nnotes\n```python title\nlast = 2\n```"
    assert compare.extract_code(text) == "last = 2\n"
    assert compare.extract_code("no code") is None


def test_parse_result_uses_last_valid_marker():
    stdout = f'{compare.RESULT_PREFIX}{{"final": "a"}}\nlog\n{compare.RESULT_PREFIX}{{"final": "b"}}\n'
    assert compare.parse_result(stdout) == {"final": "b"}
    assert compare.parse_result(f"{compare.RESULT_PREFIX}not json") is None
    assert compare.parse_result("nothing") is None


def test_score_requires_every_check():
    code = "from agent_framework import Agent\n"
    good = {"participants": ["researcher", "writer", "editor"], "final": "Draft."}
    assert compare.score(code, 0, good)["success"] is True
    failed = compare.score(code, 1, None)
    assert failed["success"] is False
    assert failed["checks"]["uses_agent_framework"] and not failed["checks"]["result_line"]
    assert compare.score(code, 0, {**good, "participants": ["a", "a", "b"]})["checks"]["three_participants"] is False


def test_tool_call_counts_counts_function_calls_only():
    items = [
        {"type": "function_call", "name": "web_fetch"},
        {"type": "function_call", "name": "web_fetch"},
        {"type": "function_call", "name": "skill"},
        {"type": "web_search_call"},
        {"type": "message"},
    ]
    assert compare.tool_call_counts(items) == {"web_fetch": 2, "skill": 1}


def test_export_shape_matches_the_slide():
    data = json.loads(EXPORT.read_text("utf-8"))
    assert data["model"] == "gpt-6-luna" and data["tools"] == ["web_search"]
    assert data["execution"] == {
        "builder": "foundry-copilot-harness", "workflow": "local", "hosted_workflow": "foundry-hosted",
    }
    assert data["prompt"] and data["prompt_sha256"]
    assert data["cleanup"]["at"]
    for key, version, has_skill in (("baseline", "1", False), ("skill", "2", True)):
        variant = data["variants"][key]
        assert variant["build"]["served_version"] == version
        assert bool(variant["skills"]) is has_skill
        for field in ("latency_s", "web_searches", "code_lines", "tool_calls", "tokens"):
            assert field in variant["build"]
        assert set(variant["run"]["checks"]) == {
            "code_returned", "uses_agent_framework", "exit_code_0", "result_line", "three_participants", "final_text",
        }
        if variant["run"]["corrected"]:
            assert variant["original_run"]["exit_code"] is not None
            assert data["harness_fix"]["dependencies"] and data["limitations"]
        hosted = data["hosted"]["variants"][key]
        assert hosted["status"] == "completed" and hosted["success"]
        assert hosted["requested_version"] == hosted["served_version"] == version
        assert hosted["web_search_calls"] > 0 and hosted["session_stopped"]
        response = json.loads((compare.HERE / "evidence" / "hosted" / f"{key}.hosted-response.json").read_text("utf-8"))
        assert hosted["response_id"] == response["id"]
        assert hosted["session_id"] == response["agent_session_id"]
        assert hosted["participants"] == ["Researcher", "Writer", "Editor"]
        assert len(hosted["facts"]) == 3 and hosted["final"]


def test_export_preserves_execution_context(tmp_path):
    prompt = tmp_path / "prompt.md"
    prompt.write_text("Build a writers room.", encoding="utf-8")
    output = tmp_path / "comparison.json"
    args = SimpleNamespace(prompt=prompt, export_path=output)
    assert compare.cmd_export(args, compare.Recorder(tmp_path)) == 0
    assert json.loads(output.read_text("utf-8"))["execution"] == {
        "builder": "foundry-copilot-harness", "workflow": "local", "hosted_workflow": "not_run",
    }


def test_legacy_cleanup_export_keeps_conversation_errors(tmp_path):
    rec = compare.Recorder(tmp_path)
    rec.state["cleanup"] = {"at": "then", "deleted": ["agent"]}
    (tmp_path / "events.jsonl").write_text(
        '\n'.join([
            json.dumps({"phase": "cleanup", "target": "old", "error": "old error"}),
            json.dumps({"phase": "cleanup", "deleted": []}),
            json.dumps({"phase": "build"}),
            json.dumps({"phase": "cleanup", "target": "conversation", "error": "404 not found"}),
            json.dumps({"phase": "cleanup", "deleted": ["agent"]}),
        ]),
        encoding="utf-8",
    )
    assert compare.cleanup_summary(rec) == {
        "at": "then", "deleted": ["agent"], "success": False, "errors": ["conversation: 404 not found"],
    }


def test_preserved_builder_responses_match_recorded_builds():
    evidence = compare.HERE / "evidence"
    state = json.loads((evidence / "state.json").read_text("utf-8"))
    assert "400" in state["prior_build_attempts"][0]["error"]
    for variant in compare.VARIANTS:
        response = json.loads((evidence / variant / "response.json").read_text("utf-8"))
        assert response["id"] == state[f"build_{variant}"]["response_id"]
    cleanup = compare.cleanup_summary(compare.Recorder(evidence))
    assert cleanup and cleanup["success"] is False
    assert len(cleanup["errors"]) == 2 and all("404" in error for error in cleanup["errors"])


def test_hosted_export_rejects_mismatched_or_invalid_success_evidence(tmp_path):
    source = compare.HERE / "evidence" / "hosted" / "hosted-state.json"
    state = json.loads(source.read_text("utf-8"))
    assert compare.hosted_summary(source, "gpt-6-luna")["variants"]["baseline"]["success"]
    with pytest.raises(ValueError, match="model"):
        compare.hosted_summary(source, "other-model")
    state["runs"]["baseline"]["served_version"] = "2"
    path = tmp_path / "hosted-state.json"
    path.write_text(json.dumps(state), encoding="utf-8")
    with pytest.raises(ValueError, match="claims success"):
        compare.hosted_summary(path, "gpt-6-luna")
    state["runs"]["baseline"]["success"] = False
    state["runs"]["baseline"]["error"] = "version mismatch"
    path.write_text(json.dumps(state), encoding="utf-8")
    assert compare.hosted_summary(path, "gpt-6-luna")["variants"]["baseline"]["error"] == "version mismatch"


@pytest.mark.parametrize("existing", ["agent", "skill"])
def test_setup_rejects_existing_resource_names_before_mutation(tmp_path, monkeypatch, existing):
    from azure.core.exceptions import ResourceNotFoundError

    skill_dir = tmp_path / "source"
    skill_dir.mkdir()
    (skill_dir / "SKILL.md").write_text("skill", encoding="utf-8")
    mutations = []

    def lookup(kind):
        def find(name):
            if kind == existing:
                return object()
            raise ResourceNotFoundError("missing")
        return find

    project = SimpleNamespace(
        agents=SimpleNamespace(get=lookup("agent"), create_version=lambda *a, **k: mutations.append("agent")),
        beta=SimpleNamespace(skills=SimpleNamespace(
            get=lookup("skill"), create_from_files=lambda *a, **k: mutations.append("skill"),
        )),
    )
    monkeypatch.setattr(compare, "project_client", lambda: project)
    args = SimpleNamespace(skill_dir=skill_dir, skill_name="new-skill", agent_name="new-agent")
    with pytest.raises(RuntimeError, match=f"{existing} name already exists"):
        compare.cmd_setup(args, compare.Recorder(tmp_path / "output"))
    assert mutations == []


def test_setup_records_uncertain_creation_before_call(tmp_path, monkeypatch):
    from azure.core.exceptions import ResourceNotFoundError

    skill_dir = tmp_path / "source"
    skill_dir.mkdir()
    (skill_dir / "SKILL.md").write_text("skill", encoding="utf-8")
    prompt = tmp_path / "prompt.md"
    prompt.write_text("prompt", encoding="utf-8")
    rec = compare.Recorder(tmp_path / "output")

    def missing(name):
        raise ResourceNotFoundError("missing")

    def create(*args, **kwargs):
        assert json.loads(rec.state_path.read_text("utf-8"))["setup"]["status"] == "skill_create_pending"
        raise TimeoutError("creation uncertain")

    project = SimpleNamespace(
        agents=SimpleNamespace(get=missing),
        beta=SimpleNamespace(skills=SimpleNamespace(get=missing, create_from_files=create)),
    )
    monkeypatch.setattr(compare, "project_client", lambda: project)
    args = SimpleNamespace(
        skill_dir=skill_dir, skill_name="new-skill", agent_name="new-agent",
        model="model", prompt=prompt, skill_source="source",
    )
    with pytest.raises(TimeoutError, match="uncertain"):
        compare.cmd_setup(args, rec)
    assert json.loads(rec.state_path.read_text("utf-8"))["setup"]["skill_name"] == "new-skill"


def test_cleanup_requires_explicit_confirmation_and_reports_failure(tmp_path, monkeypatch):
    rec = compare.Recorder(tmp_path)
    rec.state = {"agent_baseline": {"name": "agent"}, "skill": {"name": "skill"}}
    calls = []

    def fail_delete(name, **kwargs):
        calls.append(name)
        raise RuntimeError("deletion failed")

    project = SimpleNamespace(
        agents=SimpleNamespace(delete=fail_delete),
        beta=SimpleNamespace(skills=SimpleNamespace(delete=lambda name: calls.append(name))),
        get_openai_client=lambda: SimpleNamespace(),
    )
    monkeypatch.setattr(compare, "project_client", lambda: project)
    with pytest.raises(RuntimeError, match="all versions"):
        compare.cmd_cleanup(SimpleNamespace(confirm_cleanup=False), rec)
    assert calls == []
    assert compare.cmd_cleanup(SimpleNamespace(confirm_cleanup=True), rec) == 1
    assert calls == ["agent", "skill"]
    assert rec.state["cleanup"]["success"] is False
    assert "deletion failed" in rec.state["cleanup"]["errors"][0]


def test_build_refuses_a_second_attempt_without_calling_the_service(tmp_path, monkeypatch):
    rec = compare.Recorder(tmp_path)
    rec.state = {"agent_baseline": {"name": "agent"}, "build_baseline": {"status": "invocation_pending"}}
    monkeypatch.setattr(compare, "project_client", lambda: pytest.fail("must not call the service"))
    assert compare.cmd_build(SimpleNamespace(variant="baseline"), rec) == 2


def test_published_files_have_no_identifiers_or_secrets():
    files = [EXPORT, *Path(compare.HERE / "evidence").rglob("*")]
    pattern = re.compile(r"subscriptions/|Bearer\s+[A-Za-z0-9]|eyJ[A-Za-z0-9_-]{10,}\.")
    for path in files:
        if path.is_file():
            text = path.read_text("utf-8", errors="replace")
            assert not compare.GUID.search(text), path
            assert not pattern.search(text), path
            assert not compare.SECRETISH.search(text), path
            assert not compare.EMAIL.search(text), path
