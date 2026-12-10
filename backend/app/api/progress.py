"""Local browser capabilities and a durable, sanitized worker progress journal."""

import hashlib
import hmac
import json
import logging
import os
import secrets
import time
from contextvars import ContextVar
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Literal
from uuid import UUID

from fastapi import HTTPException, Request
from pydantic import BaseModel
from sqlalchemy import text

from app.core.config import Settings

logger = logging.getLogger(__name__)
LOCAL_ORIGINS = {"http://localhost:3000", "http://127.0.0.1:3000"}
PRODUCT_MARKER = "groq-product-v1"
STAGES = {
    "decompose",
    "retrieve",
    "follow_references",
    "select_and_verify_spans",
    "assess_evidence",
    "decide",
    "reformulate",
    "mark_review",
    "finish_claim",
    "finalize",
}


class ProgressEvent(BaseModel):
    id: int
    type: Literal["run.started", "stage", "run.terminal"]
    run_id: UUID
    timestamp: str
    status: Literal["running", "started", "ok", "error", "rejected", "completed", "failed"]
    stage: str | None = None
    claim_index: int | None = None


def directory(run_id):
    root = Settings().local_progress_directory
    return Path(root) / str(run_id) if root else None


def cookie_name(run_id):
    return "cv_run_" + run_id.hex


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


@dataclass
class Admission:
    token: str
    run_id: UUID | None = None
    product: bool = False

    @classmethod
    def requested(cls, request):
        if (
            request.headers.get("x-claimveritas-progress") == "1"
            and request.headers.get("origin") in LOCAL_ORIGINS
            and Settings().local_progress_directory
        ):
            return cls(secrets.token_urlsafe(32))
        return None

    def reserve(self, run_id):
        entry = directory(run_id)
        entry.mkdir(parents=True, exist_ok=self.product)
        with (entry / "owner").open("w" if self.product else "x", encoding="ascii") as handle:
            handle.write(digest(self.token))
            handle.flush()
            os.fsync(handle.fileno())
        self.run_id = run_id


admission: ContextVar[Admission | None] = ContextVar("progress_admission", default=None)


def authorize(request: Request, run_id: UUID, *, engine=None, stream=False):
    if engine is not None:
        with engine.connect() as conn:
            marker = conn.execute(
                text("SELECT mock_scenario FROM runs WHERE id=:id"),
                {"id": run_id},
            ).scalar_one_or_none()
        if marker == PRODUCT_MARKER:
            from app.api.owner import run_token

            expected = run_token(run_id)
            token = request.cookies.get(cookie_name(run_id), "")
            if not expected or not token.isascii() or not hmac.compare_digest(expected, token):
                raise HTTPException(403)
            if stream and directory(run_id) is None:
                raise HTTPException(404)
            return
    entry = directory(run_id)
    if entry is None or not entry.is_dir():
        if stream:
            raise HTTPException(404)
        return
    try:
        expected = (entry / "owner").read_text(encoding="ascii")
    except OSError:
        raise HTTPException(403) from None
    token = request.cookies.get(cookie_name(run_id), "")
    if len(token) != 43 or not hmac.compare_digest(expected, digest(token)):
        raise HTTPException(403)


def observer(run_id):
    entry = directory(run_id)
    if entry is None or not (entry / "owner").is_file():
        return None
    next_sequence = 0

    def observe(trace):
        nonlocal next_sequence
        pending = trace[next_sequence:]
        next_sequence = len(trace)
        events = [
            {
                "id": event.sequence + 1,
                "type": "stage",
                "timestamp": event.timestamp,
                "stage": event.node,
                "claim_index": event.claim_index,
                "status": event.status,
            }
            for event in pending
            if event.node in STAGES and event.operation == event.node
        ]
        if events:
            try:
                with (entry / "events.jsonl").open("a", encoding="utf-8", newline="\n") as handle:
                    handle.writelines(
                        json.dumps(event, separators=(",", ":")) + "\n" for event in events
                    )
                    handle.flush()
                    os.fsync(handle.fileno())
            except OSError:
                logger.warning("progress_journal_unavailable run_id=%s", run_id)

    return observe


def run_state(service, run_id):
    with service.engine.connect() as conn:
        row = (
            conn.execute(
                text("SELECT status, started_at, completed_at, model_id FROM runs WHERE id=:id"),
                {"id": run_id},
            )
            .mappings()
            .one_or_none()
        )
    if row is None:
        raise HTTPException(404)
    # Reconcile expired workers through the authoritative service, never dispatch a replacement.
    product = row["model_id"].startswith(("groq:", "gemini:", "openrouter:"))
    hosted = row["model_id"].startswith(("openai:", "offline-openai-application-"))
    expiry = timedelta(seconds=271 if product else 331 if hosted else 121)
    if row["status"] == "running" and datetime.now(UTC) - row["started_at"] > expiry:
        run = service.get(run_id)
        return dict(row, status=run.status, completed_at=run.completed_at)
    return row


def frames(service, run_id, cursor, *, window=24.0, interval=0.3):
    """Short resumable HTTP windows with stable IDs. No provider or model is accessed."""
    started = keepalive = time.monotonic()
    row = run_state(service, run_id)
    yield "retry: 1200\n\n"
    if cursor < 0:
        cursor = 0
        yield frame(
            run_id,
            dict(
                id=0, type="run.started", timestamp=row["started_at"].isoformat(), status="running"
            ),
        )
    log = directory(run_id) / "events.jsonl"
    offset = 0
    while time.monotonic() - started < window:
        row = run_state(service, run_id)
        if log.is_file():
            with log.open("rb") as handle:
                handle.seek(offset)
                for line in handle:
                    if not line.endswith(b"\n"):
                        break
                    offset += len(line)
                    event = json.loads(line)
                    if event["id"] > cursor:
                        cursor = event["id"]
                        yield frame(run_id, event)
        if row["status"] != "running":
            # Larger than any trace ID. Re-send terminal on a terminal reconnect; it is idempotent.
            yield frame(
                run_id,
                dict(
                    id=100000,
                    type="run.terminal",
                    status=row["status"],
                    timestamp=row["completed_at"].isoformat(),
                ),
            )
            return
        if time.monotonic() - keepalive >= 8:
            yield ": keepalive\n\n"
            keepalive = time.monotonic()
        time.sleep(interval)


def frame(run_id, event):
    payload = ProgressEvent(run_id=run_id, **event).model_dump_json(exclude_none=True)
    return f"id: {event['id']}\nevent: {event['type']}\ndata: {payload}\n\n"
