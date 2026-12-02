"""FastAPI API route definitions for all 8 CareerOS building blocks."""

from typing import Any

from fastapi import APIRouter, HTTPException, Query

from app.core.config import get_settings
from app.core.security import sanitize_text
from app.models.schemas import (
    AgentChatRequest,
    AgentChatResponse,
    AtsScoreRequest,
    AtsScoreResponse,
    CareerTrackId,
    DiscoverResponse,
    GitHubAnalyzeRequest,
    GitHubAnalyzeResponse,
    InterviewEvalRequest,
    InterviewEvalResponse,
    JdMatchRequest,
    JdMatchResponse,
    RoadmapRequest,
    RoadmapResponse,
    SkillQuizResult,
    SkillQuizSubmission,
    StudentProfileInput,
    WorkspaceSyncRequest,
    WorkspaceSyncResponse,
)
from app.services.ai_agent import career_agent_service
from app.services.catalog import ROADMAP_TASKS
from app.services.github_analyzer import github_analyzer_service
from app.services.jd_matcher import analyze_jd_match
from app.services.career_engine import (
    build_roadmap,
    compute_discover,
    evaluate_ats_identity,
    evaluate_interview_answer,
    get_interview_prep,
    get_learning_modules,
    get_projects,
    grade_skill_quiz,
    list_tracks,
    rank_opportunities,
)

api_router = APIRouter(prefix="/api", tags=["CareerOS"])


@api_router.get("/health")
async def health_check() -> dict[str, Any]:
    """Return service liveness and Gemini configuration status."""
    settings = get_settings()
    return {
        "status": "ok",
        "app": settings.app_name,
        "gemini_configured": bool(settings.gemini_api_key),
    }


@api_router.get("/tracks")
async def get_tracks() -> dict[str, Any]:
    """Return catalog metadata for all supported engineering career tracks."""
    return {"tracks": list_tracks()}


@api_router.post("/discover", response_model=DiscoverResponse)
async def discover_tracks(profile: StudentProfileInput) -> DiscoverResponse:
    """Match student interests, skills, and confusion notes to career tracks."""
    try:
        return compute_discover(profile)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@api_router.post("/roadmap", response_model=RoadmapResponse)
async def generate_roadmap(req: RoadmapRequest) -> RoadmapResponse:
    """Generate a personalized 4-phase execution roadmap."""
    try:
        return build_roadmap(req)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@api_router.get("/learn/{track_id}")
async def get_learn_modules(track_id: CareerTrackId) -> dict[str, Any]:
    """Return curated resources and verification quizzes for a career track."""
    try:
        return {"track_id": track_id, "modules": get_learning_modules(track_id)}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@api_router.post("/learn/quiz", response_model=SkillQuizResult)
async def submit_skill_quiz(submission: SkillQuizSubmission) -> SkillQuizResult:
    """Grade a skill mastery quiz and unlock skill verification badges."""
    try:
        return grade_skill_quiz(submission)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@api_router.get("/projects/{track_id}")
async def list_track_projects(track_id: CareerTrackId) -> dict[str, Any]:
    """Return industry-grade capstone projects for the chosen career track."""
    try:
        return {"track_id": track_id, "projects": get_projects(track_id)}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@api_router.get("/opportunities")
async def list_opportunities(
    track_id: CareerTrackId | None = Query(default=None),
    skills: str = Query(default="", max_length=400),
) -> dict[str, Any]:
    """Rank hackathons, fellowships, and internships by track and skill overlap."""
    parsed_skills = [
        sanitize_text(item, max_length=50)
        for item in skills.split(",")
        if sanitize_text(item, max_length=50)
    ]
    try:
        return {"opportunities": rank_opportunities(track_id, parsed_skills)}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@api_router.post("/identity/ats", response_model=AtsScoreResponse)
async def score_identity_ats(req: AtsScoreRequest) -> AtsScoreResponse:
    """Score resume bullets, rewrite weak phrasing, and generate LinkedIn/pitch copy."""
    try:
        return evaluate_ats_identity(req)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@api_router.get("/jobs/{track_id}")
async def get_jobs_prep(track_id: CareerTrackId) -> dict[str, Any]:
    """Return mock interview prompts and outreach templates for a track."""
    try:
        return get_interview_prep(track_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@api_router.post("/jobs/interview", response_model=InterviewEvalResponse)
async def evaluate_interview(req: InterviewEvalRequest) -> InterviewEvalResponse:
    """Evaluate a mock interview response with structured rubric feedback."""
    try:
        return evaluate_interview_answer(req)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@api_router.post("/agent/chat", response_model=AgentChatResponse)
async def chat_with_agent(req: AgentChatRequest) -> AgentChatResponse:
    """Invoke the state-aware CareerOS AI Strategist with live Gemini + fallback."""
    settings = get_settings()
    try:
        return await career_agent_service.chat(req, settings=settings)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@api_router.post("/github/analyze", response_model=GitHubAnalyzeResponse)
async def analyze_github_profile(req: GitHubAnalyzeRequest) -> GitHubAnalyzeResponse:
    """Fetch public GitHub repositories to verify Proof-of-Work and extract skills."""
    try:
        return await github_analyzer_service.analyze(req)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@api_router.post("/jobs/jd-match", response_model=JdMatchResponse)
async def match_job_description(req: JdMatchRequest) -> JdMatchResponse:
    """Run Job Description X-Ray against student skills and generate a 7-day sprint."""
    try:
        return analyze_jd_match(req)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@api_router.post("/workspace/sync", response_model=WorkspaceSyncResponse)
async def sync_workspace(req: WorkspaceSyncRequest) -> WorkspaceSyncResponse:
    """Return roadmap, modules, projects, opportunities, and interview prep in 1 call."""
    try:
        valid_task_ids = {t["task_id"] for t in ROADMAP_TASKS.get(req.track_id, ())}
        track_done_ids = [
            tid for tid in dict.fromkeys(req.completed_task_ids) if tid in valid_task_ids
        ]
        roadmap_req = RoadmapRequest(
            track_id=req.track_id,
            current_skills=req.current_skills,
            weekly_hours=req.weekly_hours,
            completed_task_ids=track_done_ids,
        )
        return WorkspaceSyncResponse(
            track_id=req.track_id,
            roadmap=build_roadmap(roadmap_req),
            modules=get_learning_modules(req.track_id),
            projects=get_projects(req.track_id),
            opportunities=rank_opportunities(req.track_id, req.current_skills),
            jobs=get_interview_prep(req.track_id),
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
