#!/usr/bin/env python3
"""Small exact evaluation-matrix audit of the binary-advice degree lemma.

Enumerates every binary row space for 1<=n<=4, every allowed coordinate subset,
every target outside that subset, and every nonempty advice fiber. The observed
degree is obtained by rational elimination on literal monomial evaluations,
not by the Fourier proof or the predicted coset-distance formula.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from fractions import Fraction
from pathlib import Path
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[1]


def row_spaces(n: int) -> list[tuple[int, ...]]:
    spaces = {(0,)}
    pending = [(0,)]
    while pending:
        current = pending.pop()
        for v in range(1, 1 << n):
            if v in current:
                continue
            enlarged = tuple(sorted(set(current) | {x ^ v for x in current}))
            if enlarged not in spaces:
                spaces.add(enlarged)
                pending.append(enlarged)
    return sorted(spaces, key=lambda w: (len(w), w))


def submasks(mask: int) -> list[int]:
    return [s for s in range(mask + 1) if s & mask == s]


def actual_degree(points: list[int], allowed: int, target: int, weights: list[int] | None = None) -> int | None:
    """Incrementally span evaluation columns over Q, degree by degree."""
    pivots = {}

    def reduce_vector(vector: list[Fraction]) -> list[Fraction]:
        vector = list(vector)
        for index, basis in sorted(pivots.items()):
            scale = vector[index]
            if scale:
                vector = [a - scale * b for a, b in zip(vector, basis)]
        return vector

    def insert(vector: list[Fraction]) -> None:
        reduced = reduce_vector(vector)
        pivot = next((i for i, value in enumerate(reduced) if value), None)
        if pivot is not None:
            scale = reduced[pivot]
            pivots[pivot] = [value / scale for value in reduced]

    monomials = submasks(allowed)
    if weights is None:
        weights = [1] * max(1, allowed.bit_length())
    costs = {m: sum(w for i, w in enumerate(weights) if m & (1 << i)) for m in monomials}
    desired = [Fraction(bool(x & (1 << target))) for x in points]
    for degree in sorted(set(costs.values())):
        for monomial in monomials:
            if costs[monomial] == degree:
                insert([Fraction(x & monomial == monomial) for x in points])
        if not any(reduce_vector(desired)):
            return degree
    return None


def check_space(n: int, space: tuple[int, ...], full: bool = True) -> dict:
    # Redundant H rows are intentional: using all of W gives the same fibers.
    fibers = {}
    for x in range(1 << n):
        advice = tuple((x & w).bit_count() % 2 for w in space)
        fibers.setdefault(advice, []).append(x)
    checks = 0
    all_remote_degrees = []
    for target in range(n):
        remote = ((1 << n) - 1) ^ (1 << target)
        for allowed in submasks(remote) if full else [remote]:
            distances = [t.bit_count() for t in submasks(allowed) if ((1 << target) ^ t) in space]
            predicted = min(distances) if distances else None
            if allowed == remote:
                all_remote_degrees.append(predicted)
            for points in fibers.values():
                observed = actual_degree(points, allowed, target)
                if observed != predicted:
                    raise AssertionError((n, space, target, allowed, points, predicted, observed))
                checks += 1
    rank = len(space).bit_length() - 1
    bound_checked = all(d is not None for d in all_remote_degrees)
    if bound_checked:
        degree = max(all_remote_degrees)
        if rank * (degree + 1) < n:
            raise AssertionError("Rate-degree bound failed")
    return {"fiber_target_allowed_checks": checks, "rate_degree_bound_checked": bound_checked}


def main() -> None:
    cases = []
    for n in range(1, 5):
        spaces = row_spaces(n)
        counts = [check_space(n, w) for w in spaces]
        cases.append({
            "n": n,
            "row_spaces": len(spaces),
            "fiber_target_allowed_checks": sum(c["fiber_target_allowed_checks"] for c in counts),
            "recoverable_row_spaces_with_rate_degree_bound": sum(c["rate_degree_bound_checked"] for c in counts),
        })
    # Two independent three-bit parity blocks: rank=2, degree=2, n=6.
    tight = check_space(6, (0, 7, 56, 63), full=False)
    script_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    report = {
        "checked_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(),
        "status": "passed",
        "script_sha256": script_hash,
        "arithmetic": "Exact rational evaluation-column elimination, literal Boolean inputs",
        "scope": "Finite audit only; does not prove the all-length theorem or P vs NP",
        "cases": cases,
        "tight_two_parity_blocks_n6_rank2_degree2": tight,
    }
    output = ROOT / "research/q2/finite-audit.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
