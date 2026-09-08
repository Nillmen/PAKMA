"""
Ánh xạ từ GraphWidget.java, GraphCurve.java & GraphScale.java.
Đồ thị 2D thời gian thực hiển thị dữ liệu mô phỏng vật lý và tín hiệu từ cảm biến phần cứng.
Được tối ưu hóa bằng PyQt6 / pyqtgraph.
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout
from gui.widget.widget import Widget
from util.constants import (
    GRAPH_PREFIX, GRAPH_DEFAULT_WIDTH, GRAPH_DEFAULT_HEIGHT, GRAPH_DEFAULT_CURVE_COLOR
)


class GraphWidget(Widget):
    """
    Widget đồ thị 2D thời gian thực trên Canvas (Ánh xạ từ GraphWidget.java).
    """
    PREFIX = GRAPH_PREFIX

    def __init__(self, name: str = f"{GRAPH_PREFIX}1", parent=None,
                 width: float = GRAPH_DEFAULT_WIDTH, height: float = GRAPH_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._init_handles()
        self.curves = []

    def add_curve(self, name: str, color: str = GRAPH_DEFAULT_CURVE_COLOR):
        """Bổ sung một đường cong đồ thị mới."""
        self.curves.append({"name": name, "color": color, "points": []})
