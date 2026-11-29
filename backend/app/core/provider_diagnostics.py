"""Closed-vocabulary diagnostics: never retain provider messages or arbitrary identifiers."""

import re

CODES = frozenset(
    {
        "json_validate_failed",
        "tool_use_failed",
        "model_not_found",
        "invalid_api_key",
        "invalid_request_error",
        "rate_limit_exceeded",
        "context_length_exceeded",
        "insufficient_quota",
        "permission_denied",
        "invalid_value",
        "unsupported_value",
        "unsupported_parameter",
        "invalid_json_schema",
    }
)
TYPES = frozenset(
    {
        "invalid_request_error",
        "authentication_error",
        "permission_error",
        "rate_limit_error",
        "server_error",
        "not_found_error",
        "invalid_request",
    }
)
ROOTS = frozenset(
    {
        "model",
        "messages",
        "response_format",
        "max_completion_tokens",
        "reasoning_effort",
        "reasoning_format",
        "include_reasoning",
        "stream",
    }
)
PARTS = ROOTS | frozenset(
    {
        "json_schema",
        "schema",
        "properties",
        "claims",
        "items",
        "start",
        "end",
        "text",
        "ambiguous",
        "required",
        "additionalProperties",
        "$defs",
        "AtomicClaim",
        "$ref",
        "strict",
        "name",
        "content",
        "role",
        "type",
    }
)
STATUSES = frozenset(
    {
        "parsed",
        "unrecognized",
        "malformed",
        "oversize",
        "unexpected_content_type",
        "unexpected_encoding",
        "read_failure",
    }
)


def parameter(value):
    if not isinstance(value, str) or len(value) > 128:
        return None
    path = re.sub(r"\[(\d{1,3})\]", r".\1", value)
    parts = path.split(".")
    if parts[0] not in ROOTS or any(
        p not in PARTS and not re.fullmatch(r"\d{1,3}", p) for p in parts
    ):
        return None
    return path


def sanitize_diagnostics(value):
    result = {"body_status": "unrecognized"}
    if not isinstance(value, dict):
        return result
    if isinstance(value.get("body_status"), str) and value["body_status"] in STATUSES:
        result["body_status"] = value["body_status"]
    if isinstance(value.get("code"), str) and value["code"] in CODES:
        result["code"] = value["code"]
    if isinstance(value.get("type"), str) and value["type"] in TYPES:
        result["type"] = value["type"]
    path = parameter(value.get("param"))
    if path:
        result["param"] = path
    # These summaries are local constants, never copied from a provider message.
    if result.get("code") == "json_validate_failed":
        result["summary"] = "Provider could not generate output matching the requested JSON schema."
    elif result.get("code") == "invalid_json_schema":
        result["summary"] = "Provider rejected the supplied JSON schema."
    return result


def error_fields(payload):
    error = payload.get("error") if isinstance(payload, dict) else None
    if not isinstance(error, dict):
        return {"body_status": "unrecognized"}
    return sanitize_diagnostics(
        {
            "body_status": "parsed",
            "code": error.get("code"),
            "type": error.get("type"),
            "param": error.get("param"),
        }
    )
