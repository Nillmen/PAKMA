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
    QPlainTextEdit, QPushButton, QLabel, QFrame, QFontDialog, QMessageBox
)
from PyQt6.QtCore import Qt, QEvent, QSettings
from PyQt6.QtGui import QFont, QTextCursor, QTextDocument, QKeySequence, QShortcut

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
from gui.input.find_replace_bar import FindReplaceBar
from gui.input.pascl_highlighter import PasclHighlighter

# Nhat so dong/cot trong thong bao loi cua PASCLParser, dang "Line 7, col 3: ...".
# Hoa thuong khong phan biet.
_ERROR_POS_RE = re.compile(r"Line\s+(\d+)(?:,?\s*col\s+(\d+))?", re.IGNORECASE)


def format_friendly_pascl_error(raw_error: str) -> str:
    """Bo sung goi y sua loi de hieu cho nguoi moi, giu nguyen 'Line N, col M' de nhay dong."""
    text = str(raw_error or "").strip()
    low = text.lower()
    hint = ""
    if "';'" in text or "semicolon" in low:
        hint = tr(
            "script.err_hint_semicolon",
            "Hint: Check for a missing semicolon ';' at the end of this line or the previous line.",
        )
    elif "')'" in text or "'('" in text or "paren" in low:
        hint = tr(
            "script.err_hint_paren",
            "Hint: Check that every opening '(' has a matching closing ')'.",
        )
    elif "']'" in text or "'['" in text:
        hint = tr(
            "script.err_hint_bracket",
            "Hint: Check that every opening '[' has a matching closing ']'.",
        )
    elif "unterminated string" in low or "unclosed string" in low or "string literal" in low:
        hint = tr(
            "script.err_hint_string",
            "Hint: Check for a missing closing quote '\"' on a text string.",
        )
    elif "'end'" in low or "end of" in low or "unclosed" in low or "eof" in low:
        hint = tr(
            "script.err_hint_block",
            "Hint: Check that every block (begin/if/while/for/sub) is properly closed with 'end'.",
        )
    elif "':='" in text or "assign" in low:
        hint = tr(
            "script.err_hint_assign",
            "Hint: In PASCL, assign values using ':=' (for example: x := 10;).",
        )
    elif "unexpected" in low or "expected" in low:
        hint = tr(
            "script.err_hint_syntax",
            "Hint: Check spelling of keywords, operators (:=, +, -, *, /), or click 'Restore' to revert to the last working script.",
        )
    return f"{text}\n    → {hint}" if hint else text

# 0.8.12: khóa lưu font trình so script trong QSettings (cùng hồ sơ với khóa
# "language" của util/i18n.py). Font thuộc về MÁY/NGƯỜI DÙNG (thói quen nhìn)
# chứ không thuộc về tệp .pap, nên lưu QSettings - không round-trip qua file
# như Project Options (theo phân định trong util/app_settings.py).
_FONT_SETTINGS_KEY = "script_editor_font"


class ScriptView(QWidget):
    """
    Trình soạn thảo kịch bản PASCL và Bảng điều khiển Console (Ánh xạ từ ScriptView.java).
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.document = None
        self.snapshots: List[Dict[str, Any]] = []
        # Mặc định KHÓA chỉnh sửa (Read-only) để người dùng bật Tab Script xem mã
        # không vô tình gõ nhầm làm hỏng kịch bản tự sinh; phải chủ động bấm
        # "Enable editing" và xác nhận hộp thoại cảnh báo mới sửa được.
        self._edit_unlocked: bool = False
        self._presentation_mode: bool = False
        self._suppress_dirty: bool = False
        self.init_ui()
        self._wire_dirty_signals()
        # Dang ky hot-switch: nhan tab / nut / placeholder cua ScriptView doi theo ngon ngu.
        I18nManager.get_instance().register_retranslate_target(self)

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ========== BANNER TRẠNG THÁI CHẾ ĐỘ SCRIPT (AUTO / MANUAL / READ-ONLY) ==========
        self.lock_banner = QFrame(self)
        self.lock_banner.setObjectName("ScriptLockBanner")
        lock_lay = QHBoxLayout(self.lock_banner)
        lock_lay.setContentsMargins(10, 5, 10, 5)
        lock_lay.setSpacing(6)
        self.lbl_lock_info = QLabel("", self.lock_banner)
        self.lbl_lock_info.setWordWrap(True)

        self.btn_switch_extensions = QPushButton("", self.lock_banner)
        self.btn_switch_extensions.setObjectName("ScriptModeActionButton")
        self.btn_switch_extensions.clicked.connect(self._on_switch_to_extensions_clicked)
        self.btn_switch_extensions.setVisible(False)

        self.btn_switch_manual = QPushButton("", self.lock_banner)
        self.btn_switch_manual.setObjectName("ScriptModeActionButton")
        self.btn_switch_manual.clicked.connect(self._on_switch_manual_clicked)
        self.btn_switch_manual.setVisible(False)

        self.btn_toggle_edit = QPushButton("", self.lock_banner)
        self.btn_toggle_edit.setObjectName("ScriptUnlockButton")
        self.btn_toggle_edit.clicked.connect(self._on_toggle_edit_clicked)

        lock_lay.addWidget(self.lbl_lock_info, 1)
        lock_lay.addWidget(self.btn_switch_extensions, 0)
        lock_lay.addWidget(self.btn_switch_manual, 0)
        lock_lay.addWidget(self.btn_toggle_edit, 0)
        layout.addWidget(self.lock_banner)

        splitter = QSplitter(Qt.Orientation.Vertical)
        layout.addWidget(splitter)

        editor_font = QFont(SCRIPT_FONT_FAMILY, SCRIPT_FONT_SIZE)
        # 0.8.12: FontChooser - JPAKMA (ScriptView.java:417-434 FontAction) cho
        # phép chọn Font/Style/Size cho vùng soạn script; Py trước đây ép chặt
        # Consolas. Bây giờ vẫn đọc SCRIPT_FONT_FAMILY làm MẶC ĐỊNH (di sản
        # từ 0.8.11 không đổi), nhưng nếu người dùng từng chọn font qua nút
        # "Font..." thì QSettings lưu lại và lần sau dùng font đó.
        saved_font = QSettings("PAKMA", "PyPAKMA_2").value(_FONT_SETTINGS_KEY)
        if isinstance(saved_font, QFont) and saved_font.family():
            editor_font = saved_font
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

        # --- Tab "Extensions" (thanh Get current code + 4 sub-tabs) ---
        self.extensions_page = QWidget()
        ext_layout = QVBoxLayout(self.extensions_page)
        ext_layout.setContentsMargins(0, 0, 0, 0)
        ext_layout.setSpacing(0)

        self.extensions_bar = QFrame(self.extensions_page)
        self.extensions_bar.setObjectName("ExtensionsActionBar")
        ext_bar_lay = QHBoxLayout(self.extensions_bar)
        ext_bar_lay.setContentsMargins(10, 4, 10, 4)
        ext_bar_lay.setSpacing(8)
        self.lbl_ext_hint = QLabel(
            tr(
                "script.ext_bar_hint",
                "Pull the current active code for this extension tab to edit it directly without manual copying.",
            ),
            self.extensions_bar,
        )
        self.lbl_ext_hint.setWordWrap(True)
        self.btn_get_current_code = QPushButton(
            tr("script.btn_get_current_code", "Get current code"),
            self.extensions_bar,
        )
        self.btn_get_current_code.setObjectName("GetCurrentCodeButton")
        self.btn_get_current_code.setToolTip(
            tr(
                "script.tip_get_current_code",
                "Load the current generated PASCL code for the active Extensions sub-tab (including widget onChange handlers in Subroutines).",
            )
        )
        self.btn_get_current_code.clicked.connect(self.get_current_extension_code)
        ext_bar_lay.addWidget(self.lbl_ext_hint, 1)
        ext_bar_lay.addWidget(self.btn_get_current_code, 0)
        ext_layout.addWidget(self.extensions_bar)

        self.extensions_tabs = QTabWidget()

        self.txt_setup = QPlainTextEdit()
        self.txt_setup.setObjectName("ScriptEditor")
        self.txt_setup.setFont(editor_font)
        self.txt_setup.setPlaceholderText(tr("ui.ph_setup", "// Setup Animation code..."))
        self.extensions_tabs.addTab(self.txt_setup, tr("ui.ext_setup", "Setup Animation"))

        self.txt_update = QPlainTextEdit()
        self.txt_update.setObjectName("ScriptEditor")
        self.txt_update.setFont(editor_font)
        self.txt_update.setPlaceholderText(tr("ui.ph_update", "// Update Animation code..."))
        self.extensions_tabs.addTab(self.txt_update, tr("ui.ext_update", "Update Animation"))

        self.txt_tidyup = QPlainTextEdit()
        self.txt_tidyup.setObjectName("ScriptEditor")
        self.txt_tidyup.setFont(editor_font)
        self.txt_tidyup.setPlaceholderText(tr("ui.ph_tidyup", "// Tidy Up Animation code..."))
        self.extensions_tabs.addTab(self.txt_tidyup, tr("ui.ext_tidyup", "Tidy Up Animation"))

        self.txt_subroutines = QPlainTextEdit()
        self.txt_subroutines.setObjectName("ScriptEditor")
        self.txt_subroutines.setFont(editor_font)
        self.txt_subroutines.setPlaceholderText(tr("ui.ph_subs", "// Subroutines code..."))
        self.extensions_tabs.addTab(self.txt_subroutines, tr("ui.ext_subs", "Subroutines"))

        ext_layout.addWidget(self.extensions_tabs, 1)
        self.script_tab_pane.addTab(self.extensions_page, tr("ui.extensions", "Extensions"))
        # Khi chuyển từ tab con Extensions về tab con Script -> đồng bộ mã Extensions
        # vào preview của tab Script (nếu Auto-generate script đang bật).
        self.script_tab_pane.currentChanged.connect(self._on_inner_tab_changed)
        splitter.addWidget(self.script_tab_pane)

        # 0.8.12: To mau cú phap PASCL cho ca 5 trinh so (JPAKMA khong co -
        # nang them). Mot QSyntaxHighlighter gan duoc MỘT document, nen phai
        # tao 5 the (giu tham chieu tren self de khong bi GC thu - document
        # van ton tai ma highlighter bien mat se vo hieu to mau). Attachment
        # khong doi API cua pane nen cot so dong van chay song song.
        self._highlighters = [
            PasclHighlighter(pane.document())
            for pane in (self.text_pane, self.txt_setup, self.txt_update,
                         self.txt_tidyup, self.txt_subroutines)
        ]

        # 0.8.12: Thanh Tim kiem/Thay the (JPAKMA khong co - day la nang them).
        # Nam GIUA pane soan va vung Console trong splitter doc: khi hiện no
        # chiem mot ngang mong duoi chan trang soan, an di thi khong chiem cho
        # (setVisible False - Qt loai widget kho layout).
        self.find_bar = FindReplaceBar(self)
        splitter.addWidget(self.find_bar)
        # Nối 4 tín hiệu của thanh về xử lý văn bản trong ScriptView (xem
        # docstring find_replace_bar.py: bar chỉ là giao diện, ScriptView
        # mới biết pane nào đang active và nắm cursor tìm kiếm).
        self.find_bar.find_next.connect(self._do_find)
        self.find_bar.replace_one.connect(self._do_replace_one)
        self.find_bar.replace_all.connect(self._do_replace_all)
        self.find_bar.close_requested.connect(self.find_bar.hide)

        # Phim tat toan cuc trong ScriptView (context WidgetWithChildren:
        # khong tranh cua chu app khi tab khac dang chon):
        #   Ctrl+F mo thanh · F3/Shift+F3 buoc ke/lien ket qua · Esc dong.
        for seq, slot in (("Ctrl+F", self.show_find_bar),
                          ("F3", lambda: self._do_find(True)),
                          ("Shift+F3", lambda: self._do_find(False)),
                          ("Esc", self.find_bar.hide)):
            sc = QShortcut(QKeySequence(seq), self)
            sc.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
            sc.activated.connect(slot)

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

        # Nút Chèn mẫu PASCL (Snippet Gallery - P3)
        self.btn_insert_snippet = QPushButton(tr("script.btn_open_snippets", "Insert Snippet..."))
        self.btn_insert_snippet.clicked.connect(self.open_snippet_picker)
        bar_layout.addWidget(self.btn_insert_snippet)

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

        # Nút Khôi phục nhanh bản script hợp lệ gần nhất (giúp người mới không bị kẹt khi sửa lỗi)
        self.btn_restore_last_valid = QPushButton(tr("script.btn_restore_valid", "Restore"))
        self.btn_restore_last_valid.setObjectName("RestoreScriptButton")
        self.btn_restore_last_valid.setToolTip(
            tr(
                "script.tip_restore_valid",
                "Restore the last working script snapshot (or initial script) if edits caused syntax errors",
            )
        )
        self.btn_restore_last_valid.clicked.connect(lambda: self.restore_last_valid_script(confirm=True))
        bar_layout.addWidget(self.btn_restore_last_valid)

        # Nut chon Font cho trinh so (ap FontAction/FontChooser cua
        # ScriptView.java:417-434 - mo dialog, lay font ve ap cho vung text).
        self.btn_font = QPushButton(tr("ui.btn_font", "Font..."))
        self.btn_font.setObjectName("FontButton")
        font_icon = get_icon(Icons.FONT)
        if font_icon and not font_icon.isNull():
            self.btn_font.setIcon(font_icon)
        self.btn_font.setToolTip(tr("ui.btn_font_tip", "Choose font, style and size for the script editors"))
        self.btn_font.clicked.connect(self.open_font_chooser)
        bar_layout.addWidget(self.btn_font)

        # Nút Xóa Console
        self.btn_clear_console = QPushButton(tr("ui.btn_clear_console", "Clear"))
        self.btn_clear_console.setObjectName("ClearConsoleButton")
        self.btn_clear_console.setToolTip(tr("ui.btn_clear_console_tip", "Clear the message console"))
        self.btn_clear_console.clicked.connect(self.clear_console)
        bar_layout.addWidget(self.btn_clear_console)

        from gui.dlg.help_viewer import make_help_button
        self.btn_help = make_help_button(self, topic_id="tab_script")
        bar_layout.addWidget(self.btn_help)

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

        # Áp trạng thái khóa chỉ đọc mặc định sau khi dựng xong toàn bộ widget con
        self._apply_lock_state()

    def _editor_panes(self):
        return (self.text_pane, self.txt_setup, self.txt_update,
                self.txt_tidyup, self.txt_subroutines)

    def is_editing_enabled(self) -> bool:
        """True nếu người dùng đã mở khóa sửa script và không ở Presentation Mode."""
        return bool(self._edit_unlocked and not self._presentation_mode)

    def is_auto_script_enabled(self) -> bool:
        """True nếu cờ Auto-generate script (ATTR_AUTO_SCRIPT) đang bật trên Document."""
        doc = getattr(self, "document", None)
        settings = getattr(doc, "settings", None) if doc is not None else None
        if settings is None:
            return True
        from util.constants import ATTR_AUTO_SCRIPT
        if hasattr(settings, "get_bool"):
            return bool(settings.get_bool(ATTR_AUTO_SCRIPT, True))
        return bool(settings.get(ATTR_AUTO_SCRIPT, True))

    def is_auto_script_overwriting_main(self) -> bool:
        """True khi Auto-generate đang bật và sẽ tự sinh ghi đè lên thẻ chính Script (`text_pane`)."""
        doc = getattr(self, "document", None)
        if doc is None:
            return False
        from pme.execution_mode import should_auto_generate_script
        return bool(should_auto_generate_script(doc))

    def refresh_mode_banner(self) -> None:
        """Đồng bộ lại banner và quyền chỉ đọc theo trạng thái Auto/Manual mới nhất."""
        self._apply_lock_state()

    def set_editing_enabled(self, enabled: bool) -> None:
        """Bật / tắt quyền sửa script trực tiếp (không hiện popup xác nhận)."""
        self._edit_unlocked = bool(enabled)
        self._apply_lock_state()

    def _apply_lock_state(self) -> None:
        """Đồng bộ Read-only cho từng pane và banner rõ ràng giữa Auto-generate vs Thủ công."""
        editable = self.is_editing_enabled()
        auto_overwrites_main = self.is_auto_script_overwriting_main()
        auto_enabled = self.is_auto_script_enabled()
        on_main_script_tab = (
            hasattr(self, "script_tab_pane") and self.script_tab_pane.currentIndex() == 0
        )

        # Thẻ chính `Script` luôn giữ chỉ đọc khi Auto-generate đang tự sinh ghi đè,
        # để người dùng không bao giờ sửa "ảo" rồi bị xóa mất khi bấm Run / Save.
        main_editable = editable and not auto_overwrites_main
        ext_editable = editable
        self.text_pane.setReadOnly(not main_editable)
        for pane in (self.txt_setup, self.txt_update, self.txt_tidyup, self.txt_subroutines):
            pane.setReadOnly(not ext_editable)

        active_pane_editable = main_editable if on_main_script_tab else ext_editable
        if hasattr(self, "btn_insert_snippet"):
            self.btn_insert_snippet.setEnabled(active_pane_editable)
        if hasattr(self, "btn_restore_last_valid"):
            has_valid_snap = any(s.get("success", False) for s in self.snapshots)
            self.btn_restore_last_valid.setEnabled(main_editable and has_valid_snap)
        if hasattr(self, "btn_get_current_code"):
            self.btn_get_current_code.setEnabled(not self._presentation_mode)
        if hasattr(self, "find_bar"):
            self.find_bar.set_replace_enabled(active_pane_editable)

        if hasattr(self, "lock_banner"):
            has_ext_btn = hasattr(self, "btn_switch_extensions")
            has_man_btn = hasattr(self, "btn_switch_manual")
            if has_ext_btn:
                self.btn_switch_extensions.setVisible(False)
            if has_man_btn:
                self.btn_switch_manual.setVisible(False)
            self.btn_toggle_edit.setVisible(True)

            if self._presentation_mode:
                state = "locked"
                self.lbl_lock_info.setText(tr(
                    "script.lock_banner_presentation",
                    "Presentation mode — script editing is disabled.",
                ))
                self.btn_toggle_edit.setText(tr("script.btn_enable_edit", "Enable editing"))
                self.btn_toggle_edit.setEnabled(False)
            elif auto_overwrites_main and on_main_script_tab:
                # Chế độ Tự sinh mã trên thẻ Script: báo rõ chỉ xem trước + 2 nút chuyển chế độ 1 chạm
                state = "auto_preview"
                self.lbl_lock_info.setText(tr(
                    "script.lock_banner_auto_preview",
                    "Auto-generate script is ON — this main Script tab is a live preview (direct edits would be overwritten on Run/Save). Edit in Extensions, or switch to Manual Script.",
                ))
                self.btn_toggle_edit.setVisible(False)
                if has_ext_btn:
                    self.btn_switch_extensions.setText(
                        tr("script.btn_edit_extensions", "Edit in Extensions")
                    )
                    self.btn_switch_extensions.setToolTip(
                        tr(
                            "script.tip_edit_extensions",
                            "Switch to the Extensions tab (edits there are preserved and combined with auto-generated code)",
                        )
                    )
                    self.btn_switch_extensions.setEnabled(True)
                    self.btn_switch_extensions.setVisible(True)
                if has_man_btn:
                    self.btn_switch_manual.setText(
                        tr("script.btn_switch_manual", "Switch to Manual Script")
                    )
                    self.btn_switch_manual.setToolTip(
                        tr(
                            "script.tip_switch_manual",
                            "Turn off Auto-generate script so manual edits in the main Script tab are saved and executed",
                        )
                    )
                    self.btn_switch_manual.setEnabled(True)
                    self.btn_switch_manual.setVisible(True)
            elif auto_overwrites_main and not on_main_script_tab:
                # Đang ở thẻ Extensions khi Auto-generate bật: sửa Extensions luôn được lưu & chạy thật
                if editable:
                    state = "unlocked"
                    self.lbl_lock_info.setText(tr(
                        "script.lock_banner_ext_unlocked",
                        "Editing Extensions (Auto-generate ON) — code in these 4 tabs is saved and injected automatically when running.",
                    ))
                    self.btn_toggle_edit.setText(tr("script.btn_lock_edit", "Lock (Read-only)"))
                    self.btn_toggle_edit.setEnabled(True)
                else:
                    state = "locked"
                    self.lbl_lock_info.setText(tr(
                        "script.lock_banner_ext_locked",
                        "Read-only (Auto-generate ON) — unlock to edit the 4 Extensions tabs (preserved across runs and saves).",
                    ))
                    self.btn_toggle_edit.setText(tr("script.btn_enable_edit", "Enable editing"))
                    self.btn_toggle_edit.setEnabled(True)
            elif not auto_enabled:
                # Chế độ kịch bản thủ công (Auto-generate TẮT): hiện rõ + cho phép bật lại Auto-generate
                if has_man_btn and self.document is not None:
                    self.btn_switch_manual.setText(
                        tr("script.btn_reenable_auto", "Re-enable Auto-generate")
                    )
                    self.btn_switch_manual.setToolTip(
                        tr(
                            "script.tip_reenable_auto",
                            "Turn Auto-generate script back ON and regenerate code from Model/Extensions",
                        )
                    )
                    self.btn_switch_manual.setEnabled(True)
                    self.btn_switch_manual.setVisible(True)
                if editable:
                    state = "unlocked"
                    self.lbl_lock_info.setText(tr(
                        "script.lock_banner_manual_unlocked",
                        "Manual Script mode (Auto-generate OFF) — edits in Script are saved and executed directly.",
                    ))
                    self.btn_toggle_edit.setText(tr("script.btn_lock_edit", "Lock (Read-only)"))
                    self.btn_toggle_edit.setEnabled(True)
                else:
                    state = "locked"
                    self.lbl_lock_info.setText(tr(
                        "script.lock_banner_manual_locked",
                        "Manual Script mode (Auto-generate OFF, Read-only) — unlock to edit PASCL directly.",
                    ))
                    self.btn_toggle_edit.setText(tr("script.btn_enable_edit", "Enable editing"))
                    self.btn_toggle_edit.setEnabled(True)
            elif editable:
                state = "unlocked"
                self.lbl_lock_info.setText(tr(
                    "script.lock_banner_unlocked",
                    "Manual script editing enabled (Advanced). Auto-generated code may overwrite edits when Auto-generate script is on.",
                ))
                self.btn_toggle_edit.setText(tr("script.btn_lock_edit", "Lock (Read-only)"))
                self.btn_toggle_edit.setEnabled(True)
            else:
                state = "locked"
                self.lbl_lock_info.setText(tr(
                    "script.lock_banner_locked",
                    "Read-only mode — editing is locked to protect auto-generated PASCL script.",
                ))
                self.btn_toggle_edit.setText(tr("script.btn_enable_edit", "Enable editing"))
                self.btn_toggle_edit.setEnabled(True)

            if self.lock_banner.property("lockState") != state:
                self.lock_banner.setProperty("lockState", state)
                st = self.lock_banner.style()
                if st is not None:
                    st.unpolish(self.lock_banner)
                    st.polish(self.lock_banner)

    def _on_switch_to_extensions_clicked(self) -> None:
        """Chuyển thẳng sang tab con Extensions và mở khóa sửa 4 thẻ mở rộng (giữ nguyên Auto-generate)."""
        if self._presentation_mode:
            return
        if hasattr(self, "script_tab_pane"):
            self.script_tab_pane.setCurrentIndex(1)
        if not self._edit_unlocked:
            self.set_editing_enabled(True)
        else:
            self._apply_lock_state()

    def _on_switch_manual_clicked(self) -> None:
        if self._presentation_mode:
            return
        if self.is_auto_script_enabled():
            self.request_switch_to_manual_mode()
        else:
            self.request_enable_auto_script()

    def request_switch_to_manual_mode(self) -> bool:
        """Hỏi xác nhận tắt Auto-generate script để mở khóa sửa trực tiếp thẻ chính Script (được lưu & chạy thật)."""
        if self._presentation_mode or self.document is None:
            return False
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Question)
        box.setWindowTitle(tr("script.switch_manual_title", "Switch to Manual Script"))
        box.setText(tr(
            "script.switch_manual_confirm",
            "Turn off 'Auto-generate script' to edit the main Script directly?\n\n"
            "• All edits you make in the Script tab will be saved and executed.\n"
            "• Future changes in the Model tab will no longer auto-overwrite this script unless you re-enable Auto-generate.\n"
            "• If you only want to add custom logic while keeping auto-generation, use the Extensions tab instead.",
        ))
        btn_switch = box.addButton(
            tr("script.btn_switch_manual", "Switch to Manual Script"),
            QMessageBox.ButtonRole.AcceptRole,
        )
        btn_cancel = box.addButton(QMessageBox.StandardButton.Cancel)
        box.setDefaultButton(btn_cancel)
        box.exec()
        if box.clickedButton() is not btn_switch:
            return False

        from util.constants import ATTR_AUTO_SCRIPT
        settings = getattr(self.document, "settings", None)
        if settings is not None and hasattr(settings, "put"):
            settings.put(ATTR_AUTO_SCRIPT, False)
        self.document.script_content = self.text_pane.toPlainText()
        if hasattr(self.document, "mark_dirty"):
            self.document.mark_dirty()
        self.set_editing_enabled(True)
        return True

    def request_enable_auto_script(self) -> bool:
        """Bật lại Auto-generate script (hỏi xác nhận vì sẽ sinh đè lại mã chính từ Model/Extensions)."""
        if self._presentation_mode or self.document is None:
            return False
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle(tr("script.reenable_auto_title", "Re-enable Auto-generate Script"))
        box.setText(tr(
            "script.reenable_auto_confirm",
            "Turn 'Auto-generate script' back ON?\n\n"
            "If the project has Model blocks or Extensions, the main Script tab will be regenerated from them and overwrite manual edits in the main Script tab.",
        ))
        btn_enable = box.addButton(
            tr("script.btn_reenable_auto", "Re-enable Auto-generate"),
            QMessageBox.ButtonRole.AcceptRole,
        )
        btn_cancel = box.addButton(QMessageBox.StandardButton.Cancel)
        box.setDefaultButton(btn_cancel)
        box.exec()
        if box.clickedButton() is not btn_enable:
            return False

        from util.constants import ATTR_AUTO_SCRIPT
        settings = getattr(self.document, "settings", None)
        if settings is not None and hasattr(settings, "put"):
            settings.put(ATTR_AUTO_SCRIPT, True)
        if hasattr(self.document, "mark_dirty"):
            self.document.mark_dirty()
        self._create_script_from_model()
        self._apply_lock_state()
        return True

    def request_enable_editing(self) -> bool:
        """Hiển thị hộp thoại xác nhận trước khi mở khóa chỉnh sửa script."""
        if self._presentation_mode:
            return False
        on_main = hasattr(self, "script_tab_pane") and self.script_tab_pane.currentIndex() == 0
        if on_main and self.is_auto_script_overwriting_main():
            return self.request_switch_to_manual_mode()
        if self._edit_unlocked:
            return True
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle(tr("script.unlock_title", "Enable Script Editing"))
        box.setText(tr(
            "script.unlock_confirm",
            "Editing PASCL scripts directly is an advanced feature.\n\n"
            "• Syntax errors can prevent the simulation from running.\n"
            "• If 'Auto-generate script' is enabled, generated code may overwrite manual edits in the main Script tab.\n"
            "• For most interactive behaviors, use the Event Board instead.\n\n"
            "Are you sure you want to enable script editing?",
        ))
        btn_enable = box.addButton(
            tr("script.btn_enable_edit", "Enable editing"),
            QMessageBox.ButtonRole.AcceptRole,
        )
        btn_cancel = box.addButton(QMessageBox.StandardButton.Cancel)
        box.setDefaultButton(btn_cancel)
        box.exec()
        if box.clickedButton() is btn_enable:
            self.set_editing_enabled(True)
            return True
        return False

    def _on_toggle_edit_clicked(self):
        if self._edit_unlocked:
            self.set_editing_enabled(False)
        else:
            self.request_enable_editing()

    def _on_inner_tab_changed(self, idx: int):
        """Đồng bộ bản sinh tự động khi quay về tab Script (0) và luôn cập nhật banner theo tab con hiện tại."""
        if idx == 0 and self.document is not None:
            settings = getattr(self.document, "settings", None)
            if settings is not None:
                settings.setup_script = self.txt_setup.toPlainText()
                settings.update_script = self.txt_update.toPlainText()
                settings.tidyup_script = self.txt_tidyup.toPlainText()
                settings.subs_script = self.txt_subroutines.toPlainText()
            self._create_script_from_model()
        self._apply_lock_state()

    def get_current_extension_code(self, *_args, confirm_overwrite: bool = True) -> bool:
        """Keo ma PASCL hien hanh vao dung tab con Extensions dang mo (Setup/Update/Tidyup/Subroutines)."""
        if self._presentation_mode:
            return False
        if not self.is_editing_enabled():
            if not self.request_enable_editing():
                return False

        tab_specs = (
            ("setup", self.txt_setup, "setup_script", tr("ui.ext_setup", "Setup Animation")),
            ("update", self.txt_update, "update_script", tr("ui.ext_update", "Update Animation")),
            ("tidyup", self.txt_tidyup, "tidyup_script", tr("ui.ext_tidyup", "Tidy Up Animation")),
            ("subs", self.txt_subroutines, "subs_script", tr("ui.ext_subs", "Subroutines")),
        )
        idx = self.extensions_tabs.currentIndex()
        if idx < 0 or idx >= len(tab_specs):
            return False
        section_key, editor, settings_attr, tab_label = tab_specs[idx]

        main_win = self.window()
        if main_win and hasattr(main_win, "sync_document_from_views"):
            main_win.sync_document_from_views()
        else:
            settings = getattr(self.document, "settings", None)
            if settings is not None:
                settings.setup_script = self.txt_setup.toPlainText()
                settings.update_script = self.txt_update.toPlainText()
                settings.tidyup_script = self.txt_tidyup.toPlainText()
                settings.subs_script = self.txt_subroutines.toPlainText()

        from pme.pms_script_generator import (
            PMScriptGenerator,
            extract_extension_sections_from_source,
        )
        from util.constants import ATTR_AUTO_SCRIPT

        settings = getattr(self.document, "settings", None) if self.document is not None else None
        auto_on = (
            bool(settings.get_bool(ATTR_AUTO_SCRIPT, True))
            if (settings is not None and hasattr(settings, "get_bool"))
            else True
        )

        extracted = ""
        raw_source = self.text_pane.toPlainText()
        if not auto_on and raw_source.strip():
            # Khi tat tu sinh (autoScript=0), ma dang chay thuc te nam trong text_pane
            try:
                sections = extract_extension_sections_from_source(raw_source)
                extracted = (sections.get(section_key) or "").strip()
            except Exception:
                extracted = ""

        if not extracted and self.document is not None:
            try:
                sections = PMScriptGenerator(self.document).extract_extension_sections()
                extracted = (sections.get(section_key) or "").strip()
            except Exception:
                extracted = ""

        if not extracted and raw_source.strip():
            try:
                sections = extract_extension_sections_from_source(raw_source)
                extracted = (sections.get(section_key) or "").strip()
            except Exception:
                extracted = ""

        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        if not extracted:
            self.msg_list.appendPlainText(
                f"[{ts}] "
                + tr(
                    "script.get_code_empty",
                    "No generated code found for {tab}.",
                    tab=tab_label,
                )
                + "\n"
            )
            return False

        existing = editor.toPlainText().strip()
        if existing and existing != extracted and confirm_overwrite:
            box = QMessageBox(self)
            box.setIcon(QMessageBox.Icon.Question)
            box.setWindowTitle(
                tr("script.get_code_confirm_title", "Replace Extension Code")
            )
            box.setText(
                tr(
                    "script.get_code_confirm_body",
                    "The '{tab}' editor already contains code.\n\n"
                    "Replace it with the current generated code?",
                    tab=tab_label,
                )
            )
            box.setStandardButtons(
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            box.setDefaultButton(QMessageBox.StandardButton.No)
            if box.exec() != QMessageBox.StandardButton.Yes:
                return False

        # Dung QTextCursor thay vi setPlainText de giu nguyen ngan xep Undo (Ctrl+Z hoan tac duoc)
        cur = editor.textCursor()
        cur.beginEditBlock()
        cur.select(QTextCursor.SelectionType.Document)
        cur.insertText(extracted)
        cur.endEditBlock()
        cur.movePosition(QTextCursor.MoveOperation.Start)
        editor.setTextCursor(cur)

        if settings is not None:
            setattr(settings, settings_attr, extracted)
        self.msg_list.appendPlainText(
            f"[{ts}] "
            + tr(
                "script.get_code_loaded",
                "Loaded current code into {tab}.",
                tab=tab_label,
            )
            + "\n"
        )
        return True

    def _wire_dirty_signals(self):
        """Gắn tín hiệu textChanged cho cả 5 ô soạn thảo để đánh dấu tài liệu chưa lưu khi người dùng gõ."""
        for ed in (self.text_pane, self.txt_setup, self.txt_update,
                   self.txt_tidyup, self.txt_subroutines):
            ed.textChanged.connect(self._on_editor_text_changed)

    def _on_editor_text_changed(self):
        if self._suppress_dirty or not self._edit_unlocked:
            return
        doc = getattr(self, "document", None)
        if doc is not None and hasattr(doc, "mark_dirty"):
            doc.mark_dirty()

    def set_editor_text_silently(self, editor, text: str):
        """Cập nhật nội dung trình soạn thảo từ hệ thống mà không đánh dấu tài liệu là đã sửa."""
        if editor is None:
            return
        prev = self._suppress_dirty
        self._suppress_dirty = True
        try:
            editor.setPlainText(text)
        finally:
            self._suppress_dirty = prev

    def set_document(self, doc):
        """Nạp nội dung kịch bản PASCL và các tab mở rộng Extensions từ Document."""
        self.document = doc
        # Luôn khóa lại chế độ chỉ đọc khi nạp tài liệu mới để tránh sửa nhầm
        self.set_editing_enabled(False)
        prev = self._suppress_dirty
        self._suppress_dirty = True
        try:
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
        finally:
            self._suppress_dirty = prev

        # Lưu lại mốc nạp ban đầu nếu danh sách snapshot rỗng
        if code.strip() and not self.snapshots:
            self.snapshots.append({
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "label": "Initial Project Script",
                "code": code,
                "success": True,
                "error_count": 0
            })
        self._apply_lock_state()

    def _collect_canvas_widgets_by_kind(self) -> Dict[str, List[str]]:
        """Gom ten widget that tren canvas theo nhom de tu dien vao mau snippet."""
        buckets: Dict[str, List[str]] = {
            "button": [], "scrollbar": [], "text": [], "rect": [], "oval": [],
        }
        items = []
        win = self.window()
        gv = getattr(win, "graph_view", None) if win is not None else None
        scene = getattr(gv, "canvas_scene", None) if gv is not None else None
        if scene is not None:
            for it in scene.items():
                name = (getattr(it, "name", "") or "").strip()
                if name:
                    items.append((name, it.__class__.__name__.lower()))
        elif self.document is not None:
            for elem in getattr(self.document, "animation_elements", []) or []:
                if hasattr(elem, "get"):
                    name = str(elem.get("name", "") or "").strip()
                    cls = str(elem.get("__CLASS__", "") or elem.get("className", "") or "").lower()
                    if name:
                        items.append((name, cls))

        for name, cls in items:
            if "button" in cls:
                buckets["button"].append(name)
            elif "scroll" in cls:
                buckets["scrollbar"].append(name)
            elif "text" in cls:
                buckets["text"].append(name)
            elif "oval" in cls or "circle" in cls:
                buckets["oval"].append(name)
            elif "rect" in cls:
                buckets["rect"].append(name)
        return buckets

    def open_snippet_picker(self):
        """Mo thu vien mau PASCL (tu dien ten widget that tren canvas), chen ma va tu them include."""
        pane = self._active_editor() if hasattr(self, "_active_editor") else self.text_pane
        if not self.is_editing_enabled() or (pane is not None and pane.isReadOnly()):
            return
        from gui.dlg.snippet_picker_dialog import SnippetPickerDialog

        dlg = SnippetPickerDialog(self, widgets_by_kind=self._collect_canvas_widgets_by_kind())
        if not dlg.exec() or not dlg.selected_snippet:
            return
        self.insert_snippet(dlg.selected_snippet)

    def insert_snippet(self, snippet: dict):
        """Chen 1 snippet dict vao pane dang mo (uu tien pane active) va dam bao include."""
        from gui.dlg.snippet_picker_dialog import ensure_include_line

        code = (snippet.get("code") or "").strip()
        if not code:
            return
        pane = self._active_editor() if hasattr(self, "_active_editor") else self.text_pane
        if pane is None:
            pane = self.text_pane
        cursor = pane.textCursor()
        cursor.insertText(code + "\n")
        pane.setTextCursor(cursor)

        req_inc = (snippet.get("requires_include") or "").strip()
        if req_inc and pane is self.text_pane:
            full = self.text_pane.toPlainText()
            updated = ensure_include_line(full, req_inc)
            if updated != full:
                self.text_pane.setPlainText(updated)

    def _create_script_from_model(self):
        """
        Ánh xạ từ CompileAction.createScript() trong ScriptView.java (dòng 452-462).
        Dùng chung `pme.execution_mode.auto_generate_script` trước khi biên dịch.
        """
        if not self.document:
            return

        main_win = self.window()
        if main_win and hasattr(main_win, "sync_document_from_views"):
            main_win.sync_document_from_views()
        else:
            settings = getattr(self.document, "settings", None)
            if settings is not None:
                settings.setup_script = self.txt_setup.toPlainText()
                settings.update_script = self.txt_update.toPlainText()
                settings.tidyup_script = self.txt_tidyup.toPlainText()
                settings.subs_script = self.txt_subroutines.toPlainText()

        try:
            from pme.execution_mode import auto_generate_script

            script = auto_generate_script(self.document)
            if script:
                self.set_editor_text_silently(self.text_pane, script)
        except Exception as e:
            ts = time.strftime("%Y-%m-%d %H:%M:%S")
            self.msg_list.appendPlainText(
                f"[{ts}] "
                + tr("script.autogen_error", "[AutoGen] Error generating script from model: {error}").format(error=e)
                + "\n"
            )

    def compile_script(self) -> bool:
        """
        Biên dịch kịch bản PASCL sang Cây cú pháp trừu tượng AST (Ánh xạ từ PASCLParser.java).
        Tự động gọi createScript trước khi biên dịch (Ánh xạ từ CompileAction.java dòng 448).
        Xuất thông báo thành công hoặc danh sách lỗi dòng/cột trực quan ra Console.
        """
        from util.task_progress import wait_cursor

        with wait_cursor():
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
            msg = (
                f"[{ts}] "
                + tr("script.compile_failed", "COMPILATION FAILED: {count} syntax error(s) found:").format(count=err_count)
                + "\n"
            )
            for err in parser.errors:
                msg += f"  • {format_friendly_pascl_error(err)}\n"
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
            self._apply_lock_state()
            return False

        # Thành công
        stmt_count = len(prog.statements)
        msg = (
            f"[{ts}] "
            + tr(
                "script.compile_ok",
                "COMPILATION SUCCESSFUL: {stmts} top-level AST statement(s) generated. (0 errors, {warnings} warnings)",
            ).format(stmts=stmt_count, warnings=len(parser.warnings))
            + "\n"
        )
        if parser.warnings:
            warn_prefix = tr("script.compile_warning_prefix", "(Warning)")
            for warn in parser.warnings:
                msg += f"  {warn_prefix} {warn}\n"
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
        self._apply_lock_state()
        return True

    def restore_last_valid_script(self, confirm: bool = True) -> bool:
        """Khôi phục bản script hợp lệ gần nhất (đã biên dịch thành công hoặc bản gốc khi mở dự án)."""
        if self._presentation_mode or self.text_pane.isReadOnly():
            return False
        target_snap = None
        for snap in reversed(self.snapshots):
            if snap.get("success", False) and (snap.get("code") is not None):
                target_snap = snap
                break
        if target_snap is None:
            return False
        if confirm:
            ans = QMessageBox.question(
                self,
                tr("script.restore_valid_title", "Restore Working Script"),
                tr(
                    "script.restore_valid_confirm",
                    "Restore the last working script snapshot ({timestamp})?\n\nCurrent unsaved edits in the main Script editor will be replaced (you can still undo with Ctrl+Z).",
                ).format(timestamp=target_snap.get("timestamp", "")),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if ans != QMessageBox.StandardButton.Yes:
                return False
        restored = target_snap.get("code", "")
        cur = self.text_pane.textCursor()
        cur.beginEditBlock()
        cur.select(QTextCursor.SelectionType.Document)
        cur.insertText(restored)
        cur.endEditBlock()
        cur.movePosition(QTextCursor.MoveOperation.Start)
        self.text_pane.setTextCursor(cur)
        if self.document:
            self.document.script_content = restored
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        self.msg_list.appendPlainText(
            f"[{ts}] "
            + tr("script.restored_snapshot", "Restored script source code from snapshot history.")
            + "\n"
        )
        return True

    def open_history_dialog(self):
        """Mở hộp thoại lịch sử phiên bản mã nguồn & so sánh Diff."""
        from util.task_progress import wait_cursor
        current_code = self.text_pane.toPlainText()
        with wait_cursor():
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
        self.msg_list.appendPlainText(
            f"[{ts}] "
            + tr("script.restored_snapshot", "Restored script source code from snapshot history.")
            + "\n"
        )
        if self.document:
            self.document.script_content = restored_code

    def clear_console(self):
        """Xóa trắng nội dung Console."""
        self.msg_list.clear()

    # ------------------------------------------------- 0.8.12 tìm kiếm/thay thế

    def show_find_bar(self):
        """Mở thanh find/replace và đưa focus vào ô tìm (gi như Ctrl+F trong
        mọi editor: mo là go duoc luon, khong phai click them buoc)."""
        self.find_bar.show()
        self.find_bar.edit_find.setFocus()
        self.find_bar.edit_find.selectAll()

    def _active_editor(self) -> QPlainTextEdit:
        """Pane dang can soan thao - tim kiem chi tach dong nay, khong qua
        Console hay pane khac (hanh vi trung cua moi trinh so).

        Thu tu uu tien:
          1. Widget con cua ScriptView dang co focus va la QPlainTextEdit
             (nguoi dung dang go o dau thi tim o do - dung y nghia nhat).
          2. Tab Extensions dang chon (Script / Setup / Update / Tidyup / Subs).
          3. text_pane chinh (mac dinh an toan).
        """
        focus = self.focusWidget()
        if isinstance(focus, QPlainTextEdit):
            return focus
        # Khong dung currentWidget() vi no tra widget chua tab (extensions_tabs
        # la QTabWidget con, khong phai trinh so) - phai lot cap 2.
        top = self.script_tab_pane.currentIndex()
        if top == 1:
            sub = self.extensions_tabs.currentWidget()
            if isinstance(sub, QPlainTextEdit):
                return sub
        return self.text_pane

    def _find_flags(self, backward: bool):
        """Dich 2 checkbox cua thanh sang enum FindFlags cua Qt.

        QPlainTextEdit.find() dung QTextDocument.FindFlags (KHONG phai enum
        rieng cua QPlainTextEdit) - de sai o day se AttributeError luc chay.
        Khong can co quay vong: QPlainTextEdit.find() DA lap cuon tu nhien
        (gap cuoi document thi tim lai tu dau - theo tai lieu Qt), nen base =
        FindFlag(0) rong. Chi bat them 3 co that ton tai: Backward/Case/Words.
        (PyQt6 khong co lop FindFlags(số nhiều) tach roi - dung FindFlag(0))
        """
        flags = QTextDocument.FindFlag(0)
        if backward:
            flags |= QTextDocument.FindFlag.FindBackward
        if self.find_bar.check_case.isChecked():
            flags |= QTextDocument.FindFlag.FindCaseSensitively
        if self.find_bar.check_word.isChecked():
            flags |= QTextDocument.FindFlag.FindWholeWords
        return flags

    def _do_find(self, backward: bool = False) -> bool:
        """Tìm kết quả kế/lùi theo (F3/Shift+F3, nut ▶◀, Enter o tim).

        Mac dinh backward=False (tien) khop ky vong thoai mai: bam F3 lien tuc
        di xuong tep; FindReplaceBar phat dung huong theo nut bam. WrapAlong-
        Selection trong _find_flags lo phan cuon vong qua dau tep.
        Tra False khi khong thay - im lang, khong hop thoai bao loi (Qt).
        """
        term = self.find_bar.edit_find.text()
        if not term:
            return False
        return self._active_editor().find(term, self._find_flags(backward))

    def _do_replace_one(self, _advance: bool = True):
        """Thay ket qua dang chon roi buoc toi ket qua tiep theo.

        Dieu kien an toan: chi thay khi phan dang chon KHOP DUNG term tim
        kiem (khong phai chi co moi selection) - tranh vo tinh de khi con tro
        nam o doan khac. Sau khi thay van dung flow find() cua bar de buoc
        tiep, nen vong lap nut Replace khong bo sot/dem doi mot ket qua.
        """
        pane = self._active_editor()
        if pane.isReadOnly():
            return
        term = self.find_bar.edit_find.text()
        if not term:
            return
        cur = pane.textCursor()
        if cur.selectedText() == term:
            cur.insertText(self.find_bar.edit_replace.text() or "")
            pane.setTextCursor(cur)
        # Bước tới kết quả kế tiếp (tái sử dụng đúng flow find của bar).
        self._do_find(backward=False)

    def _do_replace_all(self):
        """Thay TOAN BO term trong pane dang hoat dong.

        Dung QTextDocument.find(term, position, flags) (KHONG phai
        QPlainTextEdit.find) vi ban cua QPlainTextEdit LUON quay vong (wrap):
        sau khi den cuoi van ban no lai nhay ve dau va trung lai cac ket qua da
        thay -> vong lap vo han khi repl chua term ("a"->"aa"). Ban cua
        QTextDocument tim TU VI TRI position tro di, tra cursor null khi het
        van ban, nen khong the quay vong. Moi lan chen xong, lay
        selectionStart() (vi TRI NGAY SAU chuoi vua chen) lam moc tim ke tiep,
        dam bao tien ve phia truoc va khong bo sot/khong double-count ket qua.
        """
        pane = self._active_editor()
        if pane.isReadOnly():
            return
        term = self.find_bar.edit_find.text()
        if not term:
            return
        from util.task_progress import TaskProgress

        repl = self.find_bar.edit_replace.text() or ""
        flags = self._find_flags(backward=False)
        doc = pane.document()
        plain = doc.toPlainText()
        count = 0
        canceled = False
        # Moc tim bat dau tu dau van ban; tang dan sau moi lan chen nen khong
        # quay vong. Dem chan phong xa du phong term rong bat thuong.
        search_from = 0
        limit = max(len(plain), 1) + 16
        est_total = max(
            1,
            plain.count(term)
            if self.find_bar.check_case.isChecked()
            else plain.lower().count(term.lower()),
        )

        # Gom toan bo phep thay vao 1 khoi editBlock (vua nhanh, vua Ctrl+Z / Cancel hoan tac gon)
        edit_cur = QTextCursor(doc)
        edit_cur.beginEditBlock()
        try:
            with TaskProgress(
                parent=self.window(),
                label=tr("ui.replacing", "Replacing text..."),
                total=est_total,
                threshold=200,
                cancel_text=tr("common.cancel", "Cancel"),
                title=tr("ui.replace_title", "Replace All"),
            ) as progress:
                while count < limit:
                    hit = doc.find(term, search_from, flags)
                    if hit.isNull():
                        break
                    if progress.tick():
                        canceled = True
                        break
                    hit.insertText(repl)          # thay the selection = ket qua tim duoc
                    search_from = hit.selectionStart()  # ngay sau chuoi vua chen
                    count += 1
        finally:
            edit_cur.endEditBlock()

        if canceled:
            if count > 0:
                pane.undo()
            ts = time.strftime("%Y-%m-%d %H:%M:%S")
            self.msg_list.appendPlainText(
                f"[{ts}] "
                + tr("ui.replace_canceled", "Replace All canceled.")
                + "\n"
            )
            return

        if count:
            # Dam bao pane hien dung vi tri sau cung (find cua document khong
            # doi cursor hien thi cua QPlainTextEdit).
            cur = pane.textCursor()
            cur.movePosition(QTextCursor.MoveOperation.End)
            pane.setTextCursor(cur)
            ts = time.strftime("%Y-%m-%d %H:%M:%S")
            # tr() tu format {n} tu kwargs theo ngon ngu dang chon (co che
            # 3-tang-fallback cua util/i18n.py.translate - kwargs chi ap khi
            # chuoi tim duoc co ngoac {}). Mac dinh tieng Anh nen du phong.
            self.msg_list.appendPlainText(
                f"[{ts}] " + tr("ui.replace_done",
                                "Replaced {n} occurrence(s)", n=count)
                + f": {term!r} -> {repl!r}\n")

    def open_font_chooser(self):
        """Mở hộp thoại chọn Font/Style/Size cho cả 5 trình so script.

        Ánh xạ FontAction trong ScriptView.java:417-434:
            FontChooser wnd = new FontChooser(null, LT("Font"), true);
            wnd.setFont(textPane.getFont());          // hiện font đang dùng
            wnd.setVisible(true);
            textPane.setFont(wnd.getFont());          // áp font mới
            lineList.fontChanged();                   // cột số dòng vẽ theo

        Ba khác biệt có chủ đích so với bản Java:
          1. Qt không có FontChooser trực tiếp -> QFontDialog (dialog chuẩn,
             có sẵn family/style/size và preview ngay trong dialog - ngang
             hoặc hơn FontChooser của JPAKMA về tiện ích dùng thử).
          2. JPAKMA chỉ áp font cho textPane chính; ở đây áp cho CẢ 5 pane
             (Script + 4 tab Extensions) vì chúng là một bộ editor nhất quán.
          3. Font được lưu QSettings: đóng mở app vẫn giữ (JPAKMA không lưu,
             đây là nâng thêm - cùng kiểu 'nhớ font giữa các lần chạy').
        Cột số dòng của LineNumberedPlainTextEdit tự thích ứng khi font đổi
        (diện tích ký tự '9' tính lại trong line_number_area_width) - dòng
        'lineList.fontChanged()' bên Java không cần sao chép thực.
        """
        start = self.text_pane.font()
        font, ok = QFontDialog.getFont(
            start, self, tr("ui.font_title", "Font"),
            QFontDialog.FontDialogOption.DontUseNativeDialog,
        )
        if not ok:
            return  # người dùng hủy: giữ nguyên font cũ, không lưu gì cả
        # Kiểm tra font thật sự hợp lệ (family không rỗng) trước khi áp -
        # phòng trường hợp QFontDialog trả giá trị đặc biệt trên một số platform.
        if not font.family():
            return
        for pane in (self.text_pane, self.txt_setup, self.txt_update,
                     self.txt_tidyup, self.txt_subroutines):
            pane.setFont(font)
        QSettings("PAKMA", "PyPAKMA_2").setValue(_FONT_SETTINGS_KEY, font)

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
        if self.script_tab_pane.currentIndex() != 0:
            self.script_tab_pane.setCurrentIndex(0)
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
        self._presentation_mode = bool(mode)
        self._apply_lock_state()

    def retranslate_ui(self):
        """Dich lai toan bo chuoi cua ScriptView khi ngon ngu thay doi (hot-switch).

        Duoc I18nManager goi tu dong qua register_retranslate_target() o __init__.
        Nhai lai tab / placeholder / nhan nut / tooltip / nhan Console theo tr().
        """
        # --- Tab chinh Script & Extensions ---
        self.script_tab_pane.setTabText(0, tr("ui.script_inner", "Script"))
        self.script_tab_pane.setTabText(1, tr("ui.extensions", "Extensions"))

        # --- 4 tab con Extensions ---
        self.extensions_tabs.setTabText(0, tr("ui.ext_setup", "Setup Animation"))
        self.extensions_tabs.setTabText(1, tr("ui.ext_update", "Update Animation"))
        self.extensions_tabs.setTabText(2, tr("ui.ext_tidyup", "Tidy Up Animation"))
        self.extensions_tabs.setTabText(3, tr("ui.ext_subs", "Subroutines"))

        # --- Placeholder cua cac trinh soan thao ---
        self.text_pane.setPlaceholderText(tr("ui.ph_script", "// Enter PASCL script here..."))
        self.txt_setup.setPlaceholderText(tr("ui.ph_setup", "// Setup Animation code..."))
        self.txt_update.setPlaceholderText(tr("ui.ph_update", "// Update Animation code..."))
        self.txt_tidyup.setPlaceholderText(tr("ui.ph_tidyup", "// Tidy Up Animation code..."))
        self.txt_subroutines.setPlaceholderText(tr("ui.ph_subs", "// Subroutines code..."))
        self.msg_list.setPlaceholderText(tr("ui.ph_console", "Console Output / Compilation Messages..."))

        # --- nhan Console & cac nut thao tac ---
        self.lbl_console.setText(tr("ui.console_label", "Console Output & Compilation:"))
        self.btn_quick_compile.setText(tr("ui.btn_quick_compile", "Compile (F8)"))
        self.btn_quick_compile.setToolTip(tr("ui.btn_quick_compile_tip", "Compile current PASCL script to AST [F8]"))
        self.btn_history.setText(tr("ui.btn_history", "History & Log..."))
        self.btn_history.setToolTip(tr("ui.btn_history_tip", "Review compilation history, compare Diff and restore source code"))
        self.btn_restore_last_valid.setText(tr("script.btn_restore_valid", "Restore"))
        self.btn_restore_last_valid.setToolTip(
            tr(
                "script.tip_restore_valid",
                "Restore the last working script snapshot (or initial script) if edits caused syntax errors",
            )
        )
        self.btn_font.setText(tr("ui.btn_font", "Font..."))
        self.btn_font.setToolTip(tr("ui.btn_font_tip", "Choose font, style and size for the script editors"))
        self.btn_clear_console.setText(tr("ui.btn_clear_console", "Clear"))
        self.btn_clear_console.setToolTip(tr("ui.btn_clear_console_tip", "Clear the message console"))
        self.btn_insert_snippet.setText(tr("script.btn_open_snippets", "Insert Snippet..."))
        self.lbl_ext_hint.setText(
            tr(
                "script.ext_bar_hint",
                "Pull the current active code for this extension tab to edit it directly without manual copying.",
            )
        )
        self.btn_get_current_code.setText(
            tr("script.btn_get_current_code", "Get current code")
        )
        self.btn_get_current_code.setToolTip(
            tr(
                "script.tip_get_current_code",
                "Load the current generated PASCL code for the active Extensions sub-tab (including widget onChange handlers in Subroutines).",
            )
        )
        self._apply_lock_state()
        # 0.8.12: thanh find/replace là con của ScriptView, I18nManager không
        # tự quét tới - phải nối tay retranslate mỗi khi ngôn ngữ đổi.
        self.find_bar.retranslate_ui()
