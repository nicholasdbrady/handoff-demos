"""Deploy and invoke two versions of one hosted writers-room agent.

The output directory and agent name must be new. A recorded or uncertain
invocation is never retried automatically.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import secrets
import sys
import time
import zipfile
from datetime import timedelta
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
DEMO = HERE.parent
sys.path.insert(0, str(DEMO))

from compare import now, redact  # noqa: E402

TRIGGER = "Run the writers room for: Why lighthouses still matter in the age of GPS"
VARIANTS = ("baseline", "skill")
RESULT_PREFIX = "WRITERS_ROOM_RESULT="
EVIDENCE_PREFIX = "HOSTED_EVIDENCE="


def archive_for(variant: str, source_dir: Path = DEMO / "evidence") -> bytes:
    if variant not in VARIANTS:
        raise ValueError(f"Unknown variant: {variant}")
    files = {
        "main.py": HERE / "main.py",
        "requirements.txt": HERE / "requirements.txt",
        "stream_dedupe.py": DEMO / "stream_dedupe.py",
        "writers_room.py": source_dir / variant / "writers_room.py",
    }
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, path in files.items():
            archive.writestr(name, path.read_bytes())
    return buffer.getvalue()


class Recorder:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.state_path = path / "hosted-state.json"
        self.state: dict[str, Any] = (
            json.loads(self.state_path.read_text(encoding="utf-8")) if self.state_path.exists() else {}
        )

    def save(self) -> None:
        tmp = self.state_path.with_suffix(".tmp")
        tmp.write_text(redact(json.dumps(self.state, indent=2, ensure_ascii=False, default=str)), encoding="utf-8")
        tmp.replace(self.state_path)

    def write(self, name: str, text: str) -> None:
        (self.path / name).write_text(redact(text), encoding="utf-8")

    def log(self, message: str) -> None:
        line = redact(f"{now()} {message}")
        with (self.path / "events.log").open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")
        print(line, flush=True)


def project_client():
    from azure.ai.projects import AIProjectClient
    from azure.identity import AzureCliCredential

    return AIProjectClient(
        endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        credential=AzureCliCredential(),
        allow_preview=True,
        retry_total=0,
        connection_timeout=10,
        read_timeout=90,
    )


def definition(model: str, toolbox: str):
    from azure.ai.projects.models import (
        CodeConfiguration,
        HostedAgentDefinition,
        ProtocolVersionRecord,
        SessionConfiguration,
    )

    return HostedAgentDefinition(
        cpu="0.5",
        memory="1Gi",
        code_configuration=CodeConfiguration(
            runtime="python_3_13",
            entry_point=["python", "main.py"],
            dependency_resolution="remote_build",
        ),
        protocol_versions=[ProtocolVersionRecord(protocol="responses", version="2.0.0")],
        session_configuration=SessionConfiguration(idle_timeout_seconds=timedelta(seconds=120)),
        environment_variables={
            "AZURE_AI_MODEL_DEPLOYMENT_NAME": model,
            "TOOLBOX_NAME": toolbox,
            "PYTHONNOUSERSITE": "1",
            "PYTHONUTF8": "1",
        },
    )


def status_value(value: Any) -> str:
    return str(getattr(value, "value", value))


def deploy_versions(project: Any, rec: Recorder, timeout: int) -> int:
    source_dir = Path(rec.state.get("source_dir") or DEMO / "evidence")
    for variant in VARIANTS:
        item = rec.state["versions"].get(variant)
        try:
            if item:
                if not item.get("version"):
                    raise RuntimeError("A prior create is unconfirmed; inspect it before any further mutation.")
                current = project.agents.get_version(rec.state["agent"], item["version"])
                item["status"] = status_value(current.status)
                if current.get("error"):
                    item["error"] = current.get("error")
                if item["status"] == "active":
                    uploaded = b"".join(
                        project.agents.download_code(rec.state["agent"], agent_version=item["version"])
                    )
                    if hashlib.sha256(uploaded).hexdigest() != item["source_sha256"]:
                        raise RuntimeError("The deployed source hash does not match the recorded upload.")
                    with zipfile.ZipFile(io.BytesIO(uploaded)) as deployed, zipfile.ZipFile(
                        io.BytesIO(archive_for(variant, source_dir))
                    ) as local:
                        if set(deployed.namelist()) != set(local.namelist()) or any(
                            deployed.read(name) != local.read(name) for name in local.namelist()
                        ):
                            raise RuntimeError("The deployed source differs from the current local source.")
                    rec.save()
                    rec.log(f"deploy {variant}: verified existing version {item['version']}")
                    continue
            else:
                payload = archive_for(variant, source_dir)
                sha = hashlib.sha256(payload).hexdigest()
                item = {"status": "create_pending", "source_sha256": sha}
                rec.state["versions"][variant] = item
                rec.save()
                rec.log(f"deploy {variant}: submitting source")
                created = project.agents.create_version_from_code(
                    agent_name=rec.state["agent"],
                    definition=definition(rec.state["model"], rec.state["toolbox"]),
                    code=("agent-code.zip", payload, "application/zip"),
                    code_zip_sha256=sha,
                    description=f"Writers room comparison: {variant}",
                )
                item.update(version=str(created.version), status=status_value(created.status))
                rec.save()

            deadline = time.monotonic() + timeout
            while item["status"] not in ("active", "failed"):
                if time.monotonic() >= deadline:
                    raise TimeoutError("Version did not become active within the deployment timeout.")
                time.sleep(5)
                current = project.agents.get_version(rec.state["agent"], item["version"])
                item["status"] = status_value(current.status)
                if current.get("error"):
                    item["error"] = current.get("error")
                rec.save()
            rec.log(f"deploy {variant}: version {item['version']} {item['status']}")
            if item["status"] != "active":
                raise RuntimeError(f"Version provisioning failed: {item.get('error', 'no error details')}")
        except Exception as exc:
            if item is not None:
                item["error"] = redact(f"{type(exc).__name__}: {exc}")
                if item["status"] == "create_pending":
                    item["status"] = "create_failed_or_unconfirmed"
            rec.save()
            rec.log(f"deploy {variant}: {type(exc).__name__}: {exc}")
            return 1
    return 0


def deploy(args: argparse.Namespace) -> int:
    from azure.core.exceptions import ResourceNotFoundError

    args.out.mkdir(parents=True, exist_ok=False)
    rec = Recorder(args.out)
    rec.state = {
        "agent": args.agent_name,
        "toolbox": args.toolbox_name,
        "model": args.model,
        "created_at": now(),
        "trigger": TRIGGER,
        "source_dir": str(Path(getattr(args, "source_dir", DEMO / "evidence")).resolve()),
        "versions": {},
        "runs": {},
    }
    rec.save()
    with project_client() as project:
        try:
            project.agents.get(args.agent_name)
        except ResourceNotFoundError:
            pass
        else:
            raise RuntimeError("The agent name already exists; choose a fresh name.")
        return deploy_versions(project, rec, args.timeout)


def resume_deploy(args: argparse.Namespace) -> int:
    rec = Recorder(args.out)
    if not rec.state or rec.state.get("runs"):
        raise RuntimeError("A deployment state without hosted run attempts is required.")
    with project_client() as project:
        return deploy_versions(project, rec, args.timeout)


def parse_marker(text: str, prefix: str) -> dict[str, Any] | None:
    matches = [line[len(prefix):] for line in text.splitlines() if line.startswith(prefix)]
    if len(matches) != 1:
        return None
    value = json.loads(matches[0])
    return value if isinstance(value, dict) else None


def collect_logs(project: Any, rec: Recorder, variant: str, version: str, session_id: str) -> None:
    chunks: list[bytes] = []
    try:
        stream = project.agents.get_session_log_stream(
            rec.state["agent"], version, session_id, connection_timeout=10, read_timeout=4
        )
        for chunk in stream:
            chunks.append(chunk)
            if sum(map(len, chunks)) >= 128_000:
                break
    except Exception as exc:
        rec.state["runs"][variant]["log_stream_note"] = redact(f"{type(exc).__name__}: {exc}")
    if chunks:
        rec.write(f"{variant}.hosted-logs.txt", b"".join(chunks).decode("utf-8", errors="replace"))


def run(args: argparse.Namespace) -> int:
    from azure.ai.projects.models import (
        AgentEndpointConfig,
        FixedRatioVersionSelectionRule,
        VersionRefIndicator,
        VersionSelector,
    )

    rec = Recorder(args.out)
    variant = args.variant
    if not rec.state or variant in rec.state["runs"]:
        raise RuntimeError("No deployment state or this variant has already been attempted.")
    version = rec.state["versions"][variant]
    if version["status"] != "active":
        raise RuntimeError("The requested hosted version is not active.")

    with project_client() as project:
        routed = project.agents.update_details(
            rec.state["agent"],
            agent_endpoint=AgentEndpointConfig(
                version_selector=VersionSelector(
                    version_selection_rules=[
                        FixedRatioVersionSelectionRule(agent_version=version["version"], traffic_percentage=100)
                    ]
                )
            ),
        ).as_dict()
        selector = ((routed.get("agent_endpoint") or {}).get("version_selector") or {}).get("version_selection_rules")
        if not selector or selector[0].get("agent_version") != version["version"] or selector[0].get("traffic_percentage") != 100:
            raise RuntimeError("Could not verify the version endpoint route.")

        record: dict[str, Any] = {
            "setup_started_at": now(),
            "status": "session_create_pending",
            "requested_version": version["version"],
            "endpoint_route": selector,
            "session_id": f"writers-room-{variant}-{secrets.token_hex(6)}",
        }
        rec.state["runs"][variant] = record
        rec.save()
        session_id = record["session_id"]
        started = None
        received_response = False
        try:
            session = project.agents.create_session(
                rec.state["agent"],
                version_indicator=VersionRefIndicator(agent_version=version["version"]),
                agent_session_id=session_id,
            )
            if session.get("agent_session_id") != session_id:
                raise RuntimeError("The created session ID did not match the requested ID.")
            deadline = time.monotonic() + args.timeout
            while status_value(session.get("status")) not in ("active", "failed", "deleted", "expired"):
                if time.monotonic() >= deadline:
                    raise TimeoutError("The hosted session did not become active within the timeout.")
                time.sleep(2)
                session = project.agents.get_session(rec.state["agent"], session_id)
            session_status = status_value(session.get("status"))
            record["session_status_before_run"] = session_status
            if session_status != "active":
                raise RuntimeError(f"The hosted session did not become active: {session_status}.")
            if (session.get("version_indicator") or {}).get("agent_version") != version["version"]:
                raise RuntimeError("The hosted session was not pinned to the requested version.")

            record.update(status="invocation_pending", started_at=now())
            rec.save()
            rec.log(f"run {variant}: sending the one measured request to version {version['version']}")
            started = time.monotonic()
            with project.get_openai_client(agent_name=rec.state["agent"], timeout=args.timeout, max_retries=0) as client:
                raw = client.responses.with_raw_response.create(
                    input=TRIGGER, store=False, extra_body={"agent_session_id": session_id}
                )
                response = raw.parse()
            received_response = True
            payload = response.model_dump()
            text = response.output_text or ""
            returned_session = payload.get("agent_session_id") or raw.headers.get("x-agent-session-id")
            record.update(
                status=payload.get("status"),
                response_id=payload.get("id"),
                agent_reference=payload.get("agent_reference"),
                returned_session_id=returned_session,
            )
            rec.write(f"{variant}.hosted-response.json", json.dumps(payload, indent=2, ensure_ascii=False, default=str))
            rec.write(f"{variant}.hosted-output.txt", text)
            result = parse_marker(text, RESULT_PREFIX)
            evidence = parse_marker(text, EVIDENCE_PREFIX)
            record.update(
                result=result,
                evidence=evidence,
            )
            record["success"] = bool(
                payload.get("status") == "completed"
                and result
                and evidence
                and evidence.get("web_search_calls", 0) > 0
                and (returned_session is None or returned_session == session_id)
            )
        except Exception as exc:
            record.update(
                status=(
                    "invalid_response" if received_response
                    else "failed_or_unconfirmed" if started is not None
                    else "session_setup_failed_or_unconfirmed"
                ),
                success=False,
                error=redact(f"{type(exc).__name__}: {exc}"),
            )
        finally:
            if started is not None:
                record["latency_s"] = round(time.monotonic() - started, 1)
            try:
                session = project.agents.get_session(rec.state["agent"], session_id)
                record["served_version"] = (session.get("version_indicator") or {}).get("agent_version")
            except Exception as exc:
                record["session_lookup_error"] = redact(f"{type(exc).__name__}: {exc}")
            try:
                collect_logs(project, rec, variant, version["version"], session_id)
            except Exception as exc:
                record["log_stream_note"] = redact(f"{type(exc).__name__}: {exc}")
            finally:
                try:
                    project.agents.stop_session(rec.state["agent"], session_id)
                    record["session_stopped"] = True
                except Exception as exc:
                    record["session_stop_error"] = redact(f"{type(exc).__name__}: {exc}")
            rec.save()
        if record.get("served_version") != version["version"]:
            record["success"] = False
            record["version_error"] = "The served version could not be verified against the requested version."
            rec.save()
        rec.log(
            f"run {variant}: status={record['status']} success={record.get('success')} "
            f"served_version={record.get('served_version')} response={record.get('response_id')}"
        )
        return 0 if record.get("success") else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    deploy_parser = sub.add_parser("deploy")
    deploy_parser.add_argument("--out", type=Path, required=True)
    deploy_parser.add_argument("--agent-name", required=True)
    deploy_parser.add_argument("--toolbox-name", required=True)
    deploy_parser.add_argument("--model", default="gpt-6-luna")
    deploy_parser.add_argument(
        "--source-dir", type=Path, default=DEMO / "evidence",
        help="Directory containing baseline/writers_room.py and skill/writers_room.py.",
    )
    deploy_parser.add_argument("--timeout", type=int, default=900)
    resume_parser = sub.add_parser("resume-deploy")
    resume_parser.add_argument("--out", type=Path, required=True)
    resume_parser.add_argument("--timeout", type=int, default=900)
    run_parser = sub.add_parser("run")
    run_parser.add_argument("--out", type=Path, required=True)
    run_parser.add_argument("--variant", choices=VARIANTS, required=True)
    run_parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args()
    if args.command == "deploy":
        return deploy(args)
    if args.command == "resume-deploy":
        return resume_deploy(args)
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
