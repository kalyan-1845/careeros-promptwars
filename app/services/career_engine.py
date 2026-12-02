"""Pure domain logic across all CareerOS engineering and career modules."""

import math
import re
from typing import Any

from app.core.matching import contains_token, normalize_skill, skill_matches
from app.core.security import sign_evidence_token

from app.models.schemas import (
    AtsBulletRewrite,
    AtsScoreRequest,
    AtsScoreResponse,
    CareerTrackId,
    DiscoverResponse,
    InterviewEvalRequest,
    InterviewEvalResponse,
    RoadmapRequest,
    RoadmapResponse,
    RoadmapTask,
    SkillQuizResult,
    SkillQuizSubmission,
    StudentProfileInput,
    TrackRecommendation,
)
from app.services.career_data import (
    CAPSTONE_PROJECTS,
    INTERVIEW_QUESTIONS,
    LEARNING_MODULES,
    OUTREACH_TEMPLATES,
    ROADMAP_TASKS,
    STUDENT_OPPORTUNITIES,
    TRACK_CATALOG,
    TRACK_IDS,
)

_ACTION_VERBS = frozenset({
    "architected",
    "automated",
    "built",
    "created",
    "designed",
    "developed",
    "eliminated",
    "engineered",
    "implemented",
    "improved",
    "launched",
    "led",
    "modeled",
    "optimized",
    "reduced",
    "shipped",
    "streamlined",
})
_METRIC_RE = re.compile(r"(\d+%|\d+x|\d+\+|\b\d+\s*(?:ms|s|sec|minutes?|hrs?|hours?|users?|pdfs?|requests?|repos?))", re.I)


def _token_overlap(user_items: list[str], target_items: list[str]) -> tuple[list[str], list[str]]:
    """Return matched and missing target items using boundary-safe skill matching."""
    cleaned_user = [item.strip() for item in user_items if item and item.strip()]
    matched: list[str] = []
    missing: list[str] = []
    for target in target_items:
        is_hit = any(skill_matches(user_item, target) for user_item in cleaned_user)
        (matched if is_hit else missing).append(target)
    return matched, missing


def _validate_track(track_id: str) -> CareerTrackId:
    """Ensure track_id exists in the CareerOS catalog."""
    if track_id not in TRACK_CATALOG:
        raise ValueError(f"Unknown career track '{track_id}'.")
    return track_id  # type: ignore[return-value]


def list_tracks() -> list[dict[str, Any]]:
    """Return metadata for all 5 supported engineering career tracks."""
    return [dict(TRACK_CATALOG[tid]) for tid in TRACK_IDS]


def _score_track_fit(track_id: CareerTrackId, profile: StudentProfileInput) -> TrackRecommendation:
    """Compute a single track recommendation score and fit rationale."""
    meta = TRACK_CATALOG[track_id]
    core_skills: list[str] = meta["core_skills"]
    matched_skills, missing_skills = _token_overlap(profile.current_skills, core_skills)

    interest_blob = " ".join([*profile.interests, profile.career_confusion_note]).lower()
    kw_hits = [kw for kw in meta["interest_keywords"] if contains_token(interest_blob, kw)]

    skill_pts = round((len(matched_skills) / max(1, len(core_skills))) * 45)
    interest_pts = min(45, len(set(kw_hits)) * 11)
    baseline_pts = 10 if (profile.interests or profile.career_confusion_note) else 15
    score = max(18, min(99, baseline_pts + skill_pts + interest_pts))

    why = (
        f"Skill alignment (+{skill_pts}/45 from {len(matched_skills)}/{len(core_skills)} core skills), "
        f"interest alignment (+{interest_pts}/45), baseline (+{baseline_pts})"
        + (f" — matched signals: {', '.join(kw_hits[:3])}." if kw_hits else ".")
    )
    return TrackRecommendation(
        track_id=track_id,
        title=meta["title"],
        tagline=meta["tagline"],
        match_score=score,
        matched_skills=matched_skills,
        missing_core_skills=missing_skills,
        avg_india_fresher_lpa=meta["avg_india_fresher_lpa"],
        demand_signal=meta["demand_signal"],
        why_it_fits=why,
        score_breakdown={
            "skill_alignment": skill_pts,
            "interest_alignment": interest_pts,
            "baseline": baseline_pts,
        },
        assumptions_note=(
            "Heuristic estimate from your stated interests and self-reported skills; "
            "practical milestones and projects are required to prove readiness."
        ),
    )


def compute_discover(profile: StudentProfileInput) -> DiscoverResponse:
    """Rank all 5 career tracks against student interests, confusion note, and skills."""
    ranked = sorted(
        (_score_track_fit(tid, profile) for tid in TRACK_IDS),
        key=lambda rec: rec.match_score,
        reverse=True,
    )
    top = ranked[0]
    clarity = (
        f"Hi {profile.name} ({profile.year_of_study}) — at {profile.weekly_hours} hrs/week over "
        f"{profile.goal_timeline_weeks} weeks, {top.title} is your strongest fit ({top.match_score}% match). "
        f"Prioritize {top.missing_core_skills[0] if top.missing_core_skills else 'capstone shipping'} first."
    )
    return DiscoverResponse(
        clarity_summary=clarity,
        recommended_track=top.track_id,
        recommendations=ranked,
    )


def build_roadmap(req: RoadmapRequest) -> RoadmapResponse:
    """Build a 4-phase actionable roadmap; skills never auto-complete practical milestones."""
    track_id = _validate_track(req.track_id)
    meta = TRACK_CATALOG[track_id]
    raw_tasks = ROADMAP_TASKS[track_id]
    done_ids = set(req.completed_task_ids)

    tasks: list[RoadmapTask] = []
    remaining_hours = 0
    for item in raw_tasks:
        is_done = item["task_id"] in done_ids
        if not is_done:
            remaining_hours += int(item["estimated_hours"])
        tasks.append(RoadmapTask(**item, completed=is_done))

    completed_count = sum(1 for task in tasks if task.completed)
    completion_percent = round((completed_count / max(1, len(tasks))) * 100)
    next_task = next((task for task in tasks if not task.completed), None)
    next_action = (
        f"Phase {next_task.phase}: {next_task.title} — {next_task.deliverable}"
        if next_task
        else "All 8 roadmap milestones complete! Ship a capstone and run mock interviews."
    )
    total_weeks = max(4, math.ceil(max(remaining_hours, 8) / max(2, req.weekly_hours)))
    return RoadmapResponse(
        track_id=track_id,
        track_title=meta["title"],
        total_weeks=total_weeks,
        completion_percent=completion_percent,
        next_best_action=next_action,
        tasks=tasks,
    )


def get_learning_modules(track_id: CareerTrackId) -> list[dict[str, Any]]:
    """Return learning modules for a track with quiz answer keys stripped."""
    valid_id = _validate_track(track_id)
    sanitized_modules: list[dict[str, Any]] = []
    for mod in LEARNING_MODULES[valid_id]:
        safe_questions = [
            {"id": q["id"], "prompt": q["prompt"], "options": list(q["options"])}
            for q in mod["questions"]
        ]
        sanitized_modules.append(
            {
                "skill": mod["skill"],
                "summary": mod["summary"],
                "resources": [dict(res) for res in mod["resources"]],
                "questions": safe_questions,
            }
        )
    return sanitized_modules


def grade_skill_quiz(sub: SkillQuizSubmission) -> SkillQuizResult:
    """Grade a skill mastery quiz submission and compute badge unlock status."""
    valid_id = _validate_track(sub.track_id)
    modules = LEARNING_MODULES[valid_id]
    target_norm = normalize_skill(sub.skill_name)
    matched_idx = next((i for i, m in enumerate(modules) if normalize_skill(m["skill"]) == target_norm), None)
    if matched_idx is None:
        raise ValueError(f"Skill module '{sub.skill_name}' not found for track '{valid_id}'.")

    module = modules[matched_idx]
    questions = module["questions"]
    correct = sum(
        1
        for idx, q in enumerate(questions)
        if idx < len(sub.answers) and sub.answers[idx] == q["correct_index"]
    )
    total = len(questions)
    score_pct = round((correct / max(1, total)) * 100)
    unlocked = score_pct >= 67
    next_mod = modules[(matched_idx + 1) % len(modules)]["skill"]
    feedback = (
        f"Verified mastery in {module['skill']} ({correct}/{total}). Badge unlocked!"
        if unlocked
        else f"Scored {correct}/{total} in {module['skill']}. Review the free resources and retry for 67%+."
    )
    token = sign_evidence_token("quiz", [module["skill"]], valid_id) if unlocked else ""
    return SkillQuizResult(
        skill_name=module["skill"],
        score_percent=score_pct,
        correct_count=correct,
        total_questions=total,
        badge_unlocked=unlocked,
        feedback=feedback,
        next_recommended_topic=next_mod if unlocked else module["skill"],
        evidence_token=token,
    )


def get_projects(track_id: CareerTrackId) -> list[dict[str, Any]]:
    """Return curated capstone projects for the requested career track."""
    valid_id = _validate_track(track_id)
    return [dict(proj) for proj in CAPSTONE_PROJECTS[valid_id]]


def rank_opportunities(track_id: CareerTrackId | None, skills: list[str]) -> list[dict[str, Any]]:
    """Rank student hackathons, fellowships, and internships by track and skill fit."""
    valid_track = _validate_track(track_id) if track_id else None
    ranked: list[dict[str, Any]] = []
    for opp in STUDENT_OPPORTUNITIES:
        matched, _ = _token_overlap(skills, opp["required_skills"])
        track_bonus = 45 if valid_track and valid_track in opp["target_tracks"] else 15
        skill_pts = round((len(matched) / max(1, len(opp["required_skills"]))) * 55)
        fit_score = min(99, track_bonus + skill_pts)
        ranked.append({**opp, "fit_score": fit_score, "matched_skills": matched})

    ranked.sort(key=lambda item: item["fit_score"], reverse=True)
    return ranked


def _review_single_bullet(bullet: str, track_skills: list[str]) -> AtsBulletRewrite:
    """Critique a single resume bullet and produce a metric-oriented rewrite."""
    words = bullet.strip().split()
    first_word = words[0].lower().rstrip(",.:;") if words else ""
    has_verb = first_word in _ACTION_VERBS
    has_metric = bool(_METRIC_RE.search(bullet))
    has_len = len(words) >= 8

    score = 35 + (25 if has_verb else 0) + (25 if has_metric else 0) + (15 if has_len else 0)
    issues: list[str] = []
    if not has_verb:
        issues.append("start with a strong engineering action verb")
    if not has_metric:
        issues.append("add quantified impact (%, ms, or scale)")
    if not has_len:
        issues.append("specify tech stack and outcome")

    issue_text = "Strong bullet." if not issues else "Needs improvement: " + "; ".join(issues) + "."
    core_hint = track_skills[0] if track_skills else "Python"
    cleaned_body = bullet.strip().rstrip(".")
    if not has_verb:
        cleaned_body = f"Engineered {cleaned_body[0].lower() + cleaned_body[1:] if cleaned_body else 'feature'}"
    improved = (
        cleaned_body
        if has_metric
        else f"{cleaned_body} using {core_hint} (add your measured result, e.g., [X% latency reduction / N users served])"
    )
    if not improved.endswith("."):
        improved += "."
    return AtsBulletRewrite(original=bullet, improved=improved, score=min(100, score), issue=issue_text)


def evaluate_ats_identity(req: AtsScoreRequest) -> AtsScoreResponse:
    """Score resume bullets, identify missing ATS keywords, and draft headline & pitch."""
    valid_id = _validate_track(req.track_id)
    meta = TRACK_CATALOG[valid_id]
    core_skills: list[str] = meta["core_skills"]

    combined_evidence = [*req.skills, *req.shipped_projects, *req.bullets]
    _, missing_keywords = _token_overlap(combined_evidence, core_skills)
    reviews = [_review_single_bullet(b, core_skills) for b in req.bullets]

    coverage_ratio = (len(core_skills) - len(missing_keywords)) / max(1, len(core_skills))
    avg_bullet = sum(r.score for r in reviews) / len(reviews) if reviews else 55.0
    project_bonus = min(15, len(req.shipped_projects) * 5)
    ats_score = max(20, min(99, round(avg_bullet * 0.6 + coverage_ratio * 25 + project_bonus)))

    top_skills = ", ".join((req.skills or core_skills)[:3])
    headline = f"{req.student_name} | Aspiring {meta['title']} | {top_skills} | Building Production Systems"
    if req.shipped_projects:
        project_phrase = f"recently built {req.shipped_projects[0]} and focus on tested, reliable delivery"
    else:
        project_phrase = f"am actively developing my portfolio for {meta['title']} roles"
    pitch = (
        f"Hi, I'm {req.student_name}, focusing on {meta['title']}. "
        f"I work with {top_skills} and {project_phrase}. "
        f"I'm excited to bring execution ownership to an engineering internship team."
    )
    return AtsScoreResponse(
        ats_score=ats_score,
        linkedin_headline=headline,
        elevator_pitch=pitch,
        bullet_reviews=reviews,
        missing_keywords=missing_keywords,
    )


def get_interview_prep(track_id: CareerTrackId) -> dict[str, Any]:
    """Return mock interview prompts (without sample answers) and outreach templates."""
    valid_id = _validate_track(track_id)
    questions = [
        {
            "question_id": q["question_id"],
            "category": q["category"],
            "prompt": q["prompt"],
            "focus_keywords": list(q["focus_keywords"]),
        }
        for q in INTERVIEW_QUESTIONS[valid_id]
    ]
    return {
        "track_id": valid_id,
        "track_title": TRACK_CATALOG[valid_id]["title"],
        "questions": questions,
        "outreach_templates": dict(OUTREACH_TEMPLATES[valid_id]),
    }


def evaluate_interview_answer(req: InterviewEvalRequest) -> InterviewEvalResponse:
    """Evaluate a mock interview answer on keyword coverage, depth, and structure."""
    valid_id = _validate_track(req.track_id)
    question = next(
        (q for q in INTERVIEW_QUESTIONS[valid_id] if q["question_id"] == req.question_id),
        None,
    )
    if question is None:
        raise ValueError(f"Question '{req.question_id}' not found in track '{valid_id}'.")

    answer_l = req.answer_text.lower()
    keywords: list[str] = question["focus_keywords"]
    hits = [kw for kw in keywords if kw in answer_l]
    word_count = len(req.answer_text.split())
    has_metric_or_tradeoff = bool(_METRIC_RE.search(answer_l)) or any(
        term in answer_l for term in ("tradeoff", "trade-off", "latency", "because", "therefore", "fallback")
    )

    kw_score = round((len(hits) / max(1, len(keywords))) * 55)
    depth_score = min(30, round((word_count / 45) * 30))
    clarity_score = 15 if has_metric_or_tradeoff else 5
    score = max(15, min(98, kw_score + depth_score + clarity_score))

    verdict = "Strong Hire Signal" if score >= 75 else ("Promising — Needs Depth" if score >= 50 else "Needs Structure")
    strengths = [
        f"Covered {len(hits)}/{len(keywords)} key engineering signals ({', '.join(hits[:4]) or 'baseline intuition'})."
    ]
    if word_count >= 35:
        strengths.append("Provided a substantive explanation rather than a one-liner.")
    improvements = [
        f"Mention missing concepts: {', '.join([k for k in keywords if k not in hits][:3])}."
    ] if len(hits) < 4 else []
    if not has_metric_or_tradeoff:
        improvements.append("Add explicit engineering trade-offs, latency/cost numbers, or failure fallbacks.")

    return InterviewEvalResponse(
        question_id=req.question_id,
        score=score,
        verdict=verdict,
        strengths=strengths,
        improvements=improvements or ["Tighten opening summary into a 1-sentence thesis before diving into details."],
        sample_strong_answer=question["sample_strong_answer"],
    )


def _round_half_up(numerator: int, denominator: int, weight: int) -> int:
    """Standard half-up rounding guaranteeing 100% Python/JavaScript scoring parity."""
    if denominator <= 0 or numerator <= 0:
        return 0
    return min(weight, math.floor((numerator / denominator) * weight + 0.5))


def calculate_readiness_breakdown(
    track_id: CareerTrackId,
    skills: list[str],
    completed_tasks: int,
    shipped_projects: list[str],
    verified_skills: list[str] | None = None,
    github_proven_skills: list[str] | None = None,
    completed_task_ids: list[str] | None = None,
    valid_task_ids: set[str] | None = None,
) -> tuple[int, dict[str, int], list[str]]:
    """Compute evidence-tiered Readiness Score, component points, and explicit assumptions."""
    try:
        valid_id = _validate_track(track_id)
    except ValueError:
        return 0, {}, ["Unknown track selected; readiness defaults to 0."]
    core_skills: list[str] = TRACK_CATALOG[valid_id]["core_skills"]
    denom = max(1, len(core_skills))
    matched_self, _ = _token_overlap(skills, core_skills)
    matched_quiz, _ = _token_overlap(verified_skills or [], core_skills)
    matched_git, _ = _token_overlap(github_proven_skills or [], core_skills)

    allowed_ids = (
        valid_task_ids
        if valid_task_ids is not None
        else {task["task_id"] for task in ROADMAP_TASKS.get(valid_id, ())}
    )
    effective_tasks = (
        len({tid for tid in completed_task_ids if tid in allowed_ids})
        if completed_task_ids
        else completed_tasks
    )
    self_pts = _round_half_up(len(matched_self), denom, 15)
    quiz_pts = _round_half_up(len(matched_quiz), denom, 25)
    task_pts = _round_half_up(min(8, max(0, effective_tasks)), 8, 25)
    unique_projects = {p.strip().lower() for p in shipped_projects if p and p.strip()}
    proof_pts = min(35, len(unique_projects) * 12 + min(11, len(matched_git) * 4))

    total = max(0, min(100, self_pts + quiz_pts + task_pts + proof_pts))
    breakdown = {
        "self_reported_skills": self_pts,
        "quiz_verified_skills": quiz_pts,
        "roadmap_execution": task_pts,
        "project_github_proof": proof_pts,
    }
    assumptions = [
        "Self-reported skills contribute at most 15/100; listing a skill never proves project completion.",
        "Quiz checks verify concept mastery (up to 25/100); practical milestones add up to 25/100.",
        "Shipped capstones and verified GitHub repos carry the highest weight (up to 35/100).",
    ]
    return total, breakdown, assumptions


def calculate_readiness_score(
    track_id: CareerTrackId,
    skills: list[str],
    completed_tasks: int,
    shipped_projects: list[str],
    verified_skills: list[str] | None = None,
    github_proven_skills: list[str] | None = None,
    completed_task_ids: list[str] | None = None,
) -> int:
    """Calculate overall 0-100 evidence-tiered CareerOS Readiness Score."""
    total, _, _ = calculate_readiness_breakdown(
        track_id=track_id,
        skills=skills,
        completed_tasks=completed_tasks,
        shipped_projects=shipped_projects,
        verified_skills=verified_skills,
        github_proven_skills=github_proven_skills,
        completed_task_ids=completed_task_ids,
    )
    return total
