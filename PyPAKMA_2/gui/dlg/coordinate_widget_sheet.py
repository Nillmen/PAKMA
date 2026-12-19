"""
Anh xa tu CoordinateWidgetSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cau hinh Axes cho CoordinateWidget: x range, y range, huong x/y axis.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QGridLayout, QLabel, QComboBox
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.number_line_edit import NumberLineEdit, parse_number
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
from util.math_util import format_number


class CoordinateWidgetSheet(PropertyDialogSheet):
    """
    Tab Axes cho CoordinateWidget (anh xa 1:1 tu CoordinateWidgetSheet.java).
    xRange / yRange: do dai dang do toi da theo phuong ng (luon > 0).
    xdirection: 0 = To the left, 1 = To the right.
    ydirection: 0 = Upward, 1 = Downward.
    """

    def __init__(self, owner=None, title: str = TAB_AXES, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)
        self._loading = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        box = self.create_sub_panel(tr('dialog.grp_axes', TAB_AXES))
        grid = QGridLayout(box)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        # So hoc thuan: NumberLineEdit + min_value > 0 -> Save Guard chan 0 thay vi doi ngam -> 1.0.
        self.edit_xrange = NumberLineEdit(box, kind="float", allow_negative=False, min_value=1e-9)
        self.edit_xrange.setMinimumHeight(26)
        self.edit_yrange = NumberLineEdit(box, kind="float", allow_negative=False, min_value=1e-9)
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

        self.register_validation_target(self.edit_xrange)
        self.register_validation_target(self.edit_yrange)

        self.edit_xrange.validation_changed.connect(self._live_preview)
        self.edit_yrange.validation_changed.connect(self._live_preview)
        self.cb_xaxis.currentIndexChanged.connect(self._live_preview)
        self.cb_yaxis.currentIndexChanged.connect(self._live_preview)

    def _live_preview(self, *_args):
        """Xem trước sống trên canvas (hủy bằng Cancel qua snapshot _initial_model_data)."""
        if self._loading:
            return
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner is not None else None
        model = getattr(widget, "model", None) if widget is not None else None
        if widget is None or model is None:
            return
        if not (self.edit_xrange.is_valid() and self.edit_yrange.is_valid()):
            return
        xr = abs(parse_number(self.edit_xrange.text(), 0.0))
        yr = abs(parse_number(self.edit_yrange.text(), 0.0))
        if xr <= 0.0 or yr <= 0.0:
            return
        model.put(ATTR_XRANGE, xr)
        model.put(ATTR_YRANGE, yr)
        model.put(ATTR_XDIRECTION, max(0, min(1, int(self.cb_xaxis.currentIndex()))))
        model.put(ATTR_YDIRECTION, max(0, min(1, int(self.cb_yaxis.currentIndex()))))
        if hasattr(widget, "_refresh_coord_frame"):
            widget._refresh_coord_frame()
        widget.update()

    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        self._loading = True
        try:
            self.edit_xrange.setText(format_number(model.get_double(ATTR_XRANGE, 25.0)))
            self.edit_yrange.setText(format_number(model.get_double(ATTR_YRANGE, 25.0)))
            self.cb_xaxis.setCurrentIndex(max(0, min(1, int(model.get_int(ATTR_XDIRECTION, 1)))))
            # Fallback 0 = Upward: khop JPAKMA (initializeModel dat VALUE_YDIRECTION_UP=0).
            self.cb_yaxis.setCurrentIndex(max(0, min(1, int(model.get_int(ATTR_YDIRECTION, 0)))))
        finally:
            self._loading = False

    def save_properties(self, model: WidgetModel):
        xr = abs(parse_number(self.edit_xrange.text(), 1.0))
        yr = abs(parse_number(self.edit_yrange.text(), 1.0))
        if xr > 0.0:
            model.put(ATTR_XRANGE, xr)
        if yr > 0.0:
            model.put(ATTR_YRANGE, yr)
        model.put(ATTR_XDIRECTION, max(0, min(1, int(self.cb_xaxis.currentIndex()))))
        model.put(ATTR_YDIRECTION, max(0, min(1, int(self.cb_yaxis.currentIndex()))))
        # Chỉ đặt lại xactive/yactive nếu đang bật trong model (tránh ghi khóa thừa).
        if model.get(ATTR_XACTIVE, 0):
            model.put(ATTR_XACTIVE, 0)
        if model.get(ATTR_YACTIVE, 0):
            model.put(ATTR_YACTIVE, 0)
