from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QSplitter, QTabWidget, 
                              QPlainTextEdit)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from util.constants import (SCRIPT_FONT_FAMILY, SCRIPT_FONT_SIZE,
                            CONSOLE_FONT_FAMILY, CONSOLE_FONT_SIZE,
                            SCRIPT_SPLITTER_SIZES)


class ScriptView(QWidget):
    """
    Ánh xạ từ ScriptView.java (Tab Script).
    Bao gồm Splitter dọc, Tab Script & Extensions, và Console phía dưới.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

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

        # ========== PHẦN DƯỚI: Console (MessageList) ==========
        self.msg_list = QPlainTextEdit()
        self.msg_list.setObjectName("ConsoleOutput")
        self.msg_list.setReadOnly(True)
        self.msg_list.setFont(console_font)
        self.msg_list.setPlaceholderText("Console Output / Compilation Messages...")

        splitter.addWidget(self.msg_list)
        splitter.setSizes(SCRIPT_SPLITTER_SIZES)

    def set_document(self, doc):
        """Nạp nội dung kịch bản PASCL và các tab mở rộng Extensions từ Document."""
        if not doc:
            self.text_pane.setPlainText("")
            self.txt_setup.setPlainText("")
            self.txt_update.setPlainText("")
            self.txt_tidyup.setPlainText("")
            self.txt_subroutines.setPlainText("")
            return

        if hasattr(doc, "script_content"):
            self.text_pane.setPlainText(doc.script_content or "")
        if hasattr(doc, "settings") and doc.settings:
            self.txt_setup.setPlainText(doc.settings.setup_script or "")
            self.txt_update.setPlainText(doc.settings.update_script or "")
            self.txt_tidyup.setPlainText(doc.settings.tidyup_script or "")
            self.txt_subroutines.setPlainText(doc.settings.subs_script or "")
