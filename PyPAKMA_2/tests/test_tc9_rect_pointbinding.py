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
    MODE_ABSOLUTE, MODE_FIXED, MODE_RELATIVE, MODE_RELTO, PointBinding,
    point_attr, rect_from_points, resolve_point, resolve_point_live,
    resolve_rect, write_binding,
)
from model.widget_model import WidgetModel  # noqa: E402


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
    sheet.r_abs_cartesian.setChecked(True)
    sheet.combo_abs_kind.setCurrentIndex(sheet.combo_abs_kind.findData("const"))
    sheet.edit_x.setText(str(x))
    sheet.edit_y.setText(str(y))


def _set_displace(sheet, dx, dy):
    sheet._set_mode(MODE_ABSOLUTE)
    sheet.r_abs_cartesian.setChecked(True)
    sheet.combo_abs_kind.setCurrentIndex(sheet.combo_abs_kind.findData("versatz"))
    sheet.edit_x.setText(str(dx))
    sheet.edit_y.setText(str(dy))


def _set_null_absolute(sheet, x, y):
    sheet.combo_null_mode.setCurrentIndex(sheet.combo_null_mode.findData("absolute"))
    sheet.edit_null_x.setText(str(x))
    sheet.edit_null_y.setText(str(y))


def _set_null_relative(sheet, target, ref_point):
    sheet.combo_null_mode.setCurrentIndex(sheet.combo_null_mode.findData("relative"))
    sheet.combo_null_object.setCurrentIndex(sheet.combo_null_object.findData(target))
    sheet.combo_null_point.setCurrentIndex(sheet.combo_null_point.findData(ref_point))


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

    # Ô nhập Y hướng LÊN -> scene Y = -y_user (20 -> -20, 80 -> -80)
    assert float(rect1.model.get(ATTR_X)) == 10
    assert float(rect1.model.get(ATTR_Y)) == -80
    assert float(rect1.model.get(ATTR_WIDTH)) == 100
    assert float(rect1.model.get(ATTR_HEIGHT)) == 60


def test_y_axis_input_is_up_like_pypakma(qtbot):
    """Quy ước PyPAKMA: ô Y hướng LÊN; model/pap lưu Y-scene (Y xuống)."""
    from util.coord_convention import y_user_to_scene

    rect1, p1, p2, _dlg = _setup(qtbot)
    _set_absolute(p1, 0, 50)  # y_user = 50 (phía trên gốc)
    p1.save_properties(rect1.model)
    assert float(rect1.model.get(ATTR_Y)) == y_user_to_scene(50) == -50

    p1.load_properties(rect1.model)  # nạp lại -> hiển thị đúng y_user = 50
    assert p1.edit_y.value(0.0) == 50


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

    # rect2 P1 scene = (200,100); dy_user=5 -> dy_scene=-5 => P1 = (205,95).
    # P2: y_user=185 -> scene -185. Hộp bao: x=205, y=-185, w=100, h=280.
    assert float(rect1.model.get(ATTR_X)) == 205
    assert float(rect1.model.get(ATTR_Y)) == -185
    assert float(rect1.model.get(ATTR_WIDTH)) == 100
    assert float(rect1.model.get(ATTR_HEIGHT)) == 280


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

    # phi_user=0 -> dx=10, dy=0 => P1 scene = rect2 P2 (250,140)+(10,0) = (260,140).
    # P2 y_user=220 -> scene -220. Hộp bao: x=260, y=-220, w=100, h=360.
    assert float(rect1.model.get(ATTR_X)) == 260
    assert float(rect1.model.get(ATTR_Y)) == -220
    assert float(rect1.model.get(ATTR_WIDTH)) == 100
    assert float(rect1.model.get(ATTR_HEIGHT)) == 360


# ------------------------------------------------------- lưu property bag
def test_point_bindings_and_background_persist(qtbot):
    rect1, p1, p2, dlg = _setup(qtbot)
    _set_absolute(p1, 0, 0)
    _set_absolute(p2, 40, 30)
    # "Display in background" giờ là checkbox CHUNG ở footer dialog.
    dlg.cb_background.setChecked(True)
    dlg.save_properties()

    assert rect1.model.get_string(point_attr("P1", "mode")) == MODE_ABSOLUTE
    assert rect1.model.get_string(point_attr("P2", "mode")) == MODE_ABSOLUTE
    assert int(rect1.model.get_int(ATTR_DRAW_BACKGROUND, 0)) == 1
    assert float(rect1.model.get(ATTR_WIDTH)) == 40
    assert float(rect1.model.get(ATTR_HEIGHT)) == 30


# ------------------------------------------- absolute: Constant / Displace
def test_absolute_displace_with_absolute_null(qtbot):
    """Displace: P1 = null_point + (dx, dy)."""
    rect1, p1, p2, _dlg = _setup(qtbot)
    _set_displace(p1, 10, 20)
    _set_null_absolute(p1, 100, 100)
    _set_absolute(p2, 200, 200)
    p1.save_properties(rect1.model)
    p2.save_properties(rect1.model)

    # scene: null y_user=100 -> -100; dy_user=20 -> -20 => P1=(110,-120).
    # P2 y_user=200 -> -200. Hộp bao: x=110, y=-200, w=90, h=80.
    assert float(rect1.model.get(ATTR_X)) == 110
    assert float(rect1.model.get(ATTR_Y)) == -200
    assert float(rect1.model.get(ATTR_WIDTH)) == 90
    assert float(rect1.model.get(ATTR_HEIGHT)) == 80


def test_absolute_polar_with_null(qtbot):
    """Polar (r, phi) tuyệt đối: điểm = null_point + (r*cos, r*sin)."""
    rect1, p1, p2, _dlg = _setup(qtbot)
    p1._set_mode(MODE_ABSOLUTE)
    p1.r_abs_polar.setChecked(True)
    p1._on_abs_coord_changed()
    p1.edit_x.setText("50")   # r
    p1.edit_y.setText("0")    # phi
    _set_null_absolute(p1, 100, 100)
    _set_absolute(p2, 250, 180)
    p1.save_properties(rect1.model)
    p2.save_properties(rect1.model)

    # scene: null y_user=100 -> -100; phi=0 -> P1=(150,-100). P2 y_user=180 -> -180.
    # Hộp bao: x=150, y=-180, w=100, h=80.
    assert float(rect1.model.get(ATTR_X)) == 150
    assert float(rect1.model.get(ATTR_Y)) == -180
    assert float(rect1.model.get(ATTR_WIDTH)) == 100
    assert float(rect1.model.get(ATTR_HEIGHT)) == 80


def test_absolute_displace_null_relative(qtbot):
    """Null point tương đối: mốc = điểm P1/P2 của vật khác."""
    rect1, p1, p2, _dlg = _setup(qtbot)
    _set_displace(p1, 5, 5)
    _set_null_relative(p1, "rect2", "P2")  # rect2 P2 = (250,140)
    _set_absolute(p2, 355, 225)
    p1.save_properties(rect1.model)
    p2.save_properties(rect1.model)

    # Mốc = rect2 P2 scene (250,140); dy_user=5 -> -5 => P1=(255,135).
    # P2 y_user=225 -> scene -225. Hộp bao: x=255, y=-225, w=100, h=360.
    assert float(rect1.model.get(ATTR_X)) == 255
    assert float(rect1.model.get(ATTR_Y)) == -225
    assert float(rect1.model.get(ATTR_WIDTH)) == 100
    assert float(rect1.model.get(ATTR_HEIGHT)) == 360


def test_displace_and_null_persist(qtbot):
    """Các khoá p1_displace / p1_null_* được ghi vào property bag."""
    rect1, p1, p2, _dlg = _setup(qtbot)
    _set_displace(p1, 10, 20)
    _set_null_absolute(p1, 100, 100)
    _set_absolute(p2, 200, 200)
    p1.save_properties(rect1.model)
    p2.save_properties(rect1.model)

    assert int(rect1.model.get_int(point_attr("P1", "displace"), 0)) == 1
    assert rect1.model.get_string(point_attr("P1", "null_mode")) == "absolute"
    assert float(rect1.model.get(point_attr("P1", "null_x"))) == 100
    # null y_user=100 -> lưu scene -100
    assert float(rect1.model.get(point_attr("P1", "null_y"))) == -100


# ----------------------------------------------------- "Rel. to P2/P1"
def test_relto_places_point_on_sibling_plus_offset(qtbot):
    """Rel. to: P1 = P2 của cùng hình + (dx, dy)."""
    rect1, p1, p2, _dlg = _setup(qtbot)
    _set_absolute(p2, 100, 100)
    p2.save_properties(rect1.model)

    p1._set_mode(MODE_RELTO)
    p1.r_relto_cartesian.setChecked(True)
    p1.edit_relto_x.setText("10")
    p1.edit_relto_y.setText("20")
    p1.save_properties(rect1.model)

    # P2 y_user=100 -> scene -100; relto dy_user=20 -> -20 => P1=(110,-120).
    # Hộp bao: x=100, y=-120, w=10, h=20.
    assert float(rect1.model.get(ATTR_X)) == 100
    assert float(rect1.model.get(ATTR_Y)) == -120
    assert float(rect1.model.get(ATTR_WIDTH)) == 10
    assert float(rect1.model.get(ATTR_HEIGHT)) == 20


def test_relto_polar_and_persist(qtbot):
    """Rel. to hệ Polar + lưu key p1_mode='relto'."""
    rect1, p1, p2, _dlg = _setup(qtbot)
    _set_absolute(p2, 100, 100)
    p2.save_properties(rect1.model)

    p1._set_mode(MODE_RELTO)
    p1.r_relto_polar.setChecked(True)
    p1._on_relto_coord_changed()
    p1.edit_relto_x.setText("10")  # r
    p1.edit_relto_y.setText("0")   # phi
    p1.save_properties(rect1.model)

    assert rect1.model.get_string(point_attr("P1", "mode")) == MODE_RELTO
    # P2 y_user=100 -> scene -100; r=10, phi=0 => P1=(110,-100); y=-100
    assert float(rect1.model.get(ATTR_X)) == 100
    assert float(rect1.model.get(ATTR_Y)) == -100
    assert float(rect1.model.get(ATTR_WIDTH)) == 10


# ----------------------------------------------------- UI conventions
def test_link_title_follows_mode(qtbot):
    """Khung chi tiết đổi tiêu đề 'Link: <chế độ>' (không trùng tên tab P1)."""
    rect1, p1, p2, _dlg = _setup(qtbot)
    p1._set_mode(MODE_FIXED)
    assert p1._mode_text[MODE_FIXED] in p1._box.title()
    assert p1._mode_buttons[MODE_FIXED].text().startswith("\u2713")
    p1._set_mode(MODE_ABSOLUTE)
    assert p1._mode_text[MODE_ABSOLUTE] in p1._box.title()
    assert p1._mode_buttons[MODE_ABSOLUTE].text().startswith("\u2713")


def test_dependent_fields_follow_object_selection(qtbot):
    """Chưa chọn vật -> Point/dx/dy bị khoá; chọn vật -> mở khoá."""
    rect1, p1, p2, _dlg = _setup(qtbot)
    p1._set_mode(MODE_RELATIVE)
    p1.combo_object.setCurrentIndex(0)  # placeholder
    assert not p1.edit_dx.isEnabled()
    assert not p1.combo_point.isEnabled()
    p1.combo_object.setCurrentIndex(p1.combo_object.findData("rect2"))
    assert p1.edit_dx.isEnabled()
    assert p1.combo_point.isEnabled()


# ----------------------------------------------------- Oval (bbox) + tab order
def test_oval_supports_point_binding_bbox(qtbot):
    """Oval dùng chung adapter bbox: P1/P2 là 2 góc hộp bao."""
    from gui.widget.oval_widget import OvalWidget

    oval = OvalWidget("oval1")
    put_on_scene(oval)
    oval.model.put(ATTR_WIDTH, 80)
    oval.model.put(ATTR_HEIGHT, 40)
    assert OvalWidget.supports_point_binding is True

    dlg = oval.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    p1 = next(s for s in dlg.sheets
              if isinstance(s, PointBindingSheet) and s.point_name == "P1")
    p2 = next(s for s in dlg.sheets
              if isinstance(s, PointBindingSheet) and s.point_name == "P2")
    assert p1.geometry.kind == "bbox"

    _set_absolute(p1, 10, 20)
    _set_absolute(p2, 90, 60)
    p1.save_properties(oval.model)
    p2.save_properties(oval.model)
    # Y-up: y_user 20/60 -> scene -20/-60 => hộp bao (10,-60,80,40)
    assert float(oval.model.get(ATTR_X)) == 10
    assert float(oval.model.get(ATTR_Y)) == -60
    assert float(oval.model.get(ATTR_WIDTH)) == 80
    assert float(oval.model.get(ATTR_HEIGHT)) == 40


def test_triangle_p1p2p3_absolute(qtbot):
    """Triangle: 3 tab P1/P2/P3 đặt 3 đỉnh (toạ độ scene, Y-lên khi nhập)."""
    from gui.widget.triangle_widget import TriangleWidget

    tri = TriangleWidget("tri1")
    put_on_scene(tri)
    dlg = tri.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    sheets = {s.point_name: s for s in dlg.sheets
              if isinstance(s, PointBindingSheet)}
    assert set(sheets) == {"P1", "P2", "P3"}

    for name, (x, y) in {"P1": (0, 0), "P2": (100, 0), "P3": (50, 80)}.items():
        sh = sheets[name]
        sh._set_mode("absolute")
        sh.edit_x.setText(str(x))
        sh.edit_y.setText(str(y))
    dlg.save_properties()
    tri.update_from_model()

    poly = tri.polygon()
    sc = [tri.mapToScene(poly[i]) for i in range(3)]
    # Y-up: P3 user 80 -> scene -80.
    assert (round(sc[0].x(), 3), round(sc[0].y(), 3)) == (0, 0)
    assert (round(sc[1].x(), 3), round(sc[1].y(), 3)) == (100, 0)
    assert (round(sc[2].x(), 3), round(sc[2].y(), 3)) == (50, -80)


def test_triangle_relto_picks_reference_vertex(qtbot):
    """Triangle Rel-to: P3 theo P1 (đỉnh mốc chọn được) + offset."""
    from gui.widget.triangle_widget import TriangleWidget

    tri = TriangleWidget("tri1")
    put_on_scene(tri)
    dlg = tri.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    sheets = {s.point_name: s for s in dlg.sheets
              if isinstance(s, PointBindingSheet)}

    # P1 user (100,100) -> scene (100,-100); P2 scene (300,-100).
    sheets["P1"]._set_mode("absolute")
    sheets["P1"].edit_x.setText("100")
    sheets["P1"].edit_y.setText("100")
    sheets["P2"]._set_mode("absolute")
    sheets["P2"].edit_x.setText("300")
    sheets["P2"].edit_y.setText("100")
    # P3 = Rel-to P1, offset (20, +10 user) -> scene (120, -110).
    p3 = sheets["P3"]
    p3._set_mode("relto")
    p3.combo_relto_point.setCurrentIndex(p3.combo_relto_point.findData("P1"))
    p3.r_relto_cartesian.setChecked(True)
    p3.edit_relto_x.setText("20")
    p3.edit_relto_y.setText("10")
    dlg.save_properties()
    tri.update_from_model()

    poly = tri.polygon()
    sc = [tri.mapToScene(poly[i]) for i in range(3)]
    assert (round(sc[0].x(), 3), round(sc[0].y(), 3)) == (100, -100)
    assert (round(sc[2].x(), 3), round(sc[2].y(), 3)) == (120, -110)


def test_arrow_p1p2_absolute(qtbot):
    """Arrow (nhóm from/to): P1=đuôi, P2=đầu; tab P1/P2 trước Display."""
    from gui.widget.arrow_widget import ArrowWidget
    from gui.dlg.farb_sheet import FarbSheet
    from util.constants import ATTR_FROM, ATTR_TO

    arrow = ArrowWidget("arrow1")
    put_on_scene(arrow)
    dlg = arrow.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    p1 = next(s for s in dlg.sheets
              if isinstance(s, PointBindingSheet) and s.point_name == "P1")
    p2 = next(s for s in dlg.sheets
              if isinstance(s, PointBindingSheet) and s.point_name == "P2")
    assert p1.geometry.kind == "fromto"
    idx_p1 = next(i for i, s in enumerate(dlg.sheets) if s is p1)
    idx_disp = next(i for i, s in enumerate(dlg.sheets) if isinstance(s, FarbSheet))
    assert idx_p1 < idx_disp

    _set_absolute(p1, 0, 0)
    _set_absolute(p2, 100, 0)
    dlg.save_properties()
    arrow.update_from_model()

    pf = arrow.model.get_point(ATTR_FROM)
    pt = arrow.model.get_point(ATTR_TO)
    assert (round(pf[0], 3), round(pf[1], 3)) == (0, 0)
    assert (round(pt[0], 3), round(pt[1], 3)) == (100, 0)


def test_multivector_p1p2_absolute(qtbot):
    """MultiVector (x1/y1→x2/y2): P1/P2 tuyệt đối, Y-lên."""
    from gui.widget.multi_vector_widget import MultiVectorWidget
    from util.constants import ATTR_FROM_X, ATTR_FROM_Y, ATTR_TO_X, ATTR_TO_Y

    mv = MultiVectorWidget("mv1")
    put_on_scene(mv)
    dlg = mv.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    p1 = next(s for s in dlg.sheets
              if isinstance(s, PointBindingSheet) and s.point_name == "P1")
    p2 = next(s for s in dlg.sheets
              if isinstance(s, PointBindingSheet) and s.point_name == "P2")
    assert p1.geometry.kind == "fromto_xy"

    _set_absolute(p1, 10, 20)   # scene (10, -20)
    _set_absolute(p2, 110, 20)  # scene (110, -20)
    dlg.save_properties()

    assert float(mv.model.get(ATTR_FROM_X)) == 10
    assert float(mv.model.get(ATTR_FROM_Y)) == -20
    assert float(mv.model.get(ATTR_TO_X)) == 110
    assert float(mv.model.get(ATTR_TO_Y)) == -20


def test_polygon_single_points_tab_absolute(qtbot):
    """Polygon: MỘT tab Points (bảng P1..PN), không có tab P riêng; đặt đỉnh."""
    from gui.widget.polygon_widget import PolygonWidget
    from gui.dlg.polygon_points_sheet import PolygonPointsSheet

    poly = PolygonWidget("poly1")
    put_on_scene(poly)
    dlg = poly.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    # Không còn tab PointBindingSheet riêng cho polygon.
    assert not any(isinstance(s, PointBindingSheet) for s in dlg.sheets)
    sheet = next(s for s in dlg.sheets if isinstance(s, PolygonPointsSheet))
    sheet.load_properties(poly.model)

    for i, (x, y) in enumerate([(0, 0), (100, 0), (50, 80)]):
        _point, mode, _ref, xe, ye = sheet._rows[i]
        mode.setCurrentIndex(mode.findData("absolute"))
        sheet._sync_row_enabled(i)
        xe.setText(str(x))
        ye.setText(str(y))
    ok, _w, _m = sheet.validate_all_inputs()
    assert ok

    dlg.save_properties()
    poly.update_from_model()
    pts = poly._raw_points()
    got = [(round(poly.mapToScene(p).x(), 1), round(poly.mapToScene(p).y(), 1))
           for p in pts]
    assert got[:3] == [(0.0, 0.0), (100.0, 0.0), (50.0, -80.0)]


def test_polygon_points_cycle_guard(qtbot):
    """Polygon: P1 Rel-to P2 và P2 Rel-to P1 -> Save Guard chặn vòng."""
    from gui.widget.polygon_widget import PolygonWidget
    from gui.dlg.polygon_points_sheet import PolygonPointsSheet

    poly = PolygonWidget("poly2")
    put_on_scene(poly)
    dlg = poly.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    sheet = next(s for s in dlg.sheets if isinstance(s, PolygonPointsSheet))
    sheet.load_properties(poly.model)

    for i, ref in ((0, "P2"), (1, "P1")):
        _point, mode, rc, xe, ye = sheet._rows[i]
        mode.setCurrentIndex(mode.findData("relto"))
        sheet._sync_row_enabled(i)
        rc.setCurrentIndex(rc.findData(ref))
        xe.setText("10")
        ye.setText("0")

    ok, _w, _m = sheet.validate_all_inputs()
    assert ok is False


def test_p1p2_tabs_left_of_display(qtbot):
    """Tab P1/P2 nằm TRƯỚC tab Display cho rect, oval, circle."""
    from gui.widget.oval_widget import OvalWidget
    from gui.widget.circle_widget import CircleWidget
    from gui.widget.triangle_widget import TriangleWidget
    from gui.dlg.farb_sheet import FarbSheet

    for w in (RectWidget("r1"), OvalWidget("ov1"), CircleWidget("c1"),
              TriangleWidget("t1")):
        put_on_scene(w)
        dlg = w.create_property_dialog(parent=None)
        qtbot.addWidget(dlg)
        idx_p1 = next(i for i, s in enumerate(dlg.sheets)
                      if isinstance(s, PointBindingSheet) and s.point_name == "P1")
        idx_disp = next(i for i, s in enumerate(dlg.sheets) if isinstance(s, FarbSheet))
        assert idx_p1 < idx_disp, f"{type(w).__name__}: P1 phải ở trước Display"


# ----------------------------------------------------- "Show element names"
def test_show_names_checkbox_toggles_panel(qtbot):
    """Tick 'Show element names' bật cờ show_names trên WidgetPanel."""
    from gui.widget.widget_panel import WidgetPanel

    panel = WidgetPanel()
    rect1 = RectWidget("rect1")
    panel.addItem(rect1)
    dlg = rect1.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    p1, _p2 = _sheets(dlg)

    assert dlg.cb_show_names is not None
    assert p1.cb_show_names is dlg.cb_show_names
    dlg.cb_show_names.setChecked(True)
    assert panel.show_names is True
    # Hiện tên TẤT CẢ phần tử trên canvas (name_owner=None) để dễ chọn vật tham chiếu.
    assert panel.name_owner is None
    dlg.cb_show_names.setChecked(False)
    assert panel.show_names is False


# ------------------------------------- LIVE resolver (Phase 3, util thuần)
def _model_with_size(w=0.0, h=0.0):
    m = WidgetModel("m")
    m.put(ATTR_X, 0)
    m.put(ATTR_Y, 0)
    m.put(ATTR_WIDTH, w)
    m.put(ATTR_HEIGHT, h)
    return m


def test_live_resolve_absolute_displace_with_null():
    m = _model_with_size()
    write_binding(m, "P1", PointBinding(
        mode=MODE_ABSOLUTE, x=10, y=20, dx=10, dy=20, displace=True))
    m.put(point_attr("P1", "null_mode"), "absolute")
    m.put(point_attr("P1", "null_x"), 100)
    m.put(point_attr("P1", "null_y"), 100)
    write_binding(m, "P2", PointBinding(mode=MODE_ABSOLUTE, x=200, y=200))

    assert resolve_rect(m, lambda t, r: None) == (110, 120, 90, 80)


def test_live_resolve_relto_uses_sibling():
    m = _model_with_size()
    write_binding(m, "P1", PointBinding(mode=MODE_RELTO, dx=10, dy=20))
    write_binding(m, "P2", PointBinding(mode=MODE_ABSOLUTE, x=100, y=100))
    # P1 = P2(100,100) + (10,20) = (110,120) -> hộp bao (100,100,10,20)
    assert resolve_rect(m, lambda t, r: None) == (100, 100, 10, 20)


def test_live_resolver_visited_guard_falls_back():
    """Gặp lại điểm đang giải -> trả toạ độ hiện tại (thay cờ berechnend)."""
    m = _model_with_size(5, 6)  # hiện tại: x=0,y=0,w=5,h=6 -> P1=(0,0), P2=(5,6)
    visiting = {(id(m), "P1")}
    assert resolve_point_live(m, "P1", lambda t, r: None, visiting) == (0, 0)


# ------------------------------------- chặn vòng + engine hook
def test_cycle_reference_rejected(qtbot):
    rect1, p1, p2, _dlg = _setup(qtbot)
    p1._set_mode(MODE_RELATIVE)
    p1.combo_object.setCurrentIndex(p1.combo_object.findData("rect2"))
    p1.combo_point.setCurrentIndex(p1.combo_point.findData("P1"))
    p1.save_properties(rect1.model)  # rect1.P1 -> rect2

    scene = rect1.scene()
    rect2 = next(it for it in scene.items() if getattr(it, "name", "") == "rect2")
    dlg2 = rect2.create_property_dialog(parent=None)
    qtbot.addWidget(dlg2)
    q1, _q2 = _sheets(dlg2)
    q1.load_properties(rect2.model)
    q1._set_mode(MODE_RELATIVE)
    q1.combo_object.setCurrentIndex(q1.combo_object.findData("rect1"))
    q1.combo_point.setCurrentIndex(q1.combo_point.findData("P1"))

    ok, _wid, msg = q1.validate_all_inputs()
    assert ok is False
    assert "rect1" in msg


def test_background_flag_sends_to_back(qtbot):
    """'Display in background' đẩy zValue chìm sau (in_hintergrund_zeichnen)."""
    rect1, p1, p2, _dlg = _setup(qtbot)
    rect1.model.put("zorder", 0)
    rect1.update_from_model()
    z_front = rect1.zValue()

    rect1.model.put(ATTR_DRAW_BACKGROUND, 1)
    rect1.update_from_model()
    assert rect1.zValue() < z_front - 1000

    rect1.model.put(ATTR_DRAW_BACKGROUND, 0)
    rect1.update_from_model()
    assert abs(rect1.zValue() - z_front) < 1e-6


def test_engine_applies_point_binding_live(qtbot):
    from types import SimpleNamespace

    from util.app_settings import AppSettings

    rect1, p1, p2, _dlg = _setup(qtbot)
    _set_absolute(p1, 100, 100)
    _set_absolute(p2, 200, 180)
    p1.save_properties(rect1.model)
    p2.save_properties(rect1.model)

    old = AppSettings._instance
    AppSettings._instance = SimpleNamespace(point_binding_live=lambda: True)
    try:
        rect1.model.put(ATTR_X, 0)
        rect1.model.put(ATTR_Y, 0)
        rect1.apply_simulation_step(0.0, {})
    finally:
        AppSettings._instance = old

    assert abs(rect1._rect.width() - 100) < 1e-6
    assert abs(rect1._rect.height() - 80) < 1e-6


# ------------------------------------- Clock / Scale P1/P2 & dirty-check
def test_clock_and_scale_p1p2_absolute(qtbot):
    """Clock & Scale (bbox): P1/P2 đặt hộp bao theo quy ước Y hướng lên."""
    from gui.widget.clock_widget import ClockWidget
    from gui.widget.scale_widget import ScaleWidget
    from gui.dlg.farb_sheet import FarbSheet

    for w in (ClockWidget("clock1"), ScaleWidget("scale1")):
        put_on_scene(w)
        dlg = w.create_property_dialog(parent=None)
        qtbot.addWidget(dlg)
        p1, p2 = _sheets(dlg)
        idx_p1 = next(i for i, s in enumerate(dlg.sheets) if s is p1)
        idx_disp = next(i for i, s in enumerate(dlg.sheets) if isinstance(s, FarbSheet))
        assert idx_p1 < idx_disp

        _set_absolute(p1, 20, 40)    # scene (20, -40)
        _set_absolute(p2, 140, 100)  # scene (140, -100)
        dlg.save_properties()
        w.update_from_model()

        assert float(w.model.get(ATTR_X)) == 20
        assert float(w.model.get(ATTR_Y)) == -100
        assert float(w.model.get(ATTR_WIDTH)) == 120
        assert float(w.model.get(ATTR_HEIGHT)) == 60


def test_geometry_edits_preserved_when_p1p2_untouched(qtbot):
    """Dirty-check: sửa Position/Size/Formula ở Geometry mà KHÔNG chạm P1/P2
    -> P1/P2 không ghi đè và không xoá term; đồng bộ lại cache p1_x/p2_x."""
    from gui.dlg.ort_sheet import OrtSheet
    from util.constants import ATTR_TERM_X

    rect1, p1, p2, dlg = _setup(qtbot)
    _set_absolute(p1, 10, 20)
    _set_absolute(p2, 110, 80)
    dlg.save_properties()
    assert float(rect1.model.get(ATTR_X)) == 10
    assert float(rect1.model.get(ATTR_WIDTH)) == 100

    dlg2 = rect1.create_property_dialog(parent=None)
    qtbot.addWidget(dlg2)
    ort = next(s for s in dlg2.sheets if isinstance(s, OrtSheet))
    p1_b, p2_b = _sheets(dlg2)
    assert ort.edit_x.isEnabled() is True
    assert p1_b.is_dirty() is False and p2_b.is_dirty() is False

    ort.edit_w.setText("180")
    ort.edit_x.setText("<rect2>.centerx + 15")
    dlg2.save_properties()

    assert float(rect1.model.get(ATTR_WIDTH)) == 180
    assert rect1.model.get_string(ATTR_TERM_X, "") == "<rect2>.centerx + 15"
    assert float(rect1.model.get(point_attr("P2", "x"))) == float(rect1.model.get(ATTR_X)) + 180


def test_polygon_geometry_preserved_when_points_untouched(qtbot):
    """Polygon dirty-check: sửa Geometry mà không chạm tab Points -> không ghi đè."""
    from gui.dlg.ort_sheet import OrtSheet
    from gui.dlg.polygon_points_sheet import PolygonPointsSheet
    from gui.widget.polygon_widget import PolygonWidget
    from util.constants import ATTR_TERM_X

    poly = PolygonWidget("poly_dirty")
    put_on_scene(poly)
    dlg = poly.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    ort = next(s for s in dlg.sheets if isinstance(s, OrtSheet))
    pts_sheet = next(s for s in dlg.sheets if isinstance(s, PolygonPointsSheet))
    assert pts_sheet.is_dirty() is False

    ort.edit_x.setText("123 + 7")
    dlg.save_properties()
    assert poly.model.get_string(ATTR_TERM_X, "") == "123 + 7"


# ------------------------------------- Biến mô hình + Factor + Phi0 (PAKMA)
def test_resolve_point_variable_with_factor_cartesian_and_polar():
    """Biến mô hình * Factor (Cartesian Y-up + Polar kèm Phi0)."""
    import math

    # Cartesian Absolute: x = 50 + 20*3 = 110; y = 100 - 10*4 = 60 (Y-up -> trừ scene)
    b = PointBinding(mode=MODE_ABSOLUTE, var_x="vx", var_y="vy",
                     factor_x=20.0, factor_y=10.0)
    pt = resolve_point(b, lambda t, r: None, (0, 0),
                       null_point=(50.0, 100.0),
                       eval_var=lambda nm: {"vx": 3.0, "vy": 4.0}.get(nm))
    assert pt == pytest.approx((110.0, 60.0))

    # Polar Rel-to: r = 2 * 50 = 100; phi = 0 rad + Phi0=90 deg -> lên trên (0, -100)
    bp = PointBinding(mode=MODE_RELTO, polar=True,
                      var_x="L", var_y="theta",
                      factor_x=50.0, factor_y=1.0, phi0=90.0)
    pt2 = resolve_point(bp, lambda t, r: None, (0, 0),
                        sibling_point=(10.0, 20.0),
                        eval_var=lambda nm: {"L": 2.0, "theta": 0.0}.get(nm))
    assert pt2[0] == pytest.approx(10.0, abs=1e-6)
    assert pt2[1] == pytest.approx(-80.0, abs=1e-6)


def test_arrow_variable_factor_drives_force_vector_auto_live(qtbot):
    """Kịch bản PAKMA: Arrow P1 bám rect2.P1, P2 = Rel-to P1 + (Fx*20, Fy*20)
    -> tự chạy live khi bấm Play (không cần bật cờ point_binding_live)."""
    from gui.widget.arrow_widget import ArrowWidget
    from util.constants import ATTR_FROM, ATTR_TO

    rect2 = RectWidget("rect2")
    arrow = ArrowWidget("force1")
    put_on_scene(rect2, arrow)
    rect2.model.put(ATTR_X, 100)
    rect2.model.put(ATTR_Y, 200)
    rect2.model.put(ATTR_WIDTH, 40)
    rect2.model.put(ATTR_HEIGHT, 40)

    dlg = arrow.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    p1, p2 = _sheets(dlg)

    # P1 bám rect2.P1 (Relative, offset 0,0)
    p1._set_mode(MODE_RELATIVE)
    p1.combo_object.setCurrentIndex(p1.combo_object.findData("rect2"))
    p1.combo_point.setCurrentIndex(p1.combo_point.findData("P1"))
    p1.edit_dx.setText("0")
    p1.edit_dy.setText("0")

    # P2 = Rel-to P1 với biến Fx * 20, Fy * 20
    p2._set_mode(MODE_RELTO)
    p2.r_relto_cartesian.setChecked(True)
    p2._select_var(p2.combo_relto_var_x, "Fx")
    p2._select_var(p2.combo_relto_var_y, "Fy")
    p2._sync_relto_axis_rows()
    assert p2._stack_relto_x.currentIndex() == 1
    p2.edit_relto_factor_x.setText("20")
    p2.edit_relto_factor_y.setText("20")
    dlg.save_properties()

    assert arrow.model.get_string(point_attr("P2", "var_x")) == "Fx"
    assert float(arrow.model.get(point_attr("P2", "factor_x"))) == 20

    # Chạy 1 bước mô phỏng với Fx=3, Fy=2 (Y-up -> dy scene = -40)
    arrow.apply_simulation_step(0.1, {"Fx": 3.0, "Fy": 2.0})
    pf = arrow.model.get_point(ATTR_FROM)
    pt = arrow.model.get_point(ATTR_TO)
    assert (round(pf[0], 3), round(pf[1], 3)) == (100.0, 200.0)
    assert (round(pt[0], 3), round(pt[1], 3)) == (160.0, 160.0)


def test_canvas_drag_syncs_p1p2_cache_and_rename_updates_target(qtbot):
    """Kéo hình trên Canvas cập nhật cache p1_x/p1_y; đổi tên vật đích cập nhật p1_target."""
    rect1, p1, p2, dlg = _setup(qtbot)
    _set_absolute(p1, 10, 20)    # scene (10, -20)
    _set_absolute(p2, 110, 80)   # scene (110, -80) -> bbox (10, -80, 100, 60)
    dlg.save_properties()
    rect1.update_from_model()

    # Kéo rect1 sang vị trí mới trên scene
    rect1.setPos(rect1.pos_from_model_xy(300.0, 150.0))
    assert float(rect1.model.get(point_attr("P1", "x"))) == pytest.approx(300.0)
    assert float(rect1.model.get(point_attr("P1", "y"))) == pytest.approx(150.0)
    assert float(rect1.model.get(point_attr("P2", "x"))) == pytest.approx(400.0)
    assert float(rect1.model.get(point_attr("P2", "y"))) == pytest.approx(210.0)

    # Gắn rect1.P1 Relative -> rect2, rồi đổi tên rect2 -> target_box
    rect1.model.put(point_attr("P1", "target"), "rect2")
    rect1.model.put(point_attr("P1", "null_target"), "rect2")
    scene = rect1.scene()
    rect2 = next(it for it in scene.items() if getattr(it, "name", "") == "rect2")
    dlg2 = rect2.create_property_dialog(parent=None)
    qtbot.addWidget(dlg2)
    dlg2._rewrite_scene_references("rect2", "target_box")
    assert rect1.model.get_string(point_attr("P1", "target")) == "target_box"
    assert rect1.model.get_string(point_attr("P1", "null_target")) == "target_box"


def test_lookup_targets_triangle_vertex_accurately(qtbot):
    """_lookup dùng point_adapter() của vật đích -> bám đúng đỉnh P3 của Triangle."""
    from gui.widget.triangle_widget import TriangleWidget

    tri = TriangleWidget("tri_ref")
    rect = RectWidget("r_follow")
    put_on_scene(tri, rect)
    # Đặt 3 đỉnh tam giác rõ ràng
    tdlg = tri.create_property_dialog(parent=None)
    qtbot.addWidget(tdlg)
    tsheets = {s.point_name: s for s in tdlg.sheets if isinstance(s, PointBindingSheet)}
    for nm, (x, y) in {"P1": (0, 0), "P2": (100, 0), "P3": (50, 90)}.items():
        _set_absolute(tsheets[nm], x, y)
    tdlg.save_properties()
    tri.update_from_model()

    rdlg = rect.create_property_dialog(parent=None)
    qtbot.addWidget(rdlg)
    rp1, _rp2 = _sheets(rdlg)
    got = rp1._lookup("tri_ref", "P3")
    assert got is not None
    assert (round(got[0], 1), round(got[1], 1)) == (50.0, -90.0)


def test_single_point_widgets_p1_only(qtbot):
    """Nhóm 1-điểm (Text, TextArea, Image, MultiImage, Video, ChainVector):
    chỉ có 1 tab P1, ẩn nút Rel. to, đặt P1 giữ nguyên kích thước w/h."""
    from gui.widget.text_widget import TextWidget
    from gui.widget.text_area_widget import TextAreaWidget
    from gui.widget.image_widget import ImageWidget, MultiImageWidget
    from gui.widget.video_widget import VideoWidget
    from gui.widget.chain_vector_widget import ChainVectorWidget

    for w in (TextWidget("txt1"), TextAreaWidget("ta1"), ImageWidget("img1"),
              MultiImageWidget("mimg1"), VideoWidget("vid1")):
        put_on_scene(w)
        orig_w = float(w.model.get(ATTR_WIDTH, w._rect.width()))
        orig_h = float(w.model.get(ATTR_HEIGHT, w._rect.height()))
        dlg = w.create_property_dialog(parent=None)
        qtbot.addWidget(dlg)
        psheets = [s for s in dlg.sheets if isinstance(s, PointBindingSheet)]
        assert [s.point_name for s in psheets] == ["P1"], type(w).__name__
        p1 = psheets[0]
        assert p1._mode_buttons[MODE_RELTO].isHidden() is True

        _set_absolute(p1, 75, 45)  # scene (75, -45)
        dlg.save_properties()
        assert float(w.model.get(ATTR_X)) == 75
        assert float(w.model.get(ATTR_Y)) == -45
        assert float(w.model.get(ATTR_WIDTH, orig_w)) == pytest.approx(orig_w)
        assert float(w.model.get(ATTR_HEIGHT, orig_h)) == pytest.approx(orig_h)

    # ChainVectorWidget: lưu posx/posy qua SinglePosXYGeometry
    cv = ChainVectorWidget("cv1")
    put_on_scene(cv)
    dlg_cv = cv.create_property_dialog(parent=None)
    qtbot.addWidget(dlg_cv)
    psheets = [s for s in dlg_cv.sheets if isinstance(s, PointBindingSheet)]
    assert [s.point_name for s in psheets] == ["P1"]
    _set_absolute(psheets[0], 130, 60)  # scene (130, -60)
    dlg_cv.save_properties()
    assert float(cv.model.get("posx")) == 130
    assert float(cv.model.get("posy")) == -60


def test_relto_prefill_and_relative_show_names_ui(qtbot):
    """Bấm sang Rel. to tự điền khoảng lệch thực tế (tránh bẹp hình);
    Show element names nằm dùng chung ở footer dialog; hình 2 điểm ẩn Reference point."""
    rect1, p1, _p2, dlg = _setup(qtbot)
    # rect1: x=0, y=0, w=100, h=60 -> P1=(0,0), P2=(100,60) -> P1-P2=(-100,-60 scene) -> user=(-100,+60)
    assert p1._relto_ref_row.isHidden() is True
    assert dlg.cb_show_names is not None
    assert p1.cb_show_names is dlg.cb_show_names

    p1._mode_buttons[MODE_RELTO].click()
    assert float(p1.edit_relto_x.text()) == pytest.approx(-100.0)
    assert float(p1.edit_relto_y.text()) == pytest.approx(60.0)


def test_relative_auto_live_follows_moving_bbox_during_play(qtbot):
    """Mục 1: Vật Relative tự bám live khi bấm Play (kể cả khi point_binding_live=False)
    và đọc đúng toạ độ LIVE trên scene khi vật đích chạy bằng công thức Geometry."""
    from util.constants import ATTR_TERM_X, ATTR_TERM_Y

    leader = RectWidget("leader")
    follower = RectWidget("follower")
    put_on_scene(leader, follower)

    leader.model.put(ATTR_X, 0)
    leader.model.put(ATTR_Y, 0)
    leader.model.put(ATTR_WIDTH, 40)
    leader.model.put(ATTR_HEIGHT, 40)
    leader.model.put(ATTR_TERM_X, "20 + 50 * t")
    leader.model.put(ATTR_TERM_Y, "0")
    leader.update_from_model()

    dlg = follower.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    p1, p2 = _sheets(dlg)
    p1._set_mode(MODE_RELATIVE)
    p1.combo_object.setCurrentIndex(p1.combo_object.findData("leader"))
    p1.combo_point.setCurrentIndex(p1.combo_point.findData("P1"))
    p1.edit_dx.setText("25")
    p1.edit_dy.setText("0")
    p2._set_mode(MODE_RELTO)
    p2.r_relto_cartesian.setChecked(True)
    p2.edit_relto_x.setText("60")
    p2.edit_relto_y.setText("-30")  # user -30 -> scene +30
    dlg.save_properties()
    follower.update_from_model()

    # Giả lập 1 bước Play tại t=2.0 -> leader center x=120 => P1_x = 120 - 20 = 100
    leader.apply_simulation_step(2.0, {"t": 2.0})
    follower.apply_simulation_step(2.0, {"t": 2.0})

    lead_p1 = leader.read_point_live("P1")
    foll_p1 = follower.read_point_live("P1")
    assert foll_p1[0] == pytest.approx(lead_p1[0] + 25.0, abs=1e-4)
    assert foll_p1[1] == pytest.approx(lead_p1[1], abs=1e-4)
    assert follower._rect.width() == pytest.approx(60.0, abs=1e-4)
    assert follower._rect.height() == pytest.approx(30.0, abs=1e-4)

    # Reset về chế độ thiết kế xoá cờ runtime geometry
    leader.update_from_model()
    assert getattr(leader, "_has_runtime_geometry", False) is False


def test_design_drag_cascade_moves_relative_chain(qtbot):
    """Mục 2a: Kéo vật A lúc thiết kế -> chuỗi B (Relative A) -> C (Relative B)
    tự trượt theo ngay lập tức qua Widget.cascade_formula_updates."""
    from gui.widget.widget import Widget

    a = RectWidget("boxA")
    b = RectWidget("boxB")
    c = RectWidget("boxC")
    put_on_scene(a, b, c)
    for w, x in ((a, 0), (b, 50), (c, 100)):
        w.model.put(ATTR_X, x)
        w.model.put(ATTR_Y, 0)
        w.model.put(ATTR_WIDTH, 40)
        w.model.put(ATTR_HEIGHT, 40)
        w.update_from_model()

    for child, target_name, dx in ((b, "boxA", 50), (c, "boxB", 50)):
        dlg = child.create_property_dialog(parent=None)
        qtbot.addWidget(dlg)
        p1, p2 = _sheets(dlg)
        p1._set_mode(MODE_RELATIVE)
        p1.combo_object.setCurrentIndex(p1.combo_object.findData(target_name))
        p1.combo_point.setCurrentIndex(p1.combo_point.findData("P1"))
        p1.edit_dx.setText(str(dx))
        p1.edit_dy.setText("0")
        p2._set_mode(MODE_RELTO)
        p2.r_relto_cartesian.setChecked(True)
        p2.edit_relto_x.setText("40")
        p2.edit_relto_y.setText("-40")
        dlg.save_properties()
        child.update_from_model()

    # Kéo boxA sang (200, 100) và lan cascade thiết kế
    a.setPos(a.pos_from_model_xy(200.0, 100.0))
    Widget.cascade_formula_updates(a)

    assert float(b.model.get(ATTR_X)) == pytest.approx(250.0)
    assert float(b.model.get(ATTR_Y)) == pytest.approx(100.0)
    assert float(c.model.get(ATTR_X)) == pytest.approx(300.0)
    assert float(c.model.get(ATTR_Y)) == pytest.approx(100.0)


def test_polygon_points_variable_and_factor_live(qtbot):
    """Mục 2b: Polygon tab Points hỗ trợ gắn biến mô hình * Factor và chạy live."""
    from gui.widget.polygon_widget import PolygonWidget
    from gui.dlg.polygon_points_sheet import PolygonPointsSheet

    poly = PolygonWidget("poly_var")
    put_on_scene(poly)
    dlg = poly.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    sheet = next(s for s in dlg.sheets if isinstance(s, PolygonPointsSheet))
    sheet.load_properties(poly.model)

    # Đặt P1=(0,0), P2=(100,0), P3 gắn biến vx*15 và vy*10
    for i, (x, y) in enumerate([(0, 0), (100, 0)]):
        _pt, mode, _ref, xe, ye = sheet._rows[i]
        mode.setCurrentIndex(mode.findData("absolute"))
        sheet._sync_row_enabled(i)
        xe.setText(str(x))
        ye.setText(str(y))

    _pt3, mode3, _ref3, xe3, ye3 = sheet._rows[2]
    vx_cb, vy_cb = sheet._var_rows[2]
    mode3.setCurrentIndex(mode3.findData("absolute"))
    sheet._sync_row_enabled(2)
    vx_cb.addItem("vx", "vx")
    vy_cb.addItem("vy", "vy")
    vx_cb.setCurrentIndex(vx_cb.findData("vx"))
    vy_cb.setCurrentIndex(vy_cb.findData("vy"))
    assert xe3.text() == "1"
    assert ye3.text() == "1"
    xe3.setText("15")
    ye3.setText("10")

    ok, _w, _m = sheet.validate_all_inputs()
    assert ok
    dlg.save_properties()

    # Mở lại dialog: giữ đúng biến và Factor
    dlg2 = poly.create_property_dialog(parent=None)
    qtbot.addWidget(dlg2)
    sheet2 = next(s for s in dlg2.sheets if isinstance(s, PolygonPointsSheet))
    sheet2.load_properties(poly.model)
    vx2, vy2 = sheet2._var_rows[2]
    _, _, _, xe2, ye2 = sheet2._rows[2]
    assert vx2.currentData() == "vx"
    assert vy2.currentData() == "vy"
    assert float(xe2.text()) == pytest.approx(15.0)
    assert float(ye2.text()) == pytest.approx(10.0)

    # Chạy 1 bước Play với vx=4, vy=6 -> P3 = (60, -60 scene)
    poly.apply_simulation_step(0.1, {"vx": 4.0, "vy": 6.0})
    pts = poly._raw_points()
    p3_scene = poly.mapToScene(pts[2])
    assert p3_scene.x() == pytest.approx(60.0, abs=1e-3)
    assert p3_scene.y() == pytest.approx(-60.0, abs=1e-3)
