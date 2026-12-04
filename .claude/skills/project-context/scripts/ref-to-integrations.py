#!/usr/bin/env python3
"""Turn ref_nguon_du_lieu_tich_hop_raw.md (DS-xx rows) into the rows of integrations.md.

Read-only: prints a markdown table to stdout and never writes a file. The raw file is generated
by sync-srs.py from the SRS, so copying it by hand invites typos; this does it mechanically.
The API and Mock API columns cannot come from the SRS (it only says how data is *proposed* to
arrive), so they are filled with the placeholder below until someone checks the repo.

Usage: ref-to-integrations.py <path to ref_nguon_du_lieu_tich_hop_raw.md>
"""
import re
import sys
from pathlib import Path

PLACEHOLDER = "Chưa kiểm chứng"
# integrations.md column -> label in the raw file
COLUMNS = [
    ("Mã", "Mã"),
    ("Dữ liệu", "Dữ liệu"),
    ("Đơn vị/Hệ thống cung cấp", "Đơn vị / hệ thống cung cấp"),
    ("Trường dữ liệu chính", "Trường dữ liệu chính"),
    ("Bảng lưu", "Bảng lưu"),
    ("Kiểm tra khi nhận", "Kiểm tra khi nhận"),
]
ROW = re.compile(r"^## Dòng (\d+)\s*$")
FIELD = re.compile(r"^- \[([^\]]+)\]\s?(.*)$")
CONT = re.compile(r"^\s{2,}(\S.*)$")


def parse(text: str) -> list:
    records, current, label = [], None, None
    for line in text.splitlines():
        m = ROW.match(line)
        if m:
            current = {"_dong": int(m.group(1))}
            records.append(current)
            label = None
            continue
        if current is None:
            continue
        f = FIELD.match(line)
        if f:
            label = f.group(1).strip()
            current.setdefault(label, []).append(f.group(2).strip())
            continue
        c = CONT.match(line)
        if c and label:
            current[label].append(c.group(1).strip())
    return records


def cell(parts: list) -> str:
    text = "<br>".join(p for p in parts if p)
    return text.replace("|", "\\|") or "-"


def main() -> int:
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_file():
        print(__doc__, file=sys.stderr)
        return 2
    records = parse(Path(sys.argv[1]).read_text(encoding="utf-8"))
    rows = [r for r in records if r.get("Mã") and re.fullmatch(r"DS-\d+", r["Mã"][0])]
    if not rows:
        print("no DS-xx rows found; check the file", file=sys.stderr)
        return 1
    header = [c for c, _ in COLUMNS] + ["API", "Mock API"]
    print("| " + " | ".join(header) + " |")
    print("|" + "|".join("---" for _ in header) + "|")
    for r in rows:
        cells = [cell(r.get(src, [])) for _, src in COLUMNS] + [PLACEHOLDER, PLACEHOLDER]
        print("| " + " | ".join(cells) + " |")
    first, last = rows[0]["_dong"], rows[-1]["_dong"]
    print(f"\n<!-- {len(rows)} rows from {Path(sys.argv[1]).name}, Dòng {first}-{last} -->", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
