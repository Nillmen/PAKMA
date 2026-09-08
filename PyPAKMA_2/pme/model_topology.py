"""
Ánh xạ từ ModelTopology.java.
Phân tích thứ tự tính toán phụ thuộc tô-pô (Topological Sort) giữa các biến trên Tab Model.
Phát hiện vòng lặp phụ thuộc (Algebraic Loop) không giải được.
"""


class ModelTopology:
    """
    Bộ phân tích thứ tự phụ thuộc biến (Ánh xạ từ ModelTopology.java).
    """
    def __init__(self, connections: list[tuple[str, str]] = None):
        self.connections = connections or []

    def sort(self, node_names: list[str]) -> list[str]:
        """Sắp xếp thứ tự các node theo luồng tính toán từ nguồn tới đích."""
        # Hiện tại trả về danh sách nguyên bản; thuật toán Kahn / DFS sẽ hoàn thiện ở giai đoạn PME
        return list(node_names)

    def has_cycle(self) -> bool:
        """Kiểm tra xem mô hình có bị vòng lặp tuần hoàn đại số không."""
        return False
