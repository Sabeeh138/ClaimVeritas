"""Offline preparation/status/read only unless separately digest-authorized."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.openai_workflow_trial import DIRECTORY, digest, prepare, readiness, verify  # noqa: E402
from app.workflow.openai_workflow_trial import execute, read  # noqa: E402

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    actions = p.add_mutually_exclusive_group()
    actions.add_argument("--prepare", action="store_true")
    actions.add_argument("--execute-approved", action="store_true")
    actions.add_argument("--read", action="store_true")
    args = p.parse_args()
    directory = ROOT / DIRECTORY
    try:
        if args.execute_approved:
            report = execute(ROOT, directory)
        elif args.read:
            report = read(ROOT, directory)
        else:
            m = prepare(ROOT, directory) if args.prepare else verify(ROOT, directory)
            report = {
                "manifest": m,
                "manifest_sha256": digest(m),
                "blockers": readiness(ROOT, m),
                "hosted_requests": 0,
            }
        print(json.dumps(report, indent=2))
    except Exception:
        print('{"status":"blocked","error":"workflow_preflight_or_consumed_allocation"}')
        raise SystemExit(2) from None
