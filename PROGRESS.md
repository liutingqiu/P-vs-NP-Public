# Public distribution progress

Dates use Asia/Shanghai. This file is the entry point for public maintenance.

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
