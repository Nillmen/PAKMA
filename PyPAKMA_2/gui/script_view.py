"""
Ánh xạ từ ScriptView.java (Tab Script).
Bao gồm Splitter dọc, Tab Script & Extensions, thanh công cụ biên dịch nhanh và Console phía dưới.
Hỗ trợ:
  - Biên dịch kịch bản thời gian thực (PASCLParser) hiển thị lỗi dòng/cột trực quan.
  - Lưu trữ lịch sử các lần biên dịch và mở hộp thoại CodeHistoryLogDialog.
  - Phím tắt F8 kích hoạt biên dịch nhanh.
  - Cot so dong ben trai trinh so + bam dp vao dong loi de nhay toi dong do
    (ap LineNumberList va msgSelectionAction trong ScriptView.java).
  - Output print/println cua kich ban khi chay duoc MainView day ve
    append_console_line() (ap runtimePrintEvent cua JPAKMA).
"""
import os
import re
import time
from typing import List, Dict, Any, Optional

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QSplitter, QTabWidget,
    QPlainTextEdit, QPushButton, QLabel, QFrame
)
from PyQt6.QtCore import Qt, QEvent
from PyQt6.QtGui import QFont, QTextCursor

from util.constants import (
    SCRIPT_FONT_FAMILY, SCRIPT_FONT_SIZE,
    CONSOLE_FONT_FAMILY, CONSOLE_FONT_SIZE,
    SCRIPT_SPLITTER_SIZES
)
from util.resource_manager import get_icon, Icons
from util.i18n import tr, I18nManager
from pme.script.pascl_parser import PASCLParser
from gui.dlg.code_history_log_dialog import CodeHistoryLogDialog
from gui.input.line_numbered_edit import LineNumberedPlainTextEdit

# Nhat so dong/cot trong thong bao loi cua PASCLParser, dang "Line 7, col 3: ...".
# Hoa thuong khong phan biet.
_ERROR_POS_RE = re.compile(r"Line\s+(\d+)(?:,?\s*col\s+(\d+))?", re.IGNORECASE)


class ScriptView(QWidget):
    """
    Trình soạn thảo kịch bản PASCL và Bảng điều khiển Console (Ánh xạ từ ScriptView.java).
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.document = None
        self.snapshots: List[Dict[str, Any]] = []
        self.init_ui()
        # Dang ky hot-switch: nhan tab / nut / placeholder cua ScriptView doi theo ngon ngu.
        I18nManager.get_instance().register_retranslate_target(self)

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
        # Co cot so dong (ap LineNumberList cua ScriptView.java).
        self.text_pane = LineNumberedPlainTextEdit()
        self.text_pane.setObjectName("ScriptEditor")
        self.text_pane.setFont(editor_font)
        self.text_pane.setPlaceholderText(tr("ui.ph_script", "// Enter PASCL script here..."))
        self.script_tab_pane.addTab(self.text_pane, tr("ui.script_inner", "Script"))

        # --- Tab "Extensions" (4 sub-tabs) ---
        self.extensions_tabs = QTabWidget()

        self.txt_setup = QPlainTextEdit()
        self.txt_setup.setObjectName("ScriptEditor")
        self.txt_setup.setFont(editor_font)
        self.txt_setup.setPlaceholderText(tr("ui.ph_setup", "// SetupAnimation code..."))
        self.extensions_tabs.addTab(self.txt_setup, tr("ui.ext_setup", "SetupAnimation"))

        self.txt_update = QPlainTextEdit()
        self.txt_update.setObjectName("ScriptEditor")
        self.txt_update.setFont(editor_font)
        self.txt_update.setPlaceholderText(tr("ui.ph_update", "// UpdateAnimation code..."))
        self.extensions_tabs.addTab(self.txt_update, tr("ui.ext_update", "UpdateAnimation"))

        self.txt_tidyup = QPlainTextEdit()
        self.txt_tidyup.setObjectName("ScriptEditor")
        self.txt_tidyup.setFont(editor_font)
        self.txt_tidyup.setPlaceholderText(tr("ui.ph_tidyup", "// TidyupAnimation code..."))
        self.extensions_tabs.addTab(self.txt_tidyup, tr("ui.ext_tidyup", "TidyupAnimation"))

        self.txt_subroutines = QPlainTextEdit()
        self.txt_subroutines.setObjectName("ScriptEditor")
        self.txt_subroutines.setFont(editor_font)
        self.txt_subroutines.setPlaceholderText(tr("ui.ph_subs", "// Subroutines code..."))
        self.extensions_tabs.addTab(self.txt_subroutines, tr("ui.ext_subs", "Subroutines"))

        self.script_tab_pane.addTab(self.extensions_tabs, tr("ui.extensions", "Extensions"))
        splitter.addWidget(self.script_tab_pane)

        # ========== PHẦN DƯỚI: Console Bar + MessageList ==========
        console_container = QWidget()
        console_layout = QVBoxLayout(console_container)
        console_layout.setContentsMargins(0, 0, 0, 0)
        console_layout.setSpacing(0)

        # Thanh nút thao tác Console Bar (Style quản lý tập trung qua resources/style/main.qss)
        from util.constants import Colors
        bar_frame = QFrame()
        bar_frame.setObjectName("ConsoleBar")
        bar_layout = QHBoxLayout(bar_frame)
        bar_layout.setContentsMargins(8, 4, 8, 4)
        bar_layout.setSpacing(8)

        lbl_console = QLabel(tr("ui.console_label", "Console Output & Compilation:"))
        lbl_console.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        lbl_console.setObjectName("ConsoleLabel")
        self.lbl_console = lbl_console
        bar_layout.addWidget(lbl_console)

        bar_layout.addStretch()

        # Nút Compile nhanh (F8)
        self.btn_quick_compile = QPushButton(tr("ui.btn_quick_compile", "Compile (F8)"))
        self.btn_quick_compile.setObjectName("CompileButton")
        btn_icon = get_icon(Icons.COMPILE)
        if btn_icon and not btn_icon.isNull():
            self.btn_quick_compile.setIcon(btn_icon)
        self.btn_quick_compile.setToolTip(tr("ui.btn_quick_compile_tip", "Compile current PASCL script to AST [F8]"))
        self.btn_quick_compile.setShortcut("F8")
        self.btn_quick_compile.clicked.connect(self.compile_script)
        bar_layout.addWidget(self.btn_quick_compile)

        # Nút Lịch sử phiên bản (Code History Log)
        self.btn_history = QPushButton(tr("ui.btn_history", "History & Log..."))
        self.btn_history.setObjectName("HistoryButton")
        log_icon = get_icon(Icons.EVENT_LOG)
        if log_icon and not log_icon.isNull():
            self.btn_history.setIcon(log_icon)
        self.btn_history.setToolTip(tr("ui.btn_history_tip", "Review compilation history, compare Diff and restore source code"))
        self.btn_history.clicked.connect(self.open_history_dialog)
        bar_layout.addWidget(self.btn_history)

        # Nút Xóa Console
        self.btn_clear_console = QPushButton(tr("ui.btn_clear_console", "Clear"))
        self.btn_clear_console.setObjectName("ClearConsoleButton")
        self.btn_clear_console.setToolTip(tr("ui.btn_clear_console_tip", "Clear the message console"))
        self.btn_clear_console.clicked.connect(self.clear_console)
        bar_layout.addWidget(self.btn_clear_console)

        console_layout.addWidget(bar_frame)

        # Khung văn bản Console (MessageList)
        self.msg_list = QPlainTextEdit()
        self.msg_list.setObjectName("ConsoleOutput")
        self.msg_list.setReadOnly(True)
        self.msg_list.setFont(console_font)
        self.msg_list.setPlaceholderText(tr("ui.ph_console", "Console Output / Compilation Messages..."))
        # Bam dp mot dong loi co "Line N" -> nhay toi dong do trong trinh so
        # (ap chon dong trong msgList cua ScriptView.java).
        self.msg_list.viewport().installEventFilter(self)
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

    def _create_script_from_model(self):
        """
        Ánh xạ từ CompileAction.createScript() trong ScriptView.java (dòng 452-462).
        Nếu auto_script bật, tự động sinh kịch bản PASCL từ ModelTopology
        và cập nhật vào trình soạn thảo trước khi biên dịch.
        """
        if not self.document:
            return

        from util.constants import ATTR_AUTO_SCRIPT
        settings = getattr(self.document, "settings", None)
        auto_script = True
        if settings:
            auto_script = settings.get_bool(ATTR_AUTO_SCRIPT, True) if hasattr(settings, "get_bool") else True

        if not auto_script:
            return

        main_win = self.window()
        if main_win and hasattr(main_win, "sync_document_from_views"):
            main_win.sync_document_from_views()

        # Kiểm tra có PM Widget nào trong model không
        has_pm_widgets = (
            hasattr(self.document, "model")
            and self.document.model
            and bool(getattr(self.document.model, "widgets", None))
        )
        if not has_pm_widgets:
            return

        try:
            from pme.pms_script_generator import PMScriptGenerator
            gen = PMScriptGenerator(self.document)
            script = gen.generate_script()
            if script and script.strip():
                self.document.script_content = script
                self.text_pane.setPlainText(script)
        except Exception as e:
            ts = time.strftime("%Y-%m-%d %H:%M:%S")
            self.msg_list.appendPlainText(f"[{ts}] [AutoGen] Error generating script from model: {e}\n")

    def compile_script(self) -> bool:
        """
        Biên dịch kịch bản PASCL sang Cây cú pháp trừu tượng AST (Ánh xạ từ PASCLParser.java).
        Tự động gọi createScript trước khi biên dịch (Ánh xạ từ CompileAction.java dòng 448).
        Xuất thông báo thành công hoặc danh sách lỗi dòng/cột trực quan ra Console.
        """
        # Tự động sinh script từ model topology trước khi biên dịch (giống Java CompileAction)
        self._create_script_from_model()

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
            # Hieu them mot dong dan nhan: JPAKMA cho click vao loi de nhay
            # toi dong loi; o day la bam dp vao Console.
            msg += "  " + tr("ui.console_jump_hint",
                             "(Double-click an error line above to jump to it in the editor)") + "\n"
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

    def append_console_line(self, text: str):
        """Them mot dong output cua kich ban (print/println) vao Console.

        Duoc MainView goi tiep tu signal PMEEngine.script_output, ap dung
        runtimePrintEvent -> ConsoleMsg trong msgList cua ScriptView.java."""
        self.msg_list.appendPlainText(text)

    # ------------------------------------------------- click loi -> nhay dong

    def eventFilter(self, watched, event):
        """Bat chuot dp tren Console de cho nhay toi dong loi trong trinh so."""
        if (watched is self.msg_list.viewport()
                and event.type() == QEvent.Type.MouseButtonDblClick):
            self._jump_to_error_at(event.position().toPoint())
            # Khong an event: cho Qt giu hanh vi chon tu/ban dp binh thuong.
        return super().eventFilter(watched, event)

    def _jump_to_error_at(self, pos):
        """Doc dong Console duoi con tro chuot roi nhay toi dong loi (tach
        buoc doc ra _jump_to_console_line de test goi duoc khong can toa do)."""
        cursor = self.msg_list.cursorForPosition(pos)
        self._jump_to_console_line(cursor.block().text())

    def _jump_to_console_line(self, console_text: str):
        """Tim "line N, col M" trong mot dong Console va nhay toi do."""
        match = _ERROR_POS_RE.search(console_text)
        if match:
            self.jump_to_line(int(match.group(1)), int(match.group(2) or 1))

    def jump_to_line(self, line: int, column: int = 1) -> bool:
        """Dat con tro trinh so toi dong/cot chi dinh va can giua man hinh.

        Tra False neu ngoai pham vi (file ngan hon dong trong thong bao loi).
        """
        block = self.text_pane.document().findBlockByNumber(line - 1)
        if not block.isValid():
            return False
        cursor = QTextCursor(block)
        offset = max(0, min(column - 1, block.length() - 1))
        if offset:
            cursor.movePosition(QTextCursor.MoveOperation.Right,
                                QTextCursor.MoveMode.MoveAnchor, offset)
        self.text_pane.setTextCursor(cursor)
        self.text_pane.centerCursor()
        self.text_pane.setFocus()
        return True

    # --------------------------------------------------------------- presentation

    def set_presentation_mode(self, mode: bool):
        """Khoa trinh so khi vao Presentation Mode (ap setPresentationMode
        cua ScriptView.java: textPane.setEditable(!mode)). Nguoi xem khong vo
        tinh sua kich ban; cac nut Compile/History van dung duoc nhu JPAKMA."""
        for pane in (self.text_pane, self.txt_setup, self.txt_update,
                     self.txt_tidyup, self.txt_subroutines):
            pane.setReadOnly(mode)

    def retranslate_ui(self):
        """Dich lai toan bo chuoi cua ScriptView khi ngon ngu thay doi (hot-switch).

        Duoc I18nManager goi tu dong qua register_retranslate_target() o __init__.
        Nhai lai tab / placeholder / nhan nut / tooltip / nhan Console theo tr().
        """
        # --- Tab chinh Script & Extensions ---
        self.script_tab_pane.setTabText(0, tr("ui.script_inner", "Script"))
        self.script_tab_pane.setTabText(1, tr("ui.extensions", "Extensions"))

        # --- 4 tab con Extensions ---
        self.extensions_tabs.setTabText(0, tr("ui.ext_setup", "SetupAnimation"))
        self.extensions_tabs.setTabText(1, tr("ui.ext_update", "UpdateAnimation"))
        self.extensions_tabs.setTabText(2, tr("ui.ext_tidyup", "TidyupAnimation"))
        self.extensions_tabs.setTabText(3, tr("ui.ext_subs", "Subroutines"))

        # --- Placeholder cua cac trinh soan thao ---
        self.text_pane.setPlaceholderText(tr("ui.ph_script", "// Enter PASCL script here..."))
        self.txt_setup.setPlaceholderText(tr("ui.ph_setup", "// SetupAnimation code..."))
        self.txt_update.setPlaceholderText(tr("ui.ph_update", "// UpdateAnimation code..."))
        self.txt_tidyup.setPlaceholderText(tr("ui.ph_tidyup", "// TidyupAnimation code..."))
        self.txt_subroutines.setPlaceholderText(tr("ui.ph_subs", "// Subroutines code..."))
        self.msg_list.setPlaceholderText(tr("ui.ph_console", "Console Output / Compilation Messages..."))

        # --- nhan Console & cac nut thao tac ---
        self.lbl_console.setText(tr("ui.console_label", "Console Output & Compilation:"))
        self.btn_quick_compile.setText(tr("ui.btn_quick_compile", "Compile (F8)"))
        self.btn_quick_compile.setToolTip(tr("ui.btn_quick_compile_tip", "Compile current PASCL script to AST [F8]"))
        self.btn_history.setText(tr("ui.btn_history", "History & Log..."))
        self.btn_history.setToolTip(tr("ui.btn_history_tip", "Review compilation history, compare Diff and restore source code"))
        self.btn_clear_console.setText(tr("ui.btn_clear_console", "Clear"))
        self.btn_clear_console.setToolTip(tr("ui.btn_clear_console_tip", "Clear the message console"))
