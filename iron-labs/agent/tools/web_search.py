"""Async web search via Tavily (preferred) or Serper (fallback).

Results cached to data/cache/search/ with a 24h TTL.
"""
import hashlib
import json
import os
import time

import httpx

from agent import config

_CACHE = os.path.join(config.CACHE_DIR, "search")
os.makedirs(_CACHE, exist_ok=True)
_TTL_SECONDS = 24 * 3600


def _cache_key(q: str) -> str:
    return hashlib.sha1(q.encode("utf-8")).hexdigest()[:16]


def _load_cache(q: str):
    p = os.path.join(_CACHE, _cache_key(q) + ".json")
    if os.path.exists(p):
        try:
            with open(p) as f:
                blob = json.load(f)
            if time.time() - blob.get("ts", 0) < _TTL_SECONDS:
                return blob.get("results")
        except Exception:
            return None
    return None


def _save_cache(q: str, results):
    p = os.path.join(_CACHE, _cache_key(q) + ".json")
    with open(p, "w") as f:
        json.dump({"ts": time.time(), "results": results}, f)


async def search(query: str, max_results: int = 5):
    cached = _load_cache(query)
    if cached is not None:
        return cached[:max_results]

    results = []
    # --- Try Tavily ---
    if config.TAVILY_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=20) as cli:
                r = await cli.post("https://api.tavily.com/search", json={
                    "api_key": config.TAVILY_API_KEY,
                    "query": query,
                    "search_depth": "advanced",
                    "max_results": max_results,
                    "include_answer": True,
                })
                r.raise_for_status()
                data = r.json()
                for item in (data.get("results") or [])[:max_results]:
                    results.append({
                        "title": item.get("title", ""),
                        "url": item.get("url", ""),
                        "content": item.get("content", ""),
                    })
                if data.get("answer"):
                    results.insert(0, {"title": "Tavily synthesized answer",
                                       "url": "", "content": data["answer"]})
        except Exception:
            pass

    # --- Fallback: Serper ---
    if not results and config.SERPER_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=20) as cli:
                r = await cli.post(
                    "https://google.serper.dev/search",
                    headers={"X-API-KEY": config.SERPER_API_KEY,
                            "Content-Type": "application/json"},
                    json={"q": query, "num": max_results},
                )
                r.raise_for_status()
                data = r.json()
                for item in (data.get("organic") or [])[:max_results]:
                    results.append({
                        "title": item.get("title", ""),
                        "url": item.get("link", ""),
                        "content": item.get("snippet", ""),
                    })
        except Exception:
            pass

    if results:
        _save_cache(query, results)
    return results
