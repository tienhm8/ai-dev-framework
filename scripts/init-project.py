#!/usr/bin/env python3
"""Initialize a project under projects/<slug>/.

Creates CLAUDE.md, README.md and project.yaml from templates, the docs/ tree, context files
from templates/context, and syncs .claude/ from the framework. It does not create or
clone any code repository: a project may take part in BE only, FE only, or both, and
repos keep their real names. Clone them into projects/<slug>/ yourself afterwards.
Existing files are never overwritten.

Usage:
    python3 scripts/init-project.py --name "Tài chính - Kế toán" --slug fin-acc
"""

import argparse
import importlib.util
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "templates"
SLUG_PATTERN = r"[A-Za-z0-9][A-Za-z0-9_-]*"
DOC_DIRS = ("docs/inputs", "docs/outputs/raws/assets", "docs/outputs/tasks", "docs/outputs/context", "docs/outputs/designs")


def load_sync_framework():
    spec = importlib.util.spec_from_file_location("sync_framework", ROOT / "scripts" / "sync-framework.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_if_missing(path: Path, content: str):
    if path.exists():
        print(f"[SKIP] {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"[CREATE] {path}")


def render(template: Path, values: dict) -> str:
    text = template.read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def init_project(name: str, slug: str):
    if not re.fullmatch(SLUG_PATTERN, slug):
        raise ValueError("Slug chỉ gồm chữ, số, '-' và '_'")
    if not name.strip():
        raise ValueError("Tên project không được trống")
    project = ROOT / "projects" / slug
    if project.exists():
        raise FileExistsError(f"Project đã tồn tại: {project}")

    project.mkdir(parents=True)
    print(f"\n[PROJECT] {project}")
    try:
        values = {"PROJECT_NAME": name, "PROJECT_SLUG": slug}
        write_if_missing(project / "CLAUDE.md", render(TEMPLATES / "CLAUDE.md.tpl", values))
        write_if_missing(project / "README.md", render(TEMPLATES / "README.md.tpl", values))
        write_if_missing(project / "project.yaml", render(TEMPLATES / "project.yaml.tpl", values))

        for folder in DOC_DIRS:
            (project / folder).mkdir(parents=True, exist_ok=True)
            print(f"[DIR] {project / folder}")
        for tpl in sorted((TEMPLATES / "context").glob("*.md")):
            write_if_missing(project / "docs/outputs/context" / tpl.name, tpl.read_text(encoding="utf-8"))

        copied, _, _ = load_sync_framework().sync(project, apply=True)
        print(f"[SYNC] {len(copied)} file -> {project / '.claude'}")

        print(f"\n[SUCCESS] Tính năng mới: đặt SRS (.xlsx), prototype (.html) hoặc cả hai vào {project / 'docs/inputs'}, "
              f"rồi chạy: python3 scripts/sync-srs.py projects/{slug}")
        print(f"[NEXT] Clone repo BE/FE (nếu có) vào {project} rồi khai báo trong project.yaml và CLAUDE.md")
    except Exception:
        shutil.rmtree(project, ignore_errors=True)  # remove only what this run created
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--name", required=True, help="Tên hiển thị của project")
    parser.add_argument("--slug", required=True, help="Tên thư mục project, ví dụ fin-acc")
    args = parser.parse_args()
    try:
        init_project(args.name, args.slug)
    except Exception as exc:
        print(f"\n[ERROR] {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
