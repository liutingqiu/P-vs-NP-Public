#!/usr/bin/env python3
"""Reject selected malformed Q1 certificates without altering the real one."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[1]


def identity_substitution(certificate: dict) -> None:
    """Valid general code, but invalid Q1 code: H=I and A=I+C."""
    case = certificate["cases"][0]
    item = next(e for e in case["optimal_encoders"] if e["coefficients_bk_b0_b1"] == [1, 1, 0])
    positions = case["positions_bitmasks_in_lex_subset_order"]
    index = {s: i for i, s in enumerate(positions)}
    universe = (1 << (2 * case["k"])) - 1
    item["H_sparse_integer_rows"] = [[[i, 1]] for i in range(len(positions))]
    item["A_sparse_rational_rows"] = [
        [[i, 1, 1], [index[s ^ universe], 1, 1]] for i, s in enumerate(positions)
    ]
    item["output_intervals_inclusive"] = [[0, 1] for _ in positions]
    item["bits_per_coordinate"] = 1
    item["total_bits"] = len(positions)


def main() -> None:
    spec = importlib.util.spec_from_file_location("independent_q1_verifier", ROOT / "scripts/verify_q1.py")
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)
    raw = (ROOT / "research/q1/certificate.json").read_bytes()
    certificate = json.loads(raw)
    mutations = [
        ("rank_Q", lambda c: c["cases"][0]["candidates"][0].__setitem__("rank_Q", 0)),
        ("basis_determinant", lambda c: c["cases"][0].__setitem__("basis_determinant_mod_prime", 31)),
        ("decoder_coefficient", lambda c: c["cases"][0]["optimal_encoders"][0]["A_sparse_rational_rows"][0][0].__setitem__(1, 2)),
        ("parameter_omission", lambda c: c["cases"][0]["candidates"].pop()),
        ("output_interval", lambda c: c["cases"][0]["optimal_encoders"][0]["output_intervals_inclusive"][0].__setitem__(0, -2)),
        ("non_Q1_identity_encoder", identity_substitution),
        ("coefficient_order", lambda c: c.__setitem__("coefficient_order", ["b0", "bk", "b1"])),
    ]
    results = []
    for name, mutate in mutations:
        changed = copy.deepcopy(certificate)
        mutate(changed)
        try:
            verifier.verify(changed)
        except ValueError as error:
            results.append({"mutation": name, "rejected": True, "reason": str(error)})
        else:
            raise AssertionError(f"Verifier accepted mutation: {name}")
    report = {
        "checked_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(),
        "certificate_sha256": hashlib.sha256(raw).hexdigest(),
        "method": "Independent verifier on in-memory altered copies; original unchanged. Negative checks are not a proof of verifier correctness.",
        "mutations": results,
    }
    (ROOT / "research/q1/rejection-checks.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"Rejected all {len(results)} malformed Q1 certificates")


if __name__ == "__main__":
    main()
