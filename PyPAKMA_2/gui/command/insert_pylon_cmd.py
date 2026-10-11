"""
Ánh xạ từ InsertPylonCommand.java trong JPAKMA.
Chèn một chốt Pylon mới vào đường nối ConnectionWidget.
"""
from typing import Optional
from PyQt6.QtCore import QPointF
from gui.command.command import Command
from util.constants import CMD_INSERT_PYLON
from util.i18n import tr
from gui.widget.connection_widget import ConnectionWidget
from gui.widget.pylon_widget import PylonWidget


class InsertPylonCommand(Command):
    """
    Chèn một chốt Pylon mới vào đường nối ConnectionWidget.
    Hỗ trợ Undo (gỡ bỏ chốt) và Redo (chèn lại đúng vị trí và chỉ số cũ).
    """
    def __init__(self, connection: ConnectionWidget, scene_pos: QPointF):
        super().__init__(description=tr('cmd.insert_pylon', CMD_INSERT_PYLON))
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
