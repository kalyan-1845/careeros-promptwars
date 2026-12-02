"""Live GitHub Proof-of-Work analyzer with TTL cache and graceful fallback."""

from collections import OrderedDict
import time
from typing import Any

import httpx

from app.models.schemas import (
    CareerTrackId,
    GitHubAnalyzeRequest,
    GitHubAnalyzeResponse,
    GitHubRepoSummary,
)
from app.services.career_data import TRACK_CATALOG

_GITHUB_API = "https://api.github.com/users/{username}/repos?sort=updated&per_page=10"

_TOPIC_SKILL_MAP = {
    "python": "Python",
    "fastapi": "FastAPI",
    "langchain": "LangChain",
    "pytorch": "PyTorch",
    "tensorflow": "TensorFlow",
    "rag": "RAG Pipelines",
    "llm": "LLMs & Prompting",
    "ai": "Generative AI",
    "react": "React",
    "next": "Next.js",
    "typescript": "TypeScript",
    "javascript": "JavaScript",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "sql": "SQL",
    "postgres": "PostgreSQL",
    "tailwind": "Tailwind CSS",
    "security": "OWASP Security",
    "cloud": "Cloud Run / GCP",
}


class GitHubAnalyzerService:
    """Fetches public GitHub repositories and converts real code activity into Proof-of-Work."""

    def __init__(self, ttl_seconds: float = 300.0, max_entries: int = 64) -> None:
        self._ttl_seconds = ttl_seconds
        self._max_entries = max(1, max_entries)
        self._cache: OrderedDict[str, tuple[float, GitHubAnalyzeResponse]] = OrderedDict()

    def clear_cache(self) -> None:
        """Clear cached GitHub responses."""
        self._cache.clear()

    def _get_cached(self, key: str) -> GitHubAnalyzeResponse | None:
        """Return cached GitHub audit if within TTL."""
        entry = self._cache.get(key)
        if entry is None:
            return None
        created_at, payload = entry
        if time.monotonic() - created_at > self._ttl_seconds:
            self._cache.pop(key, None)
            return None
        self._cache.move_to_end(key)
        return payload.model_copy(update={"mode": "cached"})

    def _set_cached(self, key: str, payload: GitHubAnalyzeResponse) -> None:
        """Store GitHub audit inside bounded LRU cache."""
        self._cache[key] = (time.monotonic(), payload)
        self._cache.move_to_end(key)
        while len(self._cache) > self._max_entries:
            self._cache.popitem(last=False)

    async def analyze(self, req: GitHubAnalyzeRequest) -> GitHubAnalyzeResponse:
        """Analyze a public GitHub profile or fall back cleanly on rate-limit/network errors."""
        cache_key = f"{req.username.lower()}::{req.track_id}"
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        raw_repos = await self._fetch_repos(req.username)
        if raw_repos is None:
            result = self._build_fallback(req)
        elif not raw_repos:
            result = self._build_empty_user_result(req)
        else:
            result = self._score_live_repos(req, raw_repos)

        self._set_cached(cache_key, result)
        return result

    @staticmethod
    async def _fetch_repos(username: str) -> list[dict[str, Any]] | None:
        """Fetch public non-fork-first repositories from GitHub REST API."""
        url = _GITHUB_API.format(username=username)
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "CareerOS-Agent"}
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get(url, headers=headers)
            if resp.status_code == 200:
                data = resp.json()
                return data if isinstance(data, list) else None
            if resp.status_code == 404:
                return []
        except (httpx.TimeoutException, httpx.RequestError, ValueError):
            pass
        return None

    @staticmethod
    def _extract_skills_from_repo(repo: dict[str, Any]) -> list[str]:
        """Infer normalized engineering skills from repo language, topics, and description."""
        found: list[str] = []
        lang = str(repo.get("language") or "").strip()
        if lang:
            found.append(lang)
        blob = " ".join(
            [
                str(repo.get("name") or ""),
                str(repo.get("description") or ""),
                " ".join(str(t) for t in (repo.get("topics") or [])),
            ]
        ).lower()
        for token, skill_label in _TOPIC_SKILL_MAP.items():
            if token in blob and skill_label not in found:
                found.append(skill_label)
        return found

    def _score_live_repos(
        self, req: GitHubAnalyzeRequest, raw_repos: list[dict[str, Any]]
    ) -> GitHubAnalyzeResponse:
        """Transform raw GitHub API repo objects into verified Proof-of-Work insights."""
        non_forks = [r for r in raw_repos if not r.get("fork")] or raw_repos
        sorted_repos = sorted(
            non_forks,
            key=lambda r: (int(r.get("stargazers_count") or 0), str(r.get("pushed_at") or "")),
            reverse=True,
        )[:6]

        detected_skills: list[str] = ["Git"]
        summaries: list[GitHubRepoSummary] = []
        total_stars = sum(int(r.get("stargazers_count") or 0) for r in raw_repos)

        for repo in sorted_repos:
            for skill in self._extract_skills_from_repo(repo):
                if skill not in detected_skills:
                    detected_skills.append(skill)
            summaries.append(self._to_repo_summary(repo))

        lang_count = len({s.language for s in summaries if s.language != "Multi-Stack"})
        score = min(100, 20 + len(non_forks) * 7 + min(25, total_stars * 2) + lang_count * 6)
        track_title = TRACK_CATALOG[req.track_id]["title"]
        return GitHubAnalyzeResponse(
            username=req.username,
            mode="github_live",
            proof_of_work_score=score,
            detected_skills=detected_skills[:12],
            total_stars=total_stars,
            public_repo_count=len(raw_repos),
            repos=summaries,
            recommendation=(
                f"Verified {len(raw_repos)} public repos ({total_stars} stars) for @{req.username}. "
                f"Import your top 2 repos into your {track_title} ATS resume."
            ),
        )

    @staticmethod
    def _to_repo_summary(repo: dict[str, Any]) -> GitHubRepoSummary:
        """Format one GitHub repo with a strong STAR-style resume bullet."""
        name = str(repo.get("name") or "project")
        desc = str(repo.get("description") or "Production engineering repository").strip()
        lang = str(repo.get("language") or "Multi-Stack").strip()
        stars = int(repo.get("stargazers_count") or 0)
        url = str(repo.get("html_url") or f"https://github.com/{name}")
        star_phrase = f" earning {stars}+ GitHub stars" if stars > 0 else ""
        bullet = f"Built {name} ({lang}) — {desc.rstrip('.')}{star_phrase}."
        return GitHubRepoSummary(
            name=name,
            description=desc[:180],
            language=lang,
            stars=stars,
            url=url,
            resume_bullet=bullet[:300],
        )

    @staticmethod
    def _build_empty_user_result(req: GitHubAnalyzeRequest) -> GitHubAnalyzeResponse:
        """Handle missing GitHub username or 0 public repositories gracefully."""
        return GitHubAnalyzeResponse(
            username=req.username,
            mode="github_live",
            proof_of_work_score=10,
            detected_skills=["Git"],
            total_stars=0,
            public_repo_count=0,
            repos=[],
            recommendation=(
                f"No public repositories found for @{req.username}. "
                "Ship a capstone in Block 4 to establish public Proof-of-Work."
            ),
        )

    @staticmethod
    def _build_fallback(req: GitHubAnalyzeRequest) -> GitHubAnalyzeResponse:
        """Provide deterministic fallback when GitHub API is offline or rate-limited."""
        track_meta = TRACK_CATALOG[req.track_id]
        core = track_meta["core_skills"][:3]
        return GitHubAnalyzeResponse(
            username=req.username,
            mode="offline_fallback",
            proof_of_work_score=35,
            detected_skills=["Git", *core],
            total_stars=0,
            public_repo_count=1,
            repos=[
                GitHubRepoSummary(
                    name=f"{req.username}-starter-portfolio",
                    description="GitHub REST API temporarily rate-limited; starter Proof-of-Work template.",
                    language=core[0] if core else "Python",
                    stars=0,
                    url=f"https://github.com/{req.username}",
                    resume_bullet=f"Engineered {track_meta['title']} starter service using {', '.join(core)} with automated tests.",
                )
            ],
            recommendation="GitHub API rate limit reached or offline; retry in a minute or import starter template.",
        )


github_analyzer_service = GitHubAnalyzerService()
