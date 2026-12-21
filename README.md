# PyPAKMA 2 — Physics Modeling & Animation

> **Version 0.13.0** · Python / PyQt6 · Tiếng Việt / English / Deutsch

**PyPAKMA 2** là phần mềm mô phỏng và hoạt họa vật lý giáo dục viết bằng **Python + PyQt6**, hiện đại hóa từ **JPAKMA** (*Physikalisches Praktikum Modellierung und Animation* — Đại học Würzburg, Đức). Ứng dụng cho phép giáo viên, sinh viên và học sinh xây dựng mô hình toán học (hệ phương trình vi phân hoặc bảng số liệu thí nghiệm) và gắn trực quan vào các đối tượng đồ họa 2D/3D mà không cần viết mã.

---

## ✨ Tính năng nổi bật

- **Mô hình hóa trực quan (Tab Model):** 8 khối toán học (*Constant*, *Function*, *Cumulate*, *Variation*, *Measure*, *Adopt*, *Steer*, *Trigger*), kiểm tra vòng lặp đại số, bộ giải số **Euler / Euler cải tiến / Runge-Kutta bậc 4 (RK4)** và **Bảng Giá trị Chạy (Live Values)** theo thời gian thực.
- **Nhập bảng dữ liệu thực nghiệm (Import Data):** Nạp trực tiếp tệp **CSV / TSV / Excel (`.xlsx`)** để lái hoạt họa, đồ thị và đồng hồ đo thay cho công thức ODE, hỗ trợ tự nhận dấu phân cách/thập phân và nội suy tuyến tính theo bước `dt`.
- **Hoạt họa 2D/3D & Hệ quy chiếu (Tab Animation):**
  - **37 loại đối tượng:** Hình khối (`Rect`, `Oval`, `Circle`, `Polygon`, `Triangle`), vectơ/lò xo (`Vector`, `Arrow`, `Bar`, `Line`, `Spring`, `ChainVector`, `MultiVector`, `ResistorChain`), điều khiển tương tác (`Button`, `Scrollbar`, `Touchpad 2D`, `Radiobuttons`, `Checkboxes`, `Input field`), đồng hồ đo (`Analog`, `Digital LED`, `Linear`, `Thermometer`, `Clock`, `Scale`, `Pin`, `MouseMeasure`), đồ thị 2D (`QPainter`) & 3D (`Plotter3D`), cùng `Image` / `MultiImage` / `Video` đồng bộ vòng đời mô phỏng.
  - **Liên kết điểm `P1/P2/P3/Points`:** Đủ 9 điểm neo `Relative` không trùng lặp (kể cả góc $45^\circ$ trên hình tròn và chuẩn góc xoay), bộ chọn 2 bước `Đối tượng → Thuộc tính`, chọn điểm gốc `Pick...` kéo thả trực quan có nút `OK / Hủy`, và lớp phủ nhãn `P1/P2` luôn nổi trên cùng.
  - **Hệ trục tọa độ 2D (`Coordinate System`):** Gắn vật vào hệ trục `Coordinates` hoặc thang đo `Graph` để nhập trực tiếp đơn vị vật lý thay cho pixel.
  - **Mặt nạ ảnh (`Mask`):** Thay thế, cắt theo hình (`Clip to shape`) hoặc phủ hiển thị 10 loại vectơ & hình khối bằng ảnh từ `Image` / `MultiImage` động hoặc ảnh nhúng, hỗ trợ `Stretch / Proportional / Tile`, `Keep upright` và `Tint`.
- **Bảng Sự Kiện No-code (Event Board):** Thiết lập luật va chạm, bấm nút, gán biến, điều khiển mô phỏng, hiện thông báo nổi mà không cần viết kịch bản PASCL.
- **Tương thích ngược `.pap` / `.pm` & Đa ngôn ngữ:** Mở và chạy tương thích bộ thí nghiệm mẫu JPAKMA; hỗ trợ đổi tức thì **Tiếng Việt / English / Deutsch** và tích hợp sẵn **56 chủ đề tài liệu hướng dẫn** trong nút **Help (❓)**.

---

## 🚀 Cài đặt & Chạy nhanh

### Yêu cầu
- Python **3.10+** (khuyến nghị Python 3.12)
- Windows / Linux / macOS

### Cài đặt thư viện & Khởi chạy
```bash
pip install -r requirements.txt
python PyPAKMA_2/main.py
```

### Mở nhanh thí nghiệm mẫu
Sau khi mở ứng dụng, bấm nút **Open** trên thanh công cụ và chọn bất kỳ tệp `.pap` nào trong thư mục `demo-pap/` (ví dụ: `gekpendel.pap`, `kanone.pap`, `emotor.pap`, `mondlandung.pap`, `esks.pap`), sau đó nhấn **Run (`F9`)** để chạy mô phỏng.

---

## 📂 Cấu trúc Repository

```text
PAKMA/
├── PyPAKMA_2/          # Mã nguồn ứng dụng PyPAKMA 2 (GUI, Model, PME/PASCL, Measle, i18n, Tests, Changelog)
│   ├── main.py         # Điểm khởi động ứng dụng
│   ├── gui/            # Giao diện PyQt6 thuần code (Canvas, Widgets, Dialogs, Event Board)
│   ├── model/          # Đọc/ghi .pap/.pm, WidgetModel, Import CSV/TSV/XLSX, Help Loader
│   ├── pme/            # Động cơ giải số ODE (Euler/RK4) & máy ảo kịch bản PASCL
│   ├── measle/         # Giao tiếp cảm biến đo (Vernier LabPro, Mouse, Synthetic, Oscilloscope)
│   ├── lib/            # Thư viện chuẩn PASCL (jpakma.inc, const.inc, sub.inc, pakma_events.inc)
│   ├── resources/      # Biểu tượng, QSS stylesheets, i18n (vi/en/de) & 56 chủ đề tài liệu
│   ├── changelog/      # Release notes, devlog & versions.json
│   └── tests/          # Bộ kiểm thử tự động (1050+ tests với pytest + pytest-qt)
├── demo-pap/           # 54 tệp thí nghiệm vật lý mẫu (.pap)
├── requirements.txt    # Danh sách thư viện Python cần thiết
├── README.md           # Tài liệu tổng quan dự án
└── .gitignore          # Quy tắc loại trừ tệp tạm & bản build
```

Chi tiết kiến trúc kỹ thuật và lộ trình phát triển xem thêm tại [PyPAKMA_2/README.md](PyPAKMA_2/README.md) và [PyPAKMA_2/changelog/releases/0.13.0.md](PyPAKMA_2/changelog/releases/0.13.0.md).

---

## 🧪 Chạy kiểm thử tự động

```bash
cd PyPAKMA_2
pip install -r requirements.txt
python -m pytest tests -q
```

---

## 🙏 Ghi nhận nguồn gốc

Dự án được xây dựng dựa trên mô hình thiết kế, định dạng tệp `.pap`/`.pm` và bộ thí nghiệm mẫu giáo dục của phần mềm **JPAKMA / PAKMA** (*Lehrstuhl für Physik und ihre Didaktik*, Universität Würzburg, Đức).
