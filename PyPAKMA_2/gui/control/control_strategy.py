"""
Ánh xạ từ ControlStrategy.java.
Định nghĩa giao diện chiến lược điều khiển chuột và tương tác sự kiện trên Canvas.
"""
from typing import Optional
from PyQt6.QtWidgets import QGraphicsSceneMouseEvent, QGraphicsSceneContextMenuEvent
from PyQt6.QtGui import QKeyEvent


class ControlStrategy:
    """
    Giao diện chiến lược kiểm soát chuột (Ánh xạ từ ControlStrategy.java).
    Xử lý các sự kiện chuột độc lập cho từng chế độ tương tác (Chọn, Kéo nối dây, Vẽ hình khối, v.v.).
    """
    def __init__(self, panel=None):
        self.panel = panel

    def get_command_processor(self):
        """Lấy CommandProcessor liên kết với Panel nếu có."""
        if self.panel and hasattr(self.panel, "command_processor"):
            return self.panel.command_processor
        return None

    def mouse_press(self, event: QGraphicsSceneMouseEvent) -> bool:
        """Xử lý sự kiện nhấn chuột. Trả về True nếu sự kiện đã được tiêu thụ."""
        return False

    def mouse_move(self, event: QGraphicsSceneMouseEvent) -> bool:
        """Xử lý sự kiện rê chuột. Trả về True nếu sự kiện đã được tiêu thụ."""
        return False

    def mouse_release(self, event: QGraphicsSceneMouseEvent) -> bool:
        """Xử lý sự kiện nhả chuột. Trả về True nếu sự kiện đã được tiêu thụ."""
        return False

    def mouse_double_click(self, event: QGraphicsSceneMouseEvent) -> bool:
        """Xử lý sự kiện nhấp đúp chuột. Trả về True nếu sự kiện đã được tiêu thụ."""
        return False

    def key_press(self, event: QKeyEvent) -> bool:
        """Xử lý sự kiện nhấn phím. Trả về True nếu sự kiện đã được tiêu thụ."""
        return False

    def context_menu(self, event: QGraphicsSceneContextMenuEvent) -> bool:
        """Xử lý menu ngữ cảnh chuột phải. Trả về True nếu sự kiện đã được tiêu thụ."""
        return False

    def cleanup(self):
        """Dọn dẹp tài nguyên hoặc trạng thái tạm thời khi thoát khỏi chiến lược."""
        pass
