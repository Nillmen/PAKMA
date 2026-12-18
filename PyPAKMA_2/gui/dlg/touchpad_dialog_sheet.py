# -*- coding: utf-8 -*-
"""Tab cấu hình cho TouchpadWidget: dải trục X/Y, lưới, giá trị đầu và biến đích."""
from PyQt6.QtWidgets import (
    QCheckBox, QGridLayout, QLabel, QLineEdit, QVBoxLayout,
)

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.number_line_edit import NumberLineEdit, check_min_lt_max, parse_number
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_GRID, ATTR_INVERT_Y, ATTR_TARGET_0, ATTR_TARGET_1,
    ATTR_VALUE_0, ATTR_VALUE_1,
    ATTR_XMAX, ATTR_XMIN, ATTR_YMAX, ATTR_YMIN,
    TOUCHPAD_MAX_X, TOUCHPAD_MAX_Y, TOUCHPAD_MIN_X, TOUCHPAD_MIN_Y,
)
from util.i18n import tr
from util.math_util import format_number


class TouchpadDialogSheet(PropertyDialogSheet):
    """Tab thuộc tính Touchpad: dải X/Y, lưới, giá trị ban đầu và biến đích."""

    def __init__(self, owner=None, title: str = "Touchpad", parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        # 1. Dải trục X / Y + lưới
        box_range = self.create_sub_panel(tr("sheets.tp_grp_range", "Axis Range"))
        g_rng = QGridLayout(box_range)
        g_rng.setContentsMargins(12, 16, 12, 12)
        g_rng.setHorizontalSpacing(10)
        g_rng.setVerticalSpacing(8)

        self.edit_xmin = NumberLineEdit(box_range, str(TOUCHPAD_MIN_X), kind="float")
        self.edit_xmax = NumberLineEdit(box_range, str(TOUCHPAD_MAX_X), kind="float")
        self.edit_ymin = NumberLineEdit(box_range, str(TOUCHPAD_MIN_Y), kind="float")
        self.edit_ymax = NumberLineEdit(box_range, str(TOUCHPAD_MAX_Y), kind="float")

        g_rng.addWidget(QLabel(tr("sheets.tp_xmin", "X minimum:"), box_range), 0, 0)
        g_rng.addWidget(self.edit_xmin, 0, 1)
        g_rng.addWidget(QLabel(tr("sheets.tp_xmax", "X maximum:"), box_range), 0, 2)
        g_rng.addWidget(self.edit_xmax, 0, 3)

        g_rng.addWidget(QLabel(tr("sheets.tp_ymin", "Y minimum:"), box_range), 1, 0)
        g_rng.addWidget(self.edit_ymin, 1, 1)
        g_rng.addWidget(QLabel(tr("sheets.tp_ymax", "Y maximum:"), box_range), 1, 2)
        g_rng.addWidget(self.edit_ymax, 1, 3)

        self.chk_grid = QCheckBox(tr("sheets.tp_grid", "Show coordinate grid"), box_range)
        self.chk_grid.setToolTip(
            tr(
                "sheets.tp_grid_tip",
                "Draw the (0, 0) coordinate axes and grid lines on the touchpad surface.",
            )
        )
        g_rng.addWidget(self.chk_grid, 2, 0, 1, 4)

        self.chk_invert_y = QCheckBox(
            tr("sheets.tp_invert_y", "Invert Y axis (JPAKMA top-down)"),
            box_range,
        )
        self.chk_invert_y.setToolTip(
            tr(
                "sheets.tp_invert_y_tip",
                "Place Y minimum at the top and Y maximum at the bottom (matches legacy JPAKMA .pap files).",
            )
        )
        g_rng.addWidget(self.chk_invert_y, 3, 0, 1, 4)

        layout.addWidget(box_range)

        # 2. Giá trị ban đầu và biến đích
        box_val = self.create_sub_panel(
            tr("sheets.tp_grp_values", "Initial Values & Target Variables")
        )
        g_val = QGridLayout(box_val)
        g_val.setContentsMargins(12, 16, 12, 12)
        g_val.setHorizontalSpacing(10)
        g_val.setVerticalSpacing(8)

        self.edit_val0 = NumberLineEdit(box_val, "0", kind="float")
        self.edit_val1 = NumberLineEdit(box_val, "0", kind="float")
        self.edit_target0 = QLineEdit(box_val)
        self.edit_target0.setPlaceholderText(tr("sheets.tp_ph_target_x", "Optional X variable name"))
        self.edit_target1 = QLineEdit(box_val)
        self.edit_target1.setPlaceholderText(tr("sheets.tp_ph_target_y", "Optional Y variable name"))

        g_val.addWidget(QLabel(tr("sheets.tp_val_x", "Initial X:"), box_val), 0, 0)
        g_val.addWidget(self.edit_val0, 0, 1)
        g_val.addWidget(QLabel(tr("sheets.tp_val_y", "Initial Y:"), box_val), 0, 2)
        g_val.addWidget(self.edit_val1, 0, 3)

        g_val.addWidget(QLabel(tr("sheets.tp_target_x", "Target X var:"), box_val), 1, 0)
        g_val.addWidget(self.edit_target0, 1, 1)
        g_val.addWidget(QLabel(tr("sheets.tp_target_y", "Target Y var:"), box_val), 1, 2)
        g_val.addWidget(self.edit_target1, 1, 3)

        layout.addWidget(box_val)
        layout.addStretch()

        for ed in (
            self.edit_xmin, self.edit_xmax,
            self.edit_ymin, self.edit_ymax,
            self.edit_val0, self.edit_val1,
        ):
            self.register_validation_target(ed)

    def load_properties(self, model: WidgetModel):
        super().load_properties(model)
        self.edit_xmin.setText(format_number(model.get_double(ATTR_XMIN, TOUCHPAD_MIN_X)))
        self.edit_xmax.setText(format_number(model.get_double(ATTR_XMAX, TOUCHPAD_MAX_X)))
        self.edit_ymin.setText(format_number(model.get_double(ATTR_YMIN, TOUCHPAD_MIN_Y)))
        self.edit_ymax.setText(format_number(model.get_double(ATTR_YMAX, TOUCHPAD_MAX_Y)))
        self.chk_grid.setChecked(model.get_bool(ATTR_GRID, False))
        widget = getattr(self.owner, "widget", None) if self.owner else None
        if model.contains(ATTR_INVERT_Y):
            inv_y = bool(model.get_bool(ATTR_INVERT_Y, False))
        elif widget is not None and hasattr(widget, "is_y_inverted"):
            inv_y = bool(widget.is_y_inverted())
        else:
            doc = self.get_document() if hasattr(self, "get_document") else getattr(model, "doc", None)
            inv_y = str(getattr(doc, "creator", "") or "").strip().upper().startswith("JPAKMA")
        self._invert_y_initial = inv_y
        self.chk_invert_y.setChecked(inv_y)
        self.edit_val0.setText(format_number(model.get_double(ATTR_VALUE_0, 0.0)))
        self.edit_val1.setText(format_number(model.get_double(ATTR_VALUE_1, 0.0)))
        self.edit_target0.setText(model.get_string(ATTR_TARGET_0, ""))
        self.edit_target1.setText(model.get_string(ATTR_TARGET_1, ""))

    def save_properties(self, model: WidgetModel):
        super().save_properties(model)
        xmin = parse_number(self.edit_xmin.text(), TOUCHPAD_MIN_X)
        xmax = parse_number(self.edit_xmax.text(), TOUCHPAD_MAX_X)
        ymin = parse_number(self.edit_ymin.text(), TOUCHPAD_MIN_Y)
        ymax = parse_number(self.edit_ymax.text(), TOUCHPAD_MAX_Y)
        if xmin > xmax:
            xmin, xmax = xmax, xmin
        if ymin > ymax:
            ymin, ymax = ymax, ymin
        if xmin == xmax:
            xmax = xmin + 1.0
        if ymin == ymax:
            ymax = ymin + 1.0

        model.put(ATTR_XMIN, xmin)
        model.put(ATTR_XMAX, xmax)
        model.put(ATTR_YMIN, ymin)
        model.put(ATTR_YMAX, ymax)
        model.put(ATTR_GRID, self.chk_grid.isChecked())
        new_inv_y = self.chk_invert_y.isChecked()
        if new_inv_y != getattr(self, "_invert_y_initial", False) or model.contains(ATTR_INVERT_Y):
            model.put(ATTR_INVERT_Y, 1 if new_inv_y else 0)

        v0 = parse_number(self.edit_val0.text(), 0.0)
        v1 = parse_number(self.edit_val1.text(), 0.0)
        model.put(ATTR_VALUE_0, max(xmin, min(xmax, v0)))
        model.put(ATTR_VALUE_1, max(ymin, min(ymax, v1)))

        t0 = self.edit_target0.text().strip()
        if t0:
            model.put(ATTR_TARGET_0, t0)
        else:
            model.remove(ATTR_TARGET_0)

        t1 = self.edit_target1.text().strip()
        if t1:
            model.put(ATTR_TARGET_1, t1)
        else:
            model.remove(ATTR_TARGET_1)

    def validate_all_inputs(self):
        ok, wid, msg = super().validate_all_inputs()
        if not ok:
            return ok, wid, msg
        problems = []
        first_wid = None
        ok_x, msg_x = check_min_lt_max(self.edit_xmin, self.edit_xmax)
        if not ok_x:
            problems.append(msg_x)
            first_wid = self.edit_xmin
        ok_y, msg_y = check_min_lt_max(self.edit_ymin, self.edit_ymax)
        if not ok_y:
            problems.append(msg_y)
            first_wid = first_wid or self.edit_ymin
        if problems:
            return False, first_wid, "\n".join(problems)
        return True, None, ""

