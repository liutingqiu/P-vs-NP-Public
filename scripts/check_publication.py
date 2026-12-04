#!/usr/bin/env python3
"""Check reviewed public files, reachable history, metadata, and push scope."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
APPROVED_REMOTE = "https://github.com/liutingqiu/P-vs-NP-Public.git"
PUBLIC_LIST = "provenance/public-files.json"
PATTERNS = {
    "local absolute path": re.compile(r"(?:^|[\s\"'`=])/(?:home|Users|root|tmp|private|mnt|media)/", re.MULTILINE),
    "Windows local path": re.compile(r"[A-Za-z]:[\\/](?:Users|Windows|Temp)[\\/]", re.IGNORECASE),
    "private network address": re.compile(r"\b(?:127\.\d+\.\d+\.\d+|10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|172\.(?:1[6-9]|2\d|3[01])\.\d+\.\d+)\b"),
    "GitHub credential": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"),
    "API credential": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    "private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "credential assignment": re.compile(r"\b(?:api_key|access_token|password|secret_key)\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']", re.IGNORECASE),
    "private source address": re.compile(r"https://github\.com/liutingqiu/P-vs-NP(?:\.git)?(?:[/\s\"'`]|$)"),
    "internal conversation identifier": re.compile("(?:codex" + r"://threads/|[\"'](?:thread_id|target_thread_id|session_id)[\"']\s*:)"),
}
EMAIL = re.compile(r"\b[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
FORBIDDEN_NAMES = {".env", "auth.json", "credentials.json", "publication-config.json", "publication-denylist.json", ".publication-local.json"}


def git(*arguments: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(ROOT), *arguments], capture_output=True, check=check)


def approved_paths(raw: bytes) -> set[str]:
    data = json.loads(raw)
    paths = data["approved_public_files"]
    if len(paths) != len(set(paths)) or PUBLIC_LIST not in paths:
        raise ValueError("Invalid reviewed-file list")
    for name in paths:
        path = Path(name)
        if path.is_absolute() or ".." in path.parts or not name:
            raise ValueError("Unsafe reviewed path")
    return set(paths)


def scan_content(name: str, raw: bytes, local_denies: list[str] | None = None) -> list[str]:
    errors = []
    if Path(name).name in FORBIDDEN_NAMES:
        errors.append("local-only filename")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return errors + ["unreviewed binary content"]
    for label, pattern in PATTERNS.items():
        if pattern.search(text):
            errors.append(label)
    for address in EMAIL.findall(text):
        if address != "contributors@example.invalid" and not address.endswith("@users.noreply.github.com"):
            errors.append("non-public email address")
    if any(secret and secret in text for secret in local_denies or []):
        errors.append("local deny-list match")
    return sorted(set(errors))


def metadata_errors(raw: bytes) -> list[str]:
    fields = raw.decode("utf-8").split("\0")
    if len(fields) != 7:
        return ["invalid commit metadata"]
    errors = scan_content("commit metadata", raw)
    if not all(date.endswith("+00:00") or date.endswith("Z") for date in fields[4:6]):
        errors.append("commit dates must use UTC")
    return errors


def check_push(destination: str, updates: list[str] | None = None) -> list[str]:
    errors = []
    if destination != APPROVED_REMOTE:
        errors.append("push destination is not approved")
    if updates is not None:
        if not updates:
            errors.append("no push updates supplied")
        for update in updates:
            parts = update.split()
            if len(parts) != 4:
                errors.append("invalid push update")
                continue
            _, local_sha, remote_ref, _ = parts
            if remote_ref != "refs/heads/main" or set(local_sha) == {"0"}:
                errors.append("only non-deleting updates to main are allowed")
            if local_sha != git("rev-parse", "HEAD").stdout.decode().strip():
                errors.append("push must publish the reviewed HEAD")
    return errors


def check_publication(destination: str | None = None, updates: list[str] | None = None) -> dict:
    errors = []
    paths = approved_paths((ROOT / PUBLIC_LIST).read_bytes())
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").stdout.decode().strip())
    deny_path = common / "publication-denylist.json"
    local_denies = json.loads(deny_path.read_text()) if deny_path.is_file() else []
    seen = set()

    def check_blob(name: str, raw: bytes, mode: str = "100644") -> None:
        fingerprint = (name, hashlib.sha256(raw).hexdigest(), mode)
        if fingerprint in seen:
            return
        seen.add(fingerprint)
        if mode not in {"100644", "100755"}:
            errors.append(f"{name}: unsupported file type")
        errors.extend(f"{name}: {message}" for message in scan_content(name, raw, local_denies))

    for name in sorted(paths):
        path = ROOT / name
        if not path.is_file() or path.is_symlink():
            errors.append(f"{name}: missing or unsupported public file")
        else:
            check_blob(name, path.read_bytes())

    staged = git("ls-files", "--stage", "-z").stdout.split(b"\0")
    staged_count = 0
    for entry in filter(None, staged):
        metadata, raw_name = entry.split(b"\t", 1)
        mode, blob, stage = metadata.decode().split()
        name = raw_name.decode()
        staged_count += 1
        if name not in paths or stage != "0":
            errors.append(f"{name}: unreviewed or unmerged staged file")
        check_blob(name, git("cat-file", "blob", blob).stdout, mode)
        if name == PUBLIC_LIST and approved_paths(git("cat-file", "blob", blob).stdout) != paths:
            errors.append("staged reviewed-file list differs from working copy")

    head_exists = git("rev-parse", "--verify", "HEAD", check=False).returncode == 0
    commits = git("rev-list", "--all").stdout.decode().splitlines() if head_exists else []
    for commit in commits:
        tree_raw = git("ls-tree", "-r", "-z", commit).stdout.split(b"\0")
        tree = {}
        for entry in filter(None, tree_raw):
            metadata, raw_name = entry.split(b"\t", 1)
            mode, kind, blob = metadata.decode().split()
            name = raw_name.decode()
            tree[name] = (mode, kind, blob)
        if PUBLIC_LIST not in tree:
            errors.append("reachable commit has no reviewed-file list")
        else:
            historical_paths = approved_paths(git("cat-file", "blob", tree[PUBLIC_LIST][2]).stdout)
            if set(tree) != historical_paths:
                errors.append("reachable commit contains unreviewed paths")
        for name, (mode, kind, blob) in tree.items():
            if kind != "blob":
                errors.append(f"{name}: unsupported history object")
                continue
            check_blob(name, git("cat-file", "blob", blob).stdout, mode)
        metadata = git("show", "-s", "--format=%an%x00%ae%x00%cn%x00%ce%x00%aI%x00%cI%x00%B", commit).stdout
        errors.extend(f"commit metadata: {message}" for message in metadata_errors(metadata))

    if destination is not None:
        errors.extend(check_push(destination, updates))
        remote = git("remote", "get-url", "--push", "origin", check=False)
        if remote.returncode or remote.stdout.decode().strip() != APPROVED_REMOTE:
            errors.append("origin push URL does not match approved target")
    return {"status": "failed" if errors else "passed", "reviewed_public_files": len(paths),
            "staged_files_checked": staged_count, "reachable_commits_checked": len(commits),
            "distinct_file_versions_scanned": len(seen), "errors": sorted(set(errors))}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--for-push")
    parser.add_argument("--pre-push", action="store_true")
    args = parser.parse_args()
    if args.pre_push and not args.for_push:
        parser.error("--pre-push requires --for-push")
    updates = sys.stdin.read().splitlines() if args.pre_push else None
    report = check_publication(args.for_push, updates)
    if args.for_push:
        common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").stdout.decode().strip())
        (common / "last-pre-push-check.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(report["status"] != "passed")


if __name__ == "__main__":
    sys.exit(main())
