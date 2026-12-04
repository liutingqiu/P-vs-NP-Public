# Verification status and limitations

Initial selected snapshot: 2026-12-04, Asia/Shanghai.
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

## Review and open boundaries

Source Q1 and Q2 notes record project-internal independent automated review.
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
