# Public distribution progress

Dates use Asia/Shanghai. This file is the entry point for public maintenance.

## 2026-12-11 — Finite negation replay and dependency limits

- Added a self-contained Section 6 replay and a separately authored finite
  checker for the fixed TR26-354 construction. Both cover n=7 and 15; the
  first also checks 511 sorted-input complement states with explicit DAG costs.
- Rewrote the sparse-length quantifier, gate model, graph projection, and
  Fisch−1 existence boundary. The asymptotic lower bound is a cited restricted
  circuit result, rather than a consequence of the finite computations.
- Recorded the withdrawal of an unsupported BM25 parameter derivation and
  the limited acceptance of the revised partial dependency audit. Markov's
  original proof, external cores, the current online version, and the complete
  converter remain unverified. No general P versus NP result is claimed.
- Selected seven fixed-source files with exact hashes and retained all other
  baseline and recent material in the local backlog. The full-source review
  remains pending and the chronological watermark remains unset.

## 2026-12-10 — Boolean point-value representation example

- Added a fixed three-block example where two formal polynomials agree on all
  4,096 Boolean inputs but differ in a specified block-linear projection and
  degree-at-most-three truncation. The finite replay checks point values and
  formal monomial projections separately.
- Rewrote the scope for this distribution and retained the distinction between
  the cited arithmetic-circuit claim, this finite computation, and the
  project's source review. This example does not establish a general Boolean
  conversion barrier or a P versus NP result.
- Fixed source hashes and transformations are recorded in provenance. Earlier
  unselected source material and changes to a previously selected source
  fingerprint remain on the local review backlog; the chronological review
  watermark remains unset.

## 2026-12-09 — Mazor–Pass module reproductions

- Added reviewed, self-contained notes and fixed-source script exports for
  the Appendix A sparsification routine and the integer-linear §4 GIR counter,
  with public reproduction commands in `docs/REPRODUCING.md`.
- Preserved the distinction between OR-equivalent leaves and additive counts,
  the bounded-occurrence counting reduction, and the counter's explicit
  integer-linear input contract.
- Reported actual finite reproduction and independent project review while
  leaving the unimplemented §4–§5 end-to-end chain and the general Boolean
  P versus NP question open.
- Both selected scripts and both reader notes are fingerprinted by source
  commit and SHA-256. The full module fixtures are included in the release
  validator. The GIR module begins from a supplied GIR and does not reproduce
  the paper's graph-to-GIR construction. Earlier selections and the incomplete
  source-review backlog remain in force.

The source snapshot, transformations, and release check results are recorded
in provenance. The archived paper was used because the ECCC endpoint could not
be reached during this review; no claim is made that it is the latest version.

## 2026-12-08 — Exact-projection representation boundary

- Added a self-contained majority-closure proof: preserving every model of
  q disjoint even-parity triples by exact source projection forces deletion
  2-CNF backdoor size at least q, regardless of auxiliary extensions.
- Separated the sharp bound from the specified OR-chain size 2q and from
  arbitrary nonlinear decoding or retaining only one source witness.
- Selected the standalone one-block semantic checker and reproduced its
  2048 target assignments, two minimum backdoors, and eight cofactors.
- Retained the two earlier fixed selections and verified all 20 recorded
  source fingerprints. Other additions and baseline material remain subject
  to separate review; this selection is not a complete source audit.

The written proof, finite reproduction, and prior project-internal independent
automated review are distinct evidence. No external peer review, formal kernel
verification, comprehensive novelty judgment, or general P versus NP result
is claimed. Exact source hashes and actual checks are recorded in provenance.

## 2026-12-07 — Affine structure and conditional SAT search

- Added a self-contained majority-block reduction: width-six CNF SAT remains
  NP-hard with an EMPTY-or-full-affine-hull promise. Larger blocks preserve
  full hull under bounded coordinate restrictions, with the sharp threshold
  separated from the threshold for SAT equivalence alone.
- Added the conditional fresh affine-candidate list search theorem, its exact
  uniform generator hypothesis, polynomial cost account, and failure examples.
  No general polynomial list generator has been implemented.
- Included both standalone finite checkers and regenerated their reports in
  the public package. The search report's deliberate invalid-assumption
  rejection and exponential test oracle are explicitly distinguished from
  correct runs under the theorem's hypothesis.
- Two independent automated mathematical reviews checked the fixed source
  proofs. Public code reading, finite reproduction, and packaging checks are
  separate evidence; no external peer review or formal replay is claimed.
- Added original-source references and removed internal workflow details from
  the selected proof notes. No source PDFs or source history are included.

Selection fingerprints, transformations, and actual checks are recorded in
`provenance/source-manifest.json` and `provenance/validation.json`. These
selected additions do not imply that all other research has been reviewed.
The general P versus NP question remains unresolved by this project.

## 2026-12-04 — Initial selected release

- Established an independent public distribution for GitHub owner `liutingqiu`.
- Selected fixed Q1 and Q2 materials; source fingerprints and transformations
  are recorded in `provenance/source-manifest.json`.
- Added reader-facing definitions, status, references, reproduction commands,
  rights information, publication policy, and automated verification.
- Added explicit public-file review and scans of files, history, metadata, and
  the push destination. Local configuration and review backlog stay outside Git.
- Verification evidence is recorded in `provenance/validation.json` and the
  Q1/Q2 reports. Final upload identity and CI status are established by Git and
  remote checks, rather than embedding a self-changing commit hash here.

Initial local reproduction passed: byte-identical Q1 regeneration, all 530
candidate checks, six optimal encoders, seven malformed-certificate rejections,
both Q2 finite audits, six publication-guard tests, and the document/integrity
checks. An additional independent automated source review confirmed the core
arguments and prompted clarifications on the average-bound and marker scopes.

The owner authorized daily public review at 16:00 Asia/Shanghai, following the
same curated publication pattern as the owner's other mathematical projects.
No qualifying change requires an empty commit. Pending extensions and earlier
unselected material must remain in the local review backlog until examined.

Next maintenance: read this file and the publication policy, inspect the last
24 hours plus retained pending items read-only, select fixed eligible material,
validate and sanitize it, update provenance, and perform a normal public push.

The general P versus NP question remains unresolved by this project.
