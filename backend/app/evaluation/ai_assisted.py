"""Explicit AI candidates + one human validator; never independent-human gold."""

from copy import deepcopy
from datetime import datetime

from app.evaluation.annotations import disagreements, finalized_cases, template, validate_rows
from app.evaluation.benchmark import digest
from app.verification.quotes import Rejection, match_quote

PROTOCOL = "ai-assisted-human-validated-v1"
PROVENANCE = "ai_assisted_human_validated_not_independent_human_gold"
ROLES = ("ai_reviewer_a", "ai_reviewer_b", "owner_adjudicator")
LIMITATIONS = [
    "AI-generated candidate annotations; not independently human-generated gold.",
    "Separate contexts/identities are operator-reported, not independently authenticated.",
    "Different model families can still share training data and correlated errors.",
    "One owner validates every case; no independent human legal-review replication.",
    "Twenty cases, artificial negatives, overlapping topics and dataset-development "
    "exposure limit generalization.",
    "Source-span validity proves authenticity, not entailment or multi-hop necessity.",
]


def timestamp(value):
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            raise ValueError
        return parsed
    except (AttributeError, TypeError, ValueError):
        raise ValueError("Actual completion timestamp with timezone required") from None


def blank(dataset, role):
    if role not in ROLES:
        raise ValueError("Unknown AI-assisted review role")
    human = role == "owner_adjudicator"
    rows = deepcopy(template(dataset, "adjudicator")["cases"])
    for row in rows:
        row["uncertainty"] = ""
        if human:
            row.update(human_approved=None, source_inspected=None)
    common = dict(
        protocol=PROTOCOL,
        role=role,
        dataset_sha256=digest(dataset),
        source_sha256=dataset["source_sha256"],
        completed_at=None,
        cases=rows,
    )
    if human:
        return dict(
            common,
            human_adjudicator=None,
            reference_provenance=PROVENANCE,
            reviewed_ai_form_sha256=None,
        )
    return dict(
        common,
        annotation_origin="ai_generated_candidate_not_human_gold",
        reviewer_identity=dict(provider=None, model=None, model_family=None, context_id=None),
        separate_context_confirmed=None,
        blind_to_other_review=None,
        blind_to_application_predictions=None,
        frozen_sources_supplied=None,
        prompt_sha256=None,
        raw_submission_sha256=None,
    )


def validate_form(dataset, form, role, snapshot):
    expected = blank(dataset, role)
    if (
        not isinstance(form, dict)
        or set(form) != set(expected)
        or any(
            form[k] != expected[k] for k in ("protocol", "role", "dataset_sha256", "source_sha256")
        )
        or form["source_sha256"] != snapshot["manifest"]["raw_sha256"]
    ):
        raise ValueError("AI-assisted protocol/source/version mismatch")
    timestamp(form["completed_at"])
    if role == "owner_adjudicator":
        if (
            not isinstance(form["human_adjudicator"], str)
            or not form["human_adjudicator"].strip()
            or form["reference_provenance"] != PROVENANCE
            or not isinstance(form["reviewed_ai_form_sha256"], list)
            or len(form["reviewed_ai_form_sha256"]) != 2
        ):
            raise ValueError("Actual owner identity and two reviewed AI form hashes required")
    else:
        identity = form["reviewer_identity"]
        if (
            form["annotation_origin"] != expected["annotation_origin"]
            or not isinstance(identity, dict)
            or set(identity) != set(expected["reviewer_identity"])
            or any(not isinstance(v, str) or not v.strip() for v in identity.values())
            or any(
                form[k] is not True
                for k in (
                    "separate_context_confirmed",
                    "blind_to_other_review",
                    "blind_to_application_predictions",
                    "frozen_sources_supplied",
                )
            )
        ):
            raise ValueError(
                "Actual AI identity and operator-confirmed blind source-only context required"
            )
        for field in ("prompt_sha256", "raw_submission_sha256"):
            value = form[field]
            if (
                not isinstance(value, str)
                or len(value) != 64
                or any(c not in "0123456789abcdef" for c in value)
            ):
                raise ValueError("Prompt and original submission hashes required")
    validate_rows(
        dataset,
        form["cases"],
        snapshot,
        set(expected["cases"][0]),
        candidate_qualification=role in ROLES[:2],
    )
    for row in form["cases"]:
        if not isinstance(row["uncertainty"], str):
            raise ValueError("Uncertainty must be explicit text")
        if role == "owner_adjudicator":
            if row["human_approved"] is not True or row["source_inspected"] is not True:
                raise ValueError("Every case requires actual human source inspection and approval")
        elif row["adjudication_action"] is not None or row["adjudication_note"] != "":
            raise ValueError("AI reviewers cannot approve human adjudication")
    return form


def normalize_submission(dataset, submitted, role, snapshot, prompt):
    """Mechanical source matching only; never infer/change verdicts or approvals."""
    if role not in ROLES[:2]:
        raise ValueError("Only AI candidate submissions may be normalized")
    result = deepcopy(submitted)
    sections = {s["id"]: s for s in snapshot["sections"]}
    for row in result["cases"]:
        spans = []
        for span in row["source_evidence"]:
            if "quote" not in span:
                spans.append(span)
                continue
            if set(span) != {"section_id", "quote", "start", "end", "relation"}:
                raise ValueError(
                    "AI passage requires section, quote, optional boundaries and relation"
                )
            if span["section_id"] not in sections:
                raise ValueError("Unknown source section")
            proposed = span["quote"]
            if span["start"] is not None or span["end"] is not None:
                proposed = {k: span[k] for k in ("quote", "start", "end")}
            match = match_quote(sections[span["section_id"]]["raw_text"], proposed)
            if isinstance(match, Rejection):
                raise ValueError("AI source-span rejected: " + match.reason.value)
            spans.append(
                dict(
                    section_id=span["section_id"],
                    start=match.start,
                    end=match.end,
                    relation=span["relation"],
                )
            )
        row["source_evidence"] = spans
    # Fingerprints identify original AI input and exact separately supplied prompt.
    result["raw_submission_sha256"] = digest(submitted)
    result["prompt_sha256"] = digest(prompt)
    validate_form(dataset, result, role, snapshot)
    return result


def compare(dataset, first, second, snapshot):
    for form, role in zip((first, second), ROLES[:2], strict=True):
        validate_form(dataset, form, role, snapshot)
    if first["reviewer_identity"]["context_id"] == second["reviewer_identity"]["context_id"]:
        raise ValueError("Two distinct review contexts required")
    families = [f["reviewer_identity"]["model_family"].casefold().strip() for f in (first, second)]
    known = not any(
        f in {"unknown", "not exposed", "not shown", "not confirmed", "unconfirmed"}
        for f in families
    )
    different = known and families[0] != families[1]
    return dict(
        differences=disagreements(first, second),
        different_model_families_reported=different,
        model_family_comparison_status="different_reported"
        if different
        else "same_reported"
        if known
        else "unknown",
        reviewed_ai_form_sha256=[digest(first), digest(second)],
        limitations=LIMITATIONS,
    )


def freeze(dataset, first, second, final, approval, snapshot):
    review = compare(dataset, first, second, snapshot)
    validate_form(dataset, final, ROLES[2], snapshot)
    if final["reviewed_ai_form_sha256"] != review["reviewed_ai_form_sha256"]:
        raise ValueError("Owner must inspect these exact AI reviews")
    if timestamp(final["completed_at"]) < max(
        timestamp(f["completed_at"]) for f in (first, second)
    ):
        raise ValueError("Human adjudication cannot precede AI reviews")
    if (
        not isinstance(approval, dict)
        or set(approval) != {"dataset_sha256", "owner", "approved", "approved_at"}
        or approval["dataset_sha256"] != digest(dataset)
        or approval["owner"] != final["human_adjudicator"]
        or approval["approved"] is not True
    ):
        raise ValueError("Separate actual owner adoption of exact candidate version required")
    timestamp(approval["approved_at"])
    cases, differences = finalized_cases(dataset, first, second, final, status=PROVENANCE)
    result = dict(
        dataset,
        cases=cases,
        status="frozen",
        annotation_protocol=PROTOCOL,
        reference_provenance=PROVENANCE,
        independently_human_generated=False,
        candidate_dataset=dataset,
        candidate_dataset_sha256=digest(dataset),
        annotations=[first, second, final],
        candidate_adoption=approval,
        disagreements=differences,
        reviewer_comparison=review,
        limitations=LIMITATIONS,
    )
    return dict(result, benchmark_sha256=digest(result))


def validate_frozen(dataset, snapshot):
    if dataset.get("status") != "frozen" or dataset.get("annotation_protocol") != PROTOCOL:
        raise ValueError("Frozen AI-assisted human-validated references required")
    if dataset.get("benchmark_sha256") != digest(
        {k: v for k, v in dataset.items() if k != "benchmark_sha256"}
    ):
        raise ValueError("Frozen benchmark checksum mismatch")
    original = dataset.get("candidate_dataset")
    if not isinstance(original, dict) or digest(original) != dataset.get(
        "candidate_dataset_sha256"
    ):
        raise ValueError("Exact original candidate version required")
    rebuilt = freeze(original, *dataset["annotations"], dataset["candidate_adoption"], snapshot)
    if rebuilt != dataset:
        raise ValueError("Frozen AI reviews/owner approvals/derived references inconsistent")
    return dataset
