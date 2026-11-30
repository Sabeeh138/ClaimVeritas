"""Responses migration: fake HTTPS only, durable fail-closed dollar reservations.

There is intentionally no live sender or approval writer in this module. A new
credit observation and independently approved allocation are required for live work.
"""

import hashlib
import json
import time
from pathlib import Path
from threading import Lock
from typing import Literal

from pydantic import Field, SecretStr

from app.core.budget import BudgetDenied
from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.openai_http import OpenAIHTTPTransport
from app.core.openai_preparation import request_body
from app.core.structured import strict_schema, validate_structure
from app.workflow.groq_cli_model import bounded_http
from app.workflow.schemas import Assessment, Decomposition, Selection, StrictModel

MODEL = "gpt-6.1-sol"
ENDPOINT = "https://api.openai.com/v1/responses"
CAPS = {"Decomposition": 2048, "Selection": 24064, "Assessment": 7168}
CONTRACTS = (Decomposition, Selection, Assessment)
# USD millionths: $5/M input conservatively covers the published short-context
# input/cache-write rates; output $10/M includes reasoning. No cache discount.
INPUT_RATE, OUTPUT_RATE, DOLLAR_CAP = 5, 10, 200000


class OpenAIUsage(StrictModel):
    input_tokens: int = Field(ge=0, strict=True)
    output_tokens: int = Field(ge=0, strict=True)
    total_tokens: int = Field(ge=0, strict=True)


class OpenAICall(StrictModel):
    operation: str
    status: str
    http_status: int | None
    input_bound: int
    reserved_micro_usd: int
    usage: OpenAIUsage | None
    accounted_micro_usd: int | None
    latency_ms: float = Field(ge=0, allow_inf_nan=False)


class OpenAIAudit(StrictModel):
    provider: Literal["openai"] = "openai"
    model: Literal["gpt-6.1-sol"] = MODEL
    execution_mode: Literal["offline_fake_responses"] = "offline_fake_responses"
    calls: list[OpenAICall] = Field(max_length=3)


class FakeOpenAIHTTPS:
    """Exercise actual UTF-8 serialization and parsing, with no socket capabilities."""

    def __init__(self, respond):
        self.respond = respond
        self.wires = []

    def __call__(self, body, *, timeout, retries):
        assert timeout == 15 and retries == 0
        owner = self

        class Connection:
            def __init__(self, host, *, timeout):
                assert host == "api.openai.com" and 0 < timeout <= 15
                self.sock = self

            def connect(self):
                pass

            def settimeout(self, seconds):
                assert 0 < seconds <= 15

            def close(self):
                pass

            def request(self, method, path, *, body, headers):
                assert method == "POST" and path == "/v1/responses"
                assert headers["Content-Type"] == "application/json"
                assert headers["Authorization"] == "Bearer offline-placeholder"
                owner.wires.append(body)
                self.status, data = owner.respond(json.loads(body))
                self.raw = json.dumps(data).encode()

            def getresponse(self):
                return self

            def read(self, size):
                return self.raw[:size]

        sender = OpenAIHTTPTransport(
            SecretStr("offline-placeholder"), connection_factory=Connection
        )
        return sender(body, timeout=timeout, retries=retries)


def cost(input_tokens, output_tokens):
    """Integer millionths of USD, conservative planning/accounting ceiling."""
    return input_tokens * INPUT_RATE + output_tokens * OUTPUT_RATE


class OfflineOpenAIClient:
    def __init__(self, directory, *, transport, max_requests=3):
        if type(transport) is not FakeOpenAIHTTPS or max_requests not in (1, 3):
            raise BudgetDenied("Only fake Responses transport permitted; no live authorization")
        self.directory, self.transport = Path(directory), transport
        self.max_requests = max_requests
        self.calls = []
        self.lock = Lock()
        self.blocked = False
        # Exclusive creation prevents duplicate worker/admission after interruption.
        _write_exclusive(
            self.directory / "openai-offline-consumed.json",
            {
                "provider": "openai",
                "mode": "offline_only",
                "max_requests": max_requests,
                "max_micro_usd": DOLLAR_CAP,
                "input_caps": CAPS,
                "output_cap": 1024,
            },
        )

    def complete(self, *, prompt, response_schema):
        if not self.lock.acquire(blocking=False):
            raise BudgetDenied("Concurrent Responses request forbidden")
        started = time.monotonic()
        record = None
        try:
            number = len(self.calls) + 1
            if self.blocked or response_schema not in CONTRACTS or number > self.max_requests:
                raise BudgetDenied("Stopped or exhausted Responses allocation")
            if response_schema is not CONTRACTS[number - 1]:
                raise BudgetDenied("Unexpected stage order")
            body = request_body(prompt, response_schema, MODEL, 1024, reasoning_effort="low")
            body.update(service_tier="default", stream=False)
            # Byte bound + framing, deliberately not labelled actual/tokenizer tokens.
            bound = len(json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode()) + 512
            reserved = cost(bound, 1024)
            if bound > CAPS[response_schema.__name__] or (
                sum(c.reserved_micro_usd for c in self.calls) + reserved > DOLLAR_CAP
            ):
                raise BudgetDenied("Input or dollar allocation exceeded")
            _write_exclusive(
                self.directory / f"openai-{number:02d}-reservation.json",
                {
                    "operation": response_schema.__name__,
                    "input_bound": bound,
                    "reserved_micro_usd": reserved,
                    "payload_sha256": hashlib.sha256(
                        json.dumps(body, sort_keys=True).encode()
                    ).hexdigest(),
                },
            )
            record = OpenAICall(
                operation=response_schema.__name__,
                status="failed",
                http_status=None,
                input_bound=bound,
                reserved_micro_usd=reserved,
                usage=None,
                accounted_micro_usd=None,
                latency_ms=0,
            )
            self.calls.append(record)
            status, response = bounded_http(
                self.transport, body, {"timeout": 15, "retries": 0}, seconds=15
            )
            record.http_status = status
            # Retain valid usage even on refusal/incomplete responses, never refund.
            raw_usage = response.get("usage")
            if not isinstance(raw_usage, dict):
                raise ValueError("Missing usage")
            usage = OpenAIUsage.model_validate(
                {k: raw_usage.get(k) for k in ("input_tokens", "output_tokens", "total_tokens")}
            )
            for field, name, ceiling in (
                ("input_tokens_details", "cached_tokens", usage.input_tokens),
                ("output_tokens_details", "reasoning_tokens", usage.output_tokens),
            ):
                if field in raw_usage:
                    count = raw_usage[field].get(name)
                    if type(count) is not int or not 0 <= count <= ceiling:
                        raise ValueError("Inconsistent usage details")
            record.usage = usage
            record.accounted_micro_usd = cost(usage.input_tokens, usage.output_tokens)
            if (
                usage.total_tokens != usage.input_tokens + usage.output_tokens
                or usage.input_tokens > bound
                or usage.output_tokens > 1024
            ):
                raise ValueError("Inconsistent provider usage")
            if status != 200 or response.get("status") != "completed":
                raise ValueError("HTTP failure or incomplete response")
            if (
                response.get("model") != MODEL
                or response.get("service_tier", "default") != "default"
            ):
                raise ValueError("Unexpected billing or model identity")
            messages = []
            for item in response.get("output", []):
                if item.get("type") == "reasoning":
                    continue
                if item.get("type") != "message" or item.get("role") != "assistant":
                    raise ValueError("Unexpected output item")
                messages.extend(item.get("content", []))
            if len(messages) != 1 or messages[0].get("type") != "output_text":
                raise ValueError("Refused or malformed output")
            value = json.loads(messages[0]["text"])
            validate_structure(value, strict_schema(response_schema))
            result = response_schema.model_validate(value)
            record.status = "validated"
            return result
        except Exception:
            self.blocked = True
            raise ValueError("OpenAI offline request rejected; no retry permitted") from None
        finally:
            if record is not None:
                if record.status != "validated":
                    self.blocked = True
                record.latency_ms = (time.monotonic() - started) * 1000
                _write_exclusive(
                    self.directory / f"openai-{len(self.calls):02d}-outcome.json",
                    record.model_dump(mode="json"),
                )
            self.lock.release()

    def audit(self):
        return OpenAIAudit(calls=self.calls).model_dump(mode="json")


def live_blockers(settings, *, credit_usd=None, observed_at=None, now=None, access_confirmed=False):
    """Read-only readiness check, not a grant. No credit assumptions permitted."""
    import math

    now = time.time() if now is None else now
    reasons = [
        "separate_openai_allocation_and_authorization_required",
        "live_sender_not_enabled_in_offline_migration",
    ]
    if settings.live_llm_enabled:
        reasons.append("main_application_must_remain_offline")
    if not settings.openai_api_key.get_secret_value():
        reasons.append("local_openai_key_required")
    if (
        type(credit_usd) not in (int, float)
        or not math.isfinite(credit_usd)
        or credit_usd < 0.20
        or observed_at is None
        or not 0 <= now - observed_at <= 300
    ):
        reasons.append("fresh_verified_remaining_credit_required")
    if not access_confirmed:
        reasons.append("account_model_access_and_limits_unconfirmed")
    return reasons
