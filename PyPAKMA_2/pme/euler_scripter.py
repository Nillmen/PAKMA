"""
Ánh xạ 1:1 từ EulerScripter.java.
Chứa các bộ sinh mã giải số vi phân theo phương pháp Euler (Euler Algorithm)
gồm cả xấp xỉ tuyến tính (LN) và xấp xỉ bậc 2 (QN), Euler cải tiến (Enhanced / Heun).
"""
from pme.model_scripter import ModelScripter


class EulerScripter(ModelScripter):
    """Lớp cơ sở cho các bộ sinh mã giải thuật Euler."""
    def print_integration_block_euler(self):
        self.print_time_inc_euler()
        self.print_cumulate_euler()


class EulerLNScripter(EulerScripter):
    """
    Sinh mã chương trình vi phân giải thuật Euler với xấp xỉ tuyến tính (LN).
    (Ánh xạ 1:1 từ EulerLNScripter trong EulerScripter.java).
    """
    def generate_header(self):
        self.print_header("JPAKMA Core-Program for Euler-algorithm")
        self.print_init()

    def generate_body(self):
        self.print_reset_trigger(False)
        self.print_check_trigger(False)
        self.print_adopt_cumulate(False)
        self.print_buffer_variation(self.params.E_SUFFIX)
        self.print_calc_block(True)
        self.print_output()
        self.print_steer()
        self.print_integration_block_euler()


class EulerEnhancedLNScripter(EulerLNScripter):
    """
    Sinh mã chương trình vi phân giải thuật Euler cải tiến (Heun's method - Predictor-Corrector).
    (Ánh xạ 1:1 từ EulerEnhancedLNScripter trong EulerScripter.java).
    """
    def generate_header(self):
        self.print_header("JPAKMA Core-Program for enhanced Euler-algorithm")
        self.print_init()

    def generate_body(self):
        self.print_reset_trigger(False)
        self.print_check_trigger(False)
        self.print_adopt_cumulate(False)
        self.print_calc_block(True)
        self.print_output()
        self.print_steer()

        # 1. Lưu giá trị tích lũy hiện tại (Buffer Cumulate)
        if self.topology:
            for wm in self.topology.list_of_cumulates.models:
                self.add_line(self.script.assign_line(f"{wm.display_name}__{self.params.EE_SUFFIX}", wm.display_name))
                self.add_line(self.script.assign_line(f"d{wm.display_name}__{self.params.EE_SUFFIX}", f"d{wm.display_name}"))

        # 2. Bước dự báo (Predictor step)
        self.print_integration_block_euler()

        # 3. Đánh giá lại đạo hàm tại điểm dự báo
        self.print_calc_block(False)

        # 4. Bước hiệu chỉnh (Corrector step): y = y_old + 0.5 * (dy_old + dy)
        if self.topology:
            for wm in self.topology.list_of_cumulates.models:
                self.add_line(self.script.assign_line(
                    wm.display_name,
                    f"{wm.display_name}__{self.params.EE_SUFFIX} + 0.5 * (d{wm.display_name}__{self.params.EE_SUFFIX} + d{wm.display_name})"
                ))


class EulerQNScripter(EulerLNScripter):
    """Euler với xấp xỉ bậc 2 QN (Ánh xạ từ EulerQNScripter)."""
    def generate_header(self):
        self.print_header("JPAKMA Core-Program for Euler-algorithm (QN)")
        self.print_init()


class EulerEnhancedQNScripter(EulerEnhancedLNScripter):
    """Euler cải tiến với xấp xỉ bậc 2 QN (Ánh xạ từ EulerEnhancedQNScripter)."""
    def generate_header(self):
        self.print_header("JPAKMA Core-Program for enhanced Euler-algorithm (QN)")
        self.print_init()


class EulerPseudoLNScripter(EulerLNScripter):
    """Euler giả xấp xỉ tuyến tính (Ánh xạ từ EulerPseudoLNScripter)."""
    def generate_header(self):
        self.print_header("JPAKMA Core-Program for pseudo Euler-algorithm (LN)")
        self.print_init()


class EulerPseudoQNScripter(EulerQNScripter):
    """Euler giả xấp xỉ bậc 2 (Ánh xạ từ EulerPseudoQNScripter)."""
    def generate_header(self):
        self.print_header("JPAKMA Core-Program for pseudo Euler-algorithm (QN)")
        self.print_init()
