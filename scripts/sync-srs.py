#!/usr/bin/env python3
"""Sync a project's SRS workbook into raw Markdown files.

Reads ``<project>/docs/inputs``. A new feature needs an SRS, a prototype, or
both, so at least one of the two must be present:
- at most one ``.xlsx`` SRS: every sheet becomes one ``.md`` file in
  ``docs/outputs/raws/``, named by the convention in the SRS input guide;
- images embedded in a screen sheet are saved to
  ``docs/outputs/raws/assets/<screen code>/`` and referenced from the ``.md``
  in the row where each image is anchored;
- at most one ``.html`` prototype: read in full and reported. No per-screen
  output is generated; with no SRS, ``task:break`` reads the prototype directly.

Each cell is written as ``- [Tên cột] giá trị``. In a header row, a plain cell
takes the nearest blue header to its left. In a data row, it takes the blue
headers above its column, joined with `` / `` (e.g. ``Ràng buộc input / Chữ``).
A blue header cell is named ``Tiêu đề``; a cell with no header is named
``Nội dung``. A section row (a number in column A, a title in column B) is named
``Số mục`` and ``Tên mục``.

Existing ``raws`` files with the same name are overwritten. Files left over
from sheets or images that no longer exist are not deleted.

Usage:
    python3 scripts/sync-srs.py projects/<slug>
"""

import argparse
from datetime import datetime
from pathlib import Path
import re
import sys
import unicodedata
import zipfile

from openpyxl import load_workbook
from openpyxl.drawing.image import PILImage
from openpyxl.utils.exceptions import InvalidFileException

INPUTS_DIR = Path("docs/inputs")
SRS_RAW_DIR = Path("docs/outputs/raws")
ASSETS_DIR = "assets"  # relative to SRS_RAW_DIR
SCREEN_SHEET = re.compile(r"^(\d+\.\d+)[\s\-–]+(.+)$")
# Shared sheets whose content is reference data get the ref_ prefix; others get 00_.
REF_KEYWORDS = ("danh mục", "nguồn dữ liệu", "dữ liệu")
IGNORED_PREFIXES = ("~$", ".~lock")
IMAGE_EXTENSIONS = {"png": "png", "gif": "gif", "jpeg": "jpg"}  # other formats are saved as png
# Header cells of the SRS template are filled blue; their text names the cells below them.
HEADER_FILL = "FF1155CC"
HEADER_LABEL = "Tiêu đề"  # name given to a header cell itself
SECTION_NUMBER_LABEL = "Số mục"  # column A of a section row, e.g. "1"
SECTION_TITLE_LABEL = "Tên mục"  # column B of a section row, e.g. "Overview"
FALLBACK_LABEL = "Nội dung"  # text with no header above it, e.g. a paragraph


class SyncError(Exception):
    """The inputs cannot be synced; the message is shown to the user."""


def slugify(text: str) -> str:
    # Drop a parenthetical note, including an unclosed one: Excel truncates sheet names at 31 characters.
    text = re.sub(r"\(.*$", "", text)
    text = text.replace("đ", "d").replace("Đ", "D")
    decomposed = unicodedata.normalize("NFD", text)
    ascii_text = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]+", "_", ascii_text.lower()).strip("_")


def output_name(sheet_title: str) -> str:
    """Return the raw file name for one sheet, e.g. ``scr_3.6_hoc_phi_nien_che_raw.md``."""
    match = SCREEN_SHEET.match(sheet_title.strip())
    if match:
        code, title = match.groups()
        return f"scr_{code}_{slugify(title) or 'screen'}_raw.md"
    slug = slugify(sheet_title) or "sheet"
    prefix = "ref" if any(keyword in sheet_title.lower() for keyword in REF_KEYWORDS) else "00"
    return f"{prefix}_{slug}_raw.md"


def screen_code(sheet_title: str) -> str | None:
    """Return the screen code of a screen sheet, e.g. ``3.6``; None for any other sheet."""
    match = SCREEN_SHEET.match(sheet_title.strip())
    return match.group(1) if match else None


def cell_text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    if isinstance(value, datetime):
        value = value.strftime("%d/%m/%Y")
    return str(value).replace("\r\n", "\n").replace("\r", "\n").strip()


def image_row_col(image) -> tuple[int, int] | None:
    """Return the 1-based (row, column) an image is anchored to; None for absolute anchors."""
    marker = getattr(image.anchor, "_from", None)
    if marker is None:
        return None
    return marker.row + 1, marker.col + 1


def extract_images(ws, code: str | None, warnings: list[str]) -> tuple[dict[int, list[str]], dict[str, bytes]]:
    """Return Markdown references keyed by row, and image bytes keyed by path under raws/."""
    placed = []
    for image in ws._images:
        position = image_row_col(image)
        if position is None:
            warnings.append(f"sheet {ws.title}: bỏ qua ảnh có toạ độ tuyệt đối, không xác định được dòng")
        else:
            placed.append((position, image))
    if not placed:
        return {}, {}
    if code is None:
        warnings.append(f"sheet {ws.title} không phải sheet màn hình: bỏ qua {len(placed)} ảnh")
        return {}, {}

    refs: dict[int, list[str]] = {}
    assets: dict[str, bytes] = {}
    per_row: dict[int, int] = {}
    for (row, _col), image in sorted(placed, key=lambda item: item[0]):
        per_row[row] = per_row.get(row, 0) + 1
        extension = IMAGE_EXTENSIONS.get(image.format, "png")
        rel = f"{ASSETS_DIR}/{code}/dong{row}_{per_row[row]}.{extension}"
        assets[rel] = image._data()
        refs.setdefault(row, []).append(f"![Ảnh dòng {row}]({rel})")
    return refs, assets


def merged_spans(ws) -> dict[tuple[int, int], tuple[int, int]]:
    """Map the anchor cell of each merged range to the first and last column it covers."""
    return {(rng.min_row, rng.min_col): (rng.min_col, rng.max_col) for rng in ws.merged_cells.ranges}


def is_header_cell(cell) -> bool:
    """True for a blue header cell. A merged cell other than the anchor has no value, so it is never a header."""
    if cell.value is None:
        return False
    fill = cell.fill
    return fill.fill_type == "solid" and fill.fgColor.type == "rgb" and fill.fgColor.rgb == HEADER_FILL


def is_section_row(headers: dict[int, tuple[str, range]], cols: set[int]) -> bool:
    """A section row is a blue number in column A and a blue title in column B, and nothing else."""
    return cols <= {1, 2} and 1 in headers and headers[1][0].isdigit()


def nearest_header(headers: dict[int, tuple[str, range]], col: int) -> str | None:
    """Return the closest header to the left of ``col`` in the same row: the name of a label/value pair."""
    left = [anchor for anchor in headers if anchor < col]
    return headers[max(left)][0] if left else None


def band_label(band: dict[int, list[str]], col: int) -> str:
    """Return the header stack above ``col``, e.g. ``Ràng buộc input / Chữ``."""
    return " / ".join(band.get(col, [])) or FALLBACK_LABEL


def render_sheet(ws, source_name: str, refs: dict[int, list[str]]) -> str:
    rows = list(ws.iter_rows())
    spans = merged_spans(ws)
    # An image can sit below the last row that has cells, so the loop also covers the rows with images.
    last_row = max([len(rows), *refs])
    lines = [
        f"<!-- Nguồn: {source_name} · sheet: {ws.title} · sinh bởi scripts/sync-srs.py, không sửa tay -->",
        "",
        f"# {ws.title}",
    ]
    band: dict[int, list[str]] = {}  # header labels above the current table, by column
    previous_was_header = False
    for row_no in range(1, last_row + 1):
        row = rows[row_no - 1] if row_no <= len(rows) else ()
        cells: list[tuple[int, str]] = []
        headers: dict[int, tuple[str, range]] = {}  # header cells of this row, by anchor column
        for cell in row:
            text = cell_text(cell.value)
            if not text:
                continue
            cells.append((cell.column, text))
            if is_header_cell(cell):
                first, last = spans.get((row_no, cell.column), (cell.column, cell.column))
                headers[cell.column] = (" ".join(text.split()), range(first, last + 1))
        if not cells and row_no not in refs:
            continue
        lines += ["", f"## Dòng {row_no}"]
        cols = {col for col, _ in cells}
        plain_cols = cols - set(headers)
        if is_section_row(headers, cols):
            names = {col: SECTION_NUMBER_LABEL if col == 1 else SECTION_TITLE_LABEL for col in cols}
            band, previous_was_header = {}, False
        elif headers and not plain_cols:
            # A table header row: every text cell is blue. Consecutive header rows stack, e.g. "Ràng buộc input" over "Chữ".
            if not previous_was_header:
                band = {}
            for label, covered in headers.values():
                for col in covered:
                    labels = band.setdefault(col, [])
                    if label not in labels:
                        labels.append(label)
            names = {col: HEADER_LABEL for col in cols}
            previous_was_header = True
        elif headers:
            # A label row mixes blue labels with plain values, e.g. "Tên dự án | ULSA_TCKT". A plain value takes the
            # label on its left and does not join the table header stack below it.
            names = {col: HEADER_LABEL if col in headers else (nearest_header(headers, col) or band_label(band, col)) for col in cols}
            previous_was_header = False
        else:
            # A data row takes the header stack above its column.
            names = {col: band_label(band, col) for col in cols}
            previous_was_header = False
        for col, text in cells:
            first, *rest = text.split("\n")
            lines.append(f"- [{names[col]}] {first}")
            lines += [f"  {line}" if line else "" for line in rest]
        for ref in refs.get(row_no, []):
            lines += ["", ref]
    return "\n".join(lines) + "\n"


def discover(folder: Path, suffix: str) -> list[Path]:
    return sorted(
        path
        for path in folder.iterdir()
        if path.is_file()
        and path.suffix.lower() == suffix
        and not path.name.startswith(IGNORED_PREFIXES)
    )


def has_embedded_images(srs: Path) -> bool:
    with zipfile.ZipFile(srs) as archive:
        return any(name.startswith("xl/media/") for name in archive.namelist())


def build_srs_outputs(srs: Path) -> tuple[dict[str, str], dict[str, bytes], list[str]]:
    """Render every sheet and read its images to memory first, so a bad workbook writes nothing.

    Returns the Markdown text by file name, the image bytes by path under raws/,
    and warnings for content that was skipped.
    """
    # openpyxl silently drops every image when Pillow is missing, so fail instead of writing a partial result.
    if not PILImage and has_embedded_images(srs):
        raise SyncError("SRS có ảnh nhưng thiếu Pillow. Cài bằng: pip install openpyxl pillow")

    outputs: dict[str, str] = {}
    assets: dict[str, bytes] = {}
    warnings: list[str] = []
    image_owner: dict[str, str] = {}
    # read_only=True does not load images, so the workbook is opened in full. Passing the
    # file object (not the path) lets the with-block close the file; a path leaves it open.
    with srs.open("rb") as stream:
        workbook = load_workbook(stream, data_only=True)
        try:
            for ws in workbook.worksheets:
                name = output_name(ws.title)
                if name in outputs:
                    raise SyncError(f"Hai sheet cùng sinh ra {name}; đổi tên một trong hai sheet")
                code = screen_code(ws.title)
                refs, sheet_assets = extract_images(ws, code, warnings)
                if sheet_assets:
                    owner = image_owner.setdefault(code, ws.title)
                    if owner != ws.title:
                        raise SyncError(
                            f"Hai sheet cùng mã màn {code} đều có ảnh: {owner}, {ws.title}; đổi mã một trong hai sheet"
                        )
                outputs[name] = render_sheet(ws, srs.name, refs)
                assets.update(sheet_assets)
        finally:
            workbook.close()
    return outputs, assets, warnings


def sync_srs(project_dir: Path, srs: Path) -> None:
    try:
        outputs, assets, warnings = build_srs_outputs(srs)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, InvalidFileException) as exc:
        raise SyncError(f"Không đọc được SRS {srs.name}: {exc}") from exc

    raws = project_dir / SRS_RAW_DIR
    raws.mkdir(parents=True, exist_ok=True)
    for rel, data in assets.items():
        target = raws / rel
        status = "OVERWRITE" if target.exists() else "CREATE"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        print(f"[{status}] {target}")
    for name, content in outputs.items():
        target = raws / name
        status = "OVERWRITE" if target.exists() else "CREATE"
        target.write_text(content, encoding="utf-8")
        print(f"[{status}] {target}")
    print(f"[SRS] {len(outputs)} sheet -> {raws}")
    if assets:
        print(f"[ẢNH] {len(assets)} ảnh -> {raws / ASSETS_DIR}")
    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)


def sync(project_dir: Path) -> int:
    inputs = project_dir / INPUTS_DIR
    if not inputs.is_dir():
        raise SyncError(f"Không tìm thấy thư mục đầu vào: {inputs}")

    srs_files = discover(inputs, ".xlsx")
    if len(srs_files) > 1:
        names = ", ".join(path.name for path in srs_files)
        raise SyncError(f"Có nhiều file SRS trong {inputs}: {names}. Chỉ giữ một file.")

    html_files = discover(inputs, ".html")
    if len(html_files) > 1:
        names = ", ".join(path.name for path in html_files)
        raise SyncError(f"Có nhiều file prototype trong {inputs}: {names}. Chỉ giữ một file.")

    if not srs_files and not html_files:
        raise SyncError(f"Thiếu đầu vào trong {inputs}: cần SRS (.xlsx), prototype (.html), hoặc cả hai")

    if srs_files:
        sync_srs(project_dir, srs_files[0])
    else:
        print("[SRS] không có file .xlsx trong docs/inputs: chỉ có prototype, task:break đọc prototype trực tiếp")

    if html_files:
        prototype = html_files[0]
        try:
            html = prototype.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise SyncError(f"Không đọc được prototype {prototype.name}: {exc}") from exc
        print(f"[PROTOTYPE] {prototype.name}: đọc nguyên file, {len(html)} ký tự, không tạo output theo màn")
    else:
        print("[PROTOTYPE] không có file .html trong docs/inputs, bỏ qua")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project_dir", type=Path, help="Thư mục project, ví dụ projects/fin-acc")
    args = parser.parse_args(argv)
    try:
        return sync(args.project_dir)
    except SyncError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
