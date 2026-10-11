"""
Lệnh thay đổi kích thước Widget trên Canvas (Ánh xạ từ ResizeWidgetCommand.java).
"""
from PyQt6.QtCore import QRectF
from gui.command.command import Command
from util.constants import CMD_RESIZE_WIDGET, ATTR_WIDTH, ATTR_HEIGHT
from util.i18n import tr


class ResizeWidgetCommand(Command):
    """
    Thay đổi kích thước của Widget (Width, Height, Rect).
    Hỗ trợ hoàn tác (Undo) đưa về kích thước cũ và làm lại (Redo).
    """
    def __init__(self, widget, old_rect: QRectF = None, new_rect: QRectF = None,
                 old_bounds: QRectF = None, new_bounds: QRectF = None):
        desc = f"{tr('cmd.resize_widget', CMD_RESIZE_WIDGET)}: {getattr(widget, 'name', widget.__class__.__name__)}"
        super().__init__(description=desc)
        self.widget = widget
        actual_old = old_rect if old_rect is not None else old_bounds
        actual_new = new_rect if new_rect is not None else new_bounds
        self.old_rect = QRectF(actual_old)
        self.new_rect = QRectF(actual_new)

    def _apply_rect(self, rect: QRectF) -> bool:
        w = float(rect.width())
        h = float(rect.height())

        if hasattr(self.widget, "set_custom_size"):
            self.widget.set_custom_size(w, h)
        elif hasattr(self.widget, "set_rect"):
            self.widget.set_rect(rect)
        elif hasattr(self.widget, "rect"):
            self.widget.prepareGeometryChange()
            self.widget.rect = QRectF(rect)

        if hasattr(self.widget, "width"):
            self.widget.width = w
        if hasattr(self.widget, "height"):
            self.widget.height = h

        # Cập nhật vào Model
        if hasattr(self.widget, "model") and self.widget.model:
            self.widget.model.put(ATTR_WIDTH, w)
            self.widget.model.put(ATTR_HEIGHT, h)
            self.widget.model.put("Width", w)
            self.widget.model.put("Height", h)

        # Cập nhật đường nối liên quan
        if hasattr(self.widget, "connected_arrows"):
            for arrow in self.widget.connected_arrows:
                if hasattr(arrow, "update_position"):
                    arrow.update_position()
                elif hasattr(arrow, "update_path"):
                    arrow.update_path()

        if self.widget.scene():
            self.widget.scene().update()
        return True

    def do_it(self) -> bool:
        return self._apply_rect(self.new_rect)

    def undo_it(self) -> bool:
        return self._apply_rect(self.old_rect)
