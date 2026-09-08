"""
Ánh xạ từ CommandProcessor.java.
Bộ xử lý ngăn xếp Undo / Redo quản lý lịch sử thao tác của tài liệu mô phỏng.
"""
from gui.command.command import Command


class CommandProcessor:
    """
    Bộ xử lý lệnh Undo / Redo (Ánh xạ từ CommandProcessor.java).
    Duy trì hai ngăn xếp undo_stack và redo_stack có giới hạn kích thước tối đa.
    """
    def __init__(self, max_history: int = 50):
        self.max_history = max_history
        self.undo_stack: list[Command] = []
        self.redo_stack: list[Command] = []

    def execute_command(self, cmd: Command) -> bool:
        """Thực thi lệnh mới và đẩy vào undo_stack, đồng thời xóa redo_stack."""
        if cmd.execute():
            self.undo_stack.append(cmd)
            if len(self.undo_stack) > self.max_history:
                self.undo_stack.pop(0)
            self.redo_stack.clear()
            return True
        return False

    def can_undo(self) -> bool:
        return len(self.undo_stack) > 0

    def can_redo(self) -> bool:
        return len(self.redo_stack) > 0

    def undo(self) -> bool:
        if not self.can_undo():
            return False
        cmd = self.undo_stack.pop()
        if cmd.unexecute():
            self.redo_stack.append(cmd)
            return True
        return False

    def redo(self) -> bool:
        if not self.can_redo():
            return False
        cmd = self.redo_stack.pop()
        if cmd.execute():
            self.undo_stack.append(cmd)
            return True
        return False

    def clear(self):
        """Xóa sạch lịch sử hoàn tác."""
        self.undo_stack.clear()
        self.redo_stack.clear()
