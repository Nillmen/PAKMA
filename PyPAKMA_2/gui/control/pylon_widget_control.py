"""
Ánh xạ từ PylonWidgetControl.java trong de.uniwuerzburg.physik.pakma.gui.control.
Chiến lược điều khiển tương tác kéo thả chốt gập Pylon trên đường liên kết.
"""
from typing import Optional
from PyQt6.QtWidgets import QGraphicsSceneMouseEvent
from PyQt6.QtCore import Qt, QPointF
from gui.control.control_strategy import ControlStrategy
from gui.widget.pylon_widget import PylonWidget
from gui.command.pylon_cmd import MovePylonCommand


class PylonWidgetControl(ControlStrategy):
    """
    Bộ điều khiển tương tác chốt gập Pylon (Ánh xạ từ PylonWidgetControl.java).
    Theo dõi thao tác kéo chốt gập của người dùng, khi nhả chuột tự động đẩy MovePylonCommand
    vào CommandProcessor để hỗ trợ hoàn tác Undo/Redo.
    """
    def __init__(self, panel=None):
        super().__init__(panel)
        self.pylon: Optional[PylonWidget] = None
        self.old_pos: Optional[QPointF] = None
        self.is_dragging = False

    def mouse_press(self, event: QGraphicsSceneMouseEvent) -> bool:
        if event.button() != Qt.MouseButton.LeftButton:
            return False

        scene_pos = event.scenePos()
        pylon = self._find_pylon_at(scene_pos)
        if not pylon:
            return False

        self.pylon = pylon
        self.old_pos = pylon.scenePos()
        self.is_dragging = True
        return False

    def mouse_move(self, event: QGraphicsSceneMouseEvent) -> bool:
        if not self.is_dragging or not self.pylon:
            return False

        # Khi chốt di chuyển, cập nhật ngay đường vẽ mũi tên
        if self.pylon.connection:
            self.pylon.connection.update_position()
        return False

    def mouse_release(self, event: QGraphicsSceneMouseEvent) -> bool:
        if not self.is_dragging or not self.pylon:
            return False

        self.is_dragging = False
        new_pos = self.pylon.scenePos()

        if self.old_pos is not None:
            dx = new_pos.x() - self.old_pos.x()
            dy = new_pos.y() - self.old_pos.y()
            if abs(dx) >= 1.0 or abs(dy) >= 1.0:
                processor = self.get_command_processor()
                cmd = MovePylonCommand(self.pylon, self.old_pos, new_pos)
                if processor:
                    # Đưa về vị trí cũ trước khi thực thi để command quản lý trạng thái nhất quán
                    self.pylon.setPos(self.old_pos)
                    processor.execute(cmd)
                else:
                    cmd.execute(None)

        self.pylon = None
        self.old_pos = None
        return False

    def _find_pylon_at(self, scene_pos: QPointF) -> Optional[PylonWidget]:
        if not self.panel:
            return None
        for item in self.panel.items(scene_pos):
            if isinstance(item, PylonWidget):
                return item
        return None
