"""
Ánh xạ từ luồng thực thi nền trong RunScriptAction.java & PASCLInterpreter.
Quản lý vòng lặp vi phân số học độc lập trên QThread, chống giật lag giao diện,
tích hợp bộ điều tốc FPS và phát tín hiệu an toàn luồng (Thread-safe signals).
"""
import time
from PyQt6.QtCore import QThread, pyqtSignal
from pme.solvers.base_solver import BaseSolver


class PMEThread(QThread):
    """
    Luồng tính toán vi phân nền độc lập (Ánh xạ từ PMEThread).
    """
    simulation_started = pyqtSignal()
    step_computed = pyqtSignal(float, dict)   # (t, state_dict)
    simulation_paused = pyqtSignal(bool)       # True: paused, False: resumed
    simulation_stopped = pyqtSignal()
    simulation_finished = pyqtSignal()

    def __init__(self, solver: BaseSolver, parent=None, target_fps: float = 60.0):
        super().__init__(parent)
        self.solver: BaseSolver = solver
        self.running: bool = False
        self.paused: bool = False
        self.single_step: bool = False
        self.target_fps: float = target_fps

    def set_solver(self, solver: BaseSolver):
        self.solver = solver

    def run(self):
        """Vòng lặp tính toán phương trình vi phân trên luồng nền."""
        self.running = True
        self.simulation_started.emit()

        # Phát gói trạng thái ban đầu tại t = t0
        self.step_computed.emit(self.solver.time, dict(self.solver.state))

        target_frame_time = 1.0 / max(1.0, self.target_fps)

        while self.running:
            # 1. Xử lý trạng thái tạm dừng
            if self.paused and not self.single_step:
                self.msleep(15)
                continue

            frame_start = time.perf_counter()

            # 2. Thực hiện 1 bước giải số
            try:
                t, state = self.solver.step()
                self.step_computed.emit(t, state)
            except Exception as e:
                print(f"[PMEThread] Error during numerical step: {e}")
                break

            # 3. Nếu đang ở chế độ bước đơn (F11), tự động dừng lại ở trạng thái Pause
            if self.single_step:
                self.single_step = False
                self.paused = True
                self.simulation_paused.emit(True)
                continue

            # 4. Kiểm tra điều kiện ngắt hoặc chạm mốc t_end
            if self.solver.is_finished():
                self.simulation_finished.emit()
                break

            # 5. Điều tốc nhịp xung hoạt họa (Timer Throttling)
            speed_up = max(0.01, self.solver.params.speed_up)
            # Thời gian mô phỏng dt tương ứng với thời gian thực dt / speed_up
            desired_real_dt = self.solver.dt / speed_up
            elapsed = time.perf_counter() - frame_start
            sleep_time = max(0.0, min(desired_real_dt, target_frame_time) - elapsed)

            if sleep_time > 0.001:
                self.msleep(int(sleep_time * 1000))

        self.running = False
        self.simulation_stopped.emit()

    def pause_simulation(self, paused: bool):
        """Tạm dừng hoặc tiếp tục chạy mô phỏng."""
        self.paused = paused
        self.simulation_paused.emit(paused)

    def trigger_single_step(self):
        """Yêu cầu thực hiện đúng 1 bước vi phân dt duy nhất."""
        self.single_step = True

    def stop_simulation(self):
        """Dừng luồng tính toán an toàn."""
        self.running = False
        self.paused = False
        self.single_step = False
        self.wait(500)
