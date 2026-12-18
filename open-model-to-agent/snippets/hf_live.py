"""Loopback-only adapter for slide 12: call an hf-azure deployment live.

The endpoint URL and key stay in this process: set OPENAI_BASE_URL and
OPENAI_API_KEY, or leave them empty and the adapter asks hf-azure for them
(AZURE_SUBSCRIPTION_ID and FOUNDRY_ACCOUNT_NAME). The browser picks one of two
allow-listed deployment names and receives the streamed reply as NDJSON.
Run it with `npm run live:hf` (reads .env).
"""

import json
import os
import subprocess
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock, Thread
from urllib.parse import parse_qs, urlsplit

from openai import APIError, APIStatusError, OpenAI

PORT = 3142
PROMPT = (
    "JSON: service, status, impact, action, evidence. Newest wins; flag "
    "conflicts; do not guess. Checkout recovering; search 12m -> 4m; "
    "payment duplicates."
)
DEPLOYMENTS = {
    "live": os.environ.get("HF_LIVE_DEPLOYMENT", "").strip() or "gemma-4-live",
    "backup": os.environ.get("HF_BACKUP_DEPLOYMENT", "").strip(),
}
# The runbook's pinned hf-azure 0.4.0; set HF_AZURE_CMD="hf azure" to use the installed extension.
PINNED = "hf-azure @ git+https://github.com/huggingface/hf-azure@3281edd9cda6ee5c304df9e8337b0873450f387d"
HF_AZURE = (os.environ["HF_AZURE_CMD"].split() if os.environ.get("HF_AZURE_CMD")
            else ["uv", "run", "--no-project", "--isolated", "--with", PINNED, "hf-azure"])
busy = Lock()
states = {name: "Checking…" for name in DEPLOYMENTS.values() if name}


def hf_json(*args):
    done = subprocess.run([*HF_AZURE, "microsoft-foundry", *args, "-o", "json"],
                          capture_output=True, text=True, timeout=120,
                          env={**os.environ, "HF_HUB_DISABLE_TELEMETRY": "1"})
    if done.returncode != 0:
        raise SystemExit(f"hf-azure {' '.join(args)} failed. Check AZURE_SUBSCRIPTION_ID, "
                         "FOUNDRY_ACCOUNT_NAME, and `az login`.")
    return json.loads(done.stdout)


def resolve_account():
    # Fetch the account endpoint and key once, in memory; they are never printed.
    if not os.environ.get("OPENAI_BASE_URL", "").strip():
        os.environ["OPENAI_BASE_URL"] = hf_json("accounts", "info")["openai_base_url"]
    if not os.environ.get("OPENAI_API_KEY", "").strip():
        os.environ["OPENAI_API_KEY"] = hf_json("accounts", "keys")["key1"]


def status(name):
    try:
        done = subprocess.run(
            [*HF_AZURE, "microsoft-foundry", "deployments", "status", name, "-o", "json"],
            capture_output=True, text=True, timeout=60,
            env={**os.environ, "HF_HUB_DISABLE_TELEMETRY": "1"},
        )
        state = json.loads(done.stdout).get("state") if done.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
        return "Unknown"
    if state:
        return state
    return "Not found" if "not found" in (done.stdout + done.stderr).lower() else "Unknown"


def poll():
    while True:
        for name in states:
            states[name] = status(name)
        time.sleep(15)


def chat(name, emit):
    started = time.monotonic()
    first = None
    with OpenAI(timeout=60.0, max_retries=0) as client:
        stream = client.chat.completions.create(
            model=name,
            messages=[{"role": "user", "content": PROMPT}],
            max_completion_tokens=300,
            stream=True,
        )
        for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                first = first or time.monotonic() - started
                emit("delta", text=chunk.choices[0].delta.content)
    emit("done", first_token_s=round(first or 0, 2), total_s=round(time.monotonic() - started, 2))


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, kind="application/json"):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _target(self):
        key = parse_qs(urlsplit(self.path).query).get("deployment", [""])[0]
        return DEPLOYMENTS.get(key)

    def do_GET(self):
        key = parse_qs(urlsplit(self.path).query).get("deployment", [""])[0]
        if urlsplit(self.path).path != "/api/hf/status" or key not in DEPLOYMENTS:
            return self._send(404, "{}")
        name = DEPLOYMENTS[key]
        self._send(200, json.dumps({"name": name, "state": states[name] if name else "Not set"}))

    def do_POST(self):
        if (urlsplit(self.path).path != "/api/hf/chat" or self.headers.get("X-Hf-Demo") != "1"
                or not (name := self._target())):
            return self._send(404, "{}")
        if not busy.acquire(blocking=False):
            return self._send(409, "{}")
        try:
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson")
            self.end_headers()

            def emit(kind, **fields):
                self.wfile.write((json.dumps({"kind": kind, **fields}) + "\n").encode())
                self.wfile.flush()

            emit("start", name=name)
            try:
                chat(name, emit)
            except APIStatusError as error:
                emit("error", message=f"{name} answered HTTP {error.status_code}.")
            except APIError as error:
                emit("error", message=f"{name} call failed ({type(error).__name__}).")
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            busy.release()

    def log_message(self, *args):
        pass


def main():
    resolve_account()
    Thread(target=poll, daemon=True).start()
    with ThreadingHTTPServer(("127.0.0.1", PORT), Handler) as server:
        print(f"hf-azure live adapter: loopback port {PORT}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
