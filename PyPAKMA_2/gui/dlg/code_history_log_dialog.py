"""
Cửa sổ Quản lý Lịch sử Phiên bản Kịch bản & Nhật ký Biên dịch (CodeHistoryLogDialog).
Hỗ trợ:
  - Lưu trữ tự động các mốc lịch sử mã nguồn mỗi khi người dùng biên dịch hoặc nạp tệp.
  - Cột mốc thời gian (Timeline) thể hiện trạng thái biên dịch thành công hay có lỗi.
  - Trình hiển thị sai khác (Diff Viewer) dòng màu xanh (thêm mới) / màu đỏ (xóa/khác).
  - Nút khôi phục (Restore Snapshot) đưa mã nguồn lịch sử về cửa sổ soạn thảo kịch bản.
  - Nút xuất nhật ký (Export Log) lưu ra tệp văn bản .txt.
"""
import difflib
import time
from typing import List, Dict, Any, Optional, Callable
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QSplitter,
    QLabel, QListWidget, QListWidgetItem, QTextEdit, QPushButton,
    QMessageBox, QWidget, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor

from gui.util import file_dialog
from util.constants import (
    Icons, Colors, Fonts, DiffColors,
    COLOR_HISTORY_ERR, COLOR_HISTORY_NORMAL,
)
from util.resource_manager import get_icon
from util.i18n import tr


class CodeHistoryLogDialog(QDialog):
    """
    Hộp thoại theo dõi lịch sử phiên bản mã nguồn và so sánh Diff.
    """
    def __init__(self, snapshots: List[Dict[str, Any]], current_code: str,
                 parent=None, on_restore: Optional[Callable[[str], None]] = None):
        super().__init__(parent)
        self.snapshots = snapshots or []
        self.current_code = current_code or ""
        self.on_restore = on_restore

        self.setWindowTitle(tr('history.window_title', "Script Version History & Compilation Log"))
        self.resize(920, 600)
        self.setMinimumSize(750, 480)

        # Nạp stylesheet từ resources/style/dialog.qss nếu app chưa nạp
        from PyQt6.QtWidgets import QApplication
        from util.resource_manager import load_stylesheet
        from util.constants import FILE_DIALOG_QSS
        app = QApplication.instance()
        if app and not app.styleSheet():
            dlg_css = load_stylesheet(FILE_DIALOG_QSS)
            if dlg_css:
                self.setStyleSheet(dlg_css)

        self._init_ui()
        self._populate_snapshots()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        # 1. HEADER (Style quản lý tập trung qua resources/style/dialog.qss)
        header_frame = QFrame()
        header_frame.setObjectName("HistoryHeaderFrame")
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(10, 8, 10, 8)

        icon_lbl = QLabel()
        hist_icon = get_icon(Icons.COMPILE)
        if hist_icon and not hist_icon.isNull():
            icon_lbl.setPixmap(hist_icon.pixmap(32, 32))
        header_layout.addWidget(icon_lbl)

        title_vbox = QVBoxLayout()
        title_vbox.setSpacing(2)
        lbl_title = QLabel(tr('history.heading', "PASCL Version History & Compilation Log"))
        lbl_title.setFont(QFont(Fonts.UI_FAMILY, Fonts.TITLE_SIZE, QFont.Weight.Bold))
        lbl_subtitle = QLabel(tr('history.subtitle', "Compare changes (Diff) between compiled versions and restore source code when needed."))
        lbl_subtitle.setObjectName("HistorySubtitle")
        title_vbox.addWidget(lbl_title)
        title_vbox.addWidget(lbl_subtitle)
        header_layout.addLayout(title_vbox)
        header_layout.addStretch()

        main_layout.addWidget(header_frame)

        # 2. MAIN SPLITTER (Timeline List & Diff Viewer)
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # --- Cột trái: Timeline Danh sách Snapshot ---
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(6)

        lbl_timeline = QLabel(tr('history.timeline_label', "Snapshots:"))
        lbl_timeline.setFont(QFont(Fonts.UI_FAMILY, Fonts.DEFAULT_UI_SIZE, QFont.Weight.DemiBold))
        left_layout.addWidget(lbl_timeline)

        self.list_snapshots = QListWidget()
        self.list_snapshots.setObjectName("HistoryTimelineList")
        self.list_snapshots.currentRowChanged.connect(self._on_snapshot_selected)
        left_layout.addWidget(self.list_snapshots)

        splitter.addWidget(left_widget)

        # --- Cột phải: Diff & Code Viewer ---
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(6)

        right_header = QHBoxLayout()
        self.lbl_view_title = QLabel(tr('history.diff_vs_editor', "Diff against current Editor code:"))
        self.lbl_view_title.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
        right_header.addWidget(self.lbl_view_title)
        right_header.addStretch()

        self.btn_toggle_raw = QPushButton(tr('history.btn_raw', "View Raw Code"))
        self.btn_toggle_raw.setObjectName("ToggleRawButton")
        self.btn_toggle_raw.setAutoDefault(False)
        self.btn_toggle_raw.setCheckable(True)
        self.btn_toggle_raw.toggled.connect(self._on_toggle_raw)
        right_header.addWidget(self.btn_toggle_raw)
        right_layout.addLayout(right_header)

        self.text_diff = QTextEdit()
        self.text_diff.setObjectName("HistoryDiffViewer")
        self.text_diff.setReadOnly(True)
        self.text_diff.setFont(QFont("Consolas", 10))
        right_layout.addWidget(self.text_diff)

        splitter.addWidget(right_widget)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)

        main_layout.addWidget(splitter, 1)

        # 3. ACTION BUTTONS
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.btn_restore = QPushButton(tr('history.btn_restore', "Restore this version into Editor"))
        self.btn_restore.setObjectName("HistoryRestoreButton")
        self.btn_restore.setAutoDefault(False)
        self.btn_restore.clicked.connect(self._restore_selected_snapshot)
        btn_layout.addWidget(self.btn_restore)

        self.btn_export = QPushButton(tr('history.btn_export', "Export Log (.txt)..."))
        self.btn_export.setObjectName("HistoryExportButton")
        self.btn_export.setAutoDefault(False)
        self.btn_export.clicked.connect(self._export_log_file)
        btn_layout.addWidget(self.btn_export)

        btn_layout.addStretch()

        self.btn_close = QPushButton(tr('history.btn_close', "Close"))
        self.btn_close.setObjectName("HistoryCloseButton")
        self.btn_close.setDefault(True)
        self.btn_close.clicked.connect(self.accept)
        btn_layout.addWidget(self.btn_close)

        main_layout.addLayout(btn_layout)

    def _populate_snapshots(self):
        self.list_snapshots.clear()
        if not self.snapshots:
            item = QListWidgetItem(tr('history.no_snapshots', "(No versions have been saved yet)"))
            item.setFlags(Qt.ItemFlag.NoItemFlags)
            self.list_snapshots.addItem(item)
            self.btn_restore.setEnabled(False)
            return

        for idx, s in enumerate(self.snapshots):
            ts = s.get("timestamp", "N/A")
            label = s.get("label", f"Version {idx+1}")
            success = s.get("success", True)
            err_count = s.get("error_count", 0)

            status_icon = "✔ " if success else f"✖ ({err_count} errs) "
            item_text = f"{status_icon}[{ts}] {label}"
            item = QListWidgetItem(item_text)
            if not success:
                item.setForeground(QColor(COLOR_HISTORY_ERR))
            else:
                item.setForeground(QColor(COLOR_HISTORY_NORMAL))
            self.list_snapshots.addItem(item)

        # Chọn snapshot gần nhất (cuối cùng)
        self.list_snapshots.setCurrentRow(len(self.snapshots) - 1)

    def _on_snapshot_selected(self, row: int):
        if row < 0 or row >= len(self.snapshots):
            self.text_diff.clear()
            self.btn_restore.setEnabled(False)
            return

        self.btn_restore.setEnabled(True)
        snapshot = self.snapshots[row]
        code = snapshot.get("code", "")

        if self.btn_toggle_raw.isChecked():
            self._display_raw_code(code)
        else:
            self._display_diff(code, self.current_code)

    def _on_toggle_raw(self, is_raw: bool):
        row = self.list_snapshots.currentRow()
        if row < 0 or row >= len(self.snapshots):
            return
        code = self.snapshots[row].get("code", "")
        if is_raw:
            self.btn_toggle_raw.setText(tr('history.btn_diff', "View Diff"))
            self.lbl_view_title.setText(tr('history.raw_view_label', "Source code of the selected snapshot:"))
            self._display_raw_code(code)
        else:
            self.btn_toggle_raw.setText(tr('history.btn_raw', "View Raw Code"))
            self.lbl_view_title.setText(tr('history.diff_vs_editor', "Diff against current Editor code:"))
            self._display_diff(code, self.current_code)

    def _display_raw_code(self, code: str):
        self.text_diff.setPlainText(code)

    def _display_diff(self, old_code: str, new_code: str):
        old_lines = old_code.splitlines()
        new_lines = new_code.splitlines()

        use_wait = (len(old_lines) + len(new_lines)) >= 200
        if use_wait:
            from util.task_progress import wait_cursor
            with wait_cursor():
                self._render_diff(old_lines, new_lines)
        else:
            self._render_diff(old_lines, new_lines)

    def _render_diff(self, old_lines: list[str], new_lines: list[str]):
        diff = list(difflib.unified_diff(
            old_lines, new_lines,
            fromfile="Selected Snapshot",
            tofile="Current Editor Code",
            lineterm=""
        ))

        if not diff:
            self.text_diff.setHtml(
                "<p style='color: #2da44e; font-size: 12px;'><b>"
                + tr('history.identical_bold', "Fully identical:")
                + "</b> "
                + tr('history.identical_msg', "The source code in this snapshot is identical to the current Editor code.")
                + "</p>"
            )
            return

        html_lines = []
        html_lines.append("<pre style='font-family: Consolas, monospace; font-size: 11px; margin: 0;'>")
        for line in diff:
            escaped = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            if line.startswith("+++") or line.startswith("---"):
                html_lines.append(f"<span style='color: {Colors.TEXT_MUTED}; font-weight: bold;'>{escaped}</span>")
            elif line.startswith("@@"):
                html_lines.append(f"<span style='color: {DiffColors.HUNK_TEXT}; background-color: #fbefff;'>{escaped}</span>")
            elif line.startswith("+"):
                # Dòng được thêm mới ở editor hiện tại so với snapshot
                html_lines.append(f"<span style='background-color: {DiffColors.ADD_BG}; color: {DiffColors.ADD_TEXT}; display: block;'>{escaped}</span>")
            elif line.startswith("-"):
                # Dòng có trong snapshot nhưng bị xóa/thay đổi ở editor hiện tại
                html_lines.append(f"<span style='background-color: {DiffColors.DEL_BG}; color: {DiffColors.DEL_TEXT}; display: block;'>{escaped}</span>")
            else:
                html_lines.append(f"<span style='color: {DiffColors.NORMAL_TEXT};'>{escaped}</span>")
        html_lines.append("</pre>")
        self.text_diff.setHtml("\n".join(html_lines))

    def _restore_selected_snapshot(self):
        row = self.list_snapshots.currentRow()
        if row < 0 or row >= len(self.snapshots):
            return

        snapshot = self.snapshots[row]
        code = snapshot.get("code", "")
        ts = snapshot.get("timestamp", "")

        reply = QMessageBox.question(
            self,
            tr('history.restore_confirm_title', "Confirm Source Restore"),
            tr('history.restore_confirm_msg',
               "Are you sure you want to load the source code from version [{ts}] into the ScriptView editor?\nAll current unsaved edits will be replaced by this version.",
               ts=ts),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            if self.on_restore:
                self.on_restore(code)
            self.accept()

    def _export_log_file(self):
        file_path, _ = file_dialog.get_save_file_name(
            self,
            tr('history.export_title', "Export Script History to a text file"),
            "Text Files (*.txt);;All Files (*.*)",
            hint=f"script_history_log_{int(time.time())}.txt"
        )
        if not file_path:
            return

        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("=" * 70 + "\n")
                f.write("PyPAKMA PASCL Script History & Compilation Log\n")
                f.write(f"Exported at: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total Snapshots: {len(self.snapshots)}\n")
                f.write("=" * 70 + "\n\n")

                for idx, s in enumerate(self.snapshots):
                    f.write(f"--- [Snapshot #{idx+1}] {s.get('timestamp')} - {s.get('label')} ---\n")
                    f.write(f"Status: {'SUCCESS' if s.get('success', True) else 'FAILED'}\n")
                    f.write("Source Code:\n")
                    f.write(s.get("code", "") + "\n")
                    f.write("-" * 70 + "\n\n")

            QMessageBox.information(self, tr('history.export_done_title', "Export successful"), tr('history.export_done_msg', "Log successfully saved to:\n{path}", path=file_path))
        except Exception as e:
            QMessageBox.critical(self, tr('history.export_error_title', "Export error"), tr('history.export_error_msg', "Could not write the file:\n{err}", err=e))
