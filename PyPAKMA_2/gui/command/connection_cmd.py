"""
Lệnh tạo và xóa đường liên kết ConnectionWidget trên Canvas (Ánh xạ từ CreateConnectionCommand.java và DeleteWidgetCommand.java).
"""
from typing import Optional
from PyQt6.QtCore import QPointF
from gui.command.command import Command
from util.constants import CMD_CREATE_CONNECTION, CMD_DELETE_CONNECTION
from gui.widget.connection_widget import ConnectionWidget


class CreateConnectionCommand(Command):
    """
    Tạo mới một ConnectionWidget liên kết giữa 2 Widget trên Tab Model.
    Hỗ trợ Undo (gỡ liên kết khỏi 2 node và Scene) và Redo (kết nối lại).
    """
    def __init__(self, panel, source_widget, dest_widget, connection: Optional[ConnectionWidget] = None):
        desc = f"{CMD_CREATE_CONNECTION}: {getattr(source_widget, 'name', 'src')} -> {getattr(dest_widget, 'name', 'dst')}"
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

        # Đảm bảo source & dest có ghi nhận connection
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


class DeleteConnectionCommand(Command):
    """
    Xóa một đường liên kết ConnectionWidget khỏi Canvas.
    Hỗ trợ Undo (khôi phục lại đường nối cùng các chốt bẻ góc Pylon đầy đủ).
    """
    def __init__(self, panel, connection: ConnectionWidget):
        source_name = getattr(connection.source, "name", "src")
        dest_name = getattr(connection.dest, "name", "dst")
        desc = f"{CMD_DELETE_CONNECTION}: {source_name} -> {dest_name}"
        super().__init__(description=desc)
        self.panel = panel
        self.connection = connection
        self.source = connection.source
        self.dest = connection.dest
        # Lưu lại danh sách tọa độ các chốt pylon hiện có để khôi phục chính xác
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

        # Khôi phục lại các chốt Pylon
        self.connection.set_pylons_from_points(self.pylon_points)
        self.connection.update_position()

        self.panel.clearSelection()
        self.connection.setSelected(True)
        self.panel.update()
        return True
