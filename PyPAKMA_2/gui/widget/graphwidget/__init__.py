"""
Package `gui.widget.graphwidget` (Ánh xạ 1:1 từ `de.uniwuerzburg.physik.pakma.gui.widget.graphwidget`).
Cung cấp các đối tượng đồ họa hiển thị đồ thị 2D thời gian thực, thang đo và đường cong.
"""
from gui.widget.graphwidget.graph_widget import GraphWidget
from gui.widget.graphwidget.graph_scale import GraphScale
from gui.widget.graphwidget.graph_curve import GraphCurve

__all__ = [
    "GraphWidget",
    "GraphScale",
    "GraphCurve",
]
