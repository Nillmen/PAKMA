"""
Ánh xạ từ ButtonGroupSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Danh sách tùy chọn (Options) cho ChoiceWidget và OptionWidget.
"""
from typing import List
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QListWidget, QListWidgetItem, QGroupBox
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import TAB_BUTTON_GROUP, ATTR_BUTTON
from util.i18n import tr


class ButtonGroupSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Danh sách nhóm tùy chọn (Ánh xạ 1:1 từ ButtonGroupSheet.java).
    Quản lý danh sách các mục lựa chọn (button0, button1...) cho Radio Buttons / Checkboxes.
    """
    def __init__(self, owner=None, title: str = TAB_BUTTON_GROUP, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # 1. Khung Danh sách tùy chọn (Options List)
        box_list = self.create_sub_panel(tr('dialog.bg_grp_items', "Options List"))
        h_box = QHBoxLayout(box_list)
        h_box.setContentsMargins(12, 16, 12, 12)
        h_box.setSpacing(10)

        self.list_widget = QListWidget(box_list)
        self.list_widget.currentRowChanged.connect(self._on_row_changed)
        h_box.addWidget(self.list_widget, 1)

        # Hàng nút thao tác bên phải
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(6)

        self.btn_add = QPushButton(tr('dialog.bg_btn_add', "+ Add item"), box_list)
        self.btn_add.clicked.connect(self._on_add_item)
        btn_layout.addWidget(self.btn_add)

        self.btn_remove = QPushButton(tr('dialog.bg_btn_remove', "- Remove item"), box_list)
        self.btn_remove.clicked.connect(self._on_remove_item)
        btn_layout.addWidget(self.btn_remove)

        self.btn_up = QPushButton(tr('dialog.bg_btn_up', "\u25b2 Up"), box_list)
        self.btn_up.clicked.connect(self._on_move_up)
        btn_layout.addWidget(self.btn_up)

        self.btn_down = QPushButton(tr('dialog.bg_btn_down', "\u25bc Down"), box_list)
        self.btn_down.clicked.connect(self._on_move_down)
        btn_layout.addWidget(self.btn_down)

        btn_layout.addStretch()
        h_box.addLayout(btn_layout)

        layout.addWidget(box_list)

        # 2. Khung Chỉnh sửa nội dung mục đang chọn
        box_edit = self.create_sub_panel(tr('dialog.bg_grp_edit', "Selected Option Content"))
        v_edit = QVBoxLayout(box_edit)
        v_edit.setContentsMargins(12, 16, 12, 12)
        v_edit.setSpacing(8)

        v_edit.addWidget(QLabel(tr('dialog.bg_lbl_item_text', "Option label:"), box_edit))
        self.edit_text = QLineEdit(box_edit)
        self.edit_text.textChanged.connect(self._on_text_edited)
        v_edit.addWidget(self.edit_text)

        layout.addWidget(box_edit)
        layout.addStretch()

    def _on_row_changed(self, row: int):
        if row >= 0 and row < self.list_widget.count():
            item = self.list_widget.item(row)
            self.edit_text.blockSignals(True)
            self.edit_text.setText(item.text())
            self.edit_text.blockSignals(False)
            self.edit_text.setEnabled(True)
        else:
            self.edit_text.blockSignals(True)
            self.edit_text.clear()
            self.edit_text.blockSignals(False)
            self.edit_text.setEnabled(False)

    def _on_text_edited(self, new_text: str):
        row = self.list_widget.currentRow()
        if 0 <= row < self.list_widget.count():
            item = self.list_widget.item(row)
            item.setText(new_text)

    def _on_add_item(self):
        idx = self.list_widget.count() + 1
        new_name = f"Option {idx}"
        item = QListWidgetItem(new_name)
        self.list_widget.addItem(item)
        self.list_widget.setCurrentItem(item)

    def _on_remove_item(self):
        row = self.list_widget.currentRow()
        if 0 <= row < self.list_widget.count():
            if self.list_widget.count() > 1:
                self.list_widget.takeItem(row)
                new_row = max(0, min(row, self.list_widget.count() - 1))
                self.list_widget.setCurrentRow(new_row)

    def _on_move_up(self):
        row = self.list_widget.currentRow()
        if row > 0:
            item = self.list_widget.takeItem(row)
            self.list_widget.insertItem(row - 1, item)
            self.list_widget.setCurrentRow(row - 1)

    def _on_move_down(self):
        row = self.list_widget.currentRow()
        if 0 <= row < self.list_widget.count() - 1:
            item = self.list_widget.takeItem(row)
            self.list_widget.insertItem(row + 1, item)
            self.list_widget.setCurrentRow(row + 1)

    def load_properties(self, model: WidgetModel):
        self.list_widget.clear()
        i = 0
        while True:
            key = f"{ATTR_BUTTON}{i}"
            val = model.get(key)
            if val is not None:
                self.list_widget.addItem(str(val))
                i += 1
            else:
                break

        if self.list_widget.count() == 0:
            self.list_widget.addItem("Option 1")
            self.list_widget.addItem("Option 2")
            self.list_widget.addItem("Option 3")

        self.list_widget.setCurrentRow(0)

    def save_properties(self, model: WidgetModel):
        # 1. Xóa các key cũ
        i = 0
        while True:
            key = f"{ATTR_BUTTON}{i}"
            if model.contains(key):
                model.remove(key)
                i += 1
            else:
                break

        # 2. Ghi lại các key mới
        for idx in range(self.list_widget.count()):
            item = self.list_widget.item(idx)
            text = item.text().strip() if item else f"Option {idx + 1}"
            model.put(f"{ATTR_BUTTON}{idx}", text)
