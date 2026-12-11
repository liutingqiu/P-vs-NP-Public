# Verification status and limitations

Initial selected snapshot: 2026-12-04, Asia/Shanghai.
Affine-structure selection added: 2026-12-07, Asia/Shanghai.
Exact-projection selection added: 2026-12-08, Asia/Shanghai.
Mazor–Pass module reproductions added: 2026-12-09, Asia/Shanghai.
Boolean point-value representation example added: 2026-12-10, Asia/Shanghai.
Finite negation replay and dependency limits added: 2026-12-11, Asia/Shanghai.
**This project has not resolved the general P versus NP question.**

## Q1: exact integer coding problem

The database has L = binom(2k,k) bits. The fitting matrix is
M = b_k I + b_0 C + b_1 G_1 over the rationals, with separately fixed-length
encoded integer output rows. The finite search uses k in {4,5},
1 ≤ b_k ≤ 4, −4 ≤ b_0,b_1 ≤ 4, and coprime coefficients.

For each k, all 265 normalized triples are certified. The minimum costs are
70 and 252 bits; all minimizers are I, I−C, and I+C. Among b_1 ≠ 0 candidates,
the exact minima are 110 and 435 bits. An elementary principal-submatrix and
complement-block argument establishes B ≥ L for every k ≥ 4 in the stated
integer row-cost model, including unrestricted integer coefficient magnitudes.

The certificate verifier checks the actual matrices, basis eigenvector
equations, a nonzero determinant modulo 101, full parameter coverage, exact
costs, and all optimal AH = M factorizations. The modular determinant proves
invertibility over the rationals; it is not a substitution of finite-field
rank for rational rank. Seven malformed certificates must be rejected.

The model excludes joint message compression, asymmetric matrices, nonlinear
advice, and finite-field bit costs. Those restrictions are essential. The
result is not an unrestricted information-theoretic lower bound.

## Q2: local polynomial decoding

For binary linear advice with row space W, each nonempty advice fiber has
minimum rational polynomial decoding degree

```text
min {|T| : T is an allowed remote-coordinate set and e_i + 1_T belongs to W}.
```

If no such T exists, remote data cannot determine the target on that fiber.
Constants and zero polynomials have degree zero. If every target has a
decoder of degree at most d and the advice rank is r, then r(d+1) ≥ L.

For middle-layer addresses and weight 2|S ∩ T|, the average minimum degree
divided by 2k is at least max(0,1−2r/L). An active-coordinate variant replaces
2k by the number of common fixed active coordinates. The statement is an
average bound; it is not the same lower bound separately for every target.

Finite checks cover all 90 binary row spaces of lengths at most four and
10,483 fiber/target/allowed-set cases, plus parity-block examples. The geometry
audit covers all 2,825 row spaces of length six, 21,280 recoverable active-set
cases, and 444 selected rational-evaluation checks. The geometry audit reuses
evaluation helpers from the degree audit. These are not two fully independent
implementations, nor do finite checks prove the all-length statements.

## Affine structure in SAT

An explicit majority-block substitution reduces general 3-CNF SAT to
width-at-most-six CNF whose solution set is either EMPTY or has full affine
hull over GF(2). For a block of 2r+1 bits, any simultaneous restriction fixing
at most r−1 coordinates per block preserves SAT equivalence and the full-hull
property of nonempty solution sets. This full-hull threshold is sharp; SAT
equivalence alone still holds through r fixed coordinates per block. Taking
r = ceil(log2(n+1)) keeps the construction uniformly polynomial while allowing
a growing number of restrictions, with logarithmic rather than fixed width.

The finite majority audit covers 522 canonical CNFs at r=1 and n=0..2,
seven r=2 examples, 68,770 complete pointwise comparisons, and 946 single-block
restrictions with 1,892 fiber-rank checks. It does not exhaust Cartesian
products of restrictions across multiple blocks. The all-size statements
depend on the written center-and-unit-flip proof.

A separate conditional theorem assumes one uniform deterministic polynomial
list generator for every current circuit, including circuits after parity
cuts. On SAT inputs, at least one candidate A must lie inside the true hull
and intersect the actual models. Low-dimensional enumeration and a
deterministically chosen parity then find a model within at most m+1 rounds.
The existence of such a generator is equivalent to P=NP. No general generator
is supplied, and the theorem does not prove P=NP.

The finite search audit uses exponential truth-table oracles: all 278 Boolean
functions on m=0..3 inputs under two policies, eight m=4/5 examples, and explicit
controls. Its 567 search calls include one deliberate false rejection under
a violated hypothesis. There are 563 independent prefix-completion comparisons
and 463 strict true-hull drops in valid SAT runs. Internal hull/basis helpers
are shared within that checker; the prefix reference counts use direct mask
enumeration. Neither affine checker imports Q1/Q2 helpers.

Proofs, failure examples, exact scope, and independent automated mathematical
review are in [the majority note](../research/candidate-screening/affine-hull-lift.zh-CN.md),
[the conditional search note](../research/candidate-screening/candidate-hull-search.zh-CN.md),
and [the review record](../research/candidate-screening/review.zh-CN.md).

## Exact source projection and 2-CNF

For q disjoint three-bit even-parity blocks, every CNF extension whose source
projection preserves all source models has deletion 2-CNF backdoor size at
least q. The source formula itself attains q; the specified OR-chain encoding
has size 2q under the fixed syntactic deletion definition. The proof uses
majority closure and a bound on each branch image, with arbitrary auxiliary
variables and possibly nonunique extensions.

This excludes a common logarithmic backdoor budget for polynomial-length
exact-projection extensions of that family. It allows arbitrary nonlinear
decoders and transformations retaining only one source witness. The family
itself is easy; no SAT running-time bound follows. The independently authored
finite checker covers q=1 only: 8 source assignments, 2048 target assignments,
two minimum backdoors, and eight cofactors. The all-q result relies on the
[written proof](../research/candidate-screening/exact-projection-2cnf.zh-CN.md).
Source review is project-internal automated review, followed by separate
public proof reading and finite reproduction; no external or formal review
is claimed.

## Mazor–Pass module reproductions

The [3-CNF sparsification replay](../research/mazor-pass/sparsification.zh-CN.md)
checks OR-equivalence across 65,536 assignments on one complete 19-leaf
trajectory and checks the separate bounded-occurrence counting reduction.
The [GIR counting replay](../research/mazor-pass/gir-counting.zh-CN.md)
compares 2,304 truncated coefficient tables with direct enumeration on four
fixtures for supplied integer-linear 2-local GIRs. The bound of the reproduction
is the fixed-input interface. The graph-to-GIR construction, its uniform
parameters, and the complete Sections 4–5 algorithm remain outside the verified
scope. The selected evidence leaves the ETH and general P versus NP questions
open.

## Boolean point values and formal polynomial parts

For the fixed three-block network polynomial in
[`boolean-fiber.zh-CN.md`](../research/arithmetic-boolean/boolean-fiber.zh-CN.md),
adding `(x₁²−x₁)x₂x₃` preserves all 4,096 Boolean evaluations while changing
the coefficient of `x₁x₂x₃` in both the block-linear projection and the
degree-at-most-three truncation from 1 to 0. The standalone replay enumerates
the complete Boolean cube and separately computes these formal projections.
This is one finite representation example; it does not show that every
possible Boolean-to-arithmetic conversion fails or that any general conversion
is impossible. The cited paper's general lower-bound claims and formal proof
are not independently replayed here.

## Finite negation replay and dependency limits

The [TR26-354 selection](../research/negation-bounds/finite-negation.zh-CN.md)
defines a single-output shared AND₂/OR₂/NOT₁ DAG with all NOT gates counted.
Its finite programs separately check the n=7 and 15 construction, descent
counts, and graph restrictions; the main replay also checks rank/T/G
reconstruction and 511 sorted-input complement states. The second checker
is independently authored and does not import the first. Their overlapping
coverage is not added together.

The fixed paper's asymptotic lower bound is cited only at sufficiently large
admissible lengths n=2^m−1. Other lengths are constant zero. It depends on
external results; the finite programs do not certify it. The revised partial
dependency audit withdrew an unsupported BM25 parameter derivation and retains
the published corollary as an external dependency. Its limited project-internal
review does not certify the sunflower core, a common varying-parameter gamma
condition, Markov's original proof, the current online version, or the full
general circuit converter.

The Fisch−1 statement concerns existence of a single-output NP family whose
restricted complexity is finite at every length but has no uniform polynomial
bound. It is not an established lower bound for the fixed explicit family.
No new general circuit lower bound, SAT time bound, or P versus NP solution
follows from this selection.

## Review and open boundaries

The selected notes record project-internal independent automated review.
The public copy is revalidated separately. Neither process is external peer
review or a formal proof of the Python implementation. There is no Lean proof
or third-party formal-proof replay in this release.

The character and projection statements concern the specified local decoding
model. They do not establish the degree of a final counting polynomial after
variable identifications, predicate products, and global cancellation. They do
not exclude all finite-field algorithms or imply a SAT running-time bound.
Further research outside this fixed selection is not endorsed by this release.

Classical methods are cited in `REFERENCES.md`. No comprehensive originality
review, general complexity separation, or endorsement of an entire cited
preprint is claimed.
