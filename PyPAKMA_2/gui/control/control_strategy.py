"""
Ánh xạ từ ControlStrategy.java.
Định nghĩa giao diện chiến lược điều khiển chuột và tương tác sự kiện trên Canvas.
"""
from PyQt6.QtWidgets import QGraphicsSceneMouseEvent


class ControlStrategy:
    """
    Giao diện chiến lược kiểm soát chuột (Ánh xạ từ ControlStrategy.java).
    Xử lý các sự kiện chuột độc lập cho từng chế độ tương tác (Chọn, Kéo nối dây, Vẽ hình khối, v.v.).
    """
    def __init__(self, panel=None):
        self.panel = panel

    def mouse_press(self, event: QGraphicsSceneMouseEvent) -> bool:
        """Xử lý sự kiện nhấn chuột. Trả về True nếu sự kiện đã được tiêu thụ."""
        return False

    def mouse_move(self, event: QGraphicsSceneMouseEvent) -> bool:
        """Xử lý sự kiện rê chuột. Trả về True nếu sự kiện đã được tiêu thụ."""
        return False

    def mouse_release(self, event: QGraphicsSceneMouseEvent) -> bool:
        """Xử lý sự kiện nhả chuột. Trả về True nếu sự kiện đã được tiêu thụ."""
        return False
