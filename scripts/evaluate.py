"""G8 offline evaluation only: validate, freeze human annotations, or run real tools/mock model."""

import argparse
import csv
import json
import subprocess
import sys
import time
from contextlib import contextmanager
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import Settings  # noqa: E402
from app.evaluation.benchmark import digest, freeze, validate  # noqa: E402
from app.evaluation.metrics import summarize, tool_outcomes  # noqa: E402
from app.workflow.mock import OfflineWorkflowModel  # noqa: E402
from app.workflow.offline import corpus_dependencies  # noqa: E402
from app.workflow.runner import run_isolated  # noqa: E402
from app.workflow.schemas import Limits  # noqa: E402


@contextmanager
def dependencies(url):
    with corpus_dependencies(ROOT, url) as tools:
        yield OfflineWorkflowModel("insufficient"), tools


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["validate", "freeze", "offline"])
    parser.add_argument("--dataset", type=Path, default=ROOT / "evaluation/candidates.json")
    parser.add_argument("--annotations", type=Path, nargs=3)
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/g8-offline")
    args = parser.parse_args()
    dataset = json.loads(args.dataset.read_text(encoding="utf-8"))
    sections = {
        s["id"]: s
        for s in json.loads((ROOT / "data/parsed/sections.json").read_text(encoding="utf-8"))
    }
    validate(dataset, sections)
    from app.ingestion.snapshot import load_snapshot

    snapshot = load_snapshot(ROOT / "data")
    if dataset["source_sha256"] != snapshot["manifest"]["raw_sha256"]:
        raise ValueError("Benchmark source pin mismatch")
    if args.command == "validate":
        print("20 source-bound candidates valid; human labels remain pending.")
        return
    if args.command == "freeze":
        if not args.annotations:
            parser.error("Three completed independent/adjudication forms required")
        result = freeze(dataset, *(json.loads(p.read_text()) for p in args.annotations))
        # Exclusive creation prevents silently overwriting a frozen benchmark.
        with args.output.open("x", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2)
        return
    settings = Settings(_env_file=ROOT / ".env")
    if settings.live_llm_enabled:
        raise ValueError("Offline evaluation refuses enabled live calls")
    args.output.mkdir(parents=True, exist_ok=False)
    records = []
    for case in dataset["cases"]:
        started = time.perf_counter()
        row = dict(id=case["id"], status="failed")
        try:
            run = run_isolated(
                case["claim"], partial(dependencies, settings.database_url.get_secret_value())
            )
            (args.output / (case["id"] + ".json")).write_text(json.dumps(run, indent=2))
            results = run["atomic_results"]
            if len(results) != 1:
                raise ValueError("Single-claim benchmark requires one atomic result")
            result = results[0]
            checks = []
            for e in result["evidence"]:
                c = e["citation"]
                checks.append(
                    c["verified"] is True
                    and c["corpus_sha256"] == dataset["source_sha256"]
                    and c["quote"]
                    == sections[c["canonical_section_id"]]["raw_text"][c["start"] : c["end"]]
                )
            events = run["trace"]
            row.update(
                status=run["status"],
                verdict=result["machine_verdict"],
                needs_review=result["needs_review"],
                quote_checks=checks,
                tool_checks=tool_outcomes(events),
                initial_top5=[h["section_id"] for h in result["attempts"][0]["initial"]][:5]
                if result["attempts"]
                else [],
                provider_usage=None,
                usage=run["usage"],
            )
        except Exception:
            row["error"] = "case_execution_or_validation_failure"
        row["latency_seconds"] = time.perf_counter() - started
        records.append(row)
        print(case["id"], row["status"], flush=True)
    if dataset["status"] == "frozen":
        if dataset["benchmark_sha256"] != digest(
            {k: v for k, v in dataset.items() if k != "benchmark_sha256"}
        ):
            raise ValueError("Frozen benchmark hash mismatch")
    summary = summarize(dataset["cases"], records, labelled=dataset["status"] == "frozen")
    summary.update(
        mode="offline-mock-engineering-only",
        dataset_sha256=digest(dataset),
        source_sha256=dataset["source_sha256"],
        commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        model="offline-scripted-mock",
        scenario="insufficient",
        prompt_sha256=digest((ROOT / "backend/app/workflow/nodes.py").read_text()),
        settings=Limits().model_dump(),
        embedding_model=json.loads((ROOT / "data/embedding_model.json").read_text()),
        evaluator_sha256=digest(Path(__file__).read_text(encoding="utf-8")),
        working_tree_dirty=bool(
            subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True)
        ),
        gold_status="human-adjudicated"
        if dataset["status"] == "frozen"
        else "pending-human-annotation",
    )
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2))
    (args.output / "cases.json").write_text(json.dumps(records, indent=2))
    with (args.output / "cases.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["id", "status", "verdict", "latency_seconds"])
        writer.writeheader()
        writer.writerows({k: r.get(k) for k in writer.fieldnames} for r in records)
    (args.output / "summary.md").write_text(
        "# Offline engineering run\n\nMock judgments; see gold_status. "
        "No real-model accuracy claim.\n\n"
        + "```json\n"
        + json.dumps(summary, indent=2)
        + "\n```\n"
    )


if __name__ == "__main__":
    main()
