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
