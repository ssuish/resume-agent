import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uuid

from app.config import get_settings
from app.logging import configure_logging
from app.rate_limit import InMemoryTokenBucketLimiter
from app.routes.v1.analyze import router as v1_analyze_router
from app.schemas import HealthResponse

def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(title="Resume Agent API", version="0.1.0")
    app.include_router(v1_analyze_router)

    limiter = (
        InMemoryTokenBucketLimiter(rps=settings.rate_limit_rps, burst=settings.rate_limit_burst)
        if settings.rate_limit_enabled
        else None
    )

    @app.get("/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse(status="ok")

    @app.middleware("http")
    async def request_logging(request: Request, call_next):
        logger = logging.getLogger("app.request")
        request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
        request.state.request_id = request_id

        if limiter is not None and request.url.path != "/health":
            forwarded_for = request.headers.get("x-forwarded-for")
            client_ip = (
                forwarded_for.split(",")[0].strip()
                if forwarded_for
                else (request.client.host if request.client else "unknown")
            )
            await limiter.check(client_ip)

        logger.info(
            "request_started request_id=%s path=%s method=%s",
            request_id,
            request.url.path,
            request.method,
        )
        response = await call_next(request)
        response.headers["x-request-id"] = request_id
        logger.info(
            "request_finished request_id=%s path=%s method=%s status_code=%s",
            request_id,
            request.url.path,
            request.method,
            response.status_code,
        )
        return response

    @app.exception_handler(RuntimeError)
    async def runtime_error_handler(_: Request, exc: RuntimeError) -> JSONResponse:
        return JSONResponse(status_code=500, content={"detail": "internal_error"})

    return app


app = create_app()
