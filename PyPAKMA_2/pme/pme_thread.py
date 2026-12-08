"""
Ánh xạ từ luồng thực thi nền trong RunScriptAction.java & PASCLInterpreter.
Quản lý vòng lặp vi phân số học độc lập trên QThread, chống giật lag giao diện,
tích hợp bộ điều tốc FPS và phát tín hiệu an toàn luồng (Thread-safe signals).
"""
import threading
import time
from typing import Optional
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

        next_deadline: Optional[float] = None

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
                next_deadline = None
                self.msleep(5)
                continue

            # Nếu mô phỏng vốn đã chạm mốc kết thúc (t0 >= t_end hoặc breakCondition) -> dừng sạch
            if self.solver.is_finished():
                self.simulation_finished.emit()
                break

            # 2. Điều tốc theo đồng hồ thực (tích lũy deadline để tổng thời gian khớp chính xác
            #    (t_end - t0) / speed_up, không bị kẹp trần 1/60s như trước; ngủ lát <=10ms để
            #    Pause/Stop phản hồi tức thì; bỏ qua khi bước đơn F11).
            if not stepped_single:
                speed_up = max(0.01, float(self.solver.params.speed_up))
                desired_real_dt = max(0.0, float(self.solver.dt) / speed_up)
                now = time.perf_counter()
                if next_deadline is None:
                    next_deadline = now + desired_real_dt
                else:
                    next_deadline += desired_real_dt
                    if now - next_deadline > 0.25:
                        next_deadline = now

                interrupted = False
                while self.running:
                    rem = next_deadline - time.perf_counter()
                    if rem <= 0.001:
                        break
                    with self._step_lock:
                        if self.paused or self._pending_steps > 0:
                            interrupted = True
                            break
                    self.msleep(min(10, max(1, int(rem * 1000))))

                if not self.running:
                    break
                if interrupted:
                    next_deadline = None
                    continue
            else:
                next_deadline = None

            # 3. Thực hiện 1 bước giải số
            try:
                t, state = self.solver.step()
                self.step_computed.emit(t, state)
            except Exception as e:
                print(f"[PMEThread] Error during numerical step: {e}")
                break

            # 4. Kiểm tra điều kiện dừng TRƯỚC nhánh pause của single-step để F11 không vượt t_end
            if self.solver.is_finished():
                with self._step_lock:
                    self._pending_steps = 0
                self.simulation_finished.emit()
                break

            # 5. Nếu đang ở chế độ bước đơn (F11), dừng lại ở trạng thái Pause sau khi hoàn tất hàng đợi
            if stepped_single:
                with self._step_lock:
                    self.paused = True
                    more_queued = self._pending_steps > 0
                if not more_queued:
                    self.simulation_paused.emit(True)
                continue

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
