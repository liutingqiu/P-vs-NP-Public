# Public research distribution

Read `PROGRESS.md`, `docs/PUBLICATION_POLICY.md`, and `docs/STATUS.md` first.

- This repository contains selected, reviewed research with independent Git history.
- The research source is read-only during publication. Read local publication
  settings from the Git common directory; never commit those settings.
- Select fixed source snapshots and retain exact source hashes in provenance.
  Do not import research history, internal conversations, or raw machine logs.
- Preserve precise models, quantifiers, assumptions, citations, and limitations.
  Finite checks, written proofs, automated independent review, and formal proof
  verification are different evidence levels.
- The GitHub identity `liutingqiu` may be credited. Local paths, devices, network
  settings, private addresses, credentials, and unrelated projects stay private.
- Run `python3 -B scripts/validate_release.py` for a research publication and
  `python3 -B scripts/check_publication.py` before committing or pushing.
- Update `provenance/public-files.json` only after reviewing each added file.
- Use `P vs NP Research contributors <contributors@example.invalid>` for both
  commit identities, UTC dates, and no personal signatures.
- Push only normally to the approved public `main` branch. Never bypass the
  local pre-push check, force push, or overwrite unrelated changes.
- Record substantive work in `PROGRESS.md` and `provenance/PUBLICATION_LOG.md`.
  No qualifying update means no empty commit. Keep unresolved review items
  locally until they have actually been reviewed.
- Do not add a license or claim a general P versus NP result without explicit
  owner authorization and evidence appropriate to that claim.
