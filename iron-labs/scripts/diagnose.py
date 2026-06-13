"""Diagnostic: probes multiple Iron Labs endpoint + protocol combinations
to find which one your API key works against.

Usage:
    python -m scripts.diagnose --key sk_xxxx
    python -m scripts.diagnose            # reads IRONLABS_API_KEY from env / .env
"""
import argparse
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


async def main(key: str):
    os.environ["IRONLABS_API_KEY"] = key
    from agent.llm import ironlabs_client as cl

    candidates = [
        ("https://chat.ironlabs.ai/api/v1", "slm"),       # baseline
        ("https://chat.ironlabs.ai/api/v1", "refinery"),  # docs
        ("https://studio.ironlabs.ai/api/v1", "refinery"),
        ("https://studio.ironlabs.ai/api/v1", "slm"),
        ("https://app.ironlabs.ai/api/v1", "refinery"),
        ("https://www.chat.ironlabs.ai/api/v1", "refinery"),
    ]
    print(f"Probing {len(candidates)} endpoint/protocol pairs with key: {key[:8]}...\n")
    success = None
    for base, proto in candidates:
        cl.BASE_URL = base
        cl.PROTOCOL = proto
        try:
            ans = await cl.call_llm(
                "Answer briefly.", "What is 2+2?",
                stage="diagnose",
            )
            print(f"✅ WORKS: protocol={proto}  base={base}")
            print(f"   Sample answer: {ans[:200]}")
            success = (base, proto)
            break
        except Exception as e:
            msg = str(e).replace("\n", " ")[:140]
            print(f"❌ {proto:8s} @ {base:60s} -> {msg}")
    if not success:
        print(
            "\n\nNone of the standard endpoints worked. The key is being rejected by the API.\n"
            "Action items:\n"
            " 1. Confirm with the hackathon organizers which dashboard the API key is supposed to come from.\n"
            " 2. Make sure your account is activated for the SLM/Refinery product you need.\n"
            " 3. Try regenerating the key and using it immediately (some platforms have a delay).\n"
        )
    else:
        base, proto = success
        print(
            f"\n\n✨ Put these in your .env to lock the working config:\n"
            f"   IRONLABS_BASE_URL={base}\n"
            f"   IRONLABS_PROTOCOL={proto}\n"
        )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", default=os.environ.get("IRONLABS_API_KEY", ""))
    args = ap.parse_args()
    if not args.key:
        # try to load .env
        try:
            from dotenv import load_dotenv
            load_dotenv()
            args.key = os.environ.get("IRONLABS_API_KEY", "")
        except Exception:
            pass
    if not args.key:
        print("Error: provide --key sk_xxxxxx or set IRONLABS_API_KEY in .env")
        sys.exit(1)
    asyncio.run(main(args.key))
