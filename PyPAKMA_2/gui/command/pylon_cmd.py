"""
Lệnh thao tác chốt gập Pylon trên đường liên kết (Ánh xạ từ InsertPylonCommand.java, RemovePylonCommand.java, MovePylonWidgetCommand.java).
"""
from typing import Optional
from PyQt6.QtCore import QPointF
from gui.command.command import Command
from util.constants import CMD_INSERT_PYLON, CMD_REMOVE_PYLON, CMD_MOVE_PYLON
from gui.widget.connection_widget import ConnectionWidget
from gui.widget.pylon_widget import PylonWidget


class InsertPylonCommand(Command):
    """
    Chèn một chốt Pylon mới vào đường nối ConnectionWidget.
    Hỗ trợ Undo (gỡ bỏ chốt) và Redo (chèn lại đúng vị trí và chỉ số cũ).
    """
    def __init__(self, connection: ConnectionWidget, scene_pos: QPointF):
        super().__init__(description=CMD_INSERT_PYLON)
        self.connection = connection
        self.scene_pos = scene_pos
        self.pylon: Optional[PylonWidget] = None
        self.index: int = -1

    def do_it(self) -> bool:
        if self.pylon is None:
            self.pylon = self.connection.insert_pylon_at(self.scene_pos)
            if self.pylon in self.connection.pylons:
                self.index = self.connection.pylons.index(self.pylon)
        else:
            # Redo: chèn lại chốt cũ vào đúng index
            if self.index >= 0 and self.index <= len(self.connection.pylons):
                self.connection.pylons.insert(self.index, self.pylon)
            else:
                self.connection.pylons.append(self.pylon)

            scene = self.connection.scene()
            if scene and self.pylon not in scene.items():
                scene.addItem(self.pylon)
            self.pylon.setPos(self.scene_pos)
            self.connection.update_position()

        if self.connection.scene():
            self.connection.scene().clearSelection()
            if self.pylon:
                self.pylon.setSelected(True)
            self.connection.scene().update()
        return True

    def undo_it(self) -> bool:
        if self.pylon:
            self.connection.remove_pylon(self.pylon)
        if self.connection.scene():
            self.connection.scene().update()
        return True


class RemovePylonCommand(Command):
    """
    Xóa chốt Pylon khỏi đường nối ConnectionWidget.
    Hỗ trợ Undo (khôi phục lại chốt vào đúng vị trí và thứ tự cũ).
    """
    def __init__(self, connection: ConnectionWidget, pylon: PylonWidget):
        super().__init__(description=CMD_REMOVE_PYLON)
        self.connection = connection
        self.pylon = pylon
        self.scene_pos = pylon.scenePos()
        self.index = connection.pylons.index(pylon) if pylon in connection.pylons else 0

    def do_it(self) -> bool:
        self.connection.remove_pylon(self.pylon)
        if self.connection.scene():
            self.connection.scene().update()
        return True

    def undo_it(self) -> bool:
        if self.index >= 0 and self.index <= len(self.connection.pylons):
            self.connection.pylons.insert(self.index, self.pylon)
        else:
            self.connection.pylons.append(self.pylon)

        scene = self.connection.scene()
        if scene and self.pylon not in scene.items():
            scene.addItem(self.pylon)
        self.pylon.setPos(self.scene_pos)
        self.connection.update_position()

        if scene:
            scene.clearSelection()
            self.pylon.setSelected(True)
            scene.update()
        return True


class MovePylonCommand(Command):
    """
    Di chuyển vị trí chốt Pylon trên sơ đồ.
    Hỗ trợ Undo (trả về tọa độ cũ) và Redo (áp dụng tọa độ mới).
    """
    def __init__(self, pylon: PylonWidget, old_pos: QPointF, new_pos: QPointF):
        super().__init__(description=CMD_MOVE_PYLON)
        self.pylon = pylon
        self.old_pos = old_pos
        self.new_pos = new_pos

    def do_it(self) -> bool:
        self.pylon.setPos(self.new_pos)
        if self.pylon.connection:
            self.pylon.connection.update_position()
        if self.pylon.scene():
            self.pylon.scene().update()
        return True

    def undo_it(self) -> bool:
        self.pylon.setPos(self.old_pos)
        if self.pylon.connection:
            self.pylon.connection.update_position()
        if self.pylon.scene():
            self.pylon.scene().update()
        return True
