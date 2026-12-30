# -*- coding: utf-8 -*-
"""Hộp thoại import & cấu hình bảng dữ liệu cho tab Model (CSV / TSV / XLSX)."""
from __future__ import annotations

import os
from typing import List, Optional

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from model.data_table import (
    ModelDataTable,
    guess_time_column,
    load_table_file,
)
from util.i18n import tr
from util.math_util import format_number

_PREVIEW_LIMIT = 200


class ModelDataTableDialog(QDialog):
    """Cho phép chọn tệp CSV/TSV/XLSX, xem trước dữ liệu và bật chạy mô phỏng theo bảng."""

    def __init__(
        self,
        initial_table: Optional[ModelDataTable] = None,
        *,
        integrator_var: str = "t",
        parent: Optional[QWidget] = None,
    ):
        super().__init__(parent)
        self._integrator_var = str(integrator_var or "t").strip() or "t"
        self._file_path: str = ""
        self._columns: List[str] = list(initial_table.columns) if initial_table else []
        self._rows: List[List[float]] = [list(r) for r in initial_table.rows] if initial_table else []
        self._source_name: str = str(initial_table.source_name or "") if initial_table else ""
        self._skipped_rows: int = 0
        self._reloading_opts: bool = False

        self.setWindowTitle(tr("dialog.data_table_title", "Model Data Table (Import)"))
        self.setMinimumSize(640, 440)
        self.resize(760, 520)
        from gui.util.window_chrome import configure_dialog_window, WINDOW_MODE_EXPANDABLE
        configure_dialog_window(self, mode=WINDOW_MODE_EXPANDABLE, modal=True)
        self._build_ui()

        if initial_table and initial_table.has_data():
            self.chk_enabled.setChecked(bool(initial_table.enabled))
            self.chk_interpolate.setChecked(bool(initial_table.interpolate))
            self._populate_time_combo(preferred=initial_table.time_column)
            self._populate_preview()
        else:
            self.chk_enabled.setChecked(False)
            self.chk_interpolate.setChecked(False)
            self._populate_time_combo(preferred="")
            self._update_status()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        self.chk_enabled = QCheckBox(
            tr(
                "dialog.data_table_enable",
                "Run simulation from this data table (instead of ODE formulas)",
            ),
            self,
        )
        root.addWidget(self.chk_enabled)

        # Hàng chọn tệp
        file_row = QHBoxLayout()
        file_row.setSpacing(8)
        self.btn_choose = QPushButton(
            tr("dialog.data_table_choose", "Import CSV / TSV / XLSX..."), self
        )
        self.btn_choose.setAutoDefault(False)
        self.btn_choose.clicked.connect(self._on_choose_file)
        self.btn_clear = QPushButton(tr("dialog.data_table_clear", "Clear"), self)
        self.btn_clear.setAutoDefault(False)
        self.btn_clear.clicked.connect(self._on_clear)
        self.lbl_file = QLabel(self)
        self.lbl_file.setWordWrap(True)
        file_row.addWidget(self.btn_choose)
        file_row.addWidget(self.btn_clear)
        file_row.addWidget(self.lbl_file, 1)
        root.addLayout(file_row)

        # Hàng tuỳ chọn phân tách & cột thời gian
        opts = QGridLayout()
        opts.setHorizontalSpacing(10)
        opts.setVerticalSpacing(6)

        opts.addWidget(QLabel(tr("dialog.data_table_delim", "Delimiter:"), self), 0, 0)
        self.combo_delim = QComboBox(self)
        self.combo_delim.addItem(tr("dialog.data_table_auto", "Auto"), "auto")
        self.combo_delim.addItem(tr("dialog.data_table_delim_comma", "Comma (,)"), ",")
        self.combo_delim.addItem(tr("dialog.data_table_delim_semi", "Semicolon (;)"), ";")
        self.combo_delim.addItem(tr("dialog.data_table_delim_tab", "Tab"), "\t")
        opts.addWidget(self.combo_delim, 0, 1)

        opts.addWidget(QLabel(tr("dialog.data_table_decimal", "Decimal:"), self), 0, 2)
        self.combo_decimal = QComboBox(self)
        self.combo_decimal.addItem(tr("dialog.data_table_auto", "Auto"), "auto")
        self.combo_decimal.addItem("Dot (.)", ".")
        self.combo_decimal.addItem("Comma (,)", ",")
        opts.addWidget(self.combo_decimal, 0, 3)

        self.chk_header = QCheckBox(
            tr("dialog.data_table_header", "First row is header"), self
        )
        self.chk_header.setChecked(True)
        opts.addWidget(self.chk_header, 0, 4)
        opts.setColumnStretch(5, 1)

        opts.addWidget(QLabel(tr("dialog.data_table_time_col", "Time column:"), self), 1, 0)
        self.combo_time = QComboBox(self)
        opts.addWidget(self.combo_time, 1, 1, 1, 2)

        self.chk_interpolate = QCheckBox(
            tr("dialog.data_table_interp", "Interpolate linearly at fixed dt"), self
        )
        self.chk_interpolate.setToolTip(
            tr(
                "dialog.data_table_interp_tip",
                "Off = step row-by-row over the table; On = interpolate using dt in Project options.",
            )
        )
        opts.addWidget(self.chk_interpolate, 1, 3, 1, 2)
        root.addLayout(opts)

        self.combo_delim.currentIndexChanged.connect(self._reparse_if_file)
        self.combo_decimal.currentIndexChanged.connect(self._reparse_if_file)
        self.chk_header.toggled.connect(self._reparse_if_file)
        self.combo_time.currentIndexChanged.connect(self._update_status)

        # Bảng xem trước
        self.preview = QTableWidget(self)
        self.preview.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.preview.setAlternatingRowColors(True)
        self.preview.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        header = self.preview.horizontalHeader()
        if header is not None:
            header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
            header.setStretchLastSection(True)
        root.addWidget(self.preview, 1)

        self.lbl_hint = QLabel(
            tr(
                "dialog.data_table_hint",
                "Imported columns are exposed automatically as variables in Animation (@v), "
                "Points (P1/P2), Gauges, and Graphs. Non-matching Function blocks in Model "
                "can still compute derived quantities from them.",
            ),
            self,
        )
        self.lbl_hint.setWordWrap(True)
        self.lbl_hint.setObjectName("pointModeDesc")
        root.addWidget(self.lbl_hint)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            Qt.Orientation.Horizontal,
            self,
        )
        from gui.dlg.help_viewer import make_help_button
        self.btn_help = make_help_button(self, topic_id="dialog_data_table")
        buttons.addButton(self.btn_help, QDialogButtonBox.ButtonRole.HelpRole)
        ok_btn = buttons.button(QDialogButtonBox.StandardButton.Ok)
        if ok_btn is not None:
            ok_btn.setDefault(True)
        cancel_btn = buttons.button(QDialogButtonBox.StandardButton.Cancel)
        if cancel_btn is not None:
            cancel_btn.setAutoDefault(False)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)

    def _on_choose_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            tr("dialog.data_table_choose", "Import CSV / TSV / XLSX..."),
            "",
            tr(
                "dialog.data_table_filter",
                "Data tables (*.csv *.tsv *.txt *.xlsx);;CSV / TSV (*.csv *.tsv *.txt);;Excel (*.xlsx);;All files (*.*)",
            ),
        )
        if not path:
            return
        self._load_from_path(path, auto_enable=True)

    def _load_from_path(self, path: str, *, auto_enable: bool = False) -> None:
        delim = str(self.combo_delim.currentData() or "auto")
        dec = str(self.combo_decimal.currentData() or "auto")
        has_hdr = bool(self.chk_header.isChecked())
        try:
            cols, rows, skipped = load_table_file(
                path, delimiter=delim, decimal=dec, has_header=has_hdr
            )
        except Exception as exc:
            QMessageBox.warning(
                self,
                tr("dialog.data_table_title", "Model Data Table (Import)"),
                str(exc),
            )
            return

        self._file_path = path
        self._source_name = os.path.basename(path)
        self._columns = cols
        self._rows = rows
        self._skipped_rows = skipped
        if auto_enable:
            self.chk_enabled.setChecked(True)
        guessed = guess_time_column(cols, self._integrator_var)
        self._populate_time_combo(preferred=guessed)
        self._populate_preview()

    def _reparse_if_file(self) -> None:
        if self._reloading_opts or not self._file_path:
            return
        self._load_from_path(self._file_path, auto_enable=False)

    def _on_clear(self) -> None:
        self._file_path = ""
        self._source_name = ""
        self._columns = []
        self._rows = []
        self._skipped_rows = 0
        self.chk_enabled.setChecked(False)
        self.preview.clear()
        self.preview.setRowCount(0)
        self.preview.setColumnCount(0)
        self._populate_time_combo(preferred="")
        self._update_status()

    def _populate_time_combo(self, preferred: str = "") -> None:
        self.combo_time.blockSignals(True)
        try:
            self.combo_time.clear()
            self.combo_time.addItem(
                tr("dialog.data_table_time_auto", "(Auto index: t0 + i·dt)"), ""
            )
            for col in self._columns:
                self.combo_time.addItem(col, col)
            idx = self.combo_time.findData(preferred) if preferred else 0
            self.combo_time.setCurrentIndex(idx if idx >= 0 else 0)
        finally:
            self.combo_time.blockSignals(False)

    def _populate_preview(self) -> None:
        ncols = len(self._columns)
        shown = min(len(self._rows), _PREVIEW_LIMIT)
        self.preview.setColumnCount(ncols)
        self.preview.setHorizontalHeaderLabels(self._columns)
        self.preview.setRowCount(shown)
        for r_idx in range(shown):
            row = self._rows[r_idx]
            for c_idx in range(ncols):
                item = QTableWidgetItem(format_number(row[c_idx]))
                item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.preview.setItem(r_idx, c_idx, item)
        self.preview.resizeColumnsToContents()
        self._update_status()

    def _update_status(self) -> None:
        has_data = bool(self._columns and self._rows)
        self.btn_clear.setEnabled(has_data)
        self.chk_enabled.setEnabled(has_data)
        if not has_data:
            self.lbl_file.setText(
                tr("dialog.data_table_empty", "No table imported yet.")
            )
            return
        name = self._source_name or tr("dialog.data_table_unnamed", "Imported table")
        msg = tr(
            "dialog.data_table_summary",
            "{name} — {rows} rows, {cols} columns",
            name=name,
            rows=len(self._rows),
            cols=len(self._columns),
        )
        if self._skipped_rows > 0:
            msg += " " + tr(
                "dialog.data_table_skipped",
                "({count} non-numeric rows skipped)",
                count=self._skipped_rows,
            )
        if len(self._rows) > _PREVIEW_LIMIT:
            msg += " " + tr(
                "dialog.data_table_preview_note",
                "(showing first {limit})",
                limit=_PREVIEW_LIMIT,
            )
        self.lbl_file.setText(msg)

    def result_table(self) -> Optional[ModelDataTable]:
        if not self._columns or not self._rows:
            return None
        return ModelDataTable(
            enabled=bool(self.chk_enabled.isChecked()),
            source_name=self._source_name,
            columns=list(self._columns),
            time_column=str(self.combo_time.currentData() or ""),
            rows=[list(r) for r in self._rows],
            interpolate=bool(self.chk_interpolate.isChecked()),
        )
