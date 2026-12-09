#!/usr/bin/env python3
"""Reproduce Section 4 of ECCC TR26-347 for supplied integer-linear 2-local GIRs.

Run the fixed fixtures with:
    python3 -B research/mazor-pass/gir-counting-replay.py

The implementation accepts a supplied GIR as its input.
"""

from collections import Counter
from dataclasses import dataclass, field, replace
from fractions import Fraction
from itertools import combinations, product
from math import ceil, e, log2


# Sparse integer linear forms are tuples of (index, coefficient) pairs.
Linear = tuple[tuple[int, int], ...]
Address = tuple[int, ...]
Eta = tuple[tuple[int, ...], ...]
Exponent = tuple[int, ...]
Poly = dict[Exponent, int]


@dataclass(frozen=True)
class Decoder:
    # Advice indices refer to rows after flattening the blocks in input order.
    hint: Linear = ()
    reads: Linear = ()


@dataclass(frozen=True)
class Predicate:
    address: Address
    variables: tuple[int, ...]
    truth: tuple[int, ...]  # Little endian: input position i has weight 2**i.
    decoders: tuple[Decoder, ...]


@dataclass(frozen=True)
class GIR:
    delta: Fraction
    g: int
    u: int
    addresses: tuple[Address, ...]
    predicates: tuple[Predicate, ...]
    blocks: tuple[tuple[Linear, ...], ...] = ()
    block_bits: int = 0
    balance_slack: int = 0  # Must remain bounded when claiming the fixed-parameter bound.
    # An explicit codebook promises coverage of the whole block image on the cube.
    codebooks: tuple[tuple[tuple[int, ...], ...] | None, ...] = ()


@dataclass(frozen=True)
class AdviceDomain:
    box: tuple[tuple[int, int], ...]
    size: int
    codewords: tuple[tuple[int, ...], ...] | None

    def at(self, index):
        if self.codewords is not None:
            return self.codewords[index]
        decoded = []
        for lo, hi in reversed(self.box):
            index, offset = divmod(index, hi - lo + 1)
            decoded.append(lo + offset)
        return tuple(reversed(decoded))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(gir):
    """Check the explicit encoding and all decoder identities in this representation."""
    n = len(gir.addresses)
    require(isinstance(gir.delta, Fraction) and 0 < gir.delta < Fraction(1, 2), "delta")
    require(type(gir.g) is int and gir.g >= 2 and type(gir.u) is int and gir.u >= 1, "g/u")
    require(type(gir.block_bits) is int and gir.block_bits >= 0, "block width")
    require(type(gir.balance_slack) is int and gir.balance_slack >= 0, "balance slack")
    require(len(gir.blocks) * gir.block_bits <= gir.delta * n, "advice budget")
    for address in (*gir.addresses, *(p.address for p in gir.predicates)):
        require(len(address) == gir.u, "address length")
        require(all(type(s) is int and 0 <= s < gir.g for s in address), "address label")
    for a in range(gir.u):
        load = Counter(address[a] for address in gir.addresses)
        require(max(load.values(), default=0) <= ceil(Fraction(n, gir.g)) + gir.balance_slack,
                "cluster balance")

    def check_linear(form, size):
        seen = set()
        for i, weight in form:
            require(type(i) is int and 0 <= i < size and i not in seen, "linear index")
            require(type(weight) is int and weight != 0, "nonzero integer weight")
            seen.add(i)

    domains = []
    require(not gir.codebooks or len(gir.codebooks) == len(gir.blocks), "one codebook per block")
    codebooks = gir.codebooks or (None,) * len(gir.blocks)
    rows = tuple(row for block in gir.blocks for row in block)
    for block, codewords in zip(gir.blocks, codebooks):
        box = []
        volume = 1
        variables = set()
        for row in block:
            check_linear(row, n)
            variables.update(i for i, _ in row)
            lo = sum(w for _, w in row if w < 0)
            hi = sum(w for _, w in row if w > 0)
            box.append((lo, hi))
            volume *= hi - lo + 1
        if codewords is not None:
            for word in codewords:
                require(len(word) == len(box) and all(type(v) is int and lo <= v <= hi
                        for v, (lo, hi) in zip(word, box)), "codeword outside box")
            require(len(set(codewords)) == len(codewords), "duplicate advice codeword")
            require((0,) * len(box) in codewords, "codebook must include zero")
            volume = len(codewords)
        require((volume - 1).bit_length() <= gir.block_bits, "encoding domain exceeds block width")
        for a in range(gir.u):
            require(len({gir.addresses[j][a] for j in variables}) <= 2, "advice 2-locality")
        domains.append(AdviceDomain(tuple(box), volume, codewords))

    degree = Counter()
    for p in gir.predicates:
        arity = len(p.variables)
        require(arity <= 3 and len(set(p.variables)) == arity, "predicate degree")
        require(len(p.truth) == 1 << arity and all(type(b) is int and b in (0, 1) for b in p.truth),
                "Boolean truth table")
        require(len(p.decoders) == arity, "one decoder per incidence")
        for j, dec in zip(p.variables, p.decoders):
            require(type(j) is int and 0 <= j < n, "target variable")
            degree[j] += 1
            require(degree[j] <= 3, "variable degree")
            check_linear(dec.hint, len(rows))
            check_linear(dec.reads, n)
            identity = Counter(dict(dec.reads))
            for row_id, weight in dec.hint:
                for k, coefficient in rows[row_id]:
                    identity[k] += weight * coefficient
            identity[j] -= 1
            require(not any(identity.values()), "decoder identity")
            for k, _ in dec.reads:
                reader, source, target = p.address, gir.addresses[k], gir.addresses[j]
                require(sum(x != y for x, y in zip(reader, source)) <= gir.delta * gir.u,
                        "decoder distance")
                require(all(x == y or x == z for x, y, z in zip(source, reader, target)),
                        "decoder 2-locality")
    return tuple(domains)


def advice_vectors(domains):
    # Enumerate the product by mixed radix, keeping only one vector in memory.
    digits = [0] * len(domains)
    while True:
        yield tuple(domain.at(digit) for domain, digit in zip(domains, digits))
        for i in reversed(range(len(domains))):
            if digits[i] + 1 < domains[i].size:
                digits[i] += 1
                break
            digits[i] = 0
        else:
            return


def value(form, assignment):
    return sum(weight * assignment[i] for i, weight in form)


@dataclass
class Work:
    gamma_visits: int = 0
    branches: int = 0
    cluster_assignments: int = 0
    peak_bits: int = 0
    zero_cancellations: Counter = field(default_factory=Counter)


def add(poly, key, coefficient, work, stage):
    if coefficient:
        previous = poly.get(key, 0)
        total = previous + coefficient
        work.peak_bits = max(work.peak_bits, abs(coefficient).bit_length(), abs(total).bit_length())
        if total:
            poly[key] = total
        elif previous:
            del poly[key]
            work.zero_cancellations[stage] += 1


def multiply(left, right, work, stage):
    result = {}
    for x, c in left.items():
        for y, d in right.items():
            add(result, tuple(i + j for i, j in zip(x, y)), c * d, work, stage)
    return result


def prepare_coordinate(gir, a):
    clusters = [[] for _ in range(gir.g)]
    for j, address in enumerate(gir.addresses):
        clusters[address[a]].append(j)
    splits = []
    for block in gir.blocks:
        labels = sorted({gir.addresses[j][a] for row in block for j, _ in row})
        parts = tuple((s, tuple(tuple((j, w) for j, w in row if gir.addresses[j][a] == s)
                               for row in block)) for s in labels)
        splits.append(parts)
    return clusters, splits


def split_checks(splits, eta, gamma, g):
    checks = [[] for _ in range(g)]
    for parts, target, first in zip(splits, eta, gamma):
        second = tuple(x - y for x, y in zip(target, first))
        if parts:
            s, rows = parts[0]
            checks[s].append((rows, first))
            if len(parts) == 2:
                s, rows = parts[1]
                checks[s].append((rows, second))
                continue
        elif any(first):
            return None
        # Missing pieces evaluate to the zero vector.
        if any(second):
            return None
    return checks


def multilinear(truth, arity):
    # Boolean-lattice finite differences give coefficients indexed by subsets.
    coefficients = list(truth)
    for i in range(arity):
        for mask in range(1 << arity):
            if mask & (1 << i):
                coefficients[mask] -= coefficients[mask ^ (1 << i)]
    return tuple((mask, c) for mask, c in enumerate(coefficients) if c)


def prepare_predicates(gir, a, flat_eta):
    prepared = []
    selectable = []
    zero = (0,) * gir.u
    for i, p in enumerate(gir.predicates):
        splits = []
        for k, dec in enumerate(p.decoders):
            local = [(None, zero, value(dec.hint, flat_eta))]
            remote = []
            for j, weight in dec.reads:
                marks = tuple(int(x != y) for x, y in zip(p.address, gir.addresses[j]))
                if marks[a]:
                    remote.append((j, marks[:a] + (0,) + marks[a + 1:], weight))
                else:
                    local.append((j, marks, weight))
            if remote:
                selectable.append((i, k))
            splits.append((local, remote, gir.addresses[p.variables[k]][a]))
        prepared.append((p.address[a], multilinear(p.truth, len(splits)), splits))
    return prepared, selectable


def branch_factors(prepared, selected, g):
    factors = [[] for _ in range(g)]
    for i, (s, coefficients, splits) in enumerate(prepared):
        chosen = 0
        for k, (_, remote, target) in enumerate(splits):
            if (i, k) in selected:
                chosen |= 1 << k
                factors[target].append(((1, (remote,)),))
        # A term contributes iff it contains every selected r. All other factors are l.
        q = tuple((c, tuple(local for k, (local, _, _) in enumerate(splits)
                            if (mask ^ chosen) & (1 << k)))
                  for mask, c in coefficients if (mask & chosen) == chosen)
        factors[s].append(q)
    return factors


def cluster_sum(variables, checks, factors, zero, work):
    total = {}
    for bits in product((0, 1), repeat=len(variables)):
        work.cluster_assignments += 1
        assignment = dict(zip(variables, bits))
        if any(tuple(value(row, assignment) for row in rows) != target for rows, target in checks):
            continue
        term = {zero: 1}
        for factor in factors:
            factor_value = {}
            for coefficient, linears in factor:
                summand = {zero: coefficient}
                for linear in linears:
                    evaluated = {}
                    for j, key, weight in linear:
                        if j is None or assignment[j]:
                            add(evaluated, key, weight, work, "linear")
                    summand = multiply(summand, evaluated, work, "factor")
                for key, c in summand.items():
                    add(factor_value, key, c, work, "factor")
            term = multiply(term, factor_value, work, "cluster_product")
        for key, c in term.items():
            add(total, key, c, work, "cluster_sum")
    return total


def truncate_coordinate(gir, domains, eta, a, kappa, clusters, splits, work):
    zero = (0,) * gir.u
    prepared, selectable = prepare_predicates(gir, a, tuple(v for block in eta for v in block))
    result = {}
    for gamma in advice_vectors(domains):
        work.gamma_visits += 1
        checks = split_checks(splits, eta, gamma, gir.g)
        if checks is None:
            continue
        for size in range(min(kappa, len(selectable)) + 1):
            for chosen in combinations(selectable, size):
                work.branches += 1
                factors = branch_factors(prepared, set(chosen), gir.g)
                branch = {zero: 1}
                for vs, local_checks, local_factors in zip(clusters, checks, factors):
                    subtotal = cluster_sum(vs, local_checks, local_factors, zero, work)
                    branch = multiply(branch, subtotal, work, "branch_product")
                    if not branch:
                        break
                for key, c in branch.items():
                    add(result, key[:a] + (size,) + key[a + 1:], c, work, "truncation")
    return result


def count_from_gir(gir, observe=None):
    """Return the exact count for a valid integer-linear 2-local GIR.

    For each explicit codebook, the caller must ensure that it covers the
    entire image of the corresponding advice block on the Boolean cube.
    This includes every single-cluster contribution, obtained by setting
    variables outside that cluster to zero. Validation checks only codebook
    structure and bit width for explicit codebooks. Omitting a block's
    codebook uses the integer box, which covers its image automatically.

    The optional callback receives each full fiber and its M_a tables.
    """
    domains = validate(gir)
    kappa = int(3 * gir.delta * len(gir.addresses))
    placements = [prepare_coordinate(gir, a) for a in range(gir.u)]
    count = 0
    for eta in advice_vectors(domains):
        work = Work()
        truncations = tuple(truncate_coordinate(gir, domains, eta, a, kappa, *placement, work)
                            for a, placement in enumerate(placements))
        fiber = {}
        for a, table in enumerate(truncations):
            for key, coefficient in table.items():
                owner = next(i for i, power in enumerate(key) if power <= kappa)
                if a == owner:
                    fiber[key] = coefficient
        count += sum(fiber.values())
        if observe is not None:
            observe(eta, fiber, truncations, work)
    return count


def direct_oracle(gir):
    """Enumerate active assignments, expanding in the Boolean vertex basis."""
    rows = [row for block in gir.blocks for row in block]
    active = {j for row in rows for j, _ in row}
    for p in gir.predicates:
        active.update(p.variables)
        for decoder in p.decoders:
            active.update(j for j, _ in decoder.reads)
    free_factor = 1 << (len(gir.addresses) - len(active))
    full = {}
    truth_count = 0

    def multiplied(left, right):
        result = Counter()
        for a, c in left.items():
            for b, d in right.items():
                result[tuple(sorted(a + b))] += c * d
        return result

    for bits in product((0, 1), repeat=len(active)):
        x = dict(zip(sorted(active), bits))
        eta = tuple(tuple(sum(w * x[j] for j, w in row) for row in block) for block in gir.blocks)
        flat = [v for block in eta for v in block]
        term = {(): 1}
        satisfied = True
        for p in gir.predicates:
            satisfied &= p.truth[sum(x[j] << k for k, j in enumerate(p.variables))] == 1
            decodings = []
            for decoder in p.decoders:
                z = Counter({(): sum(w * flat[i] for i, w in decoder.hint)})
                for j, w in decoder.reads:
                    marked = tuple(a for a in range(gir.u) if p.address[a] != gir.addresses[j][a])
                    z[marked] += w * x[j]
                decodings.append(z)
            interpolated = Counter()
            for vertex, bit in enumerate(p.truth):
                if bit:
                    factors = {(): 1}
                    for k, z in enumerate(decodings):
                        if vertex & (1 << k):
                            factor = z
                        else:
                            factor = Counter({key: -c for key, c in z.items()})
                            factor[()] += 1
                        factors = multiplied(factors, factor)
                    interpolated.update(factors)
            term = multiplied(term, interpolated)
        full.setdefault(eta, Counter()).update(term)
        truth_count += satisfied

    expanded = {}
    for eta, poly in full.items():
        expanded[eta] = {}
        for marks, c in poly.items():
            if c:
                powers = Counter(marks)
                expanded[eta][tuple(powers[a] for a in range(gir.u))] = c * free_factor
    return expanded, truth_count * free_factor, len(active)


def fixtures():
    n, g, u = 256, 128, 128
    addresses = [(j // 2,) * u for j in range(n)]
    addresses[1] = (1,) + addresses[1][1:]
    addresses[2] = (0,) + addresses[2][1:]

    def direct(j):
        return Decoder(reads=((j, 1),))

    def marked(j, a):
        address = addresses[j]
        return address[:a] + (address[a] ^ 1,) + address[a + 1:]

    high = [Predicate(marked(j, 0), (j,), (0, 1) if j < 8 else (1, 0), (direct(j),))
            for j in range(2, 9)]
    high.append(Predicate(addresses[1], (0,), (0, 1), (Decoder(((0, 1),), ((1, -1),)),)))
    yield "degree-seven", GIR(Fraction(1, 128), g, u, tuple(addresses), tuple(high),
                              ((((0, 1), (1, 1)),),), 2)

    # Here h=x0-x1. This signed decoder still recovers x0 identically.
    big = (1 << 90) + 3
    signed = Decoder(((0, big),), ((0, 1 - big), (1, big)))
    cancel = (
        Predicate(addresses[1], (0,), (0, 1), (signed,)),
        Predicate(addresses[1], (0,), (1, 0), (signed,)),
        Predicate(addresses[3], (2, 3), (0, 1, 1, 0), (direct(2), direct(3))),
        Predicate(marked(4, 1), (4,), (0, 1), (direct(4),)),
    )
    yield "signed-cancellation", GIR(Fraction(1, 128), g, u, tuple(addresses), cancel,
                                     ((((0, 1), (1, -1)),),), 2)

    # Two blocks, with a correlated two-row box and a constant row.
    vector = GIR(
        Fraction(1, 64), g, u, tuple(addresses),
        (Predicate(addresses[0], (0,), (0, 1), (Decoder(((0, 1),)),)),),
        ((((0, 1),), ((0, -1),)), (((1, 1),), ())), 2,
    )
    yield "vector-blocks", vector
    yield "tight-codebook", replace(vector, delta=Fraction(1, 128), block_bits=1,
                                   codebooks=(((0, 0), (1, -1)), None))


def display_poly(poly):
    return [(tuple((a + 1, d) for a, d in enumerate(key) if d), c) for key, c in sorted(poly.items())]


def verify_fixture(name, gir):
    domains = validate(gir)
    n = len(gir.addresses)
    cutoff = int(3 * gir.delta * n)
    oracle, truth_count, active = direct_oracle(gir)
    seen = set()
    total_tables = 0
    any_exact_cancellation = False
    peak = 0
    print(f"fixture={name} N={n} active={active} free={n - active} g={gir.g} u={gir.u} "
          f"delta={gir.delta} kappa={cutoff} rb={len(gir.blocks) * gir.block_bits} "
          f"boxes={tuple(d.box for d in domains)} domain_sizes={tuple(d.size for d in domains)}")

    def compare(eta, fiber, tables, work):
        nonlocal total_tables, any_exact_cancellation, peak
        seen.add(eta)
        expected = oracle.get(eta, {})
        require(fiber == expected, f"full coefficients at eta={eta}")
        require(len(tables) == gir.u, "number of coordinates")
        for a, table in enumerate(tables):
            require(table == {key: c for key, c in expected.items() if key[a] <= cutoff},
                    f"truncation coefficients at eta={eta}, a={a + 1}")
        total_tables += len(tables)
        peak = max(peak, work.peak_bits)
        any_exact_cancellation |= work.zero_cancellations["cluster_sum"] > 0
        print(f"  eta={eta} reachable={eta in oracle} Phi={display_poly(fiber)} "
              f"fiber_count={sum(fiber.values())}")
        print(f"    M_a_equal={len(tables)} M_1={display_poly(tables[0])} "
              f"gamma_visits={work.gamma_visits} branches={work.branches} "
              f"cluster_assignments={work.cluster_assignments} peak_coeff_bits={work.peak_bits} "
              f"zeros={dict(sorted(work.zero_cancellations.items()))}")
        if name == "degree-seven" and eta == ((1,),):
            high = (7,) + (0,) * (gir.u - 1)
            low = (6,) + (0,) * (gir.u - 1)
            require(fiber == {low: 1 << 248, high: -(1 << 247)}, "signed degree-six/seven witness")
            for key in (low, high):
                copies = [a + 1 for a, table in enumerate(tables) if key in table]
                owner = next(a + 1 for a, power in enumerate(key) if power <= cutoff)
                require(len(copies) == gir.u - int(key == high) and owner == copies[0], "copies/owner")
                print(f"    degree={key[0]} copies={len(copies)} in_M_1={key in tables[0]} "
                      f"coefficient_from_M_2={tables[1][key]} owner={owner} "
                      f"coefficient_once={fiber[key]}")
            clusters, splits = prepare_coordinate(gir, 0)
            sizes = []
            for gamma in advice_vectors(domains):
                checks = split_checks(splits, eta, gamma, gir.g)
                local_sizes = tuple(cluster_sum(clusters[s], checks[s], [], (0,) * gir.u, Work())
                                    .get((0,) * gir.u, 0) for s in (0, 1))
                sizes.append(local_sizes)
                print(f"    a=1 eta={eta} gamma={gamma} local_fiber_sizes={local_sizes}")
            require(sizes == [(2, 2), (2, 2), (0, 0)], "nontrivial two-cluster split")
            naive = sum(sum(table.values()) for table in tables)
            require(naive != sum(fiber.values()), "naive truncation sum must differ")
            print(f"    naive_M_a_sum={naive} reconstructed_sum={sum(fiber.values())}")
        if name == "signed-cancellation" and eta == ((1,),):
            require(bool(fiber) and not sum(fiber.values()), "nonempty zero-count fiber")
            require(any(c < 0 for c in fiber.values()), "negative coefficient")
            require(all(key[1] == 1 for key in fiber), "second coordinate marking")

    count = count_from_gir(gir, compare)
    require(set(oracle) <= seen, "all reachable eta must be enumerated")
    require(count == truth_count, "direct Boolean count")
    if name == "degree-seven":
        require(count == 1 << 248, "closed-form count")
    if name == "signed-cancellation":
        require(count == 0 and peak > 256 and any_exact_cancellation, "zero/cancellation/bit witness")
    if name == "vector-blocks":
        require(len(seen) == 8 and len(oracle) == 4 and count == 1 << 255, "vector and unreachable eta")
    if name == "tight-codebook":
        require(len(seen) == 4 and len(oracle) == 4 and count == 1 << 255, "tight codebook")
    print(f"  verified eta={len(seen)} M_a_tables={total_tables} count={count} "
          f"direct_count={truth_count} peak_coeff_bits={peak}")


def verify_rejections(gir):
    first, *rest = gir.predicates
    last = rest[-1]
    wrong_identity = replace(last, decoders=(Decoder(((0, 1),), ((1, 1),)),))
    too_far = replace(first, address=(first.address[0], first.address[1] ^ 1) + first.address[2:])
    # Reading x1 is now close but in the third cluster, distinct from predicate and x0.
    bad_locality = replace(last, address=(2,) + last.address[1:])
    controls = (
        (replace(gir, delta=Fraction(1, 129)), "advice budget"),
        (replace(gir, block_bits=1), "encoding domain exceeds block width"),
        (replace(gir, addresses=(gir.addresses[1],) + gir.addresses[1:]), "cluster balance"),
        (replace(gir, predicates=(too_far, *rest)), "decoder distance"),
        (replace(gir, predicates=(*gir.predicates[:-1], wrong_identity)), "decoder identity"),
        (replace(gir, predicates=(*gir.predicates[:-1], bad_locality)), "decoder 2-locality"),
        (replace(gir, blocks=((((0, 1), (1, 1), (4, 1)),),)), "advice 2-locality"),
        (replace(gir, predicates=(first,) * 4), "variable degree"),
        (replace(gir, codebooks=(((0,), (0,), (1,)),)), "duplicate advice codeword"),
        (replace(gir, codebooks=(((1,), (2,)),)), "codebook must include zero"),
    )
    for invalid, reason in controls:
        try:
            count_from_gir(invalid)
        except ValueError as error:
            require(str(error) == reason, f"wrong rejection: {error}")
        else:
            raise ValueError(f"invalid GIR accepted: {reason}")
        print(f"rejected {reason}")


def main():
    cases = tuple(fixtures())
    delta, g, epsilon = cases[0][1].delta, cases[0][1].g, Fraction(1, 2)
    exponent_bound = 2 * delta + 1 / g + 3 * delta * log2(e / delta)
    require(exponent_bound < epsilon, "fixed-epsilon parameter check")
    print(f"fixed epsilon={epsilon} delta={delta} g={g} exponent_bound={exponent_bound:.6f}")
    for name, gir in cases:
        bound = 2 * gir.delta + 1 / gir.g + 3 * gir.delta * log2(e / gir.delta)
        require(bound < epsilon, "fixture exceeds fixed-epsilon parameter budget")
        verify_fixture(name, gir)
    verify_rejections(cases[0][1])
    print("PASS")


if __name__ == "__main__":
    main()
