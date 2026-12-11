# Reproducing the public checks

The exact-projection selection additionally runs
`python3 -B scripts/check_or_chain_semantics.py`. It exhausts one three-bit
parity block and its 11-variable OR-chain target, including all minimum
deletion backdoors and their cofactors. Its scope is q=1; the all-q bound
depends on the written majority-closure proof. This checker is also included
in the release validator below. Assertions must remain enabled.

The selected Mazor–Pass modules can be run directly:

```bash
python3 -B research/mazor-pass/sparsification-replay.py
python3 -B research/mazor-pass/gir-counting-replay.py
```

These are finite reproductions of an Appendix A/Section 6 sparsification
trajectory and a Section 4 integer-linear GIR interface. The latter accepts a
GIR and does not construct one from a graph. Neither command reproduces the
paper's complete Section 4–5 algorithm chain. The fixed source, module
boundaries, and observed finite cases are described in the corresponding
Mazor–Pass notes and `provenance/source-manifest.json`. The release validator
reruns both selected modules.

The Boolean point-value example can be reproduced with:

```bash
python3 -B research/arithmetic-boolean/boolean-fiber-replay.py
```

It exhausts the 12-variable Boolean cube, then checks the formal block-linear
projection and degree-at-most-three truncation. This verifies the one fixed
example only; the proof notes distinguish the written source claim from this
finite computation.

Use Python 3.11 or newer with its standard library and system IANA timezone
data including Asia/Shanghai. This is available on the tested Linux environment
and GitHub's Ubuntu runner. The mathematical programs require no external
Python packages, network access, archived paper files, or theorem prover.

The finite negation selection has two separately executed programs:

```bash
python3 -B research/negation-bounds/finite-replay.py
python3 -B research/negation-bounds/independent-check.py
```

They check the specified n=7/15 instances, graph projections, and parameter
identities. The first additionally checks rank/T/G formulas and 511 sorted
complement inputs using an explicit DAG. The second imports neither the first
nor its fixtures. Their overlapping coverage is not additive. Neither proves
the cited asymptotic lower bound, external theorem cores, or the complete
general converter. The note records the withdrawn unsupported parameter
derivation and the remaining dependency limits.

```bash
git clone https://github.com/liutingqiu/P-vs-NP-Public.git
cd P-vs-NP-Public
python3 -B scripts/validate_release.py
```

The release command performs these checks in order:

1. Generate the Q1 certificate into ignored `.artifacts/` and compare its exact
   bytes with `research/q1/certificate.json`.
2. Run `scripts/verify_q1.py`, which does not import the generator. Check all
   530 candidates and six optimal encoder factorizations.
3. Run `scripts/check_q1_rejections.py`; all seven malformed copies must fail.
4. Run `scripts/check_binary_fiber_degree.py` with rational evaluation columns.
5. Run `scripts/check_binary_geometric_obstruction.py` with exhaustive small
   row spaces and selected weighted fiber evaluations.
6. Run `scripts/check_affine_hull_lift.py` for majority substitution, full-hull
   certificates, single-block restrictions, and five negative controls.
7. Run `scripts/check_candidate_hull_search.py` for finite fresh-list search,
   exact Gaussian prefix counts, and explicit invalid-assumption examples.
8. Run the one-block OR-chain checker, both Mazor–Pass module reproductions,
   the Boolean point-value finite replay, and both finite negation programs.
9. Run publication-guard tests and `scripts/check_workspace.py` for document
   links, source labels, Python syntax, JSON, and unchanged selected-source hashes.
10. Write `provenance/validation.json` with commands, source fingerprints, and
   explicit evidence limits, then scan the public files and reachable history.

The mathematical scripts write refreshed reports under `research/q1/`,
`research/q2/`, and `research/candidate-screening/`. The release validator also writes `provenance/validation.json`;
logs and the regenerated certificate stay in ignored `.artifacts/`.
Timestamps will differ between runs. The generator's certificate bytes must
match exactly. Do not run Python with `-O`, which disables assertions used by
the finite audits.

Individual checks can also be run directly:

```bash
python3 -B scripts/verify_q1.py
python3 -B scripts/check_q1_rejections.py
python3 -B scripts/check_binary_fiber_degree.py
python3 -B scripts/check_binary_geometric_obstruction.py
python3 -B scripts/check_affine_hull_lift.py
python3 -B scripts/check_candidate_hull_search.py
python3 -B research/arithmetic-boolean/boolean-fiber-replay.py
python3 -B scripts/check_workspace.py
python3 -B scripts/check_publication.py
```

The Q1 rational rank proof uses a checked integer eigenbasis. The Q2 audit
observes small-case degrees by exact rational elimination; its all-length
conclusions rely on the written proofs. A passing release command is not a
general P versus NP proof or a formal verification of the checker.

The majority audit checks exact pointwise CNF substitution and center/unit
certificates, preserving EMPTY separately from a singleton. Its restriction
enumeration is per single block, not all combinations across multiple blocks.
The candidate-list audit covers 278 small Boolean functions under two policies
and selected controls. Its list oracle scans truth tables exponentially; it
does not implement the polynomial generator assumed by the theorem. A deliberate
false rejection under an invalid assumption is part of the reported 567 search
calls. Its mask-call count also includes an unused final mask on some UNSAT
runs. The Gaussian completion algorithm is compared with separate direct mask
enumeration. See each proof and JSON report for the exact evidence boundary.

GitHub Actions runs the same release command on Python 3.12. Publication
scanning examines committed history as well as files; local publisher hooks
add a destination and branch check. Those hooks and private review receipts
are local configuration and are not part of the mathematical evidence.
