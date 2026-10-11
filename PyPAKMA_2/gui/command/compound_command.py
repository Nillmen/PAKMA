"""
Ánh xạ từ CompoundCommand.java trong JPAKMA.
Gộp nhiều lệnh con thành một lệnh nguyên tử duy nhất phục vụ cơ chế Undo/Redo.
"""
from typing import Any, List
from gui.command.command import Command
from util.constants import CMD_COMPOUND
from util.i18n import tr


class CompoundCommand(Command):
    """
    Gộp nhiều lệnh con thành một lệnh nguyên tử duy nhất (Ánh xạ từ CompoundCommand.java).
    """
    def __init__(self, commands: Any = None, description: str = None):
        if isinstance(commands, str):
            description = commands
            commands = None
        super().__init__(description=description or tr('cmd.compound_action', CMD_COMPOUND))
        self.commands: List[Command] = list(commands) if commands else []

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
