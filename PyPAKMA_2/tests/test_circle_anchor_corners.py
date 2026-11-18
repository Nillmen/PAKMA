# -*- coding: utf-8 -*-
"""TC9-37: điểm neo GÓC cho CircleWidget và vật khối:
 - Vật khối (Rect...): 4 neo góc = 4 góc hộp bao.
 - Hình tròn: 4 neo góc nằm TRÊN VÀNH (góc 45 độ) -> cách tâm đúng bán kính.
 - Token neo góc dùng được trong công thức @o (đã vào từ vựng REF_PROPERTY_TOKENS).
"""
import math

from PyQt6.QtCore import QPointF
from PyQt6.QtWidgets import QGraphicsScene

from gui.widget.circle_widget import CircleWidget
from gui.widget.rect_widget import RectWidget
from util.constants import CORNER_ANCHORS
from util.constants.reference_constants import REF_PROPERTY_TOKENS

from conftest import put_on_scene


def test_corner_tokens_in_vocabulary():
    assert set(CORNER_ANCHORS) <= set(REF_PROPERTY_TOKENS)
    assert len(CORNER_ANCHORS) == 8


def test_block_widget_corner_anchor_is_bbox_corner(qtbot):
    rect = RectWidget("rect1")
    put_on_scene(rect)
    rect.setPos(100.0, 200.0)
    w = rect.rect().width()
    h = rect.rect().height()

    assert rect.get_anchor_scene_pos("topleftx") == QPointF(100.0 - w / 2.0, 200.0 - h / 2.0)
    assert rect.get_anchor_scene_pos("bottomrighty") == QPointF(100.0 + w / 2.0, 200.0 + h / 2.0)
    for tok in CORNER_ANCHORS:
        assert tok in rect.anchor_names()


def test_circle_corner_anchors_on_circumference(qtbot):
    circle = CircleWidget("tron1")
    put_on_scene(circle)
    circle.setPos(100.0, 200.0)
    circle.set_to_point(50.0, 0.0)          # R = 50
    r = circle.radius()
    d = r / math.sqrt(2.0)
    center = QPointF(100.0, 200.0)

    expect = {
        "topleftx": QPointF(100.0 - d, 200.0 - d),
        "toprighty": QPointF(100.0 + d, 200.0 - d),
        "bottomlefty": QPointF(100.0 - d, 200.0 + d),
        "bottomrightx": QPointF(100.0 + d, 200.0 + d),
    }
    for tok, pt in expect.items():
        got = circle.get_anchor_scene_pos(tok)
        assert got == pt

    # Ca 8 neo goc deu cach tam dung bang ban kinh R (nam TREN vanh).
    for tok in CORNER_ANCHORS:
        got = circle.get_anchor_scene_pos(tok)
        assert math.isclose(math.hypot(got.x() - center.x(), got.y() - center.y()),
                            r, rel_tol=1e-9)
        assert tok in circle.anchor_names()


def test_circle_corner_anchor_usable_in_formula(qtbot):
    scene = QGraphicsScene()
    circle = CircleWidget("tron1")
    scene.addItem(circle)
    circle.set_endpoints(QPointF(100.0, 200.0), QPointF(150.0, 200.0))  # R = 50

    rect = RectWidget("rect1")
    scene.addItem(rect)

    d = 50.0 / math.sqrt(2.0)
    val_x = rect._eval_bound_term("<tron1>.topleftx", {}, is_x=True)
    val_y = rect._eval_bound_term("<tron1>.toplefty", {}, is_x=False)
    assert math.isclose(val_x, 100.0 - d, abs_tol=1e-6)
    # Y tra theo quy uoc Y-huong-len -> scene y = 200 - d => user y = -(200 - d)
    assert math.isclose(val_y, -(200.0 - d), abs_tol=1e-6)
