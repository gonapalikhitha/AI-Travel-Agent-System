"""Application configuration loaded from environment variables."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv
from pydantic import BaseModel

# Load .env from project root or backend/ directory if present
_BACKEND_DIR = Path(__file__).resolve().parent.parent
_ROOT_DIR = _BACKEND_DIR.parent
for _env_path in (_ROOT_DIR / ".env", _BACKEND_DIR / ".env"):
    if _env_path.exists():
        load_dotenv(dotenv_path=_env_path, override=False)


def _build_database_url() -> str:
    explicit_url = os.getenv("DATABASE_URL", "").strip()
    if explicit_url:
        return explicit_url

    host = os.getenv("MYSQL_HOST", "localhost").strip() or "localhost"
    port = os.getenv("MYSQL_PORT", "3306").strip() or "3306"
    user = os.getenv("MYSQL_USER", "root").strip() or "root"
    password = os.getenv("MYSQL_PASSWORD", "")
    database = os.getenv("MYSQL_DATABASE", "ai_travel_agent").strip() or "ai_travel_agent"

    encoded_user = quote_plus(user)
    encoded_password = quote_plus(password)
    auth_part = f"{encoded_user}:{encoded_password}" if password else encoded_user
    return f"mysql+pymysql://{auth_part}@{host}:{port}/{database}?charset=utf8mb4"


def _parse_cors_origins() -> list[str]:
    raw = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    )
    origins = [origin.strip() for origin in raw.split(",") if origin.strip()]
    return origins or ["http://localhost:5173"]


class Settings(BaseModel):
    app_name: str = "AI Travel Agent System API"
    app_env: str = "development"
    database_url: str
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 120
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_timeout_seconds: float = 25.0
    cors_origins: list[str]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    app_env = os.getenv("APP_ENV", "development").strip().lower() or "development"
    jwt_secret = os.getenv("JWT_SECRET_KEY", "").strip()
    if not jwt_secret or jwt_secret == "replace_with_a_long_random_secret_key":
        if app_env == "production":
            raise RuntimeError(
                "JWT_SECRET_KEY must be set to a secure random value in production."
            )
        # Development/test fallback only — never use in production
        jwt_secret = "dev-only-insecure-secret-change-in-env-file"

    raw_openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    if raw_openai_key in {"your_openai_api_key_here", "sk-your-key-here"}:
        raw_openai_key = ""

    try:
        expire_minutes = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "120"))
    except ValueError:
        expire_minutes = 120

    try:
        timeout_seconds = float(os.getenv("OPENAI_TIMEOUT_SECONDS", "25"))
    except ValueError:
        timeout_seconds = 25.0

    return Settings(
        app_env=app_env,
        database_url=_build_database_url(),
        jwt_secret_key=jwt_secret,
        jwt_algorithm=os.getenv("JWT_ALGORITHM", "HS256").strip() or "HS256",
        jwt_access_token_expire_minutes=max(5, expire_minutes),
        openai_api_key=raw_openai_key,
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini",
        openai_timeout_seconds=max(5.0, timeout_seconds),
        cors_origins=_parse_cors_origins(),
    )
