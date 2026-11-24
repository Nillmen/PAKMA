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
from dataclasses import dataclass
from typing import Callable, Optional, Tuple

MODE_ABSOLUTE = "absolute"
MODE_RELATIVE = "relative"
MODE_FIXED = "fixed"
MODE_CONST_FORM = "constform"
MODE_FOLLOWING = "following"

POINT_MODES: Tuple[str, ...] = (
    MODE_ABSOLUTE, MODE_RELATIVE, MODE_FIXED, MODE_CONST_FORM, MODE_FOLLOWING,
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
) -> Tuple[float, float]:
    """Trả toạ độ tuyệt đối của điểm.

    ``lookup(target, ref_point)`` trả toạ độ tuyệt đối của điểm P1/P2 của vật
    được tham chiếu (hoặc None nếu không tìm thấy). ``current`` là toạ độ hiện
    tại của điểm (dùng cho fixed/const form hoặc khi tham chiếu hỏng).
    """
    if binding.is_absolute:
        return (binding.x, binding.y)
    if binding.uses_reference:
        base = lookup(binding.target, binding.ref_point)
        if base is None:
            return current
        return (base[0] + binding.dx, base[1] + binding.dy)
    return current


def rect_from_points(
    p1: Tuple[float, float], p2: Tuple[float, float]
) -> Tuple[float, float, float, float]:
    """Chuẩn hoá 2 điểm chéo thành (x, y, width, height) của hộp bao."""
    x = min(p1[0], p2[0])
    y = min(p1[1], p2[1])
    return x, y, abs(p2[0] - p1[0]), abs(p2[1] - p1[1])


def point_attr(point: str, field: str) -> str:
    """Tên khoá property bag cho một trường của P1/P2, vd point_attr('P1','mode') -> 'p1_mode'."""
    return f"{point.strip().lower()}_{field}"