# -*- coding: utf-8 -*-
"""TC9-48: RectWidget có 2 neo GÓC P1/P2 (trên-trái / dưới-phải) ở vị trí
"Đơn giản" (tab Geometry) — giống PAKMA. Các hình khác giữ 3 neo trục.

Kiểm tra: capability trên widget, API SimpleLocationPanel.set_anchors(), việc
OrtSheet tự bật neo theo widget, và bộ chuyển đổi thuần location_term.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PyQt6.QtWidgets import QApplication  # noqa: E402

from conftest import put_on_scene  # noqa: E402
from gui.widget.rect_widget import RectWidget  # noqa: E402
from gui.widget.oval_widget import OvalWidget  # noqa: E402
from gui.dlg.simple_location_panel import SimpleLocationPanel  # noqa: E402
from gui.dlg.ort_sheet import OrtSheet  # noqa: E402
from util.constants import (  # noqa: E402
    ATTR_LOCATION_MODE, ATTR_TERM_X, ATTR_TERM_Y,
    LOCATION_MODE_FORMULA, LOCATION_MODE_SIMPLE,
)
from util.location_term import AxisTerm, build_axis_term, parse_axis_term  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance() or QApplication([])
    yield app


def _tokens(row) -> list:
    return [row.combo_anchor.itemData(i) for i in range(row.combo_anchor.count())]


def _sheet(dlg) -> OrtSheet:
    return next(s for s in dlg.sheets if isinstance(s, OrtSheet))


# ----------------------------------------------------- capability widget
def test_rect_declares_corner_location_anchors():
    assert RectWidget.uses_corner_location_anchors is True
    assert OvalWidget.uses_corner_location_anchors is False


# ----------------------------------------------------- API panel
def test_panel_set_anchors_toggles_p1_p2(qapp):
    panel = SimpleLocationPanel()
    panel.set_anchors(False)
    assert "topleftx" not in _tokens(panel.row_x)

    panel.set_anchors(True)
    assert {"topleftx", "bottomrightx"} <= set(_tokens(panel.row_x))
    assert {"toplefty", "bottomrighty"} <= set(_tokens(panel.row_y))


# ----------------------------------------------------- OrtSheet tự bật
def test_rect_geometry_panel_has_p1_p2(qtbot):
    rect1 = RectWidget("rect1")
    rect2 = RectWidget("rect2")
    put_on_scene(rect1, rect2)
    dlg = rect1.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)

    panel = _sheet(dlg)._simple_page
    assert {"topleftx", "bottomrightx"} <= set(_tokens(panel.row_x))
    assert {"toplefty", "bottomrighty"} <= set(_tokens(panel.row_y))


def test_non_box_geometry_panel_keeps_axis_anchors(qtbot):
    oval = OvalWidget("oval1")
    put_on_scene(oval)
    dlg = oval.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)

    panel = _sheet(dlg)._simple_page
    assert "topleftx" not in _tokens(panel.row_x)
    assert "bottomrighty" not in _tokens(panel.row_y)


# ----------------------------------------------------- bộ chuyển đổi thuần
def test_build_and_parse_corner_anchor():
    assert build_axis_term(AxisTerm("Cau", "topleftx", 10)) == "<Cau>.topleftx + 10"
    assert build_axis_term(AxisTerm("Cau", "bottomrighty", 0)) == "<Cau>.bottomrighty"

    term = parse_axis_term("<Cau>.topleftx + 10", ["Cau"])
    assert term is not None
    assert term.prop == "topleftx" and not term.is_absolute
    assert term.offset == pytest.approx(10.0)


# ----------------------------------------------------- lưu chế độ vào model
def test_location_mode_is_persisted(qtbot):
    """Chế độ nhập (Simple/Formula) được ghi vào model và khôi phục khi mở lại."""
    rect1 = RectWidget("rect1")
    rect2 = RectWidget("rect2")
    put_on_scene(rect1, rect2)
    rect1.model.put(ATTR_TERM_X, "<rect2>.centerx + 10")
    rect1.model.put(ATTR_TERM_Y, "50")

    dlg1 = rect1.create_property_dialog(parent=None)
    qtbot.addWidget(dlg1)
    sheet1 = _sheet(dlg1)
    # Term rút gọn được -> mặc định mở ở Simple.
    assert sheet1.current_input_mode() == LOCATION_MODE_SIMPLE

    # Người dùng chuyển sang Công thức rồi lưu -> model ghi lại chế độ.
    sheet1.set_input_mode(LOCATION_MODE_FORMULA, show_hint=False)
    sheet1.save_properties(rect1.model)
    assert rect1.model.get_string(ATTR_LOCATION_MODE, "") == LOCATION_MODE_FORMULA

    # Mở lại: khôi phục đúng Công thức dù term có thể rút gọn về Simple.
    dlg2 = rect1.create_property_dialog(parent=None)
    qtbot.addWidget(dlg2)
    sheet2 = _sheet(dlg2)
    assert sheet2.current_input_mode() == LOCATION_MODE_FORMULA