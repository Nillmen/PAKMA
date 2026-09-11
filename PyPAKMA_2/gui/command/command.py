"""
Ánh xạ từ Command.java & CompoundCommand.java.
Định nghĩa Command Pattern phục vụ cơ chế Hoàn tác / Làm lại (Undo / Redo) cho toàn bộ thao tác Canvas.
"""
from abc import ABC, abstractmethod
from typing import Any
from util.constants import CMD_COMPOUND


class Command(ABC):
    """
    Lớp cơ sở trừu tượng cho các lệnh có thể Undo/Redo (Ánh xạ từ Command.java).
    """
    def __init__(self, description: str = ""):
        self._done: bool = False
        self._processor: Any = None
        self._description: str = description or self.__class__.__name__

    @property
    def is_done(self) -> bool:
        return self._done

    def is_revertible(self) -> bool:
        """Mặc định các lệnh đều có thể hoàn tác."""
        return True

    def get_command_processor(self) -> Any:
        return self._processor

    def get_description(self) -> str:
        return self._description

    def get_name(self) -> str:
        """Tên hiển thị của lệnh phục vụ Menu Undo/Redo (tương thích ngược)."""
        return self.get_description()

    def execute(self, processor=None) -> bool:
        """Thực thi lệnh. Trả về True nếu thành công."""
        self._processor = processor
        if self._done:
            return False
        success = self.do_it()
        if success is None or success:
            self._done = True
            return True
        return False

    def undo(self, processor=None) -> bool:
        """Hoàn tác lại các thay đổi do lệnh gây ra."""
        self._processor = processor
        if not self._done:
            return False
        success = self.undo_it()
        if success is None or success:
            self._done = False
            return True
        return False

    def unexecute(self, processor=None) -> bool:
        """Bí danh của undo() phục vụ tương thích ngược."""
        return self.undo(processor)

    @abstractmethod
    def do_it(self) -> bool:
        """Thao tác thực thi cụ thể do lớp con định nghĩa."""
        pass

    @abstractmethod
    def undo_it(self) -> bool:
        """Thao tác hoàn tác cụ thể do lớp con định nghĩa."""
        pass


class CompoundCommand(Command):
    """
    Gộp nhiều lệnh con thành một lệnh nguyên tử duy nhất (Ánh xạ từ CompoundCommand.java).
    """
    def __init__(self, commands: Any = None, description: str = CMD_COMPOUND):
        if isinstance(commands, str):
            description = commands
            commands = None
        super().__init__(description=description)
        self.commands: list[Command] = list(commands) if commands else []

    def add(self, cmd: Command):
        self.commands.append(cmd)

    def do_it(self) -> bool:
        for cmd in self.commands:
            if not cmd.execute(self.get_command_processor()):
                return False
        return True

    def undo_it(self) -> bool:
        for cmd in reversed(self.commands):
            if not cmd.undo(self.get_command_processor()):
                return False
        return True
