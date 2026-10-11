"""
Xóa một đường liên kết ConnectionWidget khỏi Canvas.
Ánh xạ từ Command trong JPAKMA.
"""
from PyQt6.QtCore import QPointF
from gui.command.command import Command
from util.constants import CMD_DELETE_CONNECTION
from util.i18n import tr
from gui.widget.connection_widget import ConnectionWidget


class DeleteConnectionCommand(Command):
    """
    Xóa một đường liên kết ConnectionWidget khỏi Canvas.
    Hỗ trợ Undo (khôi phục lại đường nối cùng các chốt bẻ góc Pylon đầy đủ).
    """
    def __init__(self, panel, connection: ConnectionWidget):
        source_name = getattr(connection.source, "name", "src")
        dest_name = getattr(connection.dest, "name", "dst")
        desc = f"{tr('cmd.delete_connection', CMD_DELETE_CONNECTION)}: {source_name} -> {dest_name}"
        super().__init__(description=desc)
        self.panel = panel
        self.connection = connection
        self.source = connection.source
        self.dest = connection.dest
        self.pylon_points: list[QPointF] = connection.get_pylon_points()

    def do_it(self) -> bool:
        if self.connection:
            self.connection.remove_self()
        self.panel.clearSelection()
        self.panel.update()
        return True

    def undo_it(self) -> bool:
        if self.connection not in self.panel.items():
            self.panel.addItem(self.connection)

        if hasattr(self.source, "add_arrow"):
            self.source.add_arrow(self.connection)
        if hasattr(self.dest, "add_arrow"):
            self.dest.add_arrow(self.connection)

        self.connection.set_pylons_from_points(self.pylon_points)
        self.connection.update_position()

        self.panel.clearSelection()
        self.connection.setSelected(True)
        self.panel.update()
        return True
