"""
Ánh xạ từ RemovePylonCommand.java trong JPAKMA.
Xóa chốt Pylon khỏi đường nối ConnectionWidget.
"""
from PyQt6.QtCore import QPointF
from gui.command.command import Command
from util.constants import CMD_REMOVE_PYLON
from util.i18n import tr
from gui.widget.connection_widget import ConnectionWidget
from gui.widget.pylon_widget import PylonWidget


class RemovePylonCommand(Command):
    """
    Xóa chốt Pylon khỏi đường nối ConnectionWidget.
    Hỗ trợ Undo (khôi phục lại chốt vào đúng vị trí và thứ tự cũ).
    """
    def __init__(self, connection: ConnectionWidget, pylon: PylonWidget):
        super().__init__(description=tr('cmd.remove_pylon', CMD_REMOVE_PYLON))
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
