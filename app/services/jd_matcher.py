"""Job Description X-Ray matcher and 7-Day Closing Sprint generator (Block 7)."""

import re

from app.models.schemas import JdMatchRequest, JdMatchResponse, JdSprintDay
from app.services.career_data import TRACK_CATALOG

_TECH_LEXICON: list[tuple[str, tuple[str, ...]]] = [
    ("Python", ("python",)),
    ("FastAPI", ("fastapi",)),
    ("Django / Flask", ("django", "flask")),
    ("TypeScript", ("typescript",)),
    ("JavaScript", ("javascript", "es6")),
    ("React / Next.js", ("react", "next.js", "nextjs")),
    ("Node.js", ("node.js", "nodejs", "express")),
    ("SQL / PostgreSQL", ("sql", "postgresql", "postgres", "mysql")),
    ("MongoDB / NoSQL", ("mongodb", "nosql", "firestore")),
    ("Docker", ("docker", "container")),
    ("Kubernetes", ("kubernetes", "k8s")),
    ("Google Cloud / Cloud Run", ("gcp", "google cloud", "cloud run")),
    ("AWS", ("aws", "ec2", "lambda", "s3")),
    ("PyTorch / TensorFlow", ("pytorch", "tensorflow")),
    ("LLMs & Prompting", ("llm", "generative ai", "gemini", "openai", "gpt")),
    ("RAG & Vector DBs", ("rag", "retrieval", "vector", "embeddings", "langchain")),
    ("REST APIs", ("rest api", "restful", "apis", "openapi")),
    ("Git & CI/CD", ("git", "github actions", "ci/cd")),
    ("Automated Testing", ("pytest", "unit test", "testing", "jest", "vitest")),
    ("Linux / Networking", ("linux", "networking", "bash")),
    ("Cybersecurity / OWASP", ("owasp", "security", "vulnerability", "siem")),
    ("Data Visualization", ("power bi", "tableau", "pandas", "numpy")),
]


def _extract_jd_keywords(jd_text: str, track_skills: list[str]) -> list[str]:
    """Extract normalized technical keywords from pasted job description text."""
    text_l = re.sub(r"\s+", " ", jd_text.lower())
    found: list[str] = []
    for canonical, aliases in _TECH_LEXICON:
        if any(_contains_alias(text_l, alias) for alias in aliases):
            found.append(canonical)
    if not found:
        return list(track_skills[:5])
    return found[:10]


def _contains_alias(text_l: str, alias: str) -> bool:
    """Check token boundaries carefully to avoid substring false positives."""
    if len(alias) <= 3 and alias.isalpha():
        return re.search(rf"\b{re.escape(alias)}\b", text_l) is not None
    return alias in text_l


def _split_matched_missing(
    jd_keywords: list[str], current_skills: list[str]
) -> tuple[list[str], list[str]]:
    """Compare JD keywords against student's current verified/listed skills."""
    user_norm = [s.strip().lower() for s in current_skills if s.strip()]
    matched: list[str] = []
    missing: list[str] = []
    for kw in jd_keywords:
        parts = [p.strip().lower() for p in re.split(r"[/&]", kw) if p.strip()]
        is_hit = any(
            kw.lower() in u or u in kw.lower() or any(p in u or u in p for p in parts)
            for u in user_norm
        )
        (matched if is_hit else missing).append(kw)
    return matched, missing


def _detect_role_title(jd_text: str, default_title: str) -> str:
    """Infer target role headline from the first clean line or keywords."""
    first_line = next((ln.strip() for ln in jd_text.splitlines() if ln.strip()), "")
    if 4 <= len(first_line) <= 75:
        return first_line
    return f"{default_title} Intern / Junior Role"


def _build_seven_day_sprint(missing: list[str], track_title: str) -> list[JdSprintDay]:
    """Generate a targeted 7-day execution sprint closing the top missing JD gaps."""
    s1 = missing[0] if len(missing) > 0 else f"{track_title} Core"
    s2 = missing[1] if len(missing) > 1 else "System Design & Trade-offs"
    s3 = missing[2] if len(missing) > 2 else "Automated Tests & CI/CD"
    return [
        JdSprintDay(
            window="Days 1–2",
            focus_skill=s1,
            action_plan=f"Complete a focused 3-hour hands-on build using {s1} and pass a Block 3 skill check.",
        ),
        JdSprintDay(
            window="Days 3–4",
            focus_skill=s2,
            action_plan=f"Integrate {s2} into your flagship capstone repo with clean README architecture notes.",
        ),
        JdSprintDay(
            window="Days 5–6",
            focus_skill=s3,
            action_plan=f"Add {s3}, deploy live on Cloud Run/Docker, and import the updated repo in Block 4.",
        ),
        JdSprintDay(
            window="Day 7",
            focus_skill="ATS + Mock Interview",
            action_plan="Regenerate ATS bullets with metrics, complete 1 timed mock interview, and send custom DM.",
        ),
    ]


def analyze_jd_match(req: JdMatchRequest) -> JdMatchResponse:
    """Score student fit against a pasted job description and build a 7-day sprint."""
    track_meta = TRACK_CATALOG[req.track_id]
    jd_keywords = _extract_jd_keywords(req.jd_text, track_meta["core_skills"])
    matched, missing = _split_matched_missing(jd_keywords, req.current_skills)

    kw_score = round((len(matched) / max(1, len(jd_keywords))) * 75)
    project_bonus = min(25, len(req.shipped_projects) * 12)
    match_score = max(15, min(99, kw_score + project_bonus))

    role = _detect_role_title(req.jd_text, track_meta["title"])
    focus_missing = missing[:2] or matched[:2]
    bullets = [
        f"Engineered production {track_meta['title']} modules leveraging {', '.join(matched[:3] or track_meta['core_skills'][:2])} with automated validation and 99% uptime.",
        f"Designed measurable workflows incorporating {' & '.join(focus_missing)} backed by clean documentation and reproducible deployment.",
    ]
    proof = req.shipped_projects[0] if req.shipped_projects else f"my {track_meta['title']} capstone"
    outreach = (
        f"Hi Hiring Team — I noticed your opening for {role}. I've built {proof} using "
        f"{', '.join(matched[:3] or track_meta['core_skills'][:2])} and would love to share how it solves your team's goals."
    )
    return JdMatchResponse(
        match_score=match_score,
        detected_role=role,
        matched_keywords=matched,
        missing_keywords=missing,
        tailored_bullets=bullets,
        seven_day_sprint=_build_seven_day_sprint(missing, track_meta["title"]),
        tailored_outreach=outreach,
    )
