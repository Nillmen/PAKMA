# -*- coding: utf-8 -*-
"""TC9-49: tab P1/P2 kiểu PAKMA cho hình chữ nhật (5 chế độ/điểm).

Kiểm tra module thuần (point_binding) và 2 sheet P1/P2: áp toạ độ tuyệt đối,
tương đối theo điểm của vật khác, đồng bộ hộp bao x/y/w/h và lưu property bag.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PyQt6.QtWidgets import QApplication  # noqa: E402

from conftest import put_on_scene  # noqa: E402
from gui.widget.rect_widget import RectWidget  # noqa: E402
from gui.dlg.point_binding_sheet import PointBindingSheet  # noqa: E402
from util.constants import (  # noqa: E402
    ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT, ATTR_DRAW_BACKGROUND,
)
from util.point_binding import (  # noqa: E402
    MODE_ABSOLUTE, MODE_RELATIVE, PointBinding, point_attr, rect_from_points,
    resolve_point,
)


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance() or QApplication([])
    yield app


def _sheets(dlg):
    p1 = next(s for s in dlg.sheets
              if isinstance(s, PointBindingSheet) and s.point_name == "P1")
    p2 = next(s for s in dlg.sheets
              if isinstance(s, PointBindingSheet) and s.point_name == "P2")
    return p1, p2


def _setup(qtbot):
    rect1 = RectWidget("rect1")
    rect2 = RectWidget("rect2")
    put_on_scene(rect1, rect2)
    rect1.model.put(ATTR_WIDTH, 100)
    rect1.model.put(ATTR_HEIGHT, 60)
    rect2.model.put(ATTR_X, 200)
    rect2.model.put(ATTR_Y, 100)
    rect2.model.put(ATTR_WIDTH, 50)
    rect2.model.put(ATTR_HEIGHT, 40)
    dlg = rect1.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    p1, p2 = _sheets(dlg)
    p1.load_properties(rect1.model)
    p2.load_properties(rect1.model)
    return rect1, p1, p2, dlg


def _set_absolute(sheet, x, y):
    sheet._set_mode(MODE_ABSOLUTE)
    sheet.edit_x.setText(str(x))
    sheet.edit_y.setText(str(y))


# ------------------------------------------------------------- module thuần
def test_rect_from_points_normalises():
    assert rect_from_points((10, 20), (110, 80)) == (10, 20, 100, 60)
    assert rect_from_points((110, 80), (10, 20)) == (10, 20, 100, 60)


def test_resolve_point_relative_uses_reference():
    binding = PointBinding(mode=MODE_RELATIVE, target="R", ref_point="P2", dx=1, dy=2)
    lookup = lambda target, point: (10, 20) if (target, point) == ("R", "P2") else None
    assert resolve_point(binding, lookup, (0, 0)) == (11, 22)
    # Tham chiếu hỏng -> giữ điểm hiện tại
    assert resolve_point(binding, lambda t, p: None, (7, 8)) == (7, 8)


# ------------------------------------------------------- sheet: absolute
def test_two_absolute_points_define_bbox(qtbot):
    rect1, p1, p2, _dlg = _setup(qtbot)
    _set_absolute(p1, 10, 20)
    _set_absolute(p2, 110, 80)
    p1.save_properties(rect1.model)
    p2.save_properties(rect1.model)

    assert float(rect1.model.get(ATTR_X)) == 10
    assert float(rect1.model.get(ATTR_Y)) == 20
    assert float(rect1.model.get(ATTR_WIDTH)) == 100
    assert float(rect1.model.get(ATTR_HEIGHT)) == 60


# ------------------------------------------------------- sheet: relative
def test_p1_relative_to_other_rect_p1(qtbot):
    rect1, p1, p2, _dlg = _setup(qtbot)
    p1._set_mode(MODE_RELATIVE)
    p1.combo_object.setCurrentIndex(p1.combo_object.findData("rect2"))
    p1.combo_point.setCurrentIndex(p1.combo_point.findData("P1"))
    p1.edit_dx.setText("5")
    p1.edit_dy.setText("5")
    _set_absolute(p2, 305, 185)
    p1.save_properties(rect1.model)
    p2.save_properties(rect1.model)

    # rect2 P1 = (200,100) + (5,5) => P1 = (205,105); P2 = (305,185)
    assert float(rect1.model.get(ATTR_X)) == 205
    assert float(rect1.model.get(ATTR_Y)) == 105
    assert float(rect1.model.get(ATTR_WIDTH)) == 100
    assert float(rect1.model.get(ATTR_HEIGHT)) == 80


def test_p1_relative_polar_r_phi(qtbot):
    """Relative hệ Polar (r, phi): r=10, phi=0 -> dx=10, dy=0."""
    rect1, p1, p2, _dlg = _setup(qtbot)
    p1._set_mode(MODE_RELATIVE)
    p1.combo_object.setCurrentIndex(p1.combo_object.findData("rect2"))
    p1.combo_point.setCurrentIndex(p1.combo_point.findData("P2"))  # rect2 P2=(250,140)
    p1.r_polar.setChecked(True)
    p1._on_coord_changed()
    p1.edit_dx.setText("10")   # r
    p1.edit_dy.setText("0")    # phi
    _set_absolute(p2, 360, 220)
    p1.save_properties(rect1.model)
    p2.save_properties(rect1.model)

    assert float(rect1.model.get(ATTR_X)) == 260
    assert float(rect1.model.get(ATTR_Y)) == 140
    assert float(rect1.model.get(ATTR_WIDTH)) == 100
    assert float(rect1.model.get(ATTR_HEIGHT)) == 80


# ------------------------------------------------------- lưu property bag
def test_point_bindings_and_background_persist(qtbot):
    rect1, p1, p2, _dlg = _setup(qtbot)
    _set_absolute(p1, 0, 0)
    _set_absolute(p2, 40, 30)
    p1.cb_background.setChecked(True)
    p1.save_properties(rect1.model)
    p2.save_properties(rect1.model)

    assert rect1.model.get_string(point_attr("P1", "mode")) == MODE_ABSOLUTE
    assert rect1.model.get_string(point_attr("P2", "mode")) == MODE_ABSOLUTE
    assert int(rect1.model.get_int(ATTR_DRAW_BACKGROUND, 0)) == 1
    assert float(rect1.model.get(ATTR_WIDTH)) == 40
    assert float(rect1.model.get(ATTR_HEIGHT)) == 30