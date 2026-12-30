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

Danh mục (mọi bản từ 0.7.5 đến 0.13.1 đều có dev log riêng, mới nhất ở trên):

| Bản | Dev log | Release notes |
| --- | --- | --- |
| 0.13.1 | [`0.13.1-devlog.md`](0.13.1-devlog.md) | [`../releases/0.13.1.md`](../releases/0.13.1.md) |
| 0.13.0 | [`0.13.0-devlog.md`](0.13.0-devlog.md) | [`../releases/0.13.0.md`](../releases/0.13.0.md) |
| 0.12.1 | [`0.12.1-devlog.md`](0.12.1-devlog.md) | [`../releases/0.12.1.md`](../releases/0.12.1.md) |
| 0.12.0 | [`0.12.0-devlog.md`](0.12.0-devlog.md) | [`../releases/0.12.0.md`](../releases/0.12.0.md) |
| 0.11.6 | [`0.11.6-devlog.md`](0.11.6-devlog.md) | [`../releases/0.11.6.md`](../releases/0.11.6.md) |
| 0.11.5 | [`0.11.5-devlog.md`](0.11.5-devlog.md) | [`../releases/0.11.5.md`](../releases/0.11.5.md) |
| 0.11.4 | [`0.11.4-devlog.md`](0.11.4-devlog.md) | [`../releases/0.11.4.md`](../releases/0.11.4.md) |
| 0.11.3 | [`0.11.3-devlog.md`](0.11.3-devlog.md) | [`../releases/0.11.3.md`](../releases/0.11.3.md) |
| 0.11.2 | [`0.11.2-devlog.md`](0.11.2-devlog.md) | [`../releases/0.11.2.md`](../releases/0.11.2.md) |
| 0.11.1 | [`0.11.1-devlog.md`](0.11.1-devlog.md) | [`../releases/0.11.1.md`](../releases/0.11.1.md) |
| 0.11.0 | [`0.11.0-devlog.md`](0.11.0-devlog.md) | [`../releases/0.11.0.md`](../releases/0.11.0.md) |
| 0.10.0 | [`0.10.0-devlog.md`](0.10.0-devlog.md) | [`../releases/0.10.0.md`](../releases/0.10.0.md) |
| 0.9.2 | [`0.9.2-devlog.md`](0.9.2-devlog.md) | [`../releases/0.9.2.md`](../releases/0.9.2.md) |
| 0.9.1 | [`0.9.1-devlog.md`](0.9.1-devlog.md) | [`../releases/0.9.1.md`](../releases/0.9.1.md) |
| 0.9.0 | [`0.9.0-devlog.md`](0.9.0-devlog.md) | [`../releases/0.9.0.md`](../releases/0.9.0.md) |
| 0.8.12 | [`0.8.12-devlog.md`](0.8.12-devlog.md) | [`../releases/0.8.12.md`](../releases/0.8.12.md) |
| 0.8.11 | [`0.8.11-devlog.md`](0.8.11-devlog.md) | [`../releases/0.8.11.md`](../releases/0.8.11.md) |
| 0.8.10 | [`0.8.10-devlog.md`](0.8.10-devlog.md) | [`../releases/0.8.10.md`](../releases/0.8.10.md) |
| 0.8.9 | [`0.8.9-devlog.md`](0.8.9-devlog.md) | [`../releases/0.8.9.md`](../releases/0.8.9.md) |
| 0.8.8 | [`0.8.8-devlog.md`](0.8.8-devlog.md) | [`../releases/0.8.8.md`](../releases/0.8.8.md) |
| 0.8.7 | [`0.8.7-devlog.md`](0.8.7-devlog.md) | [`../releases/0.8.7.md`](../releases/0.8.7.md) |
| 0.8.6 | [`0.8.6-devlog.md`](0.8.6-devlog.md) | [`../releases/0.8.6.md`](../releases/0.8.6.md) |
| 0.8.5 | [`0.8.5-devlog.md`](0.8.5-devlog.md) | [`../releases/0.8.5.md`](../releases/0.8.5.md) |
| 0.8.4 | [`0.8.4-devlog.md`](0.8.4-devlog.md) | [`../releases/0.8.4.md`](../releases/0.8.4.md) |
| 0.8.3 | [`0.8.3-devlog.md`](0.8.3-devlog.md) | [`../releases/0.8.3.md`](../releases/0.8.3.md) |
| 0.8.2 | [`0.8.2-devlog.md`](0.8.2-devlog.md) | [`../releases/0.8.2.md`](../releases/0.8.2.md) |
| 0.8.1 | [`0.8.1-devlog.md`](0.8.1-devlog.md) | [`../releases/0.8.1.md`](../releases/0.8.1.md) |
| 0.8.0 | [`0.8.0-devlog.md`](0.8.0-devlog.md) | [`../releases/0.8.0.md`](../releases/0.8.0.md) |
| 0.7.28 | [`0.7.28-devlog.md`](0.7.28-devlog.md) | [`../releases/0.7.28.md`](../releases/0.7.28.md) |
| 0.7.27 | [`0.7.27-devlog.md`](0.7.27-devlog.md) | [`../releases/0.7.27.md`](../releases/0.7.27.md) |
| 0.7.26 | [`0.7.26-devlog.md`](0.7.26-devlog.md) | [`../releases/0.7.26.md`](../releases/0.7.26.md) |
| 0.7.25 | [`0.7.25-devlog.md`](0.7.25-devlog.md) | [`../releases/0.7.25.md`](../releases/0.7.25.md) |
| 0.7.24 | [`0.7.24-devlog.md`](0.7.24-devlog.md) | [`../releases/0.7.24.md`](../releases/0.7.24.md) |
| 0.7.23 | [`0.7.23-devlog.md`](0.7.23-devlog.md) | [`../releases/0.7.23.md`](../releases/0.7.23.md) |
| 0.7.22 | [`0.7.22-devlog.md`](0.7.22-devlog.md) | [`../releases/0.7.22.md`](../releases/0.7.22.md) |
| 0.7.21 | [`0.7.21-devlog.md`](0.7.21-devlog.md) | [`../releases/0.7.21.md`](../releases/0.7.21.md) |
| 0.7.20 | [`0.7.20-devlog.md`](0.7.20-devlog.md) | [`../releases/0.7.20.md`](../releases/0.7.20.md) |
| 0.7.19 | [`0.7.19-devlog.md`](0.7.19-devlog.md) | [`../releases/0.7.19.md`](../releases/0.7.19.md) |
| 0.7.18 | [`0.7.18-devlog.md`](0.7.18-devlog.md) | [`../releases/0.7.18.md`](../releases/0.7.18.md) |
| 0.7.17 | [`0.7.17-devlog.md`](0.7.17-devlog.md) | [`../releases/0.7.17.md`](../releases/0.7.17.md) |
| 0.7.16 | [`0.7.16-devlog.md`](0.7.16-devlog.md) | [`../releases/0.7.16.md`](../releases/0.7.16.md) |
| 0.7.15 | [`0.7.15-devlog.md`](0.7.15-devlog.md) | [`../releases/0.7.15.md`](../releases/0.7.15.md) |
| 0.7.14 | [`0.7.14-devlog.md`](0.7.14-devlog.md) | [`../releases/0.7.14.md`](../releases/0.7.14.md) |
| 0.7.13 | [`0.7.13-devlog.md`](0.7.13-devlog.md) | [`../releases/0.7.13.md`](../releases/0.7.13.md) |
| 0.7.12 | [`0.7.12-devlog.md`](0.7.12-devlog.md) | [`../releases/0.7.12.md`](../releases/0.7.12.md) |
| 0.7.11 | [`0.7.11-devlog.md`](0.7.11-devlog.md) | [`../releases/0.7.11.md`](../releases/0.7.11.md) |
| 0.7.10 | [`0.7.10-devlog.md`](0.7.10-devlog.md) | [`../releases/0.7.10.md`](../releases/0.7.10.md) |
| 0.7.9 | [`0.7.9-devlog.md`](0.7.9-devlog.md) | [`../releases/0.7.9.md`](../releases/0.7.9.md) |
| 0.7.8 | [`0.7.8-devlog.md`](0.7.8-devlog.md) | [`../releases/0.7.8.md`](../releases/0.7.8.md) |
| 0.7.7 | [`0.7.7-devlog.md`](0.7.7-devlog.md) | [`../releases/0.7.7.md`](../releases/0.7.7.md) |
| 0.7.6 | [`0.7.6-devlog.md`](0.7.6-devlog.md) | [`../releases/0.7.6.md`](../releases/0.7.6.md) |
| 0.7.5 | [`0.7.5-devlog.md`](0.7.5-devlog.md) | [`../releases/0.7.5.md`](../releases/0.7.5.md) |
