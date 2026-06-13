"""SEC EDGAR fetcher — grabs 10-K / 10-Q / 8-K text for a ticker.

Uses the public SEC EDGAR submissions JSON + filing index pages. Aggressive
local caching to avoid SEC rate-limits (10 req/sec).
"""
import json
import os
import re
import time
import requests

from agent import config

_HEADERS = {"User-Agent": config.SEC_USER_AGENT, "Accept-Encoding": "gzip, deflate"}
_CACHE = os.path.join(config.CACHE_DIR, "filings")
os.makedirs(_CACHE, exist_ok=True)

_CIK_CACHE_FILE = os.path.join(_CACHE, "_cik_map.json")
_CIK_MAP = None


def _load_cik_map():
    global _CIK_MAP
    if _CIK_MAP is not None:
        return _CIK_MAP
    if os.path.exists(_CIK_CACHE_FILE):
        try:
            with open(_CIK_CACHE_FILE) as f:
                _CIK_MAP = json.load(f)
                return _CIK_MAP
        except Exception:
            pass
    try:
        r = requests.get("https://www.sec.gov/files/company_tickers.json",
                         headers=_HEADERS, timeout=20)
        r.raise_for_status()
        data = r.json()
        m = {entry["ticker"].upper(): str(entry["cik_str"]).zfill(10)
             for entry in data.values()}
        with open(_CIK_CACHE_FILE, "w") as f:
            json.dump(m, f)
        _CIK_MAP = m
        return m
    except Exception:
        _CIK_MAP = {}
        return _CIK_MAP


def get_company_cik(ticker: str):
    return _load_cik_map().get(ticker.upper())


def _strip_html(html: str) -> str:
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, "lxml")
        for tag in soup(["script", "style"]):
            tag.extract()
        text = soup.get_text("\n")
    except Exception:
        text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def _get_recent_filing_url(cik: str, form: str):
    url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    r = requests.get(url, headers=_HEADERS, timeout=20)
    r.raise_for_status()
    data = r.json()
    recent = data.get("filings", {}).get("recent", {})
    forms = recent.get("form", [])
    accs = recent.get("accessionNumber", [])
    prim = recent.get("primaryDocument", [])
    for f, acc, doc in zip(forms, accs, prim):
        if f.upper() == form.upper():
            acc_clean = acc.replace("-", "")
            return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc_clean}/{doc}"
    return None


def get_filing(ticker: str, form: str = "10-K") -> str:
    """Return the cleaned text of the most-recent filing of the given form."""
    cik = get_company_cik(ticker)
    if not cik:
        return ""
    cache_path = os.path.join(_CACHE, f"{ticker.upper()}_{form.replace('-', '')}.txt")
    if os.path.exists(cache_path):
        with open(cache_path) as f:
            return f.read()
    try:
        url = _get_recent_filing_url(cik, form)
        if not url:
            return ""
        time.sleep(0.15)  # be polite to SEC
        r = requests.get(url, headers=_HEADERS, timeout=30)
        r.raise_for_status()
        text = _strip_html(r.text)
        with open(cache_path, "w") as f:
            f.write(text)
        return text
    except Exception:
        return ""


def get_filing_summary(ticker: str, form: str = "10-K", max_chars: int = 4000) -> str:
    """Return only the most relevant snippets of a filing (financial highlights)."""
    full = get_filing(ticker, form)
    if not full:
        return ""
    keywords = [
        "total revenue", "net revenue", "net sales", "revenues", "cost of revenue",
        "gross profit", "gross margin", "operating income", "operating margin",
        "net income", "earnings per share", "diluted", "adjusted ebitda", "ebitda",
        "free cash flow", "cash and cash equivalents", "long-term debt",
        "effective tax rate", "weighted-average shares", "capital expenditures",
        "operating leases", "dividends paid",
    ]
    snippets = []
    full_lower = full.lower()
    for kw in keywords:
        idx = full_lower.find(kw)
        if idx >= 0:
            chunk = full[max(0, idx - 150): idx + 350]
            snippets.append(f"... {chunk} ...")
        if sum(len(s) for s in snippets) > max_chars:
            break
    return "\n\n".join(snippets)[:max_chars]
