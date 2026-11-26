# -*- coding: utf-8 -*-
"""Gắn điểm P1/P2 kiểu PAKMA (thuần Python, không import Qt).

Mỗi điểm (P1/P2) của phần tử có thể được xác định bằng 5 chế độ như PAKMA:
  - absolute : toạ độ tuyệt đối (x, y)
  - relative : tương đối theo một điểm (P1/P2) của vật khác + (dx, dy)
  - fixed    : giữ nguyên vị trí hiện tại (không tham số)
  - constform: giữ nguyên (không tham số) — "Const. form"
  - following: đi kèm vật khác (cùng công thức với relative, khác ngữ nghĩa UI)

Module này chỉ mô tả/hình học hoá binding; việc đọc/ghi property bag và chọn
vật tham chiếu do lớp sheet đảm nhiệm.
"""
import math
from dataclasses import dataclass
from typing import Callable, Optional, Tuple

from util.constants import (
    ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT,
    ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
    ATTR_NULL_MODE, ATTR_NULL_X, ATTR_NULL_Y, ATTR_NULL_TARGET, ATTR_NULL_POINT,
)
from util.point_geometry import BBOX, rect_from_points  # noqa: F401 (re-export)

MODE_ABSOLUTE = "absolute"
MODE_RELATIVE = "relative"
MODE_FIXED = "fixed"
MODE_CONST_FORM = "constform"
MODE_FOLLOWING = "following"
# "Rel. to P2/P1" (PAKMA: absolute + self-reference): điểm này được đặt theo
# điểm ĐỐI DIỆN của CÙNG phần tử, cộng khoảng dời (dx,dy) hoặc cực (r,phi).
MODE_RELTO = "relto"

POINT_MODES: Tuple[str, ...] = (
    MODE_ABSOLUTE, MODE_RELATIVE, MODE_FIXED, MODE_CONST_FORM, MODE_FOLLOWING,
    MODE_RELTO,
)
REF_POINTS: Tuple[str, ...] = ("P1", "P2")


@dataclass
class PointBinding:
    """Cách xác định một điểm P1/P2."""

    mode: str = MODE_ABSOLUTE
    x: float = 0.0
    y: float = 0.0
    target: str = ""
    ref_point: str = "P1"
    dx: float = 0.0
    dy: float = 0.0
    # Hệ toạ độ khi nhập tương đối: Cartesian (dx, dy) hoặc Polar (r, phi).
    polar: bool = False
    r: float = 0.0
    phi: float = 0.0
    # Chế độ absolute kiểu PAKMA: False = Hằng số (x, y tuyệt đối),
    # True = Displace (x, y là khoảng dời so với mốc/null point).
    displace: bool = False

    @property
    def is_absolute(self) -> bool:
        return self.mode == MODE_ABSOLUTE

    @property
    def uses_reference(self) -> bool:
        return self.mode in (MODE_RELATIVE, MODE_FOLLOWING)

    @property
    def keeps_current(self) -> bool:
        return self.mode in (MODE_FIXED, MODE_CONST_FORM)


def resolve_point(
    binding: PointBinding,
    lookup: Callable[[str, str], Optional[Tuple[float, float]]],
    current: Tuple[float, float],
    null_point: Optional[Tuple[float, float]] = None,
    sibling_point: Optional[Tuple[float, float]] = None,
) -> Tuple[float, float]:
    """Trả toạ độ tuyệt đối của điểm.

    ``lookup(target, ref_point)`` trả toạ độ tuyệt đối của điểm P1/P2 của vật
    được tham chiếu (hoặc None nếu không tìm thấy). ``current`` là toạ độ hiện
    tại của điểm (dùng cho fixed/const form hoặc khi tham chiếu hỏng).
    ``null_point`` là mốc quy chiếu cho chế độ Displace/Polar tuyệt đối
    (None = gốc (0, 0)).

    Chế độ Absolute kiểu PAKMA (hộp thoại "Attributes"):
      - Hằng số (Cartesian, không displace): toạ độ tuyệt đối (x, y).
      - Displace (Cartesian): ``null_point + (dx, dy)`` (khoảng dời so với mốc).
      - Polar (r, phi): ``null_point + (r*cos(phi), r*sin(phi))``.

    ``sibling_point`` là toạ độ điểm ĐỐI DIỆN của CÙNG phần tử, dùng cho chế
    độ "Rel. to P2/P1" (``MODE_RELTO``): điểm = sibling + (dx,dy)/(r,phi).
    """
    if binding.mode == MODE_RELTO:
        base = sibling_point if sibling_point is not None else current
        if binding.polar:
            return (base[0] + binding.r * math.cos(binding.phi),
                    base[1] + binding.r * math.sin(binding.phi))
        return (base[0] + binding.dx, base[1] + binding.dy)
    if binding.is_absolute:
        base = null_point if null_point is not None else (0.0, 0.0)
        if binding.polar:
            return (base[0] + binding.r * math.cos(binding.phi),
                    base[1] + binding.r * math.sin(binding.phi))
        if binding.displace:
            return (base[0] + binding.dx, base[1] + binding.dy)
        return (binding.x, binding.y)
    if binding.uses_reference:
        base = lookup(binding.target, binding.ref_point)
        if base is None:
            return current
        return (base[0] + binding.dx, base[1] + binding.dy)
    return current


def point_attr(point: str, field: str) -> str:
    """Tên khoá property bag cho một trường của P1/P2, vd point_attr('P1','mode') -> 'p1_mode'."""
    return f"{point.strip().lower()}_{field}"


# --------------------------------------------------------------------------
# Null point (mốc quy chiếu) — enum giá trị cho ATTR_NULL_MODE của từng điểm.
# --------------------------------------------------------------------------
NULL_MODE_NONE = "none"
NULL_MODE_ABSOLUTE = "absolute"
NULL_MODE_RELATIVE = "relative"


def _clean(value: float):
    """Số nguyên -> int (đẹp khi lưu), còn lại giữ float."""
    return int(value) if float(value).is_integer() else float(value)


def current_point(model, point: str) -> Tuple[float, float]:
    """Điểm hiện tại suy từ x/y/w/h: P1 = góc trên-trái, P2 = góc dưới-phải."""
    x = float(model.get(ATTR_X, 0.0) or 0.0)
    y = float(model.get(ATTR_Y, 0.0) or 0.0)
    w = float(model.get(ATTR_WIDTH, 0.0) or 0.0)
    h = float(model.get(ATTR_HEIGHT, 0.0) or 0.0)
    if (point or "P1").strip().upper() == "P1":
        return x, y
    return x + w, y + h


def read_binding(model, point: str, geometry=None) -> PointBinding:
    """Đọc cấu hình P1/P2 từ property bag thành ``PointBinding``.

    ``geometry`` cung cấp toạ độ hiện tại của điểm (bbox cho rect/oval, from/to
    cho circle...). Mặc định bbox để tương thích code cũ.
    """
    geometry = geometry or BBOX
    current = geometry.read_point(model, point) or (0.0, 0.0)
    mode = (model.get_string(point_attr(point, "mode"), "") or MODE_ABSOLUTE).strip().lower()
    if mode not in POINT_MODES:
        mode = MODE_ABSOLUTE
    binding = PointBinding(mode=mode, x=current[0], y=current[1])
    binding.target = model.get_string(point_attr(point, "target"), "")
    binding.ref_point = model.get_string(point_attr(point, "refpoint"), "P1") or "P1"
    binding.dx = float(model.get(point_attr(point, "dx"), 0.0) or 0.0)
    binding.dy = float(model.get(point_attr(point, "dy"), 0.0) or 0.0)
    binding.polar = bool(model.get_int(point_attr(point, "polar"), 0))
    binding.r = float(model.get(point_attr(point, "r"), 0.0) or 0.0)
    binding.phi = float(model.get(point_attr(point, "phi"), 0.0) or 0.0)
    binding.displace = bool(model.get_int(point_attr(point, "displace"), 0))
    if mode == MODE_ABSOLUTE:
        if binding.displace and not binding.polar:
            binding.x = binding.dx
            binding.y = binding.dy
        elif not binding.polar:
            # Lưu ý: KHÔNG dùng "or current" vì 0.0 là giá trị hợp lệ (0 falsy).
            vx = model.get(point_attr(point, "x"), None)
            vy = model.get(point_attr(point, "y"), None)
            binding.x = float(vx) if vx is not None else current[0]
            binding.y = float(vy) if vy is not None else current[1]
    elif binding.polar:
        binding.dx = binding.r * math.cos(binding.phi)
        binding.dy = binding.r * math.sin(binding.phi)
    return binding


def write_binding(model, point: str, binding: PointBinding):
    """Ghi ``PointBinding`` vào property bag P1/P2."""
    model.put(point_attr(point, "mode"), binding.mode)
    model.put(point_attr(point, "x"), _clean(binding.x))
    model.put(point_attr(point, "y"), _clean(binding.y))
    model.put(point_attr(point, "target"), binding.target)
    model.put(point_attr(point, "refpoint"), binding.ref_point)
    model.put(point_attr(point, "dx"), _clean(binding.dx))
    model.put(point_attr(point, "dy"), _clean(binding.dy))
    model.put(point_attr(point, "polar"), 1 if binding.polar else 0)
    model.put(point_attr(point, "r"), _clean(binding.r))
    model.put(point_attr(point, "phi"), _clean(binding.phi))
    model.put(point_attr(point, "displace"), 1 if binding.displace else 0)


def read_null(model, point: str):
    """Đọc mốc quy chiếu của một điểm: (mode, nx, ny, target, ref)."""
    mode = (model.get_string(point_attr(point, ATTR_NULL_MODE), NULL_MODE_NONE)
            or NULL_MODE_NONE)
    nx = float(model.get(point_attr(point, ATTR_NULL_X), 0.0) or 0.0)
    ny = float(model.get(point_attr(point, ATTR_NULL_Y), 0.0) or 0.0)
    target = model.get_string(point_attr(point, ATTR_NULL_TARGET), "")
    ref = model.get_string(point_attr(point, ATTR_NULL_POINT), "P1") or "P1"
    return mode, nx, ny, target, ref


def null_point_value(model, point: str,
                     lookup: Callable[[str, str], Optional[Tuple[float, float]]]
                     ) -> Optional[Tuple[float, float]]:
    """Toạ độ mốc quy chiếu, hoặc None nếu không dùng mốc."""
    mode, nx, ny, target, ref = read_null(model, point)
    if mode == NULL_MODE_ABSOLUTE:
        return nx, ny
    if mode == NULL_MODE_RELATIVE:
        return lookup(target, ref)
    return None


def resolve_point_live(
    model,
    point: str,
    lookup: Callable[[str, str], Optional[Tuple[float, float]]],
    visiting: Optional[set] = None,
    geometry=None,
) -> Tuple[float, float]:
    """Giải toạ độ tuyệt đối của điểm P1/P2 từ property bag (bản LIVE).

    Khác ``resolve_point`` (thuần, dữ liệu đã đọc sẵn): hàm này đọc binding
    của model, tự giải điểm đối diện khi ở chế độ "Rel. to", và chống đệ quy
    bằng ``visiting`` (thay cho cờ ``berechnend`` của PAKMA): gặp lại một điểm
    đang giải -> trả toạ độ hiện tại (fallback), không bao giờ lặp vô hạn.
    """
    geometry = geometry or BBOX
    if visiting is None:
        visiting = set()
    key = (id(model), (point or "P1").strip().upper())
    if key in visiting:
        return geometry.read_point(model, point) or (0.0, 0.0)
    visiting.add(key)
    try:
        binding = read_binding(model, point, geometry)
        current = geometry.read_point(model, point) or (0.0, 0.0)
        if binding.mode == MODE_RELTO:
            this = (point or "P1").strip().upper()
            # Đỉnh mốc lấy từ binding.ref_point (triangle: chọn trong P1/P2/P3);
            # nếu trống hoặc trùng chính nó thì dùng "điểm kia" mặc định.
            other = (binding.ref_point or "").strip().upper()
            if not other or other == this:
                other = "P2" if this == "P1" else "P1"
            sibling = resolve_point_live(model, other, lookup, visiting, geometry)
            return resolve_point(binding, lookup, current, sibling_point=sibling)
        return resolve_point(binding, lookup, current,
                             null_point=null_point_value(model, point, lookup))
    finally:
        visiting.discard(key)


def resolve_points(
    model,
    lookup: Callable[[str, str], Optional[Tuple[float, float]]],
    geometry=None,
) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """Giải 2 điểm (P1, P2) của model theo adapter ``geometry`` (bản LIVE)."""
    geometry = geometry or BBOX
    visiting: set = set()
    p1 = resolve_point_live(model, "P1", lookup, visiting, geometry)
    p2 = resolve_point_live(model, "P2", lookup, visiting, geometry)
    return p1, p2


def resolve_rect(
    model,
    lookup: Callable[[str, str], Optional[Tuple[float, float]]],
) -> Tuple[float, float, float, float]:
    """Giải hộp bao (x, y, w, h) từ 2 điểm P1/P2 (tương thích code cũ, bbox)."""
    p1, p2 = resolve_points(model, lookup)
    return rect_from_points(p1, p2)