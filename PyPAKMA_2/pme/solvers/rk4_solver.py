"""
Bộ giải số vi phân theo phương pháp Runge-Kutta bậc 4 (RK4 - 4th-order Runge-Kutta).
Thuật toán 4 giai đoạn đạt độ chính xác cao O(dt^4), ổn định tuyệt vời cho các bài toán
dao động điều hòa, quỹ đạo hành tinh và cơ học phi tuyến.
"""
from pme.solvers.base_solver import BaseSolver


class RungeKutta4Solver(BaseSolver):
    """
    Bộ giải số Runge-Kutta bậc 4 kinh điển (Classic 4th-order Runge-Kutta Method).
    """
    def step(self) -> tuple[float, dict[str, float]]:
        """
        Thực hiện một bước tích phân RK4 hoàn chỉnh:
        k1 = f(t, y)
        k2 = f(t + dt/2, y + dt/2 * k1)
        k3 = f(t + dt/2, y + dt/2 * k2)
        k4 = f(t + dt, y + dt * k3)
        y_{n+1} = y_n + (dt / 6) * (k1 + 2*k2 + 2*k3 + k4)
        """
        var_t = self.params.integrator
        t0 = self.time
        dt = self.dt

        # 0. Doc mau do luong moi cho buoc nay vao self.state (tien provider 1 mau)
        #    TRUOC khi tao y0_state de k1..k4 giu dung zero-order hold va self.state
        #    cuoi buoc cung mang gia tri measure moi nhat.
        self.eval_measures(self.state, advance=True)

        y0_state = dict(self.state)
        cum_models = self.topology.list_of_cumulates.models

        # --- Giai doan 1 (k1) ---
        self.eval_functions_and_variations(y0_state)
        k1 = self.eval_cumulate_derivatives(y0_state)

        # --- Giai đoạn 2 (k2) ---
        state_2 = dict(y0_state)
        state_2[var_t] = t0 + 0.5 * dt
        for wm in cum_models:
            k1_val = k1.get(wm.display_name, k1.get(wm.name, 0.0))
            cur_val = y0_state.get(wm.display_name, y0_state.get(wm.name, 0.0))
            mid_val = cur_val + 0.5 * k1_val
            state_2[wm.display_name] = mid_val
            state_2[wm.name] = mid_val
        self.eval_functions_and_variations(state_2)
        k2 = self.eval_cumulate_derivatives(state_2)

        # --- Giai đoạn 3 (k3) ---
        state_3 = dict(y0_state)
        state_3[var_t] = t0 + 0.5 * dt
        for wm in cum_models:
            k2_val = k2.get(wm.display_name, k2.get(wm.name, 0.0))
            cur_val = y0_state.get(wm.display_name, y0_state.get(wm.name, 0.0))
            mid_val = cur_val + 0.5 * k2_val
            state_3[wm.display_name] = mid_val
            state_3[wm.name] = mid_val
        self.eval_functions_and_variations(state_3)
        k3 = self.eval_cumulate_derivatives(state_3)

        # --- Giai đoạn 4 (k4) ---
        state_4 = dict(y0_state)
        state_4[var_t] = t0 + dt
        for wm in cum_models:
            k3_val = k3.get(wm.display_name, k3.get(wm.name, 0.0))
            cur_val = y0_state.get(wm.display_name, y0_state.get(wm.name, 0.0))
            end_val = cur_val + k3_val
            state_4[wm.display_name] = end_val
            state_4[wm.name] = end_val
        self.eval_functions_and_variations(state_4)
        k4 = self.eval_cumulate_derivatives(state_4)

        # --- Tổng hợp Runge-Kutta 4 ---
        # Ánh xạ từ RungeKuttaScripter.java: y = y0 + (k1 + 2*k2 + 2*k3 + k4)/6
        for wm in cum_models:
            d1 = k1.get(wm.display_name, k1.get(wm.name, 0.0))
            d2 = k2.get(wm.display_name, k2.get(wm.name, 0.0))
            d3 = k3.get(wm.display_name, k3.get(wm.name, 0.0))
            d4 = k4.get(wm.display_name, k4.get(wm.name, 0.0))
            dy = (d1 + 2.0 * d2 + 2.0 * d3 + d4) / 6.0
            cur_val = y0_state.get(wm.display_name, y0_state.get(wm.name, 0.0))
            new_val = cur_val + dy
            self.state[wm.display_name] = new_val
            self.state[wm.name] = new_val

        # Tăng thời gian t
        self.time = t0 + dt
        self.state[var_t] = self.time

        # Đánh giá lại Functions và Variations ở trạng thái cuối
        self.eval_functions_and_variations(self.state)

        # Đánh giá Trigger và Adopt
        self.eval_triggers_and_adopts(self.state)

        self.step_count += 1
        return self.time, dict(self.state)
