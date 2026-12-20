"""
Ánh xạ từ PMView.java (Tab Model).
Bao gồm:
  - ButtonBar trên: Nút Delete All, Toggle Grid.
  - Toolbar dọc trái: 10 công cụ (Pointer, Effect Arrow, 8 PM Widgets).
  - Canvas phải: Không gian đồ họa WidgetPanel và WidgetView với Pan/Zoom/Select.
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                              QToolBar, QScrollArea, QToolButton,
                              QFrame, QButtonGroup, QLabel, QPushButton,
                              QDialog)
from PyQt6.QtCore import Qt, QSize

from util.constants import (BUTTONBAR_ICON_SIZE, PALETTE_ICON_SIZE,
                            PALETTE_BTN_SIZE, PALETTE_SCROLL_WIDTH, PALETTE_WIDTH,
                            MODEL_CANVAS_WIDTH, MODEL_CANVAS_HEIGHT)
from util.resource_manager import Icons, get_icon
from util.i18n import tr, bind_tip, bind_text
from gui.widget import WidgetPanel, WidgetView, PM_WIDGET_GROUPS, PM_WIDGET_LABELS

# Các loại khối mà Tab Model biết dựng. Khong nam day (vi du PMTextWidget
# ma JPAKMA dang ky trong WidgetFactory nhung khong co tren toolbar, hoac
# khoi cua mot ban khac) se duoc thay bang PMFunctionWidget va bao ro cho
# nguoi dung thay vi im lang doi ten.
KNOWN_PM_CLASSES = (
    "PMConstantWidget", "PMFunctionWidget", "PMCumulateWidget",
    "PMVariationWidget", "PMMeasureWidget", "PMAdoptWidget",
    "PMSteerWidget", "PMTriggerWidget",
)


class PMView(QWidget):
    """
    Ánh xạ từ PMView.java (Tab Model).
    Quản lý mô hình vật lý với hệ thống Canvas WidgetPanel, Camera Viewport WidgetView,
    thanh công cụ ButtonBar và Palette công cụ mô hình.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.design_buttons = []
        # Cua so " gia tri chay" (LiveValuesDialog) mo tu btnbar; giu tham
        # chieu de mo lai dung cua do thay vi mo chen lan hai.
        self._live_values_dlg = None
        # Loi nap file phat sinh o Tab Model (xem set_document), cho MainView hoi
        # va bao len thanh trang thai sau khi nap xong.
        self.load_warnings: list[str] = []
        self.init_ui()

    @property
    def panel(self):
        """Trả về WidgetPanel của Tab Model."""
        return self.canvas_scene

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ========== 1. KHỞI TẠO CANVAS & VIEWPORT TRƯỚC ==========
        self.canvas_scene = WidgetPanel(width=MODEL_CANVAS_WIDTH, height=MODEL_CANVAS_HEIGHT)
        # Chuột phải trên nền trống -> menu "Add Component" dựng 8 khối PM tại chỗ
        # (cùng cơ chế với tab Animation; kind="model" đọc danh mục PM_WIDGET_GROUPS).
        self.canvas_scene.component_menu_enabled = True
        self.canvas_scene.component_menu_kind = "model"
        self.canvas_view = WidgetView(self.canvas_scene, show_axis_hint=False)

        # ========== 2. BUTTON BAR (Thanh ngang phía trên) ==========
        self.btnbar = QToolBar("Model Buttons")
        self.btnbar.setIconSize(QSize(BUTTONBAR_ICON_SIZE, BUTTONBAR_ICON_SIZE))
        self.btnbar.setMovable(False)
        btnbar = self.btnbar

        # --- Hien thi ---
        act_grid = btnbar.addAction(get_icon(Icons.GRID), tr("ui.btn_grid", "Toggle Grid"))
        bind_text(act_grid, "ui.btn_grid", "Toggle Grid")
        bind_tip(act_grid, "ui.btn_grid_tip", "Toggle grid")
        act_grid.setCheckable(True)
        act_grid.setChecked(True)
        act_grid.toggled.connect(self.canvas_scene.toggle_grid)
        self.design_buttons.append(act_grid)
        btnbar.addSeparator()

        # --- Theo doi gia tri & nap bang du lieu ---
        # Nut mo bang gia tri chay cua cac khoi PM (bo sung ma JPAKMA con thieu,
        # lay y tu bang bien fpakvars.pas cua PAKMA 2002).
        act_values = btnbar.addAction(get_icon(Icons.LIVE_VALUES),
                                      tr("ui.btn_live_values", "Values..."))
        bind_text(act_values, "ui.btn_live_values", "Values...")
        bind_tip(act_values, "ui.btn_live_values_tip",
                 "Show the value of every model block at each simulation step")
        act_values.triggered.connect(self._open_live_values)
        self.design_buttons.append(act_values)

        self.act_import_data = btnbar.addAction(
            get_icon(Icons.IMPORT_DATA),
            tr("ui.btn_import_data", "Import Data..."),
        )
        bind_text(self.act_import_data, "ui.btn_import_data", "Import Data...")
        bind_tip(
            self.act_import_data,
            "ui.btn_import_data_tip",
            "Import a CSV/TSV/XLSX table to drive simulation instead of ODE formulas",
        )
        self.act_import_data.setCheckable(True)
        self.act_import_data.triggered.connect(self._open_data_table_dialog)
        self.design_buttons.append(self.act_import_data)
        btnbar.addSeparator()

        # --- Xoa toan bo (dat cuoi thanh sau vach ngan de tranh bam nham) ---
        act_trash = btnbar.addAction(get_icon(Icons.TRASH), tr("ui.btn_delete_all", "Delete All"))
        bind_text(act_trash, "ui.btn_delete_all", "Delete All")
        bind_tip(act_trash, "ui.btn_delete_all_tip", "Delete all objects on this panel")
        act_trash.triggered.connect(self.canvas_scene.delete_all)
        self.design_buttons.append(act_trash)

        main_layout.addWidget(btnbar)

        # Thanh báo ngắn gọn khi tab Model đang chạy theo bảng dữ liệu đã import.
        self.table_banner = QFrame(self)
        self.table_banner.setObjectName("modelDataTableBanner")
        self.table_banner.setStyleSheet(
            "#modelDataTableBanner { background: #EFF6FF; border-bottom: 1px solid #BFDBFE; }"
        )
        b_lay = QHBoxLayout(self.table_banner)
        b_lay.setContentsMargins(10, 4, 10, 4)
        b_lay.setSpacing(8)
        self._table_banner_lbl = QLabel(self.table_banner)
        self._table_banner_lbl.setStyleSheet("color: #1E3A8A; font-weight: 500;")
        self._table_banner_btn = QPushButton(
            tr("ui.btn_configure_data_table", "Configure..."), self.table_banner
        )
        bind_text(self._table_banner_btn, "ui.btn_configure_data_table", "Configure...")
        self._table_banner_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._table_banner_btn.clicked.connect(self._open_data_table_dialog)
        b_lay.addWidget(self._table_banner_lbl, 1)
        b_lay.addWidget(self._table_banner_btn, 0)
        self.table_banner.setVisible(False)
        main_layout.addWidget(self.table_banner)

        # ========== 3. CONTENT AREA (Toolbar dọc trái + Canvas phải) ==========
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # --- Palette dọc bên trái (Tab Model) ---
        # Dung QWidget + QVBoxLayout gom cac QToolButton (GIONG HET GraphView) thay
        # vi QToolBar. Ly do: QToolBar nam trong ScrollArea co setWidgetResizable(True)
        # bi ep ve bang chieu cao viewport va tu gop phan thua vao nut mo rong '>',
        # nen no khong bao gio tran ra -> khong cuoc duoc. QWidget giu chieu cao toi
        # thieu -> tran khi nhieu nut -> ScrollArea cuoc duoc, dong nhat voi Animation.
        palette_widget = QWidget()
        palette_widget.setFixedWidth(PALETTE_WIDTH)
        palette_layout = QVBoxLayout(palette_widget)
        palette_layout.setContentsMargins(2, 2, 2, 2)
        palette_layout.setSpacing(2)
        palette_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)

        # Nhom nut doc quyen (chi 1 tool duoc chon luc) - giong tool_button_group Animation
        self.tool_button_group = QButtonGroup(self)
        self.tool_button_group.setExclusive(True)

        # Pointer (luon hien, khong thu nhom nao)
        self.pointer_btn = self._add_palette_tool(
            palette_layout, Icons.POINTER, "ui.tip_selection", "Selection tool", checked=True)
        self.pointer_btn.clicked.connect(lambda: self.canvas_scene.set_tool(Icons.POINTER))

        # Effect Arrow
        arrow_btn = self._add_palette_tool(
            palette_layout, Icons.PM_EFFECT_ARROW, "ui.tool_pm_effect", "Effect Arrow")
        arrow_btn.clicked.connect(lambda: self.canvas_scene.set_tool(Icons.PM_EFFECT_ARROW))

        # Ngan cach giu Effect Arrow va 8 khoi PM (giu nhu addSeparator cua toolbar cu)
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setFrameShadow(QFrame.Shadow.Sunken)
        sep.setFixedWidth(PALETTE_BTN_SIZE)
        palette_layout.addWidget(sep, 0, Qt.AlignmentFlag.AlignHCenter)

        # 8 khoi PM Widget (anh xa tu dong 63-101 cua PMView.java).
        # Duy tu tu PM_WIDGET_GROUPS — NGUON DUY NHAT voi menu chuot phai
        # "Add Component" nen palette va menu khong bao gio lech nhau.
        for _title_key, _title_default, _collapsed, tool_ids in PM_WIDGET_GROUPS:
            for icon_id in tool_ids:
                key, tip_default = PM_WIDGET_LABELS[icon_id]
                btn = self._add_palette_tool(palette_layout, icon_id, key, tip_default)
                btn.clicked.connect(lambda checked, tid=icon_id: self.canvas_scene.set_tool(tid))

        # Khi hoàn thành tạo Widget hoặc Arrow -> Tự động quay về công cụ Pointer
        self.canvas_scene.tool_finished.connect(self._on_tool_finished)

        # Bọc palette dọc trong ScrollArea (objectName giong Animation de dung chung QSS)
        self.palette_scroll = QScrollArea()
        self.palette_scroll.setObjectName("PaletteScrollArea")
        self.palette_scroll.setWidget(palette_widget)
        self.palette_scroll.setWidgetResizable(True)
        self.palette_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.palette_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.palette_scroll.setFixedWidth(PALETTE_SCROLL_WIDTH)

        content_layout.addWidget(self.palette_scroll)

        # --- Canvas Viewport ---
        content_layout.addWidget(self.canvas_view, 1)

        main_layout.addLayout(content_layout, 1)

    def _add_palette_tool(self, layout, icon_id, key, tip_default, checked=False):
        """Tạo một nút QToolButton icon-only trên palette Model, giống hệt GraphView:
        objectName PaletteToolButton (dùng chung hover/checked QSS với Animation),
        checkable, nằm trong QButtonGroup độc quyền, tooltip ràng buộc i18n (bind_tip)."""
        btn = QToolButton()
        btn.setObjectName("PaletteToolButton")
        btn.setIcon(get_icon(icon_id))
        btn.setIconSize(QSize(PALETTE_ICON_SIZE, PALETTE_ICON_SIZE))
        btn.setCheckable(True)
        btn.setChecked(checked)
        btn.setFixedSize(PALETTE_BTN_SIZE, PALETTE_BTN_SIZE)
        bind_tip(btn, key, tip_default)
        self.tool_button_group.addButton(btn)
        layout.addWidget(btn, 0, Qt.AlignmentFlag.AlignHCenter)
        return btn

    def _open_live_values(self):
        """Mo (hoac toa lai) bang gia tri chay, noi vao PMEEngine cua MainView."""
        from gui.dlg.live_values_dialog import LiveValuesDialog
        host = self.parent()
        while host is not None and not hasattr(host, "pme_engine"):
            host = host.parent()
        engine = getattr(host, "pme_engine", None) if host else None
        if engine is None:
            return
        if self._live_values_dlg is None:
            from util.task_progress import wait_cursor
            with wait_cursor():
                self._live_values_dlg = LiveValuesDialog(engine, self.window())
        self._live_values_dlg.show()
        self._live_values_dlg.raise_()
        self._live_values_dlg.activateWindow()

    def _get_doc(self):
        doc = getattr(self, "doc", None) or getattr(self, "document", None)
        if doc is not None:
            return doc
        host = self.parent()
        while host is not None and not hasattr(host, "document"):
            host = host.parent()
        return getattr(host, "document", None) if host is not None else None

    def _open_data_table_dialog(self, _checked: bool = False):
        """Mở hộp thoại import / cấu hình bảng dữ liệu CSV/TSV/XLSX cho tab Model."""
        doc = self._get_doc()
        if doc is None:
            self._sync_data_table_banner()
            return
        from gui.dlg.data_table_dialog import ModelDataTableDialog
        from model.data_table import load_model_data_table, save_model_data_table
        from util.constants import ATTR_IMPLICIT_VARIABLE, DEFAULT_SIM_IMPLICIT_VAR

        cur = load_model_data_table(doc)
        tvar = DEFAULT_SIM_IMPLICIT_VAR
        if getattr(doc, "settings", None) is not None:
            tvar = doc.settings.get_string(ATTR_IMPLICIT_VARIABLE, DEFAULT_SIM_IMPLICIT_VAR) or DEFAULT_SIM_IMPLICIT_VAR
        dlg = ModelDataTableDialog(cur, integrator_var=tvar, parent=self.window())
        if dlg.exec() == QDialog.DialogCode.Accepted:
            save_model_data_table(doc, dlg.result_table())
            if hasattr(doc, "is_modified"):
                doc.is_modified = True
        self._sync_data_table_banner()

    def _sync_data_table_banner(self):
        """Cập nhật trạng thái nút Import Data và thanh thông báo bảng đang hoạt động."""
        doc = self._get_doc()
        tbl = None
        if doc is not None:
            from model.data_table import load_model_data_table
            tbl = load_model_data_table(doc)
        active = bool(tbl is not None and tbl.is_active())
        self.act_import_data.blockSignals(True)
        try:
            self.act_import_data.setChecked(active)
        finally:
            self.act_import_data.blockSignals(False)
        if active and tbl is not None:
            name = tbl.source_name or tr("dialog.data_table_unnamed", "Imported table")
            cols_preview = ", ".join(tbl.variable_names()[:8])
            if len(tbl.variable_names()) > 8:
                cols_preview += ", ..."
            self._table_banner_lbl.setText(
                tr(
                    "ui.banner_data_table_active",
                    "Running from data table: {name} ({rows} rows) — variables: {cols}",
                    name=name,
                    rows=len(tbl.rows),
                    cols=cols_preview or "-",
                )
            )
            self.table_banner.setVisible(not getattr(self, "_presentation_mode", False))
        else:
            self.table_banner.setVisible(False)

    def _on_tool_finished(self):
        """Tự động chuyển về công cụ Pointer khi đặt xong Node/Arrow."""
        self.pointer_btn.setChecked(True)
        self.canvas_scene.set_tool(Icons.POINTER)

    def set_document(self, doc, progress=None):
        """Nạp dữ liệu mô hình vật lý và các đường nối từ Document lên Canvas Tab Model.

        progress (LoadProgress, tuy chon): bao cao tien do + kiem tra Huy khi dung widget.
        """
        self.doc = doc
        self.document = doc
        self.canvas_scene.doc = doc
        self.canvas_scene.document = doc
        self.canvas_scene.reset_for_document()
        self.load_warnings = []
        if not doc or not hasattr(doc, "model"):
            return

        from gui.widget.pm_widgets import (
            PMConstantWidget, PMFunctionWidget, PMCumulateWidget,
            PMVariationWidget, PMMeasureWidget, PMAdoptWidget,
            PMSteerWidget, PMTriggerWidget
        )
        from gui.widget.connection import ConnectionWidget
        from PyQt6.QtCore import QPointF

        class_map = {
            "PMConstantWidget": PMConstantWidget,
            "PMFunctionWidget": PMFunctionWidget,
            "PMCumulateWidget": PMCumulateWidget,
            "PMVariationWidget": PMVariationWidget,
            "PMMeasureWidget": PMMeasureWidget,
            "PMAdoptWidget": PMAdoptWidget,
            "PMSteerWidget": PMSteerWidget,
            "PMTriggerWidget": PMTriggerWidget,
        }

        widget_instances = {}
        # 1. Dựng các khối Node PM
        for name, wm in doc.model.widgets.items():
            if progress is not None and progress.tick():
                break
            cls_name = wm.widget_type.split(".")[-1]
            widget_cls = class_map.get(cls_name)
            if widget_cls is None:
                # Khoi la: bao nguoi dung ro da phai thay bang khoi Function,
                # khong de ho tu dan chieu khi ly do mat bien chay.
                self.load_warnings.append(
                    tr('ui.unknown_pm_block',
                       "Unknown model block '{cls}' was replaced by a Function block: {name}").format(
                           cls=cls_name or "(blank)", name=name))
                widget_cls = PMFunctionWidget
                substitute = True
            else:
                substitute = False
            w = widget_cls(wm)
            w.doc = doc
            if substitute:
                # Tem bao ngay tren khoi: di chuot qua la thay ten goc cua no.
                bind_tip(w, 'ui.unknown_pm_block_tip',
                         "Substituted block (original type unknown)")
                w.setToolTip(self.load_warnings[-1])
            self.canvas_scene.addItem(w)
            widget_instances[name] = w

        # 2. Dựng các đường liên kết mũi tên ConnectionWidget
        for conn_data in getattr(doc, "connections_data", []):
            if progress is not None and progress.tick():
                break
            from_str = conn_data.get("from", "")
            to_str = conn_data.get("to", "")
            src_name = from_str.split("@")[0] if "@" in from_str else from_str
            dst_name = to_str.split("@")[0] if "@" in to_str else to_str

            src_w = widget_instances.get(src_name)
            dst_w = widget_instances.get(dst_name)
            if src_w and dst_w:
                conn = ConnectionWidget(src_w, dst_w)
                if "name" in conn_data:
                    conn.name = conn_data["name"]
                self.canvas_scene.addItem(conn)
                via_count = conn_data.get("via#count", 0)
                if via_count > 0:
                    pylon_points = []
                    for i in range(via_count):
                        key = f"via#{i}"
                        if key in conn_data:
                            pt = conn_data[key]
                            pylon_points.append(QPointF(float(pt[0]), float(pt[1])))
                    conn.set_pylons_from_points(pylon_points)

        self.canvas_scene.set_design_mode(True)
        self._sync_data_table_banner()
        self.canvas_view.center_on_content()
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(0, self.canvas_view.center_on_content)

    def set_presentation_mode(self, mode: bool):
        """Chuyển đổi giữa chế độ Thiết kế (Design Mode) và Trình chiếu / Tương tác (Presentation Mode)."""
        self._presentation_mode = bool(mode)
        self.btnbar.setVisible(not mode)
        self._sync_data_table_banner()
        # An TOAN BO ScrollArea (nhu Animation an palette_scroll) -> an luon nen
        # xam cua palette; neu chi an phan ben trong thi khung ScrollArea van con
        # thanh doc trang khong khi khoa (Presentation mode).
        self.palette_scroll.setVisible(not mode)
        # Zoom bar KHONG bi an khi khoa workspace (Presentation Mode):
        # o mode nay workspace van zoom duoc (cuon chuot) nen thanh dieu
        # khien zoom phai luon nhin thay duoc - an no la khong nhat quan.
        self.canvas_scene.set_design_mode(not mode)
