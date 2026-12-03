"""ATS resume bullet critique and mock interview evaluation engine."""

import re
from typing import Any

from app.core.matching import skill_matches
from app.models.schemas import (
    AtsBulletRewrite,
    AtsScoreRequest,
    AtsScoreResponse,
    CareerTrackId,
    InterviewEvalRequest,
    InterviewEvalResponse,
)
from app.services.career_data import (
    INTERVIEW_QUESTIONS,
    OUTREACH_TEMPLATES,
    TRACK_CATALOG,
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
_METRIC_RE = re.compile(
    r"(\d+%|\d+x|\d+\+|\b\d+\s*(?:ms|s|sec|minutes?|hrs?|hours?|users?|pdfs?|requests?|repos?))",
    re.I,
)


def _validate_track(track_id: str) -> CareerTrackId:
    """Ensure track_id exists in the CareerOS catalog."""
    if track_id not in TRACK_CATALOG:
        raise ValueError(f"Unknown career track '{track_id}'.")
    return track_id  # type: ignore[return-value]


def _missing_skills(evidence: list[str], target_skills: list[str]) -> list[str]:
    """Return target skills not matched by any item in the provided evidence."""
    cleaned = [item.strip() for item in evidence if item and item.strip()]
    return [
        target
        for target in target_skills
        if not any(skill_matches(item, target) for item in cleaned)
    ]


def _score_bullet_metrics_and_action(bullet: str) -> tuple[int, bool, bool, list[str]]:
    """Score a resume bullet for action verb, quantified metric, and sufficient detail."""
    words = bullet.strip().split()
    first_word = words[0].lower().rstrip(",.:;") if words else ""
    has_verb = first_word in _ACTION_VERBS
    has_metric = bool(_METRIC_RE.search(bullet))
    has_len = len(words) >= 8

    checks = (
        (has_verb, 25, "start with a strong engineering action verb"),
        (has_metric, 25, "add quantified impact (%, ms, or scale)"),
        (has_len, 15, "specify tech stack and outcome"),
    )
    score = 35 + sum(pts for passed, pts, _ in checks if passed)
    issues = [msg for passed, _, msg in checks if not passed]
    return min(100, score), has_verb, has_metric, issues


def _review_single_bullet(bullet: str, track_skills: list[str]) -> AtsBulletRewrite:
    """Critique a single resume bullet and produce a metric-oriented rewrite."""
    score, has_verb, has_metric, issues = _score_bullet_metrics_and_action(bullet)
    issue_text = "Strong bullet." if not issues else f"Needs improvement: {'; '.join(issues)}."
    core_hint = track_skills[0] if track_skills else "Python"
    cleaned_body = bullet.strip().rstrip(".")
    if not has_verb:
        lead = cleaned_body[0].lower() + cleaned_body[1:] if cleaned_body else "feature"
        cleaned_body = f"Engineered {lead}"
    improved = (
        cleaned_body
        if has_metric
        else f"{cleaned_body} using {core_hint} (add your measured result, e.g., [X% latency reduction / N users served])"
    )
    if not improved.endswith("."):
        improved += "."
    return AtsBulletRewrite(original=bullet, improved=improved, score=score, issue=issue_text)


def evaluate_ats_identity(req: AtsScoreRequest) -> AtsScoreResponse:
    """Score resume bullets, identify missing ATS keywords, and draft headline & pitch."""
    valid_id = _validate_track(req.track_id)
    meta = TRACK_CATALOG[valid_id]
    core_skills: list[str] = meta["core_skills"]

    combined_evidence = [*req.skills, *req.shipped_projects, *req.bullets]
    missing_keywords = _missing_skills(combined_evidence, core_skills)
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


def _build_interview_feedback(
    hits: list[str],
    keywords: list[str],
    word_count: int,
    has_metric_or_tradeoff: bool,
    score: int,
) -> tuple[str, list[str], list[str]]:
    """Build verdict, strengths, and improvement guidance for a scored interview answer."""
    verdict = (
        "Strong Hire Signal"
        if score >= 75
        else ("Promising — Needs Depth" if score >= 50 else "Needs Structure")
    )
    hit_summary = ", ".join(hits[:4]) or "baseline intuition"
    strengths = [f"Covered {len(hits)}/{len(keywords)} key engineering signals ({hit_summary})."]
    if word_count >= 35:
        strengths.append("Provided a substantive explanation rather than a one-liner.")

    missing = [k for k in keywords if k not in hits][:3]
    improvements = [f"Mention missing concepts: {', '.join(missing)}."] if len(hits) < 4 else []
    if not has_metric_or_tradeoff:
        improvements.append(
            "Add explicit engineering trade-offs, latency/cost numbers, or failure fallbacks."
        )
    final_improvements = improvements or [
        "Tighten opening summary into a 1-sentence thesis before diving into details."
    ]
    return verdict, strengths, final_improvements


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
        term in answer_l
        for term in ("tradeoff", "trade-off", "latency", "because", "therefore", "fallback")
    )

    kw_score = round((len(hits) / max(1, len(keywords))) * 55)
    depth_score = min(30, round((word_count / 45) * 30))
    clarity_score = 15 if has_metric_or_tradeoff else 5
    score = max(15, min(98, kw_score + depth_score + clarity_score))

    verdict, strengths, improvements = _build_interview_feedback(
        hits, keywords, word_count, has_metric_or_tradeoff, score
    )
    return InterviewEvalResponse(
        question_id=req.question_id,
        score=score,
        verdict=verdict,
        strengths=strengths,
        improvements=improvements,
        sample_strong_answer=question["sample_strong_answer"],
    )
