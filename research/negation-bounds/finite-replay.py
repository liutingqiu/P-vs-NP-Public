#!/usr/bin/env python3
"""Finite, dependency-free replay of the TR26-354 Section 6 ledger.

The replay checks the explicit parameter formulas, the descent-rank/T/G
identities for the TR26-354 family at the two exhaustive sizes n=7 and 15,
and the nested-thermometer complement construction for p <= 8.  It does not
prove the asymptotic monotone-circuit lower bound or NP-completeness.
"""

from __future__ import annotations

from itertools import combinations


def ceil_log2_plus_one(n: int) -> int:
    value = 0
    bound = 1
    while bound < n + 1:
        bound <<= 1
        value += 1
    return value


def parameters(n: int) -> dict[str, int | bool]:
    m = ceil_log2_plus_one(n)
    admissible = n >= 7 and (1 << m) == n + 1
    if not admissible:
        return {
            "n": n,
            "admissible": False,
            "m": m,
            "fisch": m,
            "bridge_not": max(0, m - 1),
        }
    r = m - 2
    d = (1 << r) - 1
    a = 2 * d - 1
    w = 1
    while (w + 1) * w // 2 <= n:
        w += 1
    v = w // 2
    k = w - v + (v + 1) // 2
    p = r + 1
    m_layers = (n + 1) // 2
    inverter_gates = 4 * ((1 << p) - 1) - 3 * p
    return {
        "n": n,
        "admissible": True,
        "m": m,
        "r": r,
        "D": d,
        "a": a,
        "w": w,
        "v": v,
        "clique_k": k,
        "M": m_layers,
        "p": p,
        "fisch": m,
        "lower_bound_not": r,
        "bridge_not": p,
        "inverter_gates": inverter_gates,
    }


def edge_pairs(w: int) -> list[tuple[int, int]]:
    return [(i, j) for i in range(w) for j in range(i + 1, w)]


def clique_value(edge_mask: int, w: int, k: int) -> int:
    pairs = edge_pairs(w)
    for subset in combinations(range(w), k):
        needed = 0
        for i, j in combinations(subset, 2):
            needed |= 1 << pairs.index((i, j))
        if edge_mask & needed == needed:
            return 1
    return 0


def family_value(n: int, x: int) -> int:
    p = parameters(n)
    if not p["admissible"]:
        return 0
    weight = x.bit_count()
    if weight <= p["a"]:
        return int(weight % 2 == 0)
    edge_count = p["w"] * (p["w"] - 1) // 2
    edge_mask = x & ((1 << edge_count) - 1)
    return clique_value(edge_mask, p["w"], p["clique_k"])


def all_values(n: int) -> list[int]:
    return [family_value(n, x) for x in range(1 << n)]


def cover_descent(values: list[int], n: int) -> list[int]:
    descent = [0] * (1 << n)
    for x in range(1, 1 << n):
        best = 0
        bits = x
        while bits:
            low = bits & -bits
            pred = x ^ low
            best = max(best, descent[pred] + int(values[pred] == 1 and values[x] == 0))
            bits ^= low
        descent[x] = best
    return descent


def threshold(weight: int, s: int, n: int) -> int:
    if s <= 0:
        return 1
    if s > n:
        return 0
    return int(weight >= s)


def ranks_and_layers(n: int, values: list[int], descent: list[int], p: dict) -> tuple[list[int], list[int], list[int]]:
    j = [((x.bit_count() + 1 - values[x]) // 2) for x in range(1 << n)]
    rank = [max(j[x] - 1, descent[x]) for x in range(1 << n)]
    return j, rank, descent


def exact_t(rank: int, t: int, m_layers: int) -> int:
    return int(rank >= t) if 1 <= t < m_layers else int(t <= 0)


def formula_t(x: int, n: int, t: int, values: list[int], p: dict) -> int:
    if t <= 0:
        return 1
    if t >= p["M"]:
        return 0
    weight = x.bit_count()
    if t <= p["D"]:
        return threshold(weight, 2 * t - 1, n)
    return int(
        threshold(weight, 2 * t + 2, n)
        or (threshold(weight, 2 * t + 1, n) and not values[x])
    )


def formula_g(x: int, n: int, t: int, values: list[int], p: dict) -> int:
    if t < 0 or t >= p["M"]:
        return 0
    weight = x.bit_count()
    if t < p["D"]:
        return threshold(weight, 2 * t, n)
    if t == p["D"]:
        return int(threshold(weight, 2 * p["D"] + 3, n) or (threshold(weight, 2 * p["D"], n) and values[x]))
    return int(threshold(weight, 2 * t + 3, n) or (threshold(weight, 2 * t + 2, n) and values[x]))


def check_family(n: int) -> dict[str, int | bool]:
    p = parameters(n)
    values = all_values(n)
    descent = cover_descent(values, n)
    expected_descent = [min((x.bit_count() + 1) // 2, p["D"]) for x in range(1 << n)]
    assert descent == expected_descent, f"descent formula failed for n={n}"
    j, rank, _ = ranks_and_layers(n, values, descent, p)
    assert 0 <= min(rank) and max(rank) <= p["M"] - 1

    t_formula_checks = 0
    g_formula_checks = 0
    reconstruction_checks = 0
    monotone_checks = 0
    for x in range(1 << n):
        for t in range(p["M"] + 1):
            assert exact_t(rank[x], t, p["M"]) == formula_t(x, n, t, values, p)
            t_formula_checks += 1
        for t in range(p["M"]):
            # G_t = T_{t+1} OR (T_t AND f); use the definition directly.
            actual_g = int(exact_t(rank[x], t + 1, p["M"]) or (exact_t(rank[x], t, p["M"]) and values[x]))
            assert actual_g == formula_g(x, n, t, values, p)
            g_formula_checks += 1
            next_t = exact_t(rank[x], t + 1, p["M"])
            reconstructed = int(formula_g(x, n, t, values, p) and not next_t)
            reconstruction_checks += 1
            # The OR is checked after the loop below; keeping this assertion
            # local catches malformed endpoint values early.
            assert reconstructed in (0, 1)
        reconstructed_value = 0
        for t in range(p["M"]):
            reconstructed_value |= int(formula_g(x, n, t, values, p) and not exact_t(rank[x], t + 1, p["M"]))
        assert reconstructed_value == values[x]

    for x in range(1 << n):
        bits = x
        while bits:
            low = bits & -bits
            pred = x ^ low
            for t in range(p["M"]):
                assert exact_t(rank[pred], t, p["M"]) <= exact_t(rank[x], t, p["M"])
                g_pred = int(exact_t(rank[pred], t + 1, p["M"]) or (exact_t(rank[pred], t, p["M"]) and values[pred]))
                g_x = int(exact_t(rank[x], t + 1, p["M"]) or (exact_t(rank[x], t, p["M"]) and values[x]))
                assert g_pred <= g_x
                monotone_checks += 2
            if rank[pred] == rank[x]:
                assert values[pred] <= values[x]
            bits ^= low

    return {
        "n": n,
        "inputs": 1 << n,
        "cover_edges": n * (1 << (n - 1)),
        "max_descent": max(descent),
        "rank_max": max(rank),
        "T_formula_checks": t_formula_checks,
        "G_formula_checks": g_formula_checks,
        "reconstruction_checks": reconstruction_checks,
        "monotonicity_checks": monotone_checks,
        "status": True,
    }


def check_projection_subcube(n: int) -> dict[str, int | bool]:
    p = parameters(n)
    w, v = p["w"], p["v"]
    pairs = edge_pairs(w)
    internal = [(i, j) for i, j in combinations(range(v), 2)]
    free_indices = [pairs.index(pair) for pair in internal]
    fixed_one_mask = ((1 << n) - 1) ^ sum(1 << i for i in free_indices)
    minimum_weight = fixed_one_mask.bit_count()
    assert minimum_weight > p["a"]
    induced_threshold = p["clique_k"] - (w - v)
    checked = 0
    for assignment in range(1 << len(free_indices)):
        x = fixed_one_mask
        for local, index in enumerate(free_indices):
            if assignment & (1 << local):
                x |= 1 << index
        lhs = family_value(n, x)
        rhs = clique_value(assignment, v, induced_threshold)
        assert lhs == rhs
        checked += 1
    return {
        "n": n,
        "w": w,
        "v": v,
        "clique_threshold": p["clique_k"],
        "induced_threshold": induced_threshold,
        "minimum_weight_in_Q": minimum_weight,
        "low_layer_cutoff_a": p["a"],
        "free_internal_edges": len(free_indices),
        "assignments_checked": checked,
        "status": True,
    }


class GateNetlist:
    def __init__(self) -> None:
        self.nodes: list[tuple[str, tuple[int, ...]] | None] = []

    def input(self) -> int:
        node = len(self.nodes)
        self.nodes.append(None)
        return node

    def gate(self, op: str, *args: int) -> int:
        assert op in ("NOT", "AND", "OR")
        assert len(args) == (1 if op == "NOT" else 2)
        assert all(0 <= arg < len(self.nodes) for arg in args)
        node = len(self.nodes)
        self.nodes.append((op, tuple(args)))
        return node

    def evaluate(self, inputs: tuple[int, ...]) -> tuple[int, ...]:
        values: list[int] = []
        input_index = 0
        for node in self.nodes:
            if node is None:
                values.append(inputs[input_index])
                input_index += 1
                continue
            op, args = node
            if op == "NOT":
                values.append(1 - values[args[0]])
            elif op == "AND":
                values.append(values[args[0]] & values[args[1]])
            elif op == "OR":
                values.append(values[args[0]] | values[args[1]])
            else:
                raise AssertionError(f"unknown gate {op}")
        assert input_index == len(inputs)
        return tuple(values)

    def count(self) -> dict[str, int]:
        counts = {"AND": 0, "OR": 0, "NOT": 0}
        for node in self.nodes:
            if node is not None:
                counts[node[0]] += 1
        return counts


def build_nested_inverter(net: GateNetlist, inputs: tuple[int, ...]) -> tuple[int, ...]:
    length = len(inputs)
    if length == 0:
        return ()
    p = (length + 1).bit_length() - 1
    assert (1 << p) - 1 == length
    half = 1 << (p - 1)
    z = net.gate("NOT", inputs[half - 1])
    short = tuple(
        net.gate("OR", inputs[half + j - 1], net.gate("AND", inputs[j - 1], z))
        for j in range(1, half)
    )
    short_inv = build_nested_inverter(net, short)
    out = [0] * length
    for j, a in enumerate(short_inv, start=1):
        out[j - 1] = net.gate("AND", z, a)
        out[half + j - 1] = net.gate("OR", z, a)
    out[half - 1] = z
    return tuple(out)


def check_inverter(max_p: int = 8) -> dict[str, int | bool]:
    tested = 0
    nonnested_control = None
    gate_counts = []
    for p in range(max_p + 1):
        length = (1 << p) - 1
        net = GateNetlist()
        inputs = tuple(net.input() for _ in range(length))
        outputs = build_nested_inverter(net, inputs)
        counts = net.count()
        assert counts["NOT"] == p
        assert counts["AND"] + counts["OR"] == 4 * ((1 << p) - 1 - p)
        assert sum(counts.values()) == 4 * ((1 << p) - 1) - 3 * p
        gate_counts.append({"p": p, **counts, "total": sum(counts.values())})
        for ones in range(length + 1):
            bits = tuple([1] * ones + [0] * (length - ones))
            values = net.evaluate(bits)
            assert tuple(values[node] for node in outputs) == tuple(1 - bit for bit in bits)
            tested += 1
    # The construction has a promise: arbitrary bit strings are not allowed.
    bad = (0, 1, 0)
    p2 = 2
    net = GateNetlist()
    inputs = tuple(net.input() for _ in range((1 << p2) - 1))
    outputs = build_nested_inverter(net, inputs)
    values = net.evaluate(bad)
    bad_output = tuple(values[node] for node in outputs)
    nonnested_control = int(bad_output != tuple(1 - bit for bit in bad))
    assert nonnested_control == 1
    return {
        "p_max": max_p,
        "nested_inputs": tested,
        "gate_counts": gate_counts,
        "nonnested_control_failed": nonnested_control,
        "status": True,
    }


def main() -> None:
    print("TR26-354 selected finite replay: Section 6 parameters")
    print("model=AND2/OR2/NOT1 shared DAG; size=logic gates; constants/wires/ports free; every target NOT counted")
    print("Theorem 6.3 source circuit C may have unrestricted NOT; target budgets below are separate")
    print("Fisch(n)=ceil(log2(n+1)); admissible n=2^m-1, m>=3; F_n=0 otherwise")
    for n in (7, 15, 31, 63, 127):
        p = parameters(n)
        print(
            "PARAM",
            n,
            "admissible=" + str(p["admissible"]),
            "Fisch=" + str(p["fisch"]),
            "lower_bound_NOT=" + str(p["lower_bound_not"]),
            "bridge_NOT=" + str(p["bridge_not"]),
            "r=" + str(p.get("r", 0)),
            "a=" + str(p.get("a", 0)),
            "M=" + str(p.get("M", 0)),
            "p=" + str(p.get("p", 0)),
            "inverter_gates=" + str(p.get("inverter_gates", 0)),
        )
    for n in (1, 2, 3, 4, 5, 6, 8, 16, 32):
        assert not parameters(n)["admissible"]
        assert family_value(n, 0) == family_value(n, (1 << n) - 1) == 0
    assert all(family_value(8, x) == 0 for x in range(1 << 8))
    print("BOUNDARY constant-zero endpoints n=1..6,8,16,32; full cube n=8: PASS")
    for n in (7, 15):
        result = check_family(n)
        print("FAMILY", result)
        print("PROJECTION_SUBCUBE", check_projection_subcube(n))
    print("INVERTER", check_inverter())
    print("PASS finite formulas, rank/T/G reconstruction, inclusive T endpoints, and nested inverter counts")
    print("SCOPE cited asymptotic lower bound, NP-completeness, and Fisch(n)-1 bridge are not machine verified")


if __name__ == "__main__":
    main()
