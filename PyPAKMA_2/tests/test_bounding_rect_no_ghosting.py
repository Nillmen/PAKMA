# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy: mọi pixel vẽ bởi widget (kể cả nhãn P1/P2/P3 khi đang chọn
và khi xoay/kéo thay đổi hướng góc) phải nằm trọn trong boundingRect() để Qt
MinimalViewportUpdate không bao giờ để lại vết hằn (ghosting) trên workspace."""
import math
import pytest
from PyQt6.QtCore import QPointF, QRectF
from PyQt6.QtGui import QColor, QImage, QPainter

from gui.widget.arrow_widget import ArrowWidget
from gui.widget.bar_widget import BarWidget
from gui.widget.circle_widget import CircleWidget
from gui.widget.clock_widget import ClockWidget
from gui.widget.line_widget import LineWidget
from gui.widget.multi_vector_widget import MultiVectorWidget
from gui.widget.oval_widget import OvalWidget
from gui.widget.polygon_widget import PolygonWidget
from gui.widget.rect_widget import RectWidget
from gui.widget.resistor_chain_widget import ResistorChainWidget
from gui.widget.scale_widget import ScaleWidget
from gui.widget.spring_widget import SpringWidget
from gui.widget.triangle_widget import TriangleWidget
from gui.widget.vector_widget import VectorWidget
from util.constants import ATTR_BORDER, ATTR_BREADTH


def _painted_bounds(widget) -> QRectF:
    """Vẽ widget lên ảnh trong suốt không cắt viền rồi đo hộp bao pixel thực tế."""
    size = 440
    half = size // 2
    img = QImage(size, size, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(QColor(0, 0, 0, 0))
    painter = QPainter(img)
    painter.translate(half, half)
    widget.paint(painter, None, None)
    painter.end()

    min_x = min_y = size
    max_x = max_y = -size
    for y in range(size):
        for x in range(size):
            if img.pixelColor(x, y).alpha() > 0:
                lx, ly = x - half, y - half
                if lx < min_x:
                    min_x = lx
                if lx > max_x:
                    max_x = lx
                if ly < min_y:
                    min_y = ly
                if ly > max_y:
                    max_y = ly
    assert min_x <= max_x and min_y <= max_y, "Widget không vẽ pixel nào"
    return QRectF(min_x, min_y, max_x - min_x, max_y - min_y)


@pytest.mark.parametrize("cls", [BarWidget, LineWidget])
@pytest.mark.parametrize("angle_deg", [0, 45, 90, 135, 180, 225, 270, 315])
def test_bar_and_line_no_bounding_overflow_when_rotating_360(qapp, cls, angle_deg):
    w = cls()
    w.setSelected(True)
    rad = math.radians(angle_deg)
    w.set_to_point(80.0 * math.cos(rad), 80.0 * math.sin(rad))
    br = w.boundingRect()
    pb = _painted_bounds(w)
    assert pb.left() >= br.left(), f"{cls.__name__}@{angle_deg}° tràn trái"
    assert pb.top() >= br.top(), f"{cls.__name__}@{angle_deg}° tràn trên"
    assert pb.right() <= br.right(), f"{cls.__name__}@{angle_deg}° tràn phải"
    assert pb.bottom() <= br.bottom(), f"{cls.__name__}@{angle_deg}° tràn dưới"


def test_bar_and_line_thick_border_no_overflow(qapp):
    bar = BarWidget()
    bar.model.put(ATTR_BORDER, 8.0)
    bar.setSelected(True)
    bar.set_to_point(70.0, -50.0)
    br = bar.boundingRect()
    pb = _painted_bounds(bar)
    assert pb.left() >= br.left() and pb.top() >= br.top()
    assert pb.right() <= br.right() and pb.bottom() <= br.bottom()

    line = LineWidget()
    line.model.put(ATTR_BORDER, 10.0)
    line.setSelected(True)
    line.set_to_point(-60.0, 60.0)
    br_l = line.boundingRect()
    pb_l = _painted_bounds(line)
    assert pb_l.left() >= br_l.left() and pb_l.top() >= br_l.top()
    assert pb_l.right() <= br_l.right() and pb_l.bottom() <= br_l.bottom()


@pytest.mark.parametrize(
    "cls",
    [
        ArrowWidget,
        VectorWidget,
        SpringWidget,
        ResistorChainWidget,
        CircleWidget,
        RectWidget,
        OvalWidget,
        TriangleWidget,
        ClockWidget,
        ScaleWidget,
        MultiVectorWidget,
        PolygonWidget,
    ],
)
def test_all_point_marker_widgets_fit_inside_bounding_rect(qapp, cls):
    w = cls()
    if cls is ResistorChainWidget:
        w.model.put(ATTR_BREADTH, 6.0)
    w.setSelected(True)
    if hasattr(w, "set_to_point"):
        w.set_to_point(60.0, 50.0)
    br = w.boundingRect()
    pb = _painted_bounds(w)
    assert pb.left() >= br.left(), f"{cls.__name__} tràn trái: {pb.left()} < {br.left()}"
    assert pb.top() >= br.top(), f"{cls.__name__} tràn trên: {pb.top()} < {br.top()}"
    assert pb.right() <= br.right(), f"{cls.__name__} tràn phải: {pb.right()} > {br.right()}"
    assert pb.bottom() <= br.bottom(), f"{cls.__name__} tràn dưới: {pb.bottom()} > {br.bottom()}"


def test_polygon_point_markers_render_and_fit_in_bounding_rect(qapp):
    """Polygon khi chọn (cả chế độ thường lẫn Edit Path, đa giác lõm và nhiều đỉnh) hiện nhãn P1..PN rõ nét và không tràn boundingRect."""
    from PyQt6.QtGui import QColor

    # 1. Đa giác lõm 6 đỉnh ở chế độ chọn thường và Edit Path
    poly = PolygonWidget("poly_marker_test", width=130.0, height=110.0)
    poly._write_points([
        QPointF(5, -5), QPointF(60, 10), QPointF(20, 55),
        QPointF(-55, 30), QPointF(-40, -50), QPointF(50, -55),
    ])
    # Tô màu xanh dương để tách biệt hoàn toàn với màu marker mặc định (#B45309)
    poly.color = QColor("#2563EB")

    for edit_mode in (False, True):
        poly.setSelected(True)
        poly._vertex_edit_mode = edit_mode
        br = poly.boundingRect()
        pb = _painted_bounds(poly)
        assert pb.left() >= br.left(), f"Polygon(edit={edit_mode}) tràn trái"
        assert pb.top() >= br.top(), f"Polygon(edit={edit_mode}) tràn trên"
        assert pb.right() <= br.right(), f"Polygon(edit={edit_mode}) tràn phải"
        assert pb.bottom() <= br.bottom(), f"Polygon(edit={edit_mode}) tràn dưới"

        # Xác nhận có vẽ pixel mang màu marker P1..PN (chứng tỏ nhãn được render thật trên workspace)
        size = 360
        half = size // 2
        img = QImage(size, size, QImage.Format.Format_ARGB32_Premultiplied)
        img.fill(QColor(0, 0, 0, 0))
        painter = QPainter(img)
        painter.translate(half, half)
        poly.paint(painter, None, None)
        painter.end()

        mc = poly.point_marker_color()
        marker_pixels = 0
        for y in range(size):
            for x in range(size):
                c = img.pixelColor(x, y)
                if c.alpha() > 120 and (
                    abs(c.red() - mc.red()) + abs(c.green() - mc.green()) + abs(c.blue() - mc.blue()) < 45
                ):
                    marker_pixels += 1
        assert marker_pixels >= 25, f"Polygon(edit={edit_mode}) không thấy pixel nhãn điểm P1..PN ({marker_pixels})"

    # 2. Đa giác 12 đỉnh (nhãn 2 chữ số P10..P12) vẫn nằm trọn trong boundingRect
    poly12 = PolygonWidget("poly12_marker", width=150.0, height=150.0)
    pts12 = [
        QPointF(65.0 * math.cos(2.0 * math.pi * i / 12.0), 65.0 * math.sin(2.0 * math.pi * i / 12.0))
        for i in range(12)
    ]
    poly12._write_points(pts12)
    poly12.setSelected(True)
    br12 = poly12.boundingRect()
    pb12 = _painted_bounds(poly12)
    assert pb12.left() >= br12.left() and pb12.top() >= br12.top()
    assert pb12.right() <= br12.right() and pb12.bottom() <= br12.bottom()

