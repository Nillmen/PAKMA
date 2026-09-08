# PyPAKMA (Version 2)

> 🚧 **TRẠNG THÁI: ĐANG PHÁT TRIỂN (UNDER ACTIVE DEVELOPMENT - WORK IN PROGRESS)**  
> Dự án hiện **chưa hoàn thành toàn bộ**. Các tính năng cốt lõi về Giao diện thuần Code (Giai đoạn 1) và Hệ thống Canvas tương tác đồ họa (Giai đoạn 2) đã hoàn thiện và kiểm thử thành công. Các giai đoạn tiếp theo (Tầng dữ liệu Model, Động cơ tính toán vi phân PME, Script PASCL và Cảm biến phần cứng) đang được tích cực phát triển.

---

**PyPAKMA** là dự án tái cấu trúc và hiện đại hóa phần mềm mô phỏng vật lý giáo dục **JPAKMA** (*Physikalisches Praktikum Modellierung und Animation* - Đại học Würzburg, CHLB Đức) từ Java Swing sang nền tảng Python hiện đại.

---

## 🏛️ Triết lý Thiết kế: Hybrid Architecture

Dự án áp dụng nguyên lý kiến trúc kết hợp:
1. **Ánh xạ 1:1 chuẩn xác theo cấu trúc OOP của Java gốc**:
   - Toàn bộ phân lớp package (`gui`, `model`, `pme`, `measle`, `util`), cấu trúc Document-View, thuật toán giải vi phân ODE (Euler, Runge-Kutta 4) và định dạng XML file `.pm` được giữ nguyên vẹn 1:1.
   - **Pure Python Code UI Architecture**: 100% giao diện được viết bằng code thuần hướng đối tượng (OOP) trên nền PyQt6, hoàn toàn **KHÔNG** dùng file `.ui` kéo thả của Qt Designer, giúp kiểm soát tối đa vòng đời và khả năng mở rộng.
2. **Nâng cấp hiệu năng bằng các thư viện Python tiên tiến**:
   - **Đồ họa Canvas**: Sử dụng `QGraphicsScene` và `QGraphicsView` với cơ chế tăng tốc phần cứng C++ của Qt.
   - **Đồ thị thời gian thực**: Tích hợp `pyqtgraph` (GPU / OpenGL) thay thế cho việc vẽ CPU điểm ảnh cũ.
   - **Tính toán số học**: Tích hợp `numpy` lõi C tăng tốc độ vector hóa dữ liệu mảng.
   - **Giao tiếp cảm biến phần cứng**: Dùng `pyserial` tương thích 60-bit Windows hiện đại kết nối cảm biến Vernier LabPro.
   - **Định kiểu giao diện (Styling)**: Bóc tách 100% style ra các file QSS (`resources/style/`).

---

## 📂 Cấu trúc Dự án

```
PyPAKMA_2/
├── main.py                    # Điểm khởi động duy nhất của ứng dụng
├── requirements.txt           # Danh mục thư viện phụ thuộc
├── .gitignore
├── README.md
│
├── gui/                       # Giao diện người dùng (Ánh xạ từ gui/ của Java)
│   ├── application.py         # <-> Application.java
│   ├── main_frame.py          # <-> MainFrame.java
│   ├── main_view.py           # <-> MainView.java (3 Tab & Toolbar 18 nút hoán đổi ngữ cảnh)
│   ├── graph_view.py          # <-> GraphView.java (Tab Animation & Palette 3 nhóm thu gọn)
│   ├── pm_view.py             # <-> PMView.java (Tab Model & 10 công cụ mô hình)
│   ├── script_view.py         # <-> ScriptView.java (Tab Script & Extensions 4 sub-tabs, Console)
│   │
│   ├── dlg/                   # Hộp thoại thuộc tính (Ánh xạ từ gui/dlg/)
│   │   ├── base_dialog.py     # BasePropertyDialog
│   │   └── pm_dialogs.py      # PMConstantDialog, PMFunctionDialog, PMCumulateDialog...
│   │
│   └── widget/                # Các thành phần Canvas & Đối tượng đồ họa (Ánh xạ từ gui/widget/)
│       ├── widget.py          # Lớp cơ sở Widget & ResizeHandle (Ánh xạ từ Widget.java & ResizeModifier.java)
│       ├── widget_panel.py    # WidgetPanel (Scene, Lưới thông minh vô cực, sinh tên c1, f1, rect1...)
│       ├── widget_view.py     # WidgetView (Camera Viewport, Pan, Zoom, Selection)
│       ├── connection.py      # ConnectionWidget & ConnectionRubberBandWidget (Nối dây quan hệ & Dây chun kéo thả)
│       ├── pm_widgets.py      # PMConstantWidget, PMFunctionWidget, PMCumulateWidget...
│       ├── shapes.py          # RectWidget, OvalWidget, SpringWidget, ArrowWidget
│       └── gauges.py          # AnalogGaugeWidget, DigitGaugeWidget, ThermometerWidget
│
├── util/                      # Tiện ích chung & Quản trị tài nguyên
│   ├── constants.py           # Single Source of Truth chứa 100% hằng số của toàn dự án
│   └── resource_manager.py    # Quản lý nạp ảnh, cache RAM, nạp stylesheet QSS
│
└── resources/                 # Tài nguyên tĩnh
    ├── images/                # Bộ icon .gif gốc từ JPAKMA
    └── style/                 # File định dạng giao diện main.qss
```

---

## 🚀 Cài đặt & Chạy ứng dụng

### Yêu cầu môi trường
- Python >= 3.10
- Hệ điều hành: Windows, Linux, macOS

### Cài đặt thư viện
```bash
pip install -r requirements.txt
```

### Chạy phần mềm
```bash
python main.py
```

---

## 🎮 Tính năng Đã hoàn thành (Giai đoạn 1 & 2)

- [x] **UI Skeleton 100% Code thuần**: Cửa sổ chính `MainFrame`, thanh công cụ Toolbar 18 nút hoán đổi ngữ cảnh động chuẩn Java Swing.
- [x] **Hệ thống 3 Tabs hoàn chỉnh**:
  - **Tab Animation**: Thanh điều khiển ButtonBar và Palette 3 nhóm (Input Controls, Shapes, Gauges) có nút CollapseButton đóng/mở mượt mà.
  - **Tab Model**: Thanh điều khiển ButtonBar và 10 công cụ mô hình vật lý.
  - **Tab Script**: Giao diện chia màn hình 85/15, Tab Script + Tab Extensions (4 sub-tabs: Setup, Update, Tidyup, Subroutines) và MessageList Console.
- [x] **Lưới Tọa độ Thông minh Tự sinh Vô cực (Smart Infinite Multi-Level Grid)**: Phủ kín 100% tầm nhìn Viewport, phân cấp lưới phụ 20px / lưới chính 100px, tự động ẩn lưới phụ khi zoom xa (LOD). Không gian ảo $40000 \times 40000$ pixel.
- [x] **Camera & Điều hướng Viewport**: Kéo chuột rê khung nhìn (Pan), phóng to/thu nhỏ mượt mà theo vị trí con trỏ chuột (Zoom 0.2x - 5.0x), quét hộp chọn (Rubberband), phím tắt `Ctrl + 0` đưa về chuẩn 100%.
- [x] **Hệ thống Canvas & Node Đồ họa (`gui/widget/`)**:
  - Đặt các Node `c1`, `f1`, `a1`... lên Canvas và tự động nhảy về Pointer.
  - Công cụ nối dây `ConnectionWidget` liên kết dữ liệu định hướng giữa các Node.
  - Tự động sinh tên tăng dần duy nhất.
- [x] **Hộp thoại Thuộc tính Node (`gui/dlg/`)**:
  - Nhấp đúp chuột mở hộp thoại cấu hình thuộc tính; chuột phải mở Context Menu (*Properties...*, *Delete*).
  - Tự động kiểm tra và cảnh báo chống trùng lặp tên trên toàn Canvas.
  - Tự động dò tìm các biến đầu vào kết nối từ `ConnectionWidget` để đưa vào danh sách phụ thuộc.

---

## 🗺️ Lộ trình Phát triển (Roadmap)

- [x] **Giai đoạn 1: Bộ khung Giao diện UI Skeleton (100% Pure PyQt6 Code)** - *[HOÀN TẤT]*
- [x] **Giai đoạn 2: Canvas & Hệ thống Widget (`gui/widget/`), Lưới vô cực & Hộp thoại (`gui/dlg/`)** - *[HOÀN TẤT]*
- [ ] **Giai đoạn 3: Hệ thống Document & Tầng Dữ liệu Model (`model/`)** - ⏳ *[ĐANG PHÁT TRIỂN]*
  - Khôi phục `Document.java`, `Model.java`, `WidgetModel.java`.
  - Cơ chế Observer / Data Binding kết nối dữ liệu Model sang Widget UI.
  - Bộ đọc/ghi cấu trúc dự án file `.pm` (XML Schema chuẩn JPAKMA gốc).
- [ ] **Giai đoạn 4: Động cơ Mô phỏng Vật lý PME (`pme/`)** - ⏳ *[KẾ HOẠCH TIẾP THEO]*
  - Vòng lặp mô phỏng thời gian thực theo tần số $dt$.
  - Thuật toán giải số phương trình vi phân: Euler và Runge-Kutta bậc 4 (RK4).
- [ ] **Giai đoạn 5: Trình Thông dịch Script (PASCL Engine)** - ⏳ *[KẾ HOẠCH]*
  - Trình phân tích từ vựng (Lexer) và cú pháp (Parser) cho ngôn ngữ PASCL.
- [ ] **Giai đoạn 6: Giao tiếp Cảm biến Phần cứng (Measle Interface)** - ⏳ *[KẾ HOẠCH]*
  - Giao tiếp cổng COM kết nối cảm biến Vernier LabPro qua `pyserial`.

