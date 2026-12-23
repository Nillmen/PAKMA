"""
Widget dung chung cho 4 o Extensions PASCL (Setup Animation, Update Animation,
Tidy Up Animation, Subroutines) gan vao ProjectOptionsDialog (chi doc + dieu huong
sang Settings / tab Script) va bo loc ReadOnlyScriptRedirectFilter dung chung
cho ca Extensions lan Event script trong Properties.
"""
from __future__ import annotations

from PyQt6 import sip
from PyQt6.QtCore import QEvent, QObject, Qt
from PyQt6.QtGui import QFont, QKeySequence
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from gui.input.pascl_highlighter import PasclHighlighter
from util.app_settings import AppSettings
from util.constants import (
    ATTR_SETUP_SCRIPT,
    ATTR_SUBS_SCRIPT,
    ATTR_TIDYUP_SCRIPT,
    ATTR_UPDATE_SCRIPT,
)
from util.i18n import tr

_EXTENSION_ATTRS = (
    ATTR_SETUP_SCRIPT,
    ATTR_UPDATE_SCRIPT,
    ATTR_TIDYUP_SCRIPT,
    ATTR_SUBS_SCRIPT,
)

_EDIT_KEYS = {
    Qt.Key.Key_Backspace,
    Qt.Key.Key_Delete,
    Qt.Key.Key_Return,
    Qt.Key.Key_Enter,
    Qt.Key.Key_Space,
}


class ReadOnlyScriptRedirectFilter(QObject):
    """Chan thao tac sua truc tiep tren o ma PASCL chi doc va huong dan
    nguoi dung bat 'Show Script tab' trong Settings de sua tai tab Script."""

    def __init__(self, editor: QPlainTextEdit, parent_widget: QWidget):
        super().__init__(editor)
        self._editor = editor
        self._parent_widget = parent_widget
        self._showing = False

    def eventFilter(self, watched, event):
        etype = event.type()
        if etype not in (QEvent.Type.MouseButtonPress, QEvent.Type.KeyPress):
            return False
        if self._editor is None or sip.isdeleted(self._editor):
            return False
        if not self._editor.isReadOnly() or not self._editor.isEnabled():
            return False

        if watched is self._editor.viewport() and etype == QEvent.Type.MouseButtonPress:
            if event.button() == Qt.MouseButton.LeftButton:
                self.show_redirect_notice()
                return True
        elif watched is self._editor and etype == QEvent.Type.KeyPress:
            if self._is_edit_key_event(event):
                self.show_redirect_notice()
                return True
        return False

    @staticmethod
    def _is_edit_key_event(event) -> bool:
        """Phan biet phim nham chinh sua (chan + hien thong bao) voi phim doc/sao chep."""
        if (
            event.matches(QKeySequence.StandardKey.Copy)
            or event.matches(QKeySequence.StandardKey.SelectAll)
        ):
            return False
        if (
            event.matches(QKeySequence.StandardKey.Paste)
            or event.matches(QKeySequence.StandardKey.Cut)
            or event.matches(QKeySequence.StandardKey.Undo)
            or event.matches(QKeySequence.StandardKey.Redo)
        ):
            return True
        key = event.key()
        if key in _EDIT_KEYS:
            return True
        mods = event.modifiers()
        if mods & (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.AltModifier):
            return False
        text = event.text() or ""
        return bool(text and any(ch.isprintable() for ch in text))

    def show_redirect_notice(self) -> None:
        """Hien hop thoai thong bao chi doc va tuy chon mo nhanh Settings."""
        if self._showing:
            return
        self._showing = True
        try:
            parent = self._parent_widget or self._editor
            show_tab = AppSettings.get_instance().show_script_tab()
            box = QMessageBox(parent)
            box.setIcon(QMessageBox.Icon.Information)
            box.setWindowTitle(
                tr("script.readonly_redirect_title", "Read-only PASCL Script")
            )
            btn_settings = None
            if not show_tab:
                box.setText(
                    tr(
                        "script.readonly_redirect_enable_settings",
                        "This PASCL script is view-only here.\n\n"
                        "To edit it, open Settings, enable 'Show Script tab', "
                        "then switch to the Script tab and click 'Enable editing'.",
                    )
                )
                btn_settings = box.addButton(
                    tr("script.btn_open_settings", "Open Settings..."),
                    QMessageBox.ButtonRole.ActionRole,
                )
            else:
                box.setText(
                    tr(
                        "script.readonly_redirect_goto_tab",
                        "This PASCL script is view-only here.\n\n"
                        "Please switch to the Script tab in the main window and "
                        "click 'Enable editing' to modify it.",
                    )
                )
            btn_ok = box.addButton(QMessageBox.StandardButton.Ok)
            box.setDefaultButton(btn_ok)
            box.exec()
            if btn_settings is not None and box.clickedButton() is btn_settings:
                self._open_settings_dialog(parent)
        finally:
            self._showing = False

    @staticmethod
    def _open_settings_dialog(parent: QWidget) -> None:
        from gui.dlg.settings_dialog import SettingsDialog

        dlg = SettingsDialog(parent=parent)
        dlg.exec()


def install_readonly_script_redirect(
    editor: QPlainTextEdit,
    parent_widget: QWidget,
    *,
    read_only: bool = True,
) -> ReadOnlyScriptRedirectFilter:
    """Gan che do chi doc kem bo loc dieu huong sang Settings / tab Script."""
    if read_only:
        editor.setReadOnly(True)
    existing = getattr(editor, "_readonly_redirect_filter", None)
    if isinstance(existing, ReadOnlyScriptRedirectFilter):
        return existing
    flt = ReadOnlyScriptRedirectFilter(editor, parent_widget)
    editor.installEventFilter(flt)
    editor.viewport().installEventFilter(flt)
    editor._readonly_redirect_filter = flt
    return flt


class ExtensionsEditorWidget(QWidget):
    """Trinh xem chi doc 4 khoi mo rong PASCL gan voi SettingsModel."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(6)

        # Banner Legacy dung chung kieu #LegacyScriptBanner trong dialog.qss
        self.legacy_banner = QFrame(self)
        self.legacy_banner.setObjectName("LegacyScriptBanner")
        hl_leg = QHBoxLayout(self.legacy_banner)
        hl_leg.setContentsMargins(8, 6, 8, 6)
        hl_leg.setSpacing(8)
        self.lbl_legacy_warn = QLabel(
            tr(
                "projopt.ext_legacy_warning",
                "Legacy PASCL extensions (view-only). To edit, enable 'Show Script tab' in Settings and use the Script tab.",
            ),
            self.legacy_banner,
        )
        self.lbl_legacy_warn.setWordWrap(True)
        self.btn_clear_legacy = QPushButton(
            tr("projopt.ext_clear_legacy", "Clear extensions"),
            self.legacy_banner,
        )
        self.btn_clear_legacy.clicked.connect(self._on_clear_extensions)
        hl_leg.addWidget(self.lbl_legacy_warn, 1)
        hl_leg.addWidget(self.btn_clear_legacy, 0)
        self.legacy_banner.setVisible(False)
        layout.addWidget(self.legacy_banner)

        self.tabs = QTabWidget(self)
        font = QFont("Consolas", 9)

        self.txt_setup = self._make_editor(font, tr("ui.ph_setup", "// Setup Animation code..."))
        self.txt_update = self._make_editor(font, tr("ui.ph_update", "// Update Animation code..."))
        self.txt_tidyup = self._make_editor(font, tr("ui.ph_tidyup", "// Tidy Up Animation code..."))
        self.txt_subs = self._make_editor(font, tr("ui.ph_subs", "// Subroutines code..."))

        self.tabs.addTab(self.txt_setup, tr("ui.ext_setup", "Setup Animation"))
        self.tabs.addTab(self.txt_update, tr("ui.ext_update", "Update Animation"))
        self.tabs.addTab(self.txt_tidyup, tr("ui.ext_tidyup", "Tidy Up Animation"))
        self.tabs.addTab(self.txt_subs, tr("ui.ext_subs", "Subroutines"))

        editors = (self.txt_setup, self.txt_update, self.txt_tidyup, self.txt_subs)
        self._highlighters = [PasclHighlighter(ed.document()) for ed in editors]
        self._redirect_filters = [
            install_readonly_script_redirect(ed, self, read_only=True)
            for ed in editors
        ]

        layout.addWidget(self.tabs, 1)

        self.lbl_status = QLabel("", self)
        self.lbl_status.setObjectName("eventScriptStatus")
        self.lbl_status.setWordWrap(True)
        self.lbl_status.setVisible(False)
        layout.addWidget(self.lbl_status)
        self._cleared_legacy = False

    @property
    def was_cleared(self) -> bool:
        return self._cleared_legacy

    @staticmethod
    def _make_editor(font: QFont, placeholder: str) -> QPlainTextEdit:
        ed = QPlainTextEdit()
        ed.setFont(font)
        ed.setPlaceholderText(placeholder)
        ed.setMinimumHeight(140)
        ed.setReadOnly(True)
        ed.setTabChangesFocus(True)
        return ed

    @staticmethod
    def has_extensions(settings) -> bool:
        """True neu SettingsModel co it nhat mot khoi ma Extensions khac rong."""
        if settings is None or not hasattr(settings, "get"):
            return False
        return any(bool(str(settings.get(k, "") or "").strip()) for k in _EXTENSION_ATTRS)

    def _editors_with_keys(self):
        return (
            (self.txt_setup, ATTR_SETUP_SCRIPT),
            (self.txt_update, ATTR_UPDATE_SCRIPT),
            (self.txt_tidyup, ATTR_TIDYUP_SCRIPT),
            (self.txt_subs, ATTR_SUBS_SCRIPT),
        )

    def _on_clear_extensions(self) -> None:
        """Xoa sach ca 4 o Extensions de chuyen han sang No-code (luu khi bam OK)."""
        for ed, _key in self._editors_with_keys():
            ed.setPlainText("")
        self._cleared_legacy = True
        self.legacy_banner.setVisible(False)
        self.lbl_status.setText(
            tr("projopt.ext_legacy_cleared", "Legacy extensions cleared. Click OK to save.")
        )
        self.lbl_status.setProperty("statusState", "ok")
        st = self.lbl_status.style()
        if st is not None:
            st.unpolish(self.lbl_status)
            st.polish(self.lbl_status)
        self.lbl_status.setVisible(True)

    def load_from_model(self, settings) -> None:
        if settings is None:
            return
        self._cleared_legacy = False
        first_non_empty = -1
        for idx, (ed, key) in enumerate(self._editors_with_keys()):
            val = str(settings.get(key, "") or "")
            ed.setPlainText(val)
            if first_non_empty < 0 and val.strip():
                first_non_empty = idx
        self.legacy_banner.setVisible(first_non_empty >= 0)
        self.lbl_status.setText("")
        self.lbl_status.setVisible(False)
        if first_non_empty >= 0:
            self.tabs.setCurrentIndex(first_non_empty)

    def save_to_model(self, settings) -> None:
        if settings is None:
            return
        for ed, key in self._editors_with_keys():
            settings.put(key, ed.toPlainText())
