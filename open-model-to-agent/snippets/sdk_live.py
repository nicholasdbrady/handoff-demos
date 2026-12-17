"""Loopback-only adapter for the SDK desk (slides 14-18): run each update live.

Each run executes the code on its slide against the project in
FOUNDRY_PROJECT_ENDPOINT (Azure CLI sign-in) or, for snapshot hooks and
Routines, the snippet itself on this machine. Cloud runs use disposable names
and delete what they create. The browser receives progress lines as NDJSON.
"""

import json
import os
import queue
import re
import subprocess
import sys
import threading
import time
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import URLError
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request, urlopen

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import SkillInlineContent
from azure.core.credentials import AccessToken
from azure.core.exceptions import AzureError, HttpResponseError
from azure.identity import AzureCliCredential, InteractiveBrowserCredential

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from egress_rules import graph, hosted_agent  # noqa: E402  (the rule shown on slide 16)

PORT = 3143
SNAPSHOT_PORT = 8098
ENDPOINT = os.environ.get("FOUNDRY_PROJECT_ENDPOINT", "")
BUSY = threading.Lock()


class CliCredential:
    """One Azure CLI sign-in for every run, cached in memory and kept warm.

    A fresh AzureCliCredential starts `az` on every request with a 10 s limit;
    after a long idle `az` can exceed that while it refreshes its own token.
    """

    def __init__(self):
        self._cli = AzureCliCredential(process_timeout=60)
        self._tokens = {}
        self._lock = threading.Lock()

    def get_token_info(self, *scopes, options=None):
        with self._lock:
            token = self._tokens.get(scopes)
            if not token or token.expires_on - time.time() < 300:
                token = self._tokens[scopes] = self._cli.get_token_info(*scopes)
            return token

    def get_token(self, *scopes, **kwargs):
        info = self.get_token_info(*scopes)
        return AccessToken(info.token, info.expires_on)

    def keep_warm(self):
        while True:
            for scopes in list(self._tokens) or [("https://ai.azure.com/.default",)]:
                try:
                    self.get_token_info(*scopes)
                except AzureError as error:
                    print(f"Azure CLI sign-in check failed: {type(error).__name__}. Run `az login`.",
                          flush=True)
            time.sleep(600)


CREDENTIAL = CliCredential()
CHILDREN = {
    "snapshot": ("snapshot_hooks.py", [
        "azure-ai-agentserver-responses==2.4.0", "azure-ai-agentserver-core==2.3.0",
        "azure-ai-projects==2.11.0", "azure-identity"]),
    "routines": ("routines_mention.py", ["microsoft-agents-activity==1.10.0", "pyjwt"]),
}
warm = {name: "Preparing" for name in CHILDREN}


def uv(script, pins, args=()):
    command = ["uv", "run", "--no-project", "--python", "3.13"]
    for pin in pins:
        command += ["--with", pin]
    return [*command, *args, str(HERE / script)] if script else [*command, *args]


def warm_up():
    for name, (script, pins) in CHILDREN.items():
        done = subprocess.run(uv(None, pins, ["python", "-c", "pass"]),
                              capture_output=True, timeout=300, check=False)
        warm[name] = "Ready" if done.returncode == 0 else "Install failed"


def missing(*names):
    return [n for n in names if not os.environ.get(n, "").strip()]


def status(demo):
    if demo in CHILDREN:
        if demo == "snapshot" and missing("FOUNDRY_PROJECT_ENDPOINT"):
            return False, "Set FOUNDRY_PROJECT_ENDPOINT"
        return warm[demo] == "Ready", warm[demo]
    need = {"skills": [], "egress": ["FOUNDRY_AGENT_CONTAINER_IMAGE"],
            "oauth": ["FOUNDRY_AGENT_NAME", "FOUNDRY_OAUTH_CONNECTION_NAME"]}[demo]
    gaps = missing("FOUNDRY_PROJECT_ENDPOINT", *need)
    return (False, "Set " + ", ".join(gaps)) if gaps else (True, "Ready")


def headers_seen():
    seen = []

    def hook(pipeline_request):
        seen.append(pipeline_request.http_request.headers.get("Foundry-Features", ""))
    return seen, hook


def cleanup(emit, label, delete):
    try:
        delete()
        emit("line", text=label)
    except AzureError as error:
        print(f"Cleanup failed ({label}): {type(error).__name__}", flush=True)
        emit("line", text=f"cleanup failed: {label}", tone="warn")


def demo_skills(emit):
    name = f"product-support-{uuid.uuid4().hex[:6]}"
    seen, hook = headers_seen()
    with AIProjectClient(ENDPOINT, CREDENTIAL) as project:
        try:
            content = SkillInlineContent(
                description="Answer product support questions.",
                instructions="Answer briefly and cite the article.")
            first = project.skills.create(name=name, inline_content=content, raw_request_hook=hook)
            emit("line", text=f"skills.create {name} -> v{first.version}")
            content.instructions += " Offer one next step."
            second = project.skills.create(
                name=name, inline_content=content, default=True, raw_request_hook=hook)
            emit("line", text=f"edit instructions, default=True -> v{second.version}")
            versions = sorted(v.version for v in project.skills.list_versions(name))
            default = project.skills.get(name).default_version
            emit("line", text=f"versions {', '.join(versions)} · default v{default}", tone="ok")
            preview = [h for h in seen if h]
            emit("line", tone="ok" if not preview else "warn",
                 text="Foundry-Features header: not sent (GA)" if not preview
                 else f"Foundry-Features header: {preview[0]}")
        finally:
            cleanup(emit, f"skills.delete {name}", lambda: project.skills.delete(name))


def demo_egress(emit):
    name = f"handoff-egress-{uuid.uuid4().hex[:6]}"
    seen, hook = headers_seen()
    image = os.environ["FOUNDRY_AGENT_CONTAINER_IMAGE"]
    body = hosted_agent(image).as_dict()
    rule = body["egress_policy"]["credential_rules"][0]
    hosts = [m["host"] for d in rule["destinations"] for m in d["match"]]
    emit("line", text=f"rule {rule['name']} · {rule['mode']} · identity {rule['identity']}")
    emit("line", text=f"token added only for {', '.join(hosts)}", tone="ok")
    emit("line", text=f"protocol responses {body['protocol_versions'][0]['version']}")
    with AIProjectClient(ENDPOINT, CREDENTIAL, allow_preview=True) as project:
        made = None
        try:
            try:
                made = project.agents.create_version(
                    agent_name=name, definition=hosted_agent(image), raw_request_hook=hook)
            except HttpResponseError as error:
                if "not enabled for this subscription" not in str(error):
                    raise
                feature = next((f for h in seen for f in h.split(",") if "Egress" in f), "none")
                emit("line", text=f"sent Foundry-Features: {feature.strip()}")
                print(f"egress gated: {error.message}", flush=True)
                emit("line", tone="warn", text="service 400: credential rules not enabled")
                emit("line", tone="warn", text="for this subscription (preview gate)")
                return
            emit("line", text=f"create_version {name} -> v{made.version}")
            feature = next((f for h in seen for f in h.split(",") if "Egress" in f), "none")
            emit("line", text=f"sent Foundry-Features: {feature.strip()}")
            stored = project.agents.get_version(name, made.version).as_dict()
            saved = stored["definition"]["egress_policy"]["credential_rules"][0]
            emit("line", text=f"stored rule {saved['name']} · {saved['mode']}",
                 tone="ok" if saved["mode"] == graph.mode else "warn")
        finally:
            if made:
                cleanup(emit, f"agents.delete {name}",
                        lambda: project.agents.delete(name, force=True))


def demo_oauth(emit):
    agent = os.environ["FOUNDRY_AGENT_NAME"]
    conn = os.environ["FOUNDRY_OAUTH_CONNECTION_NAME"]
    with AIProjectClient(ENDPOINT, CREDENTIAL) as project:
        details = project.agents.get(agent).as_dict()
        blueprint = (os.environ.get("AGENT_BLUEPRINT_CLIENT_ID")
                     or (details.get("blueprint") or {}).get("client_id"))
        emit("line", text=f"agent {agent} · Blueprint {'found' if blueprint else 'missing'}",
             tone="ok" if blueprint else "warn")
        kind = getattr(project.connections.get(conn).credentials, "type", "unknown")
        emit("line", text=f"connection {conn} · {kind}", tone="ok" if kind == "OAuth2" else "warn")
    gaps = missing("AZURE_TENANT_ID", "CLIENT_APP_ID")
    if not blueprint or gaps:
        print("oauth stopped before user sign-in: set " + ", ".join(gaps or ["a Blueprint"]),
              flush=True)
        emit("line", tone="warn", text="user sign-in: set " + ", ".join(gaps or ["a Blueprint"]))
        emit("line", tone="warn", text="stopped before get_authorization")
        return
    user = InteractiveBrowserCredential(tenant_id=os.environ["AZURE_TENANT_ID"],
                                        client_id=os.environ["CLIENT_APP_ID"],
                                        redirect_uri="http://localhost")
    scope = f"api://{blueprint}/access_agent"
    with AIProjectClient(ENDPOINT, user, credential_scopes=[scope]) as project:
        auth = project.agents.get_authorization(agent, conn)
        emit("line", text=f"get_authorization -> {auth.status}",
             tone="ok" if auth.status == "authorized" else "warn")
        if auth.status == "authorization_required":
            grant = project.agents.grant_authorization(agent, conn)
            webbrowser.open(grant.url)  # never print or log the link
            emit("line", text="grant_authorization -> consent page opened", tone="ok")


def child_lines(process, sink):
    # The host also writes OpenTelemetry console records; forward only the hook lines.
    for raw in process.stdout:
        line = raw.decode("utf-8", errors="replace").rstrip()
        if line.startswith(("open_clients:", "close_clients:")):
            sink.put(line)


def drain(sink, emit, wait=0.6):
    deadline = time.monotonic() + wait
    while time.monotonic() < deadline:
        try:
            emit("line", text=sink.get(timeout=0.1), tone="ok")
        except queue.Empty:
            pass


def post(path, body):
    request = Request(f"http://127.0.0.1:{SNAPSHOT_PORT}{path}", data=json.dumps(body).encode(),
                      headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(request, timeout=20) as response:
        return response.status, json.loads(response.read() or b"{}")


def stop_tree(process):
    if process.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                       capture_output=True, check=False)
    else:
        process.kill()
    process.wait(timeout=10)


def demo_snapshot(emit):
    script, pins = CHILDREN["snapshot"]
    env = {**os.environ, "AGENT_HOST": "127.0.0.1", "PORT": str(SNAPSHOT_PORT),
           "PYTHONUNBUFFERED": "1"}
    emit("line", text=f"start snapshot_hooks.py on 127.0.0.1:{SNAPSHOT_PORT}")
    process = subprocess.Popen(uv(script, pins), stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, env=env)
    sink = queue.Queue()
    threading.Thread(target=child_lines, args=(process, sink), daemon=True).start()
    try:
        for _ in range(120):
            try:
                with urlopen(f"http://127.0.0.1:{SNAPSHOT_PORT}/readiness", timeout=1):
                    break
            except (URLError, OSError):
                if process.poll() is not None:
                    raise RuntimeError("The hosted-agent process exited during startup.")
                time.sleep(0.5)
        else:
            raise RuntimeError("The hosted-agent process did not become ready.")
        drain(sink, emit, 0.2)
        emit("line", text="GET /readiness -> healthy")
        _, reply = post("/responses", {"input": "Where is order 1042?"})
        emit("line", text=f"POST /responses -> {reply.get('status')}")
        code, _ = post("/_agent/before-snapshot", {})
        emit("line", text=f"POST /_agent/before-snapshot -> {code}")
        drain(sink, emit)
        session = {"session_id": "demo-session", "restore_id": uuid.uuid4().hex}
        code, _ = post("/_agent/after-restore", {"session_context": session})
        emit("line", text=f"POST /_agent/after-restore -> {code}")
        drain(sink, emit)
        _, reply = post("/responses", {"input": "Where is order 1042?"})
        emit("line", text=f"POST /responses -> {reply.get('status')} (fresh clients)", tone="ok")
    finally:
        stop_tree(process)


def demo_routines(emit):
    script, pins = CHILDREN["routines"]
    done = subprocess.run(uv(script, pins), capture_output=True, timeout=120, check=False)
    if done.returncode:
        raise RuntimeError("routines_mention.py exited with an error.")
    for line in done.stdout.decode().splitlines():
        emit("line", text=line, tone="ok" if line.endswith("-> routed") else "info")


DEMOS = {"skills": demo_skills, "egress": demo_egress, "oauth": demo_oauth,
         "snapshot": demo_snapshot, "routines": demo_routines}


class Handler(BaseHTTPRequestHandler):
    def _json(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _demo(self):
        name = parse_qs(urlsplit(self.path).query).get("demo", [""])[0]
        return name if name in DEMOS else None

    def do_GET(self):
        if urlsplit(self.path).path != "/api/sdk/status" or not (demo := self._demo()):
            return self._json(404, {})
        ready, note = status(demo)
        self._json(200, {"ready": ready, "note": note})

    def do_POST(self):
        demo = self._demo()
        if (urlsplit(self.path).path != "/api/sdk/run" or not demo
                or self.headers.get("X-Sdk-Demo") != "1"):
            return self._json(404, {})
        if not status(demo)[0]:
            return self._json(409, {})
        if not BUSY.acquire(blocking=False):
            return self._json(429, {})
        try:
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()

            def emit(kind, **fields):
                self.wfile.write((json.dumps({"kind": kind, **fields}) + "\n").encode())
                self.wfile.flush()

            started = time.monotonic()
            emit("start", demo=demo)
            try:
                DEMOS[demo](emit)
                emit("done", total_s=round(time.monotonic() - started, 1))
            except (AzureError, RuntimeError, OSError, KeyError, subprocess.SubprocessError) as error:
                if isinstance(error, (BrokenPipeError, ConnectionResetError)):
                    raise
                code = getattr(error, "status_code", None)
                detail = getattr(getattr(error, "error", None), "code", None)
                print(f"{demo} run stopped: {type(error).__name__} {code or ''} "
                      f"{getattr(error, 'message', '')}", flush=True)
                message = str(error) if isinstance(error, RuntimeError) else (
                    f"{type(error).__name__}{f' (HTTP {code})' if code else ''}"
                    f"{f' · {detail}' if detail else ''}. Check the sdk_live.py terminal.")
                emit("error", message=message)
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            BUSY.release()

    def log_message(self, *args):
        pass


def main():
    url = urlsplit(ENDPOINT)
    if ENDPOINT and (url.scheme != "https" or not (url.hostname or "").endswith(".services.ai.azure.com")
                     or not re.fullmatch(r"/api/projects/[^/]+/?", url.path)):
        raise SystemExit("FOUNDRY_PROJECT_ENDPOINT must be an https://<account>.services.ai.azure.com/api/projects/<project> URL.")
    threading.Thread(target=warm_up, daemon=True).start()
    if ENDPOINT:
        threading.Thread(target=CREDENTIAL.keep_warm, daemon=True).start()
    with ThreadingHTTPServer(("127.0.0.1", PORT), Handler) as server:
        print(f"SDK desk live adapter: loopback port {PORT}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
