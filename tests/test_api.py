"""Integration tests for CareerOS FastAPI routes, validation, headers, and rate limits."""

from fastapi.testclient import TestClient
import pytest

from app.core.security import SlidingWindowRateLimiter
from app.services.career_data import LEARNING_MODULES


def test_health_and_tracks_endpoints(client: TestClient) -> None:
    """Health check and tracks catalog endpoints return valid metadata."""
    health_resp = client.get("/api/health")
    assert health_resp.status_code == 200
    health_data = health_resp.json()
    assert health_data["status"] == "ok"
    assert health_data["gemini_configured"] is False

    tracks_resp = client.get("/api/tracks")
    assert tracks_resp.status_code == 200
    tracks_data = tracks_resp.json()
    assert len(tracks_data["tracks"]) == 5
    track_ids = {track["track_id"] for track in tracks_data["tracks"]}
    assert "ai_ml_engineer" in track_ids
    assert "fullstack_cloud" in track_ids


def test_discover_and_roadmap_endpoints(client: TestClient) -> None:
    """Discover ranks tracks and Roadmap returns a 4-phase task plan."""
    discover_resp = client.post(
        "/api/discover",
        json={
            "name": "Rohan",
            "year_of_study": "3rd Year B.Tech",
            "interests": ["web", "cloud", "react", "api"],
            "current_skills": ["TypeScript", "React", "Docker"],
            "weekly_hours": 14,
            "goal_timeline_weeks": 12,
            "career_confusion_note": "Want to build scalable fullstack SaaS apps.",
        },
    )
    assert discover_resp.status_code == 200
    discover_data = discover_resp.json()
    assert discover_data["recommended_track"] == "fullstack_cloud"
    assert len(discover_data["recommendations"]) == 5

    roadmap_resp = client.post(
        "/api/roadmap",
        json={
            "track_id": "fullstack_cloud",
            "current_skills": ["TypeScript", "React"],
            "weekly_hours": 14,
            "completed_task_ids": [],
        },
    )
    assert roadmap_resp.status_code == 200
    roadmap_data = roadmap_resp.json()
    assert roadmap_data["track_id"] == "fullstack_cloud"
    assert len(roadmap_data["tasks"]) == 8
    # Self-reported skills do not auto-complete practical roadmap tasks
    assert roadmap_data["completion_percent"] == 0


def test_learn_modules_and_quiz_endpoints(client: TestClient) -> None:
    """Learn endpoint hides answer keys and quiz grading unlocks badge on passing score."""
    learn_resp = client.get("/api/learn/ai_ml_engineer")
    assert learn_resp.status_code == 200
    learn_data = learn_resp.json()
    assert learn_data["track_id"] == "ai_ml_engineer"
    for module in learn_data["modules"]:
        for question in module["questions"]:
            assert "correct_index" not in question

    correct_answers = [q["correct_index"] for q in LEARNING_MODULES["ai_ml_engineer"][0]["questions"]]
    quiz_resp = client.post(
        "/api/learn/quiz",
        json={
            "track_id": "ai_ml_engineer",
            "skill_name": "PyTorch",
            "answers": correct_answers,
        },
    )
    assert quiz_resp.status_code == 200
    quiz_data = quiz_resp.json()
    assert quiz_data["score_percent"] == 100
    assert quiz_data["badge_unlocked"] is True


def test_projects_opportunities_identity_and_jobs_endpoints(client: TestClient) -> None:
    """Blocks 4, 5, 6, and 7 endpoints return structured CareerOS payloads."""
    proj_resp = client.get("/api/projects/ai_ml_engineer")
    assert proj_resp.status_code == 200
    assert len(proj_resp.json()["projects"]) >= 1

    opp_resp = client.get("/api/opportunities?track_id=ai_ml_engineer&skills=Python,PyTorch")
    assert opp_resp.status_code == 200
    opportunities = opp_resp.json()["opportunities"]
    assert len(opportunities) >= 1
    assert "fit_score" in opportunities[0]

    ats_resp = client.post(
        "/api/identity/ats",
        json={
            "track_id": "ai_ml_engineer",
            "student_name": "Ananya",
            "skills": ["Python", "FastAPI"],
            "shipped_projects": ["Hybrid RAG Assistant"],
            "bullets": ["built rag app"],
        },
    )
    assert ats_resp.status_code == 200
    ats_data = ats_resp.json()
    assert 20 <= ats_data["ats_score"] <= 99
    assert len(ats_data["bullet_reviews"]) == 1
    assert "Ananya" in ats_data["linkedin_headline"]

    jobs_resp = client.get("/api/jobs/ai_ml_engineer")
    assert jobs_resp.status_code == 200
    jobs_data = jobs_resp.json()
    assert len(jobs_data["questions"]) >= 1
    assert "outreach_templates" in jobs_data

    eval_resp = client.post(
        "/api/jobs/interview",
        json={
            "track_id": "ai_ml_engineer",
            "question_id": "aiml-iq-1",
            "answer_text": (
                "We combine semantic chunking, hybrid search, and rerank steps with citation "
                "grounding and faithfulness eval benchmarks to keep latency low because reliability matters."
            ),
            "skills": ["Python", "RAG & Vector DBs"],
        },
    )
    assert eval_resp.status_code == 200
    eval_data = eval_resp.json()
    assert eval_data["question_id"] == "aiml-iq-1"
    assert eval_data["score"] >= 50
    assert "sample_strong_answer" in eval_data


def test_agent_chat_deterministic_fallback_and_cache_hit(client: TestClient) -> None:
    """Agent chat uses deterministic_fallback when GEMINI_API_KEY is empty and caches repeat calls."""
    payload = {
        "message": "What capstone project should I build next?",
        "track_id": "ai_ml_engineer",
        "student_name": "Kabir",
        "current_skills": ["Python"],
        "completed_tasks": 2,
        "shipped_projects": [],
        "saved_opportunities": [],
    }
    first_resp = client.post("/api/agent/chat", json=payload)
    assert first_resp.status_code == 200
    first_data = first_resp.json()
    assert first_data["mode"] == "deterministic_fallback"
    assert first_data["readiness_score"] > 0
    assert len(first_data["suggested_actions"]) >= 1

    second_resp = client.post("/api/agent/chat", json=payload)
    assert second_resp.status_code == 200
    second_data = second_resp.json()
    assert second_data["mode"] == "cached"
    assert second_data["reply"] == first_data["reply"]


def test_input_validation_errors_return_422(client: TestClient) -> None:
    """Out-of-bounds weekly_hours and empty/too-short answer_text fail Pydantic validation (422)."""
    bad_discover = client.post(
        "/api/discover",
        json={
            "name": "Test",
            "weekly_hours": 100,
        },
    )
    assert bad_discover.status_code == 422

    bad_interview = client.post(
        "/api/jobs/interview",
        json={
            "track_id": "ai_ml_engineer",
            "question_id": "aiml-iq-1",
            "answer_text": "",
        },
    )
    assert bad_interview.status_code == 422


def test_owasp_security_headers_present(client: TestClient) -> None:
    """All API responses include required OWASP defensive security headers."""
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"
    csp = resp.headers.get("Content-Security-Policy", "")
    assert "default-src 'self'" in csp
    assert "script-src 'self'" in csp


def test_sliding_window_rate_limiter_unit_and_429_response(
    tight_rate_limit_client: TestClient,
) -> None:
    """Verify SlidingWindowRateLimiter quota enforcement both directly and via HTTP 429."""
    limiter = SlidingWindowRateLimiter(max_requests=2, window_seconds=60)
    assert limiter.allow_request("1.2.3.4", now=100.0) == (True, 1)
    assert limiter.allow_request("1.2.3.4", now=110.0) == (True, 0)
    assert limiter.allow_request("1.2.3.4", now=120.0) == (False, 0)
    # First entry (100.0) expires at 161.0 leaving 110.0 active; full window clears by 222.0
    assert limiter.allow_request("1.2.3.4", now=161.0) == (True, 0)
    assert limiter.allow_request("1.2.3.4", now=222.0) == (True, 1)

    # HTTP integration check with RATE_LIMIT_PER_MINUTE=3
    for expected_remaining in ("2", "1", "0"):
        ok_resp = tight_rate_limit_client.get("/api/tracks")
        assert ok_resp.status_code == 200
        assert ok_resp.headers.get("X-RateLimit-Remaining") == expected_remaining

    blocked_resp = tight_rate_limit_client.get("/api/tracks")
    assert blocked_resp.status_code == 429
    assert blocked_resp.headers.get("Retry-After") == "60"
    assert blocked_resp.json()["error"] == "rate_limit_exceeded"

    # Health check remains exempt from rate limiting
    health_resp = tight_rate_limit_client.get("/api/health")
    assert health_resp.status_code == 200


def test_github_analyze_live_cache_fallback_and_validation(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify GitHub Proof-of-Work endpoint handles live mock data, cache hits, fallback, and 422."""
    from app.services.github_analyzer import GitHubAnalyzerService

    async def fake_fetch(username: str) -> list[dict]:
        return [
            {
                "name": "careeros-promptwars",
                "description": "FastAPI AI career system with Docker and pytest",
                "language": "Python",
                "stargazers_count": 12,
                "fork": False,
                "topics": ["fastapi", "docker", "ai"],
                "html_url": f"https://github.com/{username}/careeros-promptwars",
                "pushed_at": "2026-12-02T12:00:00Z",
            }
        ]

    monkeypatch.setattr(GitHubAnalyzerService, "_fetch_repos", staticmethod(fake_fetch))
    first = client.post(
        "/api/github/analyze",
        json={"username": "kalyan-1845", "track_id": "ai_ml_engineer"},
    )
    assert first.status_code == 200
    data = first.json()
    assert data["mode"] == "github_live"
    assert data["total_stars"] == 12
    assert "Python" in data["detected_skills"]
    assert len(data["repos"]) == 1

    cached = client.post(
        "/api/github/analyze",
        json={"username": "kalyan-1845", "track_id": "ai_ml_engineer"},
    )
    assert cached.status_code == 200
    assert cached.json()["mode"] == "cached"

    invalid = client.post(
        "/api/github/analyze",
        json={"username": "bad user!!", "track_id": "ai_ml_engineer"},
    )
    assert invalid.status_code == 422

    async def fake_fail(username: str):
        return None

    monkeypatch.setattr(GitHubAnalyzerService, "_fetch_repos", staticmethod(fake_fail))
    offline = client.post(
        "/api/github/analyze",
        json={"username": "unreachable-user", "track_id": "ai_ml_engineer"},
    )
    assert offline.status_code == 200
    off_data = offline.json()
    assert off_data["mode"] == "offline_fallback"
    assert off_data["proof_of_work_score"] == 0
    assert off_data["repos"] == []


def test_jd_match_xray_and_seven_day_sprint(client: TestClient) -> None:
    """Verify Job Description X-Ray extracts matched/missing skills and creates a 7-day sprint."""
    resp = client.post(
        "/api/jobs/jd-match",
        json={
            "track_id": "ai_ml_engineer",
            "jd_text": (
                "AI Engineering Intern: Build Python FastAPI APIs, RAG pipelines, Docker containers, "
                "and Google Cloud Run services with pytest automated testing."
            ),
            "current_skills": ["Python", "FastAPI"],
            "shipped_projects": ["CareerOS"],
        },
    )
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["match_score"] > 0
    assert "Python" in payload["matched_keywords"]
    assert "Docker" in payload["missing_keywords"]
    assert len(payload["seven_day_sprint"]) == 4
    assert len(payload["tailored_bullets"]) == 2


def test_frontend_serving_and_dockerfile_packaging(client: TestClient) -> None:
    """Verify SPA HTML renders cleanly on / and Dockerfile copies both app and static."""
    from pathlib import Path

    root_resp = client.get("/")
    assert root_resp.status_code == 200
    assert "CareerOS" in root_resp.text
    assert 'pattern="[A-Za-z0-9\\-]+"' in root_resp.text

    dockerfile_text = (Path(__file__).resolve().parent.parent / "Dockerfile").read_text(encoding="utf-8")
    assert "COPY app ./app" in dockerfile_text
    assert "COPY static ./static" in dockerfile_text
    assert "HEALTHCHECK" in dockerfile_text
    assert (Path(__file__).resolve().parent.parent / ".github" / "workflows" / "ci.yml").is_file()


def test_ats_bullet_rewrite_does_not_fabricate_metrics(client: TestClient) -> None:
    """Ensure unquantified bullets ask for real metrics instead of inventing fake percentages."""
    resp = client.post(
        "/api/identity/ats",
        json={
            "track_id": "ai_ml_engineer",
            "student_name": "Kalyan",
            "skills": ["Python"],
            "shipped_projects": [],
            "bullets": ["Built a Python script"],
        },
    )
    assert resp.status_code == 200
    improved = resp.json()["bullet_reviews"][0]["improved"]
    assert "add your measured result" in improved
    assert "32%" not in improved


def test_agent_exposes_evidence_breakdown_and_rejects_unsigned_claims(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Reject unsigned client verified_skills and accept real server-signed HMAC tokens."""
    # Forged client-only verified_skills without evidence_tokens must earn 0 quiz_verified points
    forged_resp = client.post(
        "/api/agent/chat",
        json={
            "message": "What should I focus on next?",
            "track_id": "ai_ml_engineer",
            "student_name": "Kalyan",
            "weekly_hours": 10,
            "current_skills": ["Python", "PyTorch"],
            "verified_skills": ["PyTorch"],
            "github_proven_skills": ["Python"],
            "completed_tasks": 1,
            "completed_task_ids": ["aiml-p1-1"],
            "evidence_tokens": ["forged.invalid_signature"],
            "shipped_projects": ["CareerOS"],
            "saved_opportunities": [],
        },
    )
    assert forged_resp.status_code == 200
    forged_data = forged_resp.json()
    assert forged_data["evidence_breakdown"]["quiz_verified_skills"] == 0
    assert "Neural Net Fundamentals" in forged_data["reply"]
    assert "Master Pythonic Data Structures" not in forged_data["reply"]

    # Pass a real server-graded quiz to obtain a valid HMAC evidence_token
    correct_answers = [q["correct_index"] for q in LEARNING_MODULES["ai_ml_engineer"][0]["questions"]]
    quiz_resp = client.post(
        "/api/learn/quiz",
        json={"track_id": "ai_ml_engineer", "skill_name": "PyTorch", "answers": correct_answers},
    )
    assert quiz_resp.status_code == 200
    quiz_token = quiz_resp.json()["evidence_token"]
    assert "." in quiz_token

    from app.services.github_analyzer import GitHubAnalyzerService

    async def fake_fetch(username: str) -> list[dict]:
        return [
            {
                "name": "ml-service",
                "description": "Python RAG FastAPI repo",
                "language": "Python",
                "stargazers_count": 3,
                "fork": False,
                "topics": ["fastapi"],
                "html_url": f"https://github.com/{username}/ml-service",
                "pushed_at": "2026-12-02T12:00:00Z",
            }
        ]

    monkeypatch.setattr(GitHubAnalyzerService, "_fetch_repos", staticmethod(fake_fetch))
    gh_resp = client.post("/api/github/analyze", json={"username": "kalyan-1845", "track_id": "ai_ml_engineer"})
    assert gh_resp.status_code == 200
    gh_token = gh_resp.json()["evidence_token"]
    assert "." in gh_token

    verified_resp = client.post(
        "/api/agent/chat",
        json={
            "message": "Audit my verified readiness",
            "track_id": "ai_ml_engineer",
            "student_name": "Kalyan",
            "weekly_hours": 10,
            "current_skills": ["Python", "PyTorch"],
            "evidence_tokens": [quiz_token, gh_token],
            "completed_tasks": 1,
            "completed_task_ids": ["aiml-p1-1"],
            "shipped_projects": ["CareerOS"],
            "saved_opportunities": [],
        },
    )
    assert verified_resp.status_code == 200
    v_data = verified_resp.json()
    assert v_data["evidence_breakdown"]["quiz_verified_skills"] > 0
    assert v_data["evidence_breakdown"]["project_github_proof"] > 12
    assert v_data["readiness_score"] == sum(v_data["evidence_breakdown"].values())


def test_agent_gemini_live_mock_and_malformed_json_recovery(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify Gemini live path parses valid JSON actions and recovers cleanly from invalid JSON."""
    from app.core.config import get_settings
    from app.services.ai_agent import CareerAgentService

    monkeypatch.setenv("GEMINI_API_KEY", "test-ephemeral-key")
    get_settings.cache_clear()

    async def fake_gemini_live(self, req, readiness, cfg):
        return self._parse_gemini_response(
            {
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": (
                                        '{"reply": "Focus on FastAPI tests next.", '
                                        '"suggested_actions": [{"action_type": "navigate_tab", '
                                        '"label": "Open Roadmap", "payload": "roadmap"}]}'
                                    )
                                }
                            ]
                        }
                    }
                ]
            },
            req,
            readiness,
        )

    monkeypatch.setattr(CareerAgentService, "_call_gemini_with_retry", fake_gemini_live)
    live_resp = client.post(
        "/api/agent/chat",
        json={"message": "What next?", "track_id": "ai_ml_engineer"},
    )
    assert live_resp.status_code == 200
    assert live_resp.json()["mode"] == "gemini_live"
    assert live_resp.json()["suggested_actions"][0]["payload"] == "roadmap"

    async def fake_gemini_broken(self, req, readiness, cfg):
        return self._parse_gemini_response({"candidates": [{"content": {"parts": [{"text": "{bad-json"}]}}]}, req, readiness)

    monkeypatch.setattr(CareerAgentService, "_call_gemini_with_retry", fake_gemini_broken)
    fallback_resp = client.post(
        "/api/agent/chat",
        json={"message": "Different question after malformed LLM output", "track_id": "ai_ml_engineer"},
    )
    assert fallback_resp.status_code == 200
    assert fallback_resp.json()["mode"] == "deterministic_fallback"


def test_static_assets_and_config_fallbacks(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify static CSS/JS serve cleanly with Cache-Control and invalid env vars use safe defaults."""
    from app.core.config import get_settings

    css_resp = client.get("/static/styles.css")
    js_resp = client.get("/static/app.js")
    assert css_resp.status_code == 200
    assert js_resp.status_code == 200
    assert "max-age=300" in css_resp.headers.get("Cache-Control", "")
    assert css_resp.headers.get("X-Content-Type-Options") == "nosniff"

    monkeypatch.setenv("PORT", "invalid_port")
    monkeypatch.setenv("RATE_LIMIT_PER_MINUTE", "-10")
    get_settings.cache_clear()
    settings = get_settings()
    assert settings.port == 8080
    assert settings.rate_limit_per_minute == 60

