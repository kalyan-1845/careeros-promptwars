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


def test_privacy_pii_scrubbing_and_cross_user_cache_isolation(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify student names/PII are stripped before Gemini and never leak across cached users."""
    from app.core.config import get_settings
    from app.core.security import scrub_pii
    from app.services.ai_agent import CareerAgentService

    scrubbed = scrub_pii("Email alice@example.com, phone +91 98765 43210, key sk-proj-abcdefghijklmnop1234")
    assert "alice@example.com" not in scrubbed
    assert "98765" not in scrubbed
    assert "sk-proj-" not in scrubbed

    captured_payloads: list[str] = []
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    get_settings.cache_clear()

    async def fake_call(self, req, readiness, cfg):
        import json
        from app.models.schemas import AgentChatResponse

        captured_payloads.append(json.dumps(self._build_gemini_payload(req, readiness)))
        return AgentChatResponse(
            reply="Focus on FastAPI tests.",
            mode="gemini_live",
            readiness_score=readiness,
            suggested_actions=[],
        )

    monkeypatch.setattr(CareerAgentService, "_call_gemini_with_retry", fake_call)
    resp = client.post(
        "/api/agent/chat",
        json={
            "message": "Reach me at bob@test.org about my FastAPI roadmap",
            "track_id": "ai_ml_engineer",
            "student_name": "SecretRealName",
            "current_skills": ["Python"],
        },
    )
    assert resp.status_code == 200
    assert len(captured_payloads) == 1
    assert "SecretRealName" not in captured_payloads[0]
    assert "bob@test.org" not in captured_payloads[0]
    assert "[REDACTED_EMAIL]" in captured_payloads[0]

    # Cache hit on different weekly_hours misses properly rather than serving wrong hours context
    cached_same = client.post(
        "/api/agent/chat",
        json={
            "message": "Reach me at bob@test.org about my FastAPI roadmap",
            "track_id": "ai_ml_engineer",
            "student_name": "OtherStudent",
            "weekly_hours": 10,
            "current_skills": ["Python"],
        },
    )
    assert cached_same.status_code == 200
    assert "SecretRealName" not in cached_same.json()["reply"]


def test_cross_track_isolation_quick_prompts_and_httpx_retry(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify cross-track tokens/tasks are isolated, quick prompts route accurately, and Gemini retries 429."""
    from app.core.config import get_settings
    from app.services.ai_agent import CareerAgentService

    # Pass a PyTorch quiz on ai_ml_engineer, then replay token on fullstack_cloud -> 0 quiz credit
    correct_answers = [q["correct_index"] for q in LEARNING_MODULES["ai_ml_engineer"][0]["questions"]]
    quiz_resp = client.post(
        "/api/learn/quiz",
        json={"track_id": "ai_ml_engineer", "skill_name": "PyTorch", "answers": correct_answers},
    )
    aiml_token = quiz_resp.json()["evidence_token"]

    cross_resp = client.post(
        "/api/agent/chat",
        json={
            "message": "Critique my current internship readiness and missing skills.",
            "track_id": "fullstack_cloud",
            "current_skills": ["React"],
            "completed_task_ids": ["aiml-p1-1", "aiml-p1-2"],
            "evidence_tokens": [aiml_token],
        },
    )
    assert cross_resp.status_code == 200
    cross_data = cross_resp.json()
    assert cross_data["evidence_breakdown"]["quiz_verified_skills"] == 0
    assert cross_data["evidence_breakdown"]["roadmap_execution"] == 0
    assert "evidence readiness" in cross_data["reply"]
    assert "Missing core skills:" in cross_data["reply"]

    # Quick prompt #3 ("Which project should I ship next for my resume?") must recommend a project
    proj_prompt_resp = client.post(
        "/api/agent/chat",
        json={"message": "Which project should I ship next for my resume?", "track_id": "ai_ml_engineer"},
    )
    assert proj_prompt_resp.status_code == 200
    assert "highest-leverage next build" in proj_prompt_resp.json()["reply"]

    # Real httpx retry test: 429 followed by 200
    import httpx

    attempts = {"count": 0}
    monkeypatch.setenv("GEMINI_API_KEY", "test-retry-key")
    get_settings.cache_clear()

    class RetryFakeClient:
        def __init__(self, *args, **kwargs) -> None:
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args) -> None:
            return None

        async def post(self, *args, **kwargs):
            attempts["count"] += 1
            if attempts["count"] == 1:
                return httpx.Response(429, json={"error": "rate limit"})
            return httpx.Response(
                200,
                json={"candidates": [{"content": {"parts": [{"text": '{"reply":"Retry succeeded.","suggested_actions":[]}'}]}}]},
            )

    monkeypatch.setattr(httpx, "AsyncClient", RetryFakeClient)
    retry_resp = client.post(
        "/api/agent/chat",
        json={"message": "Test httpx retry flow cleanly", "track_id": "ai_ml_engineer"},
    )
    assert retry_resp.status_code == 200
    assert retry_resp.json()["mode"] == "gemini_live"
    assert attempts["count"] == 2


def test_production_docs_disabled_and_frontend_a11y_security_invariants(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Confirm APP_ENV=production hides OpenAPI docs and frontend avoids innerHTML or inline styles."""
    from pathlib import Path
    import re
    from app.core.config import get_settings
    from app.main import create_app

    monkeypatch.setenv("APP_ENV", "production")
    get_settings.cache_clear()
    prod_client = TestClient(create_app())
    assert prod_client.get("/docs").status_code == 404
    assert prod_client.get("/openapi.json").status_code == 404
    get_settings.cache_clear()

    root = Path(__file__).resolve().parent.parent
    html_text = (root / "static" / "index.html").read_text(encoding="utf-8")
    js_files = [root / "static" / "app.js", *(root / "static" / "js").glob("*.js")]
    for js_file in js_files:
        assert "innerHTML" not in js_file.read_text(encoding="utf-8")

    assert "fonts.googleapis.com" not in html_text
    assert "fonts.gstatic.com" not in html_text
    assert 'style="' not in html_text
    for svg_tag in re.findall(r"<svg\b[^>]*>", html_text):
        assert 'aria-hidden="true"' in svg_tag
    ids = re.findall(r'\bid="([^"]+)"', html_text)
    assert len(ids) == len(set(ids))

    prod_reqs = (root / "requirements.txt").read_text(encoding="utf-8")
    dev_reqs = (root / "requirements-dev.txt").read_text(encoding="utf-8")
    assert "pytest" not in prod_reqs
    assert "pytest" in dev_reqs


def test_workspace_sync_and_zero_external_origin_csp(client: TestClient) -> None:
    """Confirm unified workspace bootstrap returns all 5 blocks and CSP forbids external hosts."""
    sync_resp = client.post(
        "/api/workspace/sync",
        json={
            "track_id": "ai_ml_engineer",
            "current_skills": ["Python", "FastAPI"],
            "weekly_hours": 12,
            "completed_task_ids": ["aiml-p1-1", "fs-p1-1"],
        },
    )
    assert sync_resp.status_code == 200
    payload = sync_resp.json()
    assert payload["track_id"] == "ai_ml_engineer"
    assert len(payload["roadmap"]["tasks"]) == 8
    assert payload["roadmap"]["completion_percent"] == 12
    assert len(payload["modules"]) == 6
    assert len(payload["projects"]) >= 1
    assert len(payload["opportunities"]) >= 1
    assert len(payload["jobs"]["questions"]) >= 1

    csp = sync_resp.headers.get("Content-Security-Policy", "")
    assert "font-src 'self'" in csp
    assert "style-src 'self'" in csp
    assert "object-src 'none'" in csp
    assert "fonts.googleapis.com" not in csp
    assert "fonts.gstatic.com" not in csp


def test_code_quality_complexity_and_modularity_gates() -> None:
    """Enforce modular file sizes, bounded cyclomatic branches, docstrings, and clean markers."""
    import ast
    from pathlib import Path
    import re

    root = Path(__file__).resolve().parent.parent
    branch_nodes = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.With, ast.IfExp)

    for py_file in sorted((root / "app").rglob("*.py")):
        src = py_file.read_text(encoding="utf-8")
        lines = src.splitlines()
        assert len(lines) <= 550, f"{py_file} exceeds 550 lines ({len(lines)})"
        tree = ast.parse(src)
        if py_file.name != "__init__.py":
            assert ast.get_docstring(tree), f"Missing module docstring in {py_file}"
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                assert (node.end_lineno - node.lineno + 1) <= 50, f"Long function {py_file}:{node.name}"
                assert ast.get_docstring(node), f"Missing docstring {py_file}:{node.name}"
                branches = sum(1 for sub in ast.walk(node) if isinstance(sub, branch_nodes))
                assert branches <= 7, f"High branching ({branches}) in {py_file}:{node.name}"
                assert node.returns is not None or node.name == "__init__", (
                    f"Missing return hint {py_file}:{node.name}"
                )

    for js_file in [root / "static" / "app.js", *(root / "static" / "js").glob("*.js")]:
        js_lines = js_file.read_text(encoding="utf-8").splitlines()
        assert len(js_lines) <= 660, f"{js_file} exceeds 660 lines ({len(js_lines)})"
        for marker in ("TODO", "FIXME", "XXX", "console.log(", "debugger"):
            assert marker not in "\n".join(js_lines), f"Found {marker} in {js_file}"




