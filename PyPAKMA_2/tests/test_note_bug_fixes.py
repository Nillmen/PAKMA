# -*- coding: utf-8 -*-
"""Regression cho 6 lỗi trong `note_bug` + ẩn lưới neo cho đa giác.

Chạy:  py -m pytest tests/test_note_bug_fixes.py -v

  Bug 1: Neo ngoài lưới 3x3 (tam giác p0/p1/p2/apex) không bị mất khi mở/OK.
  Bug 2: Preview thiết kế phải đi qua coordsys (khớp lúc chạy).
  Bug 3: Neo widget 2 điểm mút preview theo TỪNG trục (không "tất cả hoặc không").
  Bug 4: Toạ độ khối PM (tâm) không trôi khi lưu/mở.
  Bug 5: _rect khối PM cập nhật theo symbolSize (neo đọc đúng kích thước).
  Bug 6: Ô công thức arrow/vector đồng nhất ngữ cảnh + thông báo với đối tượng khác.
  Polygon: OrtSheet ẩn khối chọn điểm neo, X/Y luôn theo tâm.
  Input Controls: 6 widget nhập liệu neo hoạt động không cần view; bấm neo DỜI vật.
"""
import importlib

import pytest
from PyQt6.QtCore import QPointF
from PyQt6.QtWidgets import QGraphicsScene

from conftest import put_on_scene
from gui.dlg.ort_sheet import OrtSheet
from gui.dlg.endpunkt_sheet import EndpunktSheet
from gui.input.formula_line_edit import (
    FormulaLineEdit, SEVERITY_BLOCK, SEVERITY_WARN,
)
from gui.widget.triangle_widget import TriangleWidget
from gui.widget.rect_widget import RectWidget
from gui.widget.polygon_widget import PolygonWidget
from gui.widget.arrow_widget import ArrowWidget
from gui.widget.vector_widget import VectorWidget
from gui.widget.coordinate_widget import CoordinateWidget
from gui.widget.pm_widget import PMWidget


def _open_sheet(widget, cls):
    pd = widget.create_property_dialog()
    return pd, next(s for s in pd.sheets if isinstance(s, cls))


# --------------------------------------------------------------------- Bug 1
def test_bug1_triangle_vertex_anchor_survives_open_save(qtbot):
    scene = QGraphicsScene()
    tri = TriangleWidget("tri1")
    scene.addItem(tri)
    tri.setPos(200.0, 300.0)
    tri.model.put("selfanchor", "p0")
    pos0 = QPointF(tri.pos())

    pd, ort = _open_sheet(tri, OrtSheet)
    qtbot.addWidget(pd)
    assert ort._selected_anchor() == "p0"
    assert tri.pos() == pos0

    pd.save_properties()
    tri.update_from_model()
    assert tri.model.get_string("selfanchor", "") == "p0"
    assert tri.pos() == pos0


# --------------------------------------------------------------------- Bug 2
def test_bug2_preview_matches_runtime_with_coordsys(qtbot):
    axes = CoordinateWidget(name="achsen1")
    r = RectWidget("r1")
    put_on_scene(axes, r)
    r.model.put("coordsys", "achsen1")
    r.model.put("xterm", "5")
    r.model.put("yterm", "5")
    r.setPos(0.0, 0.0)

    r.apply_design_location_preview()
    pos_preview = QPointF(r.pos())

    r.setPos(0.0, 0.0)
    r.apply_simulation_step(0.0)
    pos_runtime = QPointF(r.pos())

    assert pos_preview.x() == pytest.approx(pos_runtime.x(), abs=1e-6)
    assert pos_preview.y() == pytest.approx(pos_runtime.y(), abs=1e-6)
    assert (pos_preview - QPointF(0.0, 0.0)).manhattanLength() > 1e-6


# --------------------------------------------------------------------- Bug 3
def test_bug3_arrow_partial_term_preview_per_axis(qtbot):
    arrow = ArrowWidget("a1")
    put_on_scene(arrow)
    arrow.set_endpoints(QPointF(50.0, 300.0), QPointF(150.0, 300.0))
    arrow.model.put("xstartterm", "200")   # chi co truc X cua diem from

    arrow.apply_design_location_preview()
    fr = arrow.mapToScene(arrow.p_from)
    to = arrow.mapToScene(arrow.p_to)

    assert fr.x() == pytest.approx(200.0, abs=1e-6)
    assert fr.y() == pytest.approx(300.0, abs=1e-6)   # truc Y giu nguyen
    assert to.x() == pytest.approx(150.0, abs=1e-6)   # diem cuoi khong doi


# --------------------------------------------------------------------- Bug 4
def test_bug4_pm_center_coords_no_drift(qtbot):
    pm = PMWidget("pm1", "")
    put_on_scene(pm)
    pm.setPos(320.0, 420.0)
    assert float(pm.model.get("x")) == pytest.approx(320.0)
    assert float(pm.model.get("y")) == pytest.approx(420.0)

    pm._ignore_position_change = True
    pm.setPos(0.0, 0.0)
    pm._ignore_position_change = False
    pm.update_from_model()
    assert pm.pos() == QPointF(320.0, 420.0)

    rect = RectWidget("rect1")
    put_on_scene(rect)
    rect.setPos(200.0, 300.0)
    rect._ignore_position_change = True
    rect.setPos(0.0, 0.0)
    rect._ignore_position_change = False
    rect.update_from_model()
    assert rect.pos() == QPointF(200.0, 300.0)


# --------------------------------------------------------------------- Bug 5
def test_bug5_pm_rect_follows_symbol_size(qtbot):
    pm = PMWidget("pm1", "")
    put_on_scene(pm)
    for idx, expect in ((0, 24.0), (1, 36.0), (2, 54.0)):
        pm.apply_symbol_size(idx)
        assert pm._rect.width() == pytest.approx(expect)
        assert pm._rect.height() == pytest.approx(expect)
        tl = pm.self_anchor_local_point("topleft")
        assert tl.x() == pytest.approx(-expect / 2.0)
        assert tl.y() == pytest.approx(-expect / 2.0)


# --------------------------------------------------------------------- Bug 6
def test_bug6_arrow_context_and_message_parity(qtbot):
    scene = QGraphicsScene()
    scene.addItem(RectWidget("ball"))
    arrow = ArrowWidget("a1")
    scene.addItem(arrow)
    scene.addItem(VectorWidget("v1"))
    rect = RectWidget("r1")
    scene.addItem(rect)

    pd_a, endp = _open_sheet(arrow, EndpunktSheet)
    qtbot.addWidget(pd_a)
    edits = endp.findChildren(FormulaLineEdit)
    assert edits
    for e in edits:
        assert e._scene_ref is not None
        assert e._excluded_widget is arrow

    pd_r, ort = _open_sheet(rect, OrtSheet)
    qtbot.addWidget(pd_r)
    for text, want_sev in (("2 +", SEVERITY_BLOCK),
                           ("<Ghost>.centerx", SEVERITY_WARN)):
        endp.edit_x.setText(text)
        endp.edit_x._run_validation()
        ort.edit_x.setText(text)
        ort.edit_x._run_validation()
        assert endp.edit_x.severity() == want_sev
        assert ort.edit_x.severity() == want_sev
        msg_arrow = (endp.edit_x.get_error_message()
                     or endp.edit_x.get_warning_message())
        msg_rect = (ort.edit_x.get_error_message()
                    or ort.edit_x.get_warning_message())
        assert msg_arrow == msg_rect


# ----------------------------------------------------------- Polygon anchor
def test_polygon_hides_self_anchor_grid(qtbot):
    scene = QGraphicsScene()
    poly = PolygonWidget("poly1")
    scene.addItem(poly)
    poly.setPos(200.0, 300.0)

    pd, ort = _open_sheet(poly, OrtSheet)
    qtbot.addWidget(pd)
    assert ort._anchor_applies(poly) is False
    assert ort._anchor_box.isHidden() is True
    assert ort._selected_anchor() == "center"

    # Các hình khác vẫn hiện lưới neo
    rect = RectWidget("r1")
    scene.addItem(rect)
    pd2, ort2 = _open_sheet(rect, OrtSheet)
    qtbot.addWidget(pd2)
    assert ort2._anchor_box.isHidden() is False


# --------------------------------------------- 6 widget Input Controls
INPUT_CONTROLS = [
    ("gui.widget.button_widget", "ButtonWidget"),
    ("gui.widget.choice_widget", "ChoiceWidget"),
    ("gui.widget.edit_widget", "EditWidget"),
    ("gui.widget.option_widget", "OptionWidget"),
    ("gui.widget.scrollbar_widget", "ScrollbarWidget"),
    ("gui.widget.touchpad_widget", "TouchpadWidget"),
]


@pytest.mark.parametrize("mod, cls", INPUT_CONTROLS)
def test_input_control_anchor_click_moves_widget(qtbot, mod, cls):
    """Dialog dựng KHÔNG kèm view vẫn resolve được widget; bấm neo GIỮ NGUYÊN X/Y
    và DỜI vật để neo mới rơi đúng toạ độ cũ; OK không nhảy thêm."""
    C = getattr(importlib.import_module(mod), cls)
    scene = QGraphicsScene()
    w = C("obj1")
    scene.addItem(w)
    w.setPos(300.0, 400.0)
    mx, my = w.model_xy_from_pos(QPointF(300.0, 400.0))
    w.model.put("x", mx)
    w.model.put("y", my)
    pos0 = QPointF(w.pos())

    pd = w.create_property_dialog()          # parent=None (không có view)
    qtbot.addWidget(pd)
    assert pd.widget is w                     # nhờ widget=self
    ort = next(s for s in pd.sheets if isinstance(s, OrtSheet))
    assert ort._resolve_owner_widget() is w

    x0 = ort.edit_x.text()
    y0 = ort.edit_y.text()
    ort._anchor_buttons["topleft"].click()
    # X/Y giữ nguyên; vật dời CÙNG hướng nút (lên–trái).
    assert ort.edit_x.text() == x0
    assert ort.edit_y.text() == y0
    assert w.pos().x() < pos0.x() and w.pos().y() < pos0.y()
    # Điểm ĐỐI DIỆN neo (bottom-right) ghim đúng toạ độ cũ.
    br = w.mapToScene(w.self_anchor_local_point("bottomright"))
    assert br.x() == pytest.approx(pos0.x())
    assert br.y() == pytest.approx(pos0.y())

    # Ấn 'center' -> quay về giữa.
    ort._anchor_buttons["center"].click()
    assert w.pos().x() == pytest.approx(pos0.x())
    assert w.pos().y() == pytest.approx(pos0.y())

    # Ấn lặp cùng nút -> lần 2 không dịch; OK/mở lại không trôi.
    ort._anchor_buttons["topleft"].click()
    pos_moved = QPointF(w.pos())
    ort._anchor_buttons["topleft"].click()
    assert w.pos() == pos_moved
    pd.save_properties()
    w.update_from_model()
    assert w.pos().x() == pytest.approx(pos_moved.x())
    assert w.pos().y() == pytest.approx(pos_moved.y())
