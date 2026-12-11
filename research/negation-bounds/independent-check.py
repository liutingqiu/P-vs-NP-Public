#!/usr/bin/env python3
"""Independent finite checks for the TR26-354 Section 6 construction.

This checker is deliberately self-contained.  It does not import project code,
read author material, or use a truth-table artifact supplied by the paper.
"""

from __future__ import annotations

from itertools import combinations


def fisch(n: int) -> int:
    return (n + 1 - 1).bit_length()


def admissible(n: int) -> bool:
    return n >= 7 and (n + 1).bit_count() == 1


def params(n: int) -> tuple[int, int, int, int]:
    assert admissible(n)
    m = (n + 1).bit_length() - 1
    r = m - 2
    a = (1 << (r + 1)) - 3
    d = (a + 1) // 2
    return m, r, a, d


def edge_pairs(w: int):
    return list(combinations(range(w), 2))


def clique_number(w: int, edge_bits: int) -> int:
    pairs = edge_pairs(w)
    best = 1 if w else 0
    for size in range(2, w + 1):
        for vertices in combinations(range(w), size):
            ok = True
            for u, v in combinations(vertices, 2):
                bit = pairs.index((u, v))
                if not (edge_bits >> bit) & 1:
                    ok = False
                    break
            if ok:
                best = size
                break
    return best


def fn(n: int, x: int) -> int:
    if not admissible(n):
        return 0
    m, _r, a, _d = params(n)
    assert m >= 3
    weight = x.bit_count()
    if weight <= a:
        return int(weight % 2 == 0)
    w = 0
    while (w + 1) * w // 2 <= n:
        w += 1
    v = w // 2
    edges = w * (w - 1) // 2
    threshold = w - v + (v + 1) // 2
    return int(clique_number(w, x & ((1 << edges) - 1)) >= threshold)


def chain_decreases(n: int) -> int:
    values = [fn(n, x) for x in range(1 << n)]
    best = [0] * (1 << n)
    for x in range(1 << n):
        if x == 0:
            continue
        value = 0
        bits = x
        while bits:
            low = bits & -bits
            y = x ^ low
            value = max(value, best[y] + int(values[y] == 1 and values[x] == 0))
            bits ^= low
        best[x] = value
    return max(best)


def q_graph_value(w: int, v: int, internal_bits: int) -> tuple[int, int]:
    """Build the Section 6 subcube Q and return (full clique, RHS)."""
    pairs = edge_pairs(w)
    full = 0
    local_pairs = edge_pairs(v)
    local_index = {pair: i for i, pair in enumerate(local_pairs)}
    for i, (u, z) in enumerate(pairs):
        if u < v and z < v:
            full |= ((internal_bits >> local_index[(u, z)]) & 1) << i
        else:
            full |= 1 << i
    omega_full = clique_number(w, full)
    omega_local = clique_number(v, internal_bits)
    return omega_full, w - v + omega_local


def padded_clique_value(v: int, u: int, k: int, original_bits: int) -> tuple[int, int]:
    """Check the standard monotone padding into H_v."""
    assert 2 <= k <= u <= v // 2
    pairs = edge_pairs(v)
    original_pairs = edge_pairs(u)
    original_index = {pair: i for i, pair in enumerate(original_pairs)}
    support = (v + 1) // 2 - k
    isolated_start = support + u
    target = 0
    for i, (a, b) in enumerate(pairs):
        bit = 0
        if a < support and b < support:
            bit = 1
        elif a < support <= b < isolated_start:
            bit = 1
        elif support <= a < isolated_start and support <= b < isolated_start:
            bit = (original_bits >> original_index[(a - support, b - support)]) & 1
        target |= bit << i
    lhs = int(clique_number(v, target) >= (v + 1) // 2)
    rhs = int(clique_number(u, original_bits) >= k)
    return lhs, rhs


def main() -> None:
    checked = []
    for m in range(3, 11):
        n = (1 << m) - 1
        got_m, r, a, d = params(n)
        assert got_m == m
        assert fisch(n) == m
        assert a == (n - 5) // 2
        assert d == (1 << r) - 1
        p = fisch(n) - 1
        M = 1 << p
        assert M == (n + 1) // 2
        assert (M - 1).bit_length() == p
        checked.append((n, m, r, a, d, M))

    assert fn(8, 0) == 0
    assert fn(8, 255) == 0
    for n in (7, 15):
        assert chain_decreases(n) == params(n)[3]

    for m in range(3, 7):
        n = (1 << m) - 1
        w = 0
        while (w + 1) * w // 2 <= n:
            w += 1
        v = w // 2
        _r, _unused = 0, 0
        _m, _rr, a, _d = params(n)
        min_q_weight = n - v * (v - 1) // 2
        assert min_q_weight >= 3 * n // 4
        assert min_q_weight > a
        local_edge_count = v * (v - 1) // 2
        for internal_bits in range(1 << local_edge_count):
            lhs, rhs = q_graph_value(w, v, internal_bits)
            assert lhs == rhs
        u = v // 2
        if u >= 2:
            for k in range(2, u + 1):
                for original_bits in range(1 << (u * (u - 1) // 2)):
                    lhs, rhs = padded_clique_value(v, u, k, original_bits)
                    assert lhs == rhs

    print("TR26-354 independent finite checks: PASS")
    print("admissible parameter rows:", len(checked))
    print("exhaustive decrease checks: n=7,15")
    print("exhaustive Q and H_v padding checks: m=3..6")
    print("non-admissible constant check: n=8")


if __name__ == "__main__":
    main()
