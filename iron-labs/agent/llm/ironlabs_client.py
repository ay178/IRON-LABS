"""Async LLM client for the Iron Labs `qwen/qwen3.5-9b` endpoint.

Features:
  * Tenacity retries on rate-limit / 5xx / network errors.
  * Optional self-consistency (run N times, return all outputs).
  * Tracing to experiments/traces/.
  * Global semaphore for concurrency control.
"""
import asyncio
import json
import os
import time
import uuid
from typing import Optional

from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from agent import config
from agent.llm.rate_limiter import GLOBAL as RATE_LIMITER

_semaphore: Optional[asyncio.Semaphore] = None
_client = None


def _get_semaphore():
    global _semaphore
    if _semaphore is None:
        _semaphore = asyncio.Semaphore(config.CONCURRENT_REQUESTS)
    return _semaphore


def _get_client():
    global _client
    if _client is None:
        from openai import AsyncOpenAI
        _client = AsyncOpenAI(
            api_key=config.IRONLABS_API_KEY or os.environ.get("IRONLABS_API_KEY", ""),
            base_url=config.IRONLABS_BASE_URL,
            timeout=config.TIMEOUT_SECONDS,
        )
    return _client


def _trace(stage: str, payload: dict):
    try:
        path = os.path.join(config.TRACES_DIR, f"{time.strftime('%Y%m%d')}.jsonl")
        with open(path, "a") as f:
            f.write(json.dumps({"ts": time.time(), "stage": stage, **payload}) + "\n")
    except Exception:
        pass


@retry(
    stop=stop_after_attempt(config.MAX_RETRIES),
    wait=wait_exponential(multiplier=1, min=2, max=15),
    retry=retry_if_exception_type(Exception),
    reraise=True,
)
async def _raw_call(messages, temperature=0.0, max_tokens=None, model=None):
    client = _get_client()
    await RATE_LIMITER.acquire()
    kwargs = {
        "model": model or config.MODEL,
        "temperature": temperature,
        "messages": messages,
    }
    if max_tokens:
        kwargs["max_tokens"] = max_tokens
    resp = await client.chat.completions.create(**kwargs)
    return (resp.choices[0].message.content or "").strip()


async def call_llm(
    system: str,
    user: str,
    temperature: float = 0.0,
    max_tokens: Optional[int] = None,
    stage: str = "llm",
) -> str:
    """Single LLM call with rate limit + retry + tracing."""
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
