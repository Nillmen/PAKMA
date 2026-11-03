# Cần cập nhật gì trong “Báo cáo Tiến độ Tiểu luận Chuyên ngành (Tuần 5).docx”

> Tệp nguồn: `C:\Users\Bin77\Documents\NCKH\Báo cáo\Báo cáo Tiến độ Tiểu luận Chuyên ngành (Tuần 5).docx`
> Đối chiếu với trạng thái mã nguồn hiện tại của `PyPAKMA_2` (ngày 31/10/2026).
> Đây là ghi chú tạm để sửa docx, xoá được sau khi dùng.

---

## 0. Số liệu chuẩn để đối chiếu

> **Phạm vi đã chốt**: báo cáo dừng ở **Tuần 7 — phiên bản 0.7.28**; mốc **0.8.0 (Tuần 8) chưa đưa vào** báo cáo này.
> **Tuần 6 cố tình bỏ trống** — mọi bản 0.7.x đều rơi vào Tuần 7, nên báo cáo chỉ có một mục “Giai đoạn 3 (Tuần 7)” và một mục “Kiểm thử Tuần 7”, không tách mục Tuần 6.

| Hạng mục | Báo cáo đang ghi | Trạng thái thật hiện nay | Nguồn kiểm chứng |
| --- | --- | --- | --- |
| Phiên bản chốt | không nêu | **0.7.28** (0.8.0 để báo cáo sau) | `changelog/releases/0.7.28.md` |
| Tuần phát triển | Tuần 5 | **Tuần 7** | `releases/0.7.28.md` → “Tuần phát triển” |
| Số bản phát hành | không nêu | **35 bản** (0.1.0 → 0.7.28; tệp 0.8.0 không tính) | `changelog/releases/*.md` |
| Nhật ký kỹ thuật tách riêng | chưa có | **24 devlog** (0.7.5 → 0.7.28) | `changelog/devlog/*-devlog.md` |
| Kiểm thử tự động | 81 TC thủ công | **404/404 pass** + **TC7-01 → TC7-148** | `devlog/0.7.28-devlog.md` |
| Widget Tab Animation | 32 | **35** (`ANIMATION_WIDGET_LABELS`) | `gui/widget/__init__.py` |
| Khoá i18n | 728 | **1052** khoá (en/vi/de cùng bộ) | `resources/i18n/en.json` |

---

## 1. Sửa số liệu đã sai (bắt buộc)

| # | Vị trí (tìm theo chuỗi) | Đang ghi | Sửa thành |
| --- | --- | --- | --- |
| 1.1 | Trang bìa – `Ngày 3 tháng 10 năm 2026` | 3/10/2026 | **Ngày 31 tháng 10 năm 2026** (ngày chốt 0.7.28) |
| 1.2 | Trang bìa – `ĐỀ CƯƠNG TIỂU LUẬN CHUYÊN NGÀNH…` | “Đề cương” | **“BÁO CÁO TIẾN ĐỘ TUẦN 7”** + thêm dòng **“Phiên bản 0.7.28”** dưới tên đề tài (đề cương đã tách sang `document/Đề cương đề tài nhóm 3.docx`) |
| 1.3 | Ch.2 › Giai đoạn 2 – `Hoàn thiện Tab Animation với 32 loại widget…` | 32 | **35** |
| 1.4 | Ch.3 › Phạm vi dự án – `Phân hệ Hoạt họa & Đồ thị trực quan (Tab Animation, 32 Widgets)` | 32 | **35** |
| 1.5 | Ch.3 › Bảng 3.2 (Use Case) – UC-04: `Đặt và cấu hình 32 loại widgets` | 32 | **35** |
| 1.6 | Ch.2 › Bảng 2.1 – dòng Giai đoạn 3: `Tab Animation (32 Visual Widgets, Graphics Modifiers)…` | 32 + trạng thái `KẾ HOẠCH` | **35** + trạng thái **HOÀN THÀNH (100%)** (xem thêm 2.1) |
| 1.7 | Ch.6 › Tuần 5 – `32 Widgets hoạt cảnh và khả năng kết xuất đồ họa…` | 32 | **35** |
| 1.8 | Kết luận › Hạn chế – `Tab Animation (32 Visual Widgets) và Động cơ vi phân PME đang trong quá trình lập trình` | mâu thuẫn với chương 6 (đã kiểm thử cả PME và Animation) | Viết lại: hai phân hệ **đã hoàn thành**; hạn chế thật nằm ở mục 2.7 |
| 1.9 | Kết luận › Hướng phát triển – `Tuần 4 - 6 (Giai đoạn 3)…`, `Tuần 7 - 10 (Giai đoạn 4)…`, `Tuần 11 - 15 (Giai đoạn 5)` | mốc đã trôi + đánh số giai đoạn khác Bảng 2.1 | Xem 2.7 |
| 1.10 | Kết luận – `Trải qua 4 tuần làm việc… đã hoàn thành… Giai đoạn 2` | 4 tuần + chỉ nhắc Giai đoạn 2 | **5 tuần làm việc thực tế** (tuần 2, 3, 4, 5 và tuần 7 — tuần 6 cố tình bỏ trống) + bổ sung kết quả **Giai đoạn 3 (0.7.28)** |
| 1.11 | Bảng 6.30 (Độ phủ kiểm thử) – dòng `Dynamic i18n (728 keys)` | 728 | **1052** |
| 1.12 | Bảng 6.30 – cột `Số Bug phát hiện` đang bằng đúng `Số lượng TC`, cột `Số Bug đã fix` = 0 nhưng trạng thái vẫn `ĐẠT CHUẨN` | vô lý về logic | Tách đúng 3 cột: TC / Bug phát hiện / Bug đã fix (đếm theo số Bug Report thực tế của từng tuần) |

**Lỗi đánh số trong thân bài** — câu dẫn dùng số **thứ tự bảng phẳng** (1, 2, 3, 5, 6, 7, 12, 16, 21) trong khi caption dùng số **theo chương** (1.1, 2.1, 3.2, 4.1, 6.1…). Sửa lại thành:

| Câu dẫn đang ghi | Vị trí | Phải là |
| --- | --- | --- |
| `…như được trình bày trong Bảng 1:` | Ch.1 › Đối tượng, Phạm vi | **Bảng 1.1** |
| `…được tổng hợp trong Bảng 2:` | Ch.1 › Công nghệ và công cụ | **Bảng 1.2** (caption hiện cũng là “Bảng 1.1” — trùng số, xem dưới) |
| `Hình 2 minh họa sơ đồ kiến trúc phân rã…` | Ch.1 › Công nghệ | **Hình 1.2** |
| `Bảng 3 tóm lược các giai đoạn mốc chính…` | Ch.2 › Phân chia chức năng | **Bảng 2.1** |
| `…được trình bày trong Bảng 5:` | Ch.3 › Các chức năng | **Bảng 3.1** (đặc tả 8 PM Node) |
| `Bảng 6 tổng hợp danh mục các nhóm Use Case…` | Ch.3 › Use Case | **Bảng 3.2** |
| `…được mô tả trong Bảng 7:` | Ch.4 › Kiến trúc phân tầng | **Bảng 4.1** |
| `…được minh họa trong Hình 6:` | Ch.4 › Kiến trúc phân tầng | **Hình 4.1** |
| `Bảng 12 trình bày bảng Test Case… Tuần 2` | Ch.6 › Tuần 2 | **Bảng 6.1** |
| `Bảng 16 trình bày bảng Test Case… Tuần 3` | Ch.6 › Tuần 3 | **Bảng 6.5** |
| `Bảng 21 trình bày bảng Test Case… Tuần 4` | Ch.6 › Tuần 4 | **Bảng 6.10** |

- Danh mục bảng biểu (và thân bài) có **hai “Bảng 1.1”**: “Bảng phân định 4 thực thể” (đúng) và “Danh mục công nghệ và vai trò kỹ thuật” (caption cần đổi thành **Bảng 1.2**; sửa cả trong danh mục).

---

## 2. Bổ sung nội dung mới (tuần 7, mốc chốt 0.7.28)

### 2.1 Chương 2 › “Kết quả dự kiến và Tiến độ thực tế đạt được”

Thêm một tiểu mục mới ngay sau “Giai đoạn 2 (Mốc tuần 4 & 5)”, **chỉ nói về Tuần 7** và dừng ở 0.7.28:

- **Giai đoạn 3 (Tuần 7 — chốt 0.7.28)** — toàn bộ 0.7.5 → 0.7.28 (110 → 404/404 test, TC7-01 → TC7-148) đều nằm trong tuần này, nên trình bày theo nhóm việc chứ không chia tuần:
  - 0.7.5 – 0.7.9: khung nhắc “chưa có ảnh” + đồng hồ giữ tỉ lệ (0.7.5); nhớ ngôn ngữ giữa các lần chạy, dịch hộp thoại Qt (0.7.6); chặn chuỗi viết cứng và dịch nốt chữ sót (0.7.7–0.7.8); tên tab thuộc tính dịch theo ngôn ngữ (0.7.9).
  - 0.7.10 – 0.7.11: chuẩn hoá trục Oxy/HUD, đại tu hộp thoại Thuộc tính (Geometry gộp, Event builder).
  - 0.7.12 – 0.7.16: hộp Cài đặt ứng dụng, 31 hình mẫu dựng sẵn, lật ảnh, TextViewWidget, sửa đỉnh đa giác.
  - 0.7.17 – 0.7.21: nhập vị trí 2 chế độ, sửa 4 lỗi tab thuộc tính, thang chia độ 10 mục, thuộc tính thang đo đồ thị.
  - 0.7.22 – 0.7.23: tách Spacing khỏi Graduation, kịch bản sự kiện cho dụng cụ đo.
  - 0.7.24 – 0.7.26: xuất ảnh, khung bắt đầu video, ảnh trên đỉnh chuỗi vector.
  - 0.7.27 – 0.7.28: dọn họ lỗi cắt/đè chữ khi phóng to (đồ thị, hệ toạ độ, đồng hồ kim, nhiệt kế, hình có nhãn bốn cạnh).
- Thêm một câu ngay dưới tiểu mục: “Tuần 6 không triển khai nội dung kỹ thuật nào; khối lượng của tuần 6 được dồn sang tuần 7 và hoàn tất ở bản 0.7.28.”
- Cập nhật **Bảng 2.1 (kế hoạch tiến độ)** — ba dòng đang lệch thực tế:

| Dòng | Đang ghi | Sửa thành |
| --- | --- | --- |
| Giai đoạn 2 | `Tuần 4 - 5`, trạng thái `ĐANG TRIỂN KHAI` | `Tuần 4 - 5`, **HOÀN THÀNH (100%)** |
| Giai đoạn 3 | `Tuần 6 - 10`, `32 Visual Widgets`, trạng thái `KẾ HOẠCH` | **`Tuần 7`** (tuần 6 bỏ trống), **35 widget**, **HOÀN THÀNH (100%) — chốt 0.7.28** |
| Giai đoạn 4 | `Tuần 11 - 15`, `KẾ HOẠCH` | giữ nội dung, đổi thành `Tuần 8 - 15` hoặc `Tuần 9 - 15` cho khớp mốc mới |

- **Đánh số giai đoạn đang có hai hệ khác nhau** (hội đồng rất dễ bắt): Bảng 2.1 dùng Giai đoạn 0→4, còn Kết luận dùng Giai đoạn 3/4/5 cho cùng nội dung (Kết luận ghi “Tuần 4-6 Giai đoạn 3 = PME/RK4/PASCL”, trong khi Bảng 2.1 ghi Giai đoạn 3 = Animation). Nên chọn **một hệ** (đề xuất giữ Bảng 2.1: 0→4) và sửa lại Kết luận theo hệ đó.
- **Không** đưa 0.8.0 vào báo cáo này; nếu bị hỏi thì trả lời 0.8.0 là mốc kế tiếp (tuần 8).

### 2.2 Chương 3 › “Các chức năng của phần mềm & Yêu cầu chức năng”

Bổ sung các chức năng đã có trong mã nguồn nhưng báo cáo chưa nêu:

- Hộp **Cài đặt** cấp ứng dụng (ngôn ngữ, cỡ chữ, thư mục mặc định, in, nhớ kích thước cửa sổ) — 0.7.12.
- **Thư viện 31 hình mẫu** dựng sẵn cho đối tượng ảnh + lật ngang/dọc + xuất ảnh — 0.7.13, 0.7.14, 0.7.24.
- **Hai chế độ nhập vị trí**: Công thức / Đơn giản (chọn vật + điểm neo + khoảng dời) — 0.7.17.
- **Thang chia độ 10 mục** kiểu PAKMA + dãy điện trở 3 tham số — 0.7.20.
- **Thuộc tính thang đo đồ thị** đủ 20 ô (vị trí trục, chỗ đặt số, ô lưới, nhãn khoa học, giá trị hai đầu mút) — 0.7.21.
- **Đồng hồ**: gắn kim giờ/phút với biến; **Tam giác**: chọn 4 hướng — 0.7.19.
- **Kịch bản sự kiện** (`onChange`) cho dụng cụ đo bằng chuột — 0.7.23.
- **Video**: khung bắt đầu, kích thước gốc, dòng số khung — 0.7.25.
- **Ảnh trên đỉnh chuỗi vector** (gán/xoá/lật/xuất/dời gốc) — 0.7.26.
- **TextViewWidget** (xem văn bản/HTML chỉ đọc, tự nạp lại khi tệp đổi) — 0.7.15.

### 2.3 Chương 4 › Bảng 4.3 “Thành phần, công cụ Animation”

Bảng có 30 dòng = tiêu đề + **29 công cụ**, trong khi palette thực tế là **35 mục** chia 3 nhóm (`ANIMATION_WIDGET_GROUPS`): *Input controls* (6), *Shapes & drawing* (16), *Gauges & measurement* (13).

**Thiếu đúng 7 công cụ** (không phải 6):

| Tên công cụ | Nhóm thật trong palette | Mô tả ngắn |
| --- | --- | --- |
| Line | Shapes & drawing | Đoạn thẳng có kiểu đầu mút (không đầu, mũi tên, móc…) |
| Triangle | Shapes & drawing | Tam giác, chọn hướng Lên/Xuống/Trái/Phải |
| Resistor chain | Shapes & drawing | Chuỗi ô điện trở, ba tham số: hệ số chiều dài ô / độ dày nét / bề rộng ô |
| Text view | Shapes & drawing | Khung xem văn bản/HTML chỉ đọc, nguồn là tệp hoặc nội dung |
| Clock | Gauges & measurement | Đồng hồ kim gắn với biến mô hình (kim giờ/phút) |
| Scale | Gauges & measurement | Thang chia độ 10 mục, bám theo phần tử tham chiếu |
| Video | Gauges & measurement | Phát video trên Canvas, có khung bắt đầu/kích thước gốc |

Lưu ý khi đếm: dòng STT 1 **“Select / Move”** không phải một mục trong 35 mục palette (đó là chế độ chọn trên Canvas). Giữ dòng này thì bảng thành 29 + 7 = **36 dòng**; sửa tiêu đề/ghi chú thành *“35 công cụ trong sidebar + công cụ Select/Move”* hoặc bỏ Select/Move ra khỏi bảng cho khớp con số 35.

Nếu không muốn sửa tay từng dòng, có thể sinh lại toàn bộ Bảng 4.3 từ `gui/widget/__init__.py` (`ANIMATION_WIDGET_LABELS` + `ANIMATION_WIDGET_GROUPS`) để bảo đảm đúng thứ tự và đúng nhóm.

### 2.4 Chương 4 › “Hệ thống 8 Hộp thoại Thuộc tính PMDialog”

Mục này giờ không còn đúng: hộp thoại thuộc tính đã **đại tu thành một khung tab dùng chung** (0.7.11) và có thêm tab của thành phần mới. Nên viết lại thành:

- Cấu trúc tab chung: Hình học (Ort + góc) › Hiển thị › Hệ toạ độ › Ảnh/Video/Trượt/Kim › Kịch bản sự kiện.
- Tab đặc thù đã bổ sung: **Digits** (0.7.18), **Clock**, **Triangle** (0.7.19), **Scale** (0.7.20), **Text view** (0.7.15), **Ảnh cho chuỗi vector** (0.7.26).
- Tiêu đề tab đi qua bộ từ điển `TITLE_KEYS` (25 tiêu đề) nên đổi ngôn ngữ là đổi chữ (0.7.9).
- **Sửa thêm 3 chỗ khác còn ghi “8 hộp thoại”**: dòng `Dialogs:` trong Bảng 4.1 (Presentation Layer), gạch đầu dòng `Lập trình 8 Hộp thoại thuộc tính PMDialog…` ở Ch.2 Giai đoạn 1, và `Thiết lập hệ thống 8 Hộp thoại cấu hình thuộc tính PMDialog` ở Kết luận; cả ba nên đổi thành “8 khối PM Node, mỗi khối một tab cấu hình trong hộp thoại Thuộc tính dùng chung”.
- TC2-05 trong Ch.6 cũng ghi `Mở 8 PM Dialogs chuyên biệt` → sửa theo cùng cách.

### 2.5 Chương 4/5 › Thêm mục về quản lý phiên bản

Đề nghị chèn một tiểu mục ngắn (Ch.4 hoặc Ch.5 “Cấu trúc chương trình”):

- Lịch sử phát hành nằm trong `PyPAKMA_2/changelog/`:
  - `versions.json` — nguồn duy nhất cho hộp thoại **Lịch sử phiên bản** và tiêu đề cửa sổ/About.
  - `releases/<version>.md` — release notes **cho người dùng** (không nêu tên tệp, không nêu mốc trung gian).
  - `devlog/<version>-devlog.md` — **nhật ký kỹ thuật** cho người phát triển (bảng Ngày / Nội dung / Tệp chính).
- Hiện có 35 bản phát hành (0.1.0 → 0.7.28) với 24 devlog tương ứng (0.7.5 → 0.7.28); riêng 0.8.0 chưa đưa vào báo cáo này.

### 2.6 Chương 6 › “KIỂM THỬ”

Thêm mục “Kiểm thử Tuần 7” cùng cấp với “Kiểm thử Tuần 5”. **Không** tạo mục “Kiểm thử Tuần 6” (tuần 6 bỏ trống) — nếu muốn rõ thì chèn một dòng ghi chú: “Tuần 6 không phát sinh hoạt động kiểm thử; toàn bộ kiểm thử của giai đoạn 3 nằm ở tuần 7.”

- **Kiểm thử Tuần 7**: TC7-01 → TC7-148 — ảnh/đồng hồ giữ tỉ lệ, đa ngôn ngữ, trục Oxy, hộp thoại Thuộc tính, hộp Cài đặt, nhập vị trí 2 chế độ, 4 lỗi tab thuộc tính, đồng hồ/tam giác, thang chia độ, thang đo đồ thị, Spacing, kịch bản sự kiện dụng cụ đo, xuất ảnh, video, ảnh chuỗi vector, cắt chữ khi phóng to.
- Đối chiếu cách đếm hiện có để không lệch: Tuần 2 = **6** TC (TC2-01…06), Tuần 3 = **6** (TC3-01…06), Tuần 4 = **34** (TC4-01…34), Tuần 5 = **35** (TC5-01…35) → tổng **81** đúng như Bảng 6.30. Thêm Tuần 7 thì tổng thủ công thành **81 + 148 = 229** — phải nói rõ đây là **TC thủ công**, khác con số **404 test tự động** (pytest).
- 148 TC quá dài để đưa nguyên vào bảng; nên gộp theo nhóm (8–12 TC/nhóm) và để bảng chi tiết ở phụ lục.
- Mục này cần: mục tiêu/phạm vi, **bảng Test Case**, **Bug Report** — đúng 3 hoạt động mà chương 6 đã tuyên bố ở đầu chương.
- Bug tiêu biểu nên đưa (đều có sẵn trong release notes/devlog):
  1. Mất menu chuột phải trên đối tượng (hồi quy từ 0.7.5) — 0.7.12.
  2. Mở tab Scale báo `AttributeError` — 0.7.20.
  3. Nút OK bị chặn khi ô `Step` để trống (= 0) — 0.7.21.
  4. Lưu tệp mất chỗ đặt số trục Y (khoá `schriftxachse`/`schriftyachse` không được ghi) — 0.7.21.
  5. Linear gauge bỏ qua tham số mật độ nhãn — 0.7.22.
  6. Nút Remove của Video không xoá đường dẫn — 0.7.25.
  7. Nút “Xuất ảnh” bị tắt dù có ảnh nhúng — 0.7.24.
  8. Chữ chú giải/tên trục bị cắt khi phóng to đồ thị — 0.7.27/0.7.28.

**Bảng 6.30 (tổng kết độ phủ)** — cập nhật:

- Thêm các dòng phân hệ mới: Thuộc tính & Tab, Thang chia độ/Thang đo đồ thị, Ảnh & Video, Chuỗi vector, Đa ngôn ngữ (1052 khoá), Cài đặt ứng dụng.
- Ghi rõ hai con số khác nhau: **TC thủ công** (TC2/TC3/TC4/TC5 + TC7) và **test tự động 404** — tránh cộng gộp gây hiểu nhầm.
- Nếu đưa TC7 vào bảng tổng thì nên gộp theo nhóm 8–10 TC/nhóm, chi tiết để ở phụ lục (148 TC riêng lẻ sẽ làm bảng quá dài).

### 2.7 Phần Kết luận

- **Kết quả đạt được**: thêm gạch đầu dòng về giai đoạn 3 — hoàn thiện hộp thoại Thuộc tính, thang đo đồ thị, thư viện ảnh, video, chuỗi vector; hệ thống hoá lịch sử phiên bản (**35 bản + 24 devlog**).
- **Hạn chế** (viết lại theo đúng thực tế):

  - Tệp do PyPAKMA tạo trước 0.7.21 được nhận diện bằng “dấu vết khoá lưới cũ”, nên vài thuộc tính trục phải cưỡng về mặc định khi mở.
  - “Luôn giữ số 0” và “hiện thêm một khoảng chia” của thang đã áp cả lúc thiết kế (chưa có chế độ chỉ-khi-chạy).
  - Phần tử tham chiếu của thang chưa đọc được qua hệ toạ độ khi gắn với thang của Đồ thị.
  - Còn một lỗi dọn dẹp (teardown) của trình phát video trong bộ test; test vẫn đạt, chỉ báo lỗi khi giải phóng vòng lặp giao diện.
  - Chưa có bản Standalone .exe và chưa kiểm thử đủ 54 bài mẫu.

- **Hướng phát triển** (thay 3 mốc cũ đã trôi):
  - **Tuần 8**: chốt mốc **0.8.0** (bản mốc, không thêm chức năng) và kiểm thử hồi quy toàn bộ 54 tệp `demo-pap/`.
  - **Tuần 9 – 11**: đóng gói PyInstaller, cài đặt phần cứng ngoại vi (PySerial), hoàn thiện trợ lý AI cục bộ.
  - **Tuần 12 – 15**: nghiệm thu, viết tài liệu hướng dẫn sử dụng, bảo vệ.

---

## 3. Mục lục / danh mục (làm sau cùng)

- Bấm phải vào **Mục lục**, **Danh mục hình ảnh**, **Danh mục bảng biểu** → *Update Field* → *Update entire table* để cập nhật số trang và số hiệu.
- **Hình 4.2 – 4.4 là ảnh chụp JPAKMA gốc — giữ nguyên.** Chỉ **Hình 4.5, 4.6, 4.7** (lần lượt tab Animation / Model / Script **của PyPAKMA**) là đã lỗi thời: palette nay 35 mục, thanh công cụ có thêm nút **Cài đặt** (bánh răng), tab Thuộc tính có thêm Digits/Clock/Triangle/Scale/Ảnh/Video/Kịch bản. Cần chụp lại 3 hình này.
- Nếu thêm mục “Kiểm thử Tuần 7” và “Lịch sử phiên bản” thì phải chèn vào mục lục và cập nhật lại toàn bộ số hiệu bảng ở chương 6.

---

## 4. Thứ tự thực hiện đề xuất

> Phạm vi đã chốt: **Tuần 7, phiên bản 0.7.28, không đưa 0.8.0 vào**. Vì vậy phải làm **cả mục 1 và mục 2**.

1. Đổi **trang bìa** (1.1, 1.2): “BÁO CÁO TIẾN ĐỘ TUẦN 7” + “Phiên bản 0.7.28” + ngày 31/10/2026.
2. Sửa các số liệu sai trong thân bài (1.3 → 1.12): 32 → 35 widget (6 chỗ), 728 → 1052 khoá, 4 → 5 tuần + bổ sung Giai đoạn 3, trạng thái Bảng 2.1, hai cột Bug của Bảng 6.30.
3. Viết tiểu mục **Giai đoạn 3 (Tuần 7)** (2.1) và mục **Kiểm thử Tuần 7** (2.6) — đây là phần tốn thời gian nhất.
4. Bổ sung chức năng chương 3 (2.2), +7 dòng Bảng 4.3 (2.3), viết lại mục PMDialog ở cả 4 chỗ (2.4), thêm mục quản lý phiên bản (2.5).
5. Chụp lại Hình 4.5 – 4.7 (palette 35 mục, có nút Cài đặt, tab mới).
6. Cập nhật field Mục lục / Danh mục hình ảnh / Danh mục bảng biểu, rồi đọc lại toàn bộ một lượt để bắt lỗi đánh số (mục 1).
