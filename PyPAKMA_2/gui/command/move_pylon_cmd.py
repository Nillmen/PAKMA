"""
Ánh xạ từ MovePylonWidgetCommand.java trong JPAKMA.
Di chuyển vị trí chốt Pylon trên sơ đồ.
"""
from PyQt6.QtCore import QPointF
from gui.command.command import Command
from util.constants import CMD_MOVE_PYLON
from util.i18n import tr
from gui.widget.pylon_widget import PylonWidget


class MovePylonCommand(Command):
    """
    Di chuyển vị trí chốt Pylon trên sơ đồ.
    Hỗ trợ Undo (trả về tọa độ cũ) và Redo (áp dụng tọa độ mới).
    """
    def __init__(self, pylon: PylonWidget, old_pos: QPointF, new_pos: QPointF):
        super().__init__(description=tr('cmd.move_pylon', CMD_MOVE_PYLON))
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
