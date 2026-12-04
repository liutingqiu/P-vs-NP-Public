#!/usr/bin/env python3
"""Exhaustively audit the projection/weighted-degree bound at k=2.

Uses every F2 row space of length six, q=0 and q=1. Also checks selected
weighted-degree predictions by exact rational monomial evaluations on fibers.
The mathematical all-k proof is in research/q2/geometric-obstruction.zh-CN.md.
"""

from __future__ import annotations

import hashlib
import itertools
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from check_binary_fiber_degree import actual_degree, row_spaces


ROOT = Path(__file__).resolve().parents[1]


def binary_rank(rows: list[int]) -> int:
    pivots = {}
    for row in rows:
        while row:
            p = row.bit_length() - 1
            if p not in pivots:
                pivots[p] = row
                break
            row ^= pivots[p]
    return len(pivots)


def analyze(space: tuple[int, ...], positions: list[int], k: int, q: int, active: int | None = None) -> dict | None:
    length = len(positions)
    universe = (1 << (2 * k)) - 1
    active = universe if active is None else active
    chosen, weights_by_target, allowed_by_target, minimal_degrees, minimal_weights = [], [], [], [], []
    for i, s in enumerate(positions):
        weights = [(((s & t) | (~(s | t) & universe)) & active).bit_count() for t in positions]
        allowed = sum(1 << j for j, t in enumerate(positions) if i != j and (s & t).bit_count() <= q)
        candidates = []
        for w in space:
            if not w & (1 << i):
                continue
            remote = w ^ (1 << i)
            if remote & ~allowed:
                continue
            weight = sum(weights[j] for j in range(length) if remote & (1 << j))
            candidates.append((weight, remote.bit_count(), remote, w))
        if not candidates:
            return None
        best = min(candidates)
        chosen.append(best[3])
        minimal_weights.append(best[0])
        minimal_degrees.append(min(c[1] for c in candidates))
        weights_by_target.append(weights)
        allowed_by_target.append(allowed)
    rank = len(space).bit_length() - 1
    assert binary_rank(list(space)) == rank
    for a in range(2 * k):
        if not active & (1 << a):
            continue
        projection = sum(1 << i for i, s in enumerate(positions) if s & (1 << a))
        for side in (projection, ((1 << length) - 1) ^ projection):
            projected_rank = binary_rank([w & side for w in space])
            good = sum(bool(side & (1 << i)) and (chosen[i] & side) == (1 << i) for i in range(length))
            assert good <= projected_rank <= rank
    lhs, rhs = sum(minimal_weights), active.bit_count() * (length - 2 * rank)
    assert lhs >= rhs
    degree = max(minimal_degrees)
    assert 2 * k * rank >= length * (k - degree * q)
    return {"rank": rank, "weighted_sum": lhs, "weighted_lower_bound": rhs,
            "degrees": minimal_degrees, "weights": minimal_weights,
            "weights_by_target": weights_by_target, "allowed_by_target": allowed_by_target}


def audit_fibers(space: tuple[int, ...], positions: list[int], result: dict) -> int:
    fibers = {}
    for x in range(1 << len(positions)):
        advice = tuple((x & w).bit_count() % 2 for w in space)
        fibers.setdefault(advice, []).append(x)
    checked = 0
    for i in range(len(positions)):
        for points in fibers.values():
            degree = actual_degree(points, result["allowed_by_target"][i], i, result["weights_by_target"][i])
            assert degree == result["weights"][i]
            checked += 1
    return checked


def main() -> None:
    k = 2
    positions = [sum(1 << x for x in s) for s in itertools.combinations(range(2 * k), k)]
    spaces = row_spaces(len(positions))
    assert len(spaces) == 2825
    cases = []
    for q in (0, 1):
        checked = 0
        for space in spaces:
            checked += analyze(space, positions, k, q) is not None
        cases.append({"k": k, "q": q, "row_spaces_examined": len(spaces), "all_targets_recoverable": checked})
    complement_rows = []
    index = {s: i for i, s in enumerate(positions)}
    for i, s in enumerate(positions):
        j = index[((1 << (2 * k)) - 1) ^ s]
        if i < j:
            complement_rows.append((1 << i) | (1 << j))
    pair_space = {0}
    for w in complement_rows:
        pair_space |= {x ^ w for x in list(pair_space)}
    selected = [("all-bit parity", (0, 63)), ("complement-pair parities", tuple(sorted(pair_space))), ("full advice", tuple(range(64)))]
    examples = []
    for name, space in selected:
        result = analyze(space, positions, k, 1)
        checks = audit_fibers(space, positions, result)
        examples.append({"name": name, "rank": result["rank"], "minimal_weights": result["weights"], "fiber_checks": checks})
    active_checks = 0
    for space in spaces:
        for active in range(1 << (2 * k)):
            active_checks += analyze(space, positions, k, 1, active) is not None
    report = {
        "checked_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(),
        "status": "passed",
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "shared_evaluation_helper_sha256": hashlib.sha256((ROOT / "scripts/check_binary_fiber_degree.py").read_bytes()).hexdigest(),
        "scope": "Finite k=2 audit; helper reused from degree audit; not an independent formal proof or general P-vs-NP result",
        "cases": cases,
        "active_coordinate_subsets_per_row_space": 1 << (2 * k),
        "recoverable_active_coordinate_cases_checked": active_checks,
        "selected_exact_rational_evaluation_checks": examples,
    }
    (ROOT / "research/q2/geometric-audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
