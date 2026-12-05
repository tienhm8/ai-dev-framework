# Scripts

Các công cụ tự động hóa của framework. Chạy từ thư mục gốc `ai-dev-framework/`.

**Yêu cầu:** Python 3.10+, `openpyxl` và `pillow` (cho `sync-srs.py`):

```bash
pip install openpyxl pillow
```

| Script | Chức năng |
|---|---|
| `init-project.py` | Tạo dự án mới trong `projects/<slug>/` |
| `sync-srs.py` | Chuyển SRS `.xlsx` sang Markdown + trích ảnh |
| `sync-framework.py` | Đẩy skills/rules/hooks (và commands, nếu có) cùng `settings.json` từ framework xuống dự án |

## Quy trình thường dùng

```bash
# 1. Tạo dự án
python3 scripts/init-project.py --name "Tài chính - Kế toán" --slug fin-acc

# 2. Clone repo code theo vai trò bạn tham gia vào projects/fin-acc/ (xem mục init-project.py)

# 3. Đặt SRS (.xlsx) và prototype.html vào projects/fin-acc/docs/inputs/

# 4. Phân tích SRS
python3 scripts/sync-srs.py projects/fin-acc

# 5. Về sau, khi framework có skill/rule mới
python3 scripts/sync-framework.py projects/fin-acc --apply
```

## init-project.py

Tạo `projects/<slug>/` gồm: `CLAUDE.md`, `project.yaml` (sinh từ `templates/`), cây thư mục `docs/`
(`inputs`, `outputs/{raws,tasks,context,designs}`), các file `docs/outputs/context/*.md`, và
`.claude/` (đồng bộ từ framework).

Script **không tạo, không clone, không liên kết repo code**. Mỗi dự án chỉ tham gia BE, chỉ FE, hoặc cả hai,
và mỗi repo giữ nguyên tên thật (không bị ép thành `<slug>-be` / `<slug>-fe`). Sau khi tạo dự án, tự clone
các repo vào `projects/<slug>/`.

```bash
python3 scripts/init-project.py --name "<tên hiển thị>" --slug <slug>
```

| Tham số | Bắt buộc | Mô tả |
|---|---|---|
| `--name` | Có | Tên hiển thị của dự án |
| `--slug` | Có | Tên thư mục; chỉ gồm chữ cái, chữ số, `-`, `_` |

Ví dụ:

```bash
python3 scripts/init-project.py --name "Tài chính - Kế toán" --slug fin-acc

# Sau đó clone repo theo vai trò của bạn, giữ nguyên tên repo
cd projects/fin-acc
git clone git@github.com:company/<fe-repo-name>.git      # dev chỉ làm FE thì không cần clone BE
```

Tiếp theo, mở `project.yaml` và `CLAUDE.md` của dự án, thay `<be-repo-name>` / `<fe-repo-name>` bằng tên thư mục
của repo vừa clone, và xóa dòng của vai trò bạn không tham gia (`project.yaml` để sẵn `be_repo` / `fe_repo` dưới dạng comment).

Lưu ý:
- Báo lỗi nếu `projects/<slug>` đã tồn tại.
- Nếu lỗi giữa chừng, script báo lỗi, thoát với mã `1` và xóa dự án vừa tạo (chỉ những gì lần chạy đó sinh ra).
- Không ghi đè file đã tồn tại.

## sync-srs.py

Đọc đúng **một** file `.xlsx` trong `docs/inputs/` (cùng tối đa một file prototype `.html`, chỉ đọc và báo cáo).
Mỗi sheet sinh ra một file `.md` trong `docs/outputs/raws/`.

```bash
python3 scripts/sync-srs.py projects/<slug>
```

Cách đặt tên file output:

| Sheet | File |
|---|---|
| `3.6 Học phí niên chế` (mã màn hình + tên) | `scr_3.6_hoc_phi_nien_che_raw.md` |
| Chứa từ "danh mục", "nguồn dữ liệu" hoặc "dữ liệu" | `ref_<tên>_raw.md` |
| Sheet khác | `00_<tên>_raw.md` |

Định dạng nội dung:
- Mỗi ô được ghi thành `- [Tên cột] giá trị`; ô có nền xanh `#1155CC` là header.
- Ảnh trong sheet màn hình được lưu tại `raws/assets/<mã màn hình>/dong<N>_<k>.<ext>` và được tham chiếu ngay tại dòng chứa ảnh.
- Ảnh trong sheet không phải màn hình, hoặc dùng tọa độ tuyệt đối, bị bỏ qua và in cảnh báo.

Lưu ý:
- File `raws/*.md` trùng tên sẽ bị **ghi đè**; không sửa tay các file này. File của sheet/ảnh đã bị xóa khỏi SRS **không** bị xóa.
- Báo lỗi nếu không có hoặc có nhiều hơn một file `.xlsx`/`.html`, hoặc nếu hai sheet sinh ra cùng một tên file.
- Workbook được xử lý toàn bộ trong bộ nhớ trước khi ghi, nên file lỗi không để lại output dở dang.
- Cần Pillow nếu SRS có ảnh; nếu không có, script báo lỗi.

## sync-framework.py

Copy `hooks/`, `rules/`, `skills/` (và `commands/` nếu có) cùng `settings.json` từ `.claude/` của framework vào `<project>/.claude/` (copy thật, không dùng symlink).
`settings.json` đăng ký hook load skill theo prompt; nếu dự án đã có `settings.json` riêng, lệnh sync báo xung đột và giữ nguyên file đó, bạn phải tự merge khối `hooks` vào.

```bash
python3 scripts/sync-framework.py projects/<slug>            # chạy thử, không ghi gì
python3 scripts/sync-framework.py projects/<slug> --apply    # ghi thay đổi
python3 scripts/sync-framework.py projects/<slug> --apply --overwrite
```

| Tham số | Mô tả |
|---|---|
| `--apply` | Ghi thay đổi; mặc định chỉ chạy thử (dry run) |
| `--overwrite` | Ghi đè các file đã bị sửa tay trong dự án |

Cách hoạt động:
- Hash SHA-256 của từng file được đồng bộ lưu trong `<project>/.claude/.framework-sync.json`.
- File trong dự án **chưa bị sửa** (hash khớp bản ghi) được cập nhật lên phiên bản của framework.
- File trong dự án **đã bị sửa tay** (hash khác cả bản ghi lẫn framework) được báo là `CONFLICTS` và giữ nguyên.
- Mã thoát `2` khi có xung đột, `0` trong các trường hợp còn lại.

Xử lý xung đột: xem lại các chỗ sửa tay, chuyển phần muốn giữ vào `CLAUDE.md` của dự án,
rồi chạy lại với `--overwrite`.
