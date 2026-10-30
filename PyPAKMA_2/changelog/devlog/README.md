# Nhật ký phát triển PyPAKMA (Dev Log)

Thư mục này chứa **nhật ký dành cho người phát triển**: ghi lại từng thay đổi theo
ngày và theo **tệp mã nguồn** đã đụng tới, kể cả những thay đổi trung gian không
đưa vào bản phát hành.

Phân biệt rõ với `changelog/releases/`:

| Tài liệu | Người đọc | Nội dung |
| --- | --- | --- |
| `changelog/releases/<version>.md` | Người dùng, hội đồng nghiệm thu | Tính năng/thay đổi/sửa lỗi **tính theo người dùng**, hướng dẫn sử dụng, Known Issues. **Không** liệt kê tên tệp, không ghi các mốc trung gian. |
| `changelog/devlog/<version>-devlog.md` | Người phát triển | Bảng `Ngày / Nội dung / Tệp chính`, gồm cả sửa—revert trong ngày, số lượng test chạy được ở từng mốc, điều chỉnh nội bộ. |

Quy tắc ghi (xem thêm `changelog/version_policy.md`):

1. Khi chốt một bản, mục "Nhật ký kỹ thuật" được viết vào `devlog/<version>-devlog.md`,
   **không** nằm trong release notes.
2. Release notes chỉ để một dòng liên kết sang dev log tương ứng.
3. Dev log ghi **thêm mới**, không xoá lịch sử; nếu một mốc bị phủ bởi mốc sau thì
   ghi rõ "(đã thay thế bởi …)".

Danh mục:

| Bản | Dev log | Release notes |
| --- | --- | --- |
| 0.7.5 | [`0.7.5-devlog.md`](0.7.5-devlog.md) | [`../releases/0.7.5.md`](../releases/0.7.5.md) |
| 0.7.6 | [`0.7.6-devlog.md`](0.7.6-devlog.md) | [`../releases/0.7.6.md`](../releases/0.7.6.md) |
