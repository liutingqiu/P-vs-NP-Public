#!/usr/bin/env python3
"""Reproduce the selected certificates and finite audits, then check packaging."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / ".artifacts"
REPORT_PATH = ROOT / "provenance/validation.json"


def main() -> int:
    if not __debug__:
        raise RuntimeError("Assertions must remain enabled for the finite audits")
    if sys.version_info < (3, 11):
        raise RuntimeError("Use Python 3.11 or newer")
    ARTIFACTS.mkdir(exist_ok=True)
    report = {"status": "in_progress", "checked_at_utc": datetime.now(timezone.utc).isoformat(),
              "python_version": platform.python_version(), "arithmetic": "exact integers, rational Fractions, and finite fields",
              "steps": [], "source_sha256": {}, "formal_proof_replay": False,
              "general_P_vs_NP_proof": False, "finite_checks_are_all_parameter_proofs": False,
              "q2_evaluation_helpers_shared": True,
              "candidate_list_generator_implemented": False,
              "candidate_search_test_oracle_is_exponential": True}
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n")
    commands = [
        ["scripts/solve_q1.py", "--output", ".artifacts/regenerated-q1.json"],
        ["scripts/verify_q1.py"],
        ["scripts/check_q1_rejections.py"],
        ["scripts/check_binary_fiber_degree.py"],
        ["scripts/check_binary_geometric_obstruction.py"],
        ["scripts/check_affine_hull_lift.py"],
        ["scripts/check_candidate_hull_search.py"],
        ["scripts/check_or_chain_semantics.py"],
        ["research/mazor-pass/sparsification-replay.py"],
        ["research/mazor-pass/gir-counting-replay.py"],
        ["research/arithmetic-boolean/boolean-fiber-replay.py"],
        ["research/negation-bounds/finite-replay.py"],
        ["research/negation-bounds/independent-check.py"],
        ["-m", "unittest", "discover", "-s", "tests", "-v"],
        ["scripts/check_workspace.py"],
        ["scripts/check_publication.py"],
    ]
    environment = dict(os.environ)
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    try:
        for index, arguments in enumerate(commands, start=1):
            command = [sys.executable, "-B", *arguments]
            result = subprocess.run(command, cwd=ROOT, env=environment, capture_output=True, text=True)
            (ARTIFACTS / f"check-{index}.log").write_text(result.stdout + result.stderr)
            report["steps"].append({"command": ["python3", "-B", *arguments], "exit_code": result.returncode})
            if result.returncode:
                raise RuntimeError(f"Check {index} failed; inspect its ignored local log")
            if index == 1:
                regenerated = (ARTIFACTS / "regenerated-q1.json").read_bytes()
                if regenerated != (ROOT / "research/q1/certificate.json").read_bytes():
                    raise RuntimeError("Regenerated Q1 certificate differs from the published bytes")
                report["regenerated_q1_certificate_identical"] = True
            print(f"PASSED {index}/{len(commands)}: {' '.join(arguments)}", flush=True)
        for path in sorted(ROOT.rglob("*")):
            relative = path.relative_to(ROOT)
            if any(part.startswith(".") for part in relative.parts) or not path.is_file():
                continue
            if path.suffix in {".py", ".md"} or (relative.parts[0] == "research" and path.suffix == ".json"):
                report["source_sha256"][relative.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
        report["status"] = "passed"
    except (OSError, RuntimeError) as error:
        report["status"] = "failed"
        report["failure"] = str(error)
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"Release validation: {report['status']}")
    return int(report["status"] != "passed")


if __name__ == "__main__":
    sys.exit(main())
