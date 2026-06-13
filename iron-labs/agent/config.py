"""Global agent configuration.

All knobs the team will tweak during optimization live here.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ---- LLM ----
MODEL = os.getenv("AGENT_MODEL", "qwen/qwen3.5-9b")
IRONLABS_BASE_URL = os.getenv(
    "IRONLABS_BASE_URL", "https://chat.ironlabs.ai/api/v1/slm/completions"
)
IRONLABS_API_KEY = os.getenv("IRONLABS_API_KEY", "")

# ---- Concurrency / reliability ----
CONCURRENT_REQUESTS = int(os.getenv("CONCURRENT_REQUESTS", "5"))
MAX_RETRIES = 3
TIMEOUT_SECONDS = 120

# ---- Orchestration ----
# Modes: "single_shot" | "multi_step" | "multi_step_tools"
ORCHESTRATION_MODE = os.getenv("ORCHESTRATION_MODE", "multi_step")

# Number of self-consistency samples for numeric questions (1 = disabled)
SELF_CONSISTENCY_N = int(os.getenv("SELF_CONSISTENCY_N", "1"))

# Whether to run a critic / revision pass
USE_CRITIC = os.getenv("USE_CRITIC", "true").lower() == "true"

# Whether tools are enabled (web/sec/yfinance/calculator)
USE_TOOLS = os.getenv("USE_TOOLS", "true").lower() == "true"

# ---- Paths ----
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
CACHE_DIR = os.path.join(DATA_DIR, "cache")
TRACES_DIR = os.path.join(ROOT, "experiments", "traces")
os.makedirs(TRACES_DIR, exist_ok=True)

# ---- External APIs ----
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
SEC_USER_AGENT = os.getenv("SEC_USER_AGENT", "Iron Labs Hackathon team@example.com")
SERPER_API_KEY = os.getenv("SERPER_API_KEY", "")

# ---- Prompt version (for A/B testing) ----
PROMPT_VERSION = os.getenv("PROMPT_VERSION", "v3")
