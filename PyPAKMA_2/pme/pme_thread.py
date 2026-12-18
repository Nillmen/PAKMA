"""
Ánh xạ từ luồng thực thi nền trong RunScriptAction.java & PASCLInterpreter.
Quản lý vòng lặp vi phân số học độc lập trên QThread, chống giật lag giao diện,
tích hợp bộ điều tốc FPS và phát tín hiệu an toàn luồng (Thread-safe signals).
"""
from collections import deque
import threading
import time
from typing import List, Optional, Tuple
from PyQt6.QtCore import QThread, pyqtSignal
from pme.solvers.base_solver import BaseSolver

# Giới hạn hàng đợi lô bước chờ GUI xử lý để tránh backlog quá lớn và ngốn RAM khi GUI chậm.
_MAX_PENDING_BATCH = 64


class PMEThread(QThread):
    """
    Luồng tính toán vi phân nền độc lập (Ánh xạ từ PMEThread).
    """
    simulation_started = pyqtSignal()
    step_computed = pyqtSignal(float, dict)   # (t, state_dict)
    steps_ready = pyqtSignal(int)             # generation (dùng khi bật batch queue)
    simulation_paused = pyqtSignal(bool)       # True: paused, False: resumed
    simulation_stopped = pyqtSignal()
    simulation_finished = pyqtSignal()

    def __init__(self, solver: BaseSolver, parent=None, target_fps: float = 60.0,
                 emit_initial: bool = True, use_batch_queue: bool = False):
        super().__init__(parent)
        self.solver: BaseSolver = solver
        self.running: bool = False
        self.paused: bool = False
        self._step_cond = threading.Condition()
        self._step_lock = self._step_cond
        self._pending_steps: int = 0
        self._emit_initial: bool = bool(emit_initial)
        self.target_fps: float = target_fps
        self._use_batch_queue: bool = bool(use_batch_queue)
        self._generation: int = 0
        self._pending_queue: deque[Tuple[float, dict]] = deque()
        self._queue_notified: bool = False

    @property
    def generation(self) -> int:
        with self._step_cond:
            return self._generation

    @property
    def single_step(self) -> bool:
        with self._step_cond:
            return self._pending_steps > 0

    @single_step.setter
    def single_step(self, value: bool):
        with self._step_cond:
            self._pending_steps = max(1, self._pending_steps) if value else 0
            if value:
                self._step_cond.notify_all()

    def set_solver(self, solver: BaseSolver):
        self.solver = solver

    def _publish_step(self, t: float, state: dict, *, stepped_single: bool = False) -> None:
        """Phát bước tính sang GUI: qua hàng đợi lô (nếu bật) hoặc signal `step_computed` trực tiếp."""
        if not self._use_batch_queue:
            self.step_computed.emit(t, state)
            return
        emit_gen: Optional[int] = None
        with self._step_cond:
            # Backpressure nhẹ khi GUI xử lý chậm hơn solver (chỉ áp dụng khi đang chạy liên tục).
            while (not stepped_single and self.running and not self.paused
                   and len(self._pending_queue) >= _MAX_PENDING_BATCH):
                self._step_cond.wait(timeout=0.01)
            if not self.running or (not stepped_single and self.paused):
                return
            self._pending_queue.append((t, state))
            if not self._queue_notified:
                self._queue_notified = True
                emit_gen = self._generation
        if emit_gen is not None:
            self.steps_ready.emit(emit_gen)

    def drain_steps(self, expected_gen: Optional[int] = None) -> List[Tuple[float, dict]]:
        """Lấy toàn bộ lô bước đang chờ (gọi trên GUI thread). Bỏ qua nếu generation đã cũ."""
        with self._step_cond:
            if expected_gen is not None and expected_gen != self._generation:
                return []
            if not self._pending_queue:
                self._queue_notified = False
                return []
            batch = list(self._pending_queue)
            self._pending_queue.clear()
            self._queue_notified = False
            self._step_cond.notify_all()
            return batch

    def clear_pending_queue(self) -> None:
        """Xoá sạch hàng đợi bước chờ và tăng generation để vô hiệu hoá signal cũ."""
        with self._step_cond:
            self._generation += 1
            self._pending_queue.clear()
            self._queue_notified = False
            self._step_cond.notify_all()

    def run(self):
        """Vòng lặp tính toán phương trình vi phân trên luồng nền."""
        self.running = True
        self.simulation_started.emit()

        # Phát gói trạng thái ban đầu tại t = t0 (đúng 1 lần khi khởi chạy)
        if self._emit_initial:
            self._publish_step(self.solver.time, dict(self.solver.state), stepped_single=True)

        next_deadline: Optional[float] = None
        initial_finish_checked = False

        while self.running:
            # 1. Xử lý trạng thái tạm dừng / hàng đợi bước đơn (F11)
            stepped_single = False
            with self._step_cond:
                if self._pending_steps > 0:
                    self._pending_steps -= 1
                    stepped_single = True
                    should_wait = False
                elif self.paused:
                    should_wait = True
                else:
                    should_wait = False
                if should_wait and self.running:
                    self._step_cond.wait(timeout=0.05)

            if not stepped_single and should_wait:
                next_deadline = None
                continue

            if not self.running:
                break

            # Kiểm tra 1 lần trước bước đầu tiên phòng trường hợp t0 >= t_end (hoặc breakCondition đã đúng);
            # các vòng sau đã được kiểm tra ngay sau solver.step() ở bước 4.
            if not initial_finish_checked:
                initial_finish_checked = True
                if self.solver.is_finished():
                    self.simulation_finished.emit()
                    break

            # 2. Điều tốc theo đồng hồ thực (tích lũy deadline để tổng thời gian khớp chính xác
            #    (t_end - t0) / speed_up; chờ trên Condition để Pause/Stop đánh thức < 1ms).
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
                    with self._step_cond:
                        if not self.running:
                            break
                        if self.paused or self._pending_steps > 0:
                            interrupted = True
                            break
                        self._step_cond.wait(timeout=min(0.01, rem))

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
                self._publish_step(t, state, stepped_single=stepped_single)
            except Exception as e:
                print(f"[PMEThread] Error during numerical step: {e}")
                break

            # 4. Kiểm tra điều kiện dừng TRƯỚC nhánh pause của single-step để F11 không vượt t_end
            if self.solver.is_finished():
                with self._step_cond:
                    self._pending_steps = 0
                self.simulation_finished.emit()
                break

            # 5. Nếu đang ở chế độ bước đơn (F11), dừng lại ở trạng thái Pause sau khi hoàn tất hàng đợi
            if stepped_single:
                with self._step_cond:
                    self.paused = True
                    more_queued = self._pending_steps > 0
                if not more_queued:
                    self.simulation_paused.emit(True)
                continue

        self.running = False
        self.simulation_stopped.emit()

    def pause_simulation(self, paused: bool):
        """Tạm dừng hoặc tiếp tục chạy mô phỏng."""
        with self._step_cond:
            self.paused = bool(paused)
            if self.paused:
                self._generation += 1
                self._pending_queue.clear()
                self._queue_notified = False
            else:
                self._pending_steps = 0
            self._step_cond.notify_all()
        self.simulation_paused.emit(self.paused)

    def trigger_single_step(self):
        """Xếp thêm đúng 1 bước vi phân dt vào hàng đợi (không nuốt bước khi bấm nhanh)."""
        with self._step_cond:
            self._pending_steps += 1
            self._step_cond.notify_all()

    def stop_simulation(self):
        """Dừng luồng tính toán an toàn."""
        with self._step_cond:
            self.running = False
            self.paused = False
            self._pending_steps = 0
            self._generation += 1
            self._pending_queue.clear()
            self._queue_notified = False
            self._step_cond.notify_all()
        self.wait(500)
