"""Build a public, allowlisted showcase snapshot from immutable measured artifacts."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "frontend/src/app/showcase/snapshot.json"


def build():
    folder = ROOT / "evaluation/results/admission-v3"

    def read(name):
        return json.loads((folder / name).read_text(encoding="utf8"))

    summary, cases, runs = read("summary.json"), read("case-status.json"), read("saved-runs.json")
    sections = {
        s["id"]: s
        for s in json.loads((ROOT / "data/parsed/sections.json").read_text(encoding="utf8"))
    }
    assert len(cases) == len(runs) == 20 and summary["accuracy"]["count"] == 15
    sources = {}
    retrieval = {}
    for case in cases:
        run = runs[case["id"]]
        assert run["assessment_mode"] == "hosted" and run["model_id"] == "openai:gpt-6.1-sol"
        for atom in run["atomic_results"]:
            assert not atom["review_history"]
            for e in atom["evidence"]:
                source = sections[e["canonical_section_id"]]
                assert e["verified"] is True
                assert source["raw_text"][e["start"] : e["end"]] == e["quote"]
                assert source["document_version"] == e["document_version"]
                assert e["source_url"].startswith("https://eur-lex.europa.eu/")
                sources[source["id"]] = dict(text=source["raw_text"], sha256=source["raw_sha256"])
        retrieval[case["id"]] = run["atomic_results"][0]["workflow_metadata"]["attempts"][0][
            "initial"
        ]
        # Only public result contracts are exported. Private account journals are never read.
    fields = [
        "status_counts",
        "accuracy",
        "accuracy_wilson_95",
        "confusion_matrix",
        "retrieval_at_5",
        "retrieval_recall_at_5",
        "insufficient_recall",
        "quote_integrity",
        "tool_success",
        "multi_hop_evidence_success",
        "latency",
        "review_rate",
        "abstention_rate",
        "per_category",
        "known_token_totals",
        "estimated_cost_usd",
        "benchmark_sha256",
        "source_sha256",
        "reference_provenance",
    ]
    data = dict(
        evaluated_commit="62e64cf",
        execution_commit="0dc0fa6",
        model="gpt-6.1-sol",
        reasoning_effort="low",
        summary={k: summary[k] for k in fields},
        cases=cases,
        runs=runs,
        sources=sources,
        retrieval=retrieval,
        stage_usage=read("stage-usage.json"),
        source_files={
            n: hashlib.sha256((folder / n).read_bytes()).hexdigest()
            for n in ["summary.json", "case-status.json", "saved-runs.json", "stage-usage.json"]
        },
        journey=[],
    )
    for name, directory in [
        ("Pilot", "exploratory-v1-partial"),
        ("Recovery v2", "recovery-v2"),
        ("Admission v3", "admission-v3"),
    ]:
        s = json.loads(
            (ROOT / f"evaluation/results/{directory}/summary.json").read_text(encoding="utf8")
        )
        data["journey"].append(
            dict(name=name, verdicts=s["status_counts"].get("completed", 0), cases=20)
        )
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    raw = build()
    if args.check:
        assert OUT.read_bytes() == raw, "Showcase snapshot drift"
    else:
        OUT.write_bytes(raw)
    print("Public showcase snapshot verified. No provider calls or source changes.")
