"""Application configuration loaded safely from environment variables."""

from dataclasses import dataclass
from functools import lru_cache
import os
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Immutable application settings sourced from environment variables."""

    app_name: str
    app_env: str
    port: int
    gemini_api_key: str
    gemini_model: str
    rate_limit_per_minute: int
    allowed_origins: tuple[str, ...]
    request_timeout_seconds: float = 12.0


def _parse_int(env_key: str, default: int) -> int:
    """Safely parse an integer environment variable with fallback."""
    raw_value = os.getenv(env_key, "").strip()
    if not raw_value:
        return default
    try:
        parsed = int(raw_value)
        return parsed if parsed > 0 else default
    except ValueError:
        return default


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached Settings instance for the running process."""
    origins_raw = os.getenv("ALLOWED_ORIGINS", "*").strip() or "*"
    origins = tuple(item.strip() for item in origins_raw.split(",") if item.strip())
    return Settings(
        app_name=os.getenv("APP_NAME", "CareerOS").strip() or "CareerOS",
        app_env=os.getenv("APP_ENV", "production").strip() or "production",
        port=_parse_int("PORT", 8080),
        gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash",
        rate_limit_per_minute=_parse_int("RATE_LIMIT_PER_MINUTE", 60),
        allowed_origins=origins or ("*",),
    )
