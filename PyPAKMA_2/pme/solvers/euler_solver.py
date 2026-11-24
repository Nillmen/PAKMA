"""
Bộ giải số vi phân theo phương pháp Euler (Euler & Enhanced Euler / Heun).
Hỗ trợ cả tích phân Euler hiện bậc 1 và Euler cải tiến bậc 2.
"""
from pme.solvers.base_solver import BaseSolver


class EulerSolver(BaseSolver):
    """
    Bộ giải số Euler trực tiếp (Forward Euler Method & Enhanced Euler).
    """
    def __init__(self, doc, topology=None, enhanced: bool = False, provider=None,
                 gui_control_reader=None):
        self.enhanced = enhanced
        super().__init__(doc, topology, provider=provider, gui_control_reader=gui_control_reader)

    def step(self) -> tuple[float, dict[str, float]]:
        """
        Thực hiện một bước tích phân Euler:
        y_{n+1} = y_n + dt * dy/dt
        """
        var_t = self.params.integrator

        # 0. Doc mau do luong moi cho buoc nay (tien provider 1 mau). Cac
        #    sub-step (predictor/corrector) dung lai mau giu nguyen qua ban
        #    copy state -> zero-order hold dung nhip vi phan.
        self.eval_measures(self.state, advance=True)

        # 1. Danh gia trang thai tai thoi diem hien tai (Functions & Variations)
        self.eval_functions_and_variations(self.state)

        # 2. Tính toán đạo hàm của các biến tích lũy d(Cumulate)
        derivatives_1 = self.eval_cumulate_derivatives(self.state)

        if not self.enhanced:
            # --- Phương pháp Euler bậc 1 hiện (Forward Euler - JPAKMA style) ---
            # Trong JPAKMA, d(Cumulate) được tính trực tiếp từ công thức (ví dụ vx*dt),
            # do đó bước tích phân đơn giản là: y_{n+1} = y_n + d_val
            for wm in self.topology.list_of_cumulates.models:
                d_val = derivatives_1.get(wm.display_name, derivatives_1.get(wm.name, 0.0))
                cur_val = self.state.get(wm.display_name, self.state.get(wm.name, 0.0))
                new_val = cur_val + d_val
                self.state[wm.display_name] = new_val
                self.state[wm.name] = new_val
        else:
            # --- Phương pháp Euler cải tiến bậc 2 (Heun / Predictor-Corrector) ---
            # Bước dự báo (Predictor)
            pred_state = dict(self.state)
            pred_state[var_t] = self.time + self.dt
            for wm in self.topology.list_of_cumulates.models:
                d_val = derivatives_1.get(wm.display_name, derivatives_1.get(wm.name, 0.0))
                cur_val = self.state.get(wm.display_name, self.state.get(wm.name, 0.0))
                p_val = cur_val + d_val
                pred_state[wm.display_name] = p_val
                pred_state[wm.name] = p_val

            # Đánh giá lại đạo hàm tại điểm dự báo
            self.eval_functions_and_variations(pred_state)
            derivatives_2 = self.eval_cumulate_derivatives(pred_state)

            # Bước hiệu chỉnh (Corrector): y = y0 + 0.5 * (d1 + d2)
            for wm in self.topology.list_of_cumulates.models:
                d1 = derivatives_1.get(wm.display_name, derivatives_1.get(wm.name, 0.0))
                d2 = derivatives_2.get(wm.display_name, derivatives_2.get(wm.name, d1))
                cur_val = self.state.get(wm.display_name, self.state.get(wm.name, 0.0))
                new_val = cur_val + 0.5 * (d1 + d2)
                self.state[wm.display_name] = new_val
                self.state[wm.name] = new_val

        # 3. Tăng biến thời gian TRƯỚC khi đánh giá lại các hàm số, để cặp
        #    (thời gian, trạng thái) trả về luôn ĐỒNG NHẤT. Trước đây hàm được
        #    tính theo t cũ nhưng lại trả về t mới, khiến hoạt họa bị trễ đúng
        #    một bước dt (vd: x = 5*t hiện 99.95 tại t = 20). Thứ tự này khớp
        #    với vòng "tinh -> xuat -> tang t" của script JPAKMA goc.
        self.time += self.dt
        self.state[var_t] = self.time

        # 4. Đánh giá lại Functions/Variations và Trigger/Adopt tại thời điểm mới
        self.eval_functions_and_variations(self.state)
        self.eval_triggers_and_adopts(self.state)
        self.step_count += 1

        return self.time, dict(self.state)
