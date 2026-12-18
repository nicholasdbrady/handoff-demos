"""Loopback-only, Freehand-inspired Python runner for slide 11."""

import json
import os
import re
import subprocess
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock
from urllib.parse import urlsplit

from azure.ai.projects import AIProjectClient
from azure.identity import AzureCliCredential
from openai import OpenAIError

PORT = 3141
IMAGE = "python:3.13-slim"
MAX_TURNS = 8
MAX_CONTEXT_BYTES = 64_000
MAX_TOOL_BYTES = 4_096
RUN_SECONDS = 105
BUSY = Lock()

RUNTIME = """You have one bash tool in an offline Python container. Use it however
you want; write scripts when useful. Commands appear on a slide, so prefer short,
readable scripts with lines under 56 characters. Files persist across commands,
shell state does not.
Your working history is transcript.json, a JSON array reloaded for every request.
You may shorten it, preserving unresolved calls, matching tool outputs and any facts
you still need. The host retains its own event log separately. Tool results include
the usage meter. The host limits time, output, context and number of model calls."""

TASK = """How much do we owe the vendor Northwind? invoices.csv lists every invoice;
corrections.csv lists amount corrections. Count only Northwind invoices that are
billed, not void. A correction replaces that invoice's amount; when an invoice
was corrected more than once, use the highest revision. Return only a JSON object
with total_cents (integer) and evidence (the exact four source row IDs that
establish the total: uncorrected invoice rows and the winning correction rows)."""

TOOL = {
    "type": "function",
    "name": "bash",
    "description": "Run a shell command or script in the offline workspace.",
    "parameters": {
        "type": "object",
        "properties": {
            "command": {"type": "string"},
            "timeout_s": {"type": "integer"},
        },
        "required": ["command", "timeout_s"],
        "additionalProperties": False,
    },
    "strict": True,
}

SEED = """from pathlib import Path
rows = ["id,vendor,status,cents"]
rows.extend(f"INV-{i},Vendor {i % 29},billed,{1000 + i % 78199}" for i in range(1, 18001))
rows.extend(["NW-1,Northwind,billed,125000", "NW-2,Northwind,billed,89000",
             "NW-3,Northwind,billed,18000", "NW-4,Northwind,billed,21000",
             "NW-5,Northwind,void,999999"])
Path("invoices.csv").write_text("\\n".join(rows) + "\\n")
Path("corrections.csv").write_text(
    "id,invoice_id,revision,cents\\nC1,NW-1,1,112000\\n"
    "C2,NW-1,2,100000\\nC3,NW-2,1,100750\\nC4,INV-5,1,999\\n"
)
"""

def grade(text):
    match = re.fullmatch(r"\s*```(?:json)?\s*(.*?)\s*```\s*", text, re.S)
    try:
        answer = json.loads(match[1] if match else text)
    except json.JSONDecodeError:
        return False, {}
    if not isinstance(answer, dict):
        return False, {}
    total = answer.get("total_cents")
    evidence = answer.get("evidence")
    shown = {
        "total_cents": total if type(total) is int else None,
        "evidence": [str(row)[:12] for row in evidence[:6]] if isinstance(evidence, list) else [],
    }
    passed = (
        total == 239750 and type(total) is int
        and isinstance(evidence, list)
        and all(isinstance(row, str) for row in evidence)
        and sorted(evidence) == ["C2", "C3", "NW-3", "NW-4"]
    )
    return passed, shown


def docker(args, *, data=None, timeout=12, check=True):
    return subprocess.run(
        ["docker", *args], input=data, capture_output=True, timeout=timeout, check=check
    )


def display_lines(text, lines=6, width=90):
    return "\n".join(line[:width] for line in text.strip().splitlines()[:lines])


def run_demo(client, model, emit):
    started = time.monotonic()
    container = f"handoff-freehand-{uuid.uuid4().hex[:12]}"
    def remaining():
        return RUN_SECONDS - (time.monotonic() - started)

    def execute(*args, **kwargs):
        return docker(["exec", "-i", container, *args], **kwargs)

    def save(history):
        execute("python", "-c",
                "import sys; from pathlib import Path; Path('transcript.json').write_bytes(sys.stdin.buffer.read())",
                data=json.dumps(history).encode())

    total = 0
    try:
        emit("status", message="Preparing the offline workspace")
        # No host paths, credential environment variables, or Docker socket enter the sandbox.
        docker([
            "run", "--pull=never", "--detach", "--name", container,
            "--network=none", "--read-only", "--cap-drop=ALL",
            "--security-opt=no-new-privileges", "--user=65534:65534",
            "--memory=192m", "--pids-limit=64", "--cpus=1",
            "--tmpfs=/work:rw,noexec,nosuid,nodev,size=24m,mode=1777",
            "--workdir=/work", IMAGE, "sleep", str(RUN_SECONDS + 15),
        ])
        execute("python", "-c", SEED)
        history = [{"role": "user", "content": TASK}]
        emit("status", message="Model chooses the next action")
        for turn in range(1, MAX_TURNS + 1):
            budget = remaining()
            if budget < 4:
                break
            if len(json.dumps(history).encode()) > MAX_CONTEXT_BYTES:
                emit("error", message="The working context hit the demo limit.")
                return
            response = client.with_options(timeout=min(25, budget), max_retries=0).responses.create(
                model=model, instructions=RUNTIME, input=history, tools=[TOOL],
                parallel_tool_calls=False, store=False, include=["reasoning.encrypted_content"],
                max_output_tokens=2200, reasoning={"effort": "low"},
            )
            if response.usage is None:
                emit("error", message="The provider did not return token usage.")
                return
            total += response.usage.input_tokens
            emit("turn", turn=turn, tokens=total)
            if response.status != "completed":
                emit("error", message="The model did not complete its response within the limit.")
                return
            calls = [item for item in response.output if item.type == "function_call"]
            if not calls:
                passed, answer = grade(response.output_text)
                emit("result", passed=passed, answer=answer, message=(
                    "Matches the host answer key" if passed else "Did not match the host answer key"
                ))
                return
            if len(calls) != 1 or calls[0].name != "bash":
                emit("error", message="The model requested an unsupported tool action.")
                return
            call = calls[0]
            args = json.loads(call.arguments)
            command = args["command"]
            limit = max(1, min(args["timeout_s"], 12, int(remaining()) - 2))
            history.extend(item.model_dump(mode="json", exclude_none=True) for item in response.output)
            save(history)
            emit("action", command=command.strip()[:4000])
            result = execute(
                "bash", "-c",
                'timeout -k 1 "$1" bash -c "$2" 2>&1 | head -c "$3"; exit "${PIPESTATUS[0]}"',
                "bash", str(limit), command, str(MAX_TOOL_BYTES),
                check=False, timeout=limit + 3,
            )
            output = result.stdout.decode("utf-8", errors="replace")
            emit("observation", message=display_lines(output) or f"Shell exit {result.returncode}")
            edited = execute(
                "timeout", "2", "head", "-c", str(MAX_CONTEXT_BYTES + 1), "transcript.json"
            ).stdout
            if len(edited) > MAX_CONTEXT_BYTES:
                emit("error", message="The edited transcript exceeded the demo limit.")
                return
            history = json.loads(edited)
            if not isinstance(history, list):
                emit("error", message="The edited transcript was not a message list.")
                return
            history.append({
                "type": "function_call_output", "call_id": call.call_id,
                "output": f"{output}\n[exit {result.returncode}; turn {turn}/{MAX_TURNS}; "
                          f"input {total} tokens; time left {max(0, int(remaining()))}s]",
            })
        emit("error", message="The run reached its time or turn limit without a verified answer.")
    finally:
        cleanup = docker(["rm", "-f", container], check=False)
        if cleanup.returncode and b"No such container" not in cleanup.stderr:
            print(f"Could not remove demo container {container}", flush=True)


def main():
    endpoint = os.environ.get("FOUNDRY_PROJECT_ENDPOINT", "")
    model = os.environ.get("FOUNDRY_MODEL", "")
    url = urlsplit(endpoint)
    if (url.scheme != "https" or not (url.hostname or "").endswith(".services.ai.azure.com")
            or url.username or url.password or not re.fullmatch(r"/api/projects/[^/]+/?", url.path)
            or url.query or url.fragment or not model):
        raise SystemExit("Set FOUNDRY_PROJECT_ENDPOINT and FOUNDRY_MODEL in the server terminal.")

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            if self.path != "/api/freehand/run":
                self.send_error(404)
                return
            if self.headers.get("X-Freehand-Demo") != "1" or self.headers.get("Content-Length", "0") != "0":
                self.send_error(403)
                return
            if not BUSY.acquire(blocking=False):
                self.send_error(409)
                return

            def emit(kind, **fields):
                self.wfile.write((json.dumps({"kind": kind, **fields}) + "\n").encode())
                self.wfile.flush()

            try:
                self.send_response(200)
                self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                try:
                    with (AzureCliCredential() as credential,
                          AIProjectClient(endpoint=endpoint, credential=credential) as project,
                          project.get_openai_client() as client):
                        run_demo(client, model, emit)
                except (OpenAIError, subprocess.SubprocessError, OSError, ValueError, KeyError) as error:
                    if isinstance(error, (BrokenPipeError, ConnectionResetError)):
                        return
                    status = getattr(error, "status_code", None)
                    code = f" (HTTP {status})" if isinstance(status, int) else ""
                    print(f"Freehand run stopped: {type(error).__name__}{code}", flush=True)
                    emit("error", message="Run stopped. Check the Python runner terminal.")
            except (BrokenPipeError, ConnectionResetError):
                pass
            finally:
                BUSY.release()

    with ThreadingHTTPServer(("127.0.0.1", PORT), Handler) as server:
        print(f"Freehand demo runner: loopback port {PORT}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
