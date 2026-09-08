"""
Ánh xạ từ WidgetControl.java & CanvasMouseControl.java.
Chiến lược kiểm soát chuột chọn, di chuyển và kéo dãn kích thước các Widget trên Canvas.
"""
from gui.control.control_strategy import ControlStrategy


class WidgetControl(ControlStrategy):
    """
    Bộ điều khiển tương tác Widget (Ánh xạ từ WidgetControl.java).
    """
    def __init__(self, panel, widget=None):
        super().__init__(panel)
        self.widget = widget
