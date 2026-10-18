"""
Anh xa tu CoordinateWidgetSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cau hinh Axes cho CoordinateWidget: x range, y range, huong x/y axis.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QGridLayout, QLabel, QComboBox
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.number_line_edit import NumberLineEdit
from model.widget_model import WidgetModel
from util.constants import (
    TAB_AXES,
    LBL_X_RANGE, LBL_Y_RANGE, LBL_X_AXIS, LBL_Y_AXIS,
    LBL_AXIS_TO_LEFT, LBL_AXIS_TO_RIGHT,
    LBL_AXIS_UPWARD, LBL_AXIS_DOWNWARD,
    ATTR_XRANGE, ATTR_YRANGE, ATTR_XDIRECTION, ATTR_YDIRECTION,
    ATTR_XACTIVE, ATTR_YACTIVE,
)
from util.i18n import tr


class CoordinateWidgetSheet(PropertyDialogSheet):
    """
    Tab Axes cho CoordinateWidget (anh xa 1:1 tu CoordinateWidgetSheet.java).
    xRange / yRange: do dai dang do toi da theo phuong ng (luon >= 0).
    xdirection: 0 = To the left, 1 = To the right.
    ydirection: 0 = Upward, 1 = Downward.
    """

    def __init__(self, owner=None, title: str = TAB_AXES, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        box = self.create_sub_panel(tr('dialog.grp_axes', TAB_AXES))
        grid = QGridLayout(box)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        # So hoc thuan: NumberLineEdit + contract is_valid() -> Save Guard chan
        # luoi 'im lang' (truoc day QLineEdit + except ValueError: = 1.0).
        self.edit_xrange = NumberLineEdit(box, kind="float", allow_negative=False)
        self.edit_xrange.setMinimumHeight(26)
        self.edit_yrange = NumberLineEdit(box, kind="float", allow_negative=False)
        self.edit_yrange.setMinimumHeight(26)

        self.cb_xaxis = QComboBox(box)
        self.cb_xaxis.setMinimumHeight(26)
        self.cb_xaxis.addItems([
            tr('dialog.axis_to_left', LBL_AXIS_TO_LEFT),
            tr('dialog.axis_to_right', LBL_AXIS_TO_RIGHT),
        ])
        self.cb_yaxis = QComboBox(box)
        self.cb_yaxis.setMinimumHeight(26)
        self.cb_yaxis.addItems([
            tr('dialog.axis_upward', LBL_AXIS_UPWARD),
            tr('dialog.axis_downward', LBL_AXIS_DOWNWARD),
        ])

        grid.addWidget(QLabel(tr('dialog.lbl_x_range', LBL_X_RANGE), box), 0, 0)
        grid.addWidget(self.edit_xrange, 0, 1)
        grid.addWidget(QLabel(tr('dialog.lbl_y_range', LBL_Y_RANGE), box), 1, 0)
        grid.addWidget(self.edit_yrange, 1, 1)
        grid.addWidget(QLabel(tr('dialog.lbl_x_axis', LBL_X_AXIS), box), 2, 0)
        grid.addWidget(self.cb_xaxis, 2, 1)
        grid.addWidget(QLabel(tr('dialog.lbl_y_axis', LBL_Y_AXIS), box), 3, 0)
        grid.addWidget(self.cb_yaxis, 3, 1)

        layout.addWidget(box)
        layout.addStretch()

        self.register_input_target(self.edit_xrange)
        self.register_input_target(self.edit_yrange)

    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        self.edit_xrange.setText(str(model.get_double(ATTR_XRANGE, 25.0)))
        self.edit_yrange.setText(str(model.get_double(ATTR_YRANGE, 25.0)))
        self.cb_xaxis.setCurrentIndex(int(model.get_int(ATTR_XDIRECTION, 1)))
        # Fallback 0 = Upward: khop JPAKMA (initializeModel dat VALUE_YDIRECTION_UP=0
        # va update() cua java cũng doc mac dinh 0). Trước đây để 1 (Downward) -> file
        # cũ thiếu attribute sẽ hiển thị và lưu sai hướng mặc định của trục y.
        self.cb_yaxis.setCurrentIndex(int(model.get_int(ATTR_YDIRECTION, 0)))

    def save_properties(self, model: WidgetModel):
        try:
            xr = abs(float(self.edit_xrange.text().strip()))
        except ValueError:
            xr = 1.0
        try:
            yr = abs(float(self.edit_yrange.text().strip()))
        except ValueError:
            yr = 1.0
        if xr == 0:
            xr = 1.0
        if yr == 0:
            yr = 1.0
        model.put(ATTR_XRANGE, xr)
        model.put(ATTR_YRANGE, yr)
        model.put(ATTR_XDIRECTION, int(self.cb_xaxis.currentIndex()))
        model.put(ATTR_YDIRECTION, int(self.cb_yaxis.currentIndex()))
        # Khop JPAKMA resetActive() khi dong dialog: xactive/yactive = 0.
        model.put(ATTR_XACTIVE, 0)
        model.put(ATTR_YACTIVE, 0)
