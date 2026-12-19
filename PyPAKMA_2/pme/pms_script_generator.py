"""
Ánh xạ 1:1 từ PMScriptGenerator.java.
Bộ phát sinh kịch bản tổng thể của dự án JPAKMA.
Điều phối bộ sinh mã số học (Euler, RK4) với các hàm hoạt họa:
- updateAnimation() kèm cơ chế Stamping quỹ đạo
- setupAnimation() kèm xóa Canvas
- tidyupAnimation() dọn dẹp khi dừng
- subroutines bổ trợ
"""
from typing import Optional
import re
import textwrap

from model.document import Document
from model.widget_model import WidgetModel
from pme.script_writer import ScriptWriter
from pme.model_parameters import ModelParameters
from pme.model_topology import ModelTopology
from pme.euler_scripter import (
    EulerLNScripter, EulerEnhancedLNScripter, EulerQNScripter,
    EulerEnhancedQNScripter, EulerPseudoLNScripter, EulerPseudoQNScripter
)
from pme.runge_kutta_scripter import RungeKuttaLNScripter, RungeKuttaQNScripter
from util.constants import (
    ATTR_STAMP, ATTR_STAMP_STEP, ATTR_STAMP_CLEAR,
    ATTR_UPDATE_SCRIPT, ATTR_SETUP_SCRIPT, ATTR_TIDYUP_SCRIPT, ATTR_SUBS_SCRIPT,
    ATTR_POS_RELATIVE, ATTR_BASE_X, ATTR_BASE_Y, ATTR_ONCHANGE_SCRIPT,
    EVENT_RULES_HEADER, ANIMATION_SUB, SETUP_SUB, TIDYUP_SUB
)
from util.coord_convention import CoordFrame, y_scene_to_user
from util.math_util import format_number


# Ten doi tuong tham chieu duoc bang cu phap `<Ten>` cua PASCL
# (pascl_scanner chi nhan [A-Za-z_][A-Za-z0-9_]*).
_SCRIPTABLE_NAME_RE = r"^[A-Za-z_][A-Za-z0-9_]*$"


def _is_scriptable_name(name: str) -> bool:
    """Tên đối tượng có dùng được trong kịch bản PASCL hay không."""
    return bool(re.match(_SCRIPTABLE_NAME_RE, (name or "").strip()))


# Một dòng `sub <tên>` => nội dung đã là chương trình PASCL đầy đủ.
_SUB_DECLARATION_RE = re.compile(r"(^|\n)[ \t]*(?:sub|funktion|prozedur)[ \t]+\w+", re.IGNORECASE)
_SUB_NAME_DECL_RE = re.compile(
    r"(?:^|\n)[ \t]*(?:sub|funktion|prozedur)[ \t]+([A-Za-z_][A-Za-z0-9_]*)[ \t]*\(",
    re.IGNORECASE,
)


def _defined_sub_names(source: str) -> set[str]:
    """Tap hop ten thu tuc (chu thuong) da duoc khai bao trong ma nguon PASCL."""
    if not source:
        return set()
    return {m.group(1).lower() for m in _SUB_NAME_DECL_RE.finditer(source)}


_WIDGET_CALL_LINE_RE = re.compile(
    r"^<([A-Za-z_][A-Za-z0-9_]*)>\s*\.\s*([A-Za-z_][A-Za-z0-9_]*)\s*\((.*)\)\s*;?\s*$",
    re.IGNORECASE,
)
_OVERRIDABLE_WIDGET_METHODS = {
    "movecenterto", "rotate", "resize",
    "movevector", "movestart", "moveend",
    "setvalue", "settext", "cleargraph", "stamp", "onchange",
}


def _strip_pascl_line_comment(line: str) -> str:
    """Bo chu thich cuoi dong // hoac # ngoai chuoi nhay kep."""
    in_str = False
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if ch == '"':
            in_str = not in_str
        elif not in_str:
            if ch == "#" or (ch == "/" and i + 1 < n and line[i + 1] == "/"):
                return line[:i].strip()
        i += 1
    return line.strip()


def _call_signature(line: str) -> Optional[tuple]:
    """Chu ky lenh goi widget khong dieu kien (de chong lap khi nguoi dung keo ve sua)."""
    clean = _strip_pascl_line_comment(line)
    m = _WIDGET_CALL_LINE_RE.match(clean)
    if not m:
        return None
    w_name = m.group(1).lower()
    method = m.group(2).lower()
    args = m.group(3)
    if method == "addgraphpoint":
        first_arg = args.split(",", 1)[0].strip()
        if first_arg:
            return ("addgraphpoint", w_name, first_arg)
        return None
    if method in _OVERRIDABLE_WIDGET_METHODS:
        return (method, w_name)
    return None


def _dedup_auto_lines(auto_lines: list[str], user_text: str) -> list[str]:
    """Bo qua cac dong tu sinh da co y het hoac da duoc ghi de truc tiep o cap ngoai
    cung trong khoi Extensions nguoi dung keo ve sua (van giu dong tu sinh neu nguoi
    dung chi goi trong nhanh dieu kien if/while/for)."""
    if not user_text or not auto_lines:
        return list(auto_lines)
    exact_lines: set[str] = set()
    unconditional_sigs: set[tuple] = set()
    depth = 0
    for raw in user_text.splitlines():
        clean = _strip_pascl_line_comment(raw)
        if not clean:
            continue
        exact_lines.add(clean)
        low_no_str = re.sub(r'"[^"]*"', '""', clean.lower())
        # Giam depth truoc neu dong bat dau bang end/ende
        if re.match(r"^(?:end|ende)\b", low_no_str):
            depth = max(0, depth - 1)
        if depth == 0:
            sig = _call_signature(clean)
            if sig is not None:
                unconditional_sigs.add(sig)
        # Cap nhat do sau khoi begin/case .. end (bo qua chuoi nhay kep)
        opens = len(re.findall(r"\b(?:begin|anfang|case|fall)\b", low_no_str))
        closes = len(re.findall(r"\b(?:end|ende)\b", low_no_str))
        if re.match(r"^(?:end|ende)\b", low_no_str):
            closes = max(0, closes - 1)
        depth = max(0, depth + opens - closes)

    result: list[str] = []
    for ln in auto_lines:
        clean_auto = _strip_pascl_line_comment(ln)
        if clean_auto in exact_lines:
            continue
        sig = _call_signature(clean_auto)
        if sig is not None and sig in unconditional_sigs:
            continue
        result.append(ln)
    return result


def _line_col_to_offset(line_starts: list[int], line: int, col: int) -> int:
    idx = max(0, min(line - 1, len(line_starts) - 1))
    return line_starts[idx] + max(0, col - 1)


def extract_extension_sections_from_source(source: str) -> dict[str, str]:
    """Tach than setupAnimation/updateAnimation/tidyupAnimation va cac Subroutines
    tu ma nguon PASCL day du bang chinh PASCLScanner (xu ly dung begin/case/end long nhau)."""
    out = {"setup": "", "update": "", "tidyup": "", "subs": ""}
    if not source or not source.strip():
        return out

    from pme.script.pascl_scanner import PASCLScanner
    from pme.script.token import TokenType

    tokens = PASCLScanner(source).tokenize()
    line_starts = [0]
    for i, ch in enumerate(source):
        if ch == "\n":
            line_starts.append(i + 1)

    special_map = {
        SETUP_SUB.lower(): "setup",
        ANIMATION_SUB.lower(): "update",
        TIDYUP_SUB.lower(): "tidyup",
    }
    subs_blocks: list[str] = []

    i = 0
    n = len(tokens)
    while i < n:
        tok = tokens[i]
        if tok.type == TokenType.SUB and i + 1 < n and tokens[i + 1].type == TokenType.IDENTIFIER:
            sub_tok = tok
            sub_name = str(tokens[i + 1].value or "")
            j = i + 2
            # Tim tu khoa BEGIN mo than thu tuc (bo qua danh sach tham so (...))
            while j < n and tokens[j].type != TokenType.BEGIN:
                if tokens[j].type == TokenType.SUB:
                    break
                j += 1
            if j >= n or tokens[j].type != TokenType.BEGIN:
                i += 1
                continue
            begin_tok = tokens[j]
            depth = 1
            k = j + 1
            end_tok = None
            while k < n and depth > 0:
                tt = tokens[k].type
                if tt in (TokenType.BEGIN, TokenType.CASE):
                    depth += 1
                elif tt == TokenType.END:
                    depth -= 1
                    if depth == 0:
                        end_tok = tokens[k]
                        break
                k += 1
            if end_tok is None:
                i = j + 1
                continue

            key = special_map.get(sub_name.lower())
            if key is not None:
                body_start = _line_col_to_offset(line_starts, begin_tok.line, begin_tok.col) + len(str(begin_tok.value or "begin"))
                body_end = _line_col_to_offset(line_starts, end_tok.line, end_tok.col)
                raw_body = source[body_start:body_end]
                clean_body = textwrap.dedent(raw_body).strip("\r\n")
                out[key] = clean_body.strip()
            else:
                block_start = _line_col_to_offset(line_starts, sub_tok.line, sub_tok.col)
                block_end = _line_col_to_offset(line_starts, end_tok.line, end_tok.col) + len(str(end_tok.value or "end"))
                if k + 1 < n and tokens[k + 1].type == TokenType.SEMICOLON and tokens[k + 1].line == end_tok.line:
                    block_end = _line_col_to_offset(line_starts, tokens[k + 1].line, tokens[k + 1].col) + 1
                subs_blocks.append(source[block_start:block_end].strip())
            i = k + 1
            continue
        i += 1

    out["subs"] = "\n\n".join(b for b in subs_blocks if b)
    return out


def _is_full_program(script_body: str) -> bool:
    """`script` đã là chương trình đầy đủ (tự khai báo sub, tự đăng ký onChange)
    chứ không chỉ là thân xử lý — trường hợp ô Advanced của Event builder cho phép.

    Phân biệt được như vậy để bộ sinh không bọc thêm lần nữa: bọc nữa sẽ thành
    `sub` lồng trong `sub` và toàn bộ kịch bản không biên dịch được.
    """
    text = script_body or ""
    return bool(_SUB_DECLARATION_RE.search(text)) or ".onChange(" in text


def _script_lines(script_body: str) -> list[str]:
    """Các dòng mã chạy được: bỏ dòng trống và siêu dữ liệu `// EVENT-RULES:`."""
    lines = []
    for line in (script_body or "").splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith(EVENT_RULES_HEADER):
            lines.append(stripped)
    return lines



class PMScriptGenerator:
    """
    Bộ tạo mã kịch bản mô phỏng PASCL hoàn chỉnh (Ánh xạ từ PMScriptGenerator.java).
    """
    SCRIPTERS = [
        EulerLNScripter,           # 0: Euler LN
        EulerEnhancedLNScripter,   # 1: Euler cải tiến LN (Heun)
        RungeKuttaLNScripter,      # 2: Runge-Kutta 4 LN
        EulerQNScripter,           # 3: Euler QN
        EulerEnhancedQNScripter,   # 4: Euler cải tiến QN
        RungeKuttaQNScripter,      # 5: Runge-Kutta 4 QN
        EulerPseudoLNScripter,     # 6: Euler giả LN
        EulerPseudoQNScripter,     # 7: Euler giả QN
    ]

    def __init__(self, doc: Document):
        self.doc = doc
        self.settings: WidgetModel = doc.settings
        # Bộ sinh mã lõi đang chạy (gắn trong generate_script) — cần để bơm
        # chuỗi lệnh thiết bị đo vào sub hoạt họa, Ánh xạ tham số `scripter`
        # trong PMScriptGenerator.java. Gọi trực tiếp _print_animation_subroutines
        # (đường test cũ) thì trường này là None -> bỏ qua bơm measle.
        self.scripter = None

    def generate_script(self) -> str:
        """Sinh toàn bộ mã nguồn kịch bản PASCL hoàn chỉnh của dự án."""
        script = ScriptWriter()
        params = ModelParameters(self.settings)
        topology = ModelTopology(self.doc)

        opt = params.core_program_option
        if 0 <= opt < len(self.SCRIPTERS):
            scripter_cls = self.SCRIPTERS[opt]
        else:
            scripter_cls = self.SCRIPTERS[0]

        scripter = scripter_cls(script=script, settings=self.settings, params=params, topology=topology, doc=self.doc)
        self.scripter = scripter
        scripter.generate_script()

        # Bổ sung các hàm hoạt họa: updateAnimation, setupAnimation, tidyupAnimation
        self._print_animation_subroutines(script, params)
        return script.to_string()

    @staticmethod
    def _is_truthy(value) -> bool:
        """Doc co kieu bool tu .pap (co the la string "true"/"1"/"yes")."""
        if isinstance(value, str):
            return value.strip().lower() in ("true", "1", "yes")
        return bool(value)

    @staticmethod
    def _to_float(value, fallback: float = 0.0) -> float:
        try:
            return float(value)
        except (TypeError, ValueError):
            return fallback

    @classmethod
    def _build_doc_coord_frames(cls, anim_elements) -> dict[str, CoordFrame]:
        """Xây bảng tên (chữ thường) -> CoordFrame cho các CoordinateWidget trong doc (thuần Python)."""
        frames: dict[str, CoordFrame] = {}
        for elem in anim_elements or ():
            if not isinstance(elem, dict):
                continue
            cname = str(elem.get("__CLASS__") or elem.get("className") or "")
            if "CoordinateWidget" not in cname:
                continue
            nm = str(elem.get("name") or elem.get("__NAME__") or "").strip().lower()
            if not nm:
                continue
            x = cls._to_float(elem.get("x", 0.0), 0.0)
            y = cls._to_float(elem.get("y", 0.0), 0.0)
            w = cls._to_float(elem.get("width", 100.0), 100.0)
            h = cls._to_float(elem.get("height", 100.0), 100.0)
            xr = cls._to_float(elem.get("xrange", 25.0), 25.0)
            yr = cls._to_float(elem.get("yrange", 25.0), 25.0)
            xd = int(cls._to_float(elem.get("xdirection", 1), 1.0))
            yd = int(cls._to_float(elem.get("ydirection", 0), 0.0))
            frames[nm] = CoordFrame.from_axes(
                x + w / 2.0, y + h / 2.0,
                max(1.0, w / 2.0 - 23.0), max(1.0, h / 2.0 - 23.0),
                xr, yr, xd, yd, label=nm,
            )
        return frames

    def _collect_animation_parts(self, params: ModelParameters) -> dict:
        """Gom toan bo lenh tu sinh (update/setup/tidyup/stamps/onChange) va Extensions cua du an."""
        update_lines: list[str] = []
        setup_lines: list[str] = []
        tidyup_lines: list[str] = []
        stamps: list[str] = []
        onchange_subs: list[tuple[str, str]] = []   # (ten sub, than xu ly)
        raw_scripts: list[str] = []                 # script tu viet dang chuong trinh day du

        # 1. Quét các đối tượng hoạt họa trên Canvas
        anim_elements = getattr(self.doc, "animation_elements", [])
        coord_frames = self._build_doc_coord_frames(anim_elements)
        for elem in anim_elements:
            name = elem.get("name") or elem.get("__NAME__", "")
            if not name:
                continue

            cs_name = str(elem.get("coordsys") or elem.get("coordSys") or "").strip()
            has_coordsys = bool(cs_name)
            cs_frame = coord_frames.get(cs_name.lower()) if has_coordsys else None
            # True nếu gắn coordsys nhưng là GraphWidget (chưa biết plot_rect tĩnh nếu không có Qt)
            cs_needs_runtime_getter = bool(has_coordsys and cs_frame is None)

            from util.constants import ATTR_POLY_FORMULA_MODE, POLY_FORMULA_VERTICES
            is_poly_vert_formula = (
                str(elem.get(ATTR_POLY_FORMULA_MODE, "") or "").strip().lower() == POLY_FORMULA_VERTICES
            )

            # 1. Di chuyển khối theo xterm, yterm (Ánh xạ TransformWidgetBase.java dòng 286-291)
            x_term = None if is_poly_vert_formula else (elem.get("xterm") or elem.get("x_term") or elem.get("x-term"))
            y_term = None if is_poly_vert_formula else (elem.get("yterm") or elem.get("y_term") or elem.get("y-term"))
            if x_term or y_term:
                from util.constants import ATTR_SELF_ANCHOR, SELF_ANCHOR_DEFAULT, SELF_ANCHOR_GRID
                anch = str(elem.get(ATTR_SELF_ANCHOR, "") or SELF_ANCHOR_DEFAULT).strip().lower()
                u, v = SELF_ANCHOR_GRID.get(anch, (0.5, 0.5))
                default_cx = 0.0
                default_cy = 0.0
                if "x" in elem and "y" in elem and anch.startswith("p") and anch[1:].isdigit():
                    p_idx = int(anch[1:]) - 1
                    pt_data = elem.get(f"p{p_idx:02d}")
                    base_x0 = float(elem.get("x", 0.0) or 0.0) + 0.5 * float(elem.get("width", 0.0) or 0.0)
                    base_y0 = float(elem.get("y", 0.0) or 0.0) + 0.5 * float(elem.get("height", 0.0) or 0.0)
                    if isinstance(pt_data, (tuple, list)) and len(pt_data) >= 2:
                        default_cx = base_x0 + float(pt_data[0])
                        default_cy = base_y0 + float(pt_data[1])
                    else:
                        default_cx, default_cy = base_x0, base_y0
                else:
                    if "x" in elem:
                        default_cx = float(elem.get("x", 0.0) or 0.0) + u * float(elem.get("width", 0.0) or 0.0)
                    if "y" in elem:
                        default_cy = float(elem.get("y", 0.0) or 0.0) + v * float(elem.get("height", 0.0) or 0.0)
                if cs_frame is not None:
                    def_ux, def_uy = cs_frame.from_scene(default_cx, default_cy)
                else:
                    def_ux, def_uy = default_cx, y_scene_to_user(default_cy)
                if cs_needs_runtime_getter:
                    sx = str(x_term) if x_term else f"<{name}>.getCenterX()"
                    sy = str(y_term) if y_term else f"<{name}>.getCenterY()"
                else:
                    sx = str(x_term) if x_term else str(round(def_ux, 2))
                    sy = str(y_term) if y_term else str(round(def_uy, 2))
                # Che do Delta: xterm/yterm la DO DOI -> cong goc (X0, Y0) da quy ve coordsys.
                if self._is_truthy(elem.get(ATTR_POS_RELATIVE, 0)):
                    base_x = self._to_float(elem.get(ATTR_BASE_X, 0), default_cx)
                    base_y = self._to_float(elem.get(ATTR_BASE_Y, 0), default_cy)
                    if cs_frame is not None:
                        bux, buy = cs_frame.from_scene(base_x, base_y)
                    else:
                        bux, buy = base_x, y_scene_to_user(base_y)
                    sx = (f"({format_number(bux)}) + ({x_term})"
                          if x_term else format_number(bux))
                    sy = (f"({format_number(buy)}) + ({y_term})"
                          if y_term else format_number(buy))
                update_lines.append(f"<{name}>.moveCenterTo({sx}, {sy});")

            # 2. Xoay theo angleterm
            ang_term = elem.get("angleterm") or elem.get("angle_term") or elem.get("angle-term") or elem.get("phi_term")
            if ang_term:
                update_lines.append(f"<{name}>.rotate({ang_term});")

            # 3. Co giãn kích thước
            w_term = None if is_poly_vert_formula else (elem.get("widthterm") or elem.get("width_term") or elem.get("width-term"))
            h_term = None if is_poly_vert_formula else (elem.get("heightterm") or elem.get("height_term") or elem.get("height-term"))
            if w_term or h_term:
                sw = str(w_term) if w_term else f"<{name}>.getWidth()"
                sh = str(h_term) if h_term else f"<{name}>.getHeight()"
                update_lines.append(f"<{name}>.resize({sw}, {sh});")

            # 4. Widget 2 điểm mút (Lò xo Spring, Mũi tên Arrow, Vector - Ánh xạ ArrowWidget.java dòng 439-460)
            xs_term = elem.get("xstartterm") or elem.get("x_start_term")
            ys_term = elem.get("ystartterm") or elem.get("y_start_term")
            xe_term = elem.get("xendterm") or elem.get("x_end_term")
            ye_term = elem.get("yendterm") or elem.get("y_end_term")

            pt_from = elem.get("from")
            pt_to = elem.get("to")
            from_x = float(pt_from[0]) if pt_from and len(pt_from) > 0 else 0.0
            from_y = float(pt_from[1]) if pt_from and len(pt_from) > 1 else 0.0
            to_x = float(pt_to[0]) if pt_to and len(pt_to) > 0 else 100.0
            to_y = float(pt_to[1]) if pt_to and len(pt_to) > 1 else 100.0
            if cs_frame is not None:
                ufx, ufy = cs_frame.from_scene(from_x, from_y)
                utx, uty = cs_frame.from_scene(to_x, to_y)
            else:
                ufx, ufy = from_x, y_scene_to_user(from_y)
                utx, uty = to_x, y_scene_to_user(to_y)

            def _def_ep(val: float, getter: str) -> str:
                return f"<{name}>.{getter}()" if cs_needs_runtime_getter else str(round(val, 2))

            has_start = bool(xs_term or ys_term)
            has_end = bool(xe_term or ye_term)

            if has_start and has_end:
                sx1 = str(xs_term) if xs_term else _def_ep(ufx, "getStartX")
                sy1 = str(ys_term) if ys_term else _def_ep(ufy, "getStartY")
                sx2 = str(xe_term) if xe_term else _def_ep(utx, "getEndX")
                sy2 = str(ye_term) if ye_term else _def_ep(uty, "getEndY")
                update_lines.append(f"<{name}>.moveVector({sx1}, {sy1}, {sx2}, {sy2});")
            elif has_start:
                sx = str(xs_term) if xs_term else _def_ep(ufx, "getStartX")
                sy = str(ys_term) if ys_term else _def_ep(ufy, "getStartY")
                update_lines.append(f"<{name}>.moveStart({sx}, {sy});")
            elif has_end:
                sx = str(xe_term) if xe_term else _def_ep(utx, "getEndX")
                sy = str(ye_term) if ye_term else _def_ep(uty, "getEndY")
                update_lines.append(f"<{name}>.moveEnd({sx}, {sy});")

            # 5. Giá trị đo cho Đồng hồ Gauges / Thanh trượt (valueterm - Ánh xạ AbstractGauge.java dòng 76-88)
            val_term = elem.get("valueterm") or elem.get("value_term")
            if val_term:
                update_lines.append(f"<{name}>.setValue({val_term});")

            # 6. Văn bản động (text-script / textterm) cho TextWidget
            txt_term = elem.get("text-script") or elem.get("textterm") or elem.get("text_term")
            if txt_term:
                update_lines.append(f"<{name}>.setText({txt_term});")

            # 7. Đồ thị thời gian thực GraphWidget (Ánh xạ GraphWidget.java dòng 405-425)
            num_curves = int(elem.get("numcurves", 0) or elem.get("num_curves", 0) or elem.get("numCurves", 0))
            if num_curves == 0 and ("curve0_termxfunc" in elem or "curve0_termyfunc" in elem or "curve0_term_y" in elem):
                num_curves = 1
            if num_curves > 0:
                setup_lines.append(f"<{name}>.clearGraph();")
                for ci in range(num_curves):
                    cx_term = elem.get(f"curve{ci}_termxfunc") or elem.get(f"curve{ci}_term_x") or elem.get(f"curve{ci}:term_x") or "t"
                    cy_term = elem.get(f"curve{ci}_termyfunc") or elem.get(f"curve{ci}_term_y") or elem.get(f"curve{ci}:term_y")
                    if cy_term:
                        update_lines.append(f"<{name}>.addGraphPoint({ci}, {cx_term}, {cy_term});")

            # Đóng dấu vết quỹ đạo (Stamping)
            is_stamp = elem.get(ATTR_STAMP, False)
            if isinstance(is_stamp, str):
                is_stamp = is_stamp.lower() in ("true", "1", "yes")
            if is_stamp:
                stamps.append(f"<{name}>.stamp();")

            # 8. Kịch bản sự kiện của đối tượng (ánh xạ InteractiveWidgetBase.java
            #    addOnChangeCode/addOnChangeHandlerCode): nội dung `script` là THÂN
            #    xử lý, bộ sinh tự bọc bằng `<Tên>.onChange( onChange_Tên() )` + sub.
            body = elem.get(ATTR_ONCHANGE_SCRIPT) or elem.get("onChangeScript")
            if body and str(body).strip():
                if not _is_scriptable_name(name):
                    pass
                elif _is_full_program(str(body)):
                    raw_scripts.append(str(body))
                else:
                    value_var = f"{name}Value"
                    sub_name = f"onChange_{name}"
                    setup_lines.append(f"{value_var} := <{name}>.getValue();")
                    setup_lines.append(f"<{name}>.onChange( {sub_name}() );")
                    onchange_subs.append(
                        (sub_name,
                         f"{value_var} := <{name}>.getValue();\n{str(body).strip()}"))

        user_setup = self.settings.get_string(ATTR_SETUP_SCRIPT, "").strip()
        user_update = self.settings.get_string(ATTR_UPDATE_SCRIPT, "").strip()
        user_tidyup = self.settings.get_string(ATTR_TIDYUP_SCRIPT, "").strip()
        user_subs = self.settings.get_string(ATTR_SUBS_SCRIPT, "").strip()

        return {
            "update_lines": update_lines,
            "setup_lines": setup_lines,
            "tidyup_lines": tidyup_lines,
            "stamps": stamps,
            "onchange_subs": onchange_subs,
            "raw_scripts": raw_scripts,
            "user_setup": user_setup,
            "user_update": user_update,
            "user_tidyup": user_tidyup,
            "user_subs": user_subs,
            "user_defined_subs": _defined_sub_names(user_subs),
        }

    def extract_extension_sections(self) -> dict[str, str]:
        """Trich xuat noi dung hien hanh cho 4 tab con Extensions (setup, update, tidyup, subs).

        Tab `subs` gom ca Subroutines san co lan cac `sub onChange_<Widget>()` tu sinh
        de nguoi dung bam `Get current code` va chinh sua truc tiep khong can copy tay.
        """
        params = ModelParameters(self.settings)
        parts = self._collect_animation_parts(params)
        user_setup = parts["user_setup"]
        user_update = parts["user_update"]
        user_tidyup = parts["user_tidyup"]
        user_subs = parts["user_subs"]
        user_defined_subs = parts["user_defined_subs"]

        # Update body
        upd_writer = ScriptWriter()
        for line in _dedup_auto_lines(parts["update_lines"], user_update):
            upd_writer.add_line(line)
        stamp_step = self.settings.get_int(ATTR_STAMP_STEP, 1)
        rem_stamps = _dedup_auto_lines(parts["stamps"], user_update)
        if rem_stamps:
            if stamp_step > 1:
                upd_writer.add_line(upd_writer.if_line(f"inc( step ) mod {stamp_step} = 1", ""))
                upd_writer.print_begin_block()
            for st in rem_stamps:
                upd_writer.add_line(st)
            if stamp_step > 1:
                upd_writer.print_end_block()
        if user_update:
            upd_writer.add_line(user_update)

        # Setup body
        setup_writer = ScriptWriter()
        setup_auto: list[str] = []
        if parts["stamps"]:
            setup_auto.append(setup_writer.assign_line("step", "0"))
        if self.settings.get_bool(ATTR_STAMP_CLEAR, False):
            setup_auto.append("clearCanvas();")
        setup_auto.extend(parts["setup_lines"])
        for line in _dedup_auto_lines(setup_auto, user_setup):
            setup_writer.add_line(line)
        if user_setup:
            setup_writer.add_line(user_setup)

        # Tidyup body
        tidy_writer = ScriptWriter()
        for line in _dedup_auto_lines(parts["tidyup_lines"], user_tidyup):
            tidy_writer.add_line(line)
        if user_tidyup:
            tidy_writer.add_line(user_tidyup)

        # Subroutines + widget onChange_<Widget>() handlers
        subs_chunks: list[str] = []
        if user_subs:
            subs_chunks.append(user_subs)
        for sub_name, body in parts["onchange_subs"]:
            if sub_name.lower() in user_defined_subs:
                continue
            sw = ScriptWriter()
            sw.print_subroutine(sub_name)
            sw.print_begin_block()
            for body_line in _script_lines(body):
                sw.add_line(body_line)
            sw.print_end_block()
            subs_chunks.append(sw.to_string().strip())
        for raw in parts["raw_scripts"]:
            raw_clean = "\n".join(_script_lines(raw)).strip()
            if not raw_clean:
                continue
            raw_subs = _defined_sub_names(raw_clean)
            if raw_clean in user_subs or (raw_subs and raw_subs.issubset(user_defined_subs)):
                continue
            subs_chunks.append(raw_clean)

        return {
            "setup": setup_writer.to_string().strip(),
            "update": upd_writer.to_string().strip(),
            "tidyup": tidy_writer.to_string().strip(),
            "subs": "\n\n".join(ch for ch in subs_chunks if ch),
        }

    def _print_animation_subroutines(self, script: ScriptWriter, params: ModelParameters):
        """Phát sinh các thủ tục hoạt họa và cơ chế Stamping (Ánh xạ từ printOutput2 của Java)."""
        parts = self._collect_animation_parts(params)
        user_update = parts["user_update"]
        user_setup = parts["user_setup"]
        user_tidyup = parts["user_tidyup"]
        user_subs = parts["user_subs"]
        user_defined_subs = parts["user_defined_subs"]

        # 2. sub updateAnimation()
        script.print_subroutine(ANIMATION_SUB)
        script.print_begin_block()
        for line in _dedup_auto_lines(parts["update_lines"], user_update):
            script.add_line(line)

        stamp_step = self.settings.get_int(ATTR_STAMP_STEP, 1)
        rem_stamps = _dedup_auto_lines(parts["stamps"], user_update)
        if rem_stamps:
            if stamp_step > 1:
                script.add_line(script.if_line(f"inc( step ) mod {stamp_step} = 1", ""))
                script.print_begin_block()
            for st in rem_stamps:
                script.add_line(st)
            if stamp_step > 1:
                script.print_end_block()

        if user_update:
            script.add_line(user_update)
        script.print_end_block()

        # 3. sub setupAnimation()
        script.print_subroutine(SETUP_SUB)
        script.print_begin_block()
        setup_auto: list[str] = []
        if parts["stamps"]:
            setup_auto.append(script.assign_line("step", "0"))
        if self.settings.get_bool(ATTR_STAMP_CLEAR, False):
            setup_auto.append("clearCanvas();")
        setup_auto.extend(parts["setup_lines"])
        for line in _dedup_auto_lines(setup_auto, user_setup):
            script.add_line(line)

        if user_setup:
            script.add_line(user_setup)
        # Nối thiết bị đo thật: mở kênh, đặt chu kỳ lấy mẫu theo bước vi phân
        # rồi đọc ngay một mẫu đầu tiên (Ánh xạ PMScriptGenerator.java:143-144
        # scripter.setupMeasle + updateMeasle, đặt sau ATTR_SETUP_SCRIPT người dùng).
        if self.scripter is not None:
            self.scripter.setup_measle()
            self.scripter.update_measle()
        script.print_end_block()

        # 4. sub tidyupAnimation()
        script.print_subroutine(TIDYUP_SUB)
        script.print_begin_block()
        # Dừng + đóng thiết bị TRƯỚC khi chạy dọn dẹp của người dùng
        # (Ánh xạ PMScriptGenerator.java:150 scripter.tidyupMeasle).
        if self.scripter is not None:
            self.scripter.tidyup_measle()
        for line in _dedup_auto_lines(parts["tidyup_lines"], user_tidyup):
            script.add_line(line)

        if user_tidyup:
            script.add_line(user_tidyup)
        script.print_end_block()

        # 5. Khối Subroutines mở rộng
        if user_subs:
            script.add_line("")
            script.add_line("################ Subroutines ###############")
            script.add_line(user_subs)

        # 6. Xử lý sự kiện của từng đối tượng (bỏ qua nếu người dùng đã định nghĩa lại trong Subroutines)
        for sub_name, body in parts["onchange_subs"]:
            if sub_name.lower() in user_defined_subs:
                continue
            script.print_subroutine(sub_name)
            script.print_begin_block()
            for body_line in _script_lines(body):
                script.add_line(body_line)
            script.print_end_block()

        # 7. Kịch bản tự viết dạng chương trình đầy đủ: phát nguyên văn ở cấp
        #    chương trình (tránh trùng lặp nếu đã được kéo vào Subroutines).
        for raw in parts["raw_scripts"]:
            raw_clean = "\n".join(_script_lines(raw)).strip()
            if not raw_clean:
                continue
            raw_subs = _defined_sub_names(raw_clean)
            if raw_clean in user_subs or (raw_subs and raw_subs.issubset(user_defined_subs)):
                continue
            script.add_line("")
            for raw_line in _script_lines(raw):
                script.add_line(raw_line)
