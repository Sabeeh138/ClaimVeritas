"""Foundation HTTP application. Verification and review are future-goal contracts."""

import logging
from uuid import UUID

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.api.schemas import (
    ErrorResponse,
    HealthResponse,
    ReviewDecision,
    ReviewRequest,
    RunResponse,
    VerifyRequest,
)

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(title="ClaimVeritas", version="0.1.0", debug=False)

    @app.exception_handler(RequestValidationError)
    async def invalid_input(_request: Request, _exc: RequestValidationError) -> JSONResponse:
        # Pydantic errors may contain submitted text. Do not echo them.
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "INVALID_INPUT",
                    "message": "Check input type, length and required fields.",
                }
            },
        )

    @app.exception_handler(HTTPException)
    async def http_error(_request: Request, exc: HTTPException) -> JSONResponse:
        code, message = {
            404: ("NOT_FOUND", "Route not found."),
            405: ("METHOD_NOT_ALLOWED", "Method not allowed."),
            501: ("NOT_IMPLEMENTED", "Available in a later goal."),
        }.get(exc.status_code, ("INTERNAL_ERROR", "The request could not be completed."))
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": code,
                    "message": message,
                }
            },
        )

    @app.exception_handler(Exception)
    async def internal_error(_request: Request, exc: Exception) -> JSONResponse:
        # Do not log payloads, exception messages, credentials or model reasoning.
        logger.error("Unhandled application error: %s", type(exc).__name__)
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "The request could not be completed.",
                }
            },
        )

    errors = {422: {"model": ErrorResponse}, 501: {"model": ErrorResponse}}

    @app.get("/api/v1/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        """Liveness only; does not claim DB, corpus or provider readiness."""
        return HealthResponse()

    @app.post("/api/v1/verify", response_model=RunResponse, responses=errors)
    def verify(_body: VerifyRequest) -> RunResponse:
        raise HTTPException(status_code=501)

    @app.get("/api/v1/runs/{run_id}", response_model=RunResponse, responses=errors)
    def get_run(run_id: UUID) -> RunResponse:
        raise HTTPException(status_code=501)

    @app.post(
        "/api/v1/results/{result_id}/reviews", response_model=ReviewDecision, responses=errors
    )
    def review(result_id: UUID, _body: ReviewRequest) -> ReviewDecision:
        raise HTTPException(status_code=501)

    return app


app = create_app()
