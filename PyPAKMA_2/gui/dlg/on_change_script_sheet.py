"""
Ánh xạ từ OnChangeScriptSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab soạn thảo Kịch bản Sự kiện (Event script) thực thi khi widget tương tác thay đổi giá trị
(như khi bấm Button, kéo Scrollbar, chọn Option).
"""
from PyQt6.QtWidgets import QVBoxLayout, QLabel, QPlainTextEdit
from PyQt6.QtGui import QFont
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.i18n import tr
from util.constants import TAB_EVENT_SCRIPT

ATTR_ONCHANGE_SCRIPT = "script"


class OnChangeScriptSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Kịch bản sự kiện (Ánh xạ 1:1 từ OnChangeScriptSheet.java).
    Quản lý mã kịch bản PASCL được kích hoạt khi trạng thái/giá trị widget thay đổi.
    """

    def __init__(self, owner=None, title: str = TAB_EVENT_SCRIPT, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        box = self.create_sub_panel(title)
        vbox = QVBoxLayout(box)
        vbox.setContentsMargins(10, 14, 10, 10)
        vbox.setSpacing(6)

        lbl = QLabel(tr('dialog.script_evt_hint', "PASCL script code executed when an event occurs:"), box)
        vbox.addWidget(lbl)

        self.edit_script = QPlainTextEdit(box)
        self.edit_script.setFont(QFont("Consolas", 10))
        self.edit_script.setPlaceholderText(tr('dialog.script_evt_placeholder', "// Enter PASCL script code here...\n// Example:\n// x := 10;\n// StartAnimation;"))
        vbox.addWidget(self.edit_script)

        layout.addWidget(box)

        # Đăng ký ô script để bật Input Assistant (khớp OnChangeScriptSheet.java
        # trong JPAKMA gốc - vốn kế thừa PropertyDialogSheetIA)
        self.register_input_target(self.edit_script)

    def load_properties(self, model: WidgetModel):
        script_val = model.get_string(ATTR_ONCHANGE_SCRIPT, "")
        self.edit_script.setPlainText(script_val)

    def save_properties(self, model: WidgetModel):
        s = self.edit_script.toPlainText().strip()
        if s:
            model.put(ATTR_ONCHANGE_SCRIPT, s)
        else:
            model.remove(ATTR_ONCHANGE_SCRIPT)
