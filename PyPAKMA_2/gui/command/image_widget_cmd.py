"""
Lệnh đặt/gỡ ảnh trên ImageWidget (Ánh xạ từ ImageWidgetCommand.java).

ImageWidgetCommand.java nhận (WidgetModel m, URL img); img==null nghia la go anh.
O day giu nguyen kha nang Undo/Redo: luu trang thai anh cu (URL/nhom base64)
luc khoi tao de hoan tac khi can.
"""
from typing import Optional

from gui.command.command import Command
from util.constants import ATTR_IMAGE_URL, ATTR_IMAGE_DATA, CMD_SET_IMAGE
from util.i18n import tr


class ImageWidgetCommand(Command):
    """Dat anh moi (duong dan file) hoac go anh (new_path=None) cho ImageWidget."""

    def __init__(self, widget, new_path: Optional[str] = None):
        desc = f"{tr('cmd.set_image', CMD_SET_IMAGE)}: {getattr(widget, 'name', widget.__class__.__name__)}"
        super().__init__(description=desc)
        self.widget = widget
        self.new_url = new_path
        # Trang thai cu (phuc vu undo).
        model = getattr(widget, "model", None)
        self.old_url = model.get(ATTR_IMAGE_URL) if model is not None else None
        self.old_data = model.get(ATTR_IMAGE_DATA) if model is not None else None

    def _apply(self, url, data) -> bool:
        w = self.widget
        if hasattr(w, "clear_image"):
            w.clear_image()
        if data:
            w.set_embedded_image(str(data))
        elif url:
            w.set_image_file(str(url))
        w.update()
        if w.scene():
            w.scene().update()
        return True

    def do_it(self) -> bool:
        return self._apply(self.new_url, None)

    def undo_it(self) -> bool:
        return self._apply(self.old_url, self.old_data)
