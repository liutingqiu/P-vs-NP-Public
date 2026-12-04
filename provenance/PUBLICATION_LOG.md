# Publication log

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
