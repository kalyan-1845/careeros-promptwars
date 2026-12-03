"""Security middleware, input sanitization, PII scrubbing, and sliding-window rate limiting."""

import base64
from collections import deque
from collections.abc import Awaitable, Callable
import hashlib
import hmac
import json
import os
import re
import secrets
import threading
import time

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

_RUNTIME_EVIDENCE_SECRET = os.getenv("EVIDENCE_SIGNING_SECRET", "").strip() or secrets.token_hex(32)
_EVIDENCE_TTL_SECONDS = 86400

_CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_API_KEY_RE = re.compile(
    r"\b(?:AIza[0-9A-Za-z\-_]{16,}|ghp_[0-9A-Za-z]{16,}|gho_[0-9A-Za-z]{16,}|"
    r"github_pat_[0-9A-Za-z_]{16,}|sk-(?:proj-|live-|test-)?[0-9A-Za-z\-_]{16,})\b"
)
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PHONE_RE = re.compile(
    r"(?<!\w)(?:\+?\d{1,3}[\s.-]+)?(?:\(\d{2,4}\)[\s.-]*\d{3,4}[\s.-]*\d{3,4}|"
    r"\d{3}[\s.-]\d{3}[\s.-]\d{4}|\d{5}[\s.-]\d{5}|\+?\d{10,13})(?!\w)"
)


def _get_signing_key() -> bytes:
    """Return HMAC signing key from env or per-process cryptographic secret."""
    configured = os.getenv("EVIDENCE_SIGNING_SECRET", "").strip()
    return (configured or _RUNTIME_EVIDENCE_SECRET).encode("utf-8")


def sign_evidence_token(kind: str, skills: list[str], track_id: str = "") -> str:
    """Create a server-signed HMAC-SHA256 token certifying quiz or GitHub proof."""
    normalized = sorted({sanitize_text(s, 60) for s in skills if sanitize_text(s, 60)})
    payload = {
        "k": kind,
        "t": track_id,
        "s": normalized,
        "exp": int(time.time()) + _EVIDENCE_TTL_SECONDS,
    }
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    b64 = base64.urlsafe_b64encode(raw).decode("ascii")
    sig = hmac.new(_get_signing_key(), b64.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{b64}.{sig}"


def _decode_verified_payload(token: str, key: bytes) -> dict | None:
    """Verify token HMAC signature, decode JSON payload, and enforce optional expiry."""
    if not isinstance(token, str) or "." not in token:
        return None
    b64, sig = token.split(".", 1)
    expected = hmac.new(key, b64.encode("ascii"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    try:
        payload = json.loads(base64.urlsafe_b64decode(b64.encode("ascii")).decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None
    if not isinstance(payload, dict):
        return None
    exp = payload.get("exp")
    if isinstance(exp, (int, float)) and time.time() > exp:
        return None
    return payload


def verify_evidence_tokens(tokens: list[str], track_id: str = "") -> tuple[list[str], list[str]]:
    """Verify HMAC-signed evidence tokens and return (quiz_skills, github_skills)."""
    quiz_skills: list[str] = []
    github_skills: list[str] = []
    key = _get_signing_key()
    for token in tokens[:30]:
        payload = _decode_verified_payload(token, key)
        if payload is None:
            continue
        skills = [str(s) for s in payload.get("s", []) if isinstance(s, str)]
        if payload.get("k") == "quiz" and (not track_id or payload.get("t") == track_id):
            quiz_skills.extend(skills)
        elif payload.get("k") == "github":
            github_skills.extend(skills)
    return quiz_skills, github_skills


def sanitize_text(value: str, max_length: int = 1000) -> str:
    """Strip control characters, collapse unsafe edges, and bound text length."""
    cleaned = _CONTROL_CHAR_RE.sub("", value or "").strip()
    return cleaned[:max_length]


def scrub_pii(text: str) -> str:
    """Redact API keys, email addresses, and phone numbers before external LLM calls."""
    if not isinstance(text, str) or not text:
        return ""
    scrubbed = _API_KEY_RE.sub("[REDACTED_KEY]", text)
    scrubbed = _EMAIL_RE.sub("[REDACTED_EMAIL]", scrubbed)
    return _PHONE_RE.sub("[REDACTED_PHONE]", scrubbed)


class SlidingWindowRateLimiter:
    """Thread-safe in-memory per-IP sliding-window rate limiter."""

    def __init__(
        self, max_requests: int = 60, window_seconds: int = 60, max_buckets: int = 2048
    ) -> None:
        """Initialize sliding-window bucket configuration and memory cap."""
        self.max_requests = max(1, max_requests)
        self.window_seconds = max(1, window_seconds)
        self.max_buckets = max(1, max_buckets)
        self._buckets: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def _prune_bucket_locked(self, client_key: str, cutoff: float) -> deque[float] | None:
        """Remove expired timestamps for client_key while holding self._lock."""
        bucket = self._buckets.get(client_key)
        if bucket is None:
            return None
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()
        if not bucket:
            self._buckets.pop(client_key, None)
            return None
        return bucket

    def _evict_oldest_bucket_if_full_locked(self) -> None:
        """Evict the oldest tracked client bucket if capacity is reached under self._lock."""
        if len(self._buckets) >= self.max_buckets:
            oldest_key = next(iter(self._buckets))
            self._buckets.pop(oldest_key, None)

    def allow_request(self, client_key: str, now: float | None = None) -> tuple[bool, int]:
        """Check whether the client is within its rate limit and return remaining quota."""
        current_time = now if now is not None else time.monotonic()
        cutoff = current_time - self.window_seconds

        with self._lock:
            bucket = self._prune_bucket_locked(client_key, cutoff)
            if bucket is not None and len(bucket) >= self.max_requests:
                return False, 0

            if bucket is None:
                self._evict_oldest_bucket_if_full_locked()
                bucket = deque()
                self._buckets[client_key] = bucket

            bucket.append(current_time)
            return True, max(0, self.max_requests - len(bucket))

    def reset(self) -> None:
        """Clear all tracked rate-limit buckets (primarily for test isolation)."""
        with self._lock:
            self._buckets.clear()


class SecurityMiddleware(BaseHTTPMiddleware):
    """Attach OWASP security headers and enforce per-IP rate limits on /api routes."""

    def __init__(self, app: ASGIApp, rate_limiter: SlidingWindowRateLimiter) -> None:
        """Configure middleware with an injected rate limiter."""
        super().__init__(app)
        self.rate_limiter = rate_limiter

    @staticmethod
    def _extract_client_ip(request: Request) -> str:
        """Resolve client IP from X-Forwarded-For left-most hop or fallback socket host."""
        forwarded_for = request.headers.get("x-forwarded-for", "").strip()
        if forwarded_for:
            first_hop = sanitize_text(forwarded_for.split(",", 1)[0], max_length=45)
            if first_hop:
                return first_hop
        return request.client.host if request.client else "unknown"

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        """Apply rate limiting to API endpoints and inject security headers on responses."""
        if request.url.path.startswith("/api/") and request.url.path != "/api/health":
            client_ip = self._extract_client_ip(request)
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
        """Inject defensive HTTP headers with strictly self-hosted asset directives."""
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "img-src 'self' data:; "
            "style-src 'self'; "
            "font-src 'self'; "
            "script-src 'self'; "
            "connect-src 'self'; "
            "object-src 'none'; "
            "base-uri 'self'; "
            "frame-ancestors 'none'; "
            "form-action 'self';"
        )
