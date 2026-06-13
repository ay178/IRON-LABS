"""Unified async LLM client for Quorum.

Supports TWO providers selectable via env var LLM_PROVIDER:
  ironlabs (default)  - hackathon endpoint (qwen/qwen3.5-9b)
  emergent            - Emergent Universal Key (gpt-4o-mini / claude / gemini)
  auto                - try ironlabs first, fall back to emergent on auth failure

Supports TWO Iron Labs protocols selectable via env IRONLABS_PROTOCOL:
  slm       - POST {BASE}/slm/completions, OpenAI-compatible schema
  refinery  - POST {BASE}/completions, models[] array, content blocks

Configurable via env:
  IRONLABS_API_KEY      - hackathon key
  IRONLABS_BASE_URL     - default: https://chat.ironlabs.ai/api/v1
  IRONLABS_PROTOCOL     - slm | refinery
  EMERGENT_LLM_KEY      - sk-emergent-... key
  EMERGENT_PROVIDER     - openai | anthropic | gemini
  EMERGENT_MODEL        - gpt-4o-mini | claude-sonnet-4-20250514 | gemini-2.0-flash
  LLM_PROVIDER          - ironlabs | emergent | auto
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
PROVIDER = os.getenv("LLM_PROVIDER", "auto")  # ironlabs | emergent | auto
PROTOCOL = os.getenv("IRONLABS_PROTOCOL", "slm")
BASE_URL = os.getenv("IRONLABS_BASE_URL", "https://chat.ironlabs.ai/api/v1").rstrip("/")
EMERGENT_KEY = os.getenv("EMERGENT_LLM_KEY", "")
EMERGENT_PROVIDER = os.getenv("EMERGENT_PROVIDER", "openai")
EMERGENT_MODEL = os.getenv("EMERGENT_MODEL", "gpt-4o-mini")

_semaphore: Optional[asyncio.Semaphore] = None
_http_client: Optional[httpx.AsyncClient] = None
_ironlabs_dead = False  # turns True after first auth failure in auto mode


def _get_semaphore():
    global _semaphore
    if _semaphore is None:
        _semaphore = asyncio.Semaphore(config.CONCURRENT_REQUESTS)
    return _semaphore


def _get_http():
    global _http_client
    if _http_client is None:
        _http_client = httpx.AsyncClient(timeout=config.TIMEOUT_SECONDS, follow_redirects=True)
    return _http_client


def _trace(stage: str, payload: dict):
    try:
        path = os.path.join(config.TRACES_DIR, f"{time.strftime('%Y%m%d')}.jsonl")
        with open(path, "a") as f:
            f.write(json.dumps({"ts": time.time(), "stage": stage, **payload}) + "\n")
    except Exception:
        pass


# ====================== IRON LABS PATH ======================
def _ironlabs_payload(messages, temperature, max_tokens):
    if PROTOCOL == "slm":
        out = []
        for m in messages:
            c = m["content"]
            if isinstance(c, list):
                c = "".join(b.get("text", "") for b in c if isinstance(b, dict))
            out.append({"role": m["role"], "content": c})
        body = {"model": config.MODEL, "messages": out}
        if temperature is not None:
            body["temperature"] = float(temperature)
        if max_tokens:
            body["max_tokens"] = int(max_tokens)
        return body, f"{BASE_URL}/slm/completions"
    # refinery
    out = []
    for m in messages:
        c = m["content"]
        if isinstance(c, str):
            c = [{"type": "text", "text": c}]
        out.append({"role": m["role"], "content": c})
    body = {"messages": out, "models": [config.MODEL], "stream": False}
    if temperature is not None:
        body["temperature"] = float(temperature)
    if max_tokens:
        body["maxTokens"] = int(max_tokens)
    return body, f"{BASE_URL}/completions"


def _ironlabs_extract(data: dict) -> str:
    # SLM (OpenAI shape)
    choices = data.get("choices") or []
    if choices:
        msg = choices[0].get("message") or {}
        return msg.get("content") or ""
    # Refinery shape
    msg = data.get("message") or {}
    blocks = msg.get("content") or []
    if isinstance(blocks, list):
        return "".join(b.get("text", "") for b in blocks if isinstance(b, dict))
    if isinstance(blocks, str):
        return blocks
    return json.dumps(data)[:500]


@retry(
    stop=stop_after_attempt(config.MAX_RETRIES),
    wait=wait_exponential(multiplier=1, min=2, max=15),
    retry=retry_if_exception_type(Exception),
    reraise=True,
)
async def _call_ironlabs(messages, temperature, max_tokens) -> str:
    body, url = _ironlabs_payload(messages, temperature, max_tokens)
    headers = {
        "Authorization": f"Bearer {config.IRONLABS_API_KEY or os.environ.get('IRONLABS_API_KEY', '')}",
        "Content-Type": "application/json",
    }
    http = _get_http()
    r = await http.post(url, json=body, headers=headers)
    if r.status_code >= 400:
        raise RuntimeError(f"IronLabs {r.status_code} @ {url}: {r.text[:300]}")
    try:
        data = r.json()
    except Exception:
        raise RuntimeError(f"IronLabs non-JSON @ {url}: {r.text[:300]}")
    return (_ironlabs_extract(data) or "").strip()


# ====================== EMERGENT PATH ======================
async def _call_emergent(messages, temperature, max_tokens) -> str:
    """Uses emergentintegrations.LlmChat with a fresh session per call."""
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
    except ImportError:
        raise RuntimeError(
            "emergentintegrations not installed. Run:\n"
            "  pip install emergentintegrations --extra-index-url https://d33sy5i8bnduwe.cloudfront.net/simple/"
        )

    if not EMERGENT_KEY:
        raise RuntimeError("EMERGENT_LLM_KEY not set in env")

    # Pull out system message and user content
    sys_msg = ""
    user_blobs = []
    for m in messages:
        c = m["content"]
        if isinstance(c, list):
            c = "".join(b.get("text", "") for b in c if isinstance(b, dict))
        if m["role"] == "system":
            sys_msg = (sys_msg + "\n\n" + c).strip()
        else:
            user_blobs.append(c)
    user_text = "\n\n".join(user_blobs).strip() or "(empty)"

    chat = LlmChat(
        api_key=EMERGENT_KEY,
        session_id=str(uuid.uuid4()),
        system_message=sys_msg or "You are a helpful assistant.",
    ).with_model(EMERGENT_PROVIDER, EMERGENT_MODEL)
    if max_tokens:
        try:
            chat = chat.with_max_tokens(int(max_tokens))
        except Exception:
            pass
    resp = await chat.send_message(UserMessage(text=user_text))
    return (resp or "").strip()


# ====================== UNIFIED ENTRY ======================
async def _dispatch(messages, temperature, max_tokens) -> str:
    global _ironlabs_dead
    if PROVIDER == "emergent":
        return await _call_emergent(messages, temperature, max_tokens)
    if PROVIDER == "ironlabs":
        return await _call_ironlabs(messages, temperature, max_tokens)
    # auto
    if not _ironlabs_dead:
        try:
            return await _call_ironlabs(messages, temperature, max_tokens)
        except Exception as e:
            err = str(e)[:200]
            if "401" in err or "invalid" in err.lower() or "unauthen" in err.lower() or "404" in err:
                _ironlabs_dead = True
                _trace("provider_switch", {"reason": err})
            else:
                raise
    return await _call_emergent(messages, temperature, max_tokens)


async def call_llm(
    system: str,
    user: str,
    temperature: float = 0.0,
    max_tokens: Optional[int] = None,
    stage: str = "llm",
) -> str:
    sem = _get_semaphore()
    call_id = str(uuid.uuid4())[:8]
    async with sem:
        _trace(stage, {"id": call_id, "dir": "in", "provider": PROVIDER,
                       "system": system[:300], "user": user[:500]})
        out = await _dispatch(
            [{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature, max_tokens,
        )
        _trace(stage, {"id": call_id, "dir": "out", "output": out[:1500]})
        return out


async def call_llm_messages(messages, temperature: float = 0.0, max_tokens=None, stage="llm") -> str:
    sem = _get_semaphore()
    call_id = str(uuid.uuid4())[:8]
    async with sem:
        _trace(stage, {"id": call_id, "dir": "in", "messages": str(messages)[:800]})
        out = await _dispatch(messages, temperature, max_tokens)
        _trace(stage, {"id": call_id, "dir": "out", "output": out[:1500]})
        return out
