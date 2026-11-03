# Changelog & Releases

Quản lý tài liệu phát hành của PyPAKMA 2.0, tách theo đối tượng người đọc:

> **Bắt đầu ở đây:** [`version_policy.md`](version_policy.md) là nguồn quy ước duy
> nhất — đọc trước khi viết bất kỳ bản nào. Tài liệu đó chứa khuôn mẫu
> sao-chép-được cho release notes và dev log, quy trình chốt bản (làm xong **một**
> bản thì commit + push ngay rồi mới sang bản kế tiếp) và giới hạn độ dài của
> `versions.json`.

- `releases/<version>.md` + `versions.json`: **release notes cho người dùng**
  (nguồn dữ liệu cho hộp thoại Versions). Chỉ mô tả thay đổi tính theo người dùng,
  hướng dẫn sử dụng và Known Issues; **không** chép tên tệp mã nguồn hay các mốc
  trung gian trong ngày vào đây.
- `devlog/<version>-devlog.md`: **nhật ký kỹ thuật cho người phát triển** (bảng
  Ngày / Nội dung / Tệp chính). Xem quy ước và danh mục trong `devlog/README.md`.
- `version_policy.md`: quy tắc đánh số bản, nhịp phát hành (tránh lạm phát bản
  nhỏ), quy trình chốt bản và cấu trúc tài liệu phát hành.
