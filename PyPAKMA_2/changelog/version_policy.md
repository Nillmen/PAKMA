# Version Policy - PyPAKMA

Format: `0.x.y`
- `0`: Giai đoạn phát triển hiện tại (chưa phát hành bản 1.0 ổn định).
- `x`: Bản lớn (major) theo tuần phát triển - mỗi tuần một bản lớn.
- `y`: Bản nhỏ (minor) trong cùng tuần - dùng cho các bản vá/bổ sung tiếp nối.

## Quy tắc đánh số
- Mỗi tuần phát triển chỉ tăng `x` lên 1 đơn vị, không nhảy cóc.
- Trong cùng một tuần, mỗi lần bổ sung/sửa lỗi vừa phải thì tăng `y` thêm 1 (`0.7.0` → `0.7.1` → `0.7.2`).
- Giữ `y` trong khoảng nhỏ (khuyến nghị `0.0` - `0.3`). Nếu một tuần cần nhiều hơn 3 bản nhỏ, gộp nội dung thành một bản `0.x.0` mới thay vì tăng `y` liên tục, tránh `y` lớn gây lộn xộn.
- Bản `0.x.0` là bản chính của tuần; các bản `0.x.y` (`y > 0`) là bản tiếp nối của cùng tuần đó.
- Tuần nghỉ phát triển thì bỏ trống số tuần (ví dụ nghỉ tuần 6 thì không có `0.6.x`).

## Cấu trúc bản phát hành
Mỗi bản nằm trong `changelog/releases/<version>.md` với các mục:
- Tóm tắt Bản phát hành
- Chi tiết Thay đổi: Added, Changed, Fixed
- Known Issues (nếu có)

## Đăng ký bản phát hành
- `changelog/versions.json` là nguồn dữ liệu duy nhất cho hộp thoại Versions.
- Trường `current_version` và `is_current` phải trỏ đúng bản mới nhất.
- Hộp thoại Versions nhóm theo `0.x`; danh sách thả xuống chỉ xuất hiện khi bản lớn đó có nhiều hơn một bản nhỏ.
