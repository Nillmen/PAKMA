"""
Ánh xạ từ Command.java & CompoundCommand.java.
Định nghĩa Command Pattern phục vụ cơ chế Hoàn tác / Làm lại (Undo / Redo) cho toàn bộ thao tác Canvas.
"""
from abc import ABC, abstractmethod


class Command(ABC):
    """
    Lớp cơ sở trừu tượng cho các lệnh có thể Undo/Redo (Ánh xạ từ Command.java).
    """
    @abstractmethod
    def execute(self) -> bool:
        """Thực thi lệnh. Trả về True nếu thành công."""
        pass

    @abstractmethod
    def unexecute(self) -> bool:
        """Hoàn tác lại các thay đổi do lệnh gây ra."""
        pass

    def get_name(self) -> str:
        """Tên hiển thị của lệnh phục vụ Menu Undo/Redo."""
        return self.__class__.__name__


class CompoundCommand(Command):
    """
    Gộp nhiều lệnh con thành một lệnh nguyên tử duy nhất (Ánh xạ từ CompoundCommand.java).
    """
    def __init__(self, name: str = "CompoundCommand"):
        self.name = name
        self.commands: list[Command] = []

    def add(self, cmd: Command):
        self.commands.append(cmd)

    def execute(self) -> bool:
        for cmd in self.commands:
            if not cmd.execute():
                return False
        return True

    def unexecute(self) -> bool:
        for cmd in reversed(self.commands):
            if not cmd.unexecute():
                return False
        return True

    def get_name(self) -> str:
        return self.name
