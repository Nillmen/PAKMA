# -*- coding: utf-8 -*-
"""Kiểm thử tính năng Xoay (Rotate) và điểm kéo RotateModifier cho tất cả các component."""
import math
import pytest
from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QGraphicsScene, QGraphicsView

from gui.widget.rect_widget import RectWidget
from gui.widget.oval_widget import OvalWidget
from gui.widget.triangle_widget import TriangleWidget
from gui.widget.polygon_widget import PolygonWidget
from gui.widget.text_widget import TextWidget
from gui.widget.text_area_widget import TextAreaWidget
from gui.widget.image_widget import ImageWidget
from gui.widget.video_widget import VideoWidget
from gui.widget.scale_widget import ScaleWidget
from gui.widget.arrow_widget import ArrowWidget
from gui.widget.circle_widget import CircleWidget
from util.constants import HOTSPOT_HAND, HOTSPOT_CENTER


def test_rotate_modifier_handle_center_hit_test(qtbot):
    """Điểm kéo (Hand) và tâm xoay (Center) có thể tương tác chuẩn xác ngay tại tâm (không bị rỗng ruột)."""
    scene = QGraphicsScene()
    view = QGraphicsView(scene)
    qtbot.addWidget(view)
    view.show()

    rect = RectWidget("rect1")
    scene.addItem(rect)
    rect.setPos(200.0, 200.0)
    rect.enter_rotate_mode()
    rm = rect._rotate_modifier
    assert rm is not None

    # 1. Kiểm tra shape().contains() tại chính xác tâm núm kéo (hand_pt) và các điểm lân cận
    assert rm.shape().contains(rm.hand_pt) is True
    for dx in (-8, -4, 0, 4, 8):
        for dy in (-8, -4, 0, 4, 8):
            assert rm.shape().contains(rm.hand_pt + QPointF(dx, dy)) is True

    # 2. Kiểm tra shape().contains() tại chính xác tâm xoay (center_pt) và các điểm lân cận
    assert rm.shape().contains(rm.center_pt) is True
    for dx in (-8, -4, 0, 4, 8):
        for dy in (-8, -4, 0, 4, 8):
            assert rm.shape().contains(rm.center_pt + QPointF(dx, dy)) is True

    # 3. Click chuột vào đúng TÂM núm kéo (hand_pt) phải kích hoạt HOTSPOT_HAND
    view_hand = view.mapFromScene(rm.hand_pt)
    QTest.mousePress(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, view_hand)
    assert rm._dragging_spot == HOTSPOT_HAND

    # Kéo xoay 90 độ
    target_scene = rm.center_pt + QPointF(0.0, rm.radius * 0.9)
    target_view = view.mapFromScene(target_scene)
    QTest.mouseMove(view.viewport(), target_view)
    assert math.isclose(rect.rotation(), 90.0, abs_tol=1.0)

    QTest.mouseRelease(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, target_view)
    assert rm._dragging_spot == 0

    # 4. Click chuột vào đúng TÂM tâm xoay (center_pt) phải kích hoạt HOTSPOT_CENTER
    view_center = view.mapFromScene(rm.center_pt)
    QTest.mousePress(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, view_center)
    assert rm._dragging_spot == HOTSPOT_CENTER
    QTest.mouseRelease(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, view_center)


def test_all_rotatable_components_can_enter_and_rotate(qtbot):
    """Tất cả các component hỗ trợ xoay (Rect, Oval, Triangle, Poly, Text, Image, Video, Scale) xoay mượt mà."""
    scene = QGraphicsScene()
    view = QGraphicsView(scene)
    qtbot.addWidget(view)
    view.show()

    components = [
        RectWidget("rect"),
        OvalWidget("oval"),
        TriangleWidget("tri"),
        PolygonWidget("poly"),
        TextWidget("txt"),
        TextAreaWidget("textarea"),
        ImageWidget("img"),
        VideoWidget("video"),
        ScaleWidget("scale"),
    ]

    for w in components:
        assert w.is_rotatable is True
        scene.addItem(w)
        w.setPos(200.0, 200.0)
        w.enter_rotate_mode()
        assert w._rotate_modifier is not None
        rm = w._rotate_modifier

        # Handle tâm kéo xoay luôn nhận tương tác
        assert rm.shape().contains(rm.hand_pt) is True
        view_hand = view.mapFromScene(rm.hand_pt)
        QTest.mousePress(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, view_hand)
        assert rm._dragging_spot == HOTSPOT_HAND

        # Xoay thử 45 độ
        target_scene = rm.center_pt + QPointF(rm.radius * 0.9 * math.cos(math.pi / 4),
                                              rm.radius * 0.9 * math.sin(math.pi / 4))
        target_view = view.mapFromScene(target_scene)
        QTest.mouseMove(view.viewport(), target_view)
        assert math.isclose(w.rotation(), 45.0, abs_tol=1.0)

        QTest.mouseRelease(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, target_view)
        w.exit_rotate_mode()
        assert w._rotate_modifier is None
        scene.removeItem(w)


def test_non_rotatable_components_do_not_support_rotate():
    """Các đối tượng 2 điểm mút (Arrow, Vector, Spring, Circle) định hướng qua 2 điểm, không dùng RotateModifier."""
    arrow = ArrowWidget("arrow1")
    circle = CircleWidget("circle1")
    assert arrow.is_rotatable is False
    assert circle.is_rotatable is False

