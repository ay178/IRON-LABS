"""Stock price tool using yfinance. Handles weekend / holiday dates by
rolling forward to the next available trading day.

Results are cached to data/cache/prices/{ticker}.json.
"""
import json
import os
import datetime as dt
from typing import Optional

from agent import config

_CACHE = os.path.join(config.CACHE_DIR, "prices")
os.makedirs(_CACHE, exist_ok=True)


def _normalize_date(d) -> Optional[str]:
    if not d:
        return None
    s = str(d).strip()
    # Common formats we accept
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%d-%b-%Y", "%B %d, %Y"):
        try:
            return dt.datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except Exception:
            pass
    # FY style "FY2024" -> Dec 31 of that year
    if s.upper().startswith("FY") and s[2:].isdigit():
        return f"{int(s[2:])}-12-31"
    return None


def _load_cache(ticker: str):
    p = os.path.join(_CACHE, f"{ticker.upper()}.json")
    if os.path.exists(p):
        try:
            with open(p) as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def _save_cache(ticker: str, data: dict):
    p = os.path.join(_CACHE, f"{ticker.upper()}.json")
    with open(p, "w") as f:
        json.dump(data, f)


def get_price_on_date(ticker: str, date) -> Optional[float]:
    """Closing price on the given date (next trading day if weekend/holiday)."""
    iso = _normalize_date(date)
    if not iso:
        return None
    ticker = ticker.upper()
    cache = _load_cache(ticker)
    if iso in cache:
        return cache[iso]
    try:
        import yfinance as yf
        start = dt.datetime.strptime(iso, "%Y-%m-%d")
        end = start + dt.timedelta(days=7)
        hist = yf.Ticker(ticker).history(
            start=start.strftime("%Y-%m-%d"),
            end=end.strftime("%Y-%m-%d"),
            auto_adjust=False,
        )
        if hist is None or hist.empty:
            return None
        val = float(hist["Close"].iloc[0])
        cache[iso] = val
        _save_cache(ticker, cache)
        return val
    except Exception:
        return None


def calculate_return(ticker: str, start_date, end_date) -> Optional[float]:
    a = get_price_on_date(ticker, start_date)
    b = get_price_on_date(ticker, end_date)
    if a is None or b is None or a == 0:
        return None
    return (b - a) / a * 100
