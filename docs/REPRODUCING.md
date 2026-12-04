# Reproducing the public checks

Use Python 3.11 or newer with its standard library and system IANA timezone
data including Asia/Shanghai. This is available on the tested Linux environment
and GitHub's Ubuntu runner. The mathematical programs require no external
Python packages, network access, archived paper files, or theorem prover.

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
6. Run publication-guard tests and `scripts/check_workspace.py` for document
   links, source labels, Python syntax, JSON, and unchanged selected-source hashes.
7. Write `provenance/validation.json` with commands, source fingerprints, and
   explicit evidence limits, then scan the public files and reachable history.

The mathematical scripts write refreshed reports under `research/q1/` and
`research/q2/`. The release validator also writes `provenance/validation.json`;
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
python3 -B scripts/check_workspace.py
python3 -B scripts/check_publication.py
```

The Q1 rational rank proof uses a checked integer eigenbasis. The Q2 audit
observes small-case degrees by exact rational elimination; its all-length
conclusions rely on the written proofs. A passing release command is not a
general P versus NP proof or a formal verification of the checker.

GitHub Actions runs the same release command on Python 3.12. Publication
scanning examines committed history as well as files; local publisher hooks
add a destination and branch check. Those hooks and private review receipts
are local configuration and are not part of the mathematical evidence.
