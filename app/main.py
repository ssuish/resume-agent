import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.logging import configure_logging
from app.routes.v1.analyze import router as v1_analyze_router
from app.schemas import HealthResponse


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        running_tests = bool(os.getenv("PYTEST_CURRENT_TEST"))
        if not running_tests and not settings.gemini_api_key:
            raise RuntimeError("Missing required environment variable: GEMINI_API_KEY")
        yield

    app = FastAPI(title="Resume Agent API", version="0.1.0", lifespan=lifespan)
    app.include_router(v1_analyze_router, prefix="/v1")

    @app.get("/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse(status="ok")

    @app.middleware("http")
    async def request_logging(request: Request, call_next):  # type: ignore[no-untyped-def]
        logger = logging.getLogger("app.request")
        logger.info("request_started path=%s method=%s", request.url.path, request.method)
        response = await call_next(request)
        logger.info(
            "request_finished path=%s method=%s status_code=%s",
            request.url.path,
            request.method,
            response.status_code,
        )
        return response

    @app.exception_handler(RuntimeError)
    async def runtime_error_handler(_: Request, exc: RuntimeError) -> JSONResponse:
        return JSONResponse(status_code=500, content={"detail": str(exc)})

    return app


app = create_app()
