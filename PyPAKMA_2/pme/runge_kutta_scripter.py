"""
Ánh xạ 1:1 từ RungeKuttaScripter.java.
Sinh mã giải thuật Runge-Kutta bậc 4 (RK4) kinh điển với 4 giai đoạn đánh giá đạo hàm
đạt cấp chính xác O(dt^4).
"""
from pme.model_scripter import ModelScripter


class RungeKuttaScripter(ModelScripter):
    """Lớp cơ sở cho các bộ sinh mã giải thuật Runge-Kutta."""
    pass


class RungeKuttaLNScripter(RungeKuttaScripter):
    """
    Bộ sinh mã Runge-Kutta bậc 4 với xấp xỉ tuyến tính (LN).
    (Ánh xạ 1:1 từ RungeKuttaLNScripter trong RungeKuttaScripter.java).
    """
    def generate_header(self):
        self.print_header("JPAKMA Core-Program for Runge-Kutta-algorithm")
        self.print_init()

    def generate_body(self):
        var_t = self.params.integrator
        rk_s = self.params.RK_SUFFIX

        # 1. Khởi tạo chu kỳ bước
        self.print_reset_trigger(False)
        self.print_check_trigger(False)
        self.print_adopt_cumulate(False)
        self.print_calc_block(True)
        self.print_output()
        self.print_steer()

        if not self.topology:
            return

        # 2. Giai đoạn 1 (k1): Lưu y0 và dy_rk1
        for wm in self.topology.list_of_cumulates.models:
            self.add_line(self.script.assign_line(f"{wm.display_name}__{rk_s}1", wm.display_name))
            self.add_line(self.script.assign_line(f"d{wm.display_name}__{rk_s}1", f"d{wm.display_name}"))

        # Tiến t thêm 0.5*dt và tạm tính y = y0 + 0.5*k1
        self.add_line(self.script.assign_line(var_t, f"{var_t} + 0.5 * d{var_t}"))
        for wm in self.topology.list_of_cumulates.models:
            self.add_line(self.script.assign_line(
                wm.display_name,
                f"{wm.display_name}__{rk_s}1 + 0.5 * d{wm.display_name}"
            ))

        # 3. Giai đoạn 2 (k2): Đánh giá đạo hàm tại điểm giữa
        self.print_calc_block(False)
        for wm in self.topology.list_of_cumulates.models:
            self.add_line(self.script.assign_line(f"d{wm.display_name}__{rk_s}2", f"d{wm.display_name}"))
            self.add_line(self.script.assign_line(
                wm.display_name,
                f"{wm.display_name}__{rk_s}1 + 0.5 * d{wm.display_name}"
            ))

        # 4. Giai đoạn 3 (k3): Đánh giá đạo hàm tại điểm giữa thứ hai
        self.print_calc_block(False)
        for wm in self.topology.list_of_cumulates.models:
            self.add_line(self.script.assign_line(f"d{wm.display_name}__{rk_s}3", f"d{wm.display_name}"))

        # Tiến t thêm 0.5*dt (đủ 1 bước dt) và tạm tính y = y0 + k3
        self.add_line(self.script.assign_line(var_t, f"{var_t} + 0.5 * d{var_t}"))
        for wm in self.topology.list_of_cumulates.models:
            self.add_line(self.script.assign_line(
                wm.display_name,
                f"{wm.display_name}__{rk_s}1 + d{wm.display_name}"
            ))

        # 5. Giai đoạn 4 (k4): Đánh giá đạo hàm tại điểm cuối
        self.print_calc_block(False)

        # 6. Tổng hợp Runge-Kutta 4: y = y0 + (k1 + 2*k2 + 2*k3 + k4) / 6
        for wm in self.topology.list_of_cumulates.models:
            name = wm.display_name
            self.add_line(self.script.assign_line(
                name,
                f"{name}__{rk_s}1 + (d{name}__{rk_s}1 + 2 * d{name}__{rk_s}2 + 2 * d{name}__{rk_s}3 + d{name}) / 6"
            ))


class RungeKuttaQNScripter(RungeKuttaLNScripter):
    """Runge-Kutta với xấp xỉ bậc 2 QN (Ánh xạ từ RungeKuttaQNScripter)."""
    def generate_header(self):
        self.print_header("JPAKMA Core-Program for Runge-Kutta-algorithm (QN)")
        self.print_init()
