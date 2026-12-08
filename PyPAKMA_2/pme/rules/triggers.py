"""
Bo danh gia Trigger va Dieu kien `if` cho RuleEngine (0 import gui/).
Ho tro day du 8 loai trigger chot o Phan C2 + so sanh + edge enter/exit/both.
"""
from __future__ import annotations

import math
from typing import Any, Dict, Optional, Tuple

from model.event_rules import ConditionSpec
from util.math_util import eval_math_term
from util.constants.event_rule_constants import (
    EDGE_BOTH,
    EDGE_ENTER,
    EDGE_EXIT,
    OP_EQ,
    OP_GE,
    OP_GT,
    OP_LE,
    OP_LT,
    OP_NE,
)

POLL_VALUE_KEYS = ("value", "value0", "value1")


def _try_float(val: Any) -> Optional[float]:
    if isinstance(val, bool):
        return 1.0 if val else 0.0
    if isinstance(val, (int, float)):
        f = float(val)
        return f if math.isfinite(f) else None
    try:
        f = float(str(val).strip().replace(",", "."))
        return f if math.isfinite(f) else None
    except (TypeError, ValueError):
        return None


def resolve_rhs_value(rhs: Any, state: Optional[Dict[str, float]] = None) -> Any:
    """Giai ve phai dieu kien bien mo hinh (chap nhan ca so thuan lan cong thuc toan)."""
    if rhs is None:
        return None
    f = _try_float(rhs)
    if f is not None:
        return f
    text = str(rhs).strip()
    if not text:
        return None
    res = eval_math_term(text, state or {})
    if isinstance(res, bool):
        return 1.0 if res else 0.0
    if isinstance(res, (int, float)) and math.isfinite(res):
        return float(res)
    return None


def compare_values(lhs: Any, op: str, rhs: Any) -> bool:
    """So sanh so hoc uu tien; roi xuong so sanh chuoi cho == / !=."""
    if lhs is None or rhs is None:
        return False
    lf = _try_float(lhs)
    rf = _try_float(rhs)
    if lf is not None and rf is not None:
        if op == OP_GT:
            return lf > rf
        if op == OP_GE:
            return lf >= rf
        if op == OP_LT:
            return lf < rf
        if op == OP_LE:
            return lf <= rf
        if op == OP_EQ:
            return abs(lf - rf) <= 1e-9
        if op == OP_NE:
            return abs(lf - rf) > 1e-9
        return False
    ls = str(lhs)
    rs = str(rhs)
    if op == OP_EQ:
        return ls == rs
    if op == OP_NE:
        return ls != rs
    return False


def check_edge(prev: Optional[bool], curr: bool, edge: str) -> bool:
    """Kiem tra suon (enter: False->True, exit: True->False, both: doi trang thai)."""
    if edge == EDGE_ENTER:
        return (not bool(prev)) and curr
    if edge == EDGE_EXIT:
        return (prev is True) and (not curr)
    if edge == EDGE_BOTH:
        if prev is None:
            return curr
        return prev != curr
    return curr


def read_widget_value_tuple(item: Any) -> Tuple[Any, Any, Any]:
    """Doc bo (value, value0, value1) cua mot widget de phat hien thay doi."""
    model = getattr(item, "model", None)
    if model is not None and hasattr(model, "get"):
        return tuple(model.get(k, None) for k in POLL_VALUE_KEYS)
    if hasattr(item, "get_value") and callable(item.get_value):
        try:
            return (item.get_value(), None, None)
        except Exception:
            pass
    return (None, None, None)


def read_widget_scalar(item: Any) -> Any:
    """Doc gia tri chinh (scalar) cua widget de so sanh dieu kien."""
    if item is None:
        return None
    v0, v1, _v2 = read_widget_value_tuple(item)
    if v0 is not None:
        return v0
    if v1 is not None:
        return v1
    if hasattr(item, "get_value") and callable(item.get_value):
        try:
            return item.get_value()
        except Exception:
            pass
    return 0.0


def _is_item_visible(item: Any) -> bool:
    if item is None:
        return False
    if hasattr(item, "isVisible") and callable(item.isVisible):
        try:
            return bool(item.isVisible())
        except Exception:
            pass
    model = getattr(item, "model", None)
    if model is not None and hasattr(model, "get_int"):
        try:
            return model.get_int("hidden", 0) == 0
        except Exception:
            pass
    return True


def check_overlap(item_a: Any, item_b: Any) -> bool:
    """Kiem tra va cham hinh hoc giua 2 doi tuong (chi tinh khi ca hai dang hien)."""
    if item_a is None or item_b is None or item_a is item_b:
        return False
    if not (_is_item_visible(item_a) and _is_item_visible(item_b)):
        return False
    # Uu tien QGraphicsItem.collidesWithItem khi cung thuoc 1 scene
    try:
        scene_a = item_a.scene() if hasattr(item_a, "scene") and callable(item_a.scene) else None
        scene_b = item_b.scene() if hasattr(item_b, "scene") and callable(item_b.scene) else None
        if scene_a is not None and scene_a is scene_b and hasattr(item_a, "collidesWithItem"):
            return bool(item_a.collidesWithItem(item_b))
    except Exception:
        pass
    # Du phong theo sceneBoundingRect (dung cho test headless / mock item)
    try:
        if hasattr(item_a, "sceneBoundingRect") and hasattr(item_b, "sceneBoundingRect"):
            return bool(item_a.sceneBoundingRect().intersects(item_b.sceneBoundingRect()))
    except Exception:
        pass
    return False


def lookup_state_var(state: Optional[Dict[str, float]], var_name: str) -> Any:
    """Tra bien mo hinh trong dict `state` (uu tien khop dung, fallback khong phan biet hoa thuong)."""
    if not state or not var_name:
        return None
    if var_name in state:
        return state[var_name]
    low = var_name.strip().lower()
    for k, v in state.items():
        if str(k).lower() == low:
            return v
    return None


def evaluate_condition(
    cond: Optional[ConditionSpec],
    state: Optional[Dict[str, float]],
    item_map: Dict[str, Any],
) -> bool:
    """Cham dieu kien phu 'if' (neu None thi luon True)."""
    if cond is None or not cond.name:
        return True
    if cond.kind == "var":
        lhs = lookup_state_var(state, cond.name)
        rhs = resolve_rhs_value(cond.value, state)
        return compare_values(lhs, cond.op, rhs)
    else:
        widget = item_map.get(cond.name.strip().lower())
        lhs = read_widget_scalar(widget) if widget is not None else None
        return compare_values(lhs, cond.op, cond.value)

