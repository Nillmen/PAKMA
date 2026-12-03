"""
Lệnh tạo Widget mới trên Canvas (Ánh xạ từ CreateWidgetCommand.java).
"""
from gui.command.command import Command
from util.constants import CMD_CREATE_WIDGET
from util.i18n import tr


class CreateWidgetCommand(Command):
    """
    Tạo mới một Widget và đưa lên Canvas (WidgetPanel).
    Hỗ trợ Undo (gỡ khỏi Scene) và Redo (đưa lại vào Scene).
    """
    def __init__(self, panel, widget):
        desc = f"{tr('cmd.create_widget', CMD_CREATE_WIDGET)}: {getattr(widget, 'name', widget.__class__.__name__)}"
        super().__init__(description=desc)
        self.panel = panel
        self.widget = widget

    def do_it(self) -> bool:
        if self.widget not in self.panel.items():
            self.panel.addItem(self.widget)
        if hasattr(self.widget, "set_design_mode"):
            self.widget.set_design_mode(bool(getattr(self.panel, "is_design_mode", True)))
        self.panel.clearSelection()
        self.widget.setSelected(True)
        if hasattr(self.panel, "widget_created"):
            self.panel.widget_created.emit(self.widget)
        self.panel.update()
        return True

    def undo_it(self) -> bool:
        if hasattr(self.widget, "exit_rotate_mode"):
            self.widget.exit_rotate_mode()
        self.widget.setSelected(False)
        if self.widget in self.panel.items():
            self.panel.removeItem(self.widget)
        if hasattr(self.panel, "widget_removed"):
            self.panel.widget_removed.emit(self.widget)
        self.panel.update()
        return True
