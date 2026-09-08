"""
Ánh xạ từ ConnectionRubberbandStrategy.java.
Chiến lược kiểm soát chuột khi kéo thả dây chun đàn hồi để tạo liên kết nối dây giữa 2 Widget.
"""
from PyQt6.QtWidgets import QGraphicsSceneMouseEvent
from PyQt6.QtCore import QPointF
from gui.control.control_strategy import ControlStrategy
from gui.widget.connection import ConnectionRubberBandWidget, ConnectionWidget


class ConnectionRubberbandStrategy(ControlStrategy):
    """
    Chiến lược nối dây tương tác (Ánh xạ từ ConnectionRubberbandStrategy.java).
    Quản lý vòng đời dây chun kéo thả và tự động tạo ConnectionWidget khi nhả chuột trúng Widget đích hợp lệ.
    """
    def __init__(self, panel, source_widget):
        super().__init__(panel)
        self.source_widget = source_widget
        self.rubberband = ConnectionRubberBandWidget(source_widget)
        if self.panel:
            self.panel.addItem(self.rubberband)

    def mouse_move(self, event: QGraphicsSceneMouseEvent) -> bool:
        if not self.rubberband:
            return False

        scene_pos = event.scenePos()
        target = self.panel.itemAt(scene_pos, self.panel.views()[0].transform()) if (self.panel and self.panel.views()) else None

        # Tìm widget đích (bỏ qua dây chun và các đường nối)
        from gui.widget.widget import Widget
        while target and not isinstance(target, Widget):
            target = target.parentItem()

        self.rubberband.set_target_pos(scene_pos, target)
        return True

    def mouse_release(self, event: QGraphicsSceneMouseEvent) -> bool:
        if not self.rubberband:
            return False

        scene_pos = event.scenePos()
        target = self.panel.itemAt(scene_pos, self.panel.views()[0].transform()) if (self.panel and self.panel.views()) else None

        from gui.widget.widget import Widget
        while target and not isinstance(target, Widget):
            target = target.parentItem()

        # Nếu thả trúng widget đích hợp lệ và khác nguồn -> tạo kết nối
        conn = None
        if target and target != self.source_widget and isinstance(target, Widget):
            conn = ConnectionWidget(self.source_widget, target)
            if self.panel:
                self.panel.addItem(conn)

        self.cleanup()
        return True

    def cleanup(self):
        """Xóa dây chun tạm thời khỏi Scene."""
        if self.rubberband:
            self.rubberband.remove_self()
            self.rubberband = None
