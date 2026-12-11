# P versus NP: selected research notes and exact checks

[中文说明](README.zh-CN.md) · [Results and limitations](docs/STATUS.md) ·
[Reproduce the checks](docs/REPRODUCING.md) · [References](docs/REFERENCES.md)

This repository publishes selected questions about information retrieval,
polynomial decoding, and affine structure in SAT. **It does not resolve P versus
NP, prove a general circuit lower bound, or supply an improved SAT algorithm.**
Both possible answers to the general P versus NP question remain open within
this project.

## Included results

| Question | Result | Evidence |
| --- | --- | --- |
| Q1: fixed integer fitting matrices with separately encoded rows | All 530 normalized candidates checked; optimal costs are 70 and 252 bits for k = 4 and 5 | Exact certificate, verifier independent of the generator, seven rejection checks, and an elementary all-k ≥ 4 proof for the specified cost |
| Q2: rational polynomial decoding after binary linear advice | Exact minimum degree on each nonempty advice fiber; r(d + 1) ≥ L | Written character proof and rational evaluation checks |
| Q2: middle-layer address weights | Average normalized weighted degree ≥ max(0, 1 − 2r/L) | Written projection proof, exhaustive length-six row-space checks, and selected fiber evaluations |
| Majority-block SAT reduction | Width-six CNF SAT remains NP-hard under the EMPTY-or-full-affine-hull promise; larger blocks preserve full hull under bounded coordinate restrictions | Self-contained reduction, written proof, and exact finite checks |
| Fresh affine-candidate lists | A uniform polynomial-time generator with the specified good-candidate guarantee would yield polynomial-time SAT search | Conditional proof, explicit failure examples, and finite checks using an exponential test oracle; no general generator is implemented |
| Mazor–Pass Appendix A and §6 modules | Fixed-source sparsification and bounded-occurrence interfaces | A full finite 19-leaf trajectory and direct OR-semantics checks on a 16-variable instance |
| Mazor–Pass §4 counting interface | Exact integer-linear counting from supplied 2-local GIR inputs | Four finite fixtures, direct assignment enumeration, 2,304 truncated tables, and ten rejected invalid inputs |
| Boolean point-value representation boundary | A fixed three-block example has identical Boolean values but different formal block-linear and low-degree parts | Exact replay over all 4,096 assignments; this does not establish a general conversion barrier |
| TR26-354 finite negation construction | Sparse-length scope, fixed graph restrictions and sorted-complement DAG costs | Two separately authored finite programs; partial dependency review retains external cores and the full converter as unverified |

Start with the [Q1 definition](research/first-question.zh-CN.md),
[Q1 result](research/q1/result.zh-CN.md),
[Q2 degree formula](research/q2/degree-tradeoff.zh-CN.md), and
[Q2 projection bound](research/q2/geometric-obstruction.zh-CN.md).
The [majority-block reduction](research/candidate-screening/affine-hull-lift.zh-CN.md)
and [conditional candidate-list search](research/candidate-screening/candidate-hull-search.zh-CN.md)
explain what affine hulls do and do not provide for general SAT.
The [Boolean point-value example](research/arithmetic-boolean/boolean-fiber.zh-CN.md)
records a finite distinction between Boolean values and formal polynomial parts.
The [finite negation note](research/negation-bounds/finite-negation.zh-CN.md)
separates the cited restricted lower bound from finite checks and records a
withdrawn unsupported dependency derivation.
Detailed proof notes are currently in Chinese.

```bash
python3 -B scripts/validate_release.py
```

Python 3.11 or newer, its standard library, and system IANA timezone data are sufficient. The command
regenerates and compares the Q1 certificate, verifies it, runs the malformed
certificate checks, both Q2 audits, both affine-structure audits, and checks the public package. It writes
fresh evidence reports; it does not execute any downloaded research code.

The mathematical proofs and the small computations have different scopes.
The Q2 scripts share evaluation helpers. The affine-search test oracle scans
truth tables and is not a polynomial-time candidate generator. There is no Lean formalization in
this release, and project-internal automated review is not external peer review.
Classical spectral, character, and projection methods are attributed in the
[references](docs/REFERENCES.md); no priority or originality claim is made.
The selected Mazor–Pass modules do not reproduce the full Sections 4–5
algorithm chain or a SAT/ETH conclusion. The counting module starts from a
supplied GIR instance.

This is a curated distribution with independent history. Publication records
identify fixed source snapshots and selected-file hashes without importing
internal research logs. A daily review at 16:00 Asia/Shanghai selects eligible
updates and retains unresolved items for later review. See the
[publication policy](docs/PUBLICATION_POLICY.md), [progress](PROGRESS.md), and
[publication log](provenance/PUBLICATION_LOG.md).

Published by the GitHub owner [liutingqiu](https://github.com/liutingqiu).
Public availability does not itself grant an open-source license; see
[rights and attribution](docs/RIGHTS.md).
