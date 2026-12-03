"""The general runner exercises normal API, graph, cached G3, G4 and saved PG results."""

import json

import pytest
from fastapi.testclient import TestClient

from app.api.application import ApplicationService, HostedService
from app.core.openai_offline import FakeOpenAIHTTPS
from app.core.openai_session import SessionStore
from app.evaluation.runner import execute_batch, prepare_batch
from app.workflow.offline import corpus_dependencies
from tests.application_support import Responder, authorize_fake
from tests.evaluation_support import candidates
from tests.g2_support import ROOT
from tests.integration.test_retrieval_database import repository
from tests.integration.test_workflow_api import execute_inline

pytestmark = [
    pytest.mark.database,
    pytest.mark.model,
    pytest.mark.allow_hosts(["127.0.0.1", "::1"]),
]


@pytest.mark.parametrize("scenario", ["supported", "rate_limit", "two_cases"])
def test_general_batch_uses_normal_service_and_read_only_scorer(scenario):
    dataset = candidates()
    policy = prepare_batch(
        ROOT,
        dataset,
        ["CV-11", "CV-01"] if scenario == "two_cases" else ["CV-11"],
        mode="offline_fake_application",
        max_micro_usd=600000,
        max_run_micro_usd=300000,
        max_requests=52,
        max_tokens=200000,
        max_run_tokens=100000,
    )
    store = SessionStore(ROOT, policy.session_id)
    authorize_fake(store)
    fake = FakeOpenAIHTTPS(
        Responder("benchmark" if scenario == "two_cases" else scenario), timeout_limit=45
    )
    with repository() as repo:
        hosted = HostedService(
            repo.connection.engine, store=store, fake=fake, executor=execute_inline
        )
        service = ApplicationService(repo.connection.engine, hosted=hosted)
        with (
            corpus_dependencies(
                ROOT, repo.connection.engine.url.render_as_string(hide_password=False)
            ) as tools,
            TestClient(create_app(lambda: service)) as client,
        ):

            def api(method, path, body=None):
                response = client.request(method, "/api/v1/" + path, json=body)
                assert response.status_code in (200, 202), response.text
                return response.json()

            def probe(claim):
                found = tools.retrieve(claim)
                return dict(
                    query=claim,
                    source_sha256=policy.source_sha256,
                    initial_top5=[r["section_id"] for r in found["results"]],
                )

            def quote(e):
                return (
                    tools.serialize(dict(e["source_provenance"], quote=e["quote"])).get("verified")
                    is True
                )

            index = execute_batch(ROOT, dataset, store, api, probe, quote)
            assert len(index) == (2 if scenario == "two_cases" else 1)
            saved = json.loads(open(index[0]["path"], encoding="utf-8").read())
            assert saved["readback_verified"]
            assert saved["scoring_record"]["status"] == (
                "failed" if scenario == "rate_limit" else "completed"
            ), saved["scoring_record"]
            assert saved["scoring_record"]["dispatch_count"] == min(3, len(fake.wires))
            if scenario == "two_cases":
                assert len(fake.wires) == 6
                assert store.accounting()["slots_consumed"] == 6
                assert store.accounting()["outstanding_micro_usd"] == 0
            assert saved["scoring_record"]["initial_top5"]
            before = len(fake.wires)
            assert execute_batch(ROOT, dataset, store, api, probe, quote) == index
            assert len(fake.wires) == before
            assert not any(
                b"gold_verdict" in wire or b"candidate_sections" in wire for wire in fake.wires
            )


from app.main import create_app  # noqa: E402
