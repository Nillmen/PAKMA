"""Kiểm thử TC9-13: CircleWidget (zKreis, id 6) 2 điểm điều khiển chuẩn PAKMA Delphi."""
# -*- coding: utf-8 -*-
"""TC7 CircleWidget Tests: Linh kiện TKreis (zKreis, id 6) của PAKMA Borland Delphi 5.0.

Kiểm tra:
- Khởi tạo mặc định: tâm p_from (0, 0), điểm mút p_to trên vành tròn xác định bán kính R = 40.
- Cơ chế 2 điểm mút qua ArrowWidgetModifier: p_from (tâm) và p_to (bán kính).
- Điểm kéo mút có cờ ItemIgnoresTransformations để không bị scale theo zoom của View.
- Kéo p_to về trùng p_from: R = 0 (hình tròn co nhỏ biến mất hoàn toàn).
- BoundingRect và shape() luôn hữu hạn và an toàn ngay cả khi R = 0.
- Các điểm neo trực nhật: center, startx, endx, left, right, top, bottom.
- Đăng ký công cụ trong palette và menu chuột phải (ANIMATION_WIDGET_MAP, LABELS, GROUPS).
- Hộp thoại thuộc tính đa tab (FusspunktSheet, EndpunktSheet, FarbSheet, CoordinateSystemSheet).
- Đồng bộ trục Y hướng lên ở FusspunktSheet, EndpunktSheet và WidgetWrapper.
"""
import math
import pytest
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QImage, QPainter
from PyQt6.QtWidgets import QGraphicsItem

from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
from gui.dlg.point_binding_sheet import PointBindingSheet
from gui.dlg.farb_sheet import FarbSheet
from gui.widget.circle_widget import CircleWidget
from gui.widget.widget_panel import (
    ANIMATION_WIDGET_MAP, ANIMATION_WIDGET_LABELS, ANIMATION_WIDGET_GROUPS
)
from pme.script.widget_wrapper import WidgetWrapper
from util.constants import Icons, SHAPE_PREFIX_CIRCLE, CIRCLE_DEFAULT_RADIUS, ATTR_FROM, ATTR_TO


def test_circle_widget_initialization(qtbot):
    """CircleWidget khởi tạo với đúng tên prefix, bán kính mặc định và 2 điểm mút."""
    circle = CircleWidget("tron1")
    assert circle.name == "tron1"
    assert circle.PREFIX == SHAPE_PREFIX_CIRCLE
    assert math.isclose(circle.radius(), CIRCLE_DEFAULT_RADIUS, rel_tol=1e-4)

    # 2 điểm mút cục bộ
    assert circle.p_from == QPointF(0.0, 0.0)
    assert math.isclose(circle.p_to.x(), CIRCLE_DEFAULT_RADIUS, rel_tol=1e-4)
    assert math.isclose(circle.p_to.y(), 0.0, abs_tol=1e-4)

    # Không dùng 8 hộp co giãn tĩnh mà dùng 2 điểm neo ArrowWidgetModifier
    assert circle.is_resizable is False
    assert circle.is_rotatable is False
    assert hasattr(circle, "arrow_modifier")
    assert circle.arrow_modifier is not None


def test_arrow_handle_ignores_transformations(qtbot):
    """Các điểm kéo mút của ArrowWidgetModifier không bị biến dạng/scale khi zoom View."""
    circle = CircleWidget("tron1")
    mod = circle.arrow_modifier
    assert mod.from_handle.flags() & QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations
    assert mod.to_handle.flags() & QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations


def test_circle_widget_shrink_to_zero_disappear(qtbot):
    """Kéo điểm mút về trùng tâm thì R = 0, hình tròn biến mất nhưng không lỗi hình học."""
    circle = CircleWidget("tron1")
    # Đặt điểm ngọn về đúng tâm (0, 0)
    circle.set_to_point(0.0, 0.0)
    assert math.isclose(circle.radius(), 0.0, abs_tol=1e-4)

    # rect() trả về rỗng tại tâm
    r = circle.rect()
    assert r.width() == 0.0
    assert r.height() == 0.0

    # boundingRect() vẫn hoàn toàn hữu hạn, không có NaN/Inf
    br = circle.boundingRect()
    assert math.isfinite(br.x()) and math.isfinite(br.y())
    assert math.isfinite(br.width()) and math.isfinite(br.height())
    assert br.width() > 0.0
    assert br.height() > 0.0

    # shape() vẫn tạo vùng bắt chuột nhỏ (hit_r >= 6.0) để người dùng chọn lại được
    sh = circle.shape()
    assert not sh.isEmpty()
    assert sh.contains(QPointF(0.0, 0.0))

    # Test paint không ném exception khi R = 0
    img = QImage(200, 200, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.white)
    painter = QPainter(img)
    try:
        circle.paint(painter, None)
        circle.setSelected(True)
        circle.paint(painter, None)
    finally:
        painter.end()


def test_circle_widget_expand_and_rotate_radius(qtbot):
    """Bán kính mở rộng và xoay theo vị trí điểm mút p_to."""
    circle = CircleWidget("tron1")

    # Kéo p_to tới vị trí (30, 40) -> Bán kính là sqrt(30^2 + 40^2) = 50.0
    circle.set_to_point(30.0, 40.0)
    assert math.isclose(circle.radius(), 50.0, rel_tol=1e-4)

    # Đặt lại bán kính bằng set_radius giữ nguyên hướng
    circle.set_radius(100.0)
    assert math.isclose(circle.radius(), 100.0, rel_tol=1e-4)
    assert math.isclose(circle.p_to.x(), 60.0, rel_tol=1e-4)
    assert math.isclose(circle.p_to.y(), 80.0, rel_tol=1e-4)


def test_circle_widget_anchor_positions(qtbot):
    """Điểm neo trực nhật hỗ trợ cả tâm, 2 điểm mút và 4 hướng trái/phải/trên/dưới."""
    circle = CircleWidget("tron1")
    circle.setPos(100.0, 200.0)
    circle.set_to_point(50.0, 0.0)  # R = 50

    # Tâm
    center = circle.get_anchor_scene_pos("center")
    assert center == QPointF(100.0, 200.0)

    # 2 đầu mút
    start = circle.get_anchor_scene_pos("startx")
    end = circle.get_anchor_scene_pos("endx")
    assert start == QPointF(100.0, 200.0)
    assert end == QPointF(150.0, 200.0)

    # 4 hướng biên
    left = circle.get_anchor_scene_pos("left")
    right = circle.get_anchor_scene_pos("right")
    top = circle.get_anchor_scene_pos("top")
    bottom = circle.get_anchor_scene_pos("bottom")
    assert left == QPointF(50.0, 200.0)
    assert right == QPointF(150.0, 200.0)
    assert top == QPointF(100.0, 150.0)
    assert bottom == QPointF(100.0, 250.0)


def test_circle_widget_palette_and_labels_registration():
    """CircleWidget được đăng ký đầy đủ trong ANIMATION_WIDGET_MAP, LABELS và GROUPS."""
    assert Icons.SHAPE_CIRCLE in ANIMATION_WIDGET_MAP
    assert ANIMATION_WIDGET_MAP[Icons.SHAPE_CIRCLE] is CircleWidget

    assert Icons.SHAPE_CIRCLE in ANIMATION_WIDGET_LABELS
    key, label = ANIMATION_WIDGET_LABELS[Icons.SHAPE_CIRCLE]
    assert key == "ui.tool_circle"
    assert label == "Circle"

    # Kiểm tra nằm trong nhóm Shapes
    shapes_group = next(g for g in ANIMATION_WIDGET_GROUPS if g[0] == "ui.group_shapes")
    assert Icons.SHAPE_CIRCLE in shapes_group[3]


def test_circle_widget_property_dialog(qtbot):
    """CircleWidget: P1 (tâm) + P2 (điểm vành) dùng PointBindingSheet (thay CircleCenter/Radius)."""
    circle = CircleWidget("tron1")
    dialog = circle.create_property_dialog()
    qtbot.addWidget(dialog)

    sheet_types = [type(s) for s in dialog.sheets]
    assert FarbSheet in sheet_types
    assert CoordinateSystemSheet in sheet_types

    p1 = dialog.find_point_sheet("P1")
    p2 = dialog.find_point_sheet("P2")
    # Circle dùng adapter from/to (P1 = from/tâm, P2 = to/điểm vành).
    assert p1 is not None and p1.geometry.kind == "fromto"
    assert p2 is not None and p2.geometry.kind == "fromto"


def test_circle_widget_y_up_convention(qtbot):
    """P1/P2 hiển thị/lưu Y theo quy ước Y hướng lên (Y_user = -Y_scene)."""
    circle = CircleWidget("tron1")
    # Tâm scene (100,200); điểm vành scene (100,150) -> user Y lần lượt -200, -150.
    circle.set_endpoints(QPointF(100.0, 200.0), QPointF(100.0, 150.0))

    dialog = circle.create_property_dialog()
    qtbot.addWidget(dialog)
    p1 = dialog.find_point_sheet("P1")
    p2 = dialog.find_point_sheet("P2")
    p1.load_properties(circle.model)
    p2.load_properties(circle.model)

    assert p1.edit_y.text() == "-200"
    assert p2.edit_y.text() == "-150"

    # Nhập P2 y_user = 50 -> lưu scene y = -50
    p2.edit_y.setText("50")
    dialog.save_properties()

    pt_to = circle.model.get_point(ATTR_TO)
    assert pt_to[1] == -50.0


def test_circle_widget_script_wrapper_y_up():
    """WidgetWrapper cho CircleWidget trả về tọa độ tâm theo chuẩn Y hướng lên."""
    circle = CircleWidget("tron1")
    circle.setPos(150.0, 250.0)
    circle.set_to_point(40.0, 0.0)

    wrapper = WidgetWrapper(circle, None, None)
    # Tâm tại scene (150, 250) -> getX() = 150, getY() = -250 (Y hướng lên)
    assert wrapper.getX() == 150.0
    assert wrapper.getY() == -250.0
    assert wrapper.getCenterX() == 150.0
    assert wrapper.getCenterY() == -250.0


def test_circle_widget_no_arrow_attributes():
    """CircleWidget không lưu các thuộc tính đặc thù của mũi tên như breadth, headdesign."""
    from util.constants import ATTR_BREADTH, ATTR_DESIGN_HEAD
    circle = CircleWidget("tron1")
    assert circle.breadth is None
    assert circle.head_design is None
    assert circle.model.get(ATTR_BREADTH) is None
    assert circle.model.get(ATTR_DESIGN_HEAD) is None


def test_circle_widget_handle_hints():
    """Các handle của CircleWidget hiển thị nhãn Center point (P1) và Radius / Perimeter point (P2)."""
    circle = CircleWidget("tron1")
    from_hint = circle.arrow_modifier.from_handle._hint_text()
    to_hint = circle.arrow_modifier.to_handle._hint_text()

    assert "Center point (P1)" in from_hint or "Tâm" in from_hint or "Mittelpunkt" in from_hint
    assert "Radius / Perimeter point (P2)" in to_hint or "bán kính" in to_hint.lower() or "Radius" in to_hint


def test_circle_radius_token_in_formula_and_wrapper(qtbot):
    """Token <tron1>.radius hoạt động trong FormulaLineEdit, _eval_bound_term và WidgetWrapper.getRadius()."""
    from PyQt6.QtWidgets import QGraphicsScene
    from gui.widget.rect_widget import RectWidget

    scene = QGraphicsScene()
    circle = CircleWidget("tron1")
    scene.addItem(circle)
    circle.set_endpoints(QPointF(100.0, 200.0), QPointF(165.0, 200.0))  # R = 65

    rect = RectWidget("rect1")
    scene.addItem(rect)

    assert math.isclose(rect._eval_bound_term("<tron1>.radius + 10", {}, is_x=True), 75.0, rel_tol=1e-4)
    wrapper = WidgetWrapper(circle, scene, None)
    assert math.isclose(wrapper.getRadius(), 65.0, rel_tol=1e-4)

    dlg = circle.create_property_dialog()
    qtbot.addWidget(dlg)
    assert dlg.find_point_sheet("P1") is not None


def test_circle_p1p2_absolute_sets_center_and_perimeter(qtbot):
    """P1=absolute tâm, P2=absolute điểm vành -> from/to cập nhật, R = khoảng cách."""
    circle = CircleWidget("tron1")
    dlg = circle.create_property_dialog()
    qtbot.addWidget(dlg)
    p1 = dlg.find_point_sheet("P1")
    p2 = dlg.find_point_sheet("P2")

    # Tâm user (100, 200) -> scene (100, -200); vành user (140, 200) -> scene (140, -200)
    for sheet, x in ((p1, "100"), (p2, "140")):
        sheet._set_mode("absolute")
        sheet.edit_x.setText(x)
        sheet.edit_y.setText("200")
    dlg.save_properties()
    circle.update_from_model()

    assert circle.scenePos() == QPointF(100.0, -200.0)
    assert math.isclose(circle.radius(), 40.0, rel_tol=1e-4)


def test_circle_p2_relto_p1_keeps_radius_when_center_moves(qtbot):
    """P2 = 'Rel. to P1' + offset -> dời tâm thì bán kính R giữ nguyên (tiện ích cũ nay là 1 chế độ)."""
    circle = CircleWidget("tron1")
    dlg = circle.create_property_dialog()
    qtbot.addWidget(dlg)
    p1 = dlg.find_point_sheet("P1")
    p2 = dlg.find_point_sheet("P2")

    p1._set_mode("absolute")
    p1.edit_x.setText("250")
    p1.edit_y.setText("-300")           # scene tâm (250, 300)
    p2._set_mode("relto")
    p2.r_relto_cartesian.setChecked(True)
    p2.edit_relto_x.setText("40")       # dx = +40 (R)
    p2.edit_relto_y.setText("0")        # dy = 0
    dlg.save_properties()
    circle.update_from_model()

    assert circle.scenePos() == QPointF(250.0, 300.0)
    assert math.isclose(circle.radius(), 40.0, rel_tol=1e-4)


def test_sync_document_and_start_simulation_with_circle_widget_no_breadth_crash(qtbot):
    """Regression: CircleWidget đặt breadth = None -> sync_document_from_views / nhấn Play không được ném TypeError."""
    from gui.main_view import MainView
    from gui.widget.arrow_widget import ArrowWidget
    from util.constants import ATTR_BREADTH

    mv = MainView()
    qtbot.addWidget(mv)
    circle = CircleWidget("Circle1")
    arrow = ArrowWidget("Arrow1")
    for w in (circle, arrow):
        mv.graph_view.canvas_scene.addItem(w)
        mv.graph_view.animation_widgets.append(w)

    mv.sync_document_from_views()
    by_name = {el.get("name"): el for el in mv.document.animation_elements}
    assert "Circle1" in by_name
    assert "breadth" not in by_name["Circle1"]
    assert circle.model.get(ATTR_BREADTH) is None
    assert "from" in by_name["Circle1"] and "to" in by_name["Circle1"]
    assert isinstance(by_name["Arrow1"].get("breadth"), float)

    # Nhấn Play (start_simulation -> _auto_create_script -> sync_document_from_views) chạy sạch
    mv.pme_engine.start_simulation()
    if mv.pme_engine.is_running:
        mv.pme_engine.run_or_stop()


