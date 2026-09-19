"""
Ánh xạ từ ScriptView.java (Tab Script).
Bao gồm Splitter dọc, Tab Script & Extensions, thanh công cụ biên dịch nhanh và Console phía dưới.
Hỗ trợ:
  - Biên dịch kịch bản thời gian thực (PASCLParser) hiển thị lỗi dòng/cột trực quan.
  - Lưu trữ lịch sử các lần biên dịch và mở hộp thoại CodeHistoryLogDialog.
  - Phím tắt F8 kích hoạt biên dịch nhanh.
"""
import os
import time
from typing import List, Dict, Any, Optional

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QSplitter, QTabWidget,
    QPlainTextEdit, QPushButton, QLabel, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QTextCursor

from util.constants import (
    SCRIPT_FONT_FAMILY, SCRIPT_FONT_SIZE,
    CONSOLE_FONT_FAMILY, CONSOLE_FONT_SIZE,
    SCRIPT_SPLITTER_SIZES
)
from util.resource_manager import get_icon, Icons
from pme.script.pascl_parser import PASCLParser
from gui.dlg.code_history_log_dialog import CodeHistoryLogDialog


class ScriptView(QWidget):
    """
    Trình soạn thảo kịch bản PASCL và Bảng điều khiển Console (Ánh xạ từ ScriptView.java).
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.document = None
        self.snapshots: List[Dict[str, Any]] = []
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        splitter = QSplitter(Qt.Orientation.Vertical)
        layout.addWidget(splitter)

        editor_font = QFont(SCRIPT_FONT_FAMILY, SCRIPT_FONT_SIZE)
        console_font = QFont(CONSOLE_FONT_FAMILY, CONSOLE_FONT_SIZE)

        # ========== PHẦN TRÊN: scriptTabPane ==========
        self.script_tab_pane = QTabWidget()

        # --- Tab "Script" ---
        self.text_pane = QPlainTextEdit()
        self.text_pane.setObjectName("ScriptEditor")
        self.text_pane.setFont(editor_font)
        self.text_pane.setPlaceholderText("// Enter PASCL script here...")
        self.script_tab_pane.addTab(self.text_pane, "Script")

        # --- Tab "Extensions" (4 sub-tabs) ---
        self.extensions_tabs = QTabWidget()

        self.txt_setup = QPlainTextEdit()
        self.txt_setup.setObjectName("ScriptEditor")
        self.txt_setup.setFont(editor_font)
        self.txt_setup.setPlaceholderText("// SetupAnimation code...")
        self.extensions_tabs.addTab(self.txt_setup, "SetupAnimation")

        self.txt_update = QPlainTextEdit()
        self.txt_update.setObjectName("ScriptEditor")
        self.txt_update.setFont(editor_font)
        self.txt_update.setPlaceholderText("// UpdateAnimation code...")
        self.extensions_tabs.addTab(self.txt_update, "UpdateAnimation")

        self.txt_tidyup = QPlainTextEdit()
        self.txt_tidyup.setObjectName("ScriptEditor")
        self.txt_tidyup.setFont(editor_font)
        self.txt_tidyup.setPlaceholderText("// TidyupAnimation code...")
        self.extensions_tabs.addTab(self.txt_tidyup, "TidyupAnimation")

        self.txt_subroutines = QPlainTextEdit()
        self.txt_subroutines.setObjectName("ScriptEditor")
        self.txt_subroutines.setFont(editor_font)
        self.txt_subroutines.setPlaceholderText("// Subroutines code...")
        self.extensions_tabs.addTab(self.txt_subroutines, "Subroutines")

        self.script_tab_pane.addTab(self.extensions_tabs, "Extensions")
        splitter.addWidget(self.script_tab_pane)

        # ========== PHẦN DƯỚI: Console Bar + MessageList ==========
        console_container = QWidget()
        console_layout = QVBoxLayout(console_container)
        console_layout.setContentsMargins(0, 0, 0, 0)
        console_layout.setSpacing(0)

        # Thanh nút thao tác Console Bar
        bar_frame = QFrame()
        bar_frame.setStyleSheet("background-color: #f0f2f5; border-top: 1px solid #d0d7de; border-bottom: 1px solid #d0d7de;")
        bar_layout = QHBoxLayout(bar_frame)
        bar_layout.setContentsMargins(8, 4, 8, 4)
        bar_layout.setSpacing(8)

        lbl_console = QLabel("Console Output & Compilation:")
        lbl_console.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        lbl_console.setStyleSheet("color: #24292f;")
        bar_layout.addWidget(lbl_console)

        bar_layout.addStretch()

        # Nút Compile nhanh (F8)
        self.btn_quick_compile = QPushButton("Compile (F8)")
        btn_icon = get_icon(Icons.COMPILE)
        if btn_icon and not btn_icon.isNull():
            self.btn_quick_compile.setIcon(btn_icon)
        self.btn_quick_compile.setToolTip("Biên dịch cú pháp kịch bản hiện tại sang AST [F8]")
        self.btn_quick_compile.setShortcut("F8")
        self.btn_quick_compile.setStyleSheet("""
            QPushButton {
                background-color: #2ea44f;
                color: white;
                font-weight: bold;
                padding: 3px 10px;
                border-radius: 3px;
                border: 1px solid #2c974b;
            }
            QPushButton:hover {
                background-color: #2c974b;
            }
        """)
        self.btn_quick_compile.clicked.connect(self.compile_script)
        bar_layout.addWidget(self.btn_quick_compile)

        # Nút Lịch sử phiên bản (Code History Log)
        self.btn_history = QPushButton("History & Log...")
        log_icon = get_icon(Icons.EVENT_LOG)
        if log_icon and not log_icon.isNull():
            self.btn_history.setIcon(log_icon)
        self.btn_history.setToolTip("Xem lại lịch sử các lần biên dịch, so sánh Diff và khôi phục mã nguồn")
        self.btn_history.setStyleSheet("padding: 3px 10px; border: 1px solid #d0d7de; border-radius: 3px; background-color: #ffffff;")
        self.btn_history.clicked.connect(self.open_history_dialog)
        bar_layout.addWidget(self.btn_history)

        # Nút Xóa Console
        self.btn_clear_console = QPushButton("Clear")
        self.btn_clear_console.setToolTip("Xóa trắng bảng thông báo")
        self.btn_clear_console.setStyleSheet("padding: 3px 8px; border: 1px solid #d0d7de; border-radius: 3px; background-color: #ffffff;")
        self.btn_clear_console.clicked.connect(self.clear_console)
        bar_layout.addWidget(self.btn_clear_console)

        console_layout.addWidget(bar_frame)

        # Khung văn bản Console (MessageList)
        self.msg_list = QPlainTextEdit()
        self.msg_list.setObjectName("ConsoleOutput")
        self.msg_list.setReadOnly(True)
        self.msg_list.setFont(console_font)
        self.msg_list.setPlaceholderText("Console Output / Compilation Messages...")
        self.msg_list.setStyleSheet("border: none; background-color: #ffffff; padding: 4px;")
        console_layout.addWidget(self.msg_list)

        splitter.addWidget(console_container)
        splitter.setSizes(SCRIPT_SPLITTER_SIZES)

    def set_document(self, doc):
        """Nạp nội dung kịch bản PASCL và các tab mở rộng Extensions từ Document."""
        self.document = doc
        if not doc:
            self.text_pane.setPlainText("")
            self.txt_setup.setPlainText("")
            self.txt_update.setPlainText("")
            self.txt_tidyup.setPlainText("")
            self.txt_subroutines.setPlainText("")
            return

        code = doc.script_content or ""
        self.text_pane.setPlainText(code)

        if hasattr(doc, "settings") and doc.settings:
            self.txt_setup.setPlainText(doc.settings.setup_script or "")
            self.txt_update.setPlainText(doc.settings.update_script or "")
            self.txt_tidyup.setPlainText(doc.settings.tidyup_script or "")
            self.txt_subroutines.setPlainText(doc.settings.subs_script or "")

        # Lưu lại mốc nạp ban đầu nếu danh sách snapshot rỗng
        if code.strip() and not self.snapshots:
            self.snapshots.append({
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "label": "Initial Project Script",
                "code": code,
                "success": True,
                "error_count": 0
            })

    def compile_script(self) -> bool:
        """
        Biên dịch kịch bản PASCL sang Cây cú pháp trừu tượng AST (Ánh xạ từ PASCLParser.java).
        Xuất thông báo thành công hoặc danh sách lỗi dòng/cột trực quan ra Console.
        """
        code = self.text_pane.toPlainText()
        ts = time.strftime("%Y-%m-%d %H:%M:%S")

        base_path = ""
        if self.document and hasattr(self.document, "file_path") and self.document.file_path:
            base_path = os.path.dirname(self.document.file_path)

        parser = PASCLParser.from_source(code, base_path=base_path)
        prog = parser.parse()

        # Cuộn con trỏ console xuống cuối
        self.msg_list.moveCursor(QTextCursor.MoveOperation.End)

        if parser.errors:
            err_count = len(parser.errors)
            msg = f"[{ts}] COMPILATION FAILED: {err_count} syntax error(s) found:\n"
            for err in parser.errors:
                msg += f"  • {err}\n"
            self.msg_list.appendPlainText(msg)

            # Lưu snapshot thất bại
            self.snapshots.append({
                "timestamp": ts,
                "label": f"Compilation Failed ({err_count} errors)",
                "code": code,
                "success": False,
                "error_count": err_count
            })
            return False

        # Thành công
        stmt_count = len(prog.statements)
        msg = f"[{ts}] COMPILATION SUCCESSFUL: {stmt_count} top-level AST statement(s) generated. (0 errors, {len(parser.warnings)} warnings)\n"
        if parser.warnings:
            for warn in parser.warnings:
                msg += f"  (Warning) {warn}\n"
        self.msg_list.appendPlainText(msg)

        # Cập nhật mã nguồn ngược lại đối tượng Document
        if self.document:
            self.document.script_content = code

        # Lưu snapshot thành công
        self.snapshots.append({
            "timestamp": ts,
            "label": f"Compiled OK ({stmt_count} statements)",
            "code": code,
            "success": True,
            "error_count": 0
        })
        return True

    def open_history_dialog(self):
        """Mở hộp thoại lịch sử phiên bản mã nguồn & so sánh Diff."""
        current_code = self.text_pane.toPlainText()
        dlg = CodeHistoryLogDialog(
            snapshots=self.snapshots,
            current_code=current_code,
            parent=self,
            on_restore=self._restore_code_from_snapshot
        )
        dlg.exec()

    def _restore_code_from_snapshot(self, restored_code: str):
        """Khôi phục mã nguồn từ snapshot vào cửa sổ soạn thảo."""
        self.text_pane.setPlainText(restored_code)
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        self.msg_list.appendPlainText(f"[{ts}] Restored script source code from snapshot history.\n")
        if self.document:
            self.document.script_content = restored_code

    def clear_console(self):
        """Xóa trắng nội dung Console."""
        self.msg_list.clear()
