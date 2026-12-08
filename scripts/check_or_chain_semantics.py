#!/usr/bin/env python3
"""Independent finite check of the one-block OR-chain encoding.

Checks the full 11-variable truth table, exact source projection, unique
auxiliary extension, total prefix decoder, minimum deletion-2-CNF backdoor,
and majority closure of every cofactor for every minimum-size backdoor.
This is a small-instance semantic check, not evidence for the general proof.
"""

from __future__ import annotations

from itertools import combinations, product


N_SOURCE = 3


def lit_value(literal: tuple[int, bool], assignment: tuple[int, ...]) -> bool:
    variable, positive = literal
    return bool(assignment[variable]) == positive


def negate(literal: tuple[int, bool]) -> tuple[int, bool]:
    variable, positive = literal
    return variable, not positive


def clause_value(clause: tuple[tuple[int, bool], ...], assignment: tuple[int, ...]) -> bool:
    return any(lit_value(literal, assignment) for literal in clause)


def formula_value(
    clauses: tuple[tuple[tuple[int, bool], ...], ...], assignment: tuple[int, ...]
) -> bool:
    return all(clause_value(clause, assignment) for clause in clauses)


def source_formula() -> tuple[tuple[tuple[int, bool], ...], ...]:
    # (a or b or not c) & (a or not b or c) &
    # (not a or b or c) & (not a or not b or not c)
    return (
        ((0, True), (1, True), (2, False)),
        ((0, True), (1, False), (2, True)),
        ((0, False), (1, True), (2, True)),
        ((0, False), (1, False), (2, False)),
    )


def encode_or_gate(
    left: tuple[int, bool], right: tuple[int, bool], output: int
) -> tuple[tuple[tuple[int, bool], ...], ...]:
    z = (output, True)
    return (
        (negate(left), z),
        (negate(right), z),
        (left, right, negate(z)),
    )


def encode_or_chain(
    source: tuple[tuple[tuple[int, bool], ...], ...]
) -> tuple[tuple[tuple[int, bool], ...], ...]:
    clauses: list[tuple[tuple[int, bool], ...]] = []
    next_variable = N_SOURCE
    for source_clause in source:
        assert len(source_clause) == 3
        z2, z3 = next_variable, next_variable + 1
        next_variable += 2
        clauses.extend(encode_or_gate(source_clause[0], source_clause[1], z2))
        clauses.extend(encode_or_gate((z2, True), source_clause[2], z3))
        clauses.append(((z3, True),))
    assert next_variable == 11
    return tuple(clauses)


def majority(rows: tuple[tuple[int, ...], ...]) -> tuple[int, ...]:
    assert len(rows) == 3
    return tuple(sum(row[i] for row in rows) >= 2 for i in range(len(rows)))


def is_majority_closed(rows: set[tuple[int, ...]]) -> bool:
    return all(majority(triple) in rows for triple in combinations(rows, 3))


def deletion_is_backdoor(
    clauses: tuple[tuple[tuple[int, bool], ...], ...],
    deleted: frozenset[int],
) -> bool:
    return all(
        len({variable for variable, _ in clause} - deleted) <= 2
        for clause in clauses
    )


def main() -> None:
    source = source_formula()
    target = encode_or_chain(source)
    n_target = 11
    all_target_rows = list(product((0, 1), repeat=n_target))
    source_models = {
        row
        for row in product((0, 1), repeat=N_SOURCE)
        if formula_value(source, row)
    }
    assert source_models == {
        (0, 0, 0),
        (0, 1, 1),
        (1, 0, 1),
        (1, 1, 0),
    }

    target_models = [row for row in all_target_rows if formula_value(target, row)]
    projected_models: dict[tuple[int, ...], list[tuple[int, ...]]] = {}
    for row in target_models:
        projected_models.setdefault(row[:N_SOURCE], []).append(row)
    assert set(projected_models) == source_models
    assert all(len(fiber) == 1 for fiber in projected_models.values())
    assert len(target_models) == len(source_models) == 4

    # Independently check the memo's total decoder: it is defined on every
    # target bit string and recovers a source model on every target model.
    decoded = {row: row[:N_SOURCE] for row in all_target_rows}
    assert len(decoded) == 2**n_target
    assert all(decoded[row] in source_models for row in target_models)

    backdoors_by_size: dict[int, list[frozenset[int]]] = {}
    for size in range(n_target + 1):
        candidates = [
            frozenset(choice)
            for choice in combinations(range(n_target), size)
            if deletion_is_backdoor(target, frozenset(choice))
        ]
        if candidates:
            backdoors_by_size[size] = candidates
            break
    assert min(backdoors_by_size) == 2
    minimum_backdoors = backdoors_by_size[2]
    assert len(minimum_backdoors) > 0

    cofactor_count = 0
    branch_images: dict[frozenset[int], set[tuple[int, ...]]] = {}
    for backdoor in minimum_backdoors:
        free = tuple(i for i in range(n_target) if i not in backdoor)
        branch_union: set[tuple[int, ...]] = set()
        for fixed_values in product((0, 1), repeat=len(backdoor)):
            fixed = dict(zip(sorted(backdoor), fixed_values, strict=True))
            rows: set[tuple[int, ...]] = set()
            for free_values in product((0, 1), repeat=len(free)):
                assignment_list = [0] * n_target
                for variable, value in fixed.items():
                    assignment_list[variable] = value
                for variable, value in zip(free, free_values, strict=True):
                    assignment_list[variable] = value
                assignment = tuple(assignment_list)
                if formula_value(target, assignment):
                    rows.add(assignment)
            cofactor_count += 1
            assert is_majority_closed(rows)
            image = {row[:N_SOURCE] for row in rows}
            assert image <= source_models
            assert is_majority_closed(image)
            assert len(image) <= 2
            branch_union |= image
        assert branch_union == source_models
        branch_images[backdoor] = branch_union

    # Exhibit failure for all smaller deletion sets and exact success at size 2.
    assert all(not deletion_is_backdoor(target, frozenset()) for _ in (0,))
    assert all(
        not deletion_is_backdoor(target, frozenset(choice))
        for choice in combinations(range(n_target), 1)
    )
    assert cofactor_count == len(minimum_backdoors) * 4
    print(
        {
            "status": "PASS",
            "source_assignments_checked": 2**N_SOURCE,
            "target_assignments_checked": 2**n_target,
            "source_models": len(source_models),
            "target_models": len(target_models),
            "unique_auxiliary_extension": True,
            "decoder_total_inputs_checked": len(decoded),
            "minimum_deletion_2cnf_backdoor": 2,
            "minimum_backdoors_checked": len(minimum_backdoors),
            "2cnf_cofactors_checked": cofactor_count,
            "each_branch_image_majority_closed_and_size_at_most_2": True,
            "scope": "q=1 only; finite semantics, not the all-q proof",
        }
    )


if __name__ == "__main__":
    main()
