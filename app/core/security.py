"""Security middleware, input sanitization, and sliding-window rate limiting."""

from collections import defaultdict, deque
import base64
import hashlib
import hmac
import html
import json
import os
import re
import secrets
import time
from typing import Callable

_RUNTIME_EVIDENCE_SECRET = os.getenv("EVIDENCE_SIGNING_SECRET", "").strip() or secrets.token_hex(32)


def _get_signing_key() -> bytes:
    """Return HMAC signing key from env or per-process cryptographic secret."""
    configured = os.getenv("EVIDENCE_SIGNING_SECRET", "").strip()
    return (configured or _RUNTIME_EVIDENCE_SECRET).encode("utf-8")


def sign_evidence_token(kind: str, skills: list[str], track_id: str = "") -> str:
    """Create a server-signed HMAC-SHA256 token certifying quiz or GitHub proof."""
    normalized = sorted({sanitize_text(s, 60) for s in skills if sanitize_text(s, 60)})
    payload = {"k": kind, "t": track_id, "s": normalized}
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    b64 = base64.urlsafe_b64encode(raw).decode("ascii")
    sig = hmac.new(_get_signing_key(), b64.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{b64}.{sig}"


def verify_evidence_tokens(tokens: list[str], track_id: str = "") -> tuple[list[str], list[str]]:
    """Verify HMAC-signed evidence tokens and return (quiz_skills, github_skills)."""
    quiz_skills: list[str] = []
    github_skills: list[str] = []
    key = _get_signing_key()
    for token in tokens[:30]:
        if not isinstance(token, str) or "." not in token:
            continue
        b64, sig = token.split(".", 1)
        expected = hmac.new(key, b64.encode("ascii"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            continue
        try:
            payload = json.loads(base64.urlsafe_b64decode(b64.encode("ascii")).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            continue
        if not isinstance(payload, dict):
            continue
        if payload.get("k") == "quiz" and (not track_id or payload.get("t") == track_id):
            quiz_skills.extend(str(s) for s in payload.get("s", []) if isinstance(s, str))
        elif payload.get("k") == "github":
            github_skills.extend(str(s) for s in payload.get("s", []) if isinstance(s, str))
    return quiz_skills, github_skills

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware


_CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def sanitize_text(value: str, max_length: int = 1000) -> str:
    """Strip control characters, collapse unsafe edges, and bound text length."""
    cleaned = _CONTROL_CHAR_RE.sub("", value or "").strip()
    return cleaned[:max_length]


def escape_html_text(value: str) -> str:
    """Escape HTML special characters for safe server-rendered or exported snippets."""
    return html.escape(sanitize_text(value, max_length=2000), quote=True)


class SlidingWindowRateLimiter:
    """Thread-safe in-memory per-IP sliding-window rate limiter."""

    def __init__(self, max_requests: int = 60, window_seconds: int = 60) -> None:
        """Initialize sliding-window bucket configuration."""
        self.max_requests = max(1, max_requests)
        self.window_seconds = max(1, window_seconds)
        self._buckets: dict[str, deque[float]] = defaultdict(deque)

    def allow_request(self, client_key: str, now: float | None = None) -> tuple[bool, int]:
        """Check whether the client is within its rate limit and return remaining quota."""
        current_time = now if now is not None else time.monotonic()
        cutoff = current_time - self.window_seconds
        bucket = self._buckets[client_key]

        while bucket and bucket[0] <= cutoff:
            bucket.popleft()

        if len(bucket) >= self.max_requests:
            return False, 0

        bucket.append(current_time)
        return True, max(0, self.max_requests - len(bucket))

    def reset(self) -> None:
        """Clear all tracked rate-limit buckets (primarily for test isolation)."""
        self._buckets.clear()


class SecurityMiddleware(BaseHTTPMiddleware):
    """Attach OWASP security headers and enforce per-IP rate limits on /api routes."""

    def __init__(self, app, rate_limiter: SlidingWindowRateLimiter) -> None:
        """Configure middleware with an injected rate limiter."""
        super().__init__(app)
        self.rate_limiter = rate_limiter

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Apply rate limiting to API endpoints and inject security headers on responses."""
        if request.url.path.startswith("/api/") and request.url.path != "/api/health":
            client_ip = request.client.host if request.client else "unknown"
            allowed, remaining = self.rate_limiter.allow_request(client_ip)
            if not allowed:
                return JSONResponse(
                    status_code=429,
                    content={
                        "error": "rate_limit_exceeded",
                        "message": "Too many requests. Please wait a minute and retry.",
                    },
                    headers={"Retry-After": "60"},
                )
            response = await call_next(request)
            response.headers["X-RateLimit-Remaining"] = str(remaining)
        else:
            response = await call_next(request)
            if request.url.path.startswith("/static/"):
                response.headers.setdefault("Cache-Control", "public, max-age=300")

        self._apply_security_headers(response)
        return response

    @staticmethod
    def _apply_security_headers(response: Response) -> None:
        """Inject defensive HTTP headers without breaking static or Google Fonts assets."""
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com; "
            "script-src 'self'; "
            "img-src 'self' data:; "
            "connect-src 'self';"
        )
