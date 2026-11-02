"""
Ánh xạ từ ButtonDialogSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Thuộc tính Nút bấm: Nhãn hiển thị (Label) và Biểu tượng (Choose icon...).
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit,
    QPushButton, QGroupBox
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.util import file_dialog
from model.widget_model import WidgetModel
from util.constants import ATTR_TEXT, TAB_PROPERTIES, ATTR_ICON
from util.i18n import tr


class ButtonDialogSheet(PropertyDialogSheet):
    """
    Tab thuộc tính cho ButtonWidget (Ánh xạ 1:1 từ ButtonDialogSheet.java).
    Quản lý Label (chữ trên nút) và Icon File (tập tin hình ảnh biểu tượng).
    """

    def __init__(self, owner=None, title: str = TAB_PROPERTIES, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # Khung Thuộc tính Nút (Sub-panel Button Properties)
        box_prop = self.create_sub_panel(title)
        grid = QGridLayout(box_prop)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(10)

        # 1. Nhãn nút (Label)
        lbl_text = QLabel(tr('dialog.btn_lbl_label', "Label:"), box_prop)
        self.edit_text = QLineEdit(box_prop)
        self.edit_text.setPlaceholderText(tr('dialog.ph_button_label', "Button name or label..."))
        grid.addWidget(lbl_text, 0, 0)
        grid.addWidget(self.edit_text, 0, 1)

        # 2. Biểu tượng (Icon file)
        self.btn_choose_icon = QPushButton(tr('dialog.btn_choose_icon', "Choose icon..."), box_prop)
        self.btn_choose_icon.clicked.connect(self._on_choose_icon)
        grid.addWidget(self.btn_choose_icon, 1, 0)

        self.edit_icon = QLineEdit(box_prop)
        self.edit_icon.setPlaceholderText(tr('dialog.ph_icon_path', "Icon image path (optional)..."))
        grid.addWidget(self.edit_icon, 1, 1)

        layout.addWidget(box_prop)
        layout.addStretch()

    def _on_choose_icon(self):
        file_path, _ = file_dialog.get_open_file_name(
            self,
            tr('dialog.choose_icon_file', "Choose icon file"),
            "Image Files (*.png *.jpg *.jpeg *.gif *.bmp *.svg);;All Files (*)",
            hint=self.edit_icon.text().strip()
        )
        if file_path:
            self.edit_icon.setText(file_path)

    def load_properties(self, model: WidgetModel):
        text_val = model.get_string(ATTR_TEXT, "")
        self.edit_text.setText(text_val)

        icon_val = model.get_string(ATTR_ICON, "")
        self.edit_icon.setText(icon_val)

    def save_properties(self, model: WidgetModel):
        text_val = self.edit_text.text().strip()
        model.put(ATTR_TEXT, text_val)

        icon_val = self.edit_icon.text().strip()
        if icon_val:
            model.put(ATTR_ICON, icon_val)
        else:
            model.remove(ATTR_ICON)
