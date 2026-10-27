# -*- coding: utf-8 -*-
"""Guard "Formula will be removed" khi kéo nhóm: chuỗi neo oval1 <- rect1 <- v1.

Kịch bản: oval1.location = <rect1>.leftx, rect1.location = <v1>.startx/.starty.
Shift-chọn oval1 + v1 rồi kéo -> rect1 TUY KHÔNG được chọn nhưng vẫn bám theo v1
(refresh_formula_dependents) nên dịch CÙNG delta -> hình học tương đối không đổi
-> KHÔNG được hiện hộp thoại vàng.

Trước khi sửa, guard chỉ so delta với `moves` (các vật được chọn) nên tưởng rect1
đứng yên -> báo sai. Test này khoá lại hành vi đúng; kéo lệch vẫn phải cảnh báo.
"""
import pytest
from PyQt6.QtCore import QPointF

from conftest import put_on_scene
from gui.control.widget_design_control import WidgetDesignControl
from gui.input.formula_state_classifier import FormulaState, classify_formula
from gui.widget.oval_widget import OvalWidget
from gui.widget.rect_widget import RectWidget
from gui.widget.vector_widget import VectorWidget
from gui.widget.widget import Widget
from util.constants import ATTR_TERM_X, ATTR_TERM_Y


def _build_chain():
    """oval1 neo vào rect1.left, rect1 neo vào v1.start."""
    oval = OvalWidget(name="oval1")
    rect = RectWidget(name="rect1")
    vec = VectorWidget(name="v1")
    put_on_scene(oval, rect, vec)
    oval.setPos(150, 100)
    rect.setPos(400, 100)
    vec.setPos(700, 100)
    vec.set_endpoints(QPointF(700, 100), QPointF(900, 100))

    oval.model.put(ATTR_TERM_X, "<rect1>.leftx")
    oval.model.put(ATTR_TERM_Y, "<rect1>.centery")
    rect.model.put(ATTR_TERM_X, "<v1>.startx")
    rect.model.put(ATTR_TERM_Y, "<v1>.starty")
    oval.update_from_model()
    rect.update_from_model()
    # Giống lúc bấm OK trong Properties: đặt vật vào đúng giá trị công thức
    # (rect1 trước, oval1 sau) để hình học ban đầu nhất quán với công thức.
    rect.apply_design_location_preview()
    oval.apply_design_location_preview()
    return oval, rect, vec


def _drag(control, widgets, delta):
    """Bắt chước mouse_press + mouse_move + bước tính `moves` của mouse_release.

    `control._press_positions` là snapshot lúc bấm chuột (mọi vật trong scene).
    """
    press = {w: QPointF(w.scenePos()) for w in control_scene(widgets)}
    control._press_positions = dict(press)
    for w in widgets:
        w.setPos(press[w] + QPointF(delta[0], delta[1]))
        Widget.refresh_formula_dependents(w)
    moves = {w: (press[w], QPointF(w.scenePos())) for w in widgets}
    return press, moves


def control_scene(widgets):
    """Toàn bộ widget trong scene của nhóm đang kéo (snapshot giống mouse_press)."""
    scene = widgets[0].scene()
    return [item for item in scene.items() if isinstance(item, Widget)]


def _terms(widget):
    return {attr: widget.model.get_string(attr, "")
            for attr in (ATTR_TERM_X, ATTR_TERM_Y)}


def test_chain_terms_are_determined():
    oval, rect, _vec = _build_chain()
    for widget in (oval, rect):
        for attr, term in _terms(widget).items():
            state, _value = classify_formula(
                term, doc=getattr(widget.model, "doc", None),
                scene=widget.scene(), widget=widget)
            assert state == FormulaState.DETERMINED, (widget.name, attr, term)


def test_drag_selected_ends_only_keeps_chain_formulas():
    """oval1 + v1 cùng kéo: rect1 bám theo -> cả hai term của oval1 được bảo toàn."""
    oval, rect, vec = _build_chain()
    control = WidgetDesignControl()

    press, moves = _drag(control, [oval, vec], (60.0, 25.0))
    rect_delta = (rect.scenePos().x() - press[rect].x(),
                  rect.scenePos().y() - press[rect].y())
    assert rect_delta == pytest.approx((60.0, 25.0))

    assert control._determined_move_terms(oval, moves) == []


def test_drag_oval_alone_still_warns():
    """Chỉ kéo oval1 (rect1 đứng yên) -> mất neo -> phải cảnh báo."""
    oval, _rect, _vec = _build_chain()
    control = WidgetDesignControl()

    _press, moves = _drag(control, [oval], (40.0, 10.0))
    flagged = [term for _attr, term in control._determined_move_terms(oval, moves)]
    assert "<rect1>.leftx" in flagged
    assert "<rect1>.centery" in flagged


def test_drag_rect_away_from_vector_still_warns():
    """Kéo trực tiếp rect1 khỏi v1: rect1 mất neo (cảnh báo), oval1 vẫn đi cùng."""
    oval, rect, _vec = _build_chain()
    control = WidgetDesignControl()

    _press, moves = _drag(control, [oval, rect], (30.0, 15.0))
    assert control._determined_move_terms(oval, moves) == []
    rect_terms = [term for _attr, term in control._determined_move_terms(rect, moves)]
    assert "<v1>.startx" in rect_terms
    assert "<v1>.starty" in rect_terms


def test_indirect_reference_delta_is_measured():
    """`_press_deltas` phải thấy vật không được chọn nhưng dịch theo."""
    oval, rect, vec = _build_chain()
    control = WidgetDesignControl()

    press, moves = _drag(control, [oval, vec], (25.0, -10.0))
    deltas = control._press_deltas(moves)
    assert deltas["rect1"] == pytest.approx((25.0, -10.0))
    assert deltas["oval1"] == pytest.approx(
        (oval.scenePos().x() - press[oval].x(),
         oval.scenePos().y() - press[oval].y()))
    assert deltas["v1"] == pytest.approx((25.0, -10.0))
