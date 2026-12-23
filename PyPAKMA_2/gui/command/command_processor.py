"""
Ánh xạ từ CommandProcessor.java.
Bộ xử lý ngăn xếp Undo / Redo quản lý lịch sử thao tác của tài liệu mô phỏng.
"""
from typing import Optional
from PyQt6.QtCore import QObject, pyqtSignal
from gui.command.command import Command


class CommandProcessor(QObject):
    """
    Bộ xử lý lệnh Undo / Redo (Ánh xạ từ CommandProcessor.java).
    Duy trì hai ngăn xếp undo_stack và redo_stack có giới hạn kích thước tối đa.
    Kế thừa từ QObject để phát tín hiệu đồng bộ với UI Toolbar/Menu.
    """
    can_undo_changed = pyqtSignal(bool)
    can_redo_changed = pyqtSignal(bool)
    command_executed = pyqtSignal(object)
    history_changed = pyqtSignal()

    def __init__(self, max_history: int = 50, parent=None):
        super().__init__(parent)
        self.max_history = max_history
        self.undo_stack: list[Command] = []
        self.redo_stack: list[Command] = []
        self._clean_index: Optional[int] = 0

    def set_clean(self):
        """Đánh dấu vị trí hiện tại trên undo_stack là trạng thái đã lưu (sạch)."""
        self._clean_index = len(self.undo_stack)

    def is_clean(self) -> bool:
        """Trả True nếu ngăn xếp Undo đang đứng đúng tại mốc đã lưu gần nhất."""
        return self._clean_index is not None and len(self.undo_stack) == self._clean_index

    def execute(self, cmd: Command) -> bool:
        """Thực thi lệnh mới và đẩy vào undo_stack, đồng thời xóa redo_stack."""
        prev_can_undo = self.can_undo()
        prev_can_redo = self.can_redo()

        if cmd.execute(self):
            if cmd.is_revertible():
                if self._clean_index is not None and len(self.undo_stack) < self._clean_index:
                    self._clean_index = None
                self.undo_stack.append(cmd)
                if len(self.undo_stack) > self.max_history:
                    self.undo_stack.pop(0)
                    if self._clean_index is not None:
                        self._clean_index -= 1
                        if self._clean_index < 0:
                            self._clean_index = None
                self.redo_stack.clear()
            else:
                self._clean_index = None

            self.command_executed.emit(cmd)
            self.history_changed.emit()

            if self.can_undo() != prev_can_undo:
                self.can_undo_changed.emit(self.can_undo())
            if self.can_redo() != prev_can_redo:
                self.can_redo_changed.emit(self.can_redo())
            return True
        return False

    def execute_command(self, cmd: Command) -> bool:
        """Bí danh của execute() phục vụ tương thích ngược."""
        return self.execute(cmd)

    def push(self, cmd: Command) -> bool:
        """
        Đẩy một lệnh đã được áp dụng trực tiếp (ví dụ qua thao tác kéo chuột tương tác)
        vào undo_stack mà không kích hoạt lại do_it().
        """
        if cmd.is_revertible():
            cmd._done = True
            cmd._processor = self
            prev_can_undo = self.can_undo()
            prev_can_redo = self.can_redo()
            if self._clean_index is not None and len(self.undo_stack) < self._clean_index:
                self._clean_index = None
            self.undo_stack.append(cmd)
            if len(self.undo_stack) > self.max_history:
                self.undo_stack.pop(0)
                if self._clean_index is not None:
                    self._clean_index -= 1
                    if self._clean_index < 0:
                        self._clean_index = None
            self.redo_stack.clear()

            self.command_executed.emit(cmd)
            self.history_changed.emit()

            if self.can_undo() != prev_can_undo:
                self.can_undo_changed.emit(self.can_undo())
            if self.can_redo() != prev_can_redo:
                self.can_redo_changed.emit(self.can_redo())
            return True
        return False

    def can_undo(self) -> bool:
        """Kiểm tra có lệnh nào có thể hoàn tác không."""
        return len(self.undo_stack) > 0

    def can_redo(self) -> bool:
        """Kiểm tra có lệnh nào có thể làm lại không."""
        return len(self.redo_stack) > 0

    def undo(self) -> bool:
        """Thực hiện hoàn tác lệnh gần nhất."""
        if not self.can_undo():
            return False

        prev_can_undo = self.can_undo()
        prev_can_redo = self.can_redo()

        cmd = self.undo_stack.pop()
        if cmd.undo(self):
            self.redo_stack.append(cmd)
            self.history_changed.emit()

            if self.can_undo() != prev_can_undo:
                self.can_undo_changed.emit(self.can_undo())
            if self.can_redo() != prev_can_redo:
                self.can_redo_changed.emit(self.can_redo())
            return True
        else:
            # Nếu undo thất bại, hoàn trả lệnh vào stack
            self.undo_stack.append(cmd)
            return False

    def redo(self) -> bool:
        """Thực hiện làm lại lệnh vừa hoàn tác."""
        if not self.can_redo():
            return False

        prev_can_undo = self.can_undo()
        prev_can_redo = self.can_redo()

        cmd = self.redo_stack.pop()
        if cmd.execute(self):
            self.undo_stack.append(cmd)
            self.history_changed.emit()

            if self.can_undo() != prev_can_undo:
                self.can_undo_changed.emit(self.can_undo())
            if self.can_redo() != prev_can_redo:
                self.can_redo_changed.emit(self.can_redo())
            return True
        else:
            # Nếu redo thất bại, hoàn trả lệnh vào redo_stack
            self.redo_stack.append(cmd)
            return False

    def clear(self):
        """Xóa sạch toàn bộ lịch sử hoàn tác."""
        prev_can_undo = self.can_undo()
        prev_can_redo = self.can_redo()

        self.undo_stack.clear()
        self.redo_stack.clear()
        self._clean_index = 0

        if prev_can_undo:
            self.can_undo_changed.emit(False)
        if prev_can_redo:
            self.can_redo_changed.emit(False)

    def undo_count(self) -> int:
        return len(self.undo_stack)

    def redo_count(self) -> int:
        return len(self.redo_stack)

    def get_undo_description(self) -> str:
        """Mô tả của lệnh tiếp theo sẽ được hoàn tác."""
        if self.undo_stack:
            return self.undo_stack[-1].get_description()
        return ""

    def get_redo_description(self) -> str:
        """Mô tả của lệnh tiếp theo sẽ được làm lại."""
        if self.redo_stack:
            return self.redo_stack[-1].get_description()
        return ""

    def get_undo_entries(self) -> list[str]:
        return [c.get_description() for c in self.undo_stack]

    def get_redo_entries(self) -> list[str]:
        return [c.get_description() for c in self.redo_stack]
