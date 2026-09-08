"""
Package `gui.control` (Ánh xạ 1:1 từ `de.uniwuerzburg.physik.pakma.gui.control`).
Bao gồm các chiến lược điều khiển chuột và xử lý tương tác trên Canvas:
- ControlStrategy: Lớp cơ sở chiến lược kiểm soát chuột.
- ConnectionRubberbandStrategy: Chiến lược kéo thả dây chun đàn hồi nối dây.
- WidgetControl: Chiến lược tương tác và biến đổi widget.
"""
from gui.control.control_strategy import ControlStrategy
from gui.control.connection_rubberband_strategy import ConnectionRubberbandStrategy
from gui.control.widget_control import WidgetControl

__all__ = [
    "ControlStrategy",
    "ConnectionRubberbandStrategy",
    "WidgetControl",
]
