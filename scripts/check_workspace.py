#!/usr/bin/env python3
"""Check the selected public package offline; this is not a proof checker."""

from __future__ import annotations

import ast
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

from check_publication import approved_paths


ROOT = Path(__file__).resolve().parents[1]
SOURCE_IDS = {"S30P", "S33", "S34", "S35", "S36", "S48", "S49"}


def main() -> int:
    errors = []
    paths = approved_paths((ROOT / "provenance/public-files.json").read_bytes())
    documents = scripts = links = 0
    for name in sorted(paths):
        path = ROOT / name
        if not path.is_file() or path.is_symlink():
            errors.append(f"{name}: missing or unsupported public file")
            continue
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".json":
            json.loads(text)
        if path.suffix == ".py":
            ast.parse(text, filename=name)
            scripts += 1
        if path.suffix != ".md":
            continue
        documents += 1
        for source_id in re.findall(r"\bS\d{2}P?\b", text):
            if source_id not in SOURCE_IDS:
                errors.append(f"{name}: unknown reference label {source_id}")
        for target in re.findall(r"\]\(([^)]+)\)", text):
            if re.match(r"^[a-zA-Z][\w+.-]*:", target) or target.startswith("#"):
                continue
            local_path = (path.parent / unquote(target.split("#", 1)[0].strip("<>"))).resolve()
            if not local_path.is_relative_to(ROOT) or not local_path.is_file():
                errors.append(f"{name}: missing or out-of-package link")
            links += 1
    manifest = json.loads((ROOT / "provenance/source-manifest.json").read_text())
    unchanged = 0
    for item in manifest["selected_files"]:
        if item["transformation"] == "byte-identical export":
            actual = hashlib.sha256((ROOT / item["public_path"]).read_bytes()).hexdigest()
            if actual != item["source_sha256"]:
                errors.append(f"{item['public_path']}: selected source hash mismatch")
            unchanged += 1
    report = {"status": "failed" if errors else "passed", "public_files": len(paths),
              "markdown_documents": documents, "python_files": scripts,
              "relative_links_checked": links, "unchanged_source_files_checked": unchanged,
              "mathematical_proofs_verified": False, "errors": errors}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
