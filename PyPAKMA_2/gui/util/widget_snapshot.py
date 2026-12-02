"""
Doc gia tri so tinh (snapshot tai thoi diem hien tai) cua mot Animation Widget.

Dung chung cho:
  1. FormulaLineEdit (scope="animation"): giai <self>.<prop> thanh hang so de
     tranh tu tham chieu gay deadlock.
  2. FormulaLineEdit (scope="model"): tien ich @o (Muc 5.4 - Phuong an 1) giup
     nguoi dung tra nhanh thong so vat Animation va chen THANG CON SO TINH vao
     cong thuc Tab Model (0% deadlock, 0% hong RK4, 100% tuong thich .pap).
"""
import math
from typing import Optional

from util.constants import ATTR_FROM, ATTR_TO, ATTR_BREADTH, ATTR_ANGLE


def _finite_float(val) -> Optional[float]:
    try:
        f = float(val)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def eval_widget_scalar_value(widget, token: str) -> Optional[float]:
    """Doc gia tri vo huong (length, angle, breadth, radius, angle cua vat khoi...)."""
    if widget is None:
        return None
    t = (token or "").strip().lower()
    model = getattr(widget, "model", None)

    # Widget 2 diem mut (Arrow / Vector / Spring / Bar)
    if hasattr(widget, "p_from") and hasattr(widget, "p_to"):
        pf = pt = None
        if model is not None and hasattr(model, "get_point"):
            try:
                pf = model.get_point(ATTR_FROM, None)
                pt = model.get_point(ATTR_TO, None)
            except Exception:
                pf = pt = None
        if pf is None or pt is None:
            try:
                s_f = widget.mapToScene(widget.p_from)
                s_t = widget.mapToScene(widget.p_to)
                pf = (s_f.x(), s_f.y())
                pt = (s_t.x(), s_t.y())
            except Exception:
                pf = pt = None
        if pf is not None and pt is not None:
            dx = float(pt[0]) - float(pf[0])
            dy = float(pt[1]) - float(pf[1])
            if t == "length":
                return math.hypot(dx, dy)
            if t == "angle":
                return math.atan2(-dy, dx)

    if t == "breadth" and model is not None:
        v = _finite_float(model.get(ATTR_BREADTH, None))
        if v is not None:
            return v

    if t == "radius" and hasattr(widget, "rect"):
        try:
            return float(widget.rect().width()) / 2.0
        except Exception:
            pass

    if t == "angle":
        if model is not None:
            v = _finite_float(model.get(ATTR_ANGLE, None))
            if v is not None:
                return v
        if hasattr(widget, "angle"):
            v = _finite_float(getattr(widget, "angle", None))
            if v is not None:
                return v

    if t == "value":
        if hasattr(widget, "get_value") and callable(widget.get_value):
            v = _finite_float(widget.get_value())
            if v is not None:
                return v
        if model is not None:
            v = _finite_float(model.get("value", None))
            if v is not None:
                return v

    if t == "valuex":
        if hasattr(widget, "get_value") and callable(widget.get_value):
            try:
                v = _finite_float(widget.get_value(0))
            except TypeError:
                v = _finite_float(widget.get_value())
            if v is not None:
                return v
        if model is not None:
            v = _finite_float(model.get("value0", None))
            if v is not None:
                return v

    if t == "valuey":
        if hasattr(widget, "get_value") and callable(widget.get_value):
            try:
                v = _finite_float(widget.get_value(1))
            except TypeError:
                v = _finite_float(widget.get_value())
            if v is not None:
                return v
        if model is not None:
            v = _finite_float(model.get("value1", None))
            if v is not None:
                return v

    return None


def eval_widget_snapshot_value(widget, token: str) -> Optional[float]:
    """Giai gia tri so hien tai cua <widget>.<token> theo dung quy uoc cua engine.

    Uu tien widget._eval_bound_term() (nguon that duy nhat, da ap quy uoc Y
    huong len), sau do fallback sang eval_widget_scalar_value().
    """
    if widget is None:
        return None
    name = getattr(widget, "name", "") or (
        getattr(getattr(widget, "model", None), "name", "")
    )
    is_x = not (token or "").strip().lower().endswith("y")
    if name and hasattr(widget, "_eval_bound_term"):
        try:
            val = widget._eval_bound_term(f"<{name}>.{token}", {}, is_x=is_x)
            f = _finite_float(val)
            if f is not None:
                return f
        except Exception:
            pass
    return eval_widget_scalar_value(widget, token)


def unit_label_for_token(token: str) -> str:
    """Don vi hien thi gon canh gia tri trong popup @o."""
    t = (token or "").strip().lower()
    if t == "angle":
        return "rad"
    if t in ("value", "state", "selected", "checked"):
        return ""
    return "px"

