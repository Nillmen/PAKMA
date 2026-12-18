"""
Ánh xạ 1:1 từ ModelScripter.java.
Khung sinh mã kịch bản lõi (Core-Program Generator) của JPAKMA.
Điều phối cấu trúc khởi tạo, vòng lặp vi phân chính, các khối tính toán và xuất dữ liệu hoạt họa.
"""
from typing import Optional
from model.document import Document
from model.widget_model import WidgetModel
from pme.script_writer import ScriptWriter
from pme.model_parameters import ModelParameters
from pme.model_topology import ModelTopology
from pme.measle_scripter import MeasleScripter
from util.constants import ATTR_FORMULA, ATTR_START, ATTR_CONDITION, ATTR_TRIGGER_CONDITION, ATTR_RELAIS


class ModelScripter:
    """
    Lớp cơ sở trừu tượng sinh mã kịch bản mô hình hóa (Ánh xạ từ ModelScripter.java).
    """
    def __init__(self, script: Optional[ScriptWriter] = None, settings: Optional[WidgetModel] = None,
                 params: Optional[ModelParameters] = None, topology: Optional[ModelTopology] = None,
                 doc: Optional[Document] = None):
        self.script: ScriptWriter = script or ScriptWriter()
        self.settings: Optional[WidgetModel] = settings
        self.params: ModelParameters = params or ModelParameters(settings)
        self.topology: Optional[ModelTopology] = topology
        self.doc: Optional[Document] = doc
        # Bộ sinh mã thiết bị đo (Ánh xạ MeasleScripter measle trong ModelScripter.java dòng 23)
        self.measle: Optional[MeasleScripter] = None

    def set_document(self, doc: Document):
        self.doc = doc

    def set_script_writer(self, script: ScriptWriter):
        self.script = script

    def set_settings(self, settings: WidgetModel):
        self.settings = settings
        if self.params is None:
            self.params = ModelParameters(settings)

    def set_model_parameters(self, params: ModelParameters):
        self.params = params

    def set_model_topology(self, topology: ModelTopology):
        self.topology = topology

    def generate_script(self) -> str:
        """Sinh toàn bộ kịch bản mô phỏng PASCL chuẩn (Ánh xạ generateScript của Java)."""
        # Quét Measure trước khi phát mã, như MeasleScripter(doc, params) ở Java
        self.measle = MeasleScripter(self.params, self.topology)
        self.generate_header()
        self.print_while()
        self.generate_body()
        self.print_end_while()
        self.generate_footer()
        return self.script.to_string()

    def generate_header(self):
        """Khởi tạo phần đầu kịch bản (Override ở các lớp con)."""
        pass

    def generate_body(self):
        """Khởi tạo thân vòng lặp vi phân (Override ở các lớp con)."""
        pass

    def generate_footer(self):
        """Khởi tạo phần kết thúc (Override ở các lớp con)."""
        pass

    def setup_measle(self):
        """Bơm lệnh mở thiết bị + đăng ký kênh vào kịch bản (Ánh xạ setupMeasle)."""
        if self.measle is not None:
            self.measle.print_setup(self.script)

    def update_measle(self):
        """Bơm lệnh đọc mẫu đo mỗi nhịp vòng lặp (Ánh xạ updateMeasle)."""
        if self.measle is not None:
            self.measle.print_update(self.script)

    def tidyup_measle(self):
        """Bơm lệnh dừng + đóng thiết bị khi dọn dẹp (Ánh xạ tidyupMeasle)."""
        if self.measle is not None:
            self.measle.print_tidyup(self.script)

    def add_line(self, s: str):
        self.script.add_line(s)

    def print_header(self, comment: str):
        """In khung chú thích tiêu đề dạng #######."""
        line_len = len(comment) + 4
        bar = "#" * line_len
        self.add_line(bar)
        self.add_line(f"# {comment} #")
        self.add_line(bar)
        self.add_line("")

    def print_include_libraries(self):
        """Nạp thư viện chuẩn jpakma.inc."""
        self.add_line(self.script.include_library("lib/jpakma.inc"))
        self.add_line("")

    def print_global_events(self):
        """Gắn sự kiện thoát toàn cục."""
        self.add_line(self.script.on_event("exit", f"{self.params.TIDYUP_SUB}()"))
        self.add_line("")

    def print_init(self):
        """Khởi tạo môi trường mô phỏng."""
        self.print_include_libraries()
        self.print_global_events()
        self.print_start_values()

    def phi(self, expr: Optional[str], z: int) -> str:
        """Hàm biến đổi thời gian trễ phi(s, z) dùng cho phép xấp xỉ bậc 2 QN."""
        if not expr:
            return "0"
        var_t = self.params.integrator
        dt_var = f"d{var_t}"
        # Thay thế biến thời gian t bằng (t - z*dt)
        # Sử dụng thay thế an toàn cho biến độc lập
        tokens = expr.split()
        out_tokens = []
        for tok in tokens:
            if tok == var_t:
                out_tokens.append(f"({var_t} - {z} * {dt_var})")
            else:
                out_tokens.append(tok)
        return " ".join(out_tokens)

    def print_start_values(self):
        """Khởi tạo các giá trị ban đầu: t0, tEnd, dt, hằng số, giá trị đầu của biến tích lũy."""
        if self.params.number_format:
            self.add_line(f'format( "{self.params.number_format}" );')

        var_t = self.params.integrator
        self.add_line(self.script.assign_line(f"{var_t}0", self.params.integrator_start))
        self.add_line(self.script.assign_line(f"{var_t}Ende", self.params.end_string))
        self.add_line(self.script.assign_line(var_t, f"{var_t}0"))
        self.add_line(self.script.assign_line(f"d{var_t}", self.params.integrator_step))

        # Khởi tạo giá trị Constant
        if self.topology:
            for wm in self.topology.list_of_constants.models:
                formula = wm.get(ATTR_FORMULA, "") or str(wm.get("value", "0.0"))
                self.add_line(self.script.assign_line(wm.display_name, str(formula) if formula else "0.0"))

            # Khởi tạo giá trị ban đầu cho Cumulate
            for wm in self.topology.list_of_cumulates.models:
                start_val = wm.get(ATTR_START, "") or str(wm.get("value", "0.0"))
                self.add_line(self.script.assign_line(wm.display_name, str(start_val) if start_val else "0.0"))

        if self.params.steps_option:
            self.add_line(self.script.assign_line(self.params.OUTPUT_COUNTER, "0"))

        # Thiết lập chu kỳ xung nhịp
        self.add_line(f"setTimestep( d{var_t} * {self.params.integrator_speed_up} * 1000 );")
        self.add_line(self.script.command_line(self.params.SETUP_SUB))

    def print_while(self):
        self.script.print_while()

    def print_end_while(self):
        if not getattr(self.params, "is_endless", False):
            self.add_line(self.script.if_line(self.params.break_condition_string, "break;"))
        # Đọc mẫu đo mới cho nhịp kế tiếp, đặt SAU kiểm tra break và TRƯỚC khi
        # thoát vòng (Ánh xạ ModelScripter.java dòng 1147-1150: updateMeasle).
        self.update_measle()
        self.script.outdent()
        self.add_line(self.script.end_loop_block())

    def print_reset_trigger(self, qn: bool = False):
        if not self.topology:
            return
        for wm in self.topology.list_of_triggers.models:
            if qn:
                self.add_line(self.script.assign_line(f"{wm.display_name}__{0}", "0"))
            else:
                self.add_line(self.script.assign_line(wm.display_name, "0"))

    def print_check_trigger(self, qn: bool = False):
        if not self.topology:
            return
        for wm in self.topology.list_of_triggers.models:
            cond = str(wm.get(ATTR_CONDITION, "false"))
            if qn:
                self.add_line(self.script.if_line(cond, self.script.assign_line(f"{wm.display_name}__{0}", "1")))
            else:
                self.add_line(self.script.if_line(cond, self.script.assign_line(wm.display_name, "1")))

    def print_adopt_cumulate(self, qn: bool = False):
        if not self.topology:
            return
        for idx, wm in enumerate(self.topology.list_of_adopts.models):
            wm_from = self.topology.list_of_adopts.v_from_wm[idx] if idx < len(self.topology.list_of_adopts.v_from_wm) else None
            wm_to = self.topology.list_of_adopts.v_to_wm[idx] if idx < len(self.topology.list_of_adopts.v_to_wm) else None

            if wm_from and wm_to:
                trig_cond = str(wm.get(ATTR_TRIGGER_CONDITION, "true"))
                t_from = (wm_from.widget_type or "").lower()
                t_to = (wm_to.widget_type or "").lower()

                if "cumulate" in t_from and ("function" not in t_to and "variation" not in t_to):
                    if qn:
                        n = self.topology.pm_wm_time_list.get_time_index(wm_from)
                        self.add_line(self.script.if_line(
                            trig_cond,
                            self.script.assign_line(f"{wm_to.display_name}__{n}", f"{wm_from.display_name}__{n}")
                        ))
                    else:
                        self.add_line(self.script.if_line(
                            trig_cond,
                            self.script.assign_line(wm_to.display_name, wm_from.display_name)
                        ))

    def print_calc_block(self, cond: bool = True):
        """Khối tính toán: Functions, đạo hàm Cumulate, Variations."""
        self.print_function(cond, 0)
        self.print_cumulate_variation_euler(0)
        self.print_variation(cond, 0)

        if self.topology and self.topology.max_time > 0:
            var_t = self.params.integrator
            for i in range(1, self.topology.max_time + 1):
                self.script.print_if(f"{var_t} >= {var_t}0 + {i} * d{var_t}")
                self.print_differentiate_variation(self.params.E_SUFFIX, i - 1)
                self.print_function(cond, i)
                self.print_cumulate_variation_euler(i)
                self.print_variation(cond, i)
                self.script.print_end_if()

    def print_function(self, cond: bool, n: int):
        if not self.topology:
            return
        for wm in self.topology.list_of_functions.models:
            if self.topology.pm_wm_time_list.get_time_index(wm) == n:
                formula = str(wm.get(ATTR_FORMULA, "0.0") or wm.expression or "0.0")
                self.add_line(self.script.assign_line(wm.display_name, formula))

    def print_cumulate_variation_euler(self, n: int):
        if not self.topology:
            return
        for wm in self.topology.list_of_cumulates.models:
            if self.topology.pm_wm_time_list.get_time_index(wm) == n:
                formula = str(wm.get(ATTR_FORMULA, "0.0") or wm.expression or "0.0")
                if formula in ("0.0", "0", "") and hasattr(self.topology, "connection_table") and self.topology.connection_table:
                    for cv in self.topology.connection_table.vectors:
                        if cv.to_cv_contains(wm):
                            formula = cv.get_wm().display_name
                            break
                self.add_line(self.script.assign_line(f"d{wm.display_name}", formula))

    def print_variation(self, cond: bool, n: int):
        if not self.topology:
            return
        for wm in self.topology.list_of_variations.models:
            if self.topology.pm_wm_time_list.get_time_index(wm) == n:
                formula = str(wm.get(ATTR_FORMULA, "0.0") or wm.expression or "0.0")
                self.add_line(self.script.assign_line(wm.display_name, formula))

    def print_differentiate_variation(self, suffix: str, n: int):
        if not self.topology:
            return
        for wm in self.topology.list_of_variations.models:
            if self.topology.pm_wm_time_list.get_time_index(wm) == n:
                self.add_line(self.script.assign_line(
                    f"d{wm.display_name}",
                    f"{wm.display_name} - {wm.display_name}__{suffix}"
                ))

    def print_time_inc_euler(self):
        var_t = self.params.integrator
        self.add_line(self.script.assign_line(var_t, f"{var_t} + d{var_t}"))

    def print_cumulate_euler(self):
        if not self.topology:
            return
        for wm in self.topology.list_of_cumulates.models:
            self.add_line(self.script.assign_line(wm.display_name, f"{wm.display_name} + d{wm.display_name}"))

    def print_output(self):
        """Xuất tín hiệu cập nhật hoạt họa qua updateAnimation()."""
        if self.params.steps_option:
            self.add_line(self.script.start_if_block(f"{self.params.OUTPUT_COUNTER} = {self.params.output_trigger}"))
            self.add_line(self.script.command_line(self.params.ANIMATION_SUB))
            self.add_line(self.script.assign_line(self.params.OUTPUT_COUNTER, "0"))
            self.add_line(f"{self.script.end_if_block()} else {self.params.OUTPUT_COUNTER} += 1;")
        else:
            self.add_line(self.script.command_line(self.params.ANIMATION_SUB))

    def print_steer(self):
        if not self.topology or self.topology.list_of_steers.size() == 0:
            return
        var_t = self.params.integrator
        self.script.print_if(f"{var_t} >= {var_t}0 + {self.topology.max_time} * d{var_t}")
        for wm in self.topology.list_of_steers.models:
            relais_cond = str(wm.get(ATTR_RELAIS, "0"))
            self.add_line(self.script.if_line(relais_cond, "relais( 1 );", "relais( 0 );"))
        self.script.print_end_if()

    def print_buffer_variation(self, suffix: str):
        if not self.topology:
            return
        for wm in self.topology.list_of_variations.models:
            self.add_line(self.script.assign_line(f"{wm.display_name}__{suffix}", wm.display_name))
