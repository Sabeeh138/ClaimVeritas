"""G1 filesystem snapshot builder/checker, deliberately independent of DB/LLMs."""

import argparse
import json
import re
import sys
from collections import Counter
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
source = import_module("app.ingestion.source")
parser_module = import_module("app.ingestion.parser")
references = import_module("app.ingestion.references")


def encoded(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()


def build(data_dir: Path, *, check: bool = False, fetch_missing: bool = False) -> dict:
    manifest = source.load_manifest(data_dir / "source_manifest.json")
    if manifest.get("reference_extractor_version") != references.REFERENCE_EXTRACTOR_VERSION:
        raise ValueError("Reference extractor version differs from the pinned manifest.")
    raw = source.load_source(data_dir, manifest, fetch_missing=fetch_missing)
    sections = parser_module.parse_sections(raw, manifest["selected_source_ids"])
    expected = manifest["selected_section_ids"]
    if [s["id"] for s in sections] != expected:
        raise ValueError("Section inventory differs from manifest; review parser/coverage changes.")
    tree = source.validate_identity(raw)
    available = set()
    for node in tree.iter():
        ident = node.get("id", "")
        if re.fullmatch(r"art_\d+", ident):
            available.add("ART_" + ident[4:])
        elif re.fullmatch(r"anx_[IVX]+", ident):
            available.add("ANNEX_" + ident[4:])
    edges, unresolved = references.extract_references(sections, available)
    audit = json.loads((data_dir / "qa/source_review.json").read_text(encoding="utf-8"))
    references.apply_review(edges, audit, source.sha256(raw))
    diagnostics = {
        "unresolved_references": unresolved,
        "omitted_ambiguous_labels": [
            a for s in sections for a in s.get("omitted_ambiguous_labels", [])
        ],
        "counts": {
            "sections": len(sections),
            "resolved_occurrences": len(edges),
            "reviewed_occurrences": sum(e["verified"] for e in edges),
            "unresolved_occurrences": len(unresolved),
            "unresolved_by_reason": dict(sorted(Counter(e["reason"] for e in unresolved).items())),
        },
    }
    for name, value in [
        ("sections.json", sections),
        ("references.json", edges),
        ("diagnostics.json", diagnostics),
    ]:
        content = encoded(value)
        expected_hash = manifest["artifacts_sha256"][name]
        if source.sha256(content) != expected_hash:
            raise ValueError(f"Derived snapshot checksum mismatch: {name}")
        path = data_dir / "parsed" / name
        if check:
            if not path.exists() or path.read_bytes() != content:
                raise ValueError(f"Derived artifact missing or changed: {name}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.exists() or path.read_bytes() != content:
                temporary = path.with_suffix(".tmp")
                temporary.write_bytes(content)
                temporary.replace(path)
    return diagnostics["counts"]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="Validate pinned bytes; do not write.")
    cli.add_argument(
        "--fetch-missing", action="store_true", help="Opt-in official source download."
    )
    args = cli.parse_args()
    try:
        print(
            json.dumps(
                build(ROOT / "data", check=args.check, fetch_missing=args.fetch_missing), indent=2
            )
        )
    except (ValueError, OSError) as error:
        cli.exit(1, f"Snapshot validation failed: {error}\n")
