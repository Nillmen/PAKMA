"""
Package `gui.control` (Ánh xạ 1:1 từ `de.uniwuerzburg.physik.pakma.gui.control`).
Bao gồm các chiến lược điều khiển chuột và xử lý tương tác trên Canvas:
  - ControlStrategy: Lớp cơ sở chiến lược kiểm soát chuột.
  - MarqueeSelectionBox: Hộp chọn vùng chữ nhật đàn hồi nét đứt.
  - WidgetDesignControl: Chiến lược di chuyển, chọn và mở thuộc tính widget.
  - ConnectionRubberbandStrategy: Chiến lược kéo thả dây chun đàn hồi nối dây.
  - PylonWidgetControl: Chiến lược tương tác và kéo chốt gập Pylon.
  - CanvasMouseControl: Bộ điều phối trạng thái chuột trung tâm (State Machine).
"""
from gui.control.control_strategy import ControlStrategy
from gui.control.selection_box import MarqueeSelectionBox
from gui.control.widget_design_control import WidgetDesignControl
from gui.control.connection_rubberband_strategy import ConnectionRubberbandStrategy
from gui.control.pylon_widget_control import PylonWidgetControl
from gui.control.polygon_drawing_strategy import PolygonDrawingStrategy
from gui.control.canvas_mouse_control import CanvasMouseControl

__all__ = [
    "ControlStrategy",
    "MarqueeSelectionBox",
    "WidgetDesignControl",
    "ConnectionRubberbandStrategy",
    "PylonWidgetControl",
    "PolygonDrawingStrategy",
    "CanvasMouseControl",
]
