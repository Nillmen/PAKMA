"""
Ánh xạ từ TextSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Nội dung chữ và Chế độ kịch bản động (Script mode: text-script).
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QCheckBox, QGroupBox
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    TAB_TEXT, LBL_TEXT_CONTENT, LBL_SCRIPT_MODE,
    ATTR_TEXT, ATTR_TEXT_SCRIPT, ATTR_TEXT_TERM
)
from util.i18n import tr


class TextSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Văn bản (Ánh xạ 1:1 từ TextSheet.java).
    """
    def __init__(self, owner=None, title: str = TAB_TEXT, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        box_text = self.create_sub_panel(tr('dialog.grp_text', TAB_TEXT))
        v_box = QVBoxLayout(box_text)
        v_box.setContentsMargins(12, 16, 12, 12)
        v_box.setSpacing(10)

        lbl = QLabel(tr('dialog.text_content', LBL_TEXT_CONTENT), box_text)
        v_box.addWidget(lbl)

        self.edit_text = QLineEdit(box_text)
        self.edit_text.setPlaceholderText(tr('dialog.ph_text', "Enter text or expression..."))
        v_box.addWidget(self.edit_text)

        self.chk_script = QCheckBox(tr('dialog.script_mode', LBL_SCRIPT_MODE), box_text)
        v_box.addWidget(self.chk_script)

        layout.addWidget(box_text)
        layout.addStretch()

    def load_properties(self, model: WidgetModel):
        script_text = model.get_string(ATTR_TEXT_SCRIPT, "") or model.get_string(ATTR_TEXT_TERM, "")
        if script_text:
            self.edit_text.setText(script_text)
            self.chk_script.setChecked(True)
        else:
            normal_text = model.get_string(ATTR_TEXT, "")
            self.edit_text.setText(normal_text)
            self.chk_script.setChecked(False)

    def save_properties(self, model: WidgetModel):
        val = self.edit_text.text()
        if self.chk_script.isChecked():
            model.put(ATTR_TEXT_SCRIPT, val)
            model.put(ATTR_TEXT_TERM, val)
            # Giữ thuộc tính text tương thích
            if not model.get(ATTR_TEXT):
                model.put(ATTR_TEXT, val)
        else:
            model.put(ATTR_TEXT, val)
            model.remove(ATTR_TEXT_SCRIPT)
            model.remove(ATTR_TEXT_TERM)

