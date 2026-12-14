# Pull Request

> Tác giả PR điền đầy đủ trước khi yêu cầu review. Thiếu mục bắt buộc (*) thì người review trả PR lại mà không xem code. Mục nào không áp dụng thì ghi "Không" kèm lý do ngắn, không xóa mục. Quy trình tạo PR: [pr-create](../SKILL.md). Giới hạn cứng: [git-workflow rule](../../../rules/git-workflow.md).

## 1. Vấn đề và mục tiêu (*)
- Task / Issue (`TASK-ID`):
- Yêu cầu / User Story / AC liên quan:
- Tài liệu thiết kế (ADR, thiết kế):
- Gói bàn giao phát triển (link hoặc dán; nếu PR do AI tạo):
- Vấn đề cần giải quyết (với lỗi: cách tái hiện):

## 2. Loại thay đổi (*)
- [ ] Thay đổi hành vi (tính năng / sửa lỗi)
- [ ] Chỉ refactor (hành vi bên ngoài không đổi)
- [ ] Khác:

## 3. Tác động (*)

| Hạng mục | Có/Không | Chi tiết |
|---|---|---|
| Dữ liệu / schema / migration | | Bảng nào, lượng dữ liệu, khóa bảng, có tương thích ngược với code đang chạy không? |
| API / hợp đồng với bên gọi | | Có thay đổi phá vỡ không? |
| Job / tác vụ nền / message / event | | Chạy lại có idempotent không? |
| Cache | | Key, TTL, khi nào bị xóa |
| Cấu hình / biến môi trường | | Đã đặt giá trị cho mọi môi trường chưa? |
| Xác thực / phân quyền / dữ liệu nhạy cảm | | Mức phân loại dữ liệu |
| Dependency mới | | Lý do |

## 4. Phạm vi (*)
- Trong phạm vi:
- Ngoài phạm vi (cố ý không làm):
- File thay đổi và nghiệp vụ xử lý (lấy từ diff; Nguồn là BR/AC/mục SRS/ticket, hoặc "Quyết định kỹ thuật"):

| File | Loại | Nghiệp vụ xử lý | Nguồn | Vị trí |
|---|---|---|---|---|
| | Thêm / Sửa / Xóa | | | `file:dòng` |

## 5. Kiểm thử (*)
PR do AI tạo: dẫn chiếu gói bàn giao, không chép lại. PR do người làm: điền bên dưới.
- Test đã thêm/sửa, gắn mã AC:
- Lệnh đã chạy và kết quả (passed / failed / skipped), hoặc link CI:
- Kiểm thử thủ công / ảnh chụp màn hình (nếu có giao diện):
- Kiểm tra chưa chạy và lý do:

```text
```

## 6. Rủi ro và triển khai
- Mức rủi ro: Thấp / Trung bình / Cao
- Thứ tự triển khai (code trước hay migration trước), feature flag:
- Cách rollback:
- Theo dõi sau triển khai (log, metric, alert):

## 7. Điểm người review cần xem kỹ
PR do AI tạo: dẫn chiếu gói bàn giao. PR do người làm: phần rủi ro cao, logic phức tạp, chỗ lệch so với thiết kế.

## 8. Checklist của tác giả PR
- [ ] Tôi đã tự đọc lại diff; không có file ngoài phạm vi, code debug hay secret.
- [ ] Đã chạy build, lint và test; kết quả nằm ở mục 5.
- [ ] Tài liệu liên quan đã được cập nhật.
- [ ] Kích thước PR hợp lý; nếu lớn thì nêu lý do (code sinh tự động, đổi tên hàng loạt) hoặc đã tách.

## 9. Ghi nhận việc AI hỗ trợ (nếu có dùng AI)
- AI đã làm gì:
- Tệp/khu vực AI đã xem:
- Hạn chế đã biết:
- Người xác nhận:
