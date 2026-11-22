"""Case-level metrics. Failures stay in denominators; missing measurements stay unknown."""

import math
from collections import Counter

VERDICTS = ("SUPPORTED", "CONTRADICTED", "INSUFFICIENT_EVIDENCE", "NEEDS_REVIEW")


def tool_outcomes(events):
    """One outcome per started invocation, including post-return validation failures."""
    names = {"hybrid_search", "verified_references", "verify_quote", "serialize_quote"}
    outcomes, latest = [], {}
    for event in events:
        operation = event["operation"]
        if operation not in names:
            continue
        if event["status"] == "started":
            latest[operation] = len(outcomes)
            outcomes.append(False)
        elif operation in latest:
            outcomes[latest[operation]] = event["status"] == "ok"
    return outcomes


def ratio(numerator, denominator):
    return dict(
        count=numerator,
        total=denominator,
        percent=100 * numerator / denominator if denominator else None,
    )


def summarize(
    cases, records, *, labelled=False, input_usd_per_million=None, output_usd_per_million=None
):
    ids = [c["id"] for c in cases]
    if len(set(ids)) != len(ids) or len({r["id"] for r in records}) != len(records):
        raise ValueError("Duplicate case identifiers")
    if set(r["id"] for r in records) - set(ids):
        raise ValueError("Unknown case result")
    by_id = {r["id"]: r for r in records}
    rows = [by_id.get(i, dict(id=i, status="missing")) for i in ids]
    matrix = {v: {p: 0 for p in (*VERDICTS, "FAILED")} for v in VERDICTS}
    correct = hits = eligible = insufficient = recalled = 0
    for case, row in zip(cases, rows, strict=True):
        prediction = row.get("verdict") if row.get("status") == "completed" else "FAILED"
        if prediction not in VERDICTS:
            prediction = "FAILED"
        if labelled:
            gold = case["gold_verdict"]
            if gold not in VERDICTS:
                raise ValueError("Unlabelled case cannot be scored")
            matrix[gold][prediction] += 1
            correct += gold == prediction
            evidence = case["gold_sections"]
            if evidence:
                eligible += 1
                hits += bool(set(evidence) & set(row.get("initial_top5", [])[:5]))
            if gold == "INSUFFICIENT_EVIDENCE":
                insufficient += 1
                recalled += prediction == gold
    latencies = sorted(r["latency_seconds"] for r in rows if "latency_seconds" in r)
    if any(not math.isfinite(t) or t < 0 for t in latencies):
        raise ValueError("Invalid measured latency")
    quotes = [q for r in rows for q in r.get("quote_checks", [])]
    tools = [t for r in rows for t in r.get("tool_checks", [])]
    usage = [r.get("provider_usage") for r in rows]
    complete_usage = bool(usage) and all(u is not None for u in usage)
    cost = None
    if complete_usage and input_usd_per_million is not None and output_usd_per_million is not None:
        if input_usd_per_million < 0 or output_usd_per_million < 0:
            raise ValueError("Negative price")
        cost = (
            sum(
                u["input_tokens"] * input_usd_per_million
                + u["output_tokens"] * output_usd_per_million
                for u in usage
            )
            / 1_000_000
        )
    return dict(
        cases=len(cases),
        status_counts=dict(Counter(r["status"] for r in rows)),
        accuracy=ratio(correct, len(cases)) if labelled else None,
        confusion_matrix=matrix if labelled else None,
        retrieval_at_5=ratio(hits, eligible) if labelled else None,
        retrieval_excluded=len(cases) - eligible if labelled else None,
        insufficient_recall=ratio(recalled, insufficient) if labelled else None,
        quote_integrity=ratio(sum(q is True for q in quotes), len(quotes)),
        tool_success=ratio(sum(t is True for t in tools), len(tools)),
        tool_measurement_cases=sum("tool_checks" in r for r in rows),
        review_rate=ratio(sum(r.get("needs_review") is True for r in rows), len(rows)),
        latency=dict(
            measured=len(latencies),
            missing=len(rows) - len(latencies),
            p50=latencies[math.ceil(0.5 * len(latencies)) - 1] if latencies else None,
            p95=latencies[math.ceil(0.95 * len(latencies)) - 1] if latencies else None,
        ),
        provider_usage_complete=complete_usage,
        provider_usage=usage,
        estimated_cost_usd=cost,
    )
