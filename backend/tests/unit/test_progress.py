import json
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.api import progress
from app.main import create_app
from app.workflow.schemas import Event

pytestmark = pytest.mark.allow_hosts(["127.0.0.1", "::1"])


def test_progress_frames_are_sanitized_incremental_and_resumable(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCAL_PROGRESS_DIRECTORY", str(tmp_path))
    run_id = uuid4()
    grant = progress.Admission("private-value")
    grant.reserve(run_id)
    clock = datetime.now(UTC)
    state = {"status": "running", "started_at": clock, "completed_at": clock}
    monkeypatch.setattr(progress, "run_state", lambda *_: state)
    publish = progress.observer(run_id)
    events = [
        Event(
            sequence=0,
            timestamp=clock.isoformat(),
            node="retrieve",
            operation="retrieve",
            status="started",
            claim_index=0,
            retry_count=0,
            section_ids=["private quotation lookup"],
            code="private",
        )
    ]
    stream = progress.frames(None, run_id, -1, interval=0)
    assert next(stream) == "retry: 1200\n\n"
    assert "event: run.started" in next(stream)
    publish(events)
    first = next(stream)
    assert "id: 1\nevent: stage" in first
    assert "private" not in first
    payload = json.loads(first.split("data: ", 1)[1])
    assert payload["run_id"] == str(run_id) and payload["stage"] == "retrieve"
    publish(events)
    stream.close()

    # A new generator reads the persisted journal and resumes beyond the last event.
    events.append(events[0].model_copy(update={"sequence": 1, "status": "ok"}))
    publish(events)
    state["status"] = "failed"
    resumed = list(progress.frames(None, run_id, 1))
    assert "id: 2\nevent: stage" in resumed[1]
    assert "event: run.terminal" in resumed[2] and '"status":"failed"' in resumed[2]
    assert len(resumed) == 3


def test_missing_and_unauthorized_streams_are_rejected_before_service(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCAL_PROGRESS_DIRECTORY", str(tmp_path))
    run_id = uuid4()
    progress.Admission("browser-only").reserve(run_id)

    def unexpected():
        pytest.fail("Unauthorized request reached the run service")

    with TestClient(create_app(service_factory=unexpected)) as client:
        assert client.get(f"/api/v1/runs/{uuid4()}/events").status_code == 404
        for suffix in ("", "/events", "/evidence", "/accounting"):
            assert client.get(f"/api/v1/runs/{run_id}{suffix}").status_code == 403
        assert (
            client.post(
                "/api/v1/verify", json={"text": "Replay", "request_id": str(run_id)}
            ).status_code
            == 403
        )


def test_expired_worker_is_reconciled_without_submission():
    run_id = uuid4()
    now = datetime.now(UTC)
    engine = MagicMock()
    connection = engine.connect.return_value.__enter__.return_value
    connection.execute.return_value.mappings.return_value.one_or_none.return_value = {
        "status": "running",
        "started_at": now - timedelta(seconds=135),
        "completed_at": None,
        "model_id": "offline-scripted-mock",
    }
    service = SimpleNamespace(
        engine=engine,
        get=MagicMock(
            return_value=SimpleNamespace(
                status="failed",
                completed_at=now,
            )
        ),
    )
    state = progress.run_state(service, run_id)
    assert state["status"] == "failed" and state["completed_at"] == now
    service.get.assert_called_once_with(run_id)
