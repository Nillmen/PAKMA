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
    ATTR_POS_SOURCE, POS_SOURCE_POINTS, POS_SOURCE_LOCATION,
    ATTR_POS_RELATIVE, ATTR_SELF_ANCHOR, SELF_ANCHOR_DEFAULT, ATTR_LOCATION_MODE,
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
    # Ràng buộc biến mô hình + Factor kiểu PAKMA 2002 (frpktver / elemente.pas):
    # rỗng = dùng số cố định như cũ; khác rỗng = lấy giá trị biến * factor.
    var_x: str = ""
    var_y: str = ""
    factor_x: float = 1.0
    factor_y: float = 1.0
    # Góc lệch gốc (độ) khi chọn biến cho phi ở hệ Polar (eAbsolutPhiNull).
    phi0: float = 0.0

    @property
    def is_absolute(self) -> bool:
        return self.mode == MODE_ABSOLUTE

    @property
    def uses_reference(self) -> bool:
        return self.mode in (MODE_RELATIVE, MODE_FOLLOWING)

    @property
    def keeps_current(self) -> bool:
        return self.mode in (MODE_FIXED, MODE_CONST_FORM)

    @property
    def has_variable(self) -> bool:
        return bool((self.var_x or "").strip() or (self.var_y or "").strip())


def _eval_var_scaled(
    var_name: str,
    factor: float,
    eval_var: Optional[Callable[[str], Optional[float]]],
    flip_y: bool = False,
) -> Optional[float]:
    """Đánh giá biến mô hình * factor (None nếu không gắn biến hoặc chưa có trị)."""
    name = (var_name or "").strip()
    if not name or not callable(eval_var):
        return None
    try:
        val = eval_var(name)
        if val is None:
            return None
        v = float(val)
        if v != v or abs(v) == float("inf"):
            return None
        scaled = v * float(factor)
        return -scaled if flip_y else scaled
    except Exception:
        return None


def _polar_delta(
    binding: PointBinding,
    eval_var: Optional[Callable[[str], Optional[float]]],
) -> Tuple[float, float]:
    """Vector cực (dx, dy) trong hệ scene (Y hướng xuống) có hỗ trợ biến * factor."""
    r_dyn = _eval_var_scaled(binding.var_x, binding.factor_x, eval_var, flip_y=False)
    r = r_dyn if r_dyn is not None else binding.r
    phi_dyn = _eval_var_scaled(binding.var_y, binding.factor_y, eval_var, flip_y=False)
    if phi_dyn is not None:
        # Biến góc phi theo hệ Y-lên (radian) + Phi0 (độ) -> lật dấu sang scene.
        phi = -(phi_dyn + math.radians(binding.phi0))
    else:
        phi = binding.phi
    return (r * math.cos(phi), r * math.sin(phi))


def resolve_point(
    binding: PointBinding,
    lookup: Callable[[str, str], Optional[Tuple[float, float]]],
    current: Tuple[float, float],
    null_point: Optional[Tuple[float, float]] = None,
    sibling_point: Optional[Tuple[float, float]] = None,
    eval_var: Optional[Callable[[str], Optional[float]]] = None,
) -> Tuple[float, float]:
    """Trả toạ độ tuyệt đối của điểm.

    ``lookup(target, ref_point)`` trả toạ độ tuyệt đối của điểm P1/P2 của vật
    được tham chiếu (hoặc None nếu không tìm thấy). ``current`` là toạ độ hiện
    tại của điểm (dùng cho fixed/const form hoặc khi tham chiếu hỏng).
    ``null_point`` là mốc quy chiếu cho chế độ Displace/Polar tuyệt đối
    (None = gốc (0, 0)). ``eval_var(name)`` đánh giá biến mô hình ở bước chạy
    hiện tại (khi ``var_x``/``var_y`` được gắn kiểu PAKMA 2002).

    Chế độ Absolute kiểu PAKMA (hộp thoại "Attributes"):
      - Hằng số (Cartesian, không displace): toạ độ tuyệt đối (x, y).
      - Displace (Cartesian): ``null_point + (dx, dy)`` (khoảng dời so với mốc).
      - Biến mô hình (Cartesian): ``null_point + (var_x*factor_x, -var_y*factor_y)``.
      - Polar (r, phi): ``null_point + (r*cos(phi), r*sin(phi))``.

    ``sibling_point`` là toạ độ điểm ĐỐI DIỆN của CÙNG phần tử, dùng cho chế
    độ "Rel. to P2/P1" (``MODE_RELTO``): điểm = sibling + (dx,dy)/(r,phi).
    """
    if binding.mode == MODE_RELTO:
        base = sibling_point if sibling_point is not None else current
        if binding.polar:
            ox, oy = _polar_delta(binding, eval_var)
            return (base[0] + ox, base[1] + oy)
        vx = _eval_var_scaled(binding.var_x, binding.factor_x, eval_var, flip_y=False)
        vy = _eval_var_scaled(binding.var_y, binding.factor_y, eval_var, flip_y=True)
        return (base[0] + (vx if vx is not None else binding.dx),
                base[1] + (vy if vy is not None else binding.dy))
    if binding.is_absolute:
        base = null_point if null_point is not None else (0.0, 0.0)
        if binding.polar:
            ox, oy = _polar_delta(binding, eval_var)
            return (base[0] + ox, base[1] + oy)
        vx = _eval_var_scaled(binding.var_x, binding.factor_x, eval_var, flip_y=False)
        vy = _eval_var_scaled(binding.var_y, binding.factor_y, eval_var, flip_y=True)
        rx = (base[0] + vx) if vx is not None else (
            (base[0] + binding.dx) if binding.displace else binding.x)
        ry = (base[1] + vy) if vy is not None else (
            (base[1] + binding.dy) if binding.displace else binding.y)
        return (rx, ry)
    if binding.uses_reference:
        base = lookup(binding.target, binding.ref_point)
        if base is None:
            return current
        if binding.polar and binding.has_variable:
            ox, oy = _polar_delta(binding, eval_var)
            return (base[0] + ox, base[1] + oy)
        vx = _eval_var_scaled(binding.var_x, binding.factor_x, eval_var, flip_y=False)
        vy = _eval_var_scaled(binding.var_y, binding.factor_y, eval_var, flip_y=True)
        return (base[0] + (vx if vx is not None else binding.dx),
                base[1] + (vy if vy is not None else binding.dy))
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
    binding.var_x = (model.get_string(point_attr(point, "var_x"), "") or "").strip()
    binding.var_y = (model.get_string(point_attr(point, "var_y"), "") or "").strip()
    fx = model.get(point_attr(point, "factor_x"), None)
    fy = model.get(point_attr(point, "factor_y"), None)
    binding.factor_x = float(fx) if fx is not None else 1.0
    binding.factor_y = float(fy) if fy is not None else 1.0
    binding.phi0 = float(model.get(point_attr(point, "phi0"), 0.0) or 0.0)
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
    vx = (binding.var_x or "").strip()
    vy = (binding.var_y or "").strip()
    if vx:
        model.put(point_attr(point, "var_x"), vx)
        model.put(point_attr(point, "factor_x"), _clean(binding.factor_x))
    else:
        model.remove(point_attr(point, "var_x"))
        model.remove(point_attr(point, "factor_x"))
    if vy:
        model.put(point_attr(point, "var_y"), vy)
        model.put(point_attr(point, "factor_y"), _clean(binding.factor_y))
    else:
        model.remove(point_attr(point, "var_y"))
        model.remove(point_attr(point, "factor_y"))
    if vy and binding.polar and abs(float(binding.phi0)) > 1e-12:
        model.put(point_attr(point, "phi0"), _clean(binding.phi0))
    else:
        model.remove(point_attr(point, "phi0"))


def has_bound_variables(model, points=REF_POINTS) -> bool:
    """True nếu bất kỳ điểm nào của model có gắn biến mô hình (var_x / var_y)."""
    for p in points:
        if (model.get_string(point_attr(p, "var_x"), "") or "").strip():
            return True
        if (model.get_string(point_attr(p, "var_y"), "") or "").strip():
            return True
    return False


def point_binding_targets(model, points=REF_POINTS) -> set:
    """Tập tên (chữ thường) các vật đích được tham chiếu bởi P1/P2/P3/...

    Gồm:
      - ``p*_target`` khi chế độ là Relative / Following.
      - ``p*_null_target`` khi chế độ là Absolute và ``p*_null_mode == 'relative'``.
    Dùng chung cho runtime live và BFS kéo-thả thiết kế (cascade_formula_updates).
    """
    targets = set()
    if model is None:
        return targets
    for p in points:
        mode = (model.get_string(point_attr(p, "mode"), "") or "").strip().lower()
        if mode in (MODE_RELATIVE, MODE_FOLLOWING):
            tgt = (model.get_string(point_attr(p, "target"), "") or "").strip().lower()
            if tgt:
                targets.add(tgt)
        elif mode == MODE_ABSOLUTE:
            nmode = (model.get_string(point_attr(p, ATTR_NULL_MODE), "") or "").strip().lower()
            if nmode == NULL_MODE_RELATIVE:
                ntgt = (model.get_string(point_attr(p, ATTR_NULL_TARGET), "") or "").strip().lower()
                if ntgt:
                    targets.add(ntgt)
    return targets


def has_target_reference(model, points=REF_POINTS) -> bool:
    """True nếu bất kỳ điểm nào tham chiếu sang vật khác (Relative / Null point)."""
    return bool(point_binding_targets(model, points))


def has_live_point_binding(model, points=REF_POINTS) -> bool:
    """True nếu model cần tự giải P1/P2/... mỗi frame khi Play (có biến hoặc bám vật khác)."""
    return has_bound_variables(model, points) or has_target_reference(model, points)


def resolve_pos_source(
    model,
    supports_point_binding: bool,
    is_point_only: bool = False,
    points=REF_POINTS,
) -> str:
    """Xác định nguồn điều khiển hình học duy nhất của widget ('points' | 'location').

    - Widget không hỗ trợ point binding (control UI / gauge) -> luôn 'location'.
    - Widget thuần điểm mút (Bar/Line/Arrow/Spring/Circle/...) -> luôn 'points'.
    - Widget hỗ trợ cả hai: ưu tiên key tường minh `ATTR_POS_SOURCE`; nếu file cũ
      chưa có key thì tự suy luận giữ tương thích ngược:
        + Có công thức vị trí/kích thước, Delta, self-anchor khác center, hoặc
          locationmode đã lưu -> 'location' (bảo toàn 100% file .pap JPAKMA cũ).
        + Ngược lại (hình vẽ mới hoặc đã cấu hình P1/P2) -> 'points' (chuẩn PAKMA).
    """
    if not supports_point_binding:
        return POS_SOURCE_LOCATION
    if is_point_only:
        return POS_SOURCE_POINTS
    if model is None:
        return POS_SOURCE_POINTS
    try:
        raw = (model.get_string(ATTR_POS_SOURCE, "") or "").strip().lower()
    except Exception:
        raw = ""
    if raw in (POS_SOURCE_POINTS, POS_SOURCE_LOCATION):
        return raw

    # Suy luận tương thích ngược cho file/model chưa ghi ATTR_POS_SOURCE.
    try:
        for key in (ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT):
            if (model.get_string(key, "") or "").strip():
                return POS_SOURCE_LOCATION
        if model.get_int(ATTR_POS_RELATIVE, 0):
            return POS_SOURCE_LOCATION
        anch = (model.get_string(ATTR_SELF_ANCHOR, "") or "").strip().lower()
        if anch and anch != SELF_ANCHOR_DEFAULT:
            return POS_SOURCE_LOCATION
        if (model.get_string(ATTR_LOCATION_MODE, "") or "").strip():
            return POS_SOURCE_LOCATION
    except Exception:
        pass
    return POS_SOURCE_POINTS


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
    eval_var: Optional[Callable[[str], Optional[float]]] = None,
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
            sibling = resolve_point_live(model, other, lookup, visiting, geometry, eval_var=eval_var)
            return resolve_point(binding, lookup, current, sibling_point=sibling, eval_var=eval_var)
        return resolve_point(binding, lookup, current,
                             null_point=null_point_value(model, point, lookup),
                             eval_var=eval_var)
    finally:
        visiting.discard(key)


def resolve_points(
    model,
    lookup: Callable[[str, str], Optional[Tuple[float, float]]],
    geometry=None,
    eval_var: Optional[Callable[[str], Optional[float]]] = None,
) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """Giải 2 điểm (P1, P2) của model theo adapter ``geometry`` (bản LIVE)."""
    geometry = geometry or BBOX
    visiting: set = set()
    p1 = resolve_point_live(model, "P1", lookup, visiting, geometry, eval_var=eval_var)
    p2 = resolve_point_live(model, "P2", lookup, visiting, geometry, eval_var=eval_var)
    return p1, p2


def resolve_rect(
    model,
    lookup: Callable[[str, str], Optional[Tuple[float, float]]],
) -> Tuple[float, float, float, float]:
    """Giải hộp bao (x, y, w, h) từ 2 điểm P1/P2 (tương thích code cũ, bbox)."""
    p1, p2 = resolve_points(model, lookup)
    return rect_from_points(p1, p2)