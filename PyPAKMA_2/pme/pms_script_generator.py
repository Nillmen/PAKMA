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
    ANIMATION_SUB, SETUP_SUB, TIDYUP_SUB
)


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
        scripter.generate_script()

        # Bổ sung các hàm hoạt họa: updateAnimation, setupAnimation, tidyupAnimation
        self._print_animation_subroutines(script, params)
        return script.to_string()

    def _print_animation_subroutines(self, script: ScriptWriter, params: ModelParameters):
        """Phát sinh các thủ tục hoạt họa và cơ chế Stamping (Ánh xạ từ printOutput2 của Java)."""
        update_lines: list[str] = []
        setup_lines: list[str] = []
        tidyup_lines: list[str] = []
        stamps: list[str] = []

        # 1. Quét các đối tượng hoạt họa trên Canvas
        anim_elements = getattr(self.doc, "animation_elements", [])
        for elem in anim_elements:
            name = elem.get("name") or elem.get("__NAME__", "")
            if not name:
                continue

            # Di chuyển theo x_term, y_term
            x_term = elem.get("x_term") or elem.get("x-term")
            y_term = elem.get("y_term") or elem.get("y-term")
            if x_term or y_term:
                sx = str(x_term) if x_term else f"<{name}>.getX()"
                sy = str(y_term) if y_term else f"<{name}>.getY()"
                update_lines.append(f"<{name}>.moveCenterTo({sx}, {sy});")

            # Xoay theo angle_term
            ang_term = elem.get("angle_term") or elem.get("angle-term") or elem.get("phi_term")
            if ang_term:
                update_lines.append(f"<{name}>.rotate({ang_term});")

            # Co giãn kích thước
            w_term = elem.get("width_term") or elem.get("width-term")
            h_term = elem.get("height_term") or elem.get("height-term")
            if w_term or h_term:
                sw = str(w_term) if w_term else f"<{name}>.getWidth()"
                sh = str(h_term) if h_term else f"<{name}>.getHeight()"
                update_lines.append(f"<{name}>.resize({sw}, {sh});")

            # Đóng dấu vết quỹ đạo (Stamping)
            is_stamp = elem.get(ATTR_STAMP, False)
            if isinstance(is_stamp, str):
                is_stamp = is_stamp.lower() in ("true", "1", "yes")
            if is_stamp:
                stamps.append(f"<{name}>.stamp();")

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
        script.print_end_block()

        # 4. sub tidyupAnimation()
        script.print_subroutine(TIDYUP_SUB)
        script.print_begin_block()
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
