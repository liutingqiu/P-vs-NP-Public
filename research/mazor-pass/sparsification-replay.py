#!/usr/bin/env python3
"""Mazor--Pass, fixed 2026-11-25 Appendix A / Section 6 replay (stdlib only).

Replay from the repository root:
  python3 -B research/mazor-pass/sparsification-replay.py
General input, retaining the DIMACS declared variable count:
  python3 -B research/mazor-pass/sparsification-replay.py --dimacs path/to/input.cnf --t 5 --max-nodes 10000
Add --reference for exhaustive semantic comparison when N <= 18. Exit 2 means
INCOMPLETE, never a sparse output for the unresolved frontier. No SAT solver,
truth table, unit propagation, or conflict pruning is used inside sparsify().
The default suite distinguishes full executions from below-threshold primitives.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
import json
from math import comb
from pathlib import Path

Clause = tuple[int, ...]
CNF = tuple[Clause, ...]


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def emit(kind, **fields):
    print(json.dumps(dict(kind=kind, **fields), sort_keys=True))


def simplify(n: int, clauses) -> CNF:
    """Clauses are sets of literals; only tautology/duplicate/subsumption deletion.

    Opposing units are BOTH retained. A true unit does not shorten clauses
    containing its negation. Empty-clause containment applies at initialization;
    no branching rule ever introduces an empty clause.
    """
    if type(n) is not int or n < 0:
        raise ValueError("N must be an explicitly declared nonnegative integer")
    pool = set()
    for raw in clauses:
        c = set(raw)
        if any(type(x) is not int or x == 0 or abs(x) > n for x in c):
            raise ValueError("literal outside declared 1..N")
        if len(c) > 3:
            raise ValueError("expected width at most 3 after literal deduplication")
        if not any(-x in c for x in c):
            pool.add(tuple(sorted(c)))
    kept = set()
    for c in sorted(pool, key=lambda c: (len(c), c)):
        if not any(s in kept for k in range(len(c)) for s in combinations(c, k)):
            kept.add(c)
    return tuple(sorted(kept, key=lambda c: (len(c), c)))


@dataclass(frozen=True)
class Rule:
    number: int
    core: Clause
    selected: CNF


def select_rule(f: CNF, t: int) -> Rule | None:
    """First applicable rule, then lexicographically least core; take ALL petals.

    The size stopping test belongs to sparsify(), not this local primitive.
    """
    binary = defaultdict(list)
    for c in f:
        if len(c) == 2:
            for a in c:
                binary[(a,)].append(c)
    for core in sorted(binary):
        if len(binary[core]) > t:
            return Rule(1, core, tuple(binary[core]))
    pairs = defaultdict(list)
    for c in f:
        if len(c) == 3:
            for ab in combinations(c, 2):
                pairs[ab].append(c)
    for core in sorted(pairs):
        if len(pairs[core]) > t:
            return Rule(2, core, tuple(pairs[core]))
    ternary = defaultdict(list)
    for c in f:
        if len(c) == 3:
            for a in c:
                ternary[(a,)].append(c)
    for core in sorted(ternary):
        if len(ternary[core]) > t * t:
            return Rule(3, core, tuple(ternary[core]))
    return None


def audit_priority(f: CNF, rule: Rule, t: int):
    """Separate scan checks priority and the complete selected group."""
    b = Counter(x for c in f if len(c) == 2 for x in c)
    p = Counter(ab for c in f if len(c) == 3 for ab in combinations(c, 2))
    q = Counter(x for c in f if len(c) == 3 for x in c)
    expected = 1 if max(b.values(), default=0) > t else (
        2 if max(p.values(), default=0) > t else (
            3 if max(q.values(), default=0) > t * t else None))
    require(expected == rule.number, "priority violation")
    width = 2 if rule.number == 1 else 3
    group = tuple(c for c in f if len(c) == width and set(rule.core) <= set(c))
    require(group == rule.selected, "selection is not the full matching group")
    require(len(group) > (t * t if rule.number == 3 else t), "branch threshold")


@dataclass(frozen=True)
class State:
    f: CNF
    path: str = ""
    new_units: frozenset[Clause] = frozenset()
    new_binary: frozenset[Clause] = frozenset()
    marked: frozenset[Clause] = frozenset()


def state_audit(n: int, s: State, t: int):
    f = set(s.f)
    require(s.new_units <= f, "introduced unit disappeared")
    require(s.marked == s.new_binary & f, "marked lifecycle mismatch")
    degree = Counter(x for c in s.marked for x in c)
    require(max(degree.values(), default=0) <= 2 * t, "marked literal degree")
    require(len(s.new_units) <= 2 * n, "unit path budget")
    require(len(s.new_binary) <= 6 * t * n, "binary path budget")
    require(len(s.new_binary - s.marked) <= 4 * t * n, "deleted mark budget")
    require(len(s.marked) <= 2 * t * n, "surviving mark budget")
    require(len(s.path) <= 7 * t * n, "path length budget")
    require(s.path.count("1") <= 8 * n // t, "second-child budget")


def brief(s: State):
    return dict(path=s.path or "root", m=len(s.f), depth=len(s.path),
                seconds=s.path.count("1"), units_introduced=len(s.new_units),
                binary_introduced=len(s.new_binary), marked_alive=len(s.marked),
                marked_lost=len(s.new_binary - s.marked),
                max_mark_degree=max(Counter(x for c in s.marked for x in c).values(), default=0))


def split(n: int, parent: State, rule: Rule, t: int):
    audit_priority(parent.f, rule, t)
    rest = set(parent.f) - set(rule.selected)
    petals = tuple(tuple(x for x in c if x not in rule.core) for c in rule.selected)
    children, records = [], []
    for side, additions in enumerate(((rule.core,), petals)):
        require(len(set(additions)) == len(additions), "duplicate new clause")
        require(all(c and c not in parent.f for c in additions), "not genuinely new")
        f = simplify(n, rest | set(additions))
        require(set(additions) <= set(f), "new clause did not survive simplification")
        units = frozenset(c for c in additions if len(c) == 1)
        binary = frozenset(c for c in additions if len(c) == 2)
        require(not units & parent.new_units, "unit reintroduced")
        require(not binary & parent.new_binary, "binary reintroduced")
        lost = parent.marked - set(f)
        charges = Counter()
        for c in sorted(lost):
            responsible = sorted(u for u in units if set(u) <= set(c))
            require(responsible, "marked binary removed without a new contained unit")
            charges[responsible[0]] += 1
        require(max(charges.values(), default=0) <= 2 * t, "per-unit mark charge")
        require({c for c in parent.f if len(c) == 1} <= set(f), "old unit removed")
        child = State(f, parent.path + str(side), parent.new_units | units,
                      parent.new_binary | binary, frozenset((parent.marked - lost) | binary))
        state_audit(n, child, t)
        if side == 1:
            require(len(units) > t if rule.number <= 2 else len(binary) > t * t,
                    "second-child progress")
        children.append(child)
        records.append(dict(**brief(child), added_units=sorted(units),
                            added_binary=sorted(binary), lost_marks=sorted(lost),
                            charges=[(u, k) for u, k in sorted(charges.items())]))
    return tuple(children), dict(parent=parent.path or "root", m=len(parent.f),
                                rule=rule.number, core=rule.core, r=len(rule.selected),
                                priority="PASS", children=records)


@dataclass
class Run:
    n: int
    t: int
    root: CNF
    leaves: list[State]
    frontier: list[State]
    events: list[dict]
    visited: int

    @property
    def complete(self):
        return not self.frontier


def sparsify(n: int, clauses, t=5, max_nodes=10000) -> Run:
    """Faithful DFS execution. Leaves are certified ONLY by m <= 4*t*t*N.

    Tree occurrences are retained even if formulas coincide: this can only
    overcount the paper's set S, and keeps the path/lifecycle audit explicit.
    An N=0 root also consumes one node: false has the empty disjunction,
    true one empty CNF.
    """
    if type(t) is not int or t < 5:
        raise ValueError("t must be an integer >= 5")
    if type(max_nodes) is not int or max_nodes < 0:
        raise ValueError("max_nodes must be a nonnegative integer")
    root = simplify(n, clauses)
    todo, leaves, events, visited = [State(root)], [], [], 0
    while todo and visited < max_nodes:
        s = todo.pop()
        visited += 1
        state_audit(n, s, t)
        if n == 0 and s.f:
            continue  # The only clause is empty, so the disjunction has no leaves.
        if len(s.f) <= 4 * t * t * n:
            leaves.append(s)
            continue
        rule = select_rule(s.f, t)
        require(rule is not None, "dense simple CNF without a rule")
        children, event = split(n, s, rule, t)
        events.append(event)
        todo.extend(reversed(children))
    return Run(n, t, root, leaves, todo, events, visited)


def report_run(name: str, run: Run, trace=True, formulas=False):
    recorded = [r for event in run.events for r in event["children"]]
    emit("run", name=name, N=run.n, t=run.t, input_m=len(run.root),
         threshold=4 * run.t * run.t * run.n, status="PASS" if run.complete else "INCOMPLETE",
         visited_nodes=run.visited, branches=len(run.events), sparse_leaves=len(run.leaves),
         unresolved=len(run.frontier), rules=dict(sorted(Counter(e["rule"] for e in run.events).items())),
         leaf_m_range=[min((len(s.f) for s in run.leaves), default=0),
                       max((len(s.f) for s in run.leaves), default=0)],
         recorded_maxima={key: max((r[key] for r in recorded), default=0) for key in
                          ("depth", "seconds", "units_introduced", "binary_introduced",
                           "marked_alive", "marked_lost", "max_mark_degree")})
    if trace:
        for e in run.events:
            emit("branch", **e)
        for s in run.leaves:
            emit("leaf", **brief(s))
    if run.frontier:
        emit("unresolved_frontier_NOT_output_leaves", states=[brief(s) for s in run.frontier])
    if formulas:
        for i, s in enumerate(run.leaves):
            emit("sparse_formula" if run.complete else "partial_component_NOT_complete_cover",
                 index=i, N=run.n, path=s.path or "root", clauses=s.f)


# Independent semantic oracle below. Neither sparsify nor split calls it.
@lru_cache(maxsize=None)
def literal_tables(n: int):
    if n > 18:
        raise ValueError("exhaustive reference restricted to N <= 18")
    full = (1 << (1 << n)) - 1
    masks = {}
    # Bit x is the direct truth value at binary assignment x, x_1 the LSB.
    for v in range(1, n + 1):
        data = bytearray(((1 << n) + 7) // 8)
        for x in range(1 << n):
            if (x >> (v - 1)) & 1:
                data[x // 8] |= 1 << (x % 8)
        masks[v] = int.from_bytes(data, "little")
        masks[-v] = full ^ masks[v]
    return full, masks


def truth(n: int, clauses):
    full, masks = literal_tables(n)
    value = full
    for c in clauses:
        row = 0
        for x in c:
            row |= masks[x]
        value &= row
    return value


def semantic_run(run: Run):
    require(run.complete, "cannot certify output OR of an incomplete run")
    root = truth(run.n, run.root)
    values = [truth(run.n, s.f) for s in run.leaves]
    union = 0
    for value in values:
        union |= value
    require(root == union, "full-input OR equivalence failed")
    overlaps = [(i, j, (a & values[j]).bit_count()) for i, a in enumerate(values)
                for j in range(i) if a & values[j]]
    return dict(assignments=1 << run.n, original_count=root.bit_count(), OR_count=union.bit_count(),
                leaf_counts=[v.bit_count() for v in values],
                diagnostic_sum_NOT_a_counting_algorithm=sum(v.bit_count() for v in values),
                overlapping_pairs=len(overlaps), first_overlap=overlaps[0] if overlaps else None)


@dataclass
class Reduction:
    n: int
    f: CNF
    copies: dict[int, list[int]]
    isolated: int
    source: CNF


def bounded_occurrence(n: int, clauses) -> Reduction:
    source = simplify(n, clauses)
    copies, encoded = defaultdict(list), []
    next_var = 0
    for c in source:
        row = []
        for x in c:
            next_var += 1
            copies[abs(x)].append(next_var)
            row.append(next_var if x > 0 else -next_var)
        encoded.append(tuple(sorted(row)))
    for ids in copies.values():
        if len(ids) >= 2:
            encoded.extend(tuple(sorted((-a, b))) for a, b in zip(ids, ids[1:] + ids[:1]))
    # Do not simplify away source occurrences or ring clauses here.
    return Reduction(next_var, tuple(encoded), dict(copies), n - len(copies), source)


def audit_reduction(n: int, clauses):
    red = bounded_occurrence(n, clauses)
    incidence = Counter(abs(x) for c in red.f for x in c)
    require(red.n <= 3 * len(red.source), "N_copy <= 3m")
    require(max(incidence.values(), default=0) <= 3, "copy occurrence bound")
    original, encoded = truth(n, clauses), truth(red.n, red.f)
    require(original.bit_count() == (encoded.bit_count() << red.isolated), "isolated factor count")
    # Check every target model, independently of the forward assignment map.
    models = encoded
    while models:
        low = models & -models
        y = low.bit_length() - 1
        require(all(len({(y >> (c - 1)) & 1 for c in ids}) == 1
                    for ids in red.copies.values()), "ring failed to force equality")
        models ^= low
    # Every source active assignment has exactly the consistent candidate copy
    # assignment; compare point values for ALL declared source assignments.
    for x in range(1 << n):
        y = sum(((x >> (v - 1)) & 1) << (c - 1) for v, ids in red.copies.items() for c in ids)
        require(((original >> x) & 1) == ((encoded >> y) & 1), "forward model map")
    return dict(source_N=n, source_m=len(red.source), copies=red.n, isolated=red.isolated,
                isolated_factor=1 << red.isolated, target_m=len(red.f),
                max_occurrence=max(incidence.values(), default=0),
                source_count=original.bit_count(), target_count=encoded.bit_count(), status="PASS")


def suite():
    emit("parameters", source="ECCC TR26-347 (2026-11-25), Appendix A / Section 6", t=5,
         max_nodes=10000, reference_limit_N=18, assignment_order="x1 is LSB",
         selection="priority 1,2,3; least signed-integer core; all matching clauses",
         simplification="literal sets; tautology, duplicate, proper superset deletion only")
    normalization = [(3, [(1, 1), (1, 2), (-1, 2, -2), (1,)]),
                     (3, [(1,), (-1,), (2, 3)]), (3, [(), (1,), (-2, 3)]),
                     (0, []), (0, [()])]
    for n, raw in normalization:
        require(truth(n, raw) == truth(n, simplify(n, raw)), "normalization semantics")
    require(len(simplify(3, [(1,), (-1,), (2, 3)])) == 3, "implicit propagation")
    emit("normalization", cases=len(normalization), status="PASS", opposing_units_retained=True)

    primitive_inputs = [(1, 9, [(1, v) for v in range(2, 9)]),
                        (2, 10, [(1, 2, v) for v in range(3, 10)]),
                        (3, 14, [(1, 2 + i, 8 + j) for i in range(6) for j in range(6) if i != j])]
    for number, n, raw in primitive_inputs:
        f = simplify(n, raw)
        require(len(f) <= 100 * n, "primitive must be labeled below threshold")
        require(len(sparsify(n, f).events) == 0, "full algorithm must stop on this primitive")
        rule = select_rule(f, 5)
        require(rule is not None and rule.number == number, "primitive rule coverage")
        children, event = split(n, State(f), rule, 5)
        a, b, source = truth(n, children[0].f), truth(n, children[1].f), truth(n, raw)
        require(source == a | b, "primitive local OR equivalence")
        emit("primitive_ONLY_not_full_execution", rule=number, N=n, m=len(f),
             assignments=1 << n, overlap_count=(a & b).bit_count(), status="PASS", trace=event)

    # An ordinary deterministic dense 3-CNF: every triple of 15 active variables,
    # all-positive plus each of the three single-negative clauses. Variable 16
    # is declared but isolated. 4*C(15,3)=1820 > 4*5^2*16=1600.
    dense = []
    for triple in combinations(range(1, 16), 3):
        dense.append(triple)
        for v in triple:
            dense.append(tuple(-x if x == v else x for x in triple))
    full = sparsify(16, dense, t=5, max_nodes=10000)
    require(len(full.root) > 1600 and full.events and full.complete, "nontrivial full replay")
    report_run("dense_15_active_plus_1_isolated", full, formulas=True)
    emit("full_input_semantics", status="PASS", **semantic_run(full))
    # Check local semantics at EVERY actual internal node, not only at the root.
    stack, checked = [State(full.root)], 0
    while stack:
        parent = stack.pop()
        if len(parent.f) <= 1600:
            continue
        rule = select_rule(parent.f, 5)
        children, _ = split(16, parent, rule, 5)
        require(truth(16, parent.f) == truth(16, children[0].f) | truth(16, children[1].f),
                "actual-node local OR equivalence")
        checked += 1
        stack.extend(reversed(children))
    emit("actual_nodes_local_semantics", nodes=checked, assignments_per_node=1 << 16, status="PASS")

    limited = sparsify(16, dense, max_nodes=1)
    require(not limited.complete and not limited.leaves and len(limited.frontier) == 2, "budget contract")
    report_run("intentional_node_budget_1", limited, trace=False)
    for invalid in (4, 5.0, True):
        try:
            sparsify(16, dense, t=invalid)
        except ValueError:
            continue
        raise AssertionError("invalid t accepted")
    for n, raw in ((0, []), (0, [()]), (2, []), (2, [()]), (3, [(1,), (-1,)])):
        r = sparsify(n, raw)
        require(r.complete, "constant boundary")
        semantic_run(r)
    emit("budget_and_boundary_contracts", status="PASS", incomplete_exit_code=2,
         invalid_t_rejections=3, constant_cases=5)

    reduction_cases = [(3, [(1,)]), (4, [(1, 2, 3), (-1, 2), (-2, 3), (-3,)]),
                       (4, [(1, 2, 3), (-1, -2, -3)]), (3, [(1, -2, 3)]),
                       (3, [(1,), (-1,)]), (2, [()]), (3, []),
                       (4, [(1, -1, 2), (2,), (2,), (2, 3)])]
    for n, raw in reduction_cases:
        emit("lemma10", **audit_reduction(n, raw))
    # Exact integer path bound of the paper; no inference from measured timing.
    length, seconds = 7 * 5 * 16, 8 * 16 // 5
    bound = sum(comb(length, j) for j in range(seconds + 1))
    require(len(full.leaves) <= bound, "finite leaf bound")
    emit("paper_bounds_not_measurements", N=16, t=5, units_per_path=32,
         binary_introductions_per_path=480, deleted_marks_per_path=320,
         surviving_marks_per_leaf=160, path_length=length, seconds=seconds,
         leaf_upper_bound=bound, C=100)
    emit("result", status="PASS", complete_nontrivial_runs=1,
         full_rules=sorted({e["rule"] for e in full.events}), primitive_rules=[1, 2, 3],
         general_P_vs_NP_solved=False, GIR_core_replayed=False)


def dimacs(path):
    header, clauses, current = None, [], []
    for line in Path(path).read_text().splitlines():
        words = line.split()
        if not words or words[0] == "c":
            continue
        if words[0] == "p":
            if header is not None or clauses or current or len(words) != 4 or words[1] != "cnf":
                raise ValueError("expected one DIMACS p cnf N m header")
            header = tuple(map(int, words[2:]))
            continue
        if header is None:
            raise ValueError("explicit DIMACS header required")
        for word in words:
            x = int(word)
            if x:
                current.append(x)
            else:
                clauses.append(tuple(current))
                current = []
    if header is None or current or len(clauses) != header[1] or header[1] < 0:
        raise ValueError("DIMACS clause count / terminator mismatch")
    return header[0], clauses


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dimacs")
    parser.add_argument("--t", type=int, default=5)
    parser.add_argument("--max-nodes", type=int, default=10000)
    parser.add_argument("--reference", action="store_true")
    args = parser.parse_args()
    if not args.dimacs:
        if args.t != 5 or args.max_nodes != 10000 or args.reference:
            parser.error("the deterministic replay suite fixes t=5 and its budgets; use --dimacs for custom runs")
        suite()
        return 0
    n, f = dimacs(args.dimacs)
    result = sparsify(n, f, args.t, args.max_nodes)
    report_run("DIMACS", result, formulas=True)
    if result.complete and args.reference:
        emit("full_input_semantics", status="PASS", **semantic_run(result))
    return 0 if result.complete else 2


if __name__ == "__main__":
    raise SystemExit(main())
