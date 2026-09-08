"""
Ánh xạ từ GraphWidget.java, GraphCurve.java & GraphScale.java.
Đồ thị 2D thời gian thực hiển thị dữ liệu mô phỏng vật lý và tín hiệu từ cảm biến phần cứng.
Được tối ưu hóa bằng PyQt6 / pyqtgraph.
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout
from gui.widget.widget import Widget


class GraphWidget(Widget):
    """
    Widget đồ thị 2D thời gian thực trên Canvas (Ánh xạ từ GraphWidget.java).
    """
    def __init__(self, name: str = "graph1", parent=None, width: float = 240.0, height: float = 160.0):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._init_handles()
        self.curves = []

    def add_curve(self, name: str, color: str = "#0055cc"):
        """Bổ sung một đường cong đồ thị mới."""
        self.curves.append({"name": name, "color": color, "points": []})
