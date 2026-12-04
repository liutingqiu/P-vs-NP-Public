# Publication and synchronization policy

This public distribution has independent Git history. The owner has authorized
its creation and routine maintenance, including normal commits and pushes of
reviewed, sanitized results. The research source remains read-only during
publication. Source repositories must never be changed to public as a side
effect of this workflow.

## Daily review

Review at 16:00 Asia/Shanghai. Inspect the preceding 24 hours of source changes
and the retained review backlog. Compare fixed source commits, selected-file
fingerprints, and unresolved items rather than relying on dates or narrative
success reports. An upload timestamp is not a completed source-review watermark.
Material outside the initial selection remains unreviewed until examined.

Committed snapshots are preferred for publication. Uncommitted research may be
inspected read-only to identify pending work; do not publish changing inputs
without freezing their bytes and completing the required review. Never modify
the research checkout, switch its branch, fetch there, or interrupt experiments.
Use a separate temporary snapshot for checks requiring writes.

## Eligible material and evidence

Select precise statements and proofs, exact certificates and verifiers,
reproduction instructions, attributed references, and useful negative results.
Explain assumptions, domains, quantifiers, coding costs, and remaining gaps.
Keep written arguments, finite computations, project-internal automated review,
external review, and formal proof checking distinct.

Do not turn a restricted-model lower bound, a small enumeration, an arithmetic
result, or a successful build into a general P versus NP conclusion. Do not
claim originality without an appropriate literature review. Do not add a
license without an explicit owner decision.

## Privacy and provenance

The GitHub identity `liutingqiu` and public repository attribution may appear.
Remove local paths, device or host information, network settings, credentials,
private email addresses, unrelated projects, internal conversations, task
identifiers, and unedited machine logs. Do not redistribute source PDFs merely
because a research copy exists. Link to the original publication instead.

Select files using an explicit reviewed list. Record their immutable source
commit and SHA-256 values in `provenance/`; rewritten documents must be marked
as rewritten. Local configuration, private source addresses, deny lists, review
backlogs, upload receipts, and hooks belong in Git metadata, outside commits.

## Validation and publication

Read `AGENTS.md`, `PROGRESS.md`, and `docs/STATUS.md`. Confirm the configured
public destination and a clean public checkout before fetching `origin/main`.
Advance only with a fast-forward merge; preserve concurrent public work and
resolve divergence before publication. Never force push or import source history.

Run the relevant checks; for this release use
`python3 -B scripts/validate_release.py`. Review the public diff and update the
progress and publication log. Stage only reviewed public paths and run
`python3 -B scripts/check_publication.py`. The checker examines staged files,
working tracked files, reachable history, and commit metadata. Human review
must still cover sensitive information that automatic scanning cannot recognize.

Use the collective Git identity in `AGENTS.md`, UTC author and committer dates,
and no personal signatures. The approved destination is
`https://github.com/liutingqiu/P-vs-NP-Public.git`, branch `main`.
Push only `HEAD:refs/heads/main`, keeping the pre-push guard enabled.

After pushing, verify that GitHub reports PUBLIC visibility and that its `main`
commit equals local HEAD, then check the verification workflow. Only then mark
the local upload receipt successful. Source-review watermarks advance only for
the scope actually reviewed. Preserve unresolved items across daily windows.
If checks or upload fail, retain a local draft and report the real status.
No qualifying change means no empty commit. Notify on substantive publication,
failure, or required owner action.
