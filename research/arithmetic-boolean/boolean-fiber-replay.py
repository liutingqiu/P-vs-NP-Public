"""Replay Anthropic's fixed f_{3,1} Boolean-fiber representation example."""

from itertools import product


def network_terms():
    # A variable (a, rho) selects the two incident edge bits at vertex a.
    # p, q, r are the bits on edges 12, 13, 23, respectively.
    return {
        ((1, (p, q)), (2, (p, r)), (3, (q, r))): 1
        for p, q, r in product((0, 1), repeat=3)
    }


def monomial_mask(monomial, variable_masks):
    mask = 0
    for variable in monomial:
        mask |= variable_masks[variable]
    return mask


def cube_table(terms, variable_masks):
    monomials = [
        (monomial_mask(monomial, variable_masks), coefficient)
        for monomial, coefficient in terms.items()
    ]
    return [
        sum(coefficient for mask, coefficient in monomials if assignment & mask == mask)
        for assignment in range(1 << len(variable_masks))
    ]


def block_linear_part(terms):
    # E.4 keeps monomials of degree exactly one in each whole block.
    return {
        monomial: coefficient
        for monomial, coefficient in terms.items()
        if sorted(block for block, _ in monomial) == [1, 2, 3] and coefficient
    }


def low_degree_part(terms, cutoff):
    return {
        monomial: coefficient
        for monomial, coefficient in terms.items()
        if len(monomial) <= cutoff and coefficient
    }


def main():
    variables = [
        (block, bits)
        for block in (1, 2, 3)
        for bits in product((0, 1), repeat=2)
    ]
    variable_masks = {variable: 1 << index for index, variable in enumerate(variables)}
    x1, x2, x3 = ((block, (0, 0)) for block in (1, 2, 3))
    target = (x1, x2, x3)

    original = network_terms()
    # Section 2.5 numbers the first variable in each block x_{a,1}.
    perturbed = original.copy()
    perturbed[(x1, x1, x2, x3)] = 1
    perturbed[target] -= 1
    del perturbed[target]

    original_table = cube_table(original, variable_masks)
    perturbed_table = cube_table(perturbed, variable_masks)
    unequal = sum(a != b for a, b in zip(original_table, perturbed_table))
    assert len(original_table) == len(perturbed_table) == 4096
    assert unequal == 0

    original_block = block_linear_part(original)
    perturbed_block = block_linear_part(perturbed)
    assert original_block == low_degree_part(original, 3)
    assert perturbed_block == low_degree_part(perturbed, 3)
    assert original_block == perturbed_block | {target: 1}
    assert target not in perturbed_block

    print("source=Anthropic vp-vnp paper.pdf §2.5, Appendix E.2 and Lemma E.4")
    print(f"k=3 ell=1 variables={len(variables)} boolean_assignments={len(original_table)}")
    print(f"unequal_integer_cube_values={unequal} maximum_cube_value={max(original_table)}")
    print(f"block_linear_terms={len(original_block)} -> {len(perturbed_block)}")
    print(f"x1,00*x2,00*x3,00_coefficient={original_block[target]} -> "
          f"{perturbed_block.get(target, 0)} over Z and modulo 2")
    print("degree_at_most_3_has_the_same_coefficient_change")


if __name__ == "__main__":
    main()
