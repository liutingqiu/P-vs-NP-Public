#!/usr/bin/env python3
"""Generate a complete exact certificate for the fixed Q1 parameter sets.

The independent verifier does not import this module. No floating-point ranks
or external computer-algebra packages are used.
"""

from __future__ import annotations

import argparse
import itertools
import json
from math import comb, gcd, prod
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def masks(n: int, size: int) -> list[int]:
    return [sum(1 << x for x in item) for item in itertools.combinations(range(n), size)]


def determinant_mod(matrix: list[list[int]], prime: int) -> int:
    work = [[x % prime for x in row] for row in matrix]
    det = 1
    for col in range(len(work)):
        pivot = next((r for r in range(col, len(work)) if work[r][col]), None)
        if pivot is None:
            return 0
        if pivot != col:
            work[pivot], work[col] = work[col], work[pivot]
            det = -det
        value = work[col][col]
        det = det * value % prime
        inverse = pow(value, -1, prime)
        for row in range(col + 1, len(work)):
            factor = work[row][col] * inverse % prime
            for j in range(col + 1, len(work)):
                work[row][j] = (work[row][j] - factor * work[col][j]) % prime
            work[row][col] = 0
    return det % prime


def basis_columns(k: int) -> list[dict]:
    columns = []
    for degree in range(k + 1):
        for bottom in itertools.combinations(range(2 * k), degree):
            if any(b < 2 * i + 1 for i, b in enumerate(bottom)):
                continue
            used = set(bottom)
            pairs = []
            for b in bottom:
                a = next(x for x in range(b) if x not in used)
                used.add(a)
                pairs.append([a, b])
            columns.append({"degree": degree, "pairs": pairs})
    return columns


def encoder(k: int, positions: list[int], coefficients: list[int]) -> dict:
    bk, b0, b1 = coefficients
    if bk != 1 or b1 != 0 or b0 not in (-1, 0, 1):
        raise ValueError("Unexpected minimizer; implement and verify its exact factorization")
    index = {s: i for i, s in enumerate(positions)}
    universe = (1 << (2 * k)) - 1
    h_rows = []
    a_rows = [[] for _ in positions]
    intervals = []
    for i, s in enumerate(positions):
        other = index[universe ^ s]
        if b0 and i > other:
            continue
        hint_index = len(h_rows)
        row = [[i, 1]] + ([[other, b0]] if b0 else [])
        h_rows.append(row)
        a_rows[i] = [[hint_index, 1, 1]]
        if b0:
            a_rows[other] = [[hint_index, b0, 1]]
        intervals.append([-1, 1] if b0 == -1 else [0, 2 if b0 else 1])
    bits = 2 if b0 else 1
    return {
        "coefficients_bk_b0_b1": coefficients,
        "H_sparse_integer_rows": h_rows,
        "A_sparse_rational_rows": a_rows,
        "A_entry_format": "hint-index, numerator, positive-denominator",
        "output_intervals_inclusive": intervals,
        "bits_per_coordinate": bits,
        "total_bits": len(h_rows) * bits,
        "maximum_decoder_numerator_absolute_value": 1,
        "maximum_decoder_denominator": 1,
    }


def solve(k: int) -> dict:
    positions = masks(2 * k, k)
    columns = basis_columns(k)
    basis = [
        [prod(((s >> a) & 1) - ((s >> b) & 1) for a, b in c["pairs"]) for c in columns]
        for s in positions
    ]
    det = determinant_mod(basis, 101)
    if len(columns) != len(positions) or det == 0:
        raise AssertionError("The proposed integer basis is not certified invertible")
    sectors = [
        {
            "degree": j,
            "multiplicity": comb(2 * k, j) - (comb(2 * k, j - 1) if j else 0),
            "johnson_eigenvalue": (k - j) ** 2 - j,
            "complement_eigenvalue": (-1) ** j,
        }
        for j in range(k + 1)
    ]
    candidates = []
    for bk, b0, b1 in itertools.product(range(1, 5), range(-4, 5), range(-4, 5)):
        if gcd(gcd(bk, abs(b0)), abs(b1)) != 1:
            continue
        eigenvalues = [bk + (-1) ** j * (b0 + b1 * ((k - j) ** 2 - j)) for j in range(k + 1)]
        rank = sum(s["multiplicity"] for s, value in zip(sectors, eigenvalues) if value)
        span = bk + abs(b0) + k * k * abs(b1)
        bits = span.bit_length()
        candidates.append({
            "coefficients_bk_b0_b1": [bk, b0, b1],
            "eigenvalues_by_degree": eigenvalues,
            "rank_Q": rank,
            "output_interval_cardinality_bound": span + 1,
            "bits_per_coordinate": bits,
            "total_bits": rank * bits,
        })
    minimum = min(c["total_bits"] for c in candidates)
    minimizers = [c["coefficients_bk_b0_b1"] for c in candidates if c["total_bits"] == minimum]
    return {
        "k": k,
        "positions_bitmasks_in_lex_subset_order": positions,
        "integer_basis_columns": columns,
        "basis_determinant_prime": 101,
        "basis_determinant_mod_prime": det,
        "sectors": sectors,
        "parameter_count_before_gcd_filter": 324,
        "parameter_count_after_gcd_filter": len(candidates),
        "candidates": candidates,
        "minimum_total_bits": minimum,
        "minimizing_coefficients_bk_b0_b1": minimizers,
        "minimum_with_b1_nonzero": min(c["total_bits"] for c in candidates if c["coefficients_bk_b0_b1"][2]),
        "optimal_encoders": [encoder(k, positions, item) for item in minimizers],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "research/q1/certificate.json")
    args = parser.parse_args()
    certificate = {
        "schema_version": 1,
        "scope": "Q1 only: k=4,5; integer symmetric matrices; separately fixed-length encoded rows",
        "coefficient_order": ["bk", "b0", "b1"],
        "q1_candidate_search_performed": True,
        "general_P_vs_NP_claim": False,
        "cases": [solve(4), solve(5)],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(certificate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for case in certificate["cases"]:
        print(f"k={case['k']}: {case['parameter_count_after_gcd_filter']} candidates; minimum {case['minimum_total_bits']} bits; {len(case['optimal_encoders'])} minimizers")


if __name__ == "__main__":
    main()
