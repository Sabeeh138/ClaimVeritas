"""OpenRouter fallback pinned to one free NVIDIA endpoint."""

from contextlib import contextmanager
from functools import partial
from http.client import HTTPSConnection
from typing import Literal

from app.api.groq_application import ProviderQuota
from app.api.service import ROOT
from app.api.structured_fallback import (
    TOKENS_RESERVED,
    FallbackAudit,
    ProviderRateLimit,
    StructuredFallbackModel,
    StructuredFallbackService,
    exchange_https,
)
from app.core.config import Settings
from app.workflow.groq_preparation import MAX_OUTPUT
from app.workflow.offline import corpus_dependencies

MODEL = "nvidia/nemotron-3.5-super-vl:free"
MODEL_ID = f"openrouter:{MODEL}"
ENDPOINT_MODEL = "nvidia/nemotron-3.5-super-vl-20261015:free"
HOST = "openrouter.ai"
PACE_SECONDS = 7
QUOTA = ProviderQuota(450_000, 48, TOKENS_RESERVED)


class OpenRouterAudit(FallbackAudit):
    provider: Literal["openrouter"]
    model: Literal["nvidia/nemotron-3.5-super-vl:free"]


def exchange(body, *, key):
    return exchange_https(
        HTTPSConnection(HOST, timeout=15),
        "/api/v1/chat/completions",
        {"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        body,
    )


class OpenRouterModel(StructuredFallbackModel):
    provider = "openrouter"
    label = "OpenRouter"
    model = MODEL
    receipt = OpenRouterAudit
    pace_seconds = PACE_SECONDS

    def request_payload(self, question, shape, operation):
        return {
            "model": MODEL,
            "messages": [{"role": "user", "content": question}],
            "stream": False,
            "max_tokens": MAX_OUTPUT,
            "reasoning": {"enabled": False},
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": operation, "strict": True, "schema": shape},
            },
            "provider": {
                "only": ["nvidia"],
                "allow_fallbacks": False,
                "require_parameters": True,
                "max_price": {"prompt": 0, "completion": 0, "request": 0},
            },
        }

    def response_usage(self, envelope):
        if "error" in envelope:
            if envelope["error"].get("code") == 429:
                raise ProviderRateLimit()
            raise ValueError("OpenRouter returned an error envelope")
        if envelope["model"] not in (MODEL, ENDPOINT_MODEL):
            raise ValueError("Unexpected OpenRouter model")
        usage = envelope["usage"]
        if usage.get("cost", 0) != 0:
            raise ValueError("OpenRouter reported a charge for a free request")
        return usage["prompt_tokens"], usage["completion_tokens"], usage["total_tokens"]

    def response_text(self, envelope):
        (choice,) = envelope["choices"]
        message = choice["message"]
        if (
            "error" in choice
            or choice["finish_reason"] != "stop"
            or message["role"] != "assistant"
            or message.get("refusal")
            or message.get("tool_calls")
        ):
            raise ValueError("OpenRouter output was incomplete")
        return message["content"]


def enabled(settings):
    return bool(settings.openrouter_api_key.get_secret_value())


@contextmanager
def dependencies(database_url):
    settings = Settings()
    if (
        not settings.live_llm_enabled
        or settings.app_inference_mode != "groq"
        or not enabled(settings)
    ):
        raise ValueError("OpenRouter fallback is disabled")
    with corpus_dependencies(ROOT, database_url) as tools:
        yield (
            OpenRouterModel(partial(exchange, key=settings.openrouter_api_key.get_secret_value())),
            tools,
        )


class OpenRouterService(StructuredFallbackService):
    provider = OpenRouterModel.provider
    model_id = MODEL_ID
    accepted_model_ids = {MODEL_ID}
    reasoning_prefix = "OpenRouter assessment. "
    quota = QUOTA
    pace_seconds = PACE_SECONDS
    receipt = OpenRouterAudit
    enabled = staticmethod(enabled)
    worker_dependencies = staticmethod(dependencies)
