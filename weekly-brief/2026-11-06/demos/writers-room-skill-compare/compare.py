# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "azure-ai-projects==2.10.0",
#   "azure-identity==1.27.0",
#   "python-dotenv==1.2.4",
# ]
# ///
"""Compare two versions of one Foundry Copilot-harness agent that build the same writers-room app.

Phases (run in order; each phase reads and updates ``state.json`` in ``--out``):

  setup    Create the skill (from a local SKILL.md directory) and one prompt agent with
           version 1 (baseline, no skill) and version 2 (same definition plus the skill).
  build    Send the identical prompt once to one variant; save the raw response.
  run      Run the code that variant returned, once and unedited, with your Entra identity.
  cleanup  Delete the agents, the skill, and the conversations this script created.
  export   Write a sanitized summary that the slide reads.

The two versions differ only by the ``skills`` field. Harness agents accept calls only on
their own agent endpoint, so ``build`` first routes 100% of that endpoint to the variant's
version and records the ``agent_reference`` that served the call. Raw logs go to ``--out``
(git-ignored by default). All saved text passes through ``redact``.
"""

import argparse
import io
import json
import os
import re
import subprocess
import sys
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
DECK = HERE.parent.parent
DEFAULT_EXPORT = DECK / "public" / "demos" / "writers-room-skill-compare" / "comparison.json"
RESULT_PREFIX = "WRITERS_ROOM_RESULT="
VARIANTS = ("baseline", "skill")
INSTRUCTIONS = (
    "You are a coding agent. Produce complete, runnable code and follow the user's output contract exactly."
)

GUID = re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b")
JWT = re.compile(r"eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}")
BEARER = re.compile(r"(?i)bearer\s+[A-Za-z0-9._\-]{20,}")
SECRETISH = re.compile(r"""(?i)((?:api[_-]?key|secret|password|token)["']?\s*[=:]\s*["']?)[A-Za-z0-9/+_\-]{16,}""")
EMAIL = re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")


def redact(text: str) -> str:
    """Remove GUIDs, email addresses, and common token-shaped strings."""
    text = JWT.sub("[redacted-jwt]", text)
    text = BEARER.sub("Bearer [redacted]", text)
    text = SECRETISH.sub(r"\1[redacted]", text)
    text = EMAIL.sub("[redacted-email]", text)
    return GUID.sub("[redacted-guid]", text)


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Recorder:
    def __init__(self, out: Path):
        self.out = out
        out.mkdir(parents=True, exist_ok=True)
        self.state_path = out / "state.json"
        self.state = json.loads(self.state_path.read_text("utf-8")) if self.state_path.exists() else {}

    def save(self) -> None:
        self.state_path.write_text(redact(json.dumps(self.state, indent=2, default=str)), "utf-8")

    def log(self, phase: str, **fields) -> None:
        line = json.dumps({"at": now(), "phase": phase, **fields}, default=str)
        with (self.out / "events.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(redact(line) + "\n")
        print(redact(line))

    def write(self, name: str, text: str) -> Path:
        path = self.out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(redact(text), "utf-8")
        return path


def project_client():
    from azure.ai.projects import AIProjectClient
    from azure.identity import AzureCliCredential

    endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
    return AIProjectClient(endpoint=endpoint, credential=AzureCliCredential(), allow_preview=True, retry_total=0)


def zip_skill(skill_dir: Path) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(skill_dir.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(skill_dir).as_posix())
    return buffer.getvalue()


def agent_definition(model: str, skill: dict | None):
    from azure.ai.projects.models import (
        MicrosoftCopilotHarness,
        PromptAgentDefinition,
        SkillReference,
        WebSearchTool,
    )

    fields = {
        "model": model,
        "instructions": INSTRUCTIONS,
        "harness": MicrosoftCopilotHarness(),
        "tools": [WebSearchTool()],
    }
    if skill:
        fields["skills"] = [SkillReference(name=skill["name"], version=skill["version"])]
    return PromptAgentDefinition(**fields)


def cmd_setup(args, rec: Recorder) -> int:
    from azure.ai.projects.models import CreateSkillVersionFromFilesBody
    from azure.core.exceptions import ResourceNotFoundError

    skill_dir = Path(args.skill_dir).resolve()
    if not (skill_dir / "SKILL.md").is_file():
        raise FileNotFoundError("The skill directory must contain SKILL.md.")
    if rec.state:
        raise RuntimeError("Setup requires a fresh output directory.")
    project = project_client()
    skill_name = args.skill_name
    for label, lookup, name in (
        ("agent", project.agents.get, args.agent_name),
        ("skill", project.beta.skills.get, skill_name),
    ):
        try:
            lookup(name)
        except ResourceNotFoundError:
            continue
        raise RuntimeError(f"The {label} name already exists; choose a fresh name.")
    rec.state.update(
        {
            "model": args.model,
            "prompt_sha256": __import__("hashlib").sha256(Path(args.prompt).read_bytes()).hexdigest(),
            "skill_source": args.skill_source,
            "setup": {
                "agent_name": args.agent_name,
                "skill_name": skill_name,
                "status": "skill_create_pending",
            },
        }
    )
    rec.save()
    if "skill" not in rec.state:
        payload = zip_skill(skill_dir)
        version = project.beta.skills.create_from_files(
            skill_name,
            CreateSkillVersionFromFilesBody(files=[("skill.zip", payload, "application/zip")], default=True),
        )
        rec.state["skill"] = {"name": skill_name, "version": version.version, "zip_bytes": len(payload)}
        rec.log("setup", action="create_skill", name=skill_name, version=version.version)
        rec.state["setup"]["status"] = "agent_create_pending"
        rec.save()
    name = args.agent_name
    for variant in VARIANTS:  # baseline first, so it becomes version 1
        key = f"agent_{variant}"
        if key in rec.state:
            continue
        skill = rec.state["skill"] if variant == "skill" else None
        created = project.agents.create_version(name, definition=agent_definition(args.model, skill))
        details = created.as_dict()
        rec.state[key] = {
            "name": name,
            "version": details.get("version"),
            "definition": details.get("definition"),
            "has_instance_identity": bool(details.get("instance_identity")),
        }
        rec.log("setup", action="create_agent", name=name, version=details.get("version"))
        rec.save()
    rec.state["setup"]["status"] = "completed"
    rec.save()
    return 0


def output_summary(response: dict) -> list[dict]:
    items = []
    for item in response.get("output") or []:
        entry = {"type": item.get("type"), "status": item.get("status")}
        action = item.get("action") or {}
        if action.get("query"):
            entry["query"] = action.get("query")
        if item.get("name"):
            entry["name"] = item.get("name")
        items.append(entry)
    return items


def extract_code(text: str) -> str | None:
    blocks = re.findall(r"```python[^\n]*\n(.*?)```", text, flags=re.DOTALL)
    return blocks[-1] if blocks else None


def sandbox_file(response: dict, filename: str = "writers_room.py") -> str | None:
    """Return the agent's last `view` of the file in its own sandbox, when it saved code there."""
    output = response.get("output") or []
    found = None
    for item in output:
        if item.get("type") != "function_call" or item.get("name") != "view":
            continue
        try:
            path = json.loads(item.get("arguments") or "{}").get("path", "")
        except json.JSONDecodeError:
            continue
        if not path.endswith(filename):
            continue
        for result in output:
            if result.get("type") == "function_call_output" and result.get("call_id") == item.get("call_id"):
                if isinstance(result.get("output"), str):
                    found = result["output"]
    return found


def recover_code(response: dict, text: str) -> tuple[str | None, str | None]:
    code = extract_code(text)
    if code is not None:
        return code, "inline"
    code = sandbox_file(response)
    return (code, "sandbox_view") if code is not None else (None, None)


def apply_code(rec: Recorder, variant: str, record: dict, raw: dict, text: str) -> None:
    code, source = recover_code(raw, text)
    record["code_found"] = code is not None
    record["code_source"] = source
    record["followed_output_format"] = source == "inline"
    if code is not None:
        rec.write(f"{variant}/writers_room.py", code)


def cmd_extract(args, rec: Recorder) -> int:
    """Re-derive code from a saved build response. Makes no model call."""
    variant = args.variant
    record = rec.state[f"build_{variant}"]
    raw = json.loads((rec.out / variant / "response.json").read_text("utf-8"))
    text = (rec.out / variant / "response.md").read_text("utf-8")
    apply_code(rec, variant, record, raw, text)
    rec.save()
    rec.log("extract", **{k: v for k, v in record.items() if k in ("variant", "code_found", "code_source")})
    return 0 if record["code_found"] else 1


def cmd_build(args, rec: Recorder) -> int:
    variant = args.variant
    agent = rec.state[f"agent_{variant}"]
    from azure.ai.projects.models import AgentEndpointConfig, FixedRatioVersionSelectionRule, VersionSelector

    if f"build_{variant}" in rec.state:
        print(f"build_{variant} was already attempted; use a new experiment for another build.", file=sys.stderr)
        return 2
    project = project_client()
    # Managed harness agents only answer on the per-agent endpoint, so pin that endpoint to this version.
    routed = project.agents.update_details(
        agent["name"],
        agent_endpoint=AgentEndpointConfig(
            version_selector=VersionSelector(
                version_selection_rules=[
                    FixedRatioVersionSelectionRule(agent_version=agent["version"], traffic_percentage=100)
                ]
            )
        ),
    ).as_dict()
    selector = ((routed.get("agent_endpoint") or {}).get("version_selector") or {}).get("version_selection_rules")
    if not selector or selector[0].get("agent_version") != agent["version"] or selector[0].get("traffic_percentage") != 100:
        raise RuntimeError("Could not verify the builder endpoint route.")
    rec.log("build", variant=variant, action="route_endpoint", agent=agent["name"], version_selection_rules=selector)
    client = project.get_openai_client(agent_name=agent["name"], timeout=args.timeout, max_retries=0)
    prompt = Path(args.prompt).read_text("utf-8")
    conversation = client.conversations.create()
    rec.state.setdefault("conversations", []).append(conversation.id)
    rec.save()
    rec.log("build", variant=variant, action="start", agent=agent["name"], agent_version=agent["version"], conversation=conversation.id)
    started = time.monotonic()
    record = {
        "variant": variant,
        "agent": agent["name"],
        "agent_version": agent["version"],
        "endpoint_route": selector,
        "conversation_id": conversation.id,
        "status": "invocation_pending",
    }
    rec.state[f"build_{variant}"] = record
    rec.save()
    try:
        response = client.responses.create(conversation=conversation.id, input=prompt)
        raw = response.model_dump()
        text = response.output_text or ""
        record.update(
            {
                "ok": True,
                "served_agent": raw.get("agent_reference") or raw.get("agent"),
                "response_id": response.id,
                "status": raw.get("status"),
                "usage": raw.get("usage"),
                "output_items": output_summary(raw),
            }
        )
        rec.write(f"{variant}/response.json", json.dumps(raw, indent=2, default=str))
        rec.write(f"{variant}/response.md", text)
        apply_code(rec, variant, record, raw, text)
    except Exception as exc:  # preserve the failure as evidence
        record.update({"ok": False, "error": f"{type(exc).__name__}: {exc}"[:2000]})
    record["latency_s"] = round(time.monotonic() - started, 1)
    rec.state[f"build_{variant}"] = record
    rec.save()
    rec.log("build", action="done", **{k: v for k, v in record.items() if k != "usage"})
    return 0 if record["ok"] else 1


def parse_result(stdout: str) -> dict | None:
    for line in reversed(stdout.splitlines()):
        if line.startswith(RESULT_PREFIX):
            try:
                return json.loads(line[len(RESULT_PREFIX) :])
            except json.JSONDecodeError:
                return None
    return None


def score(code: str | None, exit_code: int | None, result: dict | None) -> dict:
    participants = (result or {}).get("participants") or []
    final = (result or {}).get("final")
    checks = {
        "code_returned": code is not None,
        "uses_agent_framework": bool(code and re.search(r"^\s*(from|import)\s+agent_framework", code, re.M)),
        "exit_code_0": exit_code == 0,
        "result_line": result is not None,
        "three_participants": len({str(p) for p in participants}) >= 3,
        "final_text": isinstance(final, str) and bool(final.strip()),
    }
    return {"success": all(checks.values()), "checks": checks}


# Versions the original measured runs resolved; pinned so the corrected run uses the same stack.
CORRECTED_DEPS = (
    "agent-framework-foundry==1.16.1",
    "agent-framework-orchestrations==1.4.2",
    "azure-identity==1.27.0",
)
HARNESS_FIX = (
    "stream_dedupe.py wraps Workflow.run(stream=True) and drops the final full-text update "
    "(merge_mode='replace') that repeats an author's streamed deltas. The generated script is run unchanged."
)


def run_command(script: Path, corrected: bool) -> list[str]:
    if not corrected:
        return ["uv", "run", "--no-project", "--script", str(script)]
    deps = [arg for dep in CORRECTED_DEPS for arg in ("--with", dep)]
    return ["uv", "run", "--no-project", *deps, "python", str(HERE / "dedupe_runner.py"), str(script)]


def cmd_run(args, rec: Recorder) -> int:
    variant = args.variant
    suffix = ".corrected" if args.corrected else ""
    key = f"run_{variant}_corrected" if args.corrected else f"run_{variant}"
    if key in rec.state and not args.force:
        print(f"{key} already ran once; pass --force only for documented recovery.", file=sys.stderr)
        return 2
    script = rec.out / variant / "writers_room.py"
    code = script.read_text("utf-8") if script.exists() else None
    record = {"variant": variant, "started_at": now(), "corrected": bool(args.corrected)}
    if args.corrected:
        record["harness_fix"] = HARNESS_FIX
        record["dependencies"] = list(CORRECTED_DEPS)
    if key in rec.state:
        previous = rec.state[key]
        prior = rec.state.setdefault("prior_run_attempts", [])
        attempt = len(prior) + 1
        for extension in ("stdout", "stderr"):
            path = rec.out / variant / f"run{suffix}.{extension}.txt"
            if path.exists():
                rec.write(f"{variant}/prior-run-{attempt}{suffix}.{extension}.txt", path.read_text("utf-8"))
        prior.append(previous)
    record["status"] = "invocation_pending"
    rec.state[key] = record
    rec.save()
    exit_code, stdout, stderr = None, "", ""
    started = time.monotonic()
    if code is None:
        record["error"] = "No python code block was returned by the build call."
    else:
        # Force UTF-8 child stdio; the default Windows pipe encoding lost non-ASCII text in the corrected v2 capture.
        env = {**os.environ, "FOUNDRY_MODEL": rec.state["model"], "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
        try:
            proc = subprocess.run(
                run_command(script, args.corrected),
                cwd=script.parent,
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=args.timeout,
            )
            exit_code, stdout, stderr = proc.returncode, proc.stdout, proc.stderr
        except subprocess.TimeoutExpired as exc:
            stdout = exc.stdout if isinstance(exc.stdout, str) else ""
            stderr = f"Timed out after {args.timeout}s"
    record["latency_s"] = round(time.monotonic() - started, 1)
    record["exit_code"] = exit_code
    record["status"] = "completed" if exit_code is not None else "failed_or_unconfirmed"
    rec.write(f"{variant}/run{suffix}.stdout.txt", stdout)
    rec.write(f"{variant}/run{suffix}.stderr.txt", stderr)
    result = parse_result(stdout)
    record["result"] = result
    record["stderr_tail"] = redact(stderr[-1500:])
    dedupe = re.findall(r"stream_dedupe: dropped=(\d+) unmatched_replace=(\d+)", stderr)
    if dedupe:
        record["dedupe"] = {"dropped": int(dedupe[-1][0]), "unmatched_replace": int(dedupe[-1][1])}
    record.update(score(code, exit_code, result))
    rec.state[key] = record
    rec.save()
    rec.log("run", **{k: v for k, v in record.items() if k not in ("result", "stderr_tail")})
    return 0 if record["success"] else 1


def cmd_cleanup(args, rec: Recorder) -> int:
    if not args.confirm_cleanup:
        raise RuntimeError(
            "Cleanup deletes all versions of the recorded agent and the entire recorded skill. "
            "Review the recorded names and pass --confirm-cleanup."
        )
    project = project_client()
    client = project.get_openai_client()
    cleaned = []
    errors = []
    for conversation in rec.state.get("conversations", []):
        try:
            client.conversations.delete(conversation)
            cleaned.append(f"conversation {conversation}")
        except Exception as exc:
            errors.append(f"conversation {conversation}: {type(exc).__name__}: {exc}")
            rec.log("cleanup", target=conversation, error=f"{type(exc).__name__}: {exc}"[:300])
    names = dict.fromkeys(rec.state[f"agent_{v}"]["name"] for v in VARIANTS if rec.state.get(f"agent_{v}"))
    for name in names:
        try:
            project.agents.delete(name, force=True)
            cleaned.append(f"agent {name} (all versions)")
        except Exception as exc:
            errors.append(f"agent {name}: {type(exc).__name__}: {exc}")
            rec.log("cleanup", target=name, error=f"{type(exc).__name__}: {exc}"[:300])
    skill = rec.state.get("skill")
    if skill:
        try:
            project.beta.skills.delete(skill["name"])
            cleaned.append(f"skill {skill['name']}")
        except Exception as exc:
            errors.append(f"skill {skill['name']}: {type(exc).__name__}: {exc}")
            rec.log("cleanup", target=skill["name"], error=f"{type(exc).__name__}: {exc}"[:300])
    rec.state["cleanup"] = {"at": now(), "deleted": cleaned, "success": not errors, "errors": errors}
    rec.save()
    rec.log("cleanup", deleted=cleaned, errors=errors)
    return 1 if errors else 0


def tool_call_counts(items: list[dict]) -> dict:
    counts: dict[str, int] = {}
    for item in items:
        if item.get("type") == "function_call" and item.get("name"):
            counts[item["name"]] = counts.get(item["name"], 0) + 1
    return counts


def cleanup_summary(rec: Recorder) -> dict | None:
    cleanup = rec.state.get("cleanup")
    events_path = rec.out / "events.jsonl"
    if not cleanup or "errors" in cleanup or not events_path.exists():
        return cleanup
    events = [json.loads(line) for line in events_path.read_text("utf-8").splitlines() if line.strip()]
    ends = [i for i, event in enumerate(events) if event.get("phase") == "cleanup" and "deleted" in event]
    if not ends:
        return cleanup
    end = ends[-1]
    start = end
    while start and events[start - 1].get("phase") == "cleanup" and "deleted" not in events[start - 1]:
        start -= 1
    errors = [
        f"{event.get('target', 'unknown')}: {event['error']}"
        for event in events[start:end + 1] if event.get("error")
    ]
    return {**cleanup, "success": not errors, "errors": errors}


def hosted_summary(path: Path, expected_model: str | None) -> dict:
    state = json.loads(path.read_text(encoding="utf-8"))
    if state.get("model") != expected_model:
        raise ValueError("The hosted model does not match the recorded builder model.")
    versions, runs = state.get("versions") or {}, state.get("runs") or {}
    if not state.get("agent") or not state.get("toolbox") or not state.get("trigger"):
        raise ValueError("The hosted state is missing the agent, toolbox, or trigger.")
    summary = {
        "agent": state["agent"],
        "toolbox": state["toolbox"],
        "model": state["model"],
        "trigger": state["trigger"],
        "variants": {},
    }
    for variant in VARIANTS:
        version = versions.get(variant) or {}
        run = runs.get(variant) or {}
        result = run.get("result") or {}
        evidence = run.get("evidence") or {}
        facts = result.get("facts")
        draft = result.get("draft")
        final = result.get("final")
        if run.get("success") and not (
            run.get("status") == "completed"
            and run.get("requested_version") == run.get("served_version") == version.get("version")
            and run.get("response_id")
            and run.get("session_id")
            and run.get("returned_session_id") in (None, run.get("session_id"))
            and (run.get("agent_reference") or {}).get("version") == version.get("version")
            and result.get("participants") == ["Researcher", "Writer", "Editor"]
            and isinstance(facts, list)
            and len(facts) == 3
            and all(isinstance(item, str) and item.strip() for item in facts)
            and isinstance(draft, str) and 0 < len(draft.split()) <= 120
            and isinstance(final, str) and 0 < len(final.split()) <= 100
            and "\ufffd" not in json.dumps(result, ensure_ascii=False)
            and evidence.get("web_search_calls", 0) > 0
        ):
            raise ValueError(f"Hosted {variant} claims success without matching run evidence.")
        summary["variants"][variant] = {
            "version": version.get("version"),
            "source_sha256": version.get("source_sha256"),
            "status": run.get("status"),
            "success": run.get("success"),
            "started_at": run.get("started_at"),
            "latency_s": run.get("latency_s"),
            "requested_version": run.get("requested_version"),
            "served_version": run.get("served_version"),
            "response_id": run.get("response_id"),
            "session_id": run.get("session_id"),
            "web_search_calls": evidence.get("web_search_calls"),
            "participants": result.get("participants"),
            "facts": result.get("facts"),
            "draft": result.get("draft"),
            "final": result.get("final"),
            "error": run.get("error") or run.get("version_error"),
            "session_stopped": run.get("session_stopped"),
            "log_stream_note": run.get("log_stream_note"),
        }
    return summary


def cmd_export(args, rec: Recorder) -> int:
    prompt_bytes = Path(args.prompt).read_bytes()
    prompt_text = prompt_bytes.decode("utf-8")
    prompt_sha = __import__("hashlib").sha256(prompt_bytes).hexdigest()
    variants = {}
    for variant in VARIANTS:
        build = rec.state.get(f"build_{variant}", {})
        original = rec.state.get(f"run_{variant}", {})
        corrected = rec.state.get(f"run_{variant}_corrected")
        run = corrected or original
        code_path = rec.out / variant / "writers_room.py"
        code = code_path.read_text("utf-8") if code_path.exists() else ""
        items = build.get("output_items") or []
        variants[variant] = {
            "agent": rec.state.get(f"agent_{variant}", {}).get("name"),
            "agent_version": rec.state.get(f"agent_{variant}", {}).get("version"),
            "skills": rec.state.get(f"agent_{variant}", {}).get("definition", {}).get("skills"),
            "build": {
                "response_id": build.get("response_id"),
                "conversation_id": build.get("conversation_id"),
                "status": build.get("status"),
                "latency_s": build.get("latency_s"),
                "served_version": (build.get("served_agent") or {}).get("version"),
                "web_searches": sum(1 for item in items if item.get("type") == "web_search_call"),
                "tool_calls": tool_call_counts(items),
                "tokens": {k: (build.get("usage") or {}).get(k) for k in ("input_tokens", "output_tokens", "total_tokens")},
                "output_item_types": sorted({item.get("type") for item in items if item.get("type")}),
                "error": build.get("error"),
                "code_source": build.get("code_source"),
                "followed_output_format": build.get("followed_output_format"),
                "sandbox_shell_commands": sum(1 for item in items if item.get("type") == "shell_call"),
                "code_lines": len(code.splitlines()),
                "dependencies": re.findall(r'^#\s+"([^"]+)"', code, flags=re.M),
                "imports": sorted(set(re.findall(r"^\s*from\s+(agent_framework[\w.]*)\s+import", code, re.M))),
            },
            "run": {
                "corrected": bool(corrected),
                "started_at": run.get("started_at"),
                "exit_code": run.get("exit_code"),
                "latency_s": run.get("latency_s"),
                "success": run.get("success"),
                "checks": run.get("checks"),
                "dedupe": run.get("dedupe"),
                "participants": (run.get("result") or {}).get("participants"),
                "final": (run.get("result") or {}).get("final"),
                "error_tail": (run.get("stderr_tail") or "").strip().splitlines()[-3:] if not run.get("success") else [],
            },
            "original_run": {
                "started_at": original.get("started_at"),
                "exit_code": original.get("exit_code"),
                "latency_s": original.get("latency_s"),
                "success": original.get("success"),
                "error_tail": (original.get("stderr_tail") or "").strip().splitlines()[-3:],
            }
            if corrected
            else None,
        }
    corrected_any = any(rec.state.get(f"run_{v}_corrected") for v in VARIANTS)
    limitations = []
    if corrected_any:
        limitations = [
            "Neither generated app passed unaided: each original one-shot run exited 1 because the app's own "
            "collector appended the streamed deltas and then the framework's final full-text update.",
            "The corrected runs execute the unchanged generated code under a harness shim that drops that repeated "
            "update, with dependencies pinned to the versions the original runs resolved.",
            "One build and one corrected run per version; no repeated trials.",
            "The checks prove that the workflow ran three participants and returned final text; they do not grade "
            "writing quality.",
        ]
        lost = sum(str(v["run"].get("final") or "").count("\ufffd") for v in variants.values())
        if lost:
            limitations.append(
                f"{lost} non-ASCII characters in the captured final text were lost to the Windows pipe encoding "
                "and appear as U+FFFD; the harness now forces UTF-8 for later runs."
            )
    hosted_path = getattr(args, "hosted_state", None)
    hosted = hosted_summary(Path(hosted_path), rec.state.get("model")) if hosted_path else None
    if hosted:
        limitations.extend([
            "The hosted versions run generated code built separately by the Foundry Copilot-harness prompt agent; "
            "the hosted workflow does not build itself.",
            "Both hosted versions use the same adapter for Entra identity, Researcher web search, UTF-8 output, "
            "and streamed-update deduplication. The generated applications remain unchanged.",
            "One hosted response per version is not a reliability or quality comparison; a completed web_search "
            "call is not an independent assessment of its result.",
            "Hosted session log capture timed out after partial output. OpenAI Agents instrumentation reported a "
            "missing agents module; complete distributed traces were not established.",
        ])
    summary = {
        "model": rec.state.get("model"),
        "harness": "microsoft_copilot_preview",
        "tools": ["web_search"],
        "execution": {
            "builder": "foundry-copilot-harness",
            "workflow": "local",
            "hosted_workflow": "foundry-hosted" if hosted else "not_run",
        },
        "skill": {**(rec.state.get("skill") or {}), "source": rec.state.get("skill_source")},
        "prompt_sha256": rec.state.get("prompt_sha256"),
        "prompt": prompt_text if prompt_sha == rec.state.get("prompt_sha256") else None,
        "variants": variants,
        "hosted": hosted,
        "harness_fix": {"description": HARNESS_FIX, "dependencies": list(CORRECTED_DEPS)} if corrected_any else None,
        "limitations": limitations,
        "prior_build_attempts": [
            {k: attempt.get(k) for k in ("variant", "agent_version", "ok", "error")}
            for attempt in rec.state.get("prior_build_attempts", [])
        ],
        "cleanup": cleanup_summary(rec),
    }
    diagnosis = rec.out / "diagnosis.json"
    if diagnosis.exists():
        summary["diagnosis"] = json.loads(diagnosis.read_text("utf-8"))
    out = Path(args.export_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(redact(json.dumps(summary, indent=2, ensure_ascii=True)) + "\n", "utf-8")
    print(f"Wrote {out}")
    return 0


def main() -> int:
    from dotenv import load_dotenv

    load_dotenv(DECK / ".env", override=False)
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("phase", choices=["setup", "build", "extract", "run", "cleanup", "export"])
    parser.add_argument("--variant", choices=VARIANTS)
    parser.add_argument("--out", required=True, help="Fresh setup directory, reused by later phases.")
    parser.add_argument("--prompt", default=str(HERE / "prompt.md"))
    parser.add_argument("--model", default=os.environ.get("FOUNDRY_MODEL", "gpt-6-luna"))
    parser.add_argument("--agent-name", help="Fresh builder agent name; setup rejects existing names.")
    parser.add_argument("--skill-name", help="Fresh skill name; setup rejects existing names.")
    parser.add_argument("--skill-dir", help="Local copy of skills/agent-framework-builder-python.")
    parser.add_argument("--skill-source", default="", help="Provenance string, for example repo@sha:path.")
    parser.add_argument("--timeout", type=float, default=1800)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--corrected", action="store_true", help="Run the unchanged script through dedupe_runner.py.")
    parser.add_argument("--export-path", default=str(DEFAULT_EXPORT))
    parser.add_argument("--hosted-state", help="Include sanitized hosted-state.json in the exported summary.")
    parser.add_argument(
        "--confirm-cleanup", action="store_true",
        help="Confirm deletion of all versions of the recorded agent and the entire recorded skill.",
    )
    args = parser.parse_args()
    if args.phase in ("build", "extract", "run") and not args.variant:
        parser.error("--variant is required for build, extract, and run")
    if args.phase == "setup" and not all((args.skill_dir, args.agent_name, args.skill_name)):
        parser.error("--skill-dir, --agent-name, and --skill-name are required for setup")
    out = Path(args.out)
    if args.phase == "setup" and out.exists():
        parser.error("setup requires a fresh, nonexistent --out directory")
    if args.phase != "setup" and not (out / "state.json").is_file():
        parser.error("the experiment --out directory must contain state.json")
    rec = Recorder(out)
    handler = {"setup": cmd_setup, "build": cmd_build, "extract": cmd_extract, "run": cmd_run, "cleanup": cmd_cleanup, "export": cmd_export}
    return handler[args.phase](args, rec)


if __name__ == "__main__":
    raise SystemExit(main())
