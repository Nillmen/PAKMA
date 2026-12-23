# PyPAKMA (Version 2)

> ✅ **TRẠNG THÁI: PHIÊN BẢN v0.13.0**  
> Toàn bộ các phân hệ cốt lõi gồm **Giao diện PyQt6 thuần Code**, **Canvas 2D/3D & Hệ thống Widget (37 loại đối tượng, liên kết điểm P1/P2/P3/Points, Hệ quy chiếu Coordinate System, Mặt nạ ảnh Bitmap Mask, Pick điểm kéo thả + OK/Hủy)**, **Tầng Dữ liệu XML/GZIP `.pap`/`.pm` & Import bảng CSV/TSV/XLSX**, **Động cơ Giải số PME (Euler/RK4) & Máy ảo Kịch bản PASCL**, **Bảng Sự Kiện No-code (Event Board)** và **Phân hệ Đo lường Measle** đã vận hành đồng bộ (3 ngôn ngữ Việt / Anh / Đức).

---

## 🚀 Hướng dẫn sử dụng nhanh cho người mới (Quick Start)

1. **Khởi chạy phần mềm:** chạy `python main.py` (trong thư mục `PyPAKMA_2/`) hoặc mở file `.exe` đã đóng gói. Nhấn nút **Open** trên thanh công cụ để xem thử các thí nghiệm mẫu có sẵn trong `demo-pap/` (vd. `gekpendel.pap`, `kanone.pap`, `emotor.pap`, `mondlandung.pap`).
2. **Làm quen thanh công cụ chính (trái → phải):**
   - **Tệp & Xuất:** `New`, `Open`, `Save (Ctrl+S)`, `Print (Ctrl+P)`, `Snapshot` (SVG/PNG).
   - **Chỉnh sửa:** `Undo / Redo` | `Cut / Copy / Paste`.
   - **Dự án:** `Project Options` (thuật toán giải số, thời gian `t0/dt/t_end`, 3 điều kiện dừng), `Measle Setup`, `Event Log`.
   - **Chạy mô phỏng:** `Run / Stop (F9)`, `Pause / Resume (Space)`, `Step (F11)`, `Replay (F10)`, `Reset (Ctrl+R)`.
   - **Góc phải (Hệ thống):** `Khóa/Mở khóa chế độ Trình chiếu (🔓/🔒)` | `Settings (⚙️ — ngôn ngữ, cỡ chữ, thư mục)`, `Help (❓ — tài liệu hướng dẫn chi tiết 56 chủ đề)` | `Exit (⏻)`.
3. **Tạo thí nghiệm đầu tiên trong 3 bước không cần viết code:**
   - **Thẻ Model:** đặt các khối toán học (*Constant*, *Cumulate*, *Function*...) rồi kéo dây *Effect Arrow* nối quan hệ; nháy đúp các biến cần dùng để bật hiển thị sang *Animation* (hoặc bấm **Import Data...** nếu đã có bảng CSV/Excel).
   - **Thẻ Animation:** đặt hình vẽ, vectơ, đồng hồ đo, đồ thị; nháy đúp vào vật → thẻ **Geometry** (*Points P1/P2* hoặc *Location*), gõ **`@v` / `@f` / `@o`** để chèn nhanh biến/hàm/thuộc tính, hoặc dùng thẻ **Mask** để thay thế/phủ hiển thị bằng ảnh từ `Image`/`MultiImage`. Khi đặt *Null point*, bấm **Pick...** để kéo thả trực tiếp điểm mốc chữ thập trên canvas rồi bấm **OK / Enter**.
   - **Chạy & tương tác:** bấm **Run (`F9`)** để chạy ngay; bấm **Reset (`Ctrl+R`)** để đưa vật & đồ thị về trạng thái thiết kế. Muốn thêm tương tác bấm nút / va chạm / thông báo, bấm nút biểu tượng **tia sét (Event Board)** trên thanh phụ thẻ Animation và chọn mẫu sẵn trong **Behaviors**.
4. **Mẹo thao tác nhanh trên Canvas:** lăn chuột để Zoom, kéo nền trống hoặc giữ chuột giữa để Pan, giữ **Shift/Ctrl + kéo** để chọn nhiều vật, nháy đúp mở Properties, mở nút **Help (❓) → Tài liệu...** bất kỳ lúc nào để tra cứu chi tiết từng công cụ.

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
   - **Đồ thị thời gian thực**: Vẽ 2D trực tiếp bằng `QPainter` gốc của Qt (khử răng cưa mượt, quản lý nhiều trục/thang đo, không phụ thuộc thư viện đồ thị ngoài).
   - **Tính toán số học**: Tích hợp `numpy` lõi C tăng tốc độ vector hóa dữ liệu mảng.
   - **Giao tiếp cảm biến phần cứng**: Dùng `pyserial` tương thích 64-bit Windows hiện đại kết nối cảm biến Vernier LabPro.
   - **Định kiểu giao diện (Styling)**: Bóc tách 100% style ra các file QSS (`resources/style/`).

---

## 📂 Cấu trúc Dự án (Ánh xạ Chuẩn hóa 1:1 theo JPAKMA)

```
PyPAKMA_2/
├── main.py                    # Điểm khởi động duy nhất của ứng dụng (<-> jpakma.java)
├── requirements.txt           # Danh mục thư viện phụ thuộc
├── .gitignore
├── README.md
│
├── gui/                       # Giao diện người dùng PyQt6 thuần OOP (<-> de.uniwuerzburg.physik.pakma.gui)
│   ├── application.py         # <-> Application.java
│   ├── main_frame.py          # <-> MainFrame.java
│   ├── main_view.py           # <-> MainView.java (3 Tab & Toolbar 18 nút hoán đổi ngữ cảnh)
│   ├── graph_view.py          # <-> GraphView.java (Tab Animation & Palette 3 nhóm thu gọn)
│   ├── pm_view.py             # <-> PMView.java (Tab Model & 10 công cụ mô hình)
│   ├── script_view.py         # <-> ScriptView.java (Tab Script & Extensions 4 sub-tabs, Console)
│   │
│   ├── action/                # Hành động người dùng (<-> gui.action)
│   │   └── action_strategy.py # ActionStrategy (<-> ActionStrategy.java)
│   ├── command/               # Lệnh tương tác Canvas theo Command Pattern (<-> gui.command)
│   │   ├── command.py         # Command, CompoundCommand (<-> Command.java)
│   │   └── command_processor.py # Quản lý lịch sử Undo/Redo (<-> CommandProcessor.java)
│   ├── control/               # Chiến lược chuột & tương tác Canvas (<-> gui.control)
│   │   ├── control_strategy.py # ControlStrategy (<-> ControlStrategy.java)
│   │   ├── connection_rubberband_strategy.py # Dây chun nối dây (<-> ConnectionRubberbandStrategy.java)
│   │   └── widget_control.py  # WidgetControl (<-> WidgetControl.java)
│   ├── dlg/                   # Hộp thoại cấu hình thuộc tính (<-> gui.dlg)
│   │   ├── property_dialog.py # PropertyDialog thông minh (đặt cạnh vật, lazy-load tab)
│   │   ├── ort_sheet.py       # Thẻ Hình học hợp nhất (Points P1/P2/P3/Points & Formula)
│   │   ├── point_binding_sheet.py # Liên kết điểm P1/P2/P3 (5 chế độ, Y-up, var × Factor + Phi0)
│   │   └── ...                # HelpDialog, DocumentViewerDialog, VersionHistoryDialog, SettingsDialog...
│   ├── events/                # Bảng Sự Kiện No-code (EventBoardFrame, presets, RuleEditorWidget)
│   ├── util/                  # Tiện ích giao diện (<-> gui.util)
│   │   └── gui_util.py        # GUIUtil, DashStroke (<-> DashStroke.java, EventUtil.java)
│   │
│   └── widget/                # Các thành phần Canvas & Đối tượng đồ họa (<-> gui.widget)
│       ├── widget.py          # Widget cơ sở, ResizeHandle 8/2 điểm & ElementNameTagItem kéo thả
│       ├── widget_panel.py    # WidgetPanel (Scene, Lưới thông minh vô cực, sinh tên c1, f1, rect1...)
│       ├── widget_view.py     # WidgetView (Camera Viewport, Pan, Zoom, Selection)
│       ├── connection.py      # ConnectionWidget & ConnectionRubberBandWidget (Nối dây quan hệ)
│       ├── pm_widgets.py      # PMConstantWidget, PMFunctionWidget, PMCumulateWidget...
│       ├── rect_widget.py     # RectWidget (gộp 4 nhãn cạnh), OvalWidget, CircleWidget, TriangleWidget...
│       ├── text_area_widget.py # Formatted Text (HTML mode, Alignment, màu chữ)
│       └── text_view_widget.py # TextViewWidget: khung XEM văn bản/HTML chỉ đọc (cuộn được)
│       │
│       ├── gauges/            # Đồng hồ đo lường (<-> gui.widget.gauges)
│       │   ├── abstract_gauge.py # AbstractGaugeWidget (<-> AbstractGauge.java)
│       │   ├── analog_gauge.py   # AnalogGaugeWidget (<-> AnalogGaugeWidget.java)
│       │   ├── digit_gauge.py    # DigitGaugeWidget (<-> DigitGaugeWidget.java, Digit.java)
│       │   └── thermometer.py    # ThermometerWidget (<-> ThermometerWidget.java)
│       ├── graphwidget/       # Đồ thị 2D thời gian thực (<-> gui.widget.graphwidget)
│       │   └── graph_widget.py   # GraphWidget (<-> GraphWidget.java, GraphCurve.java)
│       └── plotter3d/         # Đồ thị 3D không gian (<-> gui.widget.plotter3d)
│           └── plotter3d_widget.py # Plotter3DWidget (<-> Plotter3DWidget.java)
│
├── model/                     # Quản lý dữ liệu mô hình vật lý (<-> de.uniwuerzburg.physik.pakma.model)
│   ├── document.py            # Document (<-> Document.java)
│   ├── model.py               # Model (<-> Model.java)
│   ├── widget_model.py        # WidgetModel (<-> WidgetModel.java)
│   ├── notification_center.py # NotificationCenter Observer Pattern (<-> NotificationCenter.java)
│   ├── document_reader.py     # DocumentReader XML parser (<-> DocumentReader.java)
│   └── document_writer.py     # DocumentWriter XML serializer (<-> DocumentWriter.java)
│
├── pme/                       # Động cơ mô hình hóa vật lý (PME) (<-> de.uniwuerzburg.physik.pakma.pme)
│   ├── model_topology.py      # Sắp xếp thứ tự tính toán biến (<-> ModelTopology.java)
│   ├── model_scripter.py      # Sinh mã kịch bản từ Model (<-> ModelScripter.java)
│   ├── pme_engine.py          # Động cơ vi phân Euler, RK4 (<-> EulerScripter.java, RungeKuttaScripter.java)
│   │
│   └── script/                # Ngôn ngữ kịch bản PASCL (<-> pme.script)
│       ├── token.py           # Token, TokenType (<-> Token.java)
│       ├── pascl_scanner.py   # Bộ quét từ vựng Scanner (<-> PASCLScanner.java, Tokenizer.java)
│       ├── script_node.py     # Cây cú pháp AST (<-> ScriptNode.java, StatementNode.java)
│       ├── pascl_parser.py    # Bộ phân tích cú pháp Parser (<-> PASCLParser.java)
│       ├── built_in_functions.py # Các hàm toán học tích hợp (<-> BuiltInFunctions.java)
│       ├── var_table.py       # Bảng biến Symbol Table (<-> VarTable.java)
│       └── pascl_interpreter.py # Trình thông dịch Runtime (<-> PASCLInterpreter.java)
│
├── measle/                    # Đo lường & Cảm biến phần cứng (<-> de.uniwuerzburg.physik.pakma.measle)
│   ├── buffer.py              # MeasurementBuffer mảng số liệu (<-> MeasurementBuffer.java)
│   ├── measle_manager.py      # MeasleManager điều phối (<-> MeasleManager.java)
│   ├── measle_control_center.py # MeasleControlCenter (<-> MeasleControlCenter.java)
│   ├── dev/                   # Trình điều khiển phần cứng (<-> measle.dev)
│   │   ├── labpro_dev.py      # Cảm biến Vernier LabPro (<-> LabProDev.java)
│   │   └── mouse_dev.py       # Cảm biến chuột (<-> MouseDev.java)
│   └── util/                  # Tiện ích đo lường (<-> measle.util)
│       └── oscilloscope.py    # Dao động ký ảo (<-> Oscilloscope.java)
│
├── svg/                       # Xuất nhập vector SVG (<-> de.uniwuerzburg.physik.pakma.svg)
│   └── svg_renderer.py        # SVGRenderer (<-> SVGRenderer.java)
│
├── util/                      # Tiện ích dùng chung (<-> de.uniwuerzburg.physik.pakma.util)
│   ├── constants/             # Single Source of Truth phân nhóm hằng số toàn dự án
│   ├── resource_manager.py    # Quản lý nạp ảnh, cache RAM, nạp stylesheet QSS
│   ├── app_version.py         # Đọc phiên bản từ changelog/versions.json (không hard-code)
│   ├── path_util.py           # Đổi url/file:// thành đường dẫn cục bộ (thuần Python)
│   ├── i18n.py                # tr(khoá, mặc định, **tham số) cho ba ngôn ngữ
│   ├── convert/               # Bộ chuyển đổi Base64/Hex (<-> util.convert)
│   ├── io/                    # Luồng ký tự (<-> util.io)
│   └── xml/                   # Bộ xử lý XML (<-> util.xml)
│
└── resources/                 # Tài nguyên tĩnh
    ├── images/                # Bộ icon .gif gốc từ JPAKMA & biểu tượng SVG
    ├── i18n/                  # Chuỗi đa ngôn ngữ (vi/en/de.json) & tài liệu hướng dẫn (doc/)
    └── style/                 # 3 tệp định kiểu QSS ngoài (main.qss, dialog.qss, simulation.qss)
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

## 🌐 Đa ngôn ngữ (i18n)

- Ba ngôn ngữ: **Tiếng Việt / English / Deutsch**. Đổi ngay trong app tại
  **Settings (⚙️) → Ngôn ngữ giao diện** (không cần khởi động lại; lựa chọn được nhớ cho lần chạy sau).
- Toàn bộ chuỗi giao diện nằm trong `resources/i18n/{vi,en,de}.json` (khoá dạng `mục.tên`, mỗi file có `language_name`).
- Hộp thoại chuẩn của Qt dùng `qtbase_<lang>.qm` do Qt cung cấp; riêng tiếng Việt Qt không phát hành
  `qtbase_vi.qm` nên app dùng bảng dịch Python `util/qt_builtin_translations.py`.
- Thêm ngôn ngữ mới: thả một file `<mã>.json` vào `resources/i18n/` (có khoá `language_name`), không cần sửa code.
- Chặn hồi quy: `tests/test_i18n_catalog.py` (đủ khoá, giữ placeholder), `tests/test_i18n_hardcoded.py`
  (AST báo lỗi khi `setText`/`setToolTip`/`QMessageBox` nhận chuỗi viết cứng), `tests/test_i18n_persistence.py`,
  `tests/test_qt_builtin_translations.py`.
- Lưu ý: hộp thoại **in** là hộp thoại của Windows nên theo ngôn ngữ hiển thị của Windows, không theo ngôn ngữ trong app.

---

## 🎮 Tính năng Đã hoàn thành (Giai đoạn 1 & 2)

- [x] **UI Skeleton 100% Code thuần**: Cửa sổ chính `MainFrame`, thanh công cụ Toolbar 18 nút hoán đổi ngữ cảnh động chuẩn Java Swing.
- [x] **Hệ thống 3 Tabs hoàn chỉnh**:
  - **Tab Animation**: Thanh điều khiển ButtonBar và Palette 3 nhóm (Input Controls, Shapes, Gauges) có nút CollapseButton đóng/mở mượt mà.
  - **Tab Model**: Thanh điều khiển ButtonBar và 10 công cụ mô hình vật lý.
  - **Tab Script**: Giao diện chia màn hình 85/15, Tab Script + Tab Extensions (4 sub-tabs: Setup, Update, Tidyup, Subroutines) và MessageList Console.
- [x] **Lưới Tọa độ Thông minh Tự sinh Vô cực (Smart Infinite Multi-Level Grid)**: Phủ kín 100% tầm nhìn Viewport, phân cấp lưới phụ 20px / lưới chính 100px, tự động ẩn lưới phụ khi zoom xa (LOD). Không gian ảo $40000 \times 40000$ pixel.
- [x] **Camera & Điều hướng Viewport**: Kéo chuột rê khung nhìn (Pan), phóng to/thu nhỏ mượt mà theo vị trí con trỏ chuột (Zoom 0.2x - 5.0x), quét hộp chọn (Rubberband), phím tắt `Ctrl + 0` đưa về chuẩn 100%.
- [x] **Hệ thống Canvas & Node Đồ họa Tab Model (`gui/widget/pm_widgets.py`)**:
  - Chuyển đổi 100% các Node sang **Khối Linh Kiện Vector (Diagram Blocks)** chuẩn Java JPAKMA: `PMConstantWidget` (khối tròn vector), `PMFunctionWidget` (khối chữ nhật khoang 80%), `PMCumulateWidget` (xilanh tích phân $\int$), `PMVariationWidget`...
  - Tích hợp cổng kết nối **Terminals** (Cổng vào đỏ mép trái, cổng ra xanh lá mép phải).
  - Thuật toán **Cắt Viền Biên Tự Động (Boundary Clipping)** cho `ConnectionWidget` và dây chun đàn hồi `ConnectionRubberBandWidget`: Mũi tên dừng chính xác tại mép ngoài, không bao giờ đâm xuyên qua Node hay cắt ngang nhãn chữ.
  - Hộp chọn Selection thanh lịch: viền nét đứt tinh tế và 4 điểm góc chuẩn `PMWidgetModifier.java`.
- [x] **Phân hệ Widgets Tab Animation & 8 Điểm neo Resize**:
  - Ánh xạ đầy đủ toàn bộ **35 công cụ** Palette Animation (Input controls / Shapes & drawing / Gauges & measurement): `RectWidget`, `OvalWidget`, `SpringWidget`, `ArrowWidget`, `VectorWidget` ($\vec{v}, \vec{F}$), `BarWidget`, `TextWidget`, `ButtonWidget`, `ScrollbarWidget`...
  - `TextAreaWidget` (Formatted Text: HTML mode, căn lề, màu chữ) và `TextViewWidget` — khung **xem** văn bản/HTML chỉ đọc: lấy nội dung từ thuộc tính `text` hoặc từ tệp trong `url`, tự đọc lại khi tệp đổi trên đĩa, lăn chuột để cuộn trang. Đây là thành phần cuối cùng còn thiếu so với `TextViewWidget.java`.
  - Phân tách triệt để `VectorWidget` (mũi tên vector mỏng) vs `ArrowWidget` (mũi tên khối) sửa triệt để lỗi tráo đổi icon.
  - Hệ thống 8 điểm neo co giãn `ResizeHandle` thông minh theo chuẩn Java `ResizeModifier.java`.
  - Phân hệ đo lường `gui/widget/gauges/`: `AnalogGaugeWidget` (kim quay), `DigitGaugeWidget` (LED 7 đoạn), `ThermometerWidget` (thủy ngân).
- [x] **Hộp thoại Thuộc tính Node (`gui/dlg/`)**:
  - Nhấp đúp chuột mở hộp thoại cấu hình thuộc tính; chuột phải mở Context Menu (*Properties...*, *Delete*).
  - Tự động kiểm tra và cảnh báo chống trùng lặp tên trên toàn Canvas.
  - Tự động dò tìm các biến đầu vào kết nối từ `ConnectionWidget` để đưa vào danh sách phụ thuộc.
- [x] **Quy tụ 100% Constants (`util/constants.py`)**:
  - Single Source of Truth cho toàn bộ hằng số màu sắc, font chữ, độ dày nét, bán kính, kích thước mặc định và tiền tố tên widget. Không còn bất kỳ magic string/number nào rải rác trong mã nguồn.
- [x] **Nhãn số trên đồ thị & đồng hồ luôn khớp bước chia**:
  - `util/math_util.format_axis_label()` chọn số chữ số thập phân theo bước chia, áp dụng cho trục X/Y của `GraphWidget`, vạch chính của `AnalogGaugeWidget` và nhãn số của `LinearGaugeWidget`. Bước 0.02/0.05 cho ra `0 / 0.02 / 0.04…` thay vì ba nhãn "0" trùng nhau.
- [x] **Thông báo thân thiện với người dùng cuối**:
  - Mở/Lưu dự án thất bại hiện hộp báo nêu đúng việc cần biết (tên tệp, nên làm gì); traceback và đường dẫn đầy đủ nằm sau nút *Show Details* (`gui/util/user_message.py`).
  - Không còn hộp thoại trống, không còn traceback Python bật ra màn hình, không còn chuỗi tiếng Anh viết cứng trong thông báo trạng thái.

---

## 🧪 Kiểm thử tự động

```bash
cd PyPAKMA_2
python -m pytest tests -q
```

- Bộ kiểm thử hiện có **1050+ test** (pytest + pytest-qt), phủ: i18n (đủ khoá ba ngôn ngữ, chặn chuỗi viết cứng), đọc/ghi `.pap`, widget & hộp thoại thuộc tính, hệ liên kết điểm P1/P2/P3/Points, Hệ trục tọa độ 2D, Mặt nạ ảnh Bitmap Mask, Bảng Sự Kiện No-code, PME/PASCL và các bộ hồi quy TC7/TC8/TC9/TC10/TC11/TC12.
- Kiểm thử theo kịch bản tay dành cho người test: xem [Huong_dan_test.txt](../Huong_dan_test.txt).

---

## 🗺️ Lộ trình Phát triển (Roadmap)

- [x] **Giai đoạn 1: Bộ khung Giao diện UI Skeleton (100% Pure PyQt6 Code)** - *[HOÀN TẤT]*
- [x] **Giai đoạn 2: Canvas & Hệ thống Widget (`gui/widget/`), Lưới vô cực & Hộp thoại (`gui/dlg/`)** - *[HOÀN TẤT]*
- [x] **Giai đoạn 3: Hệ thống Document & Tầng Dữ liệu Model (`model/`)** - *[HOÀN TẤT]*
  - Khôi phục `Document`, `Model`, `WidgetModel`, Observer / Transaction và đọc/ghi tương thích ngược 54 tệp `.pap` / `.pm`.
- [x] **Giai đoạn 4: Động cơ Mô phỏng Vật lý PME (`pme/`)** - *[HOÀN TẤT]*
  - `ModelTopology` (DAG chặn vòng lặp đại số), giải số Euler và Runge-Kutta bậc 4 (RK4), Live Values & Replay.
- [x] **Giai đoạn 5: Trình Thông dịch Script (PASCL Engine) & Event Board No-code** - *[HOÀN TẤT]*
  - Lexer/Parser/AST In-Memory VM cho PASCL, thư viện `lib/pakma_events.inc`, và `EventBoardFrame` không cần viết mã.
- [x] **Giai đoạn 6: Giao tiếp Cảm biến Phần cứng (Measle Interface)** - *[HOÀN TẤT]*
  - Cảm biến Vernier LabPro qua `pyserial`, cảm biến chuột, nguồn giả lập Synthetic và dao động ký Oscilloscope.
- [ ] **Giai đoạn 7: Đóng gói & Hướng mở rộng (AI Copilot)** - ⏳ *[ĐANG TRIỂN KHAI / MỞ RỘNG]*



