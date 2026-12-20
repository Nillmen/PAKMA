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
import re
from dataclasses import dataclass
from typing import Callable, Dict, Iterable, List, Optional, Tuple

from util.constants import (
    ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT,
    ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
    ATTR_START_X_TERM, ATTR_START_Y_TERM, ATTR_END_X_TERM, ATTR_END_Y_TERM,
    ATTR_TERM_LENGTH, ATTR_TERM_ANGLE,
    ATTR_NULL_MODE, ATTR_NULL_X, ATTR_NULL_Y, ATTR_NULL_TARGET, ATTR_NULL_POINT,
    ATTR_POS_SOURCE, POS_SOURCE_POINTS, POS_SOURCE_LOCATION,
    ATTR_POS_RELATIVE, ATTR_SELF_ANCHOR, SELF_ANCHOR_DEFAULT, ATTR_LOCATION_MODE,
    ATTR_POLY_FORMULA_MODE, POLY_FORMULA_VERTICES,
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
# Các điểm neo hình học trực tiếp trên vật Animation (đủ 9 điểm hộp bao/vành + End cho chuỗi vectơ)
ANCHOR_REF_POINTS: Tuple[str, ...] = (
    "Center", "TopLeft", "Top", "TopRight",
    "Left", "Right", "BottomLeft", "Bottom", "BottomRight",
    "End",
)
ANCHOR_REF_POINTS_LOWER = frozenset(p.lower() for p in ANCHOR_REF_POINTS)

# Tham chiếu trực tiếp thuộc tính đối tượng hoạt hình trong var_x / var_y: "<Ball>.centerx"
_ANIM_REF_RE = re.compile(r"<\s*([^<>]+?)\s*>\s*\.\s*([A-Za-z_][A-Za-z0-9_]*)")


def extract_anim_ref_targets(expr: str) -> set:
    """Trích tập tên (chữ thường) các đối tượng Animation trong chuỗi '<Obj>.prop'."""
    if not expr or "<" not in str(expr):
        return set()
    return {m.group(1).strip().lower() for m in _ANIM_REF_RE.finditer(str(expr)) if m.group(1).strip()}


def is_anim_ref_expr(expr: str) -> bool:
    """True nếu biểu thức var_x/var_y là tham chiếu trực tiếp sang thuộc tính vật Animation."""
    return bool(extract_anim_ref_targets(expr))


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
    is_x: bool = True,
) -> Optional[float]:
    """Đánh giá biến mô hình * factor (None nếu không gắn biến hoặc chưa có trị)."""
    name = (var_name or "").strip()
    if not name or not callable(eval_var):
        return None
    try:
        if getattr(eval_var, "_accepts_axis", False):
            val = eval_var(name, is_x=is_x)
        else:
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
    coord_frame=None,
) -> Tuple[float, float]:
    """Vector cực (dx, dy) trong hệ scene (Y hướng xuống) có hỗ trợ biến * factor và CoordFrame."""
    r_dyn = _eval_var_scaled(binding.var_x, binding.factor_x, eval_var, flip_y=False, is_x=True)
    phi_dyn = _eval_var_scaled(binding.var_y, binding.factor_y, eval_var, flip_y=False, is_x=False)
    use_frame = (coord_frame is not None and not getattr(coord_frame, "is_screen", True))
    if use_frame and (r_dyn is not None or phi_dyn is not None):
        r_u, phi_u = coord_frame.polar_from_scene(
            binding.r * math.cos(binding.phi),
            binding.r * math.sin(binding.phi),
        )
        r_use = r_dyn if r_dyn is not None else r_u
        phi_use = (phi_dyn + math.radians(binding.phi0)) if phi_dyn is not None else phi_u
        return coord_frame.polar_to_scene(r_use, phi_use)
    r = r_dyn if r_dyn is not None else binding.r
    if phi_dyn is not None:
        # Biến góc phi theo hệ Y-lên (radian) + Phi0 (độ) -> lật dấu sang scene.
        phi = -(phi_dyn + math.radians(binding.phi0))
    else:
        phi = binding.phi
    return (r * math.cos(phi), r * math.sin(phi))


def _eval_cartesian_var_delta(
    binding: PointBinding,
    eval_var: Optional[Callable[[str], Optional[float]]],
    coord_frame=None,
) -> Tuple[Optional[float], Optional[float]]:
    """Đánh giá (var_x*factor_x, var_y*factor_y) đã quy đổi sang độ dời Scene px (Y xuống)."""
    use_frame = (coord_frame is not None and not getattr(coord_frame, "is_screen", True))
    vx = _eval_var_scaled(binding.var_x, binding.factor_x, eval_var, flip_y=False, is_x=True)
    vy = _eval_var_scaled(binding.var_y, binding.factor_y, eval_var, flip_y=(not use_frame), is_x=False)
    if use_frame:
        if vx is not None:
            vx = coord_frame.delta_to_scene(vx, 0.0)[0]
        if vy is not None:
            vy = coord_frame.delta_to_scene(0.0, vy)[1]
    return vx, vy


def resolve_point(
    binding: PointBinding,
    lookup: Callable[[str, str], Optional[Tuple[float, float]]],
    current: Tuple[float, float],
    null_point: Optional[Tuple[float, float]] = None,
    sibling_point: Optional[Tuple[float, float]] = None,
    eval_var: Optional[Callable[[str], Optional[float]]] = None,
    coord_frame=None,
) -> Tuple[float, float]:
    """Trả toạ độ tuyệt đối (Scene px, Y xuống) của điểm.

    Khi truyền ``coord_frame`` (khác Screen):
      - Chế độ ``Absolute`` không có ``null_point`` lấy gốc ``(frame.ox, frame.oy)``.
      - Các biến động ``var_x*factor_x``, ``var_y*factor_y`` và cực ``Polar`` có biến
        được quy đổi qua ``coord_frame.delta_to_scene`` / ``polar_to_scene``.
      - Điểm mốc tham chiếu của vật khác (``lookup``) giữ nguyên vị trí Scene px thật.
      - Các hằng số tĩnh trong ``binding`` đã được lưu sẵn theo Scene px.
    """
    use_frame = (coord_frame is not None and not getattr(coord_frame, "is_screen", True))
    if binding.mode == MODE_RELTO:
        base = sibling_point if sibling_point is not None else current
        if binding.polar:
            ox, oy = _polar_delta(binding, eval_var, coord_frame=coord_frame)
            return (base[0] + ox, base[1] + oy)
        vx, vy = _eval_cartesian_var_delta(binding, eval_var, coord_frame=coord_frame)
        return (base[0] + (vx if vx is not None else binding.dx),
                base[1] + (vy if vy is not None else binding.dy))
    if binding.is_absolute:
        if null_point is not None:
            base = null_point
        elif use_frame:
            base = (float(coord_frame.ox), float(coord_frame.oy))
        else:
            base = (0.0, 0.0)
        if binding.polar:
            ox, oy = _polar_delta(binding, eval_var, coord_frame=coord_frame)
            return (base[0] + ox, base[1] + oy)
        vx, vy = _eval_cartesian_var_delta(binding, eval_var, coord_frame=coord_frame)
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
            ox, oy = _polar_delta(binding, eval_var, coord_frame=coord_frame)
            return (base[0] + ox, base[1] + oy)
        vx, vy = _eval_cartesian_var_delta(binding, eval_var, coord_frame=coord_frame)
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
      - Tham chiếu trực tiếp ``<Obj>.prop`` trong ``p*_var_x`` / ``p*_var_y``.
    Dùng chung cho runtime live, Save Guard chặn vòng và BFS kéo-thả thiết kế.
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
        for vkey in (point_attr(p, "var_x"), point_attr(p, "var_y")):
            vexpr = (model.get_string(vkey, "") or "").strip()
            if vexpr and "<" in vexpr:
                targets.update(extract_anim_ref_targets(vexpr))
    return targets


def has_target_reference(model, points=REF_POINTS) -> bool:
    """True nếu bất kỳ điểm nào tham chiếu sang vật khác (Relative / Null point / trục <Obj>.prop)."""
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
    - Widget thuần điểm (MultiVector/ChainVector) -> luôn 'points'.
    - Widget hỗ trợ cả hai (gồm cả vật 2 điểm mút Arrow/Spring/Vector/Bar/Line/Resistor/Circle):
      ưu tiên key tường minh `ATTR_POS_SOURCE`; nếu file cũ chưa có key thì tự suy luận:
        + Có công thức vị trí/kích thước/2 đầu mút/Polar, Delta, self-anchor khác center,
          hoặc locationmode đã lưu -> 'location' (bảo toàn 100% file .pap JPAKMA cũ).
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
        for key in (
            ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
            ATTR_START_X_TERM, ATTR_START_Y_TERM, ATTR_END_X_TERM, ATTR_END_Y_TERM,
            ATTR_TERM_LENGTH, ATTR_TERM_ANGLE,
        ):
            if (model.get_string(key, "") or "").strip():
                return POS_SOURCE_LOCATION
        if model.get_int(ATTR_POS_RELATIVE, 0):
            return POS_SOURCE_LOCATION
        anch = (model.get_string(ATTR_SELF_ANCHOR, "") or "").strip().lower()
        if anch and anch != SELF_ANCHOR_DEFAULT:
            return POS_SOURCE_LOCATION
        if (model.get_string(ATTR_LOCATION_MODE, "") or "").strip():
            return POS_SOURCE_LOCATION
        if (model.get_string(ATTR_POLY_FORMULA_MODE, "") or "").strip().lower() == POLY_FORMULA_VERTICES:
            return POS_SOURCE_LOCATION
        for key in poly_vertex_term_keys(points):
            if (model.get_string(key, "") or "").strip():
                return POS_SOURCE_LOCATION
    except Exception:
        pass
    return POS_SOURCE_POINTS


def poly_vertex_term_keys(points: Iterable[str]) -> Tuple[str, ...]:
    """Tên các khóa công thức đỉnh (`p1_term_x`, `p1_term_y`, ...) của Polygon."""
    out = []
    for p in points:
        out.append(point_attr(p, "term_x"))
        out.append(point_attr(p, "term_y"))
    return tuple(out)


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
    coord_frame=None,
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
            sibling = resolve_point_live(
                model, other, lookup, visiting, geometry,
                eval_var=eval_var, coord_frame=coord_frame,
            )
            return resolve_point(
                binding, lookup, current, sibling_point=sibling,
                eval_var=eval_var, coord_frame=coord_frame,
            )
        null_pt = null_point_value(model, point, lookup) if binding.mode == MODE_ABSOLUTE else None
        return resolve_point(
            binding, lookup, current,
            null_point=null_pt,
            eval_var=eval_var, coord_frame=coord_frame,
        )
    finally:
        visiting.discard(key)


def resolve_points(
    model,
    lookup: Callable[[str, str], Optional[Tuple[float, float]]],
    geometry=None,
    eval_var: Optional[Callable[[str], Optional[float]]] = None,
    coord_frame=None,
) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """Giải 2 điểm (P1, P2) của model theo adapter ``geometry`` (bản LIVE)."""
    geometry = geometry or BBOX
    visiting: set = set()
    p1 = resolve_point_live(model, "P1", lookup, visiting, geometry, eval_var=eval_var, coord_frame=coord_frame)
    p2 = resolve_point_live(model, "P2", lookup, visiting, geometry, eval_var=eval_var, coord_frame=coord_frame)
    return p1, p2


def resolve_rect(
    model,
    lookup: Callable[[str, str], Optional[Tuple[float, float]]],
) -> Tuple[float, float, float, float]:
    """Giải hộp bao (x, y, w, h) từ 2 điểm P1/P2 (tương thích code cũ, bbox)."""
    p1, p2 = resolve_points(model, lookup)
    return rect_from_points(p1, p2)


# --------------------------------------------------------------------------
# Ràng buộc kéo-thả & Rigid-Group cho Point P1/P2/P3/Points (thuần Python)
# --------------------------------------------------------------------------

def _same_delta(d1: Tuple[float, float], d2: Optional[Tuple[float, float]], tol: float = 1.5) -> bool:
    if d2 is None:
        return False
    return abs(d1[0] - d2[0]) <= tol and abs(d1[1] - d2[1]) <= tol


def find_broken_point_links(
    model,
    points: Iterable[str],
    moved_points: Iterable[str],
    deltas: Dict[str, Tuple[float, float]],
    self_name: str,
    own_delta: Optional[Tuple[float, float]] = None,
    geometry=None,
    existing_targets: Optional[Iterable[str]] = None,
) -> List[dict]:
    """Phát hiện các liên kết P1/P2/... bị phá vỡ khi kéo thân hoặc kéo riêng tay nắm.

    - Không cảnh báo với: Fixed, Absolute hằng số / chỉ gắn biến Model thuần,
      Const. form, Rel. to khi kéo cả thân, liên kết chết trỏ tới vật không còn
      tồn tại trong ``existing_targets``, hoặc khi kéo nhóm rigid-group
      (vật đích dịch cùng delta với vật đang xét).
    - Trả danh sách entry mô tả từng điểm bị phá liên kết để UI hỏi xác nhận
      (Cập nhật độ lệch / Gỡ liên kết -> Fixed / Hủy).
    """
    if model is None:
        return []
    self_low = (self_name or "").strip().lower()
    if own_delta is None:
        own_delta = deltas.get(self_low)
    if own_delta is None or (abs(own_delta[0]) < 0.5 and abs(own_delta[1]) < 0.5):
        return []

    alive: Optional[set] = None
    if existing_targets is not None:
        alive = {str(t or "").strip().lower() for t in existing_targets if str(t or "").strip()}

    moved_set = {p.strip().upper() for p in moved_points}
    broken: List[dict] = []
    for pt in points:
        pt_u = pt.strip().upper()
        if pt_u not in moved_set:
            continue
        if not model.contains(point_attr(pt_u, "mode")):
            continue
        binding = read_binding(model, pt_u, geometry=geometry)

        # 1. Relative / Following bám vật khác
        if binding.uses_reference and (binding.target or "").strip():
            tgt = binding.target.strip()
            tgt_low = tgt.lower()
            if alive is not None and tgt_low not in alive:
                continue  # vật đích đã bị xóa -> liên kết chết, không báo chặn
            ref_low = (binding.ref_point or "P1").strip().lower()
            tgt_delta_opt = deltas.get(f"{tgt_low}.{ref_low}", deltas.get(tgt_low))
            if tgt_low != self_low and not _same_delta(own_delta, tgt_delta_opt):
                tgt_delta = tgt_delta_opt or (0.0, 0.0)
                rel_shift = (own_delta[0] - tgt_delta[0], own_delta[1] - tgt_delta[1])
                broken.append({
                    "point": pt_u,
                    "kind": "relative",
                    "targets": [tgt],
                    "rel_shift": rel_shift,
                    "can_update_offset": not binding.has_variable,
                    "label": f"{pt_u} → {tgt}.{binding.ref_point or 'P1'}",
                })
                continue

        # 2. Absolute có Null point bám vật khác
        if binding.is_absolute:
            nmode, _nx, _ny, ntgt, nref = read_null(model, pt_u)
            ntgt_s = (ntgt or "").strip()
            if nmode == NULL_MODE_RELATIVE and ntgt_s:
                ntgt_low = ntgt_s.lower()
                if alive is None or ntgt_low in alive:
                    nref_low = (nref or "P1").strip().lower()
                    ntgt_delta_opt = deltas.get(f"{ntgt_low}.{nref_low}", deltas.get(ntgt_low))
                    if ntgt_low != self_low and not _same_delta(own_delta, ntgt_delta_opt):
                        tgt_delta = ntgt_delta_opt or (0.0, 0.0)
                        rel_shift = (own_delta[0] - tgt_delta[0], own_delta[1] - tgt_delta[1])
                        broken.append({
                            "point": pt_u,
                            "kind": "null_relative",
                            "targets": [ntgt_s],
                            "rel_shift": rel_shift,
                            "can_update_offset": bool((binding.displace or binding.polar) and not binding.has_variable),
                            "label": f"{pt_u} (null → {ntgt_s}.{nref or 'P1'})",
                        })
                        continue

        # 3. Trục var_x / var_y gắn trực tiếp thuộc tính vật Animation (<Obj>.prop)
        axis_targets = set()
        axis_exprs = []
        for axis_key, vexpr in (("x", binding.var_x), ("y", binding.var_y)):
            tgts = extract_anim_ref_targets(vexpr)
            if alive is not None:
                tgts = {t for t in tgts if t in alive}
            if tgts:
                axis_targets.update(tgts)
                axis_exprs.append(f"{axis_key}={vexpr}")
        if axis_targets:
            broken_tgts = [
                t for t in sorted(axis_targets)
                if t != self_low and not _same_delta(own_delta, deltas.get(t))
            ]
            if broken_tgts:
                broken.append({
                    "point": pt_u,
                    "kind": "axis_ref",
                    "targets": broken_tgts,
                    "rel_shift": own_delta,
                    "can_update_offset": False,
                    "label": f"{pt_u} ({', '.join(axis_exprs)})",
                })

    return broken


def find_dangling_point_targets(
    model,
    points: Iterable[str],
    existing_targets: Iterable[str],
) -> set:
    """Trả về tập tên (chữ thường) các vật đích bị tham chiếu bởi P1/P2 nhưng không còn trên scene."""
    if model is None:
        return set()
    alive = {str(t or "").strip().lower() for t in existing_targets if str(t or "").strip()}
    return point_binding_targets(model, points) - alive


def detach_point_bindings_for_targets(
    model,
    points: Iterable[str],
    deleted_targets: Iterable[str],
    geometry=None,
) -> bool:
    """Gỡ sạch các liên kết P1/P2/... đang trỏ vào bất kỳ vật nào trong ``deleted_targets``.

    Giữ nguyên hình học hiện tại của vật phụ thuộc:
      - Relative / Following trỏ tới vật bị xóa -> chuyển sang Fixed tại toạ độ hiện tại.
      - Absolute có Null point Relative trỏ tới vật bị xóa -> bỏ Null point, tắt displace/polar.
      - Trục var_x / var_y chứa '<DeletedObj>.prop' -> chỉ gỡ trục tham chiếu vật bị xóa về số cố định.
    """
    if model is None:
        return False
    dead = {str(t or "").strip().lower() for t in deleted_targets if str(t or "").strip()}
    if not dead:
        return False
    geom = geometry or BBOX
    changed = False
    for pt in points:
        pt_u = pt.strip().upper()
        if not model.contains(point_attr(pt_u, "mode")):
            continue
        binding = read_binding(model, pt_u, geometry=geom)
        cur = geom.read_point(model, pt_u)
        pt_changed = False

        # 1. Relative / Following trỏ tới vật bị xóa -> Fixed
        if binding.uses_reference and (binding.target or "").strip().lower() in dead:
            binding.mode = MODE_FIXED
            binding.target = ""
            if cur is not None:
                binding.x, binding.y = cur
            pt_changed = True

        # 2. Absolute có Null point Relative trỏ tới vật bị xóa -> gỡ Null point
        if binding.is_absolute:
            nmode, _nx, _ny, ntgt, _nref = read_null(model, pt_u)
            if nmode == NULL_MODE_RELATIVE and (ntgt or "").strip().lower() in dead:
                model.put(point_attr(pt_u, ATTR_NULL_MODE), NULL_MODE_NONE)
                model.remove(point_attr(pt_u, ATTR_NULL_TARGET))
                model.remove(point_attr(pt_u, ATTR_NULL_POINT))
                binding.displace = False
                binding.polar = False
                if cur is not None:
                    binding.x, binding.y = cur
                pt_changed = True

        # 3. Trục var_x / var_y chứa '<DeletedObj>.prop' -> chỉ gỡ trục bị ảnh hưởng
        if extract_anim_ref_targets(binding.var_x) & dead:
            binding.var_x = ""
            binding.factor_x = 1.0
            if cur is not None:
                binding.x = cur[0]
            pt_changed = True
        if extract_anim_ref_targets(binding.var_y) & dead:
            binding.var_y = ""
            binding.factor_y = 1.0
            if cur is not None:
                binding.y = cur[1]
            pt_changed = True

        if pt_changed:
            write_binding(model, pt_u, binding)
            changed = True
    return changed


def update_point_binding_offsets(model, broken_entries: List[dict], geometry=None) -> bool:
    """Cộng phần dịch chuyển tương đối vào (dx, dy) / (r, phi) để giữ nguyên liên kết bám."""
    if model is None or not broken_entries:
        return False
    updated = False
    for entry in broken_entries:
        if not entry.get("can_update_offset"):
            continue
        pt = entry["point"]
        sdx, sdy = entry.get("rel_shift", (0.0, 0.0))
        binding = read_binding(model, pt, geometry=geometry)
        if binding.polar:
            base_dx = binding.r * math.cos(binding.phi)
            base_dy = binding.r * math.sin(binding.phi)
        else:
            base_dx = binding.dx
            base_dy = binding.dy
        new_dx = base_dx + float(sdx)
        new_dy = base_dy + float(sdy)
        binding.dx = new_dx
        binding.dy = new_dy
        if binding.polar:
            binding.r = math.hypot(new_dx, new_dy)
            binding.phi = math.atan2(new_dy, new_dx)
        elif binding.is_absolute and binding.displace:
            binding.x = new_dx
            binding.y = new_dy
        write_binding(model, pt, binding)
        updated = True
    return updated


def detach_point_bindings_to_fixed(model, broken_entries: List[dict], geometry=None) -> bool:
    """Gỡ liên kết của các điểm bị phá vỡ sang Fixed (hoặc gỡ Null point / axis ref)."""
    if model is None or not broken_entries:
        return False
    changed = False
    geom = geometry or BBOX
    for entry in broken_entries:
        pt = entry["point"]
        kind = entry.get("kind")
        binding = read_binding(model, pt, geometry=geom)
        cur = geom.read_point(model, pt)
        if kind == "relative":
            binding.mode = MODE_FIXED
            binding.target = ""
            if cur is not None:
                binding.x, binding.y = cur
            write_binding(model, pt, binding)
            changed = True
        elif kind == "null_relative":
            model.put(point_attr(pt, ATTR_NULL_MODE), NULL_MODE_NONE)
            model.remove(point_attr(pt, ATTR_NULL_TARGET))
            model.remove(point_attr(pt, ATTR_NULL_POINT))
            binding.displace = False
            if cur is not None:
                binding.x, binding.y = cur
            write_binding(model, pt, binding)
            changed = True
        elif kind == "axis_ref":
            if is_anim_ref_expr(binding.var_x):
                binding.var_x = ""
                binding.factor_x = 1.0
            if is_anim_ref_expr(binding.var_y):
                binding.var_y = ""
                binding.factor_y = 1.0
            if cur is not None:
                binding.x, binding.y = cur
            write_binding(model, pt, binding)
            changed = True
    return changed