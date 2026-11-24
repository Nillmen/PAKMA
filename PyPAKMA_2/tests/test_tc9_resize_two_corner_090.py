# -*- coding: utf-8 -*-
"""Hồi quy TC9-12 (0.9.0): hình hộp kéo giãn bằng 2 góc đối như PAKMA.

PAKMA Delphi định nghĩa hình hộp (chữ nhật/oval/tam giác) bằng 2 điểm chéo nhau
(s_sR/e_sR trong relem.pas) -> chỉ có 2 tay nắm kéo. JPAKMA vẽ 4 góc
(ResizeModifier.java). PyPAKMA trước đây luôn sinh 8 tay nắm (4 góc + 4 cạnh).

Bù bằng cách TÁI DÙNG logic resize sẵn có ở lớp Widget: chỉ thay danh sách tay
nắm được tạo (`resize_handle_positions`), không viết lại phép kéo. Hiện áp dụng
cho RectWidget (2 góc chéo P1/P2); các widget khác vẫn giữ 8 điểm.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PyQt6.QtWidgets import QApplication  # noqa: E402
from PyQt6.QtCore import QPointF, QRectF  # noqa: E402
from gui.widget.rect_widget import RectWidget  # noqa: E402
from gui.widget.oval_widget import OvalWidget  # noqa: E402
from gui.widget.triangle_widget import TriangleWidget  # noqa: E402
from gui.widget.text_area_widget import TextAreaWidget  # noqa: E402
from gui.widget.resize_handle import HandlePosition  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance() or QApplication([])
    yield app


# --- RectWidget: 2 tay nắm chéo P1 (trên-trái) / P2 (dưới-phải) như PAKMA ------------------
def test_rect_shape_two_corner_handles(qapp):
    w = RectWidget("rect1")
    assert len(w.handles) == 2
    assert {h.position for h in w.handles} == {
        HandlePosition.TOP_LEFT, HandlePosition.BOTTOM_RIGHT}


def test_oval_default_is_ellipse(qapp):
    """Oval khi khởi tạo có hình dáng elip (rộng khác cao) thay vì hình tròn."""
    w = OvalWidget("oval_init")
    r = w.rect()
    assert r.width() != r.height()
    assert r.width() == 100.0
    assert r.height() == 60.0


def test_oval_has_four_cardinal_handles(qapp):
    """Oval có 4 điểm neo tiếp xúc trên vành (trên, phải, dưới, trái) nằm đúng biên elip."""
    w = OvalWidget("oval1")
    assert len(w.handles) == 4
    positions = {h.position for h in w.handles}
    assert positions == {
        HandlePosition.TOP,
        HandlePosition.RIGHT,
        HandlePosition.BOTTOM,
        HandlePosition.LEFT,
    }
    r = w.rect()
    for h in w.handles:
        if h.position == HandlePosition.TOP:
            assert pytest.approx(h.pos().x()) == r.center().x()
            assert pytest.approx(h.pos().y()) == r.top()
        elif h.position == HandlePosition.BOTTOM:
            assert pytest.approx(h.pos().x()) == r.center().x()
            assert pytest.approx(h.pos().y()) == r.bottom()
        elif h.position == HandlePosition.LEFT:
            assert pytest.approx(h.pos().x()) == r.left()
            assert pytest.approx(h.pos().y()) == r.center().y()
        elif h.position == HandlePosition.RIGHT:
            assert pytest.approx(h.pos().x()) == r.right()
            assert pytest.approx(h.pos().y()) == r.center().y()


def test_oval_cardinal_drag_resizes(qapp):
    """Kéo handle RIGHT chỉnh chiều rộng, kéo handle BOTTOM chỉnh chiều cao độc lập."""
    w = OvalWidget("oval_drag")
    w.setPos(200, 200)
    w.setRect(QRectF(-40, -30, 80, 60))

    # Kéo handle RIGHT sang phải thêm 20px
    right_pos = w.mapToScene(QPointF(40, 0))
    w.start_resizing(HandlePosition.RIGHT, right_pos)
    w.continue_resizing(HandlePosition.RIGHT, QPointF(right_pos.x() + 20, right_pos.y()))
    w.end_resizing()
    assert pytest.approx(w.rect().width()) == 100
    assert pytest.approx(w.rect().height()) == 60

    # Kéo handle BOTTOM xuống dưới thêm 15px
    bottom_pos = w.mapToScene(QPointF(0, 30))
    w.start_resizing(HandlePosition.BOTTOM, bottom_pos)
    w.continue_resizing(HandlePosition.BOTTOM, QPointF(bottom_pos.x(), bottom_pos.y() + 15))
    w.end_resizing()
    assert pytest.approx(w.rect().height()) == 75


def test_triangle_has_three_vertex_handles(qapp):
    """Tam giác có đúng 3 điểm neo tại 3 đỉnh, kéo được tự do thành mọi loại tam giác."""
    w = TriangleWidget("tri1")
    assert len(w.handles) == 3
    poly = w.polygon()
    assert len(poly) == 3
    for i, h in enumerate(w.handles):
        assert pytest.approx(h.pos().x()) == poly[i].x()
        assert pytest.approx(h.pos().y()) == poly[i].y()

    # Kéo đỉnh 0 (apex) sang trái thành tam giác vuông:
    w.vertex_handle_moved(0, QPointF(-45.0, -40.0))
    w.vertex_handle_released(0)
    poly_after = w.polygon()
    assert poly_after[0] == QPointF(-45.0, -40.0)
    # Góc vuông tại đỉnh 2 (-45, 40)
    assert poly_after[2] == QPointF(-45.0, 40.0)


# --- TC9-12b: widget không phải hình hộp vẫn giữ đủ 8 điểm (không phá) ----
def test_non_box_keeps_eight_handles(qapp):
    w = TextAreaWidget("txt1")
    assert len(w.handles) == 8


# --- TC9-12c: kéo góc trên-trái thì góc dưới-phải đứng yên trong Scene -----
def test_opposite_corner_anchored(qapp):
    r = RectWidget("rectA")
    r.setPos(300, 200)
    br_before = r.mapToScene(r._rect.bottomRight())
    tl = r.mapToScene(r._rect.topLeft())
    r.start_resizing(HandlePosition.TOP_LEFT, QPointF(tl.x(), tl.y()))
    r.continue_resizing(HandlePosition.TOP_LEFT, QPointF(tl.x() - 30, tl.y() - 20))
    br_after = r.mapToScene(r._rect.bottomRight())
    assert abs(br_after.x() - br_before.x()) < 1e-6
    assert abs(br_after.y() - br_before.y()) < 1e-6
    # Kéo ra => hình to lên
    assert r._rect.width() > 0 and r._rect.height() > 0


# --- TC9-12d: kéo P2 (dưới-phải) thì P1 (trên-trái) đứng yên, hình to lên ----
def test_bottom_right_drag_anchors_top_left(qapp):
    r = RectWidget("rectB")
    r.setPos(200, 150)
    tl_before = r.mapToScene(r._rect.topLeft())
    w0, h0 = r._rect.width(), r._rect.height()
    br = r.mapToScene(r._rect.bottomRight())
    r.start_resizing(HandlePosition.BOTTOM_RIGHT, QPointF(br.x(), br.y()))
    r.continue_resizing(HandlePosition.BOTTOM_RIGHT, QPointF(br.x() + 25, br.y() + 15))
    r.end_resizing()
    tl_after = r.mapToScene(r._rect.topLeft())
    assert abs(tl_after.x() - tl_before.x()) < 1e-6
    assert abs(tl_after.y() - tl_before.y()) < 1e-6
    assert r._rect.width() > w0
    assert r._rect.height() > h0

