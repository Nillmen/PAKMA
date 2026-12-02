"""
Bộ đệm lưu vết lịch sử mô phỏng (SimulationTraceBuffer).
Lưu toàn bộ chuỗi trạng thái (t, {var: val}) để phục vụ tái hiện chuyển động (Chế độ F10 Trace Replay).
"""
from typing import Optional


class SimulationTraceBuffer:
    """
    Bộ đệm lưu vết lịch sử mô phỏng (Trace Replay Buffer).
    Lưu toàn bộ chuỗi trạng thái (t, {var: val}) kèm ảnh chụp nhẹ trực quan
    và chỉ mục điểm đồ thị theo từng khung để phục vụ tái hiện chuyển động (F10).
    """
    def __init__(self):
        self.snapshots: list[tuple[float, dict[str, float]]] = []
        self.visual_frames: list[Optional[dict]] = []
        self.graph_counts: list[Optional[dict]] = []

    def clear(self):
        self.snapshots.clear()
        self.visual_frames.clear()
        self.graph_counts.clear()

    def append(self, t: float, state: dict[str, float],
               visual_frame: Optional[dict] = None,
               graph_counts: Optional[dict] = None) -> int:
        self.snapshots.append((t, dict(state)))
        self.visual_frames.append(visual_frame)
        self.graph_counts.append(graph_counts)
        return len(self.snapshots) - 1

    def update_frame_meta(self, index: int,
                          visual_frame: Optional[dict] = None,
                          graph_counts: Optional[dict] = None):
        """Bổ sung ảnh chụp trực quan / số điểm đồ thị sau khi khung `index` đã được vẽ."""
        if not (0 <= index < len(self.snapshots)):
            return
        while len(self.visual_frames) < len(self.snapshots):
            self.visual_frames.append(None)
        while len(self.graph_counts) < len(self.snapshots):
            self.graph_counts.append(None)
        if visual_frame is not None:
            self.visual_frames[index] = visual_frame
        if graph_counts is not None:
            self.graph_counts[index] = graph_counts

    def size(self) -> int:
        return len(self.snapshots)

    def get_snapshot(self, index: int) -> Optional[tuple[float, dict[str, float]]]:
        if 0 <= index < len(self.snapshots):
            return self.snapshots[index]
        return None

    def get_visual_frame(self, index: int) -> Optional[dict]:
        if 0 <= index < len(self.visual_frames):
            return self.visual_frames[index]
        return None

    def get_graph_counts(self, index: int) -> Optional[dict]:
        if 0 <= index < len(self.graph_counts):
            return self.graph_counts[index]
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
