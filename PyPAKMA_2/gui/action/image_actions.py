"""
Ánh xạ từ ChangeImageAction.java & RemoveImageAction.java (gui.action).

- ChangeImageAction: chon mot file anh (jpg/jpeg/gif/png, guong bo loc cua
  Java 'Image files|jpg,jpeg,gif,png') roi ap len ImageWidget duoc chon qua
  ImageWidgetCommand (Undo/Redo duoc).
- RemoveImageAction: go anh (ImageWidgetCommand(m, null)).

Tac viec ap duoc vao widget thanh `apply_to_widgets` (static) de test headless
khong can mo QFileDialog.
"""
from typing import Optional, Callable, List

from PyQt6.QtWidgets import QFileDialog
from PyQt6.QtCore import QObject

from gui.action.action_strategy import ActionStrategy
from gui.command.image_widget_cmd import ImageWidgetCommand
from util.constants import ACTION_CHANGE_IMAGE, ACTION_REMOVE_IMAGE
from util.i18n import tr

# Bo loc file anh (guong JPAKMA ChangeImageAction).
IMAGE_FILE_FILTER = "Image files (*.jpg *.jpeg *.gif *.png);;All files (*)"


def _is_image_widget(w) -> bool:
    return hasattr(w, "set_image_file") and hasattr(w, "clear_image")


class ImageActionBase(ActionStrategy):
    """Nhung hanh dong tac dong anh len ImageWidget dang chon."""

    def _selected_image_widgets(self) -> List:
        panel = self.get_panel()
        if not panel:
            return []
        return [it for it in panel.selectedItems() if _is_image_widget(it)]

    def _run_command(self, widgets: List, path: Optional[str]) -> None:
        processor = self.get_command_processor()
        for w in widgets:
            cmd = ImageWidgetCommand(w, path)
            if processor:
                processor.execute(cmd)
            else:
                cmd.execute(None)


class ChangeImageAction(ImageActionBase):
    """Chon file anh va ap len ImageWidget duoc chon (ChangeImageAction.java)."""

    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=ACTION_CHANGE_IMAGE, parent=parent, panel_provider=panel_provider)

    def execute(self):
        widgets = self._selected_image_widgets()
        if not widgets:
            return
        parent_widget = None
        panel = self.get_panel()
        if panel and panel.views():
            parent_widget = panel.views()[0]
        path, _ = QFileDialog.getOpenFileName(
            parent_widget, tr("action.change_image", ACTION_CHANGE_IMAGE),
            "", IMAGE_FILE_FILTER)
        if path:
            self._run_command(widgets, path)


class RemoveImageAction(ImageActionBase):
    """Gỡ ảnh khỏi ImageWidget được chọn (RemoveImageAction.java)."""

    def __init__(self, parent: Optional[QObject] = None, panel_provider: Optional[Callable] = None):
        super().__init__(text=ACTION_REMOVE_IMAGE, parent=parent, panel_provider=panel_provider)

    def execute(self):
        widgets = self._selected_image_widgets()
        if widgets:
            self._run_command(widgets, None)
