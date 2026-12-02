"""FastAPI application factory, security middleware wiring, and static UI serving."""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import api_router
from app.core.config import get_settings
from app.core.security import SecurityMiddleware, SlidingWindowRateLimiter


def _register_exception_handlers(application: FastAPI) -> None:
    """Register global exception handlers that conceal internal stack traces."""

    @application.exception_handler(Exception)
    async def _unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        """Return a sanitized 500 JSON payload on unexpected server errors."""
        return JSONResponse(
            status_code=500,
            content={
                "error": "internal_server_error",
                "message": "An unexpected error occurred while processing your request.",
                "path": request.url.path,
            },
        )


def _mount_static_ui(application: FastAPI) -> None:
    """Serve static frontend assets and index.html when present."""
    static_dir = Path(__file__).resolve().parent.parent / "static"
    if not static_dir.is_dir():
        return

    application.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    index_file = static_dir / "index.html"

    @application.get("/", include_in_schema=False, response_model=None)
    async def serve_index() -> FileResponse | JSONResponse:
        """Serve the CareerOS SPA entrypoint or fallback status JSON."""
        if index_file.is_file():
            return FileResponse(str(index_file))
        return JSONResponse({"status": "ok", "app": application.title})


def create_app() -> FastAPI:
    """Construct and configure the CareerOS FastAPI application."""
    settings = get_settings()
    is_prod = settings.app_env == "production"
    application = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="End-to-end engineering career clarity, skilling, and placement OS.",
        docs_url=None if is_prod else "/docs",
        redoc_url=None if is_prod else "/redoc",
        openapi_url=None if is_prod else "/openapi.json",
    )

    limiter = SlidingWindowRateLimiter(max_requests=settings.rate_limit_per_minute)
    application.state.rate_limiter = limiter

    application.add_middleware(GZipMiddleware, minimum_size=1024)
    application.add_middleware(SecurityMiddleware, rate_limiter=limiter)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.allowed_origins),
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"],
    )

    application.include_router(api_router)
    _register_exception_handlers(application)
    _mount_static_ui(application)
    return application


app = create_app()
