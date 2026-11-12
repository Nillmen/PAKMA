"""
Tab "Triangle" cho TriangleWidget (PAKMA 2002: tsdreieck).

PAKMA 2002 không có ô số nào trong tab này: chỉ hai nút hình ảnh
bDreieckLinks / bDreieckRechts để chọn đỉnh tam giác nằm bên TRÁI hay bên PHẢI
cạnh đáy (cờ `winkel_links` được lưu cùng phần tử trong .pap).

PyPAKMA dựng tam giác trong khung bao nên cho chọn hướng đỉnh Lên / Xuống /
Trái / Phải. Mặc định "Lên" = đúng hình dạng trước 0.7.19, nhờ vậy mở file
.pap cũ không bị đổi hình.
"""
from PyQt6.QtWidgets import (
    QGridLayout, QRadioButton, QButtonGroup
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    TAB_TRIANGLE, ATTR_TRIANGLE_ORIENTATION,
    TRIANGLE_ORIENTATION_UP, TRIANGLE_ORIENTATION_DOWN,
    TRIANGLE_ORIENTATION_LEFT, TRIANGLE_ORIENTATION_RIGHT,
)
from util.i18n import tr


class TriangleSheet(PropertyDialogSheet):
    """
    Tab thuộc tính tam giác: hướng đỉnh (PAKMA 2002: tsdreieck).
    """
    def __init__(self, owner=None, title: str = TAB_TRIANGLE, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QGridLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)

        box = self.create_sub_panel(tr("sheets.triangle_direction", "Apex direction"))
        grid = QGridLayout(box)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        # Nhóm radio dùng chung QButtonGroup để luôn đúng 1 lựa chọn.
        self.group = QButtonGroup(box)
        self.radios = {}
        labels = (
            (TRIANGLE_ORIENTATION_UP, tr("sheets.triangle_up", "Up")),
            (TRIANGLE_ORIENTATION_DOWN, tr("sheets.triangle_down", "Down")),
            (TRIANGLE_ORIENTATION_LEFT, tr("sheets.triangle_left", "Left")),
            (TRIANGLE_ORIENTATION_RIGHT, tr("sheets.triangle_right", "Right")),
        )
        for row, (value, text) in enumerate(labels):
            rb = QRadioButton(text, box)
            self.group.addButton(rb)
            self.radios[value] = rb
            rb.clicked.connect(self._on_radio_clicked)
            grid.addWidget(rb, row // 2, row % 2)

        layout.addWidget(box, 0, 0)
        layout.setRowStretch(1, 1)

    def _on_radio_clicked(self):
        self._user_clicked_radio = True

    def _selected(self) -> str:
        for value, rb in self.radios.items():
            if rb.isChecked():
                return value
        return TRIANGLE_ORIENTATION_UP

    def load_properties(self, model: WidgetModel):
        value = model.get_string(ATTR_TRIANGLE_ORIENTATION, TRIANGLE_ORIENTATION_UP)
        value = str(value or TRIANGLE_ORIENTATION_UP).strip().lower()
        self._initial_value = value
        self._user_clicked_radio = False
        self.radios.get(value, self.radios[TRIANGLE_ORIENTATION_UP]).setChecked(True)

    def save_properties(self, model: WidgetModel):
        value = self._selected()
        # Chỉ khi người dùng thực sự click đổi hướng đỉnh mới xóa is_custom_triangle
        if getattr(self, "_user_clicked_radio", False) or value != getattr(self, "_initial_value", TRIANGLE_ORIENTATION_UP):
            model.remove("is_custom_triangle")
            model.remove("p00")
            model.remove("p01")
            model.remove("p02")
            if value == TRIANGLE_ORIENTATION_UP:
                model.remove(ATTR_TRIANGLE_ORIENTATION)
            else:
                model.put(ATTR_TRIANGLE_ORIENTATION, value)
        elif not model.get_bool("is_custom_triangle", False):
            if value == TRIANGLE_ORIENTATION_UP:
                model.remove(ATTR_TRIANGLE_ORIENTATION)
            else:
                model.put(ATTR_TRIANGLE_ORIENTATION, value)
