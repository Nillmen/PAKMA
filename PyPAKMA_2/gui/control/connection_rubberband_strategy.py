"""
Ánh xạ từ ConnectionRubberbandStrategy.java.
Chiến lược kiểm soát chuột khi kéo thả dây chun đàn hồi để tạo liên kết nối dây giữa 2 Widget.
"""
from PyQt6.QtWidgets import QGraphicsSceneMouseEvent
from gui.control.control_strategy import ControlStrategy
from gui.widget.connection import ConnectionRubberBandWidget
from gui.command.connection_cmd import CreateConnectionCommand
from gui.widget.widget import Widget


class ConnectionRubberbandStrategy(ControlStrategy):
    """
    Chiến lược nối dây tương tác (Ánh xạ từ ConnectionRubberbandStrategy.java).
    Quản lý vòng đời dây chun kéo thả và tự động tạo ConnectionWidget qua CreateConnectionCommand
    khi nhả chuột trúng Widget đích hợp lệ.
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
        target = self._find_target_at(scene_pos)
        self.rubberband.set_target_pos(scene_pos, target)
        return True

    def mouse_release(self, event: QGraphicsSceneMouseEvent) -> bool:
        if not self.rubberband:
            return False

        scene_pos = event.scenePos()
        target = self._find_target_at(scene_pos)

        # Nếu thả trúng widget đích hợp lệ và khác nguồn -> tạo kết nối qua CreateConnectionCommand
        if target and target != self.source_widget and isinstance(target, Widget):
            processor = self.get_command_processor()
            cmd = CreateConnectionCommand(self.panel, self.source_widget, target)
            if processor:
                processor.execute(cmd)
            else:
                cmd.execute(None)

        self.cleanup()
        return True

    def _find_target_at(self, scene_pos):
        if not self.panel:
            return None
        for item in self.panel.items(scene_pos):
            if item == self.rubberband:
                continue
            curr = item
            while curr and not isinstance(curr, Widget):
                curr = curr.parentItem()
            if isinstance(curr, Widget) and curr != self.source_widget:
                return curr
        return None

    def cleanup(self):
        """Xóa dây chun tạm thời khỏi Scene."""
        if self.rubberband:
            self.rubberband.remove_self()
            self.rubberband = None
