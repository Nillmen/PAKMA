"""
Ánh xạ từ CreateConnectionCommand.java trong JPAKMA.
Tạo mới một ConnectionWidget liên kết giữa 2 Widget trên Tab Model.
"""
from typing import Optional
from gui.command.command import Command
from util.constants import CMD_CREATE_CONNECTION
from util.i18n import tr
from gui.widget.connection_widget import ConnectionWidget


class CreateConnectionCommand(Command):
    """
    Tạo mới một ConnectionWidget liên kết giữa 2 Widget trên Tab Model.
    Hỗ trợ Undo (gỡ liên kết khỏi 2 node và Scene) và Redo (kết nối lại).
    """
    def __init__(self, panel, source_widget, dest_widget, connection: Optional[ConnectionWidget] = None):
        desc = f"{tr('cmd.create_connection', CMD_CREATE_CONNECTION)}: {getattr(source_widget, 'name', 'src')} -> {getattr(dest_widget, 'name', 'dst')}"
        super().__init__(description=desc)
        self.panel = panel
        self.source = source_widget
        self.dest = dest_widget
        self.connection = connection

    def do_it(self) -> bool:
        if self.connection is None:
            self.connection = ConnectionWidget(self.source, self.dest)

        if self.connection not in self.panel.items():
            self.panel.addItem(self.connection)

        if hasattr(self.source, "add_arrow"):
            self.source.add_arrow(self.connection)
        if hasattr(self.dest, "add_arrow"):
            self.dest.add_arrow(self.connection)

        self.connection.update_position()
        self.panel.clearSelection()
        self.connection.setSelected(True)
        self.panel.update()
        return True

    def undo_it(self) -> bool:
        if self.connection:
            self.connection.setSelected(False)
            if hasattr(self.source, "remove_arrow"):
                self.source.remove_arrow(self.connection)
            if hasattr(self.dest, "remove_arrow"):
                self.dest.remove_arrow(self.connection)
            if self.connection in self.panel.items():
                self.panel.removeItem(self.connection)
        self.panel.update()
        return True
