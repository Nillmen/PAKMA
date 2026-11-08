"""
Bang gia tri dang chay cua mo hinh vat ly (LiveValuesDialog).

Ly do co: PAKMA 2002 liet ke moi bien trong bang 5 cot
"Variable / Bezeichnung / Vorgabe / Letzter W. / Neuer W."
(fpakvars.pas dong 82-86) va cap nhat "Letzter W."/"Neuer W." sau tung buoc
tinh. JPAKMA khong chuyen duoc cua nay sang (chi co InspectorView xem thuoc
tinh cua model, khong xem duoc chuoi gia tri theo thoi gian), nen PyPAKMA
cung khong co. Doan nay bo phan that do: khi bam Play, moi buoc tinh cua
PMEEngine in ra mot dong "buoc / thoi diem / gia tri tung khoi PM".

Kien truc: file nam o tang gui, chi noi vao signal cong khai cua PMEEngine
(step_dispatched, state_changed, simulation_finished) va doc
trace_buffer cua engine de xem lai buoc cu. Khong them bot bat ky thuoc tinh
nao vao model, vì vay tep .pap khong doi dinh dang.
"""
from typing import Optional

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLabel, QAbstractItemView, QHeaderView, QMessageBox,
    QWidget
)
from PyQt6.QtCore import Qt

from gui.util import file_dialog
from util.i18n import tr, bind_text

# Bo loc cua so "Luu tep" khi xuat CSV.
CSV_FILTER = "CSV file (*.csv)"

# So hien thi: 6 chu so co nghia, bao "9.81" va "1000000" deu ngan.
VALUE_FORMAT = "{:.6g}"
# Tran so dong du luu trong bang. Trace buffer co the lon hon nhieu (mot
# du án chay dai hang chuc nghin buoc); bang chi la cua so nhin, khong phai
# bom du lieu, nen gi cu cho nho de giao dien khong girog.
MAX_ROWS = 1000


class LiveValuesDialog(QDialog):
    """Bảng theo dõi giá trị từng bước của các khối mô hình khi mô phỏng chạy."""

    def __init__(self, engine, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.engine = engine
        # Cột hiển thị: biến thời gian + tên trong cuả mỗi khoi PM.
        self.var_names: list[str] = []
        # Dong bang luu theo thu tu xuat hiên (dong 0 = buoc muon nhat trong
        # tam nhin thay), khong phai thu buoc; de tr ra trace_buffer khi dong bang.
        self._step_indexes: list[int] = []
        self._frozen = False
        self._sim_running = False
        # Cột hiển thị thật: thời gian + chỉ những biến CÓ giá trị. Khoi PM
        # bỏ trống (kanone: C1/F1...) khong choan choang bang.
        self._shown: list[str] = ["t"]
        # Chuoi gia tri (tr cot thoi gian) cua dong gan duoc ghi cuoi, de
        # bo qua dong chi khac nhau moi thoi diem t (kich ban vong lap cho
        # nghi thi t tang lien tuc ma vat khong chay -> dong giong nhau loat).
        self._last_cells: Optional[tuple] = None

        self.setWindowTitle(tr("livevals.title", "Live values"))
        self.resize(620, 420)
        self._build_ui()
        self._wire_engine()
        self._setup_columns()
        self._update_status()

    # ----------------------------------------------------------------- UI

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        self.table = QTableWidget(0, 0, self)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setHighlightSections(False)
        self.table.itemSelectionChanged.connect(self._on_row_selected)
        layout.addWidget(self.table, 1)

        self.lbl_status = QLabel(self)
        layout.addWidget(self.lbl_status)

        row = QHBoxLayout()
        row.setSpacing(6)
        self.btn_freeze = QPushButton(self)
        bind_text(self.btn_freeze, "livevals.btn_freeze", "Freeze")
        self.btn_freeze.setCheckable(True)
        self.btn_freeze.toggled.connect(self._on_freeze_toggled)
        row.addWidget(self.btn_freeze)

        self.btn_clear = QPushButton(self)
        bind_text(self.btn_clear, "livevals.btn_clear", "Clear")
        self.btn_clear.clicked.connect(self.clear_values)
        row.addWidget(self.btn_clear)

        self.btn_export = QPushButton(self)
        bind_text(self.btn_export, "livevals.btn_export", "Export CSV")
        self.btn_export.clicked.connect(self.export_csv)
        row.addWidget(self.btn_export)

        row.addStretch(1)

        self.btn_close = QPushButton(self)
        bind_text(self.btn_close, "livevals.btn_close", "Close")
        self.btn_close.clicked.connect(self.close)
        row.addWidget(self.btn_close)

        layout.addLayout(row)

    def _wire_engine(self):
        """Noi dung vao cac signal cong khai cua dong ho mo phong.

        Ngat truoc khi noi: bang co the bi dong (closeEvent da ngat) roi mo
        lai nhieu lan; neu noi chen lan hai thi moi buoc tinh in hai dong.
        """
        for signal, slot in ((self.engine.step_dispatched, self._on_step),
                             (self.engine.state_changed, self._on_state_changed),
                             (self.engine.simulation_finished, self._on_finished)):
            try:
                signal.disconnect(slot)
            except (TypeError, RuntimeError):
                pass  # chua tung noi (lan dau) hoac object da bi huy
            signal.connect(slot)

    # ------------------------------------------------------- cột / dữ liệu

    def _setup_columns(self):
        """Danh sach cot: bien thoi gian + ten trong cua moi khoi PM trong du an."""
        doc = getattr(self.engine, "doc", None)
        widgets = list(getattr(getattr(doc, "model", None), "widgets", {}).values())
        params = getattr(getattr(self.engine, "solver", None), "params", None)
        time_var = getattr(params, "integrator", None) or "t"

        names = [time_var]
        for wm in widgets:
            name = getattr(wm, "name", "") or ""
            if name and name not in names:
                names.append(name)

        self.var_names = names
        # Moi lan cap nhat cot: an all, chi cho lai cot thoi gian; cot bien
        # chi mo khi buoc tinh thuc su co gia tri (xem _ensure_shown).
        self._shown = [time_var]
        self._apply_header()
        self._update_status()

    def _apply_header(self):
        """Mo cot dang hien va chia deu be ngang: moi cot bang nhau, phu kin."""
        self.table.setColumnCount(len(self._shown))
        self.table.setHorizontalHeaderLabels(self._shown)
        header = self.table.horizontalHeader()
        # Stretch: keo cua so to/nho thi moi cot cung gian/co deu theo, luc
        # nao quo phu het dien nganh. Chu dai qua cot se bi cat va xem
        # day du bang tooltip khi de chuot len o.
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

    def _format_row(self, t: float, state: dict) -> list[str]:
        """Mot dong chuoi theo thu tu cot dang hien; bien thieu in trong."""
        cells = [VALUE_FORMAT.format(float(t))]
        for name in self._shown[1:]:
            value = state.get(name)
            if value is None:
                cells.append("")
            else:
                try:
                    cells.append(VALUE_FORMAT.format(float(value)))
                except (TypeError, ValueError):
                    cells.append(str(value))
        return cells

    # ------------------------------------------------------------- signal

    def _on_state_changed(self, state: str):
        from util.constants import SIM_STATE_RUNNING
        self._sim_running = (state == SIM_STATE_RUNNING)
        if self._sim_running:
            # Bam Play la sang bang moi: dong cu cua lan chay truoc de lay
            # so sinh khong con dung voi buoc tinh moi.
            if not self._frozen:
                self.clear_values(keep_columns=True)
            self._on_freeze_toggled(False) if self._frozen else None
        self._update_status()

    def _on_finished(self):
        self._sim_running = False
        self._update_status()

    def _on_step(self, t: float, state: dict):
        """Mot buoc tinh moi: them mot dong len dau bang (che do live)."""
        if self._frozen:
            return
        if state and self.table.columnCount() <= 1:
            # Mo du an sau khi mo bang (hoc bang con trong) -> cap nhat cot.
            self._setup_columns()
        if state:
            # Bang kieu PAKMA 2002: chi mo cot cho bien THUC SU co gia tri.
            self._ensure_shown(state)
        if not self._shown:
            return

        cells = self._format_row(t, state)
        signature = tuple(cells[1:])
        if self._last_cells is not None and signature == self._last_cells:
            # Khong gia tri nao doi (chi t tang) -> dong vo nghia, bo qua.
            return
        self._last_cells = signature

        step_index = len(getattr(self.engine.trace_buffer, "snapshots", []))
        self._insert_row(step_index, cells)
        self._update_status()

    def _ensure_shown(self, state: dict):
        """Them cot cho bien dau tien co gia tri trong buoc tinh.

        An xa bang bien toan cuc cua PAKMA 2002 (fpakvars.pas): moi bien so
        cua kich ban (vx, alpha...) co cot rieng. Khoi PM bo trong (khong
        duoc tinh) khong bao gio xuat hien trong state -> khong choang cot
        trong bang.
        """
        changed = False
        for key, value in state.items():
            if value is None or key in self._shown:
                continue
            self._shown.append(key)
            changed = True
        if changed:
            self._apply_header()

    def _insert_row(self, step_index: int, cells: list[str]):
        self.table.insertRow(0)
        for column, text in enumerate(cells):
            item = QTableWidgetItem(text)
            if column == 0:
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(0, column, item)
        self._step_indexes.insert(0, step_index)

        # Cat bo dong cu nhat khi vuot tran tam nhin thay.
        while self.table.rowCount() > MAX_ROWS:
            self.table.removeRow(self.table.rowCount() - 1)
            self._step_indexes.pop()

    # --------------------------------------------------------------- actions

    def _on_freeze_toggled(self, checked: bool):
        """Dong bang: ngung ghi them de xem ky, va mo khong che chon dong."""
        self._frozen = bool(checked)
        if not checked:
            self.table.clearSelection()
        self._update_status()

    def _on_row_selected(self):
        """Khi dong bang, chon mot dong de doc lai gia tri cua buoc do."""
        if not self._frozen:
            return
        self._update_status()

    def clear_values(self, keep_columns: bool = True):
        """Xoa toan bo dong (gi nguyen cot)."""
        self.table.setRowCount(0)
        self._step_indexes.clear()
        self._last_cells = None
        if not keep_columns:
            self._setup_columns()
        self._update_status()

    def export_csv(self):
        """Xuat bang ra tep CSV; chi xuat nhung dong dang hien thi."""
        if self.table.rowCount() == 0:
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
        try:
            with open(path, "w", encoding="utf-8-sig", newline="") as handle:
                handle.write(";".join(self._shown) + "\n")
                for row in range(self.table.rowCount()):
                    cells = []
                    for column in range(self.table.columnCount()):
                        item = self.table.item(row, column)
                        cells.append(item.text() if item else "")
                    handle.write(";".join(cells) + "\n")
        except OSError as exc:
            QMessageBox.warning(
                self, tr("livevals.export_title", "Export values"),
                tr("livevals.export_failed",
                   "The file could not be written: {error}").format(error=exc))
            return
        parent_frame = self.window()
        status = getattr(parent_frame, "statusBar", None)
        if callable(status):
            status().showMessage(
                tr("livevals.export_done", "Saved {count} rows to: {path}").format(
                    count=self.table.rowCount(), path=path), 5000)

    # --------------------------------------------------------------- status

    def _update_status(self):
        """Mot dòng dien giai: bang dang chay hay dong, co bao nhieu dong."""
        total = len(getattr(self.engine.trace_buffer, "snapshots", []))
        if self._frozen:
            row = self.table.currentRow()
            if row >= 0 and row < len(self._step_indexes):
                text = tr("livevals.status_frozen_row",
                          "Frozen - showing step {step} of {total} computed steps."
                          ).format(step=self._step_indexes[row], total=total)
            else:
                text = tr("livevals.status_frozen",
                          "Frozen - pick a row to read that step back.")
        elif self._sim_running:
            text = tr("livevals.status_running",
                      "Running - {rows} of {total} steps shown.").format(
                          rows=self.table.rowCount(), total=total)
        elif total:
            text = tr("livevals.status_finished",
                      "Last run finished with {total} steps.").format(total=total)
        else:
            text = tr("livevals.status_empty",
                      "Press Play to fill this table with the values of each step.")
        self.lbl_status.setText(text)

    # ----------------------------------------------------------------- hook

    def showEvent(self, event):
        """Mo bang len: lay cot theo du an hien tai va doc lai lan chay guong nhat."""
        super().showEvent(event)
        # Mo lai sau khi tung Close: closeEvent da ngat signal o day tru,
        # phai noi lai thi bang moi tiep tuc ghi duoc buoc tinh moi.
        self._wire_engine()
        self._setup_columns()

    def closeEvent(self, event):
        """Thoat bang: ngat ket noi de engine khong con goi ve object da bi huy."""
        try:
            self.engine.step_dispatched.disconnect(self._on_step)
            self.engine.state_changed.disconnect(self._on_state_changed)
            self.engine.simulation_finished.disconnect(self._on_finished)
        except (TypeError, RuntimeError):
            pass  # da ngat hoac object da bi huy
        super().closeEvent(event)
