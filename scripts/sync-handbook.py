#!/usr/bin/env python3
"""Install or update the backend skill published in the company's private handbook repo.

The skill is internal and this framework repo is public, so the installed copy and the
source URL stay out of git (see .gitignore). Default is a dry run; pass --apply to write.
The previous source URL is remembered, so --repo is needed only the first time.
A copy edited by hand is kept unless --overwrite is given: send changes to the handbook repo.

Usage:
    python3 scripts/sync-handbook.py --repo <git-url> --apply    # first install
    python3 scripts/sync-handbook.py [--apply] [--overwrite]     # check / update
"""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

FRAMEWORK_ROOT = Path(__file__).resolve().parents[1]
SKILL = "aisoft-backend-coding"
STATE = "handbook.local.json"  # under .claude/, gitignored


def tree(root: Path) -> dict:
    """Relative path -> SHA-256 of every regular file; symlinks are not followed or copied."""
    if not root.is_dir():
        return {}
    return {p.relative_to(root).as_posix(): sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file() and not p.is_symlink()}


def git(*args: str) -> str:
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    env.setdefault("GIT_SSH_COMMAND", "ssh -o BatchMode=yes -o ConnectTimeout=15")
    done = subprocess.run(["git", *args], capture_output=True, text=True, env=env)
    if done.returncode:
        raise SystemExit(f"error: git {args[0]} lỗi: {done.stderr.strip()}")
    return done.stdout.strip()


def main(argv=None, root: Path = FRAMEWORK_ROOT) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", help="Git URL của repo handbook; lần sau dùng lại URL đã lưu")
    parser.add_argument("--ref", default="main", help="Nhánh hoặc tag (mặc định: main)")
    parser.add_argument("--apply", action="store_true", help="Ghi thay đổi; mặc định chỉ chạy thử")
    parser.add_argument("--overwrite", action="store_true", help="Ghi đè cả khi bản đã cài bị sửa tay")
    args = parser.parse_args(argv)

    state_path = root / ".claude" / STATE
    target = root / ".claude" / "skills" / SKILL
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.is_file() else {}
    repo = args.repo or state.get("repo")
    if not repo:
        raise SystemExit("error: chưa biết repo handbook; chạy lần đầu với --repo <git-url>")
    if target.is_symlink():
        raise SystemExit(f"error: {target} là symlink; cần thư mục thật để sync-framework.py copy được")

    with tempfile.TemporaryDirectory(prefix="handbook-") as tmp:
        clone = Path(tmp) / "repo"
        git("clone", "--quiet", "--depth", "1", "--branch", args.ref, "--", repo, str(clone))
        commit = git("-C", str(clone), "rev-parse", "HEAD")
        source = clone / "skills" / SKILL
        new, old = tree(source), tree(target)
        if "SKILL.md" not in new:
            raise SystemExit(f"error: không thấy skills/{SKILL}/SKILL.md trong repo")

        print(f"Handbook {commit[:8]} (đang cài: {state.get('commit', 'chưa có')[:8]})")
        for mark, names in (("+", new.keys() - old.keys()), ("-", old.keys() - new.keys()),
                            ("~", {n for n in new.keys() & old.keys() if new[n] != old[n]})):
            for name in sorted(names):
                print(f" {mark} {name}")

        if old and old != new and old != state.get("files") and not args.overwrite:
            print("\nCONFLICT: bản đã cài bị sửa tay, giữ nguyên (thêm --overwrite để ghi đè)")
            return 2
        if not args.apply:
            print("\nDRY RUN ONLY (thêm --apply để ghi)")
            return 0
        if old != new:
            if target.exists():
                shutil.rmtree(target)
            for name in new:
                (target / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source / name, target / name)
        state_path.write_text(json.dumps({"repo": repo, "commit": commit, "files": new}, indent=2) + "\n",
                              encoding="utf-8")
    print("\nINSTALLED" if old != new else "\nUP TO DATE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
