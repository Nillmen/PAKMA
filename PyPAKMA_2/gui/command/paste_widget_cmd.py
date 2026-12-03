"""
Lệnh dán tập hợp các Widget từ Clipboard lên Canvas (Ánh xạ từ PasteWidgetCommand.java).
"""
from typing import Sequence, Optional
from gui.command.command import Command
from util.constants import CMD_PASTE
from util.i18n import tr
from gui.widget.widget import Widget
from gui.widget.connection_widget import ConnectionWidget


class PasteWidgetCommand(Command):
    """
    Thực hiện dán cụm Widget (và các mũi tên liên kết nội bộ giữa chúng) lên Canvas.
    Hỗ trợ Undo (xóa bỏ toàn bộ cụm vừa dán) và Redo (đưa lại lên Canvas).
    """
    def __init__(self, panel, widgets: Sequence[Widget], connections: Optional[Sequence[ConnectionWidget]] = None):
        super().__init__(description=tr('cmd.paste_widgets', CMD_PASTE))
        self.panel = panel
        self.widgets = list(widgets)
        self.connections = list(connections) if connections else []

    def do_it(self) -> bool:
        self.panel.clearSelection()

        # Thêm các Widget lên Canvas
        doc = getattr(self.panel, "document", None) or getattr(self.panel, "doc", None)
        is_design = bool(getattr(self.panel, "is_design_mode", True))
        for w in self.widgets:
            if doc is not None:
                if getattr(w, "doc", None) is None:
                    w.doc = doc
                if hasattr(w, "model") and w.model is not None and getattr(w.model, "doc", None) is None:
                    w.model.doc = doc
            if w not in self.panel.items():
                self.panel.addItem(w)
            if hasattr(w, "set_design_mode"):
                w.set_design_mode(is_design)
            w.setSelected(True)

        # Thêm các liên kết nếu có
        for conn in self.connections:
            if conn not in self.panel.items():
                self.panel.addItem(conn)
            if conn.source and hasattr(conn.source, "add_arrow"):
                conn.source.add_arrow(conn)
            if conn.dest and hasattr(conn.dest, "add_arrow"):
                conn.dest.add_arrow(conn)
            conn.update_position()
            conn.setSelected(True)

        self.panel.update()
        return True

    def undo_it(self) -> bool:
        # Gỡ các liên kết trước
        for conn in self.connections:
            if conn in self.panel.items():
                conn.remove_self()

        # Gỡ các Widget
        for w in self.widgets:
            if hasattr(w, "exit_rotate_mode"):
                w.exit_rotate_mode()
            w.setSelected(False)
            if w in self.panel.items():
                self.panel.removeItem(w)

        self.panel.clearSelection()
        self.panel.update()
        return True
