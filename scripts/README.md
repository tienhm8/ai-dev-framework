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
| `sync-handbook.py` | Cài hoặc cập nhật skill `aisoft-backend-coding` từ repo handbook nội bộ |
| `sync-framework.py` | Đẩy skills/rules/hooks (và commands, nếu có) cùng `settings.json` từ framework xuống dự án |

### sync-handbook.py

```bash
python3 scripts/sync-handbook.py --repo <git-url> --apply    # cài lần đầu
python3 scripts/sync-handbook.py                             # xem có bản mới không
python3 scripts/sync-handbook.py --apply                     # cập nhật
```

| Tham số | Mô tả |
|---|---|
| `--repo` | Git URL của repo handbook; chỉ cần ở lần đầu, script tự lưu lại |
| `--ref` | Nhánh hoặc tag, mặc định `main` |
| `--apply` | Ghi thay đổi; mặc định chỉ chạy thử (dry run) |
| `--overwrite` | Ghi đè khi bản đã cài bị sửa tay |

Cần quyền đọc repo handbook qua Git. Skill này là tài liệu nội bộ, còn repo framework công khai, nên bản cài và URL đã lưu nằm trong `.gitignore`: mỗi máy tự cài một lần. Sau khi cập nhật, chạy `sync-framework.py` để đẩy xuống các dự án. Muốn sửa nội dung skill thì tạo merge request ở repo handbook, không sửa bản đã cài.
