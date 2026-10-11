"""
Lệnh xóa Widget trên Canvas có bảo toàn và phục hồi liên kết nối (Ánh xạ từ DeleteWidgetCommand.java).
"""
from gui.command.command import Command
from util.constants import CMD_DELETE_WIDGET
from util.i18n import tr
from gui.widget.widget import Widget
from gui.widget.connection import ConnectionWidget, PylonWidget


class DeleteWidgetCommand(Command):
    """
    Xóa một hoặc nhiều Widget khỏi Canvas.
    Tự động ghi nhớ và khôi phục toàn vẹn các mũi tên liên kết (ConnectionWidget)
    và chốt gập Pylon khi Undo.
    """
    def __init__(self, panel, items):
        if not isinstance(items, (list, tuple, set)):
            items = [items]
        self.panel = panel
        self.items = list(items)

        names = [getattr(w, 'name', w.__class__.__name__) for w in self.items if isinstance(w, Widget)]
        desc_target = ", ".join(names[:3])
        if len(names) > 3:
            desc_target += f" (+{len(names)-3})"
        desc = f"{tr('cmd.delete_widget', CMD_DELETE_WIDGET)}: {desc_target or 'Items'}"
        super().__init__(description=desc)

        # Lưu lại danh sách các mũi tên liên quan bị ảnh hưởng
        self.associated_arrows: list[ConnectionWidget] = []
        self._record_associated_arrows()

    def _record_associated_arrows(self):
        seen_arrows = set()
        for item in self.items:
            if isinstance(item, ConnectionWidget):
                seen_arrows.add(item)
            elif isinstance(item, Widget):
                for arrow in getattr(item, "connected_arrows", []):
                    seen_arrows.add(arrow)
        self.associated_arrows = list(seen_arrows)

    def do_it(self) -> bool:
        from gui.widget.rotate_modifier import RotateModifier

        # 1. Xử lý RotateModifier
        for item in self.items:
            if isinstance(item, RotateModifier):
                if item.widget:
                    item.widget.exit_rotate_mode()
                elif item in self.panel.items():
                    self.panel.removeItem(item)

        # 2. Xóa các mũi tên liên quan trước
        for arrow in self.associated_arrows:
            if arrow in self.panel.items():
                arrow.remove_self()

        # 3. Xóa các Pylon riêng lẻ nếu có
        for item in self.items:
            if isinstance(item, PylonWidget) and item.connection:
                item.connection.remove_pylon(item)

        # 4. Gỡ các Widget khỏi Canvas
        for item in self.items:
            if isinstance(item, Widget):
                if hasattr(item, "exit_rotate_mode"):
                    item.exit_rotate_mode()
                if item in self.panel.items():
                    self.panel.removeItem(item)
                if hasattr(self.panel, "widget_removed"):
                    self.panel.widget_removed.emit(item)

        self.panel.clearSelection()
        self.panel.update()
        return True

    def undo_it(self) -> bool:
        # 1. Khôi phục lại các Widget vào Scene
        for item in self.items:
            if isinstance(item, Widget):
                if item not in self.panel.items():
                    self.panel.addItem(item)
                if hasattr(self.panel, "widget_added"):
                    self.panel.widget_added.emit(item)

        # 2. Khôi phục lại các mũi tên liên kết
        for arrow in self.associated_arrows:
            if arrow not in self.panel.items():
                self.panel.addItem(arrow)
            # Đảm bảo mũi tên được gắn vào danh sách connected_arrows của source và target
            if arrow.source and hasattr(arrow.source, "connected_arrows"):
                if arrow not in arrow.source.connected_arrows:
                    arrow.source.connected_arrows.append(arrow)
            dest = getattr(arrow, "dest", getattr(arrow, "target", None))
            if dest and hasattr(dest, "connected_arrows"):
                if arrow not in dest.connected_arrows:
                    dest.connected_arrows.append(arrow)
            if hasattr(arrow, "update_position"):
                arrow.update_position()
            elif hasattr(arrow, "update_path"):
                arrow.update_path()

        # Chọn lại các đối tượng vừa được khôi phục
        self.panel.clearSelection()
        for item in self.items:
            if hasattr(item, "setSelected"):
                item.setSelected(True)

        self.panel.update()
        return True
