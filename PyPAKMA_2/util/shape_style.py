"""
Đọc thuộc tính hiển thị của hình (tô nền / độ dày viền) từ WidgetModel.

Tách riêng để Rect, Oval, Polygon dùng chung một cách hiểu — tránh mỗi widget
tự parse chuỗi "0"/"false" một kiểu.
"""
from typing import Optional

from util.constants import ATTR_BORDER, ATTR_FILLED

_FALSE_TOKENS = ("0", "false", "no", "off", "")


def is_filled(model: Optional[object], default: bool = True) -> bool:
    """True nếu hình có tô nền. Thiếu key 'filled' = tô nền (tương thích cũ)."""
    if model is None or not hasattr(model, "contains"):
        return default
    try:
        if not model.contains(ATTR_FILLED):
            return default
        raw = model.get(ATTR_FILLED, None)
    except Exception:
        return default
    if raw is None:
        return default
    return str(raw).strip().lower() not in _FALSE_TOKENS


def border_width(model: Optional[object], default: float = 0.0) -> float:
    """Độ dày viền (px) đang ghi trong model; thiếu key -> default."""
    if model is None or not hasattr(model, "contains"):
        return default
    try:
        if not model.contains(ATTR_BORDER):
            return default
        return float(model.get_double(ATTR_BORDER, default))
    except Exception:
        return default
