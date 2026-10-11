# KẾ HOẠCH TRIỂN KHAI: HỘP THOẠI INPUT ASSISTANT & INLINE QUICK-TRIGGER (@f, @v) KÈM HỆ THỐNG KIỂM TRA LỖI THỜI GIAN THỰC

> **Dự án:** PyPAKMA (Python Physics Modeling & Simulation Studio)  
> **Tác giả:** Nhóm 3 (Tâm - Lead, Tân, Tiến) | GVHD: PGS.TS. Hoàng Văn Dũng  
> **Mục tiêu:** Xây dựng song song hộp thoại Input Assistant (chuẩn 1:1 JPAKMA) và cơ chế gợi ý nhanh Inline Quick-Trigger (`@f`, `@v`, `@`) kèm kiểm tra lỗi công thức thời gian thực (Live Validation), đảm bảo phân tách độc lập ngữ cảnh giữa **Tab Model** và **Tab Animation**.

---

## I. MỤC TIÊU VÀ YÊU CẦU THIẾT KẾ

### 1. Yêu cầu chức năng
1. **Hộp thoại Input Assistant (Chuẩn 1:1 JPAKMA):**
   - Kích hoạt nút bấm `Input assistance` trên `PropertyDialog` (không còn bị mờ).
   - Cung cấp cửa sổ bàn phím ảo gồm 3 khối:
     - **Number Pad:** Các số `0-9`, dấu `.`, toán tử `+`, `-`, `*`, `/`, cặp ngoặc `(`, `)`.
     - **Functions List:** Danh sách hàm toán học (`sin`, `cos`, `tan`, `arcsin`, `arccos`, `arctan`, `exp`, `ln`, `sqrt`, `abs`, `min`, `max`, `PI`, `E`...).
     - **Inputs List:** Danh sách biến đầu vào tương ứng theo từng ngữ cảnh.
   - Nhấp đúp hoặc bấm nút *Insert* để chèn chuỗi trực tiếp vào vị trí con trỏ của ô đang chọn.
2. **Inline Quick-Trigger (`@f`, `@v`, `@`):**
   - Gõ `@f`: Popup danh sách hàm toán học.
   - Gõ `@v`: Popup danh sách biến của mô hình.
   - Gõ `@`: Danh sách tổng hợp (cả hàm và biến).
   - Tự động thay thế chuỗi trigger `@...` bằng tên chuẩn khi chọn, tự mở ngoặc và đặt con trỏ vào giữa cặp ngoặc `()`.
3. **Kiểm tra lỗi thời gian thực (Live Validation):**
   - Phản hồi màu viền trực tiếp: 🟢 Xanh lá (Hợp lệ) / 🔴 Đỏ (Lỗi).
   - Hiển thị giải thích lỗi rõ ràng (Lỗi thiếu ngoặc, toán tử sai, hàm không hợp lệ, biến không tồn tại...).
4. **Chốt chặn an toàn khi lưu (Save Guard):**
   - Chặn đóng hộp thoại khi bấm `OK` nếu còn ô nhập công thức bị lỗi.
   - Tự động focus con trỏ vào ô bị lỗi và hiển thị thông báo nhắc nhở.

---

## II. MA TRẬN PHÂN TÁCH NGỮ CẢNH: TAB MODEL vs TAB ANIMATION

| Tiêu chí | Ngữ cảnh Tab Model (`Scope = MODEL`) | Ngữ cảnh Tab Animation (`Scope = ANIMATION`) |
| :--- | :--- | :--- |
| **Bản chất** | Tính toán động học, mô hình hóa toán học PME. | Hoạt họa đồ họa trực quan trên Canvas. |
| **Nguồn dữ liệu biến hợp lệ** | **Chỉ các biến từ Node có dây nối (Connection) cắm vào** + hằng số `t`, `dt`. | **Chỉ các biến bên Model có cờ `output_in_animation = True`** + `t`, `dt`. |
| **Luật kiểm tra biến lạ** | Nếu gõ biến có trong Document nhưng **chưa nối dây** ➡️ Cảnh báo: *"Biến chưa được nối dây vào thẻ này!"* | Nếu gõ biến bên Model nhưng **chưa bật Output** ➡️ Cảnh báo: *"Biến chưa được bật 'Output in animation'!"* |
| **Hỗ trợ số tĩnh** | Bắt buộc phải là biểu thức hàm hợp lệ. | Cho phép giá trị số tĩnh thuần túy (`100`, `25.5`, `-10`). |
| **Cờ `output_in_animation`** | Nơi **khai báo** (xuất dữ liệu sang Animation). | Nơi **tiêu thụ** (đọc dữ liệu đã xuất để hiển thị). |

---

## III. KIẾN TRÚC VÀ CÁC THÀNH PHẦN MỚI

```mermaid
classDiagram
    class InputAssistanceDialog {
        +init_ui()
        +set_context(scope, variables)
        +set_target_line_edit(line_edit)
        +insert_text(text)
    }

    class FormulaCompleterPopup {
        +show_at_cursor(cursor_rect, trigger_type, query)
        +select_current()
        +hide_popup()
    }

    class FormulaLineEdit {
        -str scope ("model" | "animation")
        -Set allowed_variables
        -Set model_variables
        +set_context(scope, allowed_vars, model_vars)
        +validate_formula(expr) tuple[bool, str]
        +is_valid() bool
        +keyPressEvent(event)
    }

    class PropertyDialogSheet {
        +active_input_target
        +get_input_assistance()
        +validate_all_inputs() bool
    }

    FormulaLineEdit --> FormulaCompleterPopup : Kích hoạt @f / @v
    PropertyDialogSheet --> InputAssistanceDialog : Mở qua nút Input assistance
    PropertyDialogSheet --> FormulaLineEdit : Quản lý focus & Save guard
```

---

## IV. LỘ TRÌNH TRIỂN KHAI CHI TIẾT (4 GIAI ĐOẠN)

### 🚀 Giai đoạn 1: Xây dựng `InputAssistanceDialog` (Chuẩn 1:1 JPAKMA)
- **Tệp tạo mới:** `PyPAKMA_2/gui/dlg/input_assistance_dialog.py`
- **Nội dung:**
  1. Giao diện Floating Dialog chuẩn:
     - Bàn phím số: 16 phím cơ bản (`7, 8, 9, +`, `4, 5, 6, -`, `1, 2, 3, *`, `(, 0, ., /, )`).
     - Danh sách hàm số toán học: `sin(`, `cos(`, `tan(`, `exp(`, `ln(`, `sqrt(`, `PI`, `E`...
     - Danh sách biến đầu vào: Tự động cập nhật theo `Scope` (Model Connections hoặc Animation Outputs).
  2. Cơ chế chèn chuỗi:
     - Ghi nhận `active_target: QLineEdit`.
     - Cắt chuỗi theo `selectionStart()` và `selectionEnd()`, chèn text mới và đặt con trỏ sau chuỗi vừa chèn.
- **Tích hợp:**
  - Cập nhật `PropertyDialogSheet` và `BasePropertyDialog` để theo dõi `focusInEvent` của các ô nhập liệu.
  - Kích hoạt nút `self.btn_input_ass` trong `PropertyDialog` (sáng lên khi Sheet hiện tại có hỗ trợ trợ lý nhập liệu).

---

### ⚡ Giai đoạn 2: Xây dựng `FormulaCompleterPopup` & Kích hoạt Trigger `@f`, `@v`, `@`
- **Tệp tạo mới:** `PyPAKMA_2/gui/dlg/formula_completer_popup.py`
- **Nội dung:**
  1. Widget popup frameless, bóng đổ (drop shadow), bo góc, style đồng bộ theo theme `dialog.qss`.
  2. Phân loại mục hiển thị:
     - 🟣 `[f(x)]` Màu tím: Hàm số toán học (`sin`, `cos`, `tan`...).
     - 🟢 `[x]` Màu xanh: Biến mô hình có `output_in_animation` hoặc có nối dây.
     - 🟡 `[C]` Màu vàng: Hằng số (`pi`, `e`, `dt`, `t`).
  3. Phím điều hướng bàn phím:
     - Phím `↑` / `↓`: Chọn dòng.
     - Phím `Enter` / `Tab`: Chèn mục đang chọn.
     - Phím `Escape`: Đóng popup.
- **Tích hợp vào [FormulaLineEdit](file:///D:/tam/stu/reverse/PAKMA/PyPAKMA_2/gui/dlg/formula_line_edit.py):**
  - Nhận diện khi người dùng gõ `@v`, `@f` hoặc `@`.
  - Tính toán tọa độ vị trí con trỏ `cursorRect()` để popup bung ra ngay dưới vị trí đang gõ.
  - Khi chọn: Xóa đoạn trigger `@...`, chèn tên chuẩn, mở ngoặc và đặt con trỏ vào trong cặp ngoặc `()`.

---

### 🛡️ Giai đoạn 3: Nâng cấp Live Validation & Save Guard trong `FormulaLineEdit`
- **Cập nhật [FormulaLineEdit](file:///D:/tam/stu/reverse/PAKMA/PyPAKMA_2/gui/dlg/formula_line_edit.py):**
  1. Thêm tham số `scope: str = "model" | "animation"`:
     - Nếu `scope == "animation"`: Hỗ trợ giá trị số tĩnh thuần túy (`100`, `-20.5`).
     - Nếu `scope == "model"`: Bắt buộc biểu thức không rỗng và tuân thủ topo kết nối.
  2. Nâng cấp thuật toán `validate_formula`:
     - Kiểm tra cân bằng dấu ngoặc `()`.
     - Kiểm tra toán tử liên tiếp không hợp lệ (`++`, `**`, `//`, `*+`...).
     - Kiểm tra sự tồn tại của tên biến theo danh sách biến hợp lệ của `scope`.
  3. Phản hồi trực quan:
     - Viền xanh lá nếu hợp lệ, viền đỏ nếu lỗi.
     - Cập nhật dòng nhãn `status_label` hoặc tooltip giải thích cụ thể vị trí và nguyên nhân lỗi.
  4. Cung cấp API `is_valid() -> bool` phục vụ chốt chặn lưu.

---

### 🧩 Giai đoạn 4: Phủ rộng lên các Sheet Animation & Chốt chặn nút OK
- **Cập nhật các Sheet trong Tab Animation:**
  - [OrtSheet](file:///D:/tam/stu/reverse/PAKMA/PyPAKMA_2/gui/dlg/ort_sheet.py): Thay `QLineEdit` của `x`, `y`, `w`, `h` bằng `FormulaLineEdit(scope="animation")`.
  - [WinkelSheet](file:///D:/tam/stu/reverse/PAKMA/PyPAKMA_2/gui/dlg/winkel_sheet.py): Thay ô nhập góc bằng `FormulaLineEdit(scope="animation")`.
  - [FarbSheet](file:///D:/tam/stu/reverse/PAKMA/PyPAKMA_2/gui/dlg/farb_sheet.py): Thay các ô màu R, G, B bằng `FormulaLineEdit(scope="animation")`.
  - [ScaledGaugeDialogSheet](file:///D:/tam/stu/reverse/PAKMA/PyPAKMA_2/gui/dlg/scaled_gauge_dialog_sheet.py) & [DigitGaugeDialogSheet](file:///D:/tam/stu/reverse/PAKMA/PyPAKMA_2/gui/dlg/digit_gauge_dialog_sheet.py): Áp dụng `FormulaLineEdit`.
- **Cài đặt Save Guard trong `PropertyDialog._on_ok()`:**
  - Quét qua toàn bộ ô `FormulaLineEdit` của Sheet hiện tại.
  - Nếu có ô không hợp lệ:
    - Hiển thị hộp thoại cảnh báo: *"Công thức không hợp lệ. Vui lòng kiểm tra lại trước khi áp dụng!"*
    - Focus con trỏ chuột ngay vào ô bị sai.
    - Hủy lệnh lưu (`return`).

---

## V. KẾ HOẠCH KIỂM THỬ (TEST MATRIX)

| STT | Kịch bản kiểm thử | Kết quả mong đợi |
| :---: | :--- | :--- |
| **TC-01** | Bấm nút `Input assistance` trên PropertyDialog ở Animation | Hộp thoại Input Assistant bật lên, nút bấm sáng bình thường, chèn được số/hàm/biến vào ô đang chọn. |
| **TC-02** | Gõ `@v` trong ô `FormulaLineEdit` bên Tab Animation | Hiện danh sách biến có `output_in_animation = True`. Chọn biến sẽ xóa `@v` và điền tên biến. |
| **TC-03** | Gõ `@v` trong ô `FormulaLineEdit` bên Tab Model | Chỉ hiện các biến từ Node có nối dây vào. Biến chưa nối dây không xuất hiện. |
| **TC-04** | Gõ `@f` và chọn hàm `cos` | Tự động chèn `cos()` và đặt con trỏ nháy vào giữa `()`. |
| **TC-05** | Gõ công thức sai cú pháp (thiếu ngoặc `sin(2*t`) | Viền đổi sang màu đỏ ngay lập tức, báo rõ: *"Thiếu dấu ngoặc đóng ')'"*. |
| **TC-06** | Nhập số tĩnh `150` vào ô tọa độ X bên Animation | Viền xanh lá (Hợp lệ), không báo lỗi thiếu biến. |
| **TC-07** | Bấm nút `OK` khi ô công thức đang viền đỏ | Chặn lưu, hiện cảnh báo và tự động trỏ chuột vào ô lỗi. |
| **TC-08** | Chạy mô phỏng (F9) sau khi nhập công thức qua gợi ý | Mô phỏng tính toán và hiển thị hoạt họa trơn tru, không bị lỗi cú pháp parser. |
