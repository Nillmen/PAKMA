"""
Bộ đệm lưu vết lịch sử mô phỏng (SimulationTraceBuffer).
Lưu toàn bộ chuỗi trạng thái (t, {var: val}) để phục vụ tái hiện chuyển động (Chế độ F10 Trace Replay).
"""
from typing import Optional


class SimulationTraceBuffer:
    """
    Bộ đệm lưu vết lịch sử mô phỏng (Trace Replay Buffer).
    Lưu toàn bộ chuỗi trạng thái (t, {var: val}) để phục vụ tái hiện chuyển động (F10).
    """
    def __init__(self):
        self.snapshots: list[tuple[float, dict[str, float]]] = []

    def clear(self):
        self.snapshots.clear()

    def append(self, t: float, state: dict[str, float]):
        self.snapshots.append((t, dict(state)))

    def size(self) -> int:
        return len(self.snapshots)

    def get_snapshot(self, index: int) -> Optional[tuple[float, dict[str, float]]]:
        if 0 <= index < len(self.snapshots):
            return self.snapshots[index]
        return None

    def find_index_by_time(self, t: float) -> int:
        """Tìm chỉ mục bước gần nhất với thời gian t."""
        if not self.snapshots:
            return 0
        best_idx = 0
        min_diff = abs(self.snapshots[0][0] - t)
        for idx, (snap_t, _) in enumerate(self.snapshots):
            diff = abs(snap_t - t)
            if diff < min_diff:
                min_diff = diff
                best_idx = idx
        return best_idx
