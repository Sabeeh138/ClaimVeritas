"""Gemini Free-tier fallback for the source-checked local investigation workflow."""

from contextlib import contextmanager
from functools import partial
from http.client import HTTPSConnection
from typing import Literal

from app.api.groq_application import ProviderQuota
from app.api.service import ROOT
from app.api.structured_fallback import (
    TOKENS_RESERVED,
    FallbackAudit,
    StructuredFallbackModel,
    StructuredFallbackService,
    exchange_https,
)
from app.core.config import Settings
from app.workflow.groq_preparation import MAX_OUTPUT
from app.workflow.offline import corpus_dependencies

MODEL = "gemini-3.5-flash-lite"
MODEL_ID = f"gemini:{MODEL}"
HOST = "generativelanguage.googleapis.com"
# Four dispatches would span at least 63 seconds, even with instant responses.
PACE_SECONDS = 21
QUOTA = ProviderQuota(150_000, 15, TOKENS_RESERVED)


class GeminiAudit(FallbackAudit):
    provider: Literal["gemini"]
    model: Literal["gemini-3.5-flash-lite"]


def exchange(body, *, key):
    return exchange_https(
        HTTPSConnection(HOST, timeout=15),
        f"/v1beta/models/{MODEL}:generateContent",
        {"Content-Type": "application/json", "x-goog-api-key": key},
        body,
    )


class GeminiModel(StructuredFallbackModel):
    provider = "gemini"
    label = "Gemini"
    model = MODEL
    receipt = GeminiAudit
    pace_seconds = PACE_SECONDS

    def request_payload(self, question, shape, _operation):
        return {
            "contents": [{"role": "user", "parts": [{"text": question}]}],
            "generationConfig": {
                "responseMimeType": "application/json",
                "responseJsonSchema": shape,
                "candidateCount": 1,
                "maxOutputTokens": MAX_OUTPUT,
            },
        }

    def response_usage(self, envelope):
        version = envelope["modelVersion"]
        if version != MODEL and not version.startswith(MODEL + "-"):
            raise ValueError("Unexpected Gemini model")
        usage = envelope["usageMetadata"]
        return (
            usage["promptTokenCount"],
            usage["candidatesTokenCount"] + usage.get("thoughtsTokenCount", 0),
            usage["totalTokenCount"],
        )

    def response_text(self, envelope):
        (candidate,) = envelope["candidates"]
        if candidate["finishReason"] != "STOP" or candidate["content"]["role"] != "model":
            raise ValueError("Gemini output was incomplete")
        parts = candidate["content"]["parts"]
        if not parts or any(set(part) - {"text", "thought", "thoughtSignature"} for part in parts):
            raise ValueError("Unexpected Gemini response part")
        return "".join(part["text"] for part in parts if not part.get("thought"))


def enabled(settings):
    return bool(settings.gemini_free_tier_confirmed and settings.gemini_api_key.get_secret_value())


@contextmanager
def dependencies(database_url):
    settings = Settings()
    if (
        not settings.live_llm_enabled
        or settings.app_inference_mode != "groq"
        or not enabled(settings)
    ):
        raise ValueError("Gemini fallback is disabled")
    with corpus_dependencies(ROOT, database_url) as tools:
        yield GeminiModel(partial(exchange, key=settings.gemini_api_key.get_secret_value())), tools


class GeminiService(StructuredFallbackService):
    provider = GeminiModel.provider
    model_id = MODEL_ID
    accepted_model_ids = {MODEL_ID}
    reasoning_prefix = "Gemini assessment. "
    quota = QUOTA
    pace_seconds = PACE_SECONDS
    receipt = GeminiAudit
    enabled = staticmethod(enabled)
    worker_dependencies = staticmethod(dependencies)
