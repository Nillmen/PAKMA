"""
Bang gia tri dang chay cua mo hinh vat ly (LiveValuesDialog).

Cai tien:
- Bieu dien bien theo chieu DOC (moi bien 1 hang, co cot Ten bien, cot Gia tri hien tai,
  va cac cot diem do theo thoi gian/bien quy chieu). Ho tro chuyen doi sang chieu NGANG.
- Bo loc hien thi: danh sach checklist cho phep chon an/hien tung bien linh hoat.
- Bo theo doi linh hoat: cho phep chon bien theo doi (khong chi co dinh bien t),
  kem thiet lap khoang cach gia tri (interval) va khoang bu (offset).
- Luu dem snapshot va xuat CSV theo dung cau hinh va cac bien dang hien thi.
- Tu dong nhan dien bien kịch ban moi tu dong, loai bo buoc trung lap khong doi gia tri,
  tai ket noi an toan sau khi dong/mo lai.
"""
from typing import Optional

from PyQt6 import sip
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLabel, QAbstractItemView, QHeaderView, QMessageBox,
    QWidget, QSplitter, QListWidget, QListWidgetItem, QComboBox,
    QDoubleSpinBox, QFrame
)
from PyQt6.QtCore import Qt

from gui.util import file_dialog
from util.i18n import tr, bind_text, bind_tip, I18nManager

# Bo loc cua so "Luu tep" khi xuat CSV.
CSV_FILTER = "CSV file (*.csv)"

# So hien thi: 6 chu so co nghia, bao "9.81" va "1000000" deu ngan.
VALUE_FORMAT = "{:.6g}"
MAX_ROWS = 1000
MAX_COLS = 1000


class LiveValuesDialog(QDialog):
    """Bang theo doi gia tri tung buoc cua cac khoi mo hinh khi mo phong chay."""

    def __init__(self, engine, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.engine = engine

        # Danh sach bien trong mo hinh
        self.var_names: list[str] = []
        self._visible_vars: set[str] = set()
        self._var_names_set: set[str] = set()
        self._var_kinds: dict[str, str] = {}
        self._hidden: bool = False
        self._last_status_text: Optional[str] = None

        # Cau hinh theo doi: bien quy chieu, khoang cach (interval), khoang bu (offset)
        self._tracking_var: str = "t"
        self._interval: float = 0.0
        self._offset: float = 0.0
        self._orientation: str = "vertical"  # "vertical" hoac "horizontal"

        # Luu tru du lieu
        self._snapshots: list[dict] = []
        self._current_state: dict = {}
        self._current_t: float = 0.0
        self._last_tracked_val: Optional[float] = None
        self._last_state_signature: Optional[tuple] = None
        self._first_snapshot_taken: bool = False

        self._frozen: bool = False
        self._sim_running: bool = False

        self.setWindowTitle(tr("livevals.title", "Live values"))
        self.resize(780, 480)
        from gui.util.window_chrome import configure_dialog_window, WINDOW_MODE_EXPANDABLE
        configure_dialog_window(self, mode=WINDOW_MODE_EXPANDABLE, modal=False)

        self._build_ui()
        self._wire_engine()
        self._setup_variables()
        self._update_status()
        I18nManager.get_instance().register_retranslate_target(self)

    # ----------------------------------------------------------------- UI

    def _build_ui(self):
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(8, 8, 8, 8)
        root_layout.setSpacing(6)

        # Thanh huong dan tai cho gon nhe + nut mo Tai lieu Live Values
        self.guide_banner = QFrame(self)
        self.guide_banner.setObjectName("liveValuesGuideBanner")
        guide_lay = QHBoxLayout(self.guide_banner)
        guide_lay.setContentsMargins(8, 4, 8, 4)
        guide_lay.setSpacing(8)
        self.lbl_guide = QLabel(self.guide_banner)
        self.lbl_guide.setWordWrap(True)
        bind_text(
            self.lbl_guide,
            "livevals.guide_hint",
            "Track model variable values at each step. Use 'Primary' to focus on changing variables, hover any control for tips, and press Play (F9) to populate.",
        )
        guide_lay.addWidget(self.lbl_guide, 1)

        self.btn_help = QPushButton(self.guide_banner)
        self.btn_help.setObjectName("guideHelpBtn")
        bind_text(self.btn_help, "livevals.btn_help", "? Guide")
        bind_tip(self.btn_help, "livevals.tip_help", "Open the Live Values guide in Documentation")
        self.btn_help.clicked.connect(self._open_help_topic)
        guide_lay.addWidget(self.btn_help, 0)
        root_layout.addWidget(self.guide_banner)

        # Thanh dieu khien tren cung: Bien theo doi, Khoang cach, Offset, Chieu hien thi
        top_bar = QHBoxLayout()
        top_bar.setSpacing(6)

        self.lbl_track_var = QLabel(self)
        bind_text(self.lbl_track_var, "livevals.track_var", "Track by:")
        top_bar.addWidget(self.lbl_track_var)

        self.combo_track_var = QComboBox(self)
        bind_tip(self.combo_track_var, "livevals.tip_track_var", "Reference variable used to decide when to record snapshots (usually time t)")
        self.combo_track_var.currentTextChanged.connect(self._on_track_var_changed)
        top_bar.addWidget(self.combo_track_var)

        top_bar.addSpacing(6)

        self.lbl_interval = QLabel(self)
        bind_text(self.lbl_interval, "livevals.interval", "Interval:")
        top_bar.addWidget(self.lbl_interval)

        self.spin_interval = QDoubleSpinBox(self)
        self.spin_interval.setRange(0.0, 1000000.0)
        self.spin_interval.setSingleStep(0.1)
        self.spin_interval.setDecimals(4)
        self.spin_interval.setSpecialValueText(tr("livevals.all_steps", "0 (All steps)"))
        self.spin_interval.setValue(0.0)
        bind_tip(self.spin_interval, "livevals.tip_interval", "Minimum change in the reference variable between recorded snapshots (0 = record every step)")
        self.spin_interval.valueChanged.connect(self._on_interval_changed)
        top_bar.addWidget(self.spin_interval)

        top_bar.addSpacing(6)

        self.lbl_offset = QLabel(self)
        bind_text(self.lbl_offset, "livevals.offset", "Offset:")
        top_bar.addWidget(self.lbl_offset)

        self.spin_offset = QDoubleSpinBox(self)
        self.spin_offset.setRange(-1000000.0, 1000000.0)
        self.spin_offset.setSingleStep(0.1)
        self.spin_offset.setDecimals(4)
        self.spin_offset.setValue(0.0)
        bind_tip(self.spin_offset, "livevals.tip_offset", "Start recording snapshots once the reference variable reaches this threshold")
        self.spin_offset.valueChanged.connect(self._on_offset_changed)
        top_bar.addWidget(self.spin_offset)

        top_bar.addSpacing(10)

        self.lbl_orientation = QLabel(self)
        bind_text(self.lbl_orientation, "livevals.orientation", "Layout:")
        top_bar.addWidget(self.lbl_orientation)

        self.combo_orientation = QComboBox(self)
        self.combo_orientation.addItem(tr("livevals.orient_vertical", "Vertical (Variables in rows)"), "vertical")
        self.combo_orientation.addItem(tr("livevals.orient_horizontal", "Horizontal (Variables in columns)"), "horizontal")
        bind_tip(self.combo_orientation, "livevals.tip_orientation", "Switch between vertical (each variable is a row) and horizontal (each variable is a column)")
        self.combo_orientation.currentIndexChanged.connect(self._on_orientation_changed)
        top_bar.addWidget(self.combo_orientation)

        top_bar.addStretch(1)
        root_layout.addLayout(top_bar)

        # Khung chinh: QSplitter chia 2 cot (Cot trai: Bo loc bien; Cot phai: Bang gia tri)
        self.splitter = QSplitter(Qt.Orientation.Horizontal, self)

        # Panel bo loc bien
        filter_widget = QWidget(self.splitter)
        filter_layout = QVBoxLayout(filter_widget)
        filter_layout.setContentsMargins(0, 0, 0, 0)
        filter_layout.setSpacing(4)

        self.lbl_filter_title = QLabel(filter_widget)
        font = self.lbl_filter_title.font()
        font.setBold(True)
        self.lbl_filter_title.setFont(font)
        bind_text(self.lbl_filter_title, "livevals.var_filter_title", "Variables")
        filter_layout.addWidget(self.lbl_filter_title)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(4)
        self.btn_select_all = QPushButton(filter_widget)
        bind_text(self.btn_select_all, "livevals.select_all", "All")
        bind_tip(self.btn_select_all, "livevals.tip_select_all", "Show all variables in the table")
        self.btn_select_all.clicked.connect(self.select_all_variables)
        btn_row.addWidget(self.btn_select_all)

        self.btn_primary_only = QPushButton(filter_widget)
        bind_text(self.btn_primary_only, "livevals.select_primary", "Primary")
        bind_tip(self.btn_primary_only, "livevals.tip_select_primary", "Show only time and dynamic variables (hide static constants to reduce clutter)")
        self.btn_primary_only.clicked.connect(self.select_primary_variables)
        btn_row.addWidget(self.btn_primary_only)

        self.btn_deselect_all = QPushButton(filter_widget)
        bind_text(self.btn_deselect_all, "livevals.deselect_all", "None")
        bind_tip(self.btn_deselect_all, "livevals.tip_deselect_all", "Hide all variables so you can pick just a few to watch")
        self.btn_deselect_all.clicked.connect(self.deselect_all_variables)
        btn_row.addWidget(self.btn_deselect_all)
        filter_layout.addLayout(btn_row)

        self.list_vars = QListWidget(filter_widget)
        self.list_vars.itemChanged.connect(self._on_var_item_changed)
        filter_layout.addWidget(self.list_vars)
        filter_widget.setMinimumWidth(155)
        filter_widget.setMaximumWidth(240)

        # Bang gia tri
        self.table = QTableWidget(0, 0, self.splitter)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.itemSelectionChanged.connect(self._on_row_selected)

        self.splitter.addWidget(filter_widget)
        self.splitter.addWidget(self.table)
        self.splitter.setStretchFactor(0, 0)
        self.splitter.setStretchFactor(1, 1)
        root_layout.addWidget(self.splitter, 1)

        # Dong trang thai
        self.lbl_status = QLabel(self)
        root_layout.addWidget(self.lbl_status)

        # Thanh nut bam duoi cung
        row = QHBoxLayout()
        row.setSpacing(6)
        self.btn_freeze = QPushButton(self)
        bind_text(self.btn_freeze, "livevals.btn_freeze", "Freeze")
        bind_tip(self.btn_freeze, "livevals.tip_freeze", "Pause table updates so you can inspect values without scrolling away")
        self.btn_freeze.setCheckable(True)
        self.btn_freeze.toggled.connect(self._on_freeze_toggled)
        row.addWidget(self.btn_freeze)

        self.btn_clear = QPushButton(self)
        bind_text(self.btn_clear, "livevals.btn_clear", "Clear")
        bind_tip(self.btn_clear, "livevals.tip_clear", "Clear all recorded snapshot columns/rows")
        self.btn_clear.clicked.connect(self.clear_values)
        row.addWidget(self.btn_clear)

        self.btn_export = QPushButton(self)
        bind_text(self.btn_export, "livevals.btn_export", "Export CSV")
        bind_tip(self.btn_export, "livevals.tip_export", "Export the currently visible variables and recorded steps to a CSV file")
        self.btn_export.clicked.connect(self.export_csv)
        row.addWidget(self.btn_export)

        row.addStretch(1)

        self.btn_close = QPushButton(self)
        bind_text(self.btn_close, "livevals.btn_close", "Close")
        bind_tip(self.btn_close, "livevals.tip_close", "Close this window (re-opening keeps tracking future runs)")
        self.btn_close.clicked.connect(self.close)
        row.addWidget(self.btn_close)

        root_layout.addLayout(row)

    def _wire_engine(self):
        """Noi dung vao cac signal cong khai cua dong ho mo phong.
        Ngat truoc khi noi de tranh noi trung khi dong/mo lai cua so.
        """
        for signal, slot in ((self.engine.step_dispatched, self._on_step),
                             (self.engine.state_changed, self._on_state_changed),
                             (self.engine.simulation_finished, self._on_finished)):
            try:
                signal.disconnect(slot)
            except (TypeError, RuntimeError):
                pass
            signal.connect(slot)

    def _unwire_engine(self):
        """Ngắt kết nối signal khi cửa sổ bị ẩn/đóng (tránh cập nhật bảng vô ích)."""
        for signal, slot in ((self.engine.step_dispatched, self._on_step),
                             (self.engine.state_changed, self._on_state_changed),
                             (self.engine.simulation_finished, self._on_finished)):
            try:
                signal.disconnect(slot)
            except (TypeError, RuntimeError):
                pass

    # -------------------------------------------------- Khoi tao bien & bo loc

    def _time_var_name(self) -> str:
        params = getattr(getattr(self.engine, "solver", None), "params", None)
        return getattr(params, "integrator", None) or "t"

    def _open_help_topic(self):
        from gui.dlg.help_viewer import DocumentViewerDialog
        DocumentViewerDialog.open_documentation(self, initial_topic="dialog_live_values")

    @staticmethod
    def _classify_widget_kind(wm) -> str:
        cname = str(
            (wm.get("__CLASS__", "") if hasattr(wm, "get") else "")
            or (wm.get("className", "") if hasattr(wm, "get") else "")
            or getattr(wm, "widget_type", "")
            or ""
        )
        if "Constant" in cname:
            return "constant"
        if "Cumulate" in cname:
            return "cumulate"
        if "Variation" in cname:
            return "variation"
        if "Function" in cname:
            return "function"
        if "Measure" in cname:
            return "measure"
        if "Steer" in cname:
            return "steer"
        if "Trigger" in cname:
            return "trigger"
        if "Adopt" in cname:
            return "adopt"
        return "variable"

    def _var_tooltip(self, name: str) -> str:
        kind = self._var_kinds.get(name, "variable")
        kind_labels = {
            "time": tr("livevals.kind_time", "Simulation time / integrator variable"),
            "cumulate": tr("livevals.kind_cumulate", "State variable (Cumulate — changes over time)"),
            "variation": tr("livevals.kind_variation", "Rate of change (Variation)"),
            "function": tr("livevals.kind_function", "Calculated function (Function)"),
            "constant": tr("livevals.kind_constant", "Constant parameter (fixed value)"),
            "measure": tr("livevals.kind_measure", "Measurement input (Measure)"),
            "steer": tr("livevals.kind_steer", "Control / relay block (Steer)"),
            "trigger": tr("livevals.kind_trigger", "Trigger block (Trigger)"),
            "adopt": tr("livevals.kind_adopt", "Adopted value block (Adopt)"),
            "data": tr("livevals.kind_data", "Imported data table column"),
            "script": tr("livevals.kind_script", "Script variable"),
            "variable": tr("livevals.kind_variable", "Model variable"),
        }
        return f"{name} — {kind_labels.get(kind, kind_labels['variable'])}"

    def _setup_variables(self):
        """Quet danh sach bien trong mo hinh va cap nhat bo loc, combobox."""
        doc = getattr(self.engine, "doc", None)
        widgets = list(getattr(getattr(doc, "model", None), "widgets", {}).values())
        time_var = self._time_var_name()

        names = [time_var]
        kinds: dict[str, str] = {time_var: "time"}
        for wm in widgets:
            name = getattr(wm, "name", "") or ""
            if name and name not in names:
                names.append(name)
                kinds[name] = self._classify_widget_kind(wm)

        from model.data_table import load_model_data_table
        tbl = load_model_data_table(doc)
        if tbl is not None and tbl.is_active():
            for col in tbl.variable_names():
                if col and col not in names:
                    names.append(col)
                    kinds[col] = "data"

        old_vis = set(self._visible_vars)
        self.var_names = names
        self._var_names_set = set(names)
        self._var_kinds = kinds
        self._visible_vars = set(names) if not old_vis else (old_vis & set(names)) | (set(names) - old_vis)

        # Cap nhat combobox theo doi bien
        cur_track = self.combo_track_var.currentText()
        self.combo_track_var.blockSignals(True)
        self.combo_track_var.clear()
        self.combo_track_var.addItems(names)
        if cur_track in names:
            self.combo_track_var.setCurrentText(cur_track)
        else:
            self.combo_track_var.setCurrentText(time_var)
            self._tracking_var = time_var
        self.combo_track_var.blockSignals(False)

        # Cap nhat danh sach checklist bien
        self.list_vars.blockSignals(True)
        self.list_vars.clear()
        for name in names:
            item = QListWidgetItem(name, self.list_vars)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            check_state = Qt.CheckState.Checked if name in self._visible_vars else Qt.CheckState.Unchecked
            item.setCheckState(check_state)
            item.setToolTip(self._var_tooltip(name))
        self.list_vars.blockSignals(False)

        self._rebuild_table()
        self._update_status()

    def _ensure_variable(self, name: str):
        """Them bien moi (vi du bien tu script) neu chua co trong danh sach."""
        if not name or name in self._var_names_set:
            return
        self.var_names.append(name)
        self._var_names_set.add(name)
        self._var_kinds.setdefault(name, "script")
        self._visible_vars.add(name)

        self.combo_track_var.blockSignals(True)
        self.combo_track_var.addItem(name)
        self.combo_track_var.blockSignals(False)

        self.list_vars.blockSignals(True)
        item = QListWidgetItem(name, self.list_vars)
        item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
        item.setCheckState(Qt.CheckState.Checked)
        item.setToolTip(self._var_tooltip(name))
        self.list_vars.blockSignals(False)

        self._rebuild_table()

    # ---------------------------------------------------- Xu ly theo doi & UI

    def _on_track_var_changed(self, text: str):
        if text:
            self._tracking_var = text
            self._last_tracked_val = None
            self._first_snapshot_taken = False
            self._update_status()

    def _on_interval_changed(self, val: float):
        self._interval = float(val)
        self._update_status()

    def _on_offset_changed(self, val: float):
        self._offset = float(val)
        self._update_status()

    def _on_orientation_changed(self, idx: int):
        data = self.combo_orientation.currentData()
        if data:
            self.set_orientation(data)

    def set_orientation(self, orient: str):
        """Chuyen chieu hien thi: 'vertical' (Doc) hoac 'horizontal' (Ngang)."""
        if orient not in ("vertical", "horizontal"):
            return
        if self._orientation != orient:
            self._orientation = orient
            self.combo_orientation.blockSignals(True)
            idx = self.combo_orientation.findData(orient)
            if idx >= 0:
                self.combo_orientation.setCurrentIndex(idx)
            self.combo_orientation.blockSignals(False)
            self._rebuild_table()

    def set_tracking_config(self, var_name: str, interval: float = 0.0, offset: float = 0.0):
        """Thiet lap cau hinh theo doi bang ma lenh (ho tro test)."""
        if var_name in self.var_names:
            self.combo_track_var.setCurrentText(var_name)
            self._tracking_var = var_name
        self.spin_interval.setValue(interval)
        self._interval = float(interval)
        self.spin_offset.setValue(offset)
        self._offset = float(offset)
        self._last_tracked_val = None
        self._first_snapshot_taken = False

    def select_all_variables(self):
        """Chon tat ca bien."""
        self.list_vars.blockSignals(True)
        for i in range(self.list_vars.count()):
            self.list_vars.item(i).setCheckState(Qt.CheckState.Checked)
        self.list_vars.blockSignals(False)
        self._visible_vars = set(self.var_names)
        self._apply_visibility()

    def select_primary_variables(self):
        """Chi chon bien thoi gian va cac bien thay doi (an hang so Constant de do roi)."""
        primary = {
            name for name in self.var_names
            if self._var_kinds.get(name, "variable") != "constant"
        }
        if not primary:
            primary = set(self.var_names)
        self.list_vars.blockSignals(True)
        for i in range(self.list_vars.count()):
            item = self.list_vars.item(i)
            item.setCheckState(
                Qt.CheckState.Checked if item.text() in primary else Qt.CheckState.Unchecked
            )
        self.list_vars.blockSignals(False)
        self._visible_vars = primary
        self._apply_visibility()

    def deselect_all_variables(self):
        """Bo chon tat ca bien."""
        self.list_vars.blockSignals(True)
        for i in range(self.list_vars.count()):
            self.list_vars.item(i).setCheckState(Qt.CheckState.Unchecked)
        self.list_vars.blockSignals(False)
        self._visible_vars.clear()
        self._apply_visibility()

    def _on_var_item_changed(self, item: QListWidgetItem):
        name = item.text()
        if item.checkState() == Qt.CheckState.Checked:
            self._visible_vars.add(name)
        else:
            self._visible_vars.discard(name)
        self._apply_visibility()

    def set_variable_visible(self, var_name: str, visible: bool):
        """An/hien bien bang ma lenh (ho tro test)."""
        if visible:
            self._visible_vars.add(var_name)
        else:
            self._visible_vars.discard(var_name)
        self.list_vars.blockSignals(True)
        for i in range(self.list_vars.count()):
            item = self.list_vars.item(i)
            if item.text() == var_name:
                item.setCheckState(Qt.CheckState.Checked if visible else Qt.CheckState.Unchecked)
                break
        self.list_vars.blockSignals(False)
        self._apply_visibility()

    def is_variable_visible(self, var_name: str) -> bool:
        return var_name in self._visible_vars

    def _apply_visibility(self):
        """Cap nhat an/hien cac hang hoac cot tren QTableWidget."""
        if self._orientation == "vertical":
            for r, name in enumerate(self.var_names):
                self.table.setRowHidden(r, name not in self._visible_vars)
        else:
            for c, name in enumerate(self.var_names):
                self.table.setColumnHidden(c, name not in self._visible_vars)

    # ------------------------------------------------------ Dinh dang & Tao bang

    def _format_value(self, val) -> str:
        if val is None or val == "":
            return ""
        try:
            return VALUE_FORMAT.format(float(val))
        except (TypeError, ValueError):
            return str(val)

    def _rebuild_table(self):
        """Xay dung lai toan bo bang theo chieu hien tai va danh sach snapshots."""
        self.table.setRowCount(0)
        self.table.setColumnCount(0)

        if self._orientation == "vertical":
            # Chieu doc: Moi bien la 1 hang
            # Cot 0: Ten bien, Cot 1: Gia tri hien tai, Cot 2+: Cac snapshot
            num_rows = len(self.var_names)
            num_cols = 2 + len(self._snapshots)
            self.table.setRowCount(num_rows)
            self.table.setColumnCount(num_cols)

            headers = [tr("livevals.col_var", "Variable"), tr("livevals.col_current", "Current")]
            for snap in self._snapshots:
                headers.append(VALUE_FORMAT.format(snap["ref_val"]))
            self.table.setHorizontalHeaderLabels(headers)

            for r, name in enumerate(self.var_names):
                # Cot 0: Ten bien
                item_name = QTableWidgetItem(name)
                font = item_name.font()
                font.setBold(True)
                item_name.setFont(font)
                item_name.setToolTip(self._var_tooltip(name))
                self.table.setItem(r, 0, item_name)

                # Cot 1: Gia tri hien tai
                cur_val = self._current_t if name == self._time_var_name() else self._current_state.get(name)
                item_cur = QTableWidgetItem(self._format_value(cur_val))
                item_cur.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.table.setItem(r, 1, item_cur)

                # Cot 2+: Cac snapshot da ghi
                for c_idx, snap in enumerate(self._snapshots):
                    s_val = snap["t"] if name == self._time_var_name() else snap["state"].get(name)
                    item_s = QTableWidgetItem(self._format_value(s_val))
                    item_s.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                    self.table.setItem(r, 2 + c_idx, item_s)

            h_header = self.table.horizontalHeader()
            h_header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
            if self.table.columnCount() > 0:
                h_header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
                if self.table.columnCount() > 1:
                    h_header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)

        else:
            # Chieu ngang: Moi bien la 1 cot, cac snapshot la tung hang (moi nhat tren cung)
            self.table.setColumnCount(len(self.var_names))
            self.table.setHorizontalHeaderLabels(self.var_names)
            h_header = self.table.horizontalHeader()
            h_header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

            # Snapshots ghi theo thu tu nguoc lai (moi nhat tren dau dong 0)
            self.table.setRowCount(len(self._snapshots))
            for r_idx, snap in enumerate(reversed(self._snapshots)):
                for c_idx, name in enumerate(self.var_names):
                    s_val = snap["t"] if name == self._time_var_name() else snap["state"].get(name)
                    item = QTableWidgetItem(self._format_value(s_val))
                    if c_idx == 0:
                        item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                    self.table.setItem(r_idx, c_idx, item)

        self._apply_visibility()

    # ------------------------------------------------------------- Engine Signals

    def _on_state_changed(self, state: str):
        from util.constants import SIM_STATE_RUNNING, SIM_STATE_PAUSED
        prev_state = getattr(self, "_last_engine_state", None)
        self._last_engine_state = state
        self._sim_running = (state == SIM_STATE_RUNNING)
        # Chỉ dọn bảng khi BẮT ĐẦU phiên chạy mới (từ STOPPED/REPLAYING -> RUNNING hoặc Single Step mới),
        # KHÔNG xóa khi bấm Resume từ PAUSED và KHÔNG xóa khi Replay!
        if state == SIM_STATE_RUNNING and prev_state != SIM_STATE_PAUSED:
            if not self._frozen:
                self.clear_values(keep_columns=True)
            if self._frozen:
                self.btn_freeze.setChecked(False)
        elif state == SIM_STATE_PAUSED and prev_state not in (SIM_STATE_RUNNING, SIM_STATE_PAUSED):
            if not self._frozen:
                self.clear_values(keep_columns=True)
        self._update_status()

    def _on_finished(self):
        self._sim_running = False
        self._update_status()

    def _on_step(self, t: float, state: dict):
        """Mot buoc tinh moi tu engine: cap nhat gia tri hien tai va ghi snapshot neu thoa man."""
        if self._frozen or self._hidden:
            return

        if len(self._var_names_set) != len(self.var_names):
            self._var_names_set = set(self.var_names)

        if state:
            # Phat hien bien moi tu kich ban va bo sung vao bang
            for k in state.keys():
                if k not in self._var_names_set:
                    self._ensure_variable(k)

        if not self.var_names:
            return

        self._current_t = float(t)
        self._current_state = dict(state)
        time_var = self._time_var_name()

        # 1. Cap nhat cot "Hien tai" neu dang o che do doc
        if self._orientation == "vertical":
            for r, name in enumerate(self.var_names):
                val = t if name == time_var else state.get(name)
                item = self.table.item(r, 1)
                if item is not None:
                    new_txt = self._format_value(val)
                    if item.text() != new_txt:
                        item.setText(new_txt)

        # Trong che do Replay Trace: chi cap nhat cot "Hien tai", KHONG ghi trung lap snapshot moi!
        is_rep = getattr(self.engine, "is_replaying", None)
        if callable(is_rep) and is_rep():
            return

        # 2. Xac dinh gia tri bien quy chieu (tracking variable)
        ref_raw = t if self._tracking_var == time_var else state.get(self._tracking_var)
        try:
            ref_num = float(ref_raw) if ref_raw is not None else None
        except (TypeError, ValueError):
            ref_num = None

        if ref_num is None:
            return

        # 3. Kiem tra dieu kien loc buoc trung lap khi interval == 0
        state_signature = tuple(state.get(k) for k in self.var_names if k != time_var)
        if self._interval <= 0.0 and self._last_state_signature is not None and state_signature == self._last_state_signature:
            # Khong gia tri bien nao thay doi (chi thoi gian t troi), bo qua
            return

        # 4. Kiem tra dieu kien ghi nhan snapshot (Offset & Interval)
        should_record = False
        if not self._first_snapshot_taken:
            # Diem dau tien can dat nguong offset
            if ref_num >= self._offset - 1e-9:
                should_record = True
                self._first_snapshot_taken = True
                self._last_tracked_val = ref_num
                self._last_state_signature = state_signature
        else:
            if self._interval <= 0.0:
                should_record = True
                self._last_tracked_val = ref_num
                self._last_state_signature = state_signature
            else:
                if self._last_tracked_val is None or abs(ref_num - self._last_tracked_val) >= self._interval - 1e-9:
                    should_record = True
                    self._last_tracked_val = ref_num
                    self._last_state_signature = state_signature

        if should_record:
            step_index = len(getattr(self.engine.trace_buffer, "snapshots", []))
            snapshot = {
                "step_index": step_index,
                "t": float(t),
                "ref_val": ref_num,
                "state": dict(state)
            }
            self._snapshots.append(snapshot)

            if self._orientation == "vertical":
                col_idx = self.table.columnCount()
                self.table.insertColumn(col_idx)
                self.table.setHorizontalHeaderItem(
                    col_idx, QTableWidgetItem(VALUE_FORMAT.format(ref_num)))

                for r, name in enumerate(self.var_names):
                    val = t if name == time_var else state.get(name)
                    item = QTableWidgetItem(self._format_value(val))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                    self.table.setItem(r, col_idx, item)

                while self.table.columnCount() > MAX_COLS + 2:
                    self.table.removeColumn(2)
                    if self._snapshots:
                        self._snapshots.pop(0)

                # Cuon theo chieu ngang den cot moi nhat
                self.table.scrollToBottom()

            else:
                # Che do ngang: chen dong 0 len dau bang
                self.table.insertRow(0)
                for c, name in enumerate(self.var_names):
                    val = t if name == time_var else state.get(name)
                    item = QTableWidgetItem(self._format_value(val))
                    if c == 0:
                        item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                    self.table.setItem(0, c, item)

                while self.table.rowCount() > MAX_ROWS:
                    self.table.removeRow(self.table.rowCount() - 1)
                    if self._snapshots:
                        self._snapshots.pop(0)

        self._update_status()

    # --------------------------------------------------------------- Actions

    def _on_freeze_toggled(self, checked: bool):
        self._frozen = bool(checked)
        if not checked:
            self.table.clearSelection()
        self._update_status()

    def _on_row_selected(self):
        if not self._frozen:
            return
        self._update_status()

    def clear_values(self, keep_columns: bool = True):
        """Xoa toan bo du lieu snapshots da ghi."""
        self._snapshots.clear()
        self._last_tracked_val = None
        self._last_state_signature = None
        self._first_snapshot_taken = False
        self._rebuild_table()
        self._update_status()

    def export_csv(self):
        """Xuat bang ra tep CSV theo dung chieu va cac bien dang duoc chon hien thi."""
        if not self._snapshots and not (self._orientation == "vertical" and self._current_state):
            QMessageBox.information(
                self, tr("livevals.export_title", "Export values"),
                tr("livevals.export_empty", "There are no rows to export yet."))
            return

        path, _ = file_dialog.get_save_file_name(
            self, tr("livevals.export_title", "Export values"),
            CSV_FILTER, hint="live_values.csv")
        if not path:
            return
        if not path.lower().endswith(".csv"):
            path += ".csv"

        from util.task_progress import TaskProgress
        time_var = self._time_var_name()
        total_rows = (
            len([n for n in self.var_names if n in self._visible_vars])
            if self._orientation == "vertical"
            else len(self._snapshots)
        )
        canceled = False
        try:
            with TaskProgress(
                parent=self,
                label=tr("livevals.exporting", "Exporting CSV..."),
                total=max(total_rows, 1),
                threshold=2000,
                cancel_text=tr("common.cancel", "Cancel"),
                title=tr("livevals.export_title", "Export values"),
            ) as progress:
                with open(path, "w", encoding="utf-8-sig", newline="") as handle:
                    if self._orientation == "vertical":
                        # Che do doc: Dong dau la tieu de cot (Bien, Hien tai, snap1, snap2...)
                        headers = [tr("livevals.col_var", "Variable"), tr("livevals.col_current", "Current")]
                        for snap in self._snapshots:
                            headers.append(VALUE_FORMAT.format(snap["ref_val"]))
                        handle.write(";".join(headers) + "\n")

                        # Cac dong cho tung bien dang hien thi
                        for name in self.var_names:
                            if name not in self._visible_vars:
                                continue
                            if progress.tick():
                                canceled = True
                                break
                            cur_val = self._current_t if name == time_var else self._current_state.get(name)
                            row = [name, self._format_value(cur_val)]
                            for snap in self._snapshots:
                                v = snap["t"] if name == time_var else snap["state"].get(name)
                                row.append(self._format_value(v))
                            handle.write(";".join(row) + "\n")

                    else:
                        # Che do ngang: Dong tieu de la cac bien hien thi
                        visible_names = [n for n in self.var_names if n in self._visible_vars]
                        handle.write(";".join(visible_names) + "\n")
                        # Ghi theo thu tu moi nhat -> cu nhat (nhu tren table)
                        for snap in reversed(self._snapshots):
                            if progress.tick():
                                canceled = True
                                break
                            row = []
                            for name in visible_names:
                                v = snap["t"] if name == time_var else snap["state"].get(name)
                                row.append(self._format_value(v))
                            handle.write(";".join(row) + "\n")

        except OSError as exc:
            QMessageBox.warning(
                self, tr("livevals.export_title", "Export values"),
                tr("livevals.export_failed", "The file could not be written: {error}").format(error=exc))
            return

        if canceled:
            try:
                import os
                if os.path.exists(path):
                    os.remove(path)
            except OSError:
                pass
            return

        count = len(self.var_names) if self._orientation == "vertical" else len(self._snapshots)
        parent_frame = self.window()
        status = getattr(parent_frame, "statusBar", None)
        if callable(status):
            status().showMessage(
                tr("livevals.export_done", "Saved {count} rows to: {path}").format(
                    count=count, path=path), 5000)

    # --------------------------------------------------------------- Status

    def _update_status(self):
        snap_count = len(self._snapshots)

        if self._frozen:
            text = tr("livevals.status_frozen", "Frozen - pick a row to read that step back.")
        elif self._sim_running:
            text = tr(
                "livevals.status_running_config",
                "Running - {count} snapshots recorded (track by {var}, interval {interval}, offset {offset})."
            ).format(
                count=snap_count,
                var=self._tracking_var,
                interval=self._interval,
                offset=self._offset
            )
        elif snap_count:
            text = tr("livevals.status_finished", "Last run finished with {total} steps.").format(total=snap_count)
        else:
            text = tr("livevals.status_empty", "Press Play to fill this table with the values of each step.")
        if text != self._last_status_text:
            self._last_status_text = text
            self.lbl_status.setText(text)

    def retranslate_ui(self):
        if sip.isdeleted(self):
            return
        self.setWindowTitle(tr("livevals.title", "Live values"))
        self.spin_interval.setSpecialValueText(tr("livevals.all_steps", "0 (All steps)"))
        self.combo_orientation.blockSignals(True)
        if self.combo_orientation.count() >= 2:
            self.combo_orientation.setItemText(0, tr("livevals.orient_vertical", "Vertical (Variables in rows)"))
            self.combo_orientation.setItemText(1, tr("livevals.orient_horizontal", "Horizontal (Variables in columns)"))
        self.combo_orientation.blockSignals(False)
        for i in range(self.list_vars.count()):
            item = self.list_vars.item(i)
            if item is not None:
                item.setToolTip(self._var_tooltip(item.text()))
        self._rebuild_table()
        self._last_status_text = None
        self._update_status()

    # ---------------------------------------------------------------- Hook

    def showEvent(self, event):
        super().showEvent(event)
        self._hidden = False
        self._wire_engine()
        self._setup_variables()

    def hideEvent(self, event):
        if not event.spontaneous():
            self._hidden = True
            self._unwire_engine()
        super().hideEvent(event)

    def closeEvent(self, event):
        self._hidden = True
        self._unwire_engine()
        super().closeEvent(event)
