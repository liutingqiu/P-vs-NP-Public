#!/usr/bin/env python3
"""Finite audit only. Truth-table L scans 2**m inputs: NOT a general polytime L.

The search/mask code never enumerates masks. Independent checks below do so
only for m <= 5. No project imports; the sole generated file is REPORT.
"""
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "research/candidate-screening/candidate-hull-search-check.json"
ST = Counter()
TRACES, TRACE_IDS = [], {}


def parity(x):
    return x.bit_count() & 1


def basis(rows):
    piv = {}
    for row in rows:
        for p in sorted(piv, reverse=True):
            if (row >> p) & 1:
                row ^= piv[p]
        if row:
            p = row.bit_length() - 1
            for q in list(piv):
                if (piv[q] >> p) & 1:
                    piv[q] ^= row
            piv[p] = row
    return tuple(piv[p] for p in sorted(piv, reverse=True))


def hull(xs):
    return None if not xs else (xs[0], basis(x ^ xs[0] for x in xs))


def points(space):
    a, rows = space
    out = [a]
    for row in rows:
        out += [x ^ row for x in out]
    return out


def prefix_count(rows, m, prefix, fixed, track=True):
    """Solve B*z=0 with low 'fixed' bits fixed; use REMAINING rank."""
    assert 0 <= fixed <= m and 0 <= prefix < (1 << fixed)
    if track:
        ST["gaussian_completion_calls"] += 1
    piv = {}
    for original in rows:
        row, rhs = original >> fixed, parity(original & prefix)
        while row:
            p = row.bit_length() - 1
            if p not in piv:
                piv[p] = (row, rhs)
                break
            old, bit = piv[p]
            row, rhs = row ^ old, rhs ^ bit
            if track:
                ST["gaussian_row_xors"] += 1
        if not row and rhs:
            return 0
    return 1 << (m - fixed - len(piv))


def avoid_mask(large, m):
    """Conditional expectations; ties choose bit 0. No mask enumeration."""
    dirs = tuple(sorted(rows for _, rows in large))
    initial = sum(1 << (m - len(v)) for v in dirs)
    assert initial < (1 << m)
    prefix, running, steps = 0, initial, []
    for j in range(m):
        counts = [sum(prefix_count(v, m, prefix | (b << j), j + 1)
                      for v in dirs) for b in (0, 1)]
        assert sum(counts) == running
        assert max(running, *counts).bit_length() <= m + len(dirs).bit_length() + 1
        bit = int(counts[1] < counts[0])
        prefix |= bit << j
        chosen = counts[bit]
        assert 2 * chosen <= running
        assert (chosen << (j + 1)) <= initial
        denominator = 1 << (m - j - 1)
        steps.append([j + 1, prefix, *counts, chosen, denominator,
                      chosen << (j + 1)])
        ST["mask_bit_steps"] += 1
        ST["max_count_bits"] = max(ST["max_count_bits"],
                                   max(running, *counts).bit_length())
        running = chosen
    assert running == 0
    assert all(any(parity(prefix & v) for v in rows) for rows in dirs)
    key = (m, dirs)
    if key not in TRACE_IDS:
        TRACE_IDS[key] = len(TRACES)
        TRACES.append(dict(m=m, directions=dirs, initial_sum=initial,
                           steps=steps, mask=prefix, uses=0))
    idx = TRACE_IDS[key]
    assert TRACES[idx]["steps"] == steps
    TRACES[idx]["uses"] += 1
    ST["mask_calls"] += 1
    return prefix, idx


def search(m, evaluate, oracle):
    """Actual lemma algorithm: only evaluation, fresh L, and linear algebra."""
    ST["search_runs"] += 1
    cuts, log = [], []
    for t in range(m + 1):
        def current(x):
            return evaluate(x) and all(parity(x & z) == 0 for z in cuts)
        ST["fresh_oracle_calls"] += 1
        spaces = oracle(current, t)
        k = len(spaces)
        event = dict(K=k, D=k.bit_length(), tested=0)
        log.append(event)
        if k == 0:
            event["stop"] = "empty-list"
            return None, log
        large = []
        for space in spaces:
            if len(space[1]) > event["D"]:
                large.append(space)
                continue
            for x in points(space):
                event["tested"] += 1
                ST["low_dim_point_tests"] += 1
                if current(x):
                    ST["models_directly_verified"] += 1
                    event["stop"] = "verified-model"
                    return x, log
        assert event["tested"] <= 2 * k * (k + 1)
        if not large:
            event["stop"] = "no-large-candidate"
            return None, log
        z, idx = avoid_mask(large, m)
        cuts.append(z)
        event.update(mask=z, mask_trace=idx)
    log[-1]["stop"] = "round-limit"
    return None, log


def run_case(m, table, policy, name=None):
    """Only this TEST oracle computes exact hull by exponential scanning."""
    snapshots = []
    # An invertible, deliberately non-echelon basis exercises real row XORs.
    full = (0, tuple((1 << j) ^ ((1 << (j + 1)) if j + 1 < m else 0)
                     for j in range(m)))

    def oracle(current, t):
        ST["oracle_input_points_scanned"] += 1 << m
        xs = [x for x in range(1 << m) if current(x)]
        exact = hull(xs)
        spaces = ([] if exact is None else [exact])
        if policy == "decoy":
            spaces = [full] + spaces
            if t & 1:
                spaces.reverse()
        snapshots.append((xs, spaces))
        return spaces

    witness, log = search(m, lambda x: bool((table >> x) & 1), oracle)
    expected = [x for x in range(1 << m) if (table >> x) & 1]
    assert (witness is not None) == bool(expected)
    assert witness is None or (table >> witness) & 1
    assert len(log) == len(snapshots) <= m + 1
    dims = []
    for event, (xs, spaces) in zip(log, snapshots):
        assert xs == expected
        exact = hull(xs)
        dims.append(None if exact is None else len(exact[1]))
        assert exact is None or exact in spaces
        if "mask" in event:
            nxt = [x for x in xs if not parity(x & event["mask"])]
            if xs:
                assert len(exact[1]) > event["D"]
                assert nxt and len(nxt) < len(xs)
                assert len(hull(nxt)[1]) < len(exact[1])
                ST["strict_sat_hull_drops"] += 1
            expected = nxt
    assert witness is None or witness in expected
    if witness is None:
        ST["unsat_runs"] += 1
    ST["max_rounds"] = max(ST["max_rounds"], len(log))
    return dict(name=name, m=m, policy=policy, witness=witness,
                hull_dimensions=dims, rounds=log)


def independent_prefix_checks():
    """Compare Gaussian counts with direct enumeration, outside search."""
    systems = {(t["m"], v) for t in TRACES for v in t["directions"]}
    systems.add((2, (1,)))
    for m, rows in sorted(systems):
        for fixed in range(m + 1):
            for prefix in range(1 << fixed):
                got = prefix_count(rows, m, prefix, fixed, track=False)
                want = 0
                for z in range(1 << m):
                    ST["reference_mask_assignments_scanned"] += 1
                    if (z & ((1 << fixed) - 1)) == prefix:
                        want += all(not parity(z & v) for v in rows)
                assert got == want
                ST["independent_prefix_counts"] += 1
    ST["distinct_prefix_systems"] = len(systems)


def negative_controls():
    full2 = (0, basis((1, 2)))
    z, idx = avoid_mask([full2], 2)
    assert z == 1 and all(parity(x & z) for x in (1, 3))
    true4 = (8, basis((1, 2, 4)))
    full4 = (0, basis((1, 2, 4, 8)))
    bad = 8
    assert any(parity(bad & v) for v in full4[1])
    assert all(not parity(bad & v) for v in true4[1])
    assert all(parity(bad & x) for x in points(true4))
    good, good_idx = avoid_mask([full4, true4], 4)
    assert any(not parity(good & x) for x in points(true4))
    assert hull([]) is None and hull([0]) == (0, ())
    assert prefix_count((1,), 2, 0, 1) == 2
    assert prefix_count((1,), 2, 1, 1) == 0
    majority = [x for x in range(8) if x.bit_count() >= 2]
    full3 = (0, basis((1, 2, 4)))
    assert hull(majority)[1] == full3[1]
    first, first_idx = avoid_mask([full3], 3)
    assert TRACES[first_idx]["steps"][0][2:4] == [1, 0]  # Strict choice, not a tie.
    remaining = [x for x in majority if not parity(x & first)]
    stale = hull([x for x in points(full3) if not parity(x & first)])
    second, second_idx = avoid_mask([stale], 3)
    assert first == 1 and remaining == [6] and second == 2
    assert len(stale[1]) == 2 and not [x for x in remaining if not parity(x & second)]
    fresh_witness, fresh_log = search(3, lambda x: x in remaining,
                                     lambda _current, _t: [hull(remaining)])
    assert fresh_witness == 6 and len(fresh_log) == 1 and fresh_log[0]["tested"] == 1
    bad_a = (0, ())
    assert set(points(bad_a)) < set(points(hull([1, 2, 3])))
    assert not set(points(bad_a)) & {1, 2, 3}
    rejected, bad_log = search(2, lambda x: bool(x & 3), lambda _c, _t: [bad_a])
    assert rejected is None and len(bad_log) == 1
    assert bad_log[0]["tested"] == 1 and bad_log[0]["stop"] == "no-large-candidate"
    ST["deliberate_false_rejections"] += 1
    return dict(overapprox=dict(m=2, C="x1", K=1, D=1, mask=z,
                                tie_rule="0", survivors=0, mask_trace=idx),
                one_candidate_only=dict(m=4, K=2, D=2, bad_mask=bad,
                                        survivors=0, correct_mask=good,
                                        correct_mask_trace=good_idx),
                empty_vs_singleton=dict(empty=None, singleton=[0, []]),
                remaining_rank=dict(rows=[1], m=2, fixed=1,
                                    prefix0_count=2, prefix1_count=0),
                subspace_without_model=dict(m=2, C="x1 OR x2", A=[0, []],
                                           true_hull_dimension=2, intersects_sol=False,
                                           returned=rejected, deliberate_error=True, rounds=bad_log),
                stale_hull=dict(m=3, C="Maj3", coordinates="(y1,y2,y3)=(bit0,bit1,bit2); y1 first",
                                first_mask=first, first_mask_name="e1", first_trace=first_idx,
                                first_bit_counts=[1, 0], first_bit_choice="strict minimum 1",
                                remaining=[[(x >> j) & 1 for j in range(3)] for x in remaining],
                                remaining_integers=remaining, stale_dimension=2,
                                stale_mask=second, stale_mask_name="e2", stale_trace=second_idx,
                                stale_survivors=0,
                                fresh_witness=[(fresh_witness >> j) & 1 for j in range(3)],
                                fresh_witness_integer=fresh_witness,
                                fresh_singleton_tests=fresh_log[0]["tested"]))


def weak_good_example():
    """One explicit two-round positive example, not a general weak-good L."""
    snapshots, sequence = [], [(0, basis((1, 2))), (2, ())]

    def oracle(current, t):
        ST["explicit_control_points_scanned"] += 8
        xs, a = [x for x in range(8) if current(x)], sequence[t]
        assert set(points(a)) < set(points(hull(xs)))
        assert set(points(a)) & set(xs)
        snapshots.append(dict(A=a, A_dimension=len(a[1]),
                              true_hull_dimension=len(hull(xs)[1]), models=xs))
        return [a]

    witness, log = search(3, lambda x: bool(x & 3), oracle)
    assert witness == 2 and len(log) == 2 and log[0]["mask"] == 1
    assert log[1]["tested"] == 1 and [s["true_hull_dimension"] for s in snapshots] == [3, 1]
    ST["strict_sat_hull_drops"] += 1
    ST["weak_good_proper_rounds"] += len(snapshots)
    return dict(m=3, C="x1 OR x2; x3 explicit", scope="only these two fresh calls",
                snapshots=snapshots, witness=witness, rounds=log)


def main():
    assert __debug__, "Run without -O: verification uses assertions."
    counts = {}
    for m in range(4):
        counts[str(m)] = 1 << (1 << m)
        for table in range(counts[str(m)]):
            for policy in ("exact", "decoy"):
                run_case(m, table, policy)
    cases = [
        (4, "full4", lambda x: True),
        (5, "full5", lambda x: True),
        (4, "odd-parity4", parity),
        (5, "x1-is-one5", lambda x: x & 1),
        (5, "punctured-cube5", lambda x: x != 0),
        (5, "affine-simplex5", lambda x: x in (0, 1, 2, 4, 8, 16)),
        (5, "singleton5", lambda x: x == 31),
        (4, "empty4", lambda x: False),
    ]
    samples = []
    for m, name, predicate in cases:
        table = sum(1 << x for x in range(1 << m) if predicate(x))
        samples.append(run_case(m, table, "decoy", name))
    controls = negative_controls()
    weak_example = weak_good_example()
    independent_prefix_checks()
    assert any(sum("mask" in e for e in s["rounds"]) >= 2
               for s in samples if s["witness"] is not None)
    script_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    report = dict(status="passed", script_sha256=script_sha,
                  scope="finite interface check, not a polynomial-time SAT algorithm",
                  oracle="dataset L scans 2**m inputs per call; fresh-singleton control supplies its known singleton",
                  conventions="yj is bit(j-1); low bit first; Gaussian mask ties choose 0; None != singleton 0",
                  exhaustive_functions_by_m=counts, exhaustive_policies=["exact", "decoy"],
                  stats=dict(sorted(ST.items())), samples=samples,
                  step_columns=["fixed_bits", "prefix", "count0", "count1",
                                "chosen_sum", "probability_denominator",
                                "chosen_sum_times_2pow_fixed_le_initial"],
                  mask_traces=TRACES, negative_controls=controls,
                  weak_good_example=weak_example,
                  limits=["m<=3 all functions; eight selected m=4/5 functions",
                          "two added controls only: disjoint subspace; two-round proper weak-good example",
                          "traces deduplicated by m and direction lists; uses counts all calls",
                          "no general L construction, circuit gate-DAG, Lean, or P=NP proof"])
    data = (json.dumps(report, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    REPORT.write_bytes(data)
    print(json.dumps(dict(status="passed", stats=report["stats"],
                          unique_mask_traces=len(TRACES), script_lines=len(
                              Path(__file__).read_text().splitlines()),
                          script_sha256=script_sha, report_bytes=len(data),
                          report_sha256=hashlib.sha256(data).hexdigest()), sort_keys=True))


if __name__ == "__main__":
    main()
