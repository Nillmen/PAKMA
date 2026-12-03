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
from util.coord_convention import y_scene_to_user
from util.math_util import format_number


# Ten doi tuong tham chieu duoc bang cu phap `<Ten>` cua PASCL
# (pascl_scanner chi nhan [A-Za-z_][A-Za-z0-9_]*).
_SCRIPTABLE_NAME_RE = r"^[A-Za-z_][A-Za-z0-9_]*$"


def _is_scriptable_name(name: str) -> bool:
    """Tên đối tượng có dùng được trong kịch bản PASCL hay không."""
    return bool(re.match(_SCRIPTABLE_NAME_RE, (name or "").strip()))


# Một dòng `sub <tên>` => nội dung đã là chương trình PASCL đầy đủ.
_SUB_DECLARATION_RE = re.compile(r"(^|\n)[ \t]*sub[ \t]+\w+", re.IGNORECASE)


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

    def _print_animation_subroutines(self, script: ScriptWriter, params: ModelParameters):
        """Phát sinh các thủ tục hoạt họa và cơ chế Stamping (Ánh xạ từ printOutput2 của Java)."""
        update_lines: list[str] = []
        setup_lines: list[str] = []
        tidyup_lines: list[str] = []
        stamps: list[str] = []
        onchange_subs: list[tuple[str, str]] = []   # (ten sub, than xu ly)
        raw_scripts: list[str] = []                 # script tu viet dang chuong trinh day du

        # 1. Quét các đối tượng hoạt họa trên Canvas
        anim_elements = getattr(self.doc, "animation_elements", [])
        for elem in anim_elements:
            name = elem.get("name") or elem.get("__NAME__", "")
            if not name:
                continue

            has_coordsys = bool(elem.get("coordsys") or elem.get("coordSys"))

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
                user_default_cy = default_cy if has_coordsys else y_scene_to_user(default_cy)
                sx = str(x_term) if x_term else str(round(default_cx, 2))
                sy = str(y_term) if y_term else str(round(user_default_cy, 2))
                # Che do Delta: xterm/yterm la DO DOI -> cong goc (X0, Y0) vao.
                if self._is_truthy(elem.get(ATTR_POS_RELATIVE, 0)):
                    base_x = self._to_float(elem.get(ATTR_BASE_X, 0), default_cx)
                    base_y = self._to_float(elem.get(ATTR_BASE_Y, 0), default_cy)
                    user_base_y = base_y if has_coordsys else y_scene_to_user(base_y)
                    sx = (f"({format_number(base_x)}) + ({x_term})"
                          if x_term else format_number(base_x))
                    sy = (f"({format_number(user_base_y)}) + ({y_term})"
                          if y_term else format_number(user_base_y))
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
            user_from_y = from_y if has_coordsys else y_scene_to_user(from_y)
            user_to_y = to_y if has_coordsys else y_scene_to_user(to_y)

            has_start = bool(xs_term or ys_term)
            has_end = bool(xe_term or ye_term)

            if has_start and has_end:
                sx1 = str(xs_term) if xs_term else str(round(from_x, 2))
                sy1 = str(ys_term) if ys_term else str(round(user_from_y, 2))
                sx2 = str(xe_term) if xe_term else str(round(to_x, 2))
                sy2 = str(ye_term) if ye_term else str(round(user_to_y, 2))
                update_lines.append(f"<{name}>.moveVector({sx1}, {sy1}, {sx2}, {sy2});")
            elif has_start:
                sx = str(xs_term) if xs_term else str(round(from_x, 2))
                sy = str(ys_term) if ys_term else str(round(user_from_y, 2))
                update_lines.append(f"<{name}>.moveStart({sx}, {sy});")
            elif has_end:
                sx = str(xe_term) if xe_term else str(round(to_x, 2))
                sy = str(ye_term) if ye_term else str(round(user_to_y, 2))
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
            #
            #    JPAKMA luôn kèm biến đồng hành `<Tên>Value` (gán trong setup và
            #    gán lại ở đầu handler) để kịch bản đọc được giá trị hiện tại; thiếu
            #    nó thì biến chưa khai báo trả 0 và file .pap cũ chạy sai im lặng.
            #    Câu `if <Tên>.getValue()=<Tên>Value then return;` của JPAKMA không
            #    cần ở đây: trình thông dịch chỉ gọi handler khi giá trị đã đổi
            #    (`_dispatch_model_events`).
            body = elem.get(ATTR_ONCHANGE_SCRIPT) or elem.get("onChangeScript")
            if body and str(body).strip():
                if not _is_scriptable_name(name):
                    # Tên có ký tự PASCL không tham chiếu được -> không sinh mã
                    # (Save Guard của Event builder đã chặn trường hợp này).
                    pass
                elif _is_full_program(str(body)):
                    # Người dùng đã viết cả chương trình (đăng ký onChange + sub
                    # riêng): phát nguyên văn, KHÔNG bọc lại.
                    raw_scripts.append(str(body))
                else:
                    value_var = f"{name}Value"
                    sub_name = f"onChange_{name}"
                    setup_lines.append(f"{value_var} := <{name}>.getValue();")
                    setup_lines.append(f"<{name}>.onChange( {sub_name}() );")
                    onchange_subs.append(
                        (sub_name,
                         f"{value_var} := <{name}>.getValue();\n{str(body).strip()}"))

        # 2. sub updateAnimation()
        script.print_subroutine(ANIMATION_SUB)
        script.print_begin_block()
        for line in update_lines:
            script.add_line(line)

        stamp_step = self.settings.get_int(ATTR_STAMP_STEP, 1)
        if stamps:
            if stamp_step > 1:
                script.add_line(script.if_line(f"inc( step ) mod {stamp_step} = 1", ""))
                script.print_begin_block()
            for st in stamps:
                script.add_line(st)
            if stamp_step > 1:
                script.print_end_block()

        user_update = self.settings.get_string(ATTR_UPDATE_SCRIPT, "").strip()
        if user_update:
            script.add_line(user_update)
        script.print_end_block()

        # 3. sub setupAnimation()
        script.print_subroutine(SETUP_SUB)
        script.print_begin_block()
        if stamps:
            script.add_line(script.assign_line("step", "0"))
        if self.settings.get_bool(ATTR_STAMP_CLEAR, False):
            script.add_line("clearCanvas();")
        for line in setup_lines:
            script.add_line(line)

        user_setup = self.settings.get_string(ATTR_SETUP_SCRIPT, "").strip()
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
        for line in tidyup_lines:
            script.add_line(line)

        user_tidyup = self.settings.get_string(ATTR_TIDYUP_SCRIPT, "").strip()
        if user_tidyup:
            script.add_line(user_tidyup)
        script.print_end_block()

        # 5. Khối Subroutines mở rộng
        user_subs = self.settings.get_string(ATTR_SUBS_SCRIPT, "").strip()
        if user_subs:
            script.add_line("")
            script.add_line("################ Subroutines ###############")
            script.add_line(user_subs)

        # 6. Xử lý sự kiện của từng đối tượng (Event builder / script thủ công)
        for sub_name, body in onchange_subs:
            script.print_subroutine(sub_name)
            script.print_begin_block()
            for body_line in _script_lines(body):
                script.add_line(body_line)
            script.print_end_block()

        # 7. Kịch bản tự viết dạng chương trình đầy đủ: phát nguyên văn ở cấp
        #    chương trình (tự đăng ký onChange + tự khai báo sub của nó).
        for raw in raw_scripts:
            script.add_line("")
            for raw_line in _script_lines(raw):
                script.add_line(raw_line)
