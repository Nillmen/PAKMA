"""
Bo phan loai trang thai cong thuc theo thiet ke (design-time) - 3 trang thai.

Thong nhat nguon su that cho moi o cong thuc (FormulaLineEdit) va van bang
Script (Part F). Khong phan loi bang cach ngon_don lẻ từng symbol, ma theo
CLOSURE PHU THUOC de quy:

  - DETERMINED   : cu phap DUNG VA toan bo an so resolve duoc ra so huu han
                   luc thiet ke (Constant, Function-chi-tu-Constant/Function-da-
                   tinh-duoc, neo widget tren scene, so tinh).
  - UNDETERMINED : cu phap DUNG nhung closure cham den bien chi co gia tri khi
                   chay mo phong (Cumulate/Variable/Measure/time t/dt, hoac
                   Function phu thuoc chung) -> khong tinh duoc luc thiet ke.
  - INVALID      : sai cu phap / thuoc dung chan (red block).

Duong loi: dung MotTopology(doc) xay bang ky hieu thiet ke (seed Constants +
evaluate Functions theo thu tu topo, LOAI Cumulate/Measure/Variable/t), roi thu
evaluate cong thuc. Evaluate ra so huu han => DETERMINED; khong ra so => UNDETERMINED;
loi cu phap => INVALID.
"""
import math
from typing import Optional, Tuple

from util.math_util import eval_math_term
from util.constants import ATTR_FORMULA


class FormulaState:
    """Hang so trang thai cua o cong thuc luc thiet ke."""
    DETERMINED = "determined"      # giai ra so huu han ngay bay gio
    UNDETERMINED = "undetermined"  # dung cu phap, can chay mo phong moi co gia tri
    INVALID = "invalid"            # sai cu phap / bi chan


def _to_float(val) -> Optional[float]:
    """Ep ket qua evaluate sang float huu han; tra None neu khong phai so huu han."""
    try:
        f = float(val)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def build_design_context(doc) -> dict:
    """Dung bang ky hieu co the tinh luc thiet ke (khong co bien mo phong).

    Seed moi Constant (gia tri tu ATTR_FORMULA hoac "value"), roi evaluate cac
    Function theo thu tu topo tren nen constants/function da co. Function nao
    con phu thuoc Cumulate/Variable/Measure/t (chua co trong ctx) se that bai
    va DUOC BO QUA (khong them vao ctx) -> dong day chinh la co che de quy:
    cong thuc cham den no cung khong phase ra so => UNDETERMINED.
    """
    ctx: dict = {}
    if doc is None:
        return ctx
    try:
        from pme.model_topology import ModelTopology
        topo = ModelTopology(doc)
    except Exception:
        return ctx

    # 1. Constants (gia tri cu the -> DETERMINED)
    try:
        consts = topo.list_of_constants.models
    except Exception:
        consts = []
    for wm in consts:
        raw = wm.get(ATTR_FORMULA, "") or wm.get("value", 0.0)
        val = _to_float(eval_math_term(str(raw), ctx))
        if val is None:
            continue
        ctx[wm.display_name] = val
        ctx[wm.name] = val

    # 2. Functions theo thu tu topo (chi giu lai nhung ai phase ra so tren nen
    #    constants/function da co; bo qua Function phu thuoc bien mo phong).
    try:
        funcs = topo.list_of_functions.models
    except Exception:
        funcs = []
    for wm in funcs:
        expr = wm.get(ATTR_FORMULA, "") or getattr(wm, "expression", "") or "0.0"
        val = _to_float(eval_math_term(str(expr), ctx))
        if val is None:
            continue
        ctx[wm.display_name] = val
        ctx[wm.name] = val

    return ctx


def classify_formula(
    text: str,
    doc=None,
    scene=None,
    widget=None,
    is_x: bool = True,
    expect_number: bool = True,
) -> Tuple[str, Optional[object]]:
    """Phan loai mot cong thuc luc thiet ke.

    Tra ve (state, value):
      - INVALID: cu phap sai (chan do).
      - DETERMINED: giai ra so huu han (value = so do).
      - UNDETERMINED: cu phap dung nhung khong phase ra so luc thiet ke.

    Giai quyet tham chiếu widget `<obj>.<neo>` bang `widget._eval_bound_term`
    (tai dung resolver scene-co-cua-chat cua Widget) khi co widget; nguoi dung
    khong can chon `widget` neu chi can phan loi bien/số.
    """
    from gui.input.formula_line_edit import (
        FormulaLineEdit, SEVERITY_BLOCK,
    )

    text = (text or "").strip()
    if not text:
        return FormulaState.UNDETERMINED, None

    # 1. Chang cua phap: dung lai validate_formula (scope animation de so tinh
    #    duoc coi la hop le ve cu phap).
    try:
        _ok, _msg, sev = FormulaLineEdit.validate_formula(
            text, allowed_vars=None, model_vars=None, scope="animation"
        )
    except Exception:
        sev = SEVERITY_BLOCK
    if sev == SEVERITY_BLOCK:
        return FormulaState.INVALID, None

    # 2. Thu phase gia tri tren bang ky hieu thiet ke + neo scene.
    ctx = build_design_context(doc)
    val = None
    try:
        if widget is not None and hasattr(widget, "_eval_bound_term"):
            val = widget._eval_bound_term(text, ctx, is_x=is_x)
        else:
            val = eval_math_term(text, ctx)
    except Exception:
        val = None

    if expect_number:
        num = _to_float(val)
        if num is None:
            return FormulaState.UNDETERMINED, None
        return FormulaState.DETERMINED, num

    # Van bang Script/Text: bat ky gia tri nao phase ra duoc (so/bool/chuoi,
    # khong None) deu coi la DETERMINED -> hien chinh gia tri do.
    if val is None:
        return FormulaState.UNDETERMINED, None
    return FormulaState.DETERMINED, val
