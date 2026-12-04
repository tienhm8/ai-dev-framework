#!/usr/bin/env python3
"""Sync skills, commands and rules from the framework into a project's .claude/.

Default is a dry run; pass --apply to write. A manifest (.claude/.framework-sync.json)
stores the SHA-256 of every synced file. A project file that differs from both the
framework and the recorded hash was edited locally: it is reported as a conflict and
kept, unless --overwrite is given. Files are copied, never symlinked.

Usage:
    python3 scripts/sync-framework.py projects/<slug> [--apply] [--overwrite]
"""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys

FRAMEWORK_ROOT = Path(__file__).resolve().parents[1]
SYNC_DIRS = ("agents", "commands", "hooks", "rules", "skills")  # under .claude/
SYNC_FILES = ("settings.json",)  # under .claude/ (hook registration)
MANIFEST = ".framework-sync.json"


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def load_manifest(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        files = data["files"]
        if not isinstance(files, dict):
            raise ValueError
        return files
    except (ValueError, KeyError, OSError) as exc:
        raise SystemExit(f"error: manifest không hợp lệ: {path} ({exc})")


def sync(project: Path, apply: bool = False, overwrite: bool = False, framework: Path = FRAMEWORK_ROOT):
    source_root = framework / ".claude"
    target_root = project / ".claude"
    if not source_root.is_dir():
        raise SystemExit(f"error: không thấy {source_root}")
    if not project.is_dir():
        raise SystemExit(f"error: không thấy project: {project}")
    if target_root.is_symlink():
        raise SystemExit(f"error: {target_root} là symlink; sync phải copy file thật")

    manifest_path = target_root / MANIFEST
    recorded = load_manifest(manifest_path)
    files = dict(recorded)
    copied, unchanged, conflicts = [], [], []

    sources = [item for folder in SYNC_DIRS for item in sorted((source_root / folder).rglob("*"))]
    sources += [source_root / name for name in SYNC_FILES]
    for item in sources:
        if not item.is_file() or item.is_symlink():
            continue
        rel = item.relative_to(source_root).as_posix()
        target = target_root / rel
        src_hash = digest(item)
        if target.is_symlink() or (target.exists() and not target.is_file()):
            conflicts.append(rel)
            continue
        if target.exists():
            cur = digest(target)
            if cur == src_hash:
                unchanged.append(rel)
                files[rel] = cur
                continue
            if not overwrite and cur != recorded.get(rel):
                conflicts.append(rel)  # edited locally (or never synced)
                continue
        if apply:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)
            files[rel] = src_hash
        copied.append(rel)

    if apply:
        target_root.mkdir(parents=True, exist_ok=True)
        tmp = manifest_path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"framework_path": str(framework), "files": files}, indent=2) + "\n",
                       encoding="utf-8")
        tmp.replace(manifest_path)
    return copied, unchanged, conflicts


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project_dir", type=Path, help="Thư mục project, ví dụ projects/fin-acc")
    parser.add_argument("--apply", action="store_true", help="Ghi thay đổi; mặc định chỉ chạy thử")
    parser.add_argument("--overwrite", action="store_true", help="Ghi đè cả file đã sửa tay trong project")
    args = parser.parse_args(argv)

    copied, unchanged, conflicts = sync(args.project_dir.resolve(), args.apply, args.overwrite)
    for title, items in (("COPIED" if args.apply else "TO COPY", copied),
                         ("UNCHANGED", unchanged), ("CONFLICTS (sửa tay, giữ nguyên)", conflicts)):
        print(f"\n{title} ({len(items)})")
        for item in items:
            print(" -", item)
    print("\nSYNC APPLIED" if args.apply else "\nDRY RUN ONLY (thêm --apply để ghi)")
    return 2 if conflicts else 0


if __name__ == "__main__":
    sys.exit(main())
