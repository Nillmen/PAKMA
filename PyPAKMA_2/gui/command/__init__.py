"""
Package `gui.command` (Ánh xạ 1:1 từ `de.uniwuerzburg.physik.pakma.gui.command`).
Bao gồm các lệnh tương tác trên Canvas theo Command Pattern và bộ xử lý CommandProcessor phục vụ Undo/Redo.
"""
from gui.command.command import Command, CompoundCommand
from gui.command.command_processor import CommandProcessor

__all__ = [
    "Command",
    "CompoundCommand",
    "CommandProcessor",
]
