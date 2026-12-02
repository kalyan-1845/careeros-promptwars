"""Unit tests for pure domain logic in app/services/career_engine.py."""

import pytest

from app.models.schemas import (
    AtsScoreRequest,
    InterviewEvalRequest,
    RoadmapRequest,
    SkillQuizSubmission,
    StudentProfileInput,
)
from app.services.career_data import LEARNING_MODULES
from app.services.career_engine import (
    build_roadmap,
    calculate_readiness_score,
    compute_discover,
    evaluate_ats_identity,
    evaluate_interview_answer,
    get_learning_modules,
    grade_skill_quiz,
    rank_opportunities,
)


def test_compute_discover_ranks_matching_track_first() -> None:
    """Students with AI/ML skills and interests should rank ai_ml_engineer at the top."""
    profile = StudentProfileInput(
        name="Aarav",
        year_of_study="3rd Year B.Tech",
        interests=["ai", "llm", "machine learning"],
        current_skills=["Python", "PyTorch", "FastAPI"],
        weekly_hours=15,
        goal_timeline_weeks=12,
        career_confusion_note="Interested in building RAG agents and deep learning systems.",
    )
    result = compute_discover(profile)

    assert result.recommended_track == "ai_ml_engineer"
    assert len(result.recommendations) == 5
    scores = [rec.match_score for rec in result.recommendations]
    assert scores == sorted(scores, reverse=True)
    top = result.recommendations[0]
    assert top.track_id == "ai_ml_engineer"
    assert "Python" in top.matched_skills
    assert "Aarav" in result.clarity_summary


def test_build_roadmap_marks_completed_tasks_and_skills() -> None:
    """Roadmap builder marks tasks done via both task_id and matching current_skills."""
    req = RoadmapRequest(
        track_id="ai_ml_engineer",
        current_skills=["Python"],
        weekly_hours=12,
        completed_task_ids=["aiml-p1-2"],
    )
    roadmap = build_roadmap(req)

    assert roadmap.track_id == "ai_ml_engineer"
    assert len(roadmap.tasks) == 8
    completed_ids = {task.task_id for task in roadmap.tasks if task.completed}
    assert "aiml-p1-1" in completed_ids  # linked_skill == Python
    assert "aiml-p1-2" in completed_ids  # explicitly completed
    assert roadmap.completion_percent == 25
    assert roadmap.total_weeks >= 4
    assert "Phase 2" in roadmap.next_best_action


def test_get_learning_modules_strips_correct_index() -> None:
    """Learning modules returned to clients must never leak quiz correct_index."""
    modules = get_learning_modules("ai_ml_engineer")
    assert len(modules) >= 1
    for module in modules:
        assert "questions" in module
        for question in module["questions"]:
            assert "correct_index" not in question
            assert set(question.keys()) == {"id", "prompt", "options"}
            assert len(question["options"]) == 4


def test_grade_skill_quiz_pass_and_fail_paths() -> None:
    """Quiz grading unlocks badge at >=67% and withholds badge on low scores."""
    pytorch_questions = LEARNING_MODULES["ai_ml_engineer"][0]["questions"]
    correct_answers = [q["correct_index"] for q in pytorch_questions]

    pass_result = grade_skill_quiz(
        SkillQuizSubmission(
            track_id="ai_ml_engineer",
            skill_name="PyTorch",
            answers=correct_answers,
        )
    )
    assert pass_result.skill_name == "PyTorch"
    assert pass_result.score_percent == 100
    assert pass_result.correct_count == len(pytorch_questions)
    assert pass_result.badge_unlocked is True
    assert pass_result.next_recommended_topic != "PyTorch"

    wrong_answers = [(idx + 1) % 4 for idx in correct_answers]
    fail_result = grade_skill_quiz(
        SkillQuizSubmission(
            track_id="ai_ml_engineer",
            skill_name="PyTorch",
            answers=wrong_answers,
        )
    )
    assert fail_result.score_percent == 0
    assert fail_result.badge_unlocked is False
    assert fail_result.next_recommended_topic == "PyTorch"


def test_grade_skill_quiz_unknown_skill_raises_value_error() -> None:
    """Unknown skill names raise ValueError cleanly."""
    with pytest.raises(ValueError, match="not found"):
        grade_skill_quiz(
            SkillQuizSubmission(
                track_id="ai_ml_engineer",
                skill_name="NonExistentSkill",
                answers=[0, 1, 1],
            )
        )


def test_rank_opportunities_prioritizes_track_and_skill_overlap() -> None:
    """Opportunities matching target track and skills sort ahead of unrelated ones."""
    ranked = rank_opportunities("ai_ml_engineer", ["Python", "PyTorch", "RAG & Vector DBs"])
    assert len(ranked) >= 3
    scores = [opp["fit_score"] for opp in ranked]
    assert scores == sorted(scores, reverse=True)
    assert "ai_ml_engineer" in ranked[0]["target_tracks"]
    assert all(0 <= opp["fit_score"] <= 99 for opp in ranked)


def test_evaluate_ats_identity_critiques_weak_and_strong_bullets() -> None:
    """ATS evaluator flags weak bullets, rewrites with metrics, and detects keyword gaps."""
    req = AtsScoreRequest(
        track_id="fullstack_cloud",
        student_name="Diya",
        skills=["TypeScript", "React"],
        shipped_projects=["Realtime Collaboration Board"],
        bullets=[
            "worked on backend api",
            "Architected PostgreSQL query layer reducing p95 latency by 45% across 10k requests.",
        ],
    )
    res = evaluate_ats_identity(req)

    assert 20 <= res.ats_score <= 99
    assert "Diya" in res.linkedin_headline
    assert "Diya" in res.elevator_pitch
    assert len(res.bullet_reviews) == 2

    weak_review, strong_review = res.bullet_reviews
    assert weak_review.score < strong_review.score
    assert "Needs improvement" in weak_review.issue
    assert strong_review.issue == "Strong bullet."
    assert "Docker" in res.missing_keywords


def test_evaluate_interview_answer_scores_keywords_and_tradeoffs() -> None:
    """Strong technical answers score higher than vague short answers."""
    strong_req = InterviewEvalRequest(
        track_id="ai_ml_engineer",
        question_id="aiml-iq-1",
        answer_text=(
            "To reduce hallucinations in RAG, I use semantic chunking and hybrid BM25 plus vector "
            "retrieval with a cross-encoder rerank step. We enforce inline citation grounding and "
            "run an automated eval suite tracking faithfulness and p95 latency under 400ms, "
            "because strict fallback handling prevents bad outputs."
        ),
        skills=["Python", "RAG & Vector DBs"],
    )
    weak_req = InterviewEvalRequest(
        track_id="ai_ml_engineer",
        question_id="aiml-iq-1",
        answer_text="I would just ask the model nicely to be accurate.",
        skills=[],
    )

    strong_res = evaluate_interview_answer(strong_req)
    weak_res = evaluate_interview_answer(weak_req)

    assert strong_res.score >= 75
    assert strong_res.verdict == "Strong Hire Signal"
    assert weak_res.score < strong_res.score
    assert len(strong_res.sample_strong_answer) > 20


def test_calculate_readiness_score_progression_and_bounds() -> None:
    """Readiness score scales monotonically with skills, tasks, and shipped projects in [0, 100]."""
    empty_score = calculate_readiness_score("ai_ml_engineer", [], 0, [])
    mid_score = calculate_readiness_score("ai_ml_engineer", ["Python", "PyTorch"], 4, ["RAG Bot"])
    full_score = calculate_readiness_score(
        "ai_ml_engineer",
        ["Python", "PyTorch", "RAG & Vector DBs", "FastAPI", "LLM Evaluation", "Docker"],
        10,
        ["Project A", "Project B", "Project C"],
    )

    assert empty_score == 0
    assert 0 < mid_score < full_score <= 100
    assert full_score == 100
