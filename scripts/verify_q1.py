#!/usr/bin/env python3
"""Independently check Q1 certificates with exact integer/rational arithmetic.

Does not import the solver. Checks the supplied basis against the actual
intersection-one and complement matrices, then checks every parameter and all
optimal encoder factorizations. Uses no third-party packages.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from datetime import datetime
from fractions import Fraction
from math import comb, gcd
from pathlib import Path
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def modular_rank_and_determinant(matrix: list[list[int]], p: int = 101) -> tuple[int, int | None]:
    """Incrementally insert rows, rather than using the solver's determinant."""
    pivots = {}
    pivot_order = []
    pivot_product = 1
    for original in matrix:
        row = [x % p for x in original]
        for col in range(len(row)):
            if not row[col]:
                continue
            if col in pivots:
                pivot = pivots[col]
                factor = row[col]
                row = [(a - factor * b) % p for a, b in zip(row, pivot)]
            else:
                pivot_product = pivot_product * row[col] % p
                pivot_order.append(col)
                inverse = pow(row[col], -1, p)
                pivots[col] = [(x * inverse) % p for x in row]
                break
    determinant = None
    if len(matrix) == len(matrix[0]):
        inversions = sum(a > b for i, a in enumerate(pivot_order) for b in pivot_order[i+1:])
        determinant = pivot_product * (-1)**inversions % p if len(pivots) == len(matrix) else 0
    return len(pivots), determinant


def interval_bits(cardinality: int) -> int:
    bits, capacity = 0, 1
    while capacity < cardinality:
        capacity *= 2
        bits += 1
    return bits


def matrix_entry(s: int, t: int, k: int, coefficients: list[int]) -> int:
    bk, b0, b1 = coefficients
    if s == t:
        return bk
    overlap = (s & t).bit_count()
    return b0 if overlap == 0 else b1 if overlap == 1 else 0


def verify_encoder(item: dict, positions: list[int], k: int, expected_rank: int, expected_bits: int) -> None:
    h = item["H_sparse_integer_rows"]
    a = item["A_sparse_rational_rows"]
    coeff = item["coefficients_bk_b0_b1"]
    require(len(a) == len(positions), "A has the wrong row count")
    require(len(h) == expected_rank, "H row count is not the rational rank of M")
    require(item["bits_per_coordinate"] == expected_bits, "Encoder changed Q1's per-row interval cost")
    fitting_rows = {
        tuple(matrix_entry(s, t, k, coeff) for t in positions) for s in positions
    }
    dense_h = []
    for row, interval in zip(h, item["output_intervals_inclusive"]):
        dense = [0] * len(positions)
        for column, value in row:
            require(type(column) is int and 0 <= column < len(positions), "Invalid H coordinate")
            require(type(value) is int, "Noninteger H entry")
            dense[column] += value
        expected_interval = [sum(min(0, v) for v in dense), sum(max(0, v) for v in dense)]
        require(tuple(dense) in fitting_rows, "H row is not a row of the fitting matrix M")
        require(interval == expected_interval, "Incorrect output interval")
        require(interval_bits(interval[1] - interval[0] + 1) == item["bits_per_coordinate"], "Incorrect coordinate bit cost")
        dense_h.append(dense)
    require(len(dense_h) == len(h) == len(item["output_intervals_inclusive"]), "Missing H rows/intervals")
    require(modular_rank_and_determinant(dense_h)[0] == len(h), "H rows not certified independent")
    max_num, max_den = 0, 0
    for i, a_row in enumerate(a):
        actual = [Fraction(0)] * len(positions)
        for h_index, numerator, denominator in a_row:
            require(0 <= h_index < len(h) and denominator > 0, "Invalid rational A entry")
            scalar = Fraction(numerator, denominator)
            max_num = max(max_num, abs(scalar.numerator))
            max_den = max(max_den, scalar.denominator)
            for column, value in enumerate(dense_h[h_index]):
                actual[column] += scalar * value
        expected = [matrix_entry(positions[i], t, k, coeff) for t in positions]
        require(actual == expected, "AH does not equal the actual fitting matrix")
        for j, value in enumerate(expected):
            require(not value or i == j or (positions[i] & positions[j]).bit_count() <= 1, "Forbidden side-information support")
    require(max_num == item["maximum_decoder_numerator_absolute_value"], "Decoder numerator bound mismatch")
    require(max_den == item["maximum_decoder_denominator"], "Decoder denominator bound mismatch")
    require(item["total_bits"] == len(h) * item["bits_per_coordinate"] == expected_rank * expected_bits, "Encoder total cost mismatch")


def verify_case(case: dict) -> dict:
    k = case["k"]
    require(k in (4, 5), "Q1 only permits k=4 or 5")
    positions = [sum(1 << x for x in s) for s in itertools.combinations(range(2 * k), k)]
    require(positions == case["positions_bitmasks_in_lex_subset_order"], "Position enumeration mismatch")
    size = len(positions)
    columns = case["integer_basis_columns"]
    require(len(columns) == size, "Basis is not square")
    basis = []
    for s in positions:
        values = []
        for descriptor in columns:
            value = 1
            require(len(descriptor["pairs"]) == descriptor["degree"], "Basis degree mismatch")
            for a, b in descriptor["pairs"]:
                require(0 <= a < 2 * k and 0 <= b < 2 * k, "Invalid pair index")
                value *= int(bool(s & (1 << a))) - int(bool(s & (1 << b)))
            values.append(value)
        basis.append(values)
    basis_rank, basis_det = modular_rank_and_determinant(basis)
    require(basis_rank == size, "Basis not invertible modulo 101")
    require(case["basis_determinant_prime"] == 101 and basis_det == case["basis_determinant_mod_prime"] != 0, "Incorrect basis determinant")
    index = {s: i for i, s in enumerate(positions)}
    universe = (1 << (2 * k)) - 1
    for i, s in enumerate(positions):
        neighbors = [t for t, mask in enumerate(positions) if (s & mask).bit_count() == 1]
        complement_row = basis[index[s ^ universe]]
        for col, descriptor in enumerate(columns):
            degree = descriptor["degree"]
            sign = (-1) ** degree
            theta = (k - degree) ** 2 - degree
            require(complement_row[col] == sign * basis[i][col], "Complement eigenvector equation failed")
            require(sum(basis[t][col] for t in neighbors) == sign * theta * basis[i][col], "Intersection-one eigenvector equation failed")
    sectors = case["sectors"]
    require(len(sectors) == k + 1, "Missing sector")
    for j, sector in enumerate(sectors):
        multiplicity = sum(c["degree"] == j for c in columns)
        require(sector == {"degree": j, "multiplicity": multiplicity, "johnson_eigenvalue": (k-j)**2-j, "complement_eigenvalue": (-1)**j}, "Sector metadata mismatch")
        require(multiplicity == comb(2*k,j)-(comb(2*k,j-1) if j else 0), "Unexpected sector dimension")
    expected_parameters = {
        (bk, b0, b1) for bk in range(1, 5) for b0 in range(-4, 5) for b1 in range(-4, 5)
        if gcd(gcd(bk, abs(b0)), abs(b1)) == 1
    }
    actual_parameters = [tuple(c["coefficients_bk_b0_b1"]) for c in case["candidates"]]
    require(len(actual_parameters) == len(set(actual_parameters)), "Duplicate parameter")
    require(set(actual_parameters) == expected_parameters, "Parameter enumeration is incomplete")
    require(case["parameter_count_before_gcd_filter"] == 324, "Wrong unfiltered domain size")
    require(case["parameter_count_after_gcd_filter"] == len(expected_parameters), "Wrong filtered domain size")
    for candidate in case["candidates"]:
        bk, b0, b1 = candidate["coefficients_bk_b0_b1"]
        values = [bk + (-1)**j*(b0+b1*((k-j)**2-j)) for j in range(k+1)]
        rank = sum(sectors[j]["multiplicity"] for j, value in enumerate(values) if value != 0)
        width = 1 + bk + abs(b0) + k*k*abs(b1)
        bits = interval_bits(width)
        require(candidate["eigenvalues_by_degree"] == values, "Candidate eigenvalue mismatch")
        require(candidate["rank_Q"] == rank, "Candidate rational rank mismatch")
        require(candidate["output_interval_cardinality_bound"] == width, "Interval bound mismatch")
        require(candidate["bits_per_coordinate"] == bits and candidate["total_bits"] == rank*bits, "Candidate bit-cost mismatch")
    minimum = min(c["total_bits"] for c in case["candidates"])
    minimizers = [c["coefficients_bk_b0_b1"] for c in case["candidates"] if c["total_bits"] == minimum]
    require(case["minimum_total_bits"] == minimum, "Minimum mismatch")
    require(case["minimizing_coefficients_bk_b0_b1"] == minimizers, "Minimizer list mismatch")
    require(case["minimum_with_b1_nonzero"] == min(c["total_bits"] for c in case["candidates"] if c["coefficients_bk_b0_b1"][2]), "Nonzero-b1 minimum mismatch")
    require([e["coefficients_bk_b0_b1"] for e in case["optimal_encoders"]] == minimizers, "Missing optimal encoder")
    for item in case["optimal_encoders"]:
        candidate = next(c for c in case["candidates"] if c["coefficients_bk_b0_b1"] == item["coefficients_bk_b0_b1"])
        verify_encoder(item, positions, k, candidate["rank_Q"], candidate["bits_per_coordinate"])
    # Independent principal-submatrix bound: all k-sets containing {0,1}.
    intersecting_family = [s for s in positions if s & 3 == 3]
    require(len(intersecting_family) == comb(2*k-2,k-2), "Principal family size mismatch")
    require(all((s&t).bit_count() >= 2 for s in intersecting_family for t in intersecting_family), "Principal family is not 2-intersecting")
    lower = len(intersecting_family) * interval_bits(k*k+2)
    require(lower > size, "Analytic lower bound does not exclude an improvement")
    return {"k": k, "positions": size, "basis_rank_mod101": size, "eigenvector_equations_checked": 2*size*size,
            "parameter_count": len(expected_parameters), "minimum_bits": minimum, "minimizers": minimizers,
            "optimal_encoders_verified": len(minimizers), "nonzero_b1_principal_minor_bit_lower_bound": lower,
            "minimum_bits_with_b1_nonzero": case["minimum_with_b1_nonzero"]}


def verify(certificate: dict) -> list[dict]:
    require(certificate["schema_version"] == 1, "Unknown certificate schema")
    require(certificate["coefficient_order"] == ["bk", "b0", "b1"], "Coefficient-order metadata mismatch")
    require(certificate["general_P_vs_NP_claim"] is False, "Out-of-scope general claim")
    require([case["k"] for case in certificate["cases"]] == [4, 5], "Missing or repeated Q1 case")
    return [verify_case(case) for case in certificate["cases"]]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--certificate", type=Path, default=ROOT / "research/q1/certificate.json")
    parser.add_argument("--output", type=Path, default=ROOT / "research/q1/verification.json")
    args = parser.parse_args()
    raw = args.certificate.read_bytes()
    cases = verify(json.loads(raw))
    result = {"checked_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(), "status": "passed",
              "certificate_sha256": hashlib.sha256(raw).hexdigest(), "arithmetic": "integers, rational Fractions and F_101",
              "solver_imported": False, "general_P_vs_NP_proof": False, "cases": cases}
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for case in cases:
        print(f"VERIFIED k={case['k']}: all {case['parameter_count']} parameters; minimum {case['minimum_bits']} bits; all optimal AH=M factorizations")


if __name__ == "__main__":
    main()
