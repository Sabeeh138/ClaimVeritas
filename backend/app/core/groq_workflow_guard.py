"""Durable one-shot workflow authorization and conservative Free-plan admission.

No network implementation is supplied by this module. Never reuse a consumed run.
Allocation units are byte/framing bounds, not tokenizer measurements or billing.
"""

import hashlib
import json
import math
import re
import time
from pathlib import Path
from threading import Lock
from typing import Literal

from pydantic import Field, model_validator

from app.core.budget import BudgetDenied
from app.core.groq import CATEGORIES, GroqReply, _json_pairs
from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.provider_diagnostics import sanitize_diagnostics
from app.core.structured import strict_schema
from app.workflow.schemas import Assessment, Decomposition, Reformulation, Selection, StrictModel

CONTRACTS = {s.__name__: s for s in (Decomposition, Selection, Assessment, Reformulation)}
MAX_CALLS = 6
INPUT_BOUND = 6144
OUTPUT_CAP = 1024
WINDOW_SECONDS = 65  # margin beyond a 60-second accounting window
WORKER_SECONDS = 240


def read_record(path):
    try:
        with path.open("rb") as handle:
            content = handle.read(65537)
        if len(content) > 65536:
            raise ValueError()
        return json.loads(
            content,
            object_pairs_hook=_json_pairs,
            parse_constant=lambda _: (_ for _ in ()).throw(ValueError()),
        )
    except (ValueError, UnicodeError, RecursionError):
        raise BudgetDenied("Malformed or oversized journal record") from None


def digest(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


class RequestReservation(StrictModel):
    request_number: int = Field(ge=1, le=6)
    operation: Literal["Decomposition", "Selection", "Assessment", "Reformulation"]
    reserved_at: float = Field(ge=0, allow_inf_nan=False)
    payload_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    input_units: int = Field(ge=1, le=6144)
    output_tokens_reserved: Literal[1024]
    usage_status: Literal["unknown_until_reported"]


class RequestOutcome(StrictModel):
    status_code: int | None
    usage: dict[str, int] | None
    category: str | None
    diagnostics: dict | None = None
    latency_ms: float = Field(ge=0, allow_inf_nan=False)

    @model_validator(mode="after")
    def safe_values(self):
        if self.category is not None and self.category not in CATEGORIES | {
            "unknown_usage",
            "deadline",
            "timeout",
        }:
            raise ValueError("Unsafe category")
        if self.status_code is not None and not 100 <= self.status_code <= 599:
            raise ValueError("Invalid HTTP status")
        if self.usage is not None and (
            set(self.usage) != {"prompt_tokens", "completion_tokens", "total_tokens"}
            or any(value < 0 for value in self.usage.values())
        ):
            raise ValueError("Invalid usage record")
        if (
            self.diagnostics is not None
            and sanitize_diagnostics(self.diagnostics) != self.diagnostics
        ):
            raise ValueError("Unsafe diagnostics")
        return self


def checked_record(model, path):
    try:
        return model.model_validate(read_record(path)).model_dump(mode="json")
    except ValueError:
        raise BudgetDenied("Invalid sanitized journal record") from None


class FreeQuota(StrictModel):
    rpm: int = Field(default=30, ge=1, le=30)
    rpd: int = Field(default=1000, ge=1, le=1000)
    tpm: int = Field(default=8000, ge=1, le=8000)
    tpd: int = Field(default=200000, ge=1, le=200000)
    split_status: str = "unknown"
    input_tpm: int | None = Field(default=None, ge=1, le=8000)
    output_tpm: int | None = Field(default=None, ge=1, le=8000)
    available_requests_today: int | None = Field(default=None, ge=0, le=1000)
    available_tokens_today: int | None = Field(default=None, ge=0, le=200000)
    exclusive_quota_window_confirmed: bool = False

    @model_validator(mode="after")
    def consistent(self):
        if self.split_status not in {"unknown", "shared_only", "separate"}:
            raise ValueError("Unknown split-limit confirmation")
        if self.split_status == "separate" and (self.input_tpm is None or self.output_tpm is None):
            raise ValueError("Both input/output limits required")
        if self.split_status == "shared_only" and (
            self.input_tpm is not None or self.output_tpm is not None
        ):
            raise ValueError("Conflicting quota confirmation")
        return self

    def blockers(self):
        reasons = []
        if self.split_status == "unknown":
            reasons.append("separate_limits_unconfirmed")
        if not self.exclusive_quota_window_confirmed:
            reasons.append("organization_headroom_unconfirmed")
        if (
            self.available_requests_today is None
            or min(self.rpd, self.available_requests_today) < MAX_CALLS
        ):
            reasons.append("daily_request_headroom_unconfirmed_or_low")
        if self.available_tokens_today is None or min(self.tpd, self.available_tokens_today) < (
            MAX_CALLS * (INPUT_BOUND + OUTPUT_CAP)
        ):
            reasons.append("daily_token_headroom_unconfirmed_or_low")
        if self.tpm < INPUT_BOUND + OUTPUT_CAP:
            reasons.append("combined_minute_limit_too_low")
        if self.input_tpm is not None and self.input_tpm < INPUT_BOUND:
            reasons.append("input_minute_limit_too_low")
        if self.output_tpm is not None and self.output_tpm < OUTPUT_CAP:
            reasons.append("output_minute_limit_too_low")
        return reasons


class WorkflowPlan(StrictModel):
    version: Literal[1] = 1
    claim_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    source_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    bindings: dict[str, str]
    provider: Literal["groq"] = "groq"
    model: Literal["openai/gpt-oss-120b"] = "openai/gpt-oss-120b"
    reasoning_effort: Literal["low"] = "low"
    strict: Literal[True] = True
    max_requests: Literal[6] = 6
    max_input_allocation_units: Literal[6144] = 6144
    max_completion_tokens: Literal[1024] = 1024
    max_total_allocation_units: Literal[43008] = 43008
    http_timeout_seconds: Literal[15] = 15
    worker_deadline_seconds: Literal[240] = 240
    retries: Literal[0] = 0
    concurrency: Literal[1] = 1
    window_seconds: Literal[65] = 65
    allocation_method: Literal["serialized_utf8_bytes_plus_512_not_measured_tokens"] = (
        "serialized_utf8_bytes_plus_512_not_measured_tokens"
    )
    quota: FreeQuota

    @model_validator(mode="after")
    def binding_hashes(self):
        if not 1 <= len(self.bindings) <= 32 or any(
            not re.fullmatch(r"[a-zA-Z0-9_.:/-]{1,120}", key)
            or not re.fullmatch(r"[0-9a-f]{64}", value)
            for key, value in self.bindings.items()
        ):
            raise ValueError("Only named binding hashes may be stored")
        return self


def validate_plan(plan):
    try:
        return WorkflowPlan.model_validate(plan).model_dump(mode="json")
    except ValueError:
        raise BudgetDenied("Invalid fixed workflow plan") from None


def prepared_plan(claim, source_hash, bindings, quota):
    return WorkflowPlan(
        claim_sha256=hashlib.sha256(claim.encode()).hexdigest(),
        source_sha256=source_hash,
        bindings=bindings,
        quota=quota,
    ).model_dump(mode="json")


def prepare_allocation(directory: Path, plan):
    validate_plan(plan)
    _write_exclusive(
        directory / "plan.json",
        {
            "status": "awaiting_separate_live_authorization",
            "plan": plan,
        },
    )


def consume_authorization(directory: Path, plan, *, scope):
    """Call only after a new explicit owner approval; never called by preflight/dry-run."""
    plan = validate_plan(plan)
    saved = read_record(directory / "plan.json")
    quota = FreeQuota.model_validate(plan["quota"])
    if saved != {"status": "awaiting_separate_live_authorization", "plan": plan}:
        raise BudgetDenied("Workflow preparation changed")
    if scope not in {"offline-test", "owner-approved-live-once"} or quota.blockers():
        raise BudgetDenied("Authorization scope or quota proof missing")
    _write_exclusive(
        directory / "authorization-consumed.json",
        {
            "status": "consumed_no_reset",
            "scope": scope,
            "plan_sha256": digest(plan),
            "reserved_at": time.time(),
        },
    )


class WorkflowJournal:
    """One worker claim per consumed authorization; every request/outcome is exclusive/fsynced."""

    def __init__(self, directory, plan, *, scope, clock=time.time, monotonic=time.monotonic):
        self.directory, self.plan = Path(directory), validate_plan(plan)
        self.scope = scope
        self.clock, self.monotonic = clock, monotonic
        self.lock = Lock()
        self.quota = FreeQuota.model_validate(plan["quota"])
        self.started = monotonic()
        self._check_authorization(scope)
        _write_exclusive(
            self.directory / "worker-claimed.json",
            {
                "plan_sha256": digest(plan),
                "scope": scope,
                "claimed_at": clock(),
            },
        )
        self.current = None

    def _check_authorization(self, scope=None):
        saved = read_record(self.directory / "plan.json")
        guard = read_record(self.directory / "authorization-consumed.json")
        if not isinstance(saved, dict) or not isinstance(guard, dict):
            raise BudgetDenied("Invalid authorization record")
        if saved != {
            "status": "awaiting_separate_live_authorization",
            "plan": self.plan,
        } or guard.get("plan_sha256") != digest(self.plan):
            raise BudgetDenied("Workflow plan/authorization mismatch")
        if (
            guard.get("status") != "consumed_no_reset"
            or guard.get("scope") != self.scope
            or self.scope not in {"offline-test", "owner-approved-live-once"}
        ):
            raise BudgetDenied("Consumed authorization required")
        if self.quota.blockers():
            raise BudgetDenied("Quota proof incomplete")

    def stop(self, category):
        allowed = {
            "provider_failure",
            "unknown_usage",
            "invalid_output",
            "deadline",
            "rate_window_exhausted",
            "request_budget",
            "input_bound",
            "guard_failure",
        }
        category = category if category in allowed else "provider_failure"
        try:
            _write_exclusive(self.directory / "stopped.json", {"category": category})
        except FileExistsError:
            pass

    def _prior(self):
        reservations = sorted(self.directory.glob("request-??-reservation.json"))
        prior = []
        for number, path in enumerate(reservations, 1):
            item = checked_record(RequestReservation, path)
            outcome = self.directory / f"request-{number:02d}-outcome.json"
            validation = self.directory / f"request-{number:02d}-validation.json"
            if item["request_number"] != number or not outcome.exists() or not validation.exists():
                self.stop("unknown_usage")
                raise BudgetDenied("Pending/unknown request blocks all further dispatch")
            checked_record(RequestOutcome, outcome)
            if read_record(validation) != {"passed": True}:
                self.stop("invalid_output")
                raise BudgetDenied("Failed request validation blocks dispatch")
            prior.append(item)
        return prior

    def reserve(self, body):
        self._check_authorization()
        if (self.directory / "stopped.json").exists():
            raise BudgetDenied("Workflow stopped; no resume/retry")
        elapsed = self.monotonic() - self.started
        if not math.isfinite(elapsed) or elapsed < 0 or elapsed >= WORKER_SECONDS:
            self.stop("deadline")
            raise BudgetDenied("Workflow deadline exhausted")
        prior = self._prior()
        if len(prior) >= MAX_CALLS:
            self.stop("request_budget")
            raise BudgetDenied("Six request slots exhausted")
        operation = body.get("response_format", {}).get("json_schema", {}).get("name")
        if (
            set(body)
            != {
                "model",
                "messages",
                "response_format",
                "max_completion_tokens",
                "reasoning_effort",
                "stream",
            }
            or operation not in CONTRACTS
            or (
                body.get("model") != self.plan["model"]
                or body.get("reasoning_effort") != "low"
                or body.get("max_completion_tokens") != OUTPUT_CAP
                or body.get("stream") is not False
                or body.get("response_format", {}).get("type") != "json_schema"
                or body["response_format"]["json_schema"].get("strict") is not True
                or body["response_format"]["json_schema"].get("schema")
                != strict_schema(CONTRACTS[operation])
            )
        ):
            self.stop("guard_failure")
            raise BudgetDenied("Unapproved request contract")
        operations = [item["operation"] for item in prior]
        previous = operations[-1] if operations else None
        allowed = {
            None: {"Decomposition"},
            "Decomposition": {"Selection", "Reformulation"},
            "Selection": {"Assessment", "Reformulation"},
            "Assessment": {"Reformulation"},
            "Reformulation": {"Selection"},
        }
        if operation not in allowed[previous] or (
            operation == "Reformulation" and operation in operations
        ):
            self.stop("guard_failure")
            raise BudgetDenied("Unapproved operation sequence or second reformulation")
        if operation == "Decomposition":
            try:
                messages = body["messages"]
                claim = json.loads(messages[0]["content"].rsplit("\n", 1)[-1])["input"]
                correct = (
                    len(messages) == 1
                    and messages[0]["role"] == "user"
                    and (hashlib.sha256(claim.encode()).hexdigest() == self.plan["claim_sha256"])
                )
            except (KeyError, TypeError, ValueError, AttributeError):
                correct = False
            if not correct:
                self.stop("guard_failure")
                raise BudgetDenied("Authorization does not cover this input claim")
        wire = json.dumps(body, ensure_ascii=True, allow_nan=False).encode()
        units = len(wire) + 512
        if units > INPUT_BOUND:
            self.stop("input_bound")
            raise BudgetDenied("Request exceeds conservative Free-plan input allowance")
        now = self.clock()
        if not math.isfinite(now) or any(item["reserved_at"] > now for item in prior):
            self.stop("guard_failure")
            raise BudgetDenied("Clock inconsistency")
        recent = [item for item in prior if now - item["reserved_at"] < WINDOW_SECONDS]
        shared = sum(item["input_units"] + OUTPUT_CAP for item in recent) + units + OUTPUT_CAP
        incoming = sum(item["input_units"] for item in recent) + units
        outgoing = (len(recent) + 1) * OUTPUT_CAP
        if (
            len(recent) + 1 > self.quota.rpm
            or shared > self.quota.tpm
            or self.quota.input_tpm is not None
            and incoming > self.quota.input_tpm
            or self.quota.output_tpm is not None
            and outgoing > self.quota.output_tpm
        ):
            self.stop("rate_window_exhausted")
            raise BudgetDenied("A new rate window is required; no automatic wait/resume")
        if len(prior) + 1 > min(self.quota.rpd, self.quota.available_requests_today) or sum(
            item["input_units"] + OUTPUT_CAP for item in prior
        ) + units + OUTPUT_CAP > min(self.quota.tpd, self.quota.available_tokens_today):
            self.stop("request_budget")
            raise BudgetDenied("Daily allocation exhausted")
        number = len(prior) + 1
        _write_exclusive(
            self.directory / f"request-{number:02d}-reservation.json",
            {
                "request_number": number,
                "operation": operation,
                "reserved_at": now,
                "payload_sha256": hashlib.sha256(wire).hexdigest(),
                "input_units": units,
                "output_tokens_reserved": OUTPUT_CAP,
                "usage_status": "unknown_until_reported",
            },
        )
        self.current = number
        return number

    def exchange(self, transport, body, **options):
        if not self.lock.acquire(blocking=False):
            raise BudgetDenied("Concurrent journal requests forbidden")
        try:
            if (
                options.get("url") != "https://api.groq.com/openai/v1/chat/completions"
                or options.get("retries") != 0
                or type(options.get("retries")) is not int
                or type(options.get("timeout")) not in (int, float)
                or not 0 < options["timeout"] <= 15
            ):
                self.stop("guard_failure")
                raise BudgetDenied("Endpoint/retry/timeout policy mismatch")
            number = self.reserve(body)
            started = self.monotonic()
            result = {"status_code": None, "usage": None, "category": "provider_failure"}
            try:
                reply = transport(body, **options)
                if (
                    not isinstance(reply, GroqReply)
                    or type(reply.status_code) is not int
                    or not 100 <= reply.status_code <= 599
                ):
                    raise ValueError("Invalid provider envelope")
                result["status_code"] = reply.status_code
                if reply.status_code != 200:
                    result["category"] = {
                        400: "invalid_request",
                        401: "authentication",
                        403: "permission",
                        404: "model_unavailable",
                        413: "request_size",
                        422: "schema_rejected",
                        429: "rate_limit",
                    }.get(reply.status_code, "provider_failure")
                    result["diagnostics"] = sanitize_diagnostics(reply.diagnostics)
                    self.stop("provider_failure")
                    return reply
                usage = reply.data.get("usage") if isinstance(reply.data, dict) else None
                if not isinstance(usage, dict) or any(
                    type(usage.get(k)) is not int or usage[k] < 0
                    for k in ("prompt_tokens", "completion_tokens", "total_tokens")
                ):
                    self.stop("unknown_usage")
                    result["category"] = "unknown_usage"
                    raise BudgetDenied("Unknown provider usage stops workflow")
                result["usage"] = {
                    k: usage[k] for k in ("prompt_tokens", "completion_tokens", "total_tokens")
                }
                if (
                    usage["total_tokens"] != usage["prompt_tokens"] + usage["completion_tokens"]
                    or usage["prompt_tokens"] > INPUT_BOUND
                    or usage["completion_tokens"] > OUTPUT_CAP
                ):
                    self.stop("unknown_usage")
                    raise BudgetDenied("Usage inconsistent with allowance")
                result["category"] = None
                if self.monotonic() - started > 15:
                    self.stop("deadline")
                    result["category"] = "deadline"
                    raise TimeoutError("Guarded provider request deadline exceeded")
                return reply
            except TimeoutError:
                result["category"] = "timeout"
                self.stop("deadline")
                raise
            except Exception:
                self.stop("provider_failure")
                raise
            finally:
                result["latency_ms"] = max(0, round((self.monotonic() - started) * 1000, 3))
                _write_exclusive(self.directory / f"request-{number:02d}-outcome.json", result)
        finally:
            self.lock.release()

    def validate_last(self, passed):
        if not passed:
            self.stop("invalid_output")
        if self.current is not None:
            _write_exclusive(
                self.directory / f"request-{self.current:02d}-validation.json",
                {
                    "passed": passed is True,
                },
            )
            self.current = None

    def snapshot(self):
        return inspect_journal(self.directory)


def inspect_journal(directory):
    """Read-only crash recovery. Unknown usage never refunds a slot or permits resuming."""
    directory = Path(directory)
    prepared = read_record(directory / "plan.json")
    plan = validate_plan(prepared.get("plan"))
    requests = []
    for path in sorted(directory.glob("request-??-reservation.json")):
        record = checked_record(RequestReservation, path)
        number = record["request_number"]
        outcome_path = directory / f"request-{number:02d}-outcome.json"
        validation_path = directory / f"request-{number:02d}-validation.json"
        outcome = checked_record(RequestOutcome, outcome_path) if outcome_path.exists() else None
        validation = read_record(validation_path) if validation_path.exists() else None
        if validation not in (None, {"passed": True}, {"passed": False}):
            raise BudgetDenied("Invalid validation record")
        requests.append({"reservation": record, "outcome": outcome, "validation": validation})
    return {
        "slots_consumed": len(requests),
        "stopped": (directory / "stopped.json").exists(),
        "pending_or_unknown_usage": any(
            r["outcome"] is None or r["outcome"]["usage"] is None for r in requests
        ),
        "resumable": False,
        "requests": requests,
        "input_tokenizer_estimate": None,
        "allocation_method": plan["allocation_method"],
    }
