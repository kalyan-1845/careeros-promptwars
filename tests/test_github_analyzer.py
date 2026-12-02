"""Unit tests for GitHubAnalyzerService covering client error paths, cache eviction, and skill filters."""

import asyncio
from typing import Any

import httpx
import pytest

from app.models.schemas import GitHubAnalyzeRequest
from app.services.github_analyzer import GitHubAnalyzerService


def test_github_analyzer_fetch_status_and_size_guards(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify _fetch_repos handles 200, 404, 500, oversized bodies, and timeouts safely."""

    class FakeResponse:
        def __init__(self, status_code: int, content: bytes, json_data: Any = None) -> None:
            self.status_code = status_code
            self.content = content
            self._json_data = json_data

        def json(self) -> Any:
            return self._json_data

    def make_client(resp_or_exc: FakeResponse | Exception):
        class FakeClient:
            def __init__(self, *args: Any, **kwargs: Any) -> None:
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *args: Any) -> None:
                return None

            async def get(self, url: str, headers: dict[str, str] | None = None):
                if isinstance(resp_or_exc, Exception):
                    raise resp_or_exc
                return resp_or_exc

        return FakeClient

    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        make_client(FakeResponse(200, b"[]", [{"name": "ok"}])),
    )
    assert asyncio.run(GitHubAnalyzerService._fetch_repos("kalyan-1845")) == [{"name": "ok"}]

    monkeypatch.setattr(httpx, "AsyncClient", make_client(FakeResponse(404, b"{}")))
    assert asyncio.run(GitHubAnalyzerService._fetch_repos("missing-user")) == []

    monkeypatch.setattr(httpx, "AsyncClient", make_client(FakeResponse(403, b"{}")))
    assert asyncio.run(GitHubAnalyzerService._fetch_repos("rate-limited")) is None

    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        make_client(FakeResponse(200, b"x" * 600_000, [])),
    )
    assert asyncio.run(GitHubAnalyzerService._fetch_repos("oversized")) is None

    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        make_client(httpx.TimeoutException("timed out")),
    )
    assert asyncio.run(GitHubAnalyzerService._fetch_repos("timeout-user")) is None


def test_github_analyzer_boundary_skills_url_safety_and_cache_eviction(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Skip Multi-Stack and substring 'ai' false hits, sanitize URLs, and evict LRU entries."""
    service = GitHubAnalyzerService(ttl_seconds=300.0, max_entries=2)

    async def fake_repos(username: str) -> list[dict[str, Any]]:
        return [
            {
                "name": "fastapi-container-service",
                "description": "Email worker without artificial intelligence",
                "language": "Multi-Stack",
                "stargazers_count": 4,
                "fork": False,
                "topics": ["fastapi"],
                "html_url": "javascript:alert(1)",
            }
        ]

    monkeypatch.setattr(service, "_fetch_repos", fake_repos)
    res = asyncio.run(service.analyze(GitHubAnalyzeRequest(username="user-one", track_id="ai_ml_engineer")))
    assert "Multi-Stack" not in res.detected_skills
    assert "Generative AI" not in res.detected_skills
    assert "FastAPI" in res.detected_skills
    assert res.repos[0].url == ""

    # Fill capacity (2) with user-two and user-three so user-one is evicted
    asyncio.run(service.analyze(GitHubAnalyzeRequest(username="user-two", track_id="ai_ml_engineer")))
    asyncio.run(service.analyze(GitHubAnalyzeRequest(username="user-three", track_id="ai_ml_engineer")))
    after_eviction = asyncio.run(
        service.analyze(GitHubAnalyzeRequest(username="user-one", track_id="ai_ml_engineer"))
    )
    assert after_eviction.mode == "github_live"
