import os

from openai import APIError, APIStatusError, OpenAI

required = ("OPENAI_BASE_URL", "OPENAI_API_KEY", "HF_DEPLOYMENT_NAME")
missing = [name for name in required if not os.environ.get(name, "").strip()]
if missing:
    raise SystemExit(f"Set these variables off-screen: {', '.join(missing)}")

try:
    with OpenAI(timeout=45.0, max_retries=0) as client:
        reply = client.chat.completions.create(
            model=os.environ["HF_DEPLOYMENT_NAME"],
            messages=[{"role": "user", "content": "Group words by their first letter in Python."}],
            max_completion_tokens=512,
        )
except APIStatusError as error:
    raise SystemExit(f"Chat Completions failed (HTTP {error.status_code}).") from None
except APIError as error:
    raise SystemExit(f"Chat Completions failed ({type(error).__name__}).") from None

if not reply.choices:
    raise SystemExit("Chat Completions returned no choices.")
choice = reply.choices[0]
text = choice.message.content
if choice.finish_reason != "stop" or not text or not text.strip():
    raise SystemExit(f"No complete text reply (finish reason: {choice.finish_reason}).")
print(text)
