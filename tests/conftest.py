"""Shared pytest fixtures for CareerOS unit and API integration tests."""

from collections.abc import Generator
from pathlib import Path
import sys

import pytest
from fastapi.testclient import TestClient

_ROOT_DIR = str(Path(__file__).resolve().parent.parent)
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from app.core.config import get_settings
from app.main import app, create_app
from app.services.ai_agent import career_agent_service
from app.services.github_analyzer import github_analyzer_service


@pytest.fixture(autouse=True)
def reset_runtime_state(monkeypatch: pytest.MonkeyPatch) -> Generator[None, None, None]:
    """Isolate environment settings, rate limiter buckets, and agent cache per test."""
    monkeypatch.setenv("GEMINI_API_KEY", "")
    get_settings.cache_clear()
    career_agent_service.clear_cache()
    github_analyzer_service.clear_cache()
    if hasattr(app.state, "rate_limiter"):
        app.state.rate_limiter.reset()
    yield
    career_agent_service.clear_cache()
    github_analyzer_service.clear_cache()
    if hasattr(app.state, "rate_limiter"):
        app.state.rate_limiter.reset()
    get_settings.cache_clear()


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    """Return a FastAPI TestClient bound to the configured CareerOS app."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def tight_rate_limit_client(monkeypatch: pytest.MonkeyPatch) -> Generator[TestClient, None, None]:
    """Return an isolated app client with RATE_LIMIT_PER_MINUTE=3 for 429 testing."""
    monkeypatch.setenv("RATE_LIMIT_PER_MINUTE", "3")
    get_settings.cache_clear()
    limited_app = create_app()
    with TestClient(limited_app) as test_client:
        yield test_client
    get_settings.cache_clear()
