"""Shared request bounds, receipts and admission for structured fallback providers."""

import json
import time
from typing import Literal

from fastapi import HTTPException
from pydantic import Field, model_validator

from app.api.groq_application import GroqService, ProductGroqModel
from app.api.workflow_service import WorkflowService
from app.core.config import Settings
from app.core.groq_tokens import ContextBudgetExceeded
from app.core.structured import strict_schema, validate_structure
from app.workflow.groq_preparation import MAX_OUTPUT, ReportedTokens
from app.workflow.schemas import StrictModel

STAGE_BYTES = {"Decomposition": 6000, "Selection": 20000, "Assessment": 10000}
TOKENS_RESERVED = sum(STAGE_BYTES.values()) + 3 * (MAX_OUTPUT + 512)
MAX_RESPONSE_BYTES = 65_536


class FallbackCall(StrictModel):
    operation: Literal["Decomposition", "Selection", "Assessment"]
    request_number: int = Field(ge=1, le=3)
    status_code: int | None = Field(ge=100, le=599)
    error_category: (
        Literal["rate_limit", "provider_failure", "invalid_response", "transport_failure"] | None
    )
    token_usage: ReportedTokens | None


class FallbackAudit(StrictModel):
    provider: str
    model: str
    provider_calls: list[FallbackCall] = Field(max_length=3)

    @model_validator(mode="after")
    def ordered(self):
        if [call.request_number for call in self.provider_calls] != list(
            range(1, len(self.provider_calls) + 1)
        ):
            raise ValueError("Provider receipt order does not match the request sequence")
        return self


def exchange_https(connection, path, headers, body):
    try:
        connection.request("POST", path, body=body, headers=headers)
        response = connection.getresponse()
        payload = response.read(MAX_RESPONSE_BYTES + 1) if response.status == 200 else b""
        return response.status, payload
    finally:
        connection.close()


class ProviderRateLimit(ValueError):
    """Rate limit reported in a provider's response envelope."""


class StructuredFallbackModel(ProductGroqModel):
    def __init__(self, transport):
        self.transport = transport
        self.records = []

    def audit(self):
        return self.receipt(
            provider=self.provider, model=self.model, provider_calls=self.records
        ).model_dump(mode="json")

    def ask(self, question, schema, operation):
        shape = strict_schema(schema)
        body = json.dumps(
            self.request_payload(question, shape, operation), ensure_ascii=False
        ).encode()
        stage_bytes = STAGE_BYTES[operation]
        if len(body) > stage_bytes or len(self.records) >= 3:
            raise ContextBudgetExceeded(f"{self.label} request exceeds its stage budget")
        record = FallbackCall(
            operation=operation,
            request_number=len(self.records) + 1,
            status_code=None,
            error_category="transport_failure",
            token_usage=None,
        )
        self.records.append(record)
        try:
            try:
                status, raw = self.transport(body)
            except Exception:
                raise ValueError(f"{self.label} transport failed") from None
            record.status_code = status
            if status != 200:
                record.error_category = "rate_limit" if status == 429 else "provider_failure"
                raise ValueError(f"{self.label} did not accept the request")
            record.error_category = "invalid_response"
            try:
                if len(raw) > MAX_RESPONSE_BYTES:
                    raise ValueError("Oversize response")
                envelope = json.loads(raw)
                input_tokens, output_tokens, total = self.response_usage(envelope)
                if not (
                    all(type(value) is int for value in (input_tokens, output_tokens, total))
                    and 0 < input_tokens <= stage_bytes + 512
                    and 0 < output_tokens <= MAX_OUTPUT
                    and total == input_tokens + output_tokens
                ):
                    raise ValueError("Provider usage exceeds local bounds")
                record.token_usage = ReportedTokens(
                    prompt_tokens=input_tokens, completion_tokens=output_tokens, total_tokens=total
                )
                answer = json.loads(self.response_text(envelope))
                validate_structure(answer, shape)
                result = schema.model_validate_json(json.dumps(answer))
            except ProviderRateLimit:
                record.error_category = "rate_limit"
                raise ValueError(f"{self.label} rate limited the request") from None
            except (AttributeError, KeyError, TypeError, ValueError):
                raise ValueError(f"{self.label} returned an invalid structured response") from None
            record.error_category = None
            return result
        finally:
            self.next_request = time.monotonic() + self.pace_seconds


class StructuredFallbackService(GroqService):
    def validate_provider_audit(self, value):
        return self.receipt.model_validate(value).model_dump(mode="json")

    def ready(self):
        settings = Settings()
        if not (
            settings.live_llm_enabled
            and settings.app_inference_mode == "groq"
            and len(settings.local_owner_key.get_secret_value()) >= 32
            and settings.local_progress_directory
            and self.enabled(settings)
        ):
            raise HTTPException(503, detail="PROVIDER_DISABLED")
        return WorkflowService.ready(self)

    def check_quota(self, *args):
        try:
            super().check_quota(*args)
        except HTTPException as exc:
            reason = "COOLDOWN" if exc.detail == "GROQ_COOLDOWN" else "QUOTA"
            raise HTTPException(
                429, detail=f"{self.provider.upper()}_{reason}", headers=exc.headers
            ) from None
