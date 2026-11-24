"""
Bo chuyen doi 2 chieu giua che do chon co dinh kieu PAKMA 2002 (TfrPunktverbindung)
va chuoi cong thuc backend (`xterm`, `yterm`, `angleterm`, `lengthterm`...).

Module THUAN Python (khong import Qt) de `gui.dlg` va test headless dung chung.

4 che do co dinh ho tro tren Tab Animation (Muc 5.1):
  1. Fixed (co dinh): so thuan, vd `"120"`, `"-12.5"`.
  2. Variable (theo bien Model + Factor + Offset/Goc):
       vd `"x"`, `"-v * 0.5"`, `"181 + U * 10"`, `"U3 * 20"`.
  3. Object (bam vat khac + diem neo + khoang doi):
       ke thua `AxisTerm` (`"<Cau>.centerx + 10"`).
  4. RelativePoint (diem mut P2 tuong doi theo P1):
       De-cac (`dx`, `dy`) hoac Cuc (`r`, `phi`) theo bien + Factor.

Moi bieu thuc phuc tap hon (nhieu bien, ham phi tuyen...) tra `None` de UI
giu nguyen chuoi term goc, bao toan 100% tuong thich 54 file demo `.pap`.
"""
import re
from dataclasses import dataclass
from typing import Iterable, Optional, Tuple

from util.location_term import AxisTerm, build_axis_term, parse_axis_term
from util.math_util import format_number

MODE_FIXED = "fixed"
MODE_VARIABLE = "variable"
MODE_OBJECT = "object"
MODE_REL_CARTESIAN = "cartesian"
MODE_REL_POLAR = "polar"

_NUM = r"[+-]?\d+(?:[.,]\d+)?"
_UNUM = r"\d+(?:[.,]\d+)?"
_IDENT = r"[A-Za-z_][A-Za-z0-9_]*"

_PURE_NUM_RE = re.compile(rf"^(?P<num>{_NUM})$")

# Cac mau tuyen tinh 1 bien pho bien trong 54 file demo-pap/*.pap:
#   a) x, +x, -x
_VAR_ONLY_RE = re.compile(rf"^(?P<sign>[+-])?\s*(?P<var>{_IDENT})$")
#   b) factor * var  hoac  var * factor  (co the kem dau tru phia truoc)
_FACTOR_VAR_RE = re.compile(rf"^(?P<factor>{_NUM})\s*\*\s*(?P<var>{_IDENT})$")
_VAR_FACTOR_RE = re.compile(rf"^(?P<vsign>[+-])?\s*(?P<var>{_IDENT})\s*\*\s*(?P<factor>{_NUM})$")
#   c) offset +/- var [* factor]  hoac  offset +/- factor * var
_OFFSET_THEN_TERM_RE = re.compile(
    rf"^(?P<offset>{_NUM})\s*(?P<op>[+-])\s*(?P<term>.+)$"
)
#   d) var [* factor] +/- offset  hoac  factor * var +/- offset
_TERM_THEN_OFFSET_RE = re.compile(
    rf"^(?P<term>.+?)\s*(?P<op>[+-])\s*(?P<offset>{_UNUM})$"
)

# Mau cuc P2 tuong doi theo P1:  r * cos(phi)  /  r * sin(phi)
_POLAR_COS_RE = re.compile(rf"^(?P<r>.+?)\s*\*\s*cos\(\s*(?P<phi>.+?)\s*\)$", re.IGNORECASE)
_POLAR_SIN_RE = re.compile(rf"^(?P<r>.+?)\s*\*\s*sin\(\s*(?P<phi>.+?)\s*\)$", re.IGNORECASE)


def _to_float(text: str) -> float:
    return float(str(text).strip().replace(",", "."))


def _parse_var_factor_core(expr: str) -> Optional[Tuple[str, float]]:
    """Phan tich phan chua bien thanh (var_name, factor) (khong gom offset)."""
    s = (expr or "").strip()
    if not s:
        return None
    m = _VAR_ONLY_RE.match(s)
    if m:
        sign = -1.0 if m.group("sign") == "-" else 1.0
        return m.group("var"), sign
    m = _FACTOR_VAR_RE.match(s)
    if m:
        return m.group("var"), _to_float(m.group("factor"))
    m = _VAR_FACTOR_RE.match(s)
    if m:
        vsign = -1.0 if m.group("vsign") == "-" else 1.0
        return m.group("var"), vsign * _to_float(m.group("factor"))
    return None


def _match_known_var(name: str, known_vars: Iterable[str]) -> Optional[str]:
    """Khop ten bien voi tap bien Model (khong phan biet hoa/thuong, tra ten chuan)."""
    low = (name or "").strip().lower()
    if not low:
        return None
    for v in known_vars:
        sv = str(v).strip()
        if sv.lower() == low:
            return sv
    return None


@dataclass(frozen=True)
class ScalarBinding:
    """Gan ket cho mot dai luong vo huong (kich thuoc, goc xoay, dong ho, do thi...).

    - mode == "fixed": gia tri hang `offset`.
    - mode == "variable": `offset + var_name * factor`.
    """
    mode: str = MODE_FIXED
    offset: float = 0.0
    var_name: Optional[str] = None
    factor: float = 1.0

    @property
    def is_fixed(self) -> bool:
        return self.mode == MODE_FIXED or not self.var_name


@dataclass(frozen=True)
class AxisBinding:
    """Gan ket cho mot truc toa do X/Y cua Animation Widget (PAKMA 2002)."""
    mode: str = MODE_FIXED
    offset: float = 0.0
    var_name: Optional[str] = None
    factor: float = 1.0
    object_name: Optional[str] = None
    prop: str = ""

    @property
    def is_fixed(self) -> bool:
        return self.mode == MODE_FIXED

    @property
    def is_variable(self) -> bool:
        return self.mode == MODE_VARIABLE and bool(self.var_name)

    @property
    def is_object(self) -> bool:
        return self.mode == MODE_OBJECT and bool(self.object_name)

    def to_axis_term(self) -> Optional[AxisTerm]:
        """Chuyen ve AxisTerm cu neu la che do Fixed hoac Object."""
        if self.is_fixed:
            return AxisTerm(None, "", self.offset)
        if self.is_object:
            return AxisTerm(self.object_name, self.prop, self.offset)
        return None


@dataclass(frozen=True)
class RelativePointBinding:
    """Gan ket cho diem mut thu 2 (P2) tuong doi theo diem mut 1 (P1)."""
    mode: str = MODE_REL_CARTESIAN  # "cartesian" | "polar"
    # Cartesian: dx, dy; Polar: r, phi
    first: ScalarBinding = ScalarBinding(MODE_FIXED, 0.0)
    second: ScalarBinding = ScalarBinding(MODE_FIXED, 0.0)


# -----------------------------------------------------------------------------
# Build (Sinh chuoi term gon, chuan JPAKMA/PyPAKMA)
# -----------------------------------------------------------------------------

def _build_var_term(var_name: str, factor: float, offset: float) -> str:
    """Sinh chuoi tuyen tinh gon: `x`, `-x`, `x * 10`, `-v * 0.5`, `181 + U * 10`."""
    if abs(factor) < 1e-12:
        return format_number(offset)

    # Bieu dien phan bien * factor (khong dau)
    abs_f = abs(factor)
    neg = factor < 0
    if abs(abs_f - 1.0) < 1e-9:
        var_part = var_name
    else:
        var_part = f"{var_name} * {format_number(abs_f)}"

    if abs(offset) < 1e-9:
        return f"-{var_part}" if neg else var_part

    sign = "-" if neg else "+"
    return f"{format_number(offset)} {sign} {var_part}"


def build_scalar_binding(binding: ScalarBinding) -> str:
    if binding.is_fixed:
        return format_number(binding.offset)
    return _build_var_term(binding.var_name, binding.factor, binding.offset)


def build_axis_binding(binding: AxisBinding) -> str:
    if binding.is_object:
        return build_axis_term(AxisTerm(binding.object_name, binding.prop, binding.offset))
    if binding.is_variable:
        return _build_var_term(binding.var_name, binding.factor, binding.offset)
    return format_number(binding.offset)


def build_relative_point_terms(binding: RelativePointBinding) -> Tuple[str, str]:
    """Sinh cap chuoi (dx_term, dy_term) cho diem mut P2 tuong doi theo P1."""
    t1 = build_scalar_binding(binding.first)
    t2 = build_scalar_binding(binding.second)
    if binding.mode == MODE_REL_POLAR:
        r_expr = f"({t1})" if ("+" in t1 or "-" in t1[1:]) else t1
        return f"{r_expr} * cos({t2})", f"{r_expr} * sin({t2})"
    return t1, t2


# -----------------------------------------------------------------------------
# Parse (Doc nguoc tu chuoi term -> Binding; khong khop -> None)
# -----------------------------------------------------------------------------

def parse_scalar_binding(term: str, known_vars: Iterable[str]) -> Optional[ScalarBinding]:
    """Phan tich chuoi term thanh Fixed hoac Variable*Factor + Offset."""
    s = (term or "").strip()
    if not s:
        return None

    m_num = _PURE_NUM_RE.match(s)
    if m_num:
        return ScalarBinding(MODE_FIXED, _to_float(m_num.group("num")))

    vars_list = [str(v).strip() for v in known_vars if str(v).strip()]
    if not vars_list:
        return None

    # 1. Khong co offset: x, -v, 2*x, -v*0.5
    core = _parse_var_factor_core(s)
    if core is not None:
        v_canonical = _match_known_var(core[0], vars_list)
        if v_canonical is not None:
            return ScalarBinding(MODE_VARIABLE, 0.0, v_canonical, core[1])

    # 2. Dang: offset +/- (var * factor)
    m_off = _OFFSET_THEN_TERM_RE.match(s)
    if m_off:
        core = _parse_var_factor_core(m_off.group("term"))
        if core is not None:
            v_canonical = _match_known_var(core[0], vars_list)
            if v_canonical is not None:
                op_sign = -1.0 if m_off.group("op") == "-" else 1.0
                return ScalarBinding(
                    MODE_VARIABLE,
                    _to_float(m_off.group("offset")),
                    v_canonical,
                    op_sign * core[1],
                )

    # 3. Dang: (var * factor) +/- offset
    m_tail = _TERM_THEN_OFFSET_RE.match(s)
    if m_tail:
        core = _parse_var_factor_core(m_tail.group("term"))
        if core is not None:
            v_canonical = _match_known_var(core[0], vars_list)
            if v_canonical is not None:
                off = _to_float(m_tail.group("offset"))
                if m_tail.group("op") == "-":
                    off = -off
                return ScalarBinding(MODE_VARIABLE, off, v_canonical, core[1])

    return None


def parse_axis_binding(
    term: str,
    known_objects: Iterable[str],
    known_vars: Iterable[str] = (),
) -> Optional[AxisBinding]:
    """Phan tich chuoi xterm/yterm thanh Fixed / Object / Variable binding."""
    s = (term or "").strip()
    if not s:
        return None

    # 1. Thu dang Fixed hoac Object anchor (location_term cu)
    axis_t = parse_axis_term(s, known_objects)
    if axis_t is not None:
        if axis_t.is_absolute:
            return AxisBinding(mode=MODE_FIXED, offset=axis_t.offset)
        return AxisBinding(
            mode=MODE_OBJECT,
            offset=axis_t.offset,
            object_name=axis_t.object_name,
            prop=axis_t.prop,
        )

    # 2. Thu dang bien Model tuyen tinh (var * factor + offset)
    sb = parse_scalar_binding(s, known_vars)
    if sb is not None and not sb.is_fixed:
        return AxisBinding(
            mode=MODE_VARIABLE,
            offset=sb.offset,
            var_name=sb.var_name,
            factor=sb.factor,
        )
    return None


def parse_relative_point_terms(
    dx_term: str,
    dy_term: str,
    known_vars: Iterable[str],
) -> Optional[RelativePointBinding]:
    """Doc nguoc cap (dx_term, dy_term) thanh RelativePointBinding (Polar hoac Cartesian)."""
    sx = (dx_term or "").strip()
    sy = (dy_term or "").strip()
    if not sx or not sy:
        return None

    # Kiem tra dang Cuc truoc: r * cos(phi), r * sin(phi)
    mc = _POLAR_COS_RE.match(sx)
    ms = _POLAR_SIN_RE.match(sy)
    if mc and ms:
        r_x = mc.group("r").strip().strip("()")
        r_y = ms.group("r").strip().strip("()")
        phi_x = mc.group("phi").strip()
        phi_y = ms.group("phi").strip()
        if r_x == r_y and phi_x == phi_y:
            sb_r = parse_scalar_binding(r_x, known_vars)
            sb_phi = parse_scalar_binding(phi_x, known_vars)
            if sb_r is not None and sb_phi is not None:
                return RelativePointBinding(MODE_REL_POLAR, sb_r, sb_phi)

    # Dang De-cac: dx, dy doc lap
    sb_x = parse_scalar_binding(sx, known_vars)
    sb_y = parse_scalar_binding(sy, known_vars)
    if sb_x is not None and sb_y is not None:
        return RelativePointBinding(MODE_REL_CARTESIAN, sb_x, sb_y)
    return None

