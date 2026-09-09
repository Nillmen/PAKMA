"""
Ánh xạ từ FusspunktSheet.java và EndpunktSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Điểm đuôi/gốc (Vector tail / from) và Điểm ngọn (Vector tip / to) cho Vector, Arrow, Lò xo.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QGridLayout, QLabel, QLineEdit, QGroupBox
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    TAB_VECTOR_TAIL, TAB_VECTOR_TIP,
    LBL_COORD_X, LBL_COORD_Y,
    ATTR_START_X_TERM, ATTR_START_Y_TERM,
    ATTR_END_X_TERM, ATTR_END_Y_TERM,
    ATTR_FROM, ATTR_TO
)


class FusspunktSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Điểm đuôi / Gốc vector (Ánh xạ 1:1 từ FusspunktSheet.java).
    """
    def __init__(self, owner=None, title: str = TAB_VECTOR_TAIL, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(8, 8, 8, 8)
        self.main_layout.setSpacing(12)

        box_start = self.create_sub_panel(TAB_VECTOR_TAIL)
        grid = QGridLayout(box_start)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        lbl_x = QLabel(LBL_COORD_X, box_start)
        self.edit_x = QLineEdit(box_start)
        self.edit_x.setPlaceholderText("Số hoặc công thức (vd: 50, x0(t)...)")
        grid.addWidget(lbl_x, 0, 0)
        grid.addWidget(self.edit_x, 0, 1)

        lbl_y = QLabel(LBL_COORD_Y, box_start)
        self.edit_y = QLineEdit(box_start)
        self.edit_y.setPlaceholderText("Số hoặc công thức (vd: 100, y0(t)...)")
        grid.addWidget(lbl_y, 1, 0)
        grid.addWidget(self.edit_y, 1, 1)

        self.main_layout.addWidget(box_start)
        self.main_layout.addStretch()

    def load_properties(self, model: WidgetModel):
        xterm = model.get_string(ATTR_START_X_TERM, "")
        if xterm:
            self.edit_x.setText(xterm)
        else:
            pt_from = model.get_point(ATTR_FROM, (0.0, 0.0))
            self.edit_x.setText(str(pt_from[0]))

        yterm = model.get_string(ATTR_START_Y_TERM, "")
        if yterm:
            self.edit_y.setText(yterm)
        else:
            pt_from = model.get_point(ATTR_FROM, (0.0, 0.0))
            self.edit_y.setText(str(pt_from[1]))

    def save_properties(self, model: WidgetModel):
        tx = self.edit_x.text().strip()
        ty = self.edit_y.text().strip()

        try:
            val_x = float(tx)
            is_num_x = True
        except ValueError:
            is_num_x = False

        try:
            val_y = float(ty)
            is_num_y = True
        except ValueError:
            is_num_y = False

        # Lưu số vào from point
        old_from = model.get_point(ATTR_FROM, (0.0, 0.0))
        new_x = val_x if is_num_x else old_from[0]
        new_y = val_y if is_num_y else old_from[1]
        model.set_point(ATTR_FROM, new_x, new_y)

        # Lưu công thức nếu có
        if not is_num_x and tx:
            model.put(ATTR_START_X_TERM, tx)
        else:
            model.remove(ATTR_START_X_TERM)

        if not is_num_y and ty:
            model.put(ATTR_START_Y_TERM, ty)
        else:
            model.remove(ATTR_START_Y_TERM)


class EndpunktSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Điểm ngọn / Đích vector (Ánh xạ 1:1 từ EndpunktSheet.java).
    """
    def __init__(self, owner=None, title: str = TAB_VECTOR_TIP, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        box_end = self.create_sub_panel(TAB_VECTOR_TIP)
        grid = QGridLayout(box_end)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        lbl_x = QLabel(LBL_COORD_X, box_end)
        self.edit_x = QLineEdit(box_end)
        self.edit_x.setPlaceholderText("Số hoặc công thức (vd: 120, x(t)...)")
        grid.addWidget(lbl_x, 0, 0)
        grid.addWidget(self.edit_x, 0, 1)

        lbl_y = QLabel(LBL_COORD_Y, box_end)
        self.edit_y = QLineEdit(box_end)
        self.edit_y.setPlaceholderText("Số hoặc công thức (vd: 100, y(t)...)")
        grid.addWidget(lbl_y, 1, 0)
        grid.addWidget(self.edit_y, 1, 1)

        layout.addWidget(box_end)
        layout.addStretch()

    def load_properties(self, model: WidgetModel):
        xterm = model.get_string(ATTR_END_X_TERM, "")
        if xterm:
            self.edit_x.setText(xterm)
        else:
            pt_to = model.get_point(ATTR_TO, (50.0, 0.0))
            self.edit_x.setText(str(pt_to[0]))

        yterm = model.get_string(ATTR_END_Y_TERM, "")
        if yterm:
            self.edit_y.setText(yterm)
        else:
            pt_to = model.get_point(ATTR_TO, (50.0, 0.0))
            self.edit_y.setText(str(pt_to[1]))

    def save_properties(self, model: WidgetModel):
        tx = self.edit_x.text().strip()
        ty = self.edit_y.text().strip()

        try:
            val_x = float(tx)
            is_num_x = True
        except ValueError:
            is_num_x = False

        try:
            val_y = float(ty)
            is_num_y = True
        except ValueError:
            is_num_y = False

        old_to = model.get_point(ATTR_TO, (50.0, 0.0))
        new_x = val_x if is_num_x else old_to[0]
        new_y = val_y if is_num_y else old_to[1]
        model.set_point(ATTR_TO, new_x, new_y)

        if not is_num_x and tx:
            model.put(ATTR_END_X_TERM, tx)
        else:
            model.remove(ATTR_END_X_TERM)

        if not is_num_y and ty:
            model.put(ATTR_END_Y_TERM, ty)
        else:
            model.remove(ATTR_END_Y_TERM)
