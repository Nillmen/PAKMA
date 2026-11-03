# Version Policy - PyPAKMA

Tài liệu này là **quy ước bắt buộc** cho mọi bản phát hành của PyPAKMA_2.
Thành viên mới (người hoặc trợ lý AI) chỉ cần đọc hết tệp này là làm đúng:
cách đánh số, nhịp phát hành, khuôn mẫu trình bày, và thời điểm commit/push.

## 1. Định dạng số phiên bản

Format: `0.x.y`
- `0`: Giai đoạn phát triển hiện tại (chưa phát hành bản 1.0 ổn định).
- `x`: Bản lớn (major) theo tuần phát triển - mỗi tuần một bản lớn.
- `y`: Bản nhỏ (minor) trong cùng tuần - dùng cho các bản vá/bổ sung tiếp nối.

## 2. Quy tắc đánh số

- Mỗi tuần phát triển chỉ tăng `x` lên 1 đơn vị, không nhảy cóc.
- Trong cùng một tuần, mỗi lần chốt một nhóm việc vừa phải thì tăng `y` thêm 1
  (`0.8.0` → `0.8.1` → `0.8.2`).
- Bản `0.x.0` là bản chính của tuần; các bản `0.x.y` (`y > 0`) là bản tiếp nối.
- Tuần nghỉ phát triển thì bỏ trống số tuần (nghỉ tuần 6 thì không có `0.6.x`).
- Loạt `0.8.y` giữ nguyên `0.8`, chỉ tăng `y`; **không** nhảy sang `0.9` khi chưa
  hết tuần.

## 3. Nhịp phát hành - tránh "lạm phát phiên bản"

Mục tiêu: ít bản nhưng mỗi bản đủ dày để người dùng và hội đồng đọc hiểu.
Loạt `0.7.x` có 29 bản trong một tuần là **ví dụ phản diện**, không lặp lại.

- **Tối đa 3 bản/tuần** (`0.x.0`, `0.x.1`, `0.x.2`). Việc thứ tư trở đi phải gộp
  vào bản đã có hoặc dồn sang `0.x+1.0` của tuần sau.
- **Một bản = một nhóm việc đã chốt**, không phải một lần sửa. Gom các sửa nhỏ
  trong ngày vào cùng bản đang làm, chỉ tăng `y` khi nhóm việc đó đã xong và đã
  push.
- **Chưa commit/push bản đang làm thì bổ sung tiếp vào chính bản đó** (không bump
  `y` cho từng lần thêm việc).
- Thay đổi **không người dùng nào thấy** (chỉ tài liệu, tái cấu trúc nội bộ, dọn
  code chết, thêm test) thì **không tạo bản riêng** - gộp vào bản kế tiếp đang mở.
- Mỗi bản phải có **ít nhất một thay đổi người dùng nhận ra được**; nếu không, nội
  dung đó thuộc về bản sau.

## 4. Quy trình chốt một bản (bắt buộc, đúng thứ tự)

1. **Kiểm thử**: chạy toàn bộ pytest headless, ghi lại tổng số test đạt.
2. **Release notes**: viết `changelog/releases/<version>.md` theo khuôn mẫu mục 5.
3. **Dev log**: viết `changelog/devlog/<version>-devlog.md` theo khuôn mẫu mục 6.
4. **Đăng ký bản**: thêm/cập nhật mục trong `changelog/versions.json` (mục 8).
5. **Commit đúng một lần cho đúng bản đó** rồi **push ngay**:
   - thông điệp gợi ý: `<version>: <tóm tắt 1 dòng>` hoặc
     `feat(scope): ... (0.8.y)` như các bản trước;
   - **không** commit gộp nhiều phiên bản trong một lần commit;
   - **không** để nhiều bản chờ push rồi đẩy một lượt.
6. **Chỉ sau khi push** mới bắt đầu bản kế tiếp (bump `y`, cập nhật
   `current_version`). Nhờ vậy mỗi bản trên `main`/nhánh chung luôn là một mốc
   đầy đủ, tách bạch, truy vết được.

Nếu một bản đã hoàn thành nhưng chưa push: **push trước**, không nhân cơ hội đó
gộp thêm việc của bản sau.

## 5. Cấu trúc bắt buộc của release notes

Khuôn mẫu (sao chép nguyên khung, thay nội dung):

```markdown
# PyPAKMA - Version 0.8.N
- **Tuần phát triển**: Tuần 8
- **Ngày phát hành**: 2026-11-02
- **Trạng thái**: Hoàn thành — chốt ngày 2026-11-02, chuyển sang 0.8.N+1

## Tóm tắt Bản phát hành
Một đoạn 4-7 câu văn xuôi, nêu cái đang trục trặc trước bản này, cái người
dùng được sau bản này, và điều gì không đổi (kết bằng câu về tệp `.pap`).

## Chi tiết Thay đổi
### Fixed            (đứng đầu nếu bản chủ yếu sửa lỗi)
- **Tên thành phần**: 1-3 câu mô tả hành vi người dùng thấy.
  - chi tiết phụ, khi một mục gồm nhiều ý.

### Added
- ...

### Changed
- ...

### Removed          (tuỳ chọn)
### Notes            (tuỳ chọn)
### Known Issues     (tuỳ chọn, LUÔN nằm cuối mục Chi tiết)

## Nhật ký kỹ thuật
Chi tiết từng thay đổi theo ngày/tệp (dành cho người phát triển) nằm ở `changelog/devlog/0.8.N-devlog.md`.

## Ghi chú           (tuỳ chọn, LUÔN nằm sau Nhật ký kỹ thuật)
- Lý do chọn cách làm, phạm vi cố ý không làm, các bất biến đã kiểm.
```

Thứ tự và sự có mặt của từng mục (đã đối chiếu toàn bộ `0.1.0`-`0.7.28`):

- **Bản sửa lỗi là chính** thì `### Fixed` đứng **đầu** rồi mới tới `Added` /
  `Changed` (0.7.20, 0.7.21, 0.7.22, 0.7.25, 0.7.27, 0.7.28); bản bình thường
  theo `Added` → `Changed` → `Fixed`.
- Chỉ dùng các mục con trong khung trên (`Added`, `Changed`, `Fixed`, `Removed`,
  `Notes`, `Known Issues`), bỏ mục rỗng. Không dùng `Improved`, `i18n`,
  `Kiểm thử` hay tiêu đề tự đặt trong release notes.
- `### Known Issues` là **mục con cuối cùng của `## Chi tiết Thay đổi`**, không
  phải mục `##` riêng (0.7.1-0.7.4, 0.7.10, 0.7.11); 0.7.28 là ngoại lệ cũ.
- `## Ghi chú` đứng **sau** `## Nhật ký kỹ thuật`, là mục cuối cùng của tệp
  (0.7.8, 0.7.18, 0.7.19, 0.7.20, 0.7.21, 0.7.25). Đặt trước Nhật ký là sai.
- Độ dày: bản thường **1,4-3 KB** (4-8 gạch đầu dòng); bản gộp nhiều việc có
  thể tới ~5 KB; dưới 1 KB thường là viết quá sơ (đúng như loạt 0.7.0-0.7.4).

Quy tắc nội dung:

- Người đọc là **người dùng và hội đồng nghiệm thu**: mô tả theo trải nghiệm,
  không liệt kê **tên tệp mã nguồn**, tên lớp/hàm, mã testcase (`TC7-...`), số đo
  nội bộ (px, số khóa i18n), hay các mốc trung gian trong ngày.
- Mỗi gạch đầu dòng bắt đầu bằng **Tên thành phần** in đậm (tab, nút, hộp thoại,
  thuật ngữ người dùng) rồi mới tới hành vi, độ dài 1-3 câu.
- Khi một mục gồm nhiều ý, tách thành **gạch đầu dòng con thụt 2 dấu cách**
  (`  - `) thay vì nhồi một câu dài (0.7.1, 0.7.2, 0.7.10, 0.7.11, 0.7.26).
- Trong `## Tóm tắt Bản phát hành`, in đậm **tên thành phần**; nêu cái đang sai
  trước bản này, không chỉ nêu cái mới có.
- Luôn nêu rõ **định dạng tệp `.pap` có đổi hay không** (ở phần tóm tắt hoặc mục
  `Changed`), vì đó là câu hỏi đầu tiên của người dùng cũ.
- Số phiên bản **không** viết tay vào mã: `versions.json` là nguồn duy nhất.
- Ví dụ cùng chuẩn để đối chiếu: `0.7.8` (bản nhỏ, có Ghi chú), `0.7.20`
  (Fixed đứng đầu + Ghi chú dài), `0.7.25`, `0.7.28`.
- Bản `0.8.x` viết theo chuẩn này: `0.8.7`, `0.8.10`, `0.8.12` là mẫu đủ ý.

## 6. Cấu trúc bắt buộc của dev log

Khuôn mẫu:

```markdown
# Dev Log 0.8.N — Tuần 8

> Nhật ký kỹ thuật dành cho người phát triển, tách khỏi release notes
> (`changelog/releases/0.8.N.md`) theo quy ước trong [`README.md`](README.md).

- **Bản**: 0.8.N
- **Ngày chốt**: 2026-11-02
- **Test tại thời điểm chốt**: <n>/<n> pass

| Ngày | Nội dung | Tệp chính |
| --- | --- | --- |
| 2026-11-02 | Việc đã làm, kể cả sửa—revert trong ngày | `đường/dẫn/tệp.py` |
```

- Dev log ghi **thêm mới**, không xoá lịch sử; mốc bị phủ thì ghi
  "(đã thay thế bởi …)".
- Mọi chi tiết bị cấm ở release notes (tên tệp, tên lớp, mã testcase, số đo) đều
  thuộc về đây.
- Dev log dùng chung thư mục `changelog/devlog/`, tên tệp `<version>-devlog.md`.

## 7. Đánh số kiểm thử

- Một chuỗi kiểm thử được đặt theo tuần (ví dụ `TC7-01`, `TC7-02`, …) và **nối tiếp
  dần**, mỗi khi bổ sung bộ test mới thì lấy số tiếp theo của chuỗi đã có.
- **Không mở chuỗi mới (`TC8-…`) khi chuỗi cũ chưa được duyệt / chốt**; chỉ chuyển
  sang prefix mới khi bắt đầu một giai đoạn đánh số mới đã được thống nhất.
- Mã trong tài liệu, tên hàm test và docstring phải trùng nhau để truy vết được từ
  sheet "Thiết kế Testcase" tới hàm kiểm thử. Mã testcase chỉ xuất hiện ở dev log.

## 8. Đăng ký bản phát hành

- `changelog/versions.json` là **nguồn dữ liệu duy nhất** cho hộp thoại Versions và
  cho số phiên bản hiển thị (About, tiêu đề cửa sổ).
- Khối đầu tệp giữ đúng các khóa: `system`, `product`, `current_version`,
  `current_week`, `versioning`, rồi tới mảng `versions`. Không đổi tên khóa, không
  bỏ khóa (mã đọc `current_version` và `versions`).
- Mỗi mục trong `versions` có: `version`, `week`, `release_date`, `title`,
  `summary`, `is_current`, `file`, `highlights`.
- Giới hạn độ dài để hộp thoại Versions đọc được (lấy mức các bản `0.7.x`
  làm chuẩn):
  - `title` ≤ 90 ký tự, một dòng, không xuống dòng;
  - `summary` 300-500 ký tự, 3-5 câu, **cùng văn phong release notes**
    (không tên tệp, không mã testcase);
  - `highlights` 3-5 mục, mỗi mục ≤ 120 ký tự, nêu điều người dùng thấy.
- Mục của các bản cũ (`0.1.0`-`0.7.x`) giữ nguyên như đã đăng ký, **không viết lại**
  theo giới hạn trên; mọi mục thêm mới hoặc sửa lại từ nay phải đúng giới hạn.
- `current_version` và `is_current` phải trỏ đúng bản mới nhất; chỉ **một** mục có
  `is_current: true`.
- `file` trỏ tới `releases/<version>.md` đã tồn tại (kèm `devlog/<version>-devlog.md`).
- Hộp thoại Versions nhóm theo `0.x`; danh sách thả xuống chỉ xuất hiện khi bản lớn
  đó có nhiều hơn một bản nhỏ.

## 9. Danh sách kiểm tra trước khi commit

- [ ] Đã chạy toàn bộ pytest headless và ghi tổng số test đạt.
- [ ] `releases/<version>.md` đúng khuôn mẫu mục 5, không còn tên tệp / mã testcase.
- [ ] Đúng thứ tự mục: `### Fixed` đứng đầu nếu bản sửa lỗi; `### Known Issues`
      là mục con cuối của `## Chi tiết Thay đổi`; `## Ghi chú` nằm **sau**
      `## Nhật ký kỹ thuật`.
- [ ] `devlog/<version>-devlog.md` đã có, bảng Ngày/Nội dung/Tệp chính đầy đủ.
- [ ] `versions.json` hợp lệ, `current_version`/`is_current` đúng, mục mới nằm đầu.
- [ ] `devlog/README.md` đã thêm dòng cho bản mới.
- [ ] Commit **chỉ** chứa bản này, rồi **push ngay** trước khi sang bản kế tiếp.
