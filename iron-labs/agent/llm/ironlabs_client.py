"""Async LLM client for the Iron Labs Refinery API.

Implements BOTH protocols so we can flip via env without rewriting code:

  IRONLABS_PROTOCOL=refinery   (default) - per official docs
      POST {BASE}/completions
      Body: {messages:[{role, content:[{type,text}]}], models:[...], stream, temperature, maxTokens}
      Response: { message: { content: [{type:"text", text:"..."}] } }

  IRONLABS_PROTOCOL=slm        - the URL the baseline file uses
      POST {BASE}/slm/completions
      Body: {model, messages:[{role, content:"string"}], temperature, max_tokens}
      Response: OpenAI-shape { choices:[{message:{content:"..."}}] }

Default BASE = https://chat.ironlabs.ai/api/v1   (override via IRONLABS_BASE_URL)
"""
import asyncio
import json
import os
import time
import uuid
from typing import Optional

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from agent import config

# ---- knobs ----
PROTOCOL = os.getenv("IRONLABS_PROTOCOL", "refinery")  # refinery | slm
BASE_URL = os.getenv("IRONLABS_BASE_URL", "https://chat.ironlabs.ai/api/v1").rstrip("/")

_semaphore: Optional[asyncio.Semaphore] = None
_client: Optional[httpx.AsyncClient] = None


def _get_semaphore():
    global _semaphore
    if _semaphore is None:
        _semaphore = asyncio.Semaphore(config.CONCURRENT_REQUESTS)
    return _semaphore


def _get_http():
    global _client
    if _client is None:
        _client = httpx.AsyncClient(timeout=config.TIMEOUT_SECONDS, follow_redirects=True)
    return _client


def _trace(stage: str, payload: dict):
    try:
        path = os.path.join(config.TRACES_DIR, f"{time.strftime('%Y%m%d')}.jsonl")
        with open(path, "a") as f:
            f.write(json.dumps({"ts": time.time(), "stage": stage, **payload}) + "\n")
    except Exception:
        pass


def _api_key() -> str:
    return config.IRONLABS_API_KEY or os.environ.get("IRONLABS_API_KEY", "")


# ---------- refinery protocol ----------
def _refinery_payload(messages, temperature, max_tokens):
    out_msgs = []
    for m in messages:
        c = m["content"]
        if isinstance(c, str):
            c = [{"type": "text", "text": c}]
        out_msgs.append({"role": m["role"], "content": c})
    body = {
        "messages": out_msgs,
        "models": [config.MODEL],
        "stream": False,
    }
    if temperature is not None:
        body["temperature"] = float(temperature)
    if max_tokens:
        body["maxTokens"] = int(max_tokens)
    return body


def _refinery_extract(data: dict) -> str:
    # docs response shape
    msg = data.get("message") or {}
    blocks = msg.get("content") or []
    if isinstance(blocks, list):
        return "".join(b.get("text", "") for b in blocks if isinstance(b, dict))
    if isinstance(blocks, str):
        return blocks
    # last-resort
    return data.get("text") or data.get("output") or json.dumps(data)[:500]


# ---------- slm (baseline) protocol ----------
def _slm_payload(messages, temperature, max_tokens):
    out = []
    for m in messages:
        c = m["content"]
        if isinstance(c, list):
            c = "".join(b.get("text", "") for b in c if isinstance(b, dict))
        out.append({"role": m["role"], "content": c})
    body = {
        "model": config.MODEL,
        "messages": out,
    }
    if temperature is not None:
        body["temperature"] = float(temperature)
    if max_tokens:
        body["max_tokens"] = int(max_tokens)
    return body


def _slm_extract(data: dict) -> str:
    choices = data.get("choices") or []
    if choices:
        msg = choices[0].get("message") or {}
        return msg.get("content") or ""
    return data.get("text") or json.dumps(data)[:500]


# ---------- public API ----------
@retry(
    stop=stop_after_attempt(config.MAX_RETRIES),
    wait=wait_exponential(multiplier=1, min=2, max=15),
    retry=retry_if_exception_type(Exception),
    reraise=True,
)
async def _raw_call(messages, temperature=0.0, max_tokens=None) -> str:
    if PROTOCOL == "slm":
        url = f"{BASE_URL}/slm/completions"
        body = _slm_payload(messages, temperature, max_tokens)
        extract = _slm_extract
    else:
        url = f"{BASE_URL}/completions"
        body = _refinery_payload(messages, temperature, max_tokens)
        extract = _refinery_extract

    headers = {
        "Authorization": f"Bearer {_api_key()}",
        "Content-Type": "application/json",
    }
    http = _get_http()
    r = await http.post(url, json=body, headers=headers)
    if r.status_code >= 400:
        # Surface the server's structured error to the user
        raise RuntimeError(f"IronLabs {r.status_code} @ {url}: {r.text[:300]}")
    try:
        data = r.json()
    except Exception:
        raise RuntimeError(f"IronLabs non-JSON @ {url}: {r.text[:300]}")
    return (extract(data) or "").strip()


async def call_llm(
    system: str,
    user: str,
    temperature: float = 0.0,
    max_tokens: Optional[int] = None,
    stage: str = "llm",
) -> str:
    """Single LLM call with semaphore + retry + tracing."""
    sem = _get_semaphore()
    call_id = str(uuid.uuid4())[:8]
    async with sem:
        _trace(stage, {"id": call_id, "dir": "in", "system": system[:300], "user": user[:500]})
        out = await _raw_call(
            [{"role": "system", "content": system},
             {"role": "user", "content": user}],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        _trace(stage, {"id": call_id, "dir": "out", "output": out[:1500]})
        return out


async def call_llm_messages(messages, temperature: float = 0.0, max_tokens=None, stage="llm") -> str:
    sem = _get_semaphore()
    call_id = str(uuid.uuid4())[:8]
    async with sem:
        _trace(stage, {"id": call_id, "dir": "in", "messages": str(messages)[:800]})
        out = await _raw_call(messages, temperature=temperature, max_tokens=max_tokens)
        _trace(stage, {"id": call_id, "dir": "out", "output": out[:1500]})
        return out
