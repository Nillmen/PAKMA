"""
Ánh xạ từ luồng thực thi nền trong RunScriptAction.java & PASCLInterpreter.
Quản lý vòng lặp vi phân số học độc lập trên QThread, chống giật lag giao diện,
tích hợp bộ điều tốc FPS và phát tín hiệu an toàn luồng (Thread-safe signals).
"""
import threading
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

    def __init__(self, solver: BaseSolver, parent=None, target_fps: float = 60.0,
                 emit_initial: bool = True):
        super().__init__(parent)
        self.solver: BaseSolver = solver
        self.running: bool = False
        self.paused: bool = False
        self._step_lock = threading.Lock()
        self._pending_steps: int = 0
        self._emit_initial: bool = bool(emit_initial)
        self.target_fps: float = target_fps

    @property
    def single_step(self) -> bool:
        with self._step_lock:
            return self._pending_steps > 0

    @single_step.setter
    def single_step(self, value: bool):
        with self._step_lock:
            self._pending_steps = max(1, self._pending_steps) if value else 0

    def set_solver(self, solver: BaseSolver):
        self.solver = solver

    def run(self):
        """Vòng lặp tính toán phương trình vi phân trên luồng nền."""
        self.running = True
        self.simulation_started.emit()

        # Phát gói trạng thái ban đầu tại t = t0 (đúng 1 lần khi khởi chạy)
        if self._emit_initial:
            self.step_computed.emit(self.solver.time, dict(self.solver.state))

        target_frame_time = 1.0 / max(1.0, self.target_fps)

        while self.running:
            # 1. Xử lý trạng thái tạm dừng / hàng đợi bước đơn (F11)
            stepped_single = False
            with self._step_lock:
                if self._pending_steps > 0:
                    self._pending_steps -= 1
                    stepped_single = True
                elif self.paused:
                    should_wait = True
                else:
                    should_wait = False

            if not stepped_single and should_wait:
                self.msleep(5)
                continue

            # Nếu mô phỏng vốn đã chạm mốc kết thúc (t0 >= t_end hoặc breakCondition) -> dừng sạch
            if self.solver.is_finished():
                self.simulation_finished.emit()
                break

            frame_start = time.perf_counter()

            # 2. Thực hiện 1 bước giải số
            try:
                t, state = self.solver.step()
                self.step_computed.emit(t, state)
            except Exception as e:
                print(f"[PMEThread] Error during numerical step: {e}")
                break

            # 3. Kiểm tra điều kiện dừng TRƯỚC nhánh pause của single-step để F11 không vượt t_end
            if self.solver.is_finished():
                with self._step_lock:
                    self._pending_steps = 0
                self.simulation_finished.emit()
                break

            # 4. Nếu đang ở chế độ bước đơn (F11), dừng lại ở trạng thái Pause sau khi hoàn tất hàng đợi
            if stepped_single:
                with self._step_lock:
                    self.paused = True
                    more_queued = self._pending_steps > 0
                if not more_queued:
                    self.simulation_paused.emit(True)
                continue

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
        with self._step_lock:
            self.paused = bool(paused)
            if not self.paused:
                self._pending_steps = 0
        self.simulation_paused.emit(self.paused)

    def trigger_single_step(self):
        """Xếp thêm đúng 1 bước vi phân dt vào hàng đợi (không nuốt bước khi bấm nhanh)."""
        with self._step_lock:
            self._pending_steps += 1

    def stop_simulation(self):
        """Dừng luồng tính toán an toàn."""
        self.running = False
        with self._step_lock:
            self.paused = False
            self._pending_steps = 0
        self.wait(500)
