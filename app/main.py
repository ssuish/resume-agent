import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.logging import configure_logging
from app.routes.v1.analyze import router as v1_analyze_router
from app.schemas import HealthResponse

def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(title="Resume Agent API", version="0.1.0")
    app.include_router(v1_analyze_router)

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
