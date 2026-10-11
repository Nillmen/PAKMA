"""
Lệnh thay đổi màu sắc Widget trên Canvas (Ánh xạ từ ColorWidgetCommand.java).
"""
from PyQt6.QtGui import QColor
from gui.command.command import Command
from util.constants import CMD_COLOR_WIDGET, ATTR_COLOR, ATTR_FILL_COLOR
from util.i18n import tr


class ColorWidgetCommand(Command):
    """
    Thay đổi màu sắc (nền, viền hoặc chữ) của Widget.
    Hỗ trợ hoàn tác (Undo) đưa về màu cũ và làm lại (Redo).
    """
    def __init__(self, widget, old_color, new_color, attr_name: str = None):
        desc = f"{tr('cmd.change_color', CMD_COLOR_WIDGET)}: {getattr(widget, 'name', widget.__class__.__name__)}"
        super().__init__(description=desc)
        self.widget = widget
        self.attr_name = attr_name or ATTR_COLOR
        self.old_color = old_color
        self.new_color = new_color

    def _apply_color(self, color) -> bool:
        if isinstance(color, str):
            qcolor = QColor(color)
        else:
            qcolor = color

        # Cập nhật thuộc tính hiển thị trực quan của Widget nếu có
        if hasattr(self.widget, "fill_color") and (self.attr_name in (ATTR_COLOR, ATTR_FILL_COLOR, "color", "fill_color")):
            self.widget.fill_color = qcolor
        if hasattr(self.widget, "color"):
            self.widget.color = qcolor

        # Cập nhật model dữ liệu
        if hasattr(self.widget, "model") and self.widget.model:
            self.widget.model.put(self.attr_name, qcolor)

        self.widget.update()
        if self.widget.scene():
            self.widget.scene().update()
        return True

    def do_it(self) -> bool:
        return self._apply_color(self.new_color)

    def undo_it(self) -> bool:
        return self._apply_color(self.old_color)
