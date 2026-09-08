"""
Ánh xạ từ DashStroke.java, EventUtil.java & LineLayout.java.
Cung cấp các hàm tiện ích đồ họa, nét bút viền đứt nét và bố cục giao diện cho tầng GUI.
"""
from PyQt6.QtGui import QPen, QColor
from PyQt6.QtCore import Qt


class GUIUtil:
    """
    Tập hợp các hàm tiện ích giao diện người dùng.
    """
    @staticmethod
    def create_dashed_pen(color: str, width: float = 1.0, dash_pattern: list[float] = None) -> QPen:
        """Tạo QPen đứt nét tùy biến (Ánh xạ từ DashStroke.java)."""
        pen = QPen(QColor(color), width, Qt.PenStyle.CustomDashLine)
        if dash_pattern:
            pen.setDashPattern(dash_pattern)
        else:
            pen.setDashPattern([4, 4])
        return pen
