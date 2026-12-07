#!/usr/bin/env python3
"""Finite exact majority-CNF lift checks; writes only the named JSON report.

Standard library only; no project checker imports or source downloads.
Run: python3 -B scripts/check_affine_hull_lift.py
"""

from collections import Counter
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from itertools import combinations, product
from math import comb
from pathlib import Path
import json
import sys
from time import perf_counter


REPORT = Path(__file__).resolve().parent.parent / "research/candidate-screening/affine-hull-lift-check.json"


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def lift(phi, n, r):
    """Raw distributive CNF, without subsumption or duplicate elimination.

    The empty product emits one empty clause; an empty input CNF emits none.
    Variable IDs are one-based, block i has IDs i*(2*r+1)+1 through (i+1)*(2*r+1).
    """
    check(r >= 1 and n >= 0, "Invalid lift dimensions")
    size = 2 * r + 1
    result = []
    for clause in phi:
        check(len(clause) <= 3 and all(1 <= abs(lit) <= n for lit in clause), "Invalid source clause")
        pools = []
        for literal in clause:
            first = (abs(literal) - 1) * size + 1
            pools.append(tuple(tuple(v if literal > 0 else -v for v in subset)
                               for subset in combinations(range(first, first + size), r + 1)))
        result.extend(tuple(lit for part in choice for lit in part) for choice in product(*pools))
    return tuple(result)


def evaluate(phi, assignment):
    return all(any(bool((assignment >> (abs(lit) - 1)) & 1) == (lit > 0) for lit in clause)
               for clause in phi)


def compile_masks(phi):
    return tuple((sum(1 << (v - 1) for v in set(c) if v > 0),
                  sum(1 << (-v - 1) for v in set(c) if v < 0)) for c in phi)


def evaluate_masks(masks, assignment):
    return all((assignment & positive) or (~assignment & negative) for positive, negative in masks)


def decode_majorities(assignment, n, r):
    size = 2 * r + 1
    block_mask = (1 << size) - 1
    return sum(int(((assignment >> (i * size)) & block_mask).bit_count() > r) << i for i in range(n))


def affine_rank(points):
    """Exact GF(2) elimination of differences from one point; None = EMPTY."""
    if not points:
        return None
    basis = {}
    for point in points[1:]:
        vector = point ^ points[0]
        while vector:
            pivot = vector.bit_length() - 1
            if pivot in basis:
                vector ^= basis[pivot]
            else:
                basis[pivot] = vector
                break
    return len(basis)


def center_unit_points(size, free_positions, fixed_value, bit):
    center = fixed_value | (sum(1 << p for p in free_positions) if bit else 0)
    return [center] + [center ^ (1 << p) for p in free_positions]


def check_formula(phi, n, r):
    output = lift(phi, n, r)
    masks = compile_masks(output)
    dimension = (2 * r + 1) * n
    originals = [a for a in range(1 << n) if evaluate(phi, a)]
    models = []
    truth = bytearray()
    for assignment in range(1 << dimension):
        expected = evaluate(phi, decode_majorities(assignment, n, r))
        actual = evaluate_masks(masks, assignment)
        check(actual == expected, f"Substitution/CNF mismatch: {n=}, {r=}, {phi=}, {assignment=}")
        truth.append(actual)
        if actual:
            models.append(assignment)
    rank = affine_rank(models)
    check(bool(originals) == bool(models), "SAT equivalence failed")
    check(rank == (dimension if originals else None), "Nonempty solution set is not full affine rank")
    check(len(models) == len(originals) * (1 << (2 * r * n)), "Balanced-fiber model count failed")
    width_hist = sorted(Counter(map(len, output)).items())
    terms = comb(2 * r + 1, r + 1)
    check(len(output) == sum(terms ** len(c) for c in phi), "Raw distributive clause count failed")
    check(len(output) <= len(phi) * terms ** 3, "Clause count bound failed")
    check(all(len(c) <= 3 * (r + 1) for c in output), "Lifted width bound failed")
    model_set = set(models)
    for original in originals:
        center = sum(((1 << (2 * r + 1)) - 1) << (i * (2 * r + 1))
                     for i in range(n) if (original >> i) & 1)
        points = [center] + [center ^ (1 << j) for j in range(dimension)]
        check(all(p in model_set for p in points), "Global center/unit certificate not satisfying")
        check(affine_rank(points) == dimension, "Global center/unit certificate lost rank")
    return {"n": n, "r": r, "original_clauses": len(phi), "lifted_variables": dimension,
            "lifted_clauses": len(output), "lifted_width_histogram": width_hist,
            "literal_occurrences": sum(map(len, output)), "source_models": len(originals),
            "lifted_models": len(models), "affine_rank": rank,
            "truth_table_comparisons": 1 << dimension, "original_assignments": 1 << n,
            "center_unit_certificates": len(originals),
            "center_unit_point_checks": len(originals) * (dimension + 1),
            "lifted_CNF_sha256": digest(output), "truth_table_sha256": sha256(truth).hexdigest()}


def check_formula_families():
    canonical = []
    for n in range(3):
        universe = tuple(sorted(tuple(sign * (i + 1) for i, sign in enumerate(signs) if sign)
                                for signs in product((0, 1, -1), repeat=n)))
        check(len(universe) == 3 ** n, "Wrong canonical clause universe")
        records = []
        ranks = Counter()
        for mask in range(1 << len(universe)):
            phi = tuple(c for j, c in enumerate(universe) if (mask >> j) & 1)
            row = check_formula(phi, n, 1)
            ranks["EMPTY" if row["affine_rank"] is None else str(row["affine_rank"])] += 1
            records.append([mask, row])
        canonical.append({"n": n, "clause_universe_including_empty": universe,
                          "canonical_CNF_count": len(records), "SAT_count": sum(bool(x[1]["source_models"]) for x in records),
                          "CNFs_containing_empty_clause": 1 << (len(universe) - 1),
                          "CNF_count_by_source_clause_count": sorted(Counter(x[1]["original_clauses"] for x in records).items()),
                          "affine_rank_histogram": dict(sorted(ranks.items())),
                          "truth_table_comparisons": sum(x[1]["truth_table_comparisons"] for x in records),
                          "original_assignments": sum(x[1]["original_assignments"] for x in records),
                          "center_unit_certificates": sum(x[1]["center_unit_certificates"] for x in records),
                          "center_unit_point_checks": sum(x[1]["center_unit_point_checks"] for x in records),
                          "max_lifted_clauses": max(x[1]["lifted_clauses"] for x in records),
                          "max_lifted_width": max((width for _, x in records for width, _ in x["lifted_width_histogram"]), default=0),
                          "all_case_records_sha256": digest(records)})
    examples = [("positive_unit", 1, ((1,),)), ("negative_unit", 1, ((-1,),)),
                ("contradictory_units", 1, ((1,), (-1,))),
                ("mixed_binary", 2, ((1, -2),)),
                ("three_binary_SAT", 2, ((1, 2), (-1, 2), (1, -2))),
                ("four_binary_UNSAT", 2, ((1, 2), (1, -2), (-1, 2), (-1, -2))),
                ("signed_ternary", 3, ((1, -2, 3),))]
    r2 = [{"name": name, "source_CNF": phi, **check_formula(phi, n, 2)} for name, n, phi in examples]
    return {"canonical_r1": canonical, "r2_examples": r2,
            "canonical_convention": "Syntactic subsets of every non-tautological duplicate-free clause of width <=3, including []; empty conjunction included; explicitly declared unused variables retained",
            "canonical_CNF_count": sum(x["canonical_CNF_count"] for x in canonical),
            "truth_table_comparisons": sum(x["truth_table_comparisons"] for x in canonical + r2),
            "r2_truth_table_comparisons": sum(x["truth_table_comparisons"] for x in r2)}


def check_block_restrictions():
    rows = []
    for r in range(1, 5):
        size = 2 * r + 1
        table = [int(a.bit_count() > r) for a in range(1 << size)]
        positive = compile_masks(lift(((1,),), 1, r))
        negative = compile_masks(lift(((-1,),), 1, r))
        for assignment, bit in enumerate(table):
            check(evaluate_masks(positive, assignment) == bool(bit), "Positive majority CNF failed")
            check(evaluate_masks(negative, assignment) == (not bit), "Negative majority CNF failed")
        records, by_fixed_count, examples, sharp = [], [], [], []
        point_checks = assignment_checks = 0
        for count in range(r):
            entries = []
            for positions in combinations(range(size), count):
                fixed_mask = sum(1 << p for p in positions)
                free = [p for p in range(size) if p not in positions]
                for values in range(1 << count):
                    fixed_value = sum(((values >> j) & 1) << p for j, p in enumerate(positions))
                    fibers = [[], []]
                    for assignment in range(1 << len(free)):
                        point = fixed_value | sum(((assignment >> j) & 1) << p for j, p in enumerate(free))
                        fibers[table[point]].append(point)
                        assignment_checks += 1
                    ranks = [affine_rank(fiber) for fiber in fibers]
                    check(ranks == [len(free)] * 2, "Restricted majority fiber is empty or rank-deficient")
                    centers = []
                    for bit in (0, 1):
                        points = center_unit_points(size, free, fixed_value, bit)
                        check(all(p & fixed_mask == fixed_value and table[p] == bit for p in points),
                              "Restricted center/unit certificate failed")
                        check(affine_rank(points) == len(free), "Restricted certificate rank failed")
                        point_checks += len(points)
                        centers.append(points[0])
                        if count == r - 1 and positions == tuple(range(count)) and values == ((1 << count) - 1 if bit == 0 else 0):
                            examples.append({"fiber_bit": bit, "fixed_positions_zero_based": positions,
                                             "fixed_value_mask": fixed_value, "free_positions_zero_based": free,
                                             "center_and_single_free_bit_flip_masks": points,
                                             "fiber_model_count": len(fibers[bit]), "affine_rank": ranks[bit]})
                    entry = [fixed_mask, fixed_value, list(map(len, fibers)), ranks, centers]
                    entries.append(entry)
                    records.append(entry)
            check(len(entries) == comb(size, count) * (1 << count), "Restriction coverage count failed")
            by_fixed_count.append({"fixed_coordinates": count, "restrictions": len(entries),
                                   "free_dimension_each_fiber": size - count,
                                   "fiber_model_count_min_max": [[min(e[2][b] for e in entries), max(e[2][b] for e in entries)] for b in (0, 1)]})
        fixed_mask = (1 << r) - 1
        free = list(range(r, size))
        for bit in (0, 1):
            fixed_value = fixed_mask if bit == 0 else 0
            models = [fixed_value | (a << r) for a in range(1 << (r + 1))
                      if table[fixed_value | (a << r)] == bit]
            expected = fixed_value | (sum(1 << p for p in free) if bit else 0)
            check(models == [expected] and affine_rank(models) == 0, "Sharp boundary is not a singleton")
            check(all(table[expected ^ (1 << p)] != bit for p in free), "Boundary flip unexpectedly stays in fiber")
            sharp.append({"source_unit_literal": 1 if bit else -1, "fixed_coordinates": r,
                          "fixed_value_mask": fixed_value, "free_positions_zero_based": free,
                          "satisfying_assignment_masks": models, "remaining_affine_rank": 0,
                          "remaining_dimension": r + 1, "every_free_unit_flip_fails": True})
        rows.append({"r": r, "block_size": size, "clauses_per_signed_majority": len(positive),
                     "signed_block_truth_table_comparisons": 2 * (1 << size),
                     "restriction_count": len(records), "two_fiber_rank_checks": 2 * len(records),
                     "restricted_assignments_enumerated": assignment_checks,
                     "center_unit_point_checks": point_checks, "by_fixed_count": by_fixed_count,
                     "maximal_allowed_restriction_certificates": examples,
                     "all_restriction_records_sha256": digest(records), "sharp_boundary": sharp})
    return {"r_cases": rows, "restriction_count": sum(x["restriction_count"] for x in rows),
            "two_fiber_rank_checks": sum(x["two_fiber_rank_checks"] for x in rows),
            "restricted_assignments_enumerated": sum(x["restricted_assignments_enumerated"] for x in rows),
            "center_unit_point_checks": sum(x["center_unit_point_checks"] for x in rows),
            "rank_ambient_space": "All unassigned coordinates; fixed coordinates contribute zero to differences",
            "certificate_rule": "Keep all fixed values; fill every free coordinate with the desired fiber bit, then flip each free coordinate individually"}


def check_negative_controls():
    wrong_sign = lift(((1,),), 1, 1)
    check(evaluate(((-1,),), 0) and not evaluate_masks(compile_masks(wrong_sign), 0), "Polarity mutant undetected")
    correct = lift(((1, 2),), 2, 1)
    witness = 36
    check(len(correct) == 9 and not evaluate_masks(compile_masks(correct), witness)
          and evaluate_masks(compile_masks(correct[1:]), witness), "Dropped distributive clause undetected")
    boundary_models = [a << 1 for a in range(4) if (a << 1).bit_count() > 1]
    check(boundary_models == [6] and affine_rank(boundary_models) != 2, "Wrong r boundary undetected")
    check(affine_rank([]) is None and affine_rank([0]) == 0, "EMPTY/singleton convention broken")
    check(not evaluate_masks(compile_masks(lift(((),), 0, 1)), 0) and evaluate_masks((), 0), "Dropped empty clause undetected")
    return [
        {"mutation": "negative literal replaced by positive majority", "detected": True,
         "r": 1, "source_CNF": [[-1]], "assignment_mask": 0, "expected": True, "mutant": False},
        {"mutation": "drop first distributive clause", "detected": True, "r": 1,
         "source_CNF": [[1, 2]], "dropped_clause": correct[0], "assignment_mask": witness, "expected": False, "mutant": True},
        {"mutation": "claim full-span guarantee through r fixed coordinates", "detected": True,
         "r": 1, "source_CNF": [[1]], "fixed_coordinate_0_value": 0,
         "models": boundary_models, "actual_rank": 0, "incorrect_claimed_rank": 2},
        {"mutation": "treat empty affine hull as rank-zero singleton", "detected": True,
         "ambient_dimension": 0, "empty_rank": None, "singleton_zero_vector_rank": 0,
         "consequence_of_mutant": "Would mistake EMPTY for FULL in dimension zero"},
        {"mutation": "drop empty source clause", "detected": True, "r": 1,
         "source_CNF": [[]], "assignment_mask": 0, "expected": False, "mutant": True},
    ]


def main():
    timer = perf_counter()
    report = {"schema": "affine-hull-lift-finite-exact/v1", "status": "running",
              "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "reproduction_command": "python3 -B scripts/check_affine_hull_lift.py",
              "started_at_Asia_Shanghai": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds"),
              "scope": {"finite_only": True, "unbounded_proof_claimed": False,
                        "canonical_formulas": "r=1; n=0,1,2; every subset of all non-tautological clauses including the empty clause",
                        "other_formulas": "Seven explicitly listed r=2 examples, including a width-three clause",
                        "restrictions": "r=1..4; every single-block restriction fixing <=r-1 coordinates, with both values on every fixed set",
                        "multiblock_restrictions_exhaustively_tested": False,
                        "source_downloads": False, "old_project_scripts_imported": False},
              "conventions": {"affine_rank": "Exact GF(2) elimination of point XOR basepoint; null means EMPTY, 0 means a nonempty singleton",
                              "clause_counts": "Raw distribution, preserving empty clauses; no deduplication or subsumption",
                              "size_formulas": "N=(2r+1)n; M=binom(2r+1,r+1); C=sum_c M^width(c)<=m*M^3; width<=3(r+1)",
                              "mask_bits": "Source and lifted variable ID j uses bit j-1; restriction positions are zero-based"}}
    stage = "formula construction and truth tables"
    try:
        report["formula_checks"] = check_formula_families()
        stage = "single-block restrictions and sharp boundaries"
        report["restriction_checks"] = check_block_restrictions()
        stage = "negative controls"
        report["negative_controls"] = check_negative_controls()
        report["status"] = "passed"
        report["unexpected_errors"] = []
    except Exception as error:
        report["status"] = "failed"
        report["unexpected_errors"] = [{"stage": stage, "type": type(error).__name__, "message": str(error)}]
    report["elapsed_seconds"] = round(perf_counter() - timer, 6)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "script_sha256": report["script_sha256"],
                      "elapsed_seconds": report["elapsed_seconds"], "errors": report["unexpected_errors"]}))
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
