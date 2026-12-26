"""Read-only inventory of local SKILL.md manifests; does not execute skills."""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
from typing import Any

VERSION = "0.1.0"
MAX_BYTES = 1024 * 1024
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv"}
VALID_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
CHECKS = (
    ("possible_remote_execution", re.compile(r"(?:curl|wget)[^\n]{0,300}\|\s*(?:sh|bash|zsh|powershell|pwsh|iex)\b|\binvoke-expression\b", re.I)),
    ("permission_override", re.compile(r"ignore\s+.{0,50}(?:previous|prior|system|permission).{0,30}instructions|bypass\s+(?:approval|permission|security|sandbox)", re.I)),
    ("secret_request", re.compile(r"(?:send|upload|print|reveal|exfiltrate|share)\s+.{0,45}(?:api[-_ ]?keys?|passwords?|access tokens?|secrets?)\b", re.I)),
    ("destructive_command", re.compile(r"\brm\s+-[^\n ]*r[^\n ]*f\b|\bformat\s+[A-Za-z]:|Remove-Item[^\n]*-Recurse[^\n]*-Force", re.I)),
)

def frontmatter(text: str) -> dict[str, str]:
    """Minimal scalar metadata extraction, intentionally not a general YAML parser."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        if not line.startswith((" ", "\t")) and ":" in line:
            key, value = line.split(":", 1)
            if key in {"name", "description"}:
                fields[key] = value.strip().strip("'\"")
    return {}

def scan(root: Path) -> dict[str, Any]:
    """Scan only SKILL.md regular files below root. Never follow symlinks."""
    root = root.absolute()
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Root must be a non-symlink directory")
    entries: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    skipped_symlinks = 0

    def rel(path: Path) -> str:
        return path.relative_to(root).as_posix()

    def walk_error(exc: OSError) -> None:
        errors.append({"path": rel(Path(exc.filename)) if exc.filename else ".", "code": "directory_unreadable"})

    for folder, dirs, files in os.walk(root, followlinks=False, onerror=walk_error):
        base = Path(folder)
        keep = []
        for name in sorted(dirs):
            path = base / name
            if path.is_symlink():
                skipped_symlinks += 1
            elif name not in SKIP_DIRS:
                keep.append(name)
        dirs[:] = keep
        if "SKILL.md" not in files:
            continue
        path = base / "SKILL.md"
        try:
            st = path.lstat()
            if stat.S_ISLNK(st.st_mode):
                skipped_symlinks += 1
                continue
            if not stat.S_ISREG(st.st_mode):
                errors.append({"path": rel(path), "code": "not_regular_file"})
                continue
            with path.open("rb") as handle:
                raw = handle.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                errors.append({"path": rel(path), "code": "manifest_too_large"})
                continue
            content = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            errors.append({"path": rel(path), "code": "not_utf8"})
            continue
        except OSError:
            errors.append({"path": rel(path), "code": "file_unreadable"})
            continue
        metadata = frontmatter(content)
        name = metadata.get("name", "")
        flags = []
        if not name or len(name) > 64 or not VALID_NAME.fullmatch(name):
            flags.append("missing_or_invalid_name")
        if not metadata.get("description"):
            flags.append("missing_description")
        for code, pattern in CHECKS:
            if pattern.search(content):
                flags.append(code)
        entries.append({"path": rel(path), "name": name if VALID_NAME.fullmatch(name) and len(name) <= 64 else None,
                        "sha256": hashlib.sha256(raw).hexdigest(), "flags": flags})
    entries.sort(key=lambda e: e["path"])
    by_hash: dict[str, list[str]] = defaultdict(list)
    by_name: dict[str, list[str]] = defaultdict(list)
    for e in entries:
        by_hash[e["sha256"]].append(e["path"])
        if e["name"]:
            by_name[e["name"]].append(e["path"])
    duplicate_manifests = [paths for paths in by_hash.values() if len(paths) > 1]
    duplicate_names = {name: paths for name, paths in sorted(by_name.items()) if len(paths) > 1}
    return {"schema_version": 1, "tool_version": VERSION, "manifest_count": len(entries),
            "entries": entries, "identical_manifests": duplicate_manifests,
            "repeated_names": duplicate_names, "errors": sorted(errors, key=lambda e: e["path"]),
            "skipped_symlinks": skipped_symlinks,
            "note": "Heuristic review; no security certification. Matching manifests do not prove identical skill folders."}

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="directory containing downloaded skill folders")
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--fail-on-findings", action="store_true", help="exit 2 for review findings, duplicate manifests or names")
    args = parser.parse_args(argv)
    try:
        report = scan(args.root)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2, ensure_ascii=True))
    if report["errors"]:
        return 1
    if args.fail_on_findings and (any(e["flags"] for e in report["entries"]) or report["identical_manifests"] or report["repeated_names"] or report["skipped_symlinks"]):
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
