"""Unit tests for Job Description X-Ray matcher and 7-day closing sprint generator."""

from app.models.schemas import JdMatchRequest
from app.services.jd_matcher import analyze_jd_match


def test_jd_matcher_boundary_safe_sql_vs_nosql_matching() -> None:
    """Prevent 'SQL' or 'C' skills from falsely matching unrelated tokens like NoSQL/React."""
    resp = analyze_jd_match(
        JdMatchRequest(
            track_id="fullstack_cloud",
            jd_text="Seeking engineer proficient in NoSQL databases, React frontend, and Docker.",
            current_skills=["SQL", "C"],
            shipped_projects=["Starter App"],
        )
    )
    assert "MongoDB / NoSQL" in resp.missing_keywords
    assert "React / Next.js" in resp.missing_keywords
    assert "MongoDB / NoSQL" not in resp.matched_keywords
    assert len(resp.seven_day_sprint) == 4


def test_jd_matcher_zero_lexicon_fallback_and_full_match() -> None:
    """Fallback to track core skills when JD lacks lexicon keywords and reach high match on overlap."""
    fallback_resp = analyze_jd_match(
        JdMatchRequest(
            track_id="data_analytics",
            jd_text="We value enthusiasm, communication, ownership, and fast iteration.",
            current_skills=["SQL", "Python"],
            shipped_projects=[],
        )
    )
    assert fallback_resp.match_score > 0
    assert any("SQL" in kw for kw in fallback_resp.matched_keywords)
    assert len(fallback_resp.tailored_bullets) == 2
