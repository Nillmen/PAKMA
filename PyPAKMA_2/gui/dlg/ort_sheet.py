"""
Ánh xạ từ OrtSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Tọa độ (X, Y) và Kích thước (Width, Height) của Animation Widget.
Hỗ trợ cả giá trị số tĩnh lẫn biểu thức toán học động theo thời gian (xterm, yterm, widthterm, heightterm).
"""
from typing import Optional
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit, QGroupBox
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    TAB_LOCATION, LBL_LOCATION, LBL_SIZE,
    LBL_COORD_X, LBL_COORD_Y, LBL_WIDTH, LBL_HEIGHT,
    ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
    ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT
)


class OrtSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Vị trí & Kích thước (Ánh xạ 1:1 từ OrtSheet.java).
    """
    def __init__(self, owner=None, title: str = TAB_LOCATION, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # 1. Khung Vị trí (Location: X, Y)
        box_loc = self.create_sub_panel(LBL_LOCATION)
        grid_loc = QGridLayout(box_loc)
        grid_loc.setContentsMargins(12, 16, 12, 12)
        grid_loc.setHorizontalSpacing(10)
        grid_loc.setVerticalSpacing(8)

        lbl_x = QLabel(LBL_COORD_X, box_loc)
        self.edit_x = QLineEdit(box_loc)
        self.edit_x.setPlaceholderText("Số hoặc công thức (vd: 100, x(t)...)")
        grid_loc.addWidget(lbl_x, 0, 0)
        grid_loc.addWidget(self.edit_x, 0, 1)

        lbl_y = QLabel(LBL_COORD_Y, box_loc)
        self.edit_y = QLineEdit(box_loc)
        self.edit_y.setPlaceholderText("Số hoặc công thức (vd: 150, y(t)...)")
        grid_loc.addWidget(lbl_y, 1, 0)
        grid_loc.addWidget(self.edit_y, 1, 1)

        layout.addWidget(box_loc)

        # 2. Khung Kích thước (Size: Width, Height)
        box_dim = self.create_sub_panel(LBL_SIZE)
        grid_dim = QGridLayout(box_dim)
        grid_dim.setContentsMargins(12, 16, 12, 12)
        grid_dim.setHorizontalSpacing(10)
        grid_dim.setVerticalSpacing(8)

        lbl_w = QLabel(LBL_WIDTH, box_dim)
        self.edit_w = QLineEdit(box_dim)
        self.edit_w.setPlaceholderText("Số hoặc công thức (vd: 60, w(t)...)")
        grid_dim.addWidget(lbl_w, 0, 0)
        grid_dim.addWidget(self.edit_w, 0, 1)

        lbl_h = QLabel(LBL_HEIGHT, box_dim)
        self.edit_h = QLineEdit(box_dim)
        self.edit_h.setPlaceholderText("Số hoặc công thức (vd: 40, h(t)...)")
        grid_dim.addWidget(lbl_h, 1, 0)
        grid_dim.addWidget(self.edit_h, 1, 1)

        layout.addWidget(box_dim)
        layout.addStretch()

    def load_properties(self, model: WidgetModel):
        # 1. Nạp Tọa độ X
        xterm = model.get_string(ATTR_TERM_X, "")
        if xterm:
            self.edit_x.setText(xterm)
        else:
            val_x = model.get(ATTR_X, 0)
            self.edit_x.setText(str(val_x))

        # 2. Nạp Tọa độ Y
        yterm = model.get_string(ATTR_TERM_Y, "")
        if yterm:
            self.edit_y.setText(yterm)
        else:
            val_y = model.get(ATTR_Y, 0)
            self.edit_y.setText(str(val_y))

        # 3. Nạp Chiều rộng Width
        wterm = model.get_string(ATTR_TERM_WIDTH, "")
        if wterm:
            self.edit_w.setText(wterm)
        else:
            val_w = model.get(ATTR_WIDTH, 50)
            self.edit_w.setText(str(val_w))

        # 4. Nạp Chiều cao Height
        hterm = model.get_string(ATTR_TERM_HEIGHT, "")
        if hterm:
            self.edit_h.setText(hterm)
        else:
            val_h = model.get(ATTR_HEIGHT, 50)
            self.edit_h.setText(str(val_h))

    def save_properties(self, model: WidgetModel):
        # Lưu X
        tx = self.edit_x.text().strip()
        try:
            val = float(tx)
            model.put(ATTR_X, int(val) if val.is_integer() else val)
            model.remove(ATTR_TERM_X)
        except ValueError:
            if tx:
                model.put(ATTR_TERM_X, tx)
            else:
                model.remove(ATTR_TERM_X)

        # Lưu Y
        ty = self.edit_y.text().strip()
        try:
            val = float(ty)
            model.put(ATTR_Y, int(val) if val.is_integer() else val)
            model.remove(ATTR_TERM_Y)
        except ValueError:
            if ty:
                model.put(ATTR_TERM_Y, ty)
            else:
                model.remove(ATTR_TERM_Y)

        # Lưu Width
        tw = self.edit_w.text().strip()
        try:
            val = float(tw)
            model.put(ATTR_WIDTH, int(val) if val.is_integer() else val)
            model.remove(ATTR_TERM_WIDTH)
        except ValueError:
            if tw:
                model.put(ATTR_TERM_WIDTH, tw)
            else:
                model.remove(ATTR_TERM_WIDTH)

        # Lưu Height
        th = self.edit_h.text().strip()
        try:
            val = float(th)
            model.put(ATTR_HEIGHT, int(val) if val.is_integer() else val)
            model.remove(ATTR_TERM_HEIGHT)
        except ValueError:
            if th:
                model.put(ATTR_TERM_HEIGHT, th)
            else:
                model.remove(ATTR_TERM_HEIGHT)
