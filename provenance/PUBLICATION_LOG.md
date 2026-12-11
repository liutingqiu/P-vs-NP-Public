# Publication log

## 2026-12-11 — Finite negation replay and partial dependency review

Selected the TR26-354 finite replay, independently authored checker, and
reader-facing mathematical scope from fixed source snapshot
`b434bc8ba21d9fc424b4e7abf4f5544e29eab189`. Selected the revised partial
dependency audit and its existing project-internal independent automated
review from `6f188b3765591bf543278536e48603f8adf1c31a`. Seven source-file
hashes, transformations, and three non-redistributed paper fingerprints are
recorded in [source-manifest.json](source-manifest.json).

The new note preserves the single-output shared DAG model, all NOT costs,
ordinary bit encoding, sparse admissible lengths, external theorem dependence,
and the exact Fisch−1 existence quantifier. It records the withdrawal of an
unsupported BM25 asymptotic derivation; the revised audit cites the published
corollary without claiming independent certification of its core or common
gamma condition. Markov's original proof and the online current version remain
unknown. The complete general converter has not been implemented or verified.

Public maintenance read the selected source files and specified fixed-paper
passages, replayed both source programs separately, and matched the author's
frozen stdout. The public adaptation removes its archive-ledger/PDF precondition
and changes two output labels; mathematical computation is retained. The
independent checker is byte-identical. The source dependency-parameter replay
also matched its frozen stdout, but is not exported or counted as asymptotic
evidence. Both selected public programs are included in the release validator;
actual outcomes are in [validation.json](validation.json).

Finite n=7/15 descent, rank, reconstruction, projection and sorted-complement
checks do not prove the cited all-size lower bound, NP-completeness, or the
general converter. Existing independent automated review, public code reading,
and actual finite reproduction are separate evidence. No external peer review,
formal kernel replay, novelty judgment, general separation or new SAT time
bound is claimed. All other unselected material and changed reference bytes
remain on the local review backlog; the chronological watermark stays unset.
Final remote and workflow outcomes remain in local Git metadata.

## 2026-12-10 — Boolean point-value representation example

Selected one finite example and its standalone replay from fixed source
snapshot `4842405cadd4924a94d4cec8a0165437b4089c7d`. The rewritten note states
the three-block polynomial, exact perturbation, and limits of the example; the
script's source fingerprint and transformation are in
[source-manifest.json](source-manifest.json). The cited fixed paper is linked
at its original location and is not redistributed.

The replay exhausts all 4,096 Boolean assignments and separately computes the
block-linear projection and degree-at-most-three truncation. The point values
agree, while the specified coefficient changes from 1 to 0. This finite result
does not imply that a general conversion is impossible, establish a new SAT
time bound, or resolve P versus NP. Public source reading, finite computation,
and any project-internal automated review are distinct evidence; no external
peer review or Lean kernel replay is claimed.

Unselected baseline material and the changed fingerprint of a previously
selected reference entry remain in the local review backlog. The full-source
review flag remains pending and no chronological source-review watermark is
claimed. Final remote and workflow outcomes are held in local metadata.

## 2026-12-09 — Mazor–Pass module reproductions

Selected two fixed-source implementations and rewrote their reader-facing
scope from source snapshot `e343e33b4abad821e6ddd5ad032bf0529e14f50c` for the
GIR counter and `360bd638498af74c714b9b9a1df44082787d884c` for sparsification.
The script edits cover public usage examples, citations, and an output label.
All transformations and fixed source hashes are in
[source-manifest.json](source-manifest.json).

The fixed outputs reproduce 37 nodes and 19 leaves with exhaustive semantics
on 16 variables, and four GIR fixtures with 18 advice values and 2,304
truncated coefficient tables. The release validator reran both modules and
recorded the outcomes in [validation.json](validation.json). The public notes
summarize separate project-internal automated reviews. The evidence covers
the specified finite inputs and the supplied-GIR interface. The archived ECCC
paper could not be checked against a current remote version on the review date.
Other recent work and the older source backlog remain pending.

## 2026-12-08 — Exact source projection and a 2-CNF boundary

Selected the majority-closure and exact-projection argument and its existing
independent semantic checker from fixed source snapshot
`025168d4b5b7cee1d4e1ab5e0a64ad2861f09bea`. The public note is a self-contained
rewrite of the selected mathematical scope; the checker is a byte-identical
export. Exact fingerprints and transformations are in
[source-manifest.json](source-manifest.json). Source history, administrative
records, raw logs, and third-party PDFs are excluded.

The bound quantifies over all exact source-projection extensions of the
specified even-parity family, with arbitrary auxiliary variables. It does
not quantify over arbitrary nonlinear decoding or single-witness conversions.
The OR-chain parameter is tied to a fixed syntactic deletion definition.
Polynomial bit length and a common fixed logarithmic budget are stated
explicitly. No general SAT algorithm or running-time lower bound follows.

The selected source has project-internal independent automated review. Public
maintenance separately checked the mathematical argument and read the finite
checker. Its actual reproduction covers q=1, two minimum backdoors and eight
cofactors; the all-q statement depends on the written proof. The release
validator now includes that checker. Actual command outcomes are in
[validation.json](validation.json), with no formal proof replay claimed.

All 20 earlier selected source fingerprints were rechecked against their
original two snapshots and retained. New selection is not a complete baseline
or chronological source review. Unselected extensions remain subject to
separate review. Final remote and workflow outcomes are kept in local metadata.

## 2026-12-07 — Affine hulls and fresh-candidate search

Selected the two self-contained affine-structure notes, their standalone
checkers, and regenerated reports from fixed source snapshot
`8d7257c7a70a65d51b1d6de5b3a2783c63fff149`. Per-file source hashes and
transformations extend [source-manifest.json](source-manifest.json); the initial
Q1/Q2 selection keeps its original snapshot. Source history is not imported.

The majority reduction preserves SAT and produces full affine hull whenever
nonempty. The conditional search assumes fresh lists on every current circuit;
its generator is not implemented. Reader-facing notes distinguish these
statements from unrestricted complexity results and attribute the underlying
substitution and search methods. Third-party PDFs, internal logs, and the larger
query-compression discussion are excluded from this selection.

Two independent automated mathematical reviews of the fixed source notes
confirmed the selected reasoning and supplied the threshold, explicit-hull
encoding, counterexample-scope, and UNSAT round-cap clarifications recorded in
[the public review](../research/candidate-screening/review.zh-CN.md).
The public maintainer separately read both checkers and reproduced their finite
reports. The search report is byte-identical to the selected report; the
majority report has refreshed timing fields. No implementation change is made
to either imported checker.

The release validator now also runs both affine audits. Its actual command
outcomes and fingerprints are stored in [validation.json](validation.json).
The majority audit includes 68,770 point comparisons; the list audit includes
567 calls, one of which deliberately violates the good-candidate hypothesis.
No finite test proves the all-parameter statements or supplies the missing
general generator. No external peer review, formal proof replay, originality
claim, or P versus NP solution is asserted.

The publication commit is determined by Git history for this entry. Final
remote verification, workflow results, and the incomplete source-review backlog
remain local; publication is not a claim of a complete source review.

## 2026-12-04 — Initial selected release

The initial selection uses immutable source snapshot
`76f4801be10463e0138399ba21a413a2ca739ac9`. Its selected-file hashes and
transformations are recorded in [source-manifest.json](source-manifest.json).
The public repository has an independent root and does not import source history.

Included material is the Q1 exact certificate and generator/verifier, the Q1
restricted-model result and review scope, and the Q2 ordinary and weighted
degree proofs with small exact audits. Public problem definitions, references,
status, reproduction instructions, publication policy, and guards are prepared
for this distribution. Earlier surveys and ongoing extensions are outside this
initial selection and remain subject to review.

Verification commands and source fingerprints are in
[validation.json](validation.json). Q1 checks all 530 normalized triples and
six optimal encoders; all seven malformed certificates must be rejected.
Q2 checks 90 small row spaces and the length-six geometric cases. The public
package also receives link, syntax, integrity, and publication checks.

The mathematical notes had project-internal independent automated review;
this release is separately reproduced. No external peer review, Lean
formalization, unrestricted coding lower bound, improved SAT algorithm, or
general P versus NP solution is claimed. Classical tools are attributed and
no license is added.

An additional independent automated read-only review of the fixed selection
confirmed the core Q1/Q2 arguments. Its publication recommendations were
incorporated: the average projection bound is not described as a proved optimal
tradeoff, active coordinates are common across targets, marked variables are
formal and independent before later identifications, timezone data are an
explicit prerequisite, and assertions must remain enabled. This review did
not rerun the full enumeration; public reproduction is reported separately.

The publication commit is the commit containing this version of the record,
resolved by `git log -1 --format=%H -- provenance/PUBLICATION_LOG.md`.
Upload receipts and unresolved review items remain local. Publication time is
not a claim that every source result has been reviewed.
