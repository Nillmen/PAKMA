"""
Ánh xạ từ ButtonGroupSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Danh sách tùy chọn (Options) cho ChoiceWidget và OptionWidget:
  - nhãn từng mục (`button<i>`)
  - màu chữ từng mục (`color<i>`, khớp JPAKMA ButtonGroupSheet)
  - trạng thái chọn ban đầu (`value`: chỉ số 1-based cho ChoiceWidget hoặc bitmask cho OptionWidget)
"""
from typing import Optional
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QIcon, QPixmap
from PyQt6.QtWidgets import (
    QCheckBox, QColorDialog, QHBoxLayout, QLabel, QLineEdit,
    QListWidget, QListWidgetItem, QPushButton, QVBoxLayout,
)

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.util.color_codec import get_color
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_BUTTON, ATTR_VALUE, CHOICE_COLOR_TEXT, TAB_BUTTON_GROUP,
)
from util.i18n import tr

_ROLE_COLOR = int(Qt.ItemDataRole.UserRole)
_ROLE_SELECTED = int(Qt.ItemDataRole.UserRole) + 1


class ButtonGroupSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Danh sách nhóm tùy chọn (Ánh xạ 1:1 từ ButtonGroupSheet.java).
    Quản lý danh sách các mục lựa chọn (button0, button1...), màu chữ từng mục (color0, color1...)
    và giá trị chọn ban đầu (value) cho Radio Buttons / Checkboxes.
    """
    def __init__(self, owner=None, title: str = TAB_BUTTON_GROUP, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)
        self._syncing_row = False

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

        # 2. Khung Chỉnh sửa nội dung, màu chữ và chọn mặc định cho mục đang chọn
        box_edit = self.create_sub_panel(tr('dialog.bg_grp_edit', "Selected Option Content"))
        v_edit = QVBoxLayout(box_edit)
        v_edit.setContentsMargins(12, 16, 12, 12)
        v_edit.setSpacing(8)

        v_edit.addWidget(QLabel(tr('dialog.bg_lbl_item_text', "Option label:"), box_edit))
        self.edit_text = QLineEdit(box_edit)
        self.edit_text.textChanged.connect(self._on_text_edited)
        v_edit.addWidget(self.edit_text)

        row_style = QHBoxLayout()
        row_style.setContentsMargins(0, 0, 0, 0)
        row_style.setSpacing(8)
        row_style.addWidget(QLabel(tr('sheets.bg_item_color', "Text color:"), box_edit))
        self.btn_item_color = QPushButton("", box_edit)
        self.btn_item_color.setFixedSize(48, 22)
        self.btn_item_color.clicked.connect(self._on_pick_item_color)
        row_style.addWidget(self.btn_item_color)
        self.btn_reset_color = QPushButton(tr('sheets.bg_reset_color', "Default"), box_edit)
        self.btn_reset_color.clicked.connect(self._on_reset_item_color)
        row_style.addWidget(self.btn_reset_color)
        row_style.addStretch(1)
        v_edit.addLayout(row_style)

        self.chk_selected = QCheckBox(
            tr('sheets.bg_selected_default', "Selected initially"), box_edit
        )
        self.chk_selected.toggled.connect(self._on_selected_toggled)
        v_edit.addWidget(self.chk_selected)

        layout.addWidget(box_edit)
        layout.addStretch()

    def _is_multi_select(self) -> bool:
        """True nếu widget là OptionWidget (bitmask nhiều lựa chọn), False nếu ChoiceWidget (radio 1 lựa chọn)."""
        widget = getattr(self.owner, "widget", None) if self.owner else None
        if widget is not None:
            return "option" in type(widget).__name__.lower()
        return False

    @staticmethod
    def _swatch_icon(color: QColor, w: int = 16, h: int = 12) -> QIcon:
        pm = QPixmap(w, h)
        pm.fill(color)
        return QIcon(pm)

    def _refresh_item_visual(self, item: QListWidgetItem):
        col = item.data(_ROLE_COLOR)
        if isinstance(col, QColor) and col.isValid():
            item.setForeground(col)
            item.setIcon(self._swatch_icon(col, 14, 14))
        else:
            item.setForeground(QColor(CHOICE_COLOR_TEXT))
            item.setIcon(QIcon())

    def _refresh_color_button(self, color: Optional[QColor]):
        show_col = color if (isinstance(color, QColor) and color.isValid()) else QColor(CHOICE_COLOR_TEXT)
        self.btn_item_color.setIcon(self._swatch_icon(show_col, 36, 14))
        self.btn_item_color.setIconSize(QPixmap(36, 14).size())
        self.btn_item_color.setToolTip(show_col.name())

    def _on_row_changed(self, row: int):
        self._syncing_row = True
        try:
            if 0 <= row < self.list_widget.count():
                item = self.list_widget.item(row)
                self.edit_text.blockSignals(True)
                self.edit_text.setText(item.text())
                self.edit_text.blockSignals(False)
                self.edit_text.setEnabled(True)
                self.btn_item_color.setEnabled(True)
                self.btn_reset_color.setEnabled(True)
                self.chk_selected.setEnabled(True)
                self._refresh_color_button(item.data(_ROLE_COLOR))
                self.chk_selected.blockSignals(True)
                self.chk_selected.setChecked(bool(item.data(_ROLE_SELECTED)))
                self.chk_selected.blockSignals(False)
            else:
                self.edit_text.blockSignals(True)
                self.edit_text.clear()
                self.edit_text.blockSignals(False)
                self.edit_text.setEnabled(False)
                self.btn_item_color.setEnabled(False)
                self.btn_reset_color.setEnabled(False)
                self.chk_selected.setEnabled(False)
                self._refresh_color_button(None)
                self.chk_selected.blockSignals(True)
                self.chk_selected.setChecked(False)
                self.chk_selected.blockSignals(False)
        finally:
            self._syncing_row = False

    def _on_text_edited(self, new_text: str):
        row = self.list_widget.currentRow()
        if 0 <= row < self.list_widget.count():
            item = self.list_widget.item(row)
            item.setText(new_text)

    def _on_pick_item_color(self):
        row = self.list_widget.currentRow()
        if not (0 <= row < self.list_widget.count()):
            return
        item = self.list_widget.item(row)
        cur = item.data(_ROLE_COLOR)
        init_col = cur if (isinstance(cur, QColor) and cur.isValid()) else QColor(CHOICE_COLOR_TEXT)
        chosen = QColorDialog.getColor(
            init_col, self,
            tr('sheets.bg_choose_item_color', "Choose option text color"),
            QColorDialog.ColorDialogOption.DontUseNativeDialog,
        )
        if chosen.isValid():
            item.setData(_ROLE_COLOR, QColor(chosen))
            self._refresh_item_visual(item)
            self._refresh_color_button(chosen)

    def _on_reset_item_color(self):
        row = self.list_widget.currentRow()
        if not (0 <= row < self.list_widget.count()):
            return
        item = self.list_widget.item(row)
        item.setData(_ROLE_COLOR, None)
        self._refresh_item_visual(item)
        self._refresh_color_button(None)

    def _on_selected_toggled(self, checked: bool):
        if self._syncing_row:
            return
        row = self.list_widget.currentRow()
        if not (0 <= row < self.list_widget.count()):
            return
        if self._is_multi_select():
            self.list_widget.item(row).setData(_ROLE_SELECTED, bool(checked))
        else:
            if checked:
                for i in range(self.list_widget.count()):
                    self.list_widget.item(i).setData(_ROLE_SELECTED, i == row)
            else:
                # ChoiceWidget luôn có ít nhất 1 mục được chọn -> giữ mục hiện tại nếu đang chọn
                self.list_widget.item(row).setData(_ROLE_SELECTED, False)

    def _on_add_item(self):
        idx = self.list_widget.count() + 1
        new_name = f"Option {idx}"
        item = QListWidgetItem(new_name)
        item.setData(_ROLE_COLOR, None)
        item.setData(_ROLE_SELECTED, False)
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
        is_multi = self._is_multi_select()
        try:
            init_val = int(model.get(ATTR_VALUE, 1))
        except (TypeError, ValueError):
            init_val = 1

        i = 0
        while True:
            key = f"{ATTR_BUTTON}{i}"
            val = model.get(key)
            if val is not None:
                item = QListWidgetItem(str(val))
                col = get_color(model, f"color{i}", None)
                item.setData(_ROLE_COLOR, QColor(col) if (isinstance(col, QColor) and col.isValid()) else None)
                if is_multi:
                    sel = bool(init_val & (1 << i))
                else:
                    sel = ((i + 1) == init_val)
                item.setData(_ROLE_SELECTED, sel)
                self._refresh_item_visual(item)
                self.list_widget.addItem(item)
                i += 1
            else:
                break

        if self.list_widget.count() == 0:
            for idx in range(3):
                item = QListWidgetItem(f"Option {idx + 1}")
                item.setData(_ROLE_COLOR, None)
                item.setData(_ROLE_SELECTED, idx == 0)
                self._refresh_item_visual(item)
                self.list_widget.addItem(item)

        self.list_widget.setCurrentRow(0)

    def save_properties(self, model: WidgetModel):
        # 1. Xóa các key cũ (button<i> và color<i>)
        i = 0
        while True:
            b_key = f"{ATTR_BUTTON}{i}"
            c_key = f"color{i}"
            removed_any = False
            if model.contains(b_key):
                model.remove(b_key)
                removed_any = True
            if model.contains(c_key):
                model.remove(c_key)
                removed_any = True
            if removed_any:
                i += 1
            else:
                break

        # 2. Ghi lại nhãn, màu chữ từng mục và giá trị chọn mặc định
        is_multi = self._is_multi_select()
        bitmask = 0
        chosen_radio = None
        for idx in range(self.list_widget.count()):
            item = self.list_widget.item(idx)
            text = item.text().strip() if item else f"Option {idx + 1}"
            model.put(f"{ATTR_BUTTON}{idx}", text)
            col = item.data(_ROLE_COLOR) if item else None
            if isinstance(col, QColor) and col.isValid():
                model.set_color(f"color{idx}", col)
            if item and bool(item.data(_ROLE_SELECTED)):
                if is_multi:
                    bitmask |= (1 << idx)
                elif chosen_radio is None:
                    chosen_radio = idx + 1

        if is_multi:
            model.put(ATTR_VALUE, bitmask)
        else:
            model.put(ATTR_VALUE, chosen_radio if chosen_radio is not None else 1)
