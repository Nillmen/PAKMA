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
    QFileDialog, QMessageBox, QWidget, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor

from util.resource_manager import get_icon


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

        self.setWindowTitle("Script Version History & Compilation Log")
        self.resize(920, 600)
        self.setMinimumSize(750, 480)

        self._init_ui()
        self._populate_snapshots()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        # 1. HEADER
        header_frame = QFrame()
        header_frame.setStyleSheet("background-color: #f6f8fa; border-radius: 6px; padding: 6px;")
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(10, 8, 10, 8)

        icon_lbl = QLabel()
        hist_icon = get_icon("menu_compile.png") or get_icon("application.gif")
        if hist_icon and not hist_icon.isNull():
            icon_lbl.setPixmap(hist_icon.pixmap(32, 32))
        header_layout.addWidget(icon_lbl)

        title_vbox = QVBoxLayout()
        title_vbox.setSpacing(2)
        lbl_title = QLabel("Lịch sử Phiên bản & Nhật ký Biên dịch PASCL")
        lbl_title.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        lbl_subtitle = QLabel("So sánh thay đổi (Diff) giữa các phiên bản đã biên dịch và khôi phục mã nguồn khi cần.")
        lbl_subtitle.setStyleSheet("color: #57606a; font-size: 11px;")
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

        lbl_timeline = QLabel("Các mốc thời gian (Snapshots):")
        lbl_timeline.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
        left_layout.addWidget(lbl_timeline)

        self.list_snapshots = QListWidget()
        self.list_snapshots.setStyleSheet("""
            QListWidget {
                border: 1px solid #d0d7de;
                border-radius: 4px;
                background-color: #ffffff;
                font-family: 'Segoe UI';
                font-size: 11px;
            }
            QListWidget::item {
                padding: 6px 8px;
                border-bottom: 1px solid #f0f2f5;
            }
            QListWidget::item:selected {
                background-color: #e8f0fe;
                color: #1a73e8;
                font-weight: bold;
            }
        """)
        self.list_snapshots.currentRowChanged.connect(self._on_snapshot_selected)
        left_layout.addWidget(self.list_snapshots)

        splitter.addWidget(left_widget)

        # --- Cột phải: Diff & Code Viewer ---
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(6)

        right_header = QHBoxLayout()
        self.lbl_view_title = QLabel("So sánh với mã nguồn hiện tại trong Editor (Diff):")
        self.lbl_view_title.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
        right_header.addWidget(self.lbl_view_title)
        right_header.addStretch()

        self.btn_toggle_raw = QPushButton("Xem Mã thuần (Raw)")
        self.btn_toggle_raw.setCheckable(True)
        self.btn_toggle_raw.setStyleSheet("padding: 3px 8px; font-size: 11px;")
        self.btn_toggle_raw.toggled.connect(self._on_toggle_raw)
        right_header.addWidget(self.btn_toggle_raw)
        right_layout.addLayout(right_header)

        self.text_diff = QTextEdit()
        self.text_diff.setReadOnly(True)
        self.text_diff.setFont(QFont("Consolas", 10))
        self.text_diff.setStyleSheet("""
            QTextEdit {
                border: 1px solid #d0d7de;
                border-radius: 4px;
                background-color: #fdfdfd;
                line-height: 1.4;
            }
        """)
        right_layout.addWidget(self.text_diff)

        splitter.addWidget(right_widget)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)

        main_layout.addWidget(splitter, 1)

        # 3. ACTION BUTTONS
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.btn_restore = QPushButton("Khôi phục bản này vào Editor")
        self.btn_restore.setStyleSheet("""
            QPushButton {
                background-color: #2ea44f;
                color: white;
                font-weight: bold;
                padding: 6px 14px;
                border-radius: 4px;
                border: 1px solid #2c974b;
            }
            QPushButton:hover {
                background-color: #2c974b;
            }
            QPushButton:disabled {
                background-color: #94d3a2;
            }
        """)
        self.btn_restore.clicked.connect(self._restore_selected_snapshot)
        btn_layout.addWidget(self.btn_restore)

        self.btn_export = QPushButton("Xuất Nhật ký (.txt)...")
        self.btn_export.setStyleSheet("padding: 6px 12px; border: 1px solid #d0d7de; border-radius: 4px;")
        self.btn_export.clicked.connect(self._export_log_file)
        btn_layout.addWidget(self.btn_export)

        btn_layout.addStretch()

        self.btn_close = QPushButton("Đóng")
        self.btn_close.setStyleSheet("padding: 6px 16px; border: 1px solid #d0d7de; border-radius: 4px;")
        self.btn_close.clicked.connect(self.accept)
        btn_layout.addWidget(self.btn_close)

        main_layout.addLayout(btn_layout)

    def _populate_snapshots(self):
        self.list_snapshots.clear()
        if not self.snapshots:
            item = QListWidgetItem("(Chưa có phiên bản nào được lưu)")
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
                item.setForeground(QColor("#cb2431"))
            else:
                item.setForeground(QColor("#24292f"))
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
            self.btn_toggle_raw.setText("Xem So sánh (Diff)")
            self.lbl_view_title.setText("Nội dung mã nguồn của Snapshot được chọn:")
            self._display_raw_code(code)
        else:
            self.btn_toggle_raw.setText("Xem Mã thuần (Raw)")
            self.lbl_view_title.setText("So sánh với mã nguồn hiện tại trong Editor (Diff):")
            self._display_diff(code, self.current_code)

    def _display_raw_code(self, code: str):
        self.text_diff.setPlainText(code)

    def _display_diff(self, old_code: str, new_code: str):
        old_lines = old_code.splitlines()
        new_lines = new_code.splitlines()

        diff = list(difflib.unified_diff(
            old_lines, new_lines,
            fromfile="Selected Snapshot",
            tofile="Current Editor Code",
            lineterm=""
        ))

        if not diff:
            self.text_diff.setHtml("<p style='color: #2da44e; font-size: 12px;'><b>Hoàn toàn trùng khớp:</b> Mã nguồn trong snapshot này giống hệt với mã nguồn hiện tại trong Editor.</p>")
            return

        html_lines = []
        html_lines.append("<pre style='font-family: Consolas, monospace; font-size: 11px; margin: 0;'>")
        for line in diff:
            escaped = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            if line.startswith("+++") or line.startswith("---"):
                html_lines.append(f"<span style='color: #57606a; font-weight: bold;'>{escaped}</span>")
            elif line.startswith("@@"):
                html_lines.append(f"<span style='color: #8250df; background-color: #fbefff;'>{escaped}</span>")
            elif line.startswith("+"):
                # Dòng được thêm mới ở editor hiện tại so với snapshot
                html_lines.append(f"<span style='background-color: #dafbe1; color: #116329; display: block;'>{escaped}</span>")
            elif line.startswith("-"):
                # Dòng có trong snapshot nhưng bị xóa/thay đổi ở editor hiện tại
                html_lines.append(f"<span style='background-color: #ffebe9; color: #cf222e; display: block;'>{escaped}</span>")
            else:
                html_lines.append(f"<span style='color: #24292f;'>{escaped}</span>")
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
            "Xác nhận Khôi phục Mã nguồn",
            f"Bạn có chắc chắn muốn nạp lại mã nguồn từ phiên bản [{ts}] vào cửa sổ soạn thảo ScriptView?\n"
            "Mọi chỉnh sửa chưa lưu hiện tại sẽ được thay thế bằng bản này.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            if self.on_restore:
                self.on_restore(code)
            self.accept()

    def _export_log_file(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Xuất Lịch sử Kịch bản ra tệp văn bản",
            f"script_history_log_{int(time.time())}.txt",
            "Text Files (*.txt);;All Files (*.*)"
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

            QMessageBox.information(self, "Xuất thành công", f"Đã lưu nhật ký thành công vào:\n{file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi xuất tệp", f"Không thể ghi tệp:\n{e}")
