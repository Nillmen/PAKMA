"""
Nguon su that duy nhat doc gia tri so cua moi thuoc tinh Animation Widget.

Dung chung cho:
  1. Widget._eval_bound_term() (runtime: <obj>.<prop> trong cong thuc dong)
  2. FormulaLineEdit (scope="animation"): giai <self>.<prop> thanh hang so de
     tranh tu tham chieu gay deadlock.
  3. FormulaLineEdit (scope="model" / static @o): tra nhanh thong so vat
     Animation va chen THANG CON SO TINH vao cong thuc.
"""
import math
from typing import Optional

from util.constants import (
    ATTR_FROM, ATTR_TO, ATTR_BREADTH, ATTR_ANGLE,
    ATTR_START_ANGLE, ATTR_ARC_ANGLE, ATTR_SEGMENTS,
    ATTR_SB_MIN, ATTR_SB_MAX, ATTR_SB_INC,
    ATTR_XRANGE, ATTR_YRANGE, ATTR_IMAGE_SIG_INDEX,
)


def _finite_float(val) -> Optional[float]:
    if isinstance(val, bool):
        return 1.0 if val else 0.0
    try:
        f = float(val)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _model_num(model, *keys: str) -> Optional[float]:
    if model is None:
        return None
    for key in keys:
        if hasattr(model, "contains") and not model.contains(key):
            continue
        try:
            v = _finite_float(model.get(key, None))
        except Exception:
            v = None
        if v is not None:
            return v
    return None


def eval_widget_scalar_value(widget, token: str, receiver_frame=None) -> Optional[float]:
    """Doc gia tri vo huong (khong phai anchor) cho moi Animation Widget.

    Neu ``receiver_frame`` la he quy chieu khac Screen, quy doi cac thuoc tinh
    hinh hoc (``width/w``, ``height/h``, ``length``, ``breadth``, ``radius``)
    ve don vi cua ``receiver_frame``; cac thuoc tinh phi hinh hoc (``angle``,
    ``value``, ``xrange``, ``yrange``, ``duration``...) giu nguyen.
    """
    if widget is None:
        return None
    t = (token or "").strip().lower()
    if not t:
        return None
    model = getattr(widget, "model", None)
    use_frame = (receiver_frame is not None and not getattr(receiver_frame, "is_screen", True))

    # --- 1. Kich thuoc hop bao ---
    if t in ("width", "w"):
        v = None
        if hasattr(widget, "rect"):
            try:
                v = _finite_float(widget.rect().width())
            except Exception:
                v = None
        if v is None:
            v = _model_num(model, "width")
        if v is not None and use_frame:
            return _finite_float(receiver_frame.size_from_scene(v, 0.0)[0])
        return v
    if t in ("height", "h"):
        v = None
        if hasattr(widget, "rect"):
            try:
                v = _finite_float(widget.rect().height())
            except Exception:
                v = None
        if v is None:
            v = _model_num(model, "height")
        if v is not None and use_frame:
            return _finite_float(receiver_frame.size_from_scene(0.0, v)[1])
        return v

    # --- 2. Hinh hoc 2 diem mut / vector chain / circle / oval ---
    if t == "length":
        if hasattr(widget, "p_from") and hasattr(widget, "p_to"):
            try:
                dx = float(widget.p_to.x()) - float(widget.p_from.x())
                dy = float(widget.p_to.y()) - float(widget.p_from.y())
                if use_frame:
                    return _finite_float(receiver_frame.length_from_scene(dx, dy))
                return math.hypot(dx, dy)
            except Exception:
                pass
        v = _model_num(model, "length")
        if v is not None:
            if use_frame:
                return _finite_float(receiver_frame.size_from_scene(v, 0.0)[0])
            return v
        if hasattr(widget, "rect"):
            try:
                rv = _finite_float(widget.rect().width())
                if rv is not None and use_frame:
                    return _finite_float(receiver_frame.size_from_scene(rv, 0.0)[0])
                return rv
            except Exception:
                pass
        return 0.0

    if t == "breadth":
        raw_b = getattr(widget, "breadth", None)
        v = _finite_float(raw_b) if raw_b is not None else None
        if v is None:
            v = _model_num(model, ATTR_BREADTH)
        if v is None and hasattr(widget, "rect"):
            try:
                v = _finite_float(widget.rect().width())
            except Exception:
                v = None
        if v is not None and use_frame:
            return _finite_float(receiver_frame.size_from_scene(v, 0.0)[0])
        return v if v is not None else 0.0

    if t == "radius":
        v = None
        if hasattr(widget, "radius") and callable(widget.radius):
            try:
                v = _finite_float(widget.radius())
            except Exception:
                v = None
        if v is None and hasattr(widget, "rect"):
            try:
                r = widget.rect()
                v = _finite_float(min(float(r.width()), float(r.height())) / 2.0)
            except Exception:
                v = None
        if v is not None and use_frame:
            return _finite_float(receiver_frame.size_from_scene(v, 0.0)[0])
        return v if v is not None else 0.0

    if t == "angle":
        if hasattr(widget, "p_from") and hasattr(widget, "p_to"):
            try:
                dx = float(widget.p_to.x()) - float(widget.p_from.x())
                dy = float(widget.p_to.y()) - float(widget.p_from.y())
                return math.atan2(-dy, dx)
            except Exception:
                pass
        if hasattr(widget, "get_angle") and callable(widget.get_angle):
            try:
                v = _finite_float(widget.get_angle())
                if v is not None:
                    return v
            except Exception:
                pass
        v = _model_num(model, ATTR_ANGLE)
        if v is not None:
            return v
        if hasattr(widget, "rotation") and callable(widget.rotation):
            try:
                return math.radians(float(widget.rotation()))
            except Exception:
                pass
        return 0.0

    if t == "startangle":
        v = _model_num(model, ATTR_START_ANGLE, "startangle")
        return v if v is not None else 0.0

    if t == "arcangle":
        v = _model_num(model, ATTR_ARC_ANGLE, "arcangle")
        if v is None or v < 0.0:
            return 360.0
        return v

    # --- 3. VideoWidget: duration (s), fps, totalframes, currentframe, startframe ---
    if t == "duration":
        if hasattr(widget, "duration_ms") and callable(widget.duration_ms):
            try:
                return _finite_float(float(widget.duration_ms()) / 1000.0)
            except Exception:
                return 0.0
        return 0.0

    if t == "fps":
        if hasattr(widget, "video_fps") and callable(widget.video_fps):
            try:
                return _finite_float(widget.video_fps())
            except Exception:
                return 0.0
        return 0.0

    if t == "totalframes":
        if hasattr(widget, "total_frames") and callable(widget.total_frames):
            try:
                return _finite_float(widget.total_frames())
            except Exception:
                return 0.0
        return 0.0

    if t == "currentframe":
        if hasattr(widget, "current_frame") and callable(widget.current_frame):
            try:
                return _finite_float(widget.current_frame())
            except Exception:
                return 0.0
        return 0.0

    if t == "startframe":
        if hasattr(widget, "start_frame") and callable(widget.start_frame):
            try:
                return _finite_float(widget.start_frame())
            except Exception:
                return 0.0
        return 0.0

    # --- 4. Media native size (Video / Image / MultiImage) ---
    if t in ("nativewidth", "nativeheight"):
        idx = 0 if t == "nativewidth" else 1
        if hasattr(widget, "native_size") and callable(widget.native_size):
            try:
                sz = widget.native_size()
                return _finite_float(sz[idx])
            except Exception:
                return 0.0
        pm = getattr(widget, "_pixmap", None)
        if pm is not None and hasattr(pm, "isNull") and not pm.isNull():
            try:
                return _finite_float(pm.width() if idx == 0 else pm.height())
            except Exception:
                return 0.0
        return 0.0

    # --- 5. MultiImageWidget (Image matrix) ---
    if t == "index":
        fi = getattr(widget, "_frame_index", None)
        if fi is not None:
            v = _finite_float(fi)
            if v is not None:
                return v
        v = _model_num(model, ATTR_IMAGE_SIG_INDEX, "index")
        return v if v is not None else 0.0

    if t == "framecount":
        if hasattr(widget, "frame_count") and callable(widget.frame_count):
            try:
                return _finite_float(widget.frame_count())
            except Exception:
                return 0.0
        return 0.0

    # --- 6. Spring / ResistorChain / Polygon / VectorChain counts ---
    if t == "coils":
        v = _model_num(model, ATTR_SEGMENTS, "coils")
        if v is not None:
            return v
        return _finite_float(getattr(widget, "num_coils", 0)) or 0.0

    if t == "count":
        if hasattr(widget, "segment_count") and callable(widget.segment_count):
            try:
                return _finite_float(widget.segment_count())
            except Exception:
                pass
        if hasattr(widget, "_point_count") and callable(widget._point_count):
            try:
                return _finite_float(widget._point_count())
            except Exception:
                pass
        v = _model_num(model, "count")
        return v if v is not None else 0.0

    # --- 7. ClockWidget ---
    if t == "fullcircle":
        v = _finite_float(getattr(widget, "full_circle", None))
        if v is not None:
            return v
        v = _model_num(model, "fullcircle")
        return v if v is not None else 60.0

    if t in ("hour", "minute"):
        if hasattr(widget, "current_time") and callable(widget.current_time):
            try:
                ct = widget.current_time()
                return float(ct.hour() if t == "hour" else ct.minute())
            except Exception:
                pass
        v = _model_num(model, t)
        return v if v is not None else 0.0

    # --- 8. ScaleWidget ---
    if hasattr(widget, "scale_params") and callable(widget.scale_params):
        if t in ("min", "max", "ticks", "value"):
            try:
                vmin, vmax, ticks, _vert, sval = widget.scale_params()
                if t == "min":
                    return float(vmin)
                if t == "max":
                    return float(vmax)
                if t == "ticks":
                    return float(ticks)
                if t == "value":
                    return float(sval if sval is not None else vmin)
            except Exception:
                pass

    # --- 9. Gauges / Controls / Scrollbar / Touchpad / MouseMeasure ---
    if t == "value":
        if hasattr(widget, "_var_value") and hasattr(widget, "current_time"):
            vv = getattr(widget, "_var_value", None)
            return float(vv) if vv is not None else 0.0
        if hasattr(widget, "get_value") and callable(widget.get_value):
            try:
                raw = widget.get_value()
            except TypeError:
                try:
                    raw = widget.get_value(0)
                except Exception:
                    raw = None
            except Exception:
                raw = None
            v = _finite_float(raw)
            if v is not None:
                return v
            # EditWidget dang rong hoac chua so khong hop le -> 0.0 an toan
            if isinstance(raw, str):
                return 0.0
        if hasattr(widget, "value") and not callable(getattr(widget, "value", None)):
            v = _finite_float(getattr(widget, "value", None))
            if v is not None:
                return v
        v = _model_num(model, "value", "Value")
        return v if v is not None else 0.0

    if t == "valuex":
        if hasattr(widget, "get_mouse_x") and callable(widget.get_mouse_x):
            try:
                return _finite_float(widget.get_mouse_x())
            except Exception:
                pass
        if hasattr(widget, "get_value") and callable(widget.get_value):
            try:
                v = _finite_float(widget.get_value(0))
            except TypeError:
                v = _finite_float(widget.get_value())
            except Exception:
                v = None
            if v is not None:
                return v
        v = _model_num(model, "value0", "mouseX")
        return v if v is not None else 0.0

    if t == "valuey":
        if hasattr(widget, "get_mouse_y") and callable(widget.get_mouse_y):
            try:
                return _finite_float(widget.get_mouse_y())
            except Exception:
                pass
        if hasattr(widget, "get_value") and callable(widget.get_value):
            try:
                v = _finite_float(widget.get_value(1))
            except TypeError:
                v = _finite_float(widget.get_value())
            except Exception:
                v = None
            if v is not None:
                return v
        v = _model_num(model, "value1", "mouseY")
        return v if v is not None else 0.0

    if t == "min":
        if hasattr(widget, "min_val"):
            v = _finite_float(getattr(widget, "min_val", None))
            if v is not None:
                return v
        v = _model_num(model, ATTR_SB_MIN, "min", "scalemin")
        return v if v is not None else 0.0

    if t == "max":
        if hasattr(widget, "max_val"):
            v = _finite_float(getattr(widget, "max_val", None))
            if v is not None:
                return v
        v = _model_num(model, ATTR_SB_MAX, "max", "scalemax")
        return v if v is not None else 100.0

    if t == "step":
        v = _model_num(model, ATTR_SB_INC, "step", "inc")
        return v if v is not None else 1.0

    if t == "ticks":
        v = _model_num(model, "scaleticks", "ticks")
        return v if v is not None else 10.0

    if t == "delay":
        v = _model_num(model, "delay")
        return v if v is not None else 50.0

    # --- 10. CoordinateWidget ---
    if t == "xrange":
        v = _model_num(model, ATTR_XRANGE, "xrange")
        return v if v is not None else 25.0

    if t == "yrange":
        v = _model_num(model, ATTR_YRANGE, "yrange")
        return v if v is not None else 25.0

    # --- 11. GraphWidget / TouchpadWidget / Plotter3DWidget ---
    if t in ("xmin", "xmax", "ymin", "ymax"):
        scales = getattr(widget, "scales", None)
        if scales:
            s0 = scales[0]
            attr_map = {"xmin": "x_min", "xmax": "x_max", "ymin": "y_min", "ymax": "y_max"}
            v = _finite_float(getattr(s0, attr_map[t], None))
            if v is not None:
                return v
        if hasattr(widget, "_get_bounds") and callable(widget._get_bounds):
            try:
                b = widget._get_bounds()
                idx_map = {"xmin": 0, "xmax": 1, "ymin": 2, "ymax": 3}
                return _finite_float(b[idx_map[t]])
            except Exception:
                pass
        v = _model_num(model, t)
        if v is not None:
            return v
        return -3.14 if t.endswith("min") else 3.14

    if t in ("xstep", "ystep"):
        scales = getattr(widget, "scales", None)
        if scales:
            s0 = scales[0]
            fn = getattr(s0, "label_step_x" if t == "xstep" else "label_step_y", None)
            if callable(fn):
                try:
                    return _finite_float(fn())
                except Exception:
                    pass
        v = _model_num(model, t)
        return v if v is not None else 0.0

    if t in ("zmin", "zmax"):
        dm = getattr(widget, "data_matrix", None)
        if dm:
            vals = []
            for row in dm:
                for cell in row:
                    fv = _finite_float(cell)
                    if fv is not None:
                        vals.append(fv)
            if vals:
                return min(vals) if t == "zmin" else max(vals)
        v = _model_num(model, t)
        return v if v is not None else 0.0

    if t == "aperture":
        v = _finite_float(getattr(widget, "aperture", None))
        if v is not None:
            return v
        v = _model_num(model, "aperture")
        return v if v is not None else 500.0

    return None


def eval_widget_snapshot_value(widget, token: str, receiver_frame=None) -> Optional[float]:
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
            val = widget._eval_bound_term(
                f"<{name}>.{token}", {}, is_x=is_x, receiver_frame=receiver_frame
            )
            f = _finite_float(val)
            if f is not None:
                return f
        except Exception:
            pass
    return eval_widget_scalar_value(widget, token, receiver_frame=receiver_frame)


_DIMENSIONLESS_TOKENS = frozenset({
    "value", "valuex", "valuey", "state", "selected", "checked",
    "min", "max", "step", "ticks", "count", "coils",
    "index", "framecount", "totalframes", "currentframe", "startframe",
    "hour", "minute", "fullcircle",
    "xrange", "yrange", "xmin", "xmax", "ymin", "ymax", "zmin", "zmax",
    "xstep", "ystep", "aperture",
})


def unit_label_for_token(token: str) -> str:
    """Don vi hien thi gon canh gia tri trong popup @o."""
    t = (token or "").strip().lower()
    if t == "duration":
        return "s"
    if t == "fps":
        return "fps"
    if t == "delay":
        return "ms"
    if t == "angle":
        return "rad"
    if t in ("startangle", "arcangle"):
        return "°"
    if t in _DIMENSIONLESS_TOKENS:
        return ""
    return "px"
