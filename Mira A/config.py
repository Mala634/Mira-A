"""
config.py
----------
Centralised configuration, loaded from environment variables (see
.env.example). Keeping this in one place avoids os.getenv() calls
scattered across the codebase.
"""
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    DB_PATH = os.getenv("DB_PATH", os.path.join(BASE_DIR, "health_predictor.db"))

    # Optional external AI/Health API (used by every ai_engine predictor as a
    # first choice; falls back to the local model when unset or unreachable).
    HEALTH_AI_API_URL = os.getenv("HEALTH_AI_API_URL", "").strip()
    HEALTH_AI_API_KEY = os.getenv("HEALTH_AI_API_KEY", "").strip()
