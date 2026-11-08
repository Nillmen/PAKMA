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
from gui.dlg.endpunkt_sheet import EndpunktSheet
from gui.dlg.fusspunkt_sheet import FusspunktSheet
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
    """CircleWidget tạo PropertyDialog với FusspunktSheet, EndpunktSheet, FarbSheet, CoordinateSystemSheet."""
    circle = CircleWidget("tron1")
    dialog = circle.create_property_dialog()
    qtbot.addWidget(dialog)

    sheet_types = [type(s) for s in dialog.sheets]
    assert FusspunktSheet in sheet_types
    assert EndpunktSheet in sheet_types
    assert FarbSheet in sheet_types
    assert CoordinateSystemSheet in sheet_types


def test_circle_widget_y_up_convention(qtbot):
    """FusspunktSheet và EndpunktSheet hiển thị và lưu tọa độ Y theo quy ước Y hướng lên."""
    circle = CircleWidget("tron1")
    # Đặt tâm tại scene (100, 200) -> Y user là -200
    # Đặt ngọn tại scene (100, 150) -> Y user là -150 (ở phía trên tâm)
    circle.set_endpoints(QPointF(100.0, 200.0), QPointF(100.0, 150.0))

    dialog = circle.create_property_dialog()
    qtbot.addWidget(dialog)

    sheet_fusspunkt = next(s for s in dialog.sheets if isinstance(s, FusspunktSheet))
    sheet_endpunkt = next(s for s in dialog.sheets if isinstance(s, EndpunktSheet))

    sheet_fusspunkt.load_properties(circle.model)
    sheet_endpunkt.load_properties(circle.model)

    # Nạp vào: Y hiển thị theo hệ user (Y hướng lên = -scene_y)
    assert sheet_fusspunkt.edit_y.text() == "-200"
    assert sheet_endpunkt.edit_y.text() == "-150"

    # Nhập giá trị mới: Y = 50 (hướng lên, phía trên gốc 0)
    sheet_endpunkt.edit_y.setText("50")
    dialog.save_properties()

    # Model lưu scene Y = -50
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
