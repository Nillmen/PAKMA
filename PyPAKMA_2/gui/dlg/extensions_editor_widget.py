"""
Widget dung chung cho 4 o Extensions PASCL (SetupAnimation, UpdateAnimation,
TidyupAnimation, Subroutines) de gan vao ProjectOptionsDialog (Phan B6 / P4).
"""
from __future__ import annotations

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QPlainTextEdit, QTabWidget, QVBoxLayout, QWidget

from gui.input.pascl_highlighter import PasclHighlighter
from util.constants import (
    ATTR_SETUP_SCRIPT,
    ATTR_SUBS_SCRIPT,
    ATTR_TIDYUP_SCRIPT,
    ATTR_UPDATE_SCRIPT,
)
from util.i18n import tr


class ExtensionsEditorWidget(QWidget):
    """Trinh soan 4 khoi mo rong PASCL gan voi SettingsModel."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(4)

        self.tabs = QTabWidget(self)
        font = QFont("Consolas", 9)

        self.txt_setup = self._make_editor(font, tr("ui.ph_setup", "// SetupAnimation code..."))
        self.txt_update = self._make_editor(font, tr("ui.ph_update", "// UpdateAnimation code..."))
        self.txt_tidyup = self._make_editor(font, tr("ui.ph_tidyup", "// TidyupAnimation code..."))
        self.txt_subs = self._make_editor(font, tr("ui.ph_subs", "// Subroutines code..."))

        self.tabs.addTab(self.txt_setup, tr("ui.ext_setup", "SetupAnimation"))
        self.tabs.addTab(self.txt_update, tr("ui.ext_update", "UpdateAnimation"))
        self.tabs.addTab(self.txt_tidyup, tr("ui.ext_tidyup", "TidyupAnimation"))
        self.tabs.addTab(self.txt_subs, tr("ui.ext_subs", "Subroutines"))

        self._highlighters = [
            PasclHighlighter(ed.document())
            for ed in (self.txt_setup, self.txt_update, self.txt_tidyup, self.txt_subs)
        ]

        layout.addWidget(self.tabs, 1)

    @staticmethod
    def _make_editor(font: QFont, placeholder: str) -> QPlainTextEdit:
        ed = QPlainTextEdit()
        ed.setFont(font)
        ed.setPlaceholderText(placeholder)
        ed.setMinimumHeight(140)
        return ed

    def load_from_model(self, settings) -> None:
        if settings is None:
            return
        self.txt_setup.setPlainText(str(settings.get(ATTR_SETUP_SCRIPT, "") or ""))
        self.txt_update.setPlainText(str(settings.get(ATTR_UPDATE_SCRIPT, "") or ""))
        self.txt_tidyup.setPlainText(str(settings.get(ATTR_TIDYUP_SCRIPT, "") or ""))
        self.txt_subs.setPlainText(str(settings.get(ATTR_SUBS_SCRIPT, "") or ""))

    def save_to_model(self, settings) -> None:
        if settings is None:
            return
        settings.put(ATTR_SETUP_SCRIPT, self.txt_setup.toPlainText())
        settings.put(ATTR_UPDATE_SCRIPT, self.txt_update.toPlainText())
        settings.put(ATTR_TIDYUP_SCRIPT, self.txt_tidyup.toPlainText())
        settings.put(ATTR_SUBS_SCRIPT, self.txt_subs.toPlainText())
