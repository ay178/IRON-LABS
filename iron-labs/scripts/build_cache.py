"""Pre-warm the SEC + price cache for every ticker mentioned in train + test.

Run once to make subsequent agent runs fast.
"""
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.tools import sec_fetch, stock_price  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TICKER_RE = re.compile(r"(?:NASDAQ|NYSE|NYSEAMERICAN|AMEX):\s*([A-Z]{1,6})")


def extract_tickers():
    tickers = set()
    for path in (os.path.join(ROOT, "data", "train.json"),
                 os.path.join(ROOT, "data", "test.json")):
        if not os.path.exists(path):
            continue
        with open(path) as f:
            data = json.load(f)
        for row in data:
            for m in TICKER_RE.finditer(row.get("input", "")):
                tickers.add(m.group(1))
    return sorted(tickers)


def main():
    tickers = extract_tickers()
    print(f"Found {len(tickers)} unique tickers:")
    print(", ".join(tickers))

    for tk in tickers:
        try:
            print(f"\n--- {tk} ---")
            for form in ("10-K", "10-Q", "8-K"):
                t0 = time.time()
                text = sec_fetch.get_filing(tk, form=form)
                print(f"  {form}: {len(text)} chars ({time.time()-t0:.1f}s)")
            # Sample a couple of prices to seed the cache.
            for date in ("2024-12-31", "2025-03-31"):
                p = stock_price.get_price_on_date(tk, date)
                print(f"  price {date}: {p}")
            time.sleep(0.15)
        except Exception as e:
            print(f"  ERROR for {tk}: {e}")


if __name__ == "__main__":
    main()
