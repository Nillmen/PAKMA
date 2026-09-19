"""
Lệnh tạo và xóa đường liên kết ConnectionWidget trên Canvas (Ánh xạ từ CreateConnectionCommand.java và DeleteWidgetCommand.java).
Tập hợp và tái xuất (re-export):
  - CreateConnectionCommand
  - DeleteConnectionCommand
"""
from gui.command.create_connection_cmd import CreateConnectionCommand
from gui.command.delete_connection_cmd import DeleteConnectionCommand

__all__ = [
    "CreateConnectionCommand",
    "DeleteConnectionCommand",
]
