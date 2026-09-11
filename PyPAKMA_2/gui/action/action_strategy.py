"""
Ánh xạ từ ActionStrategy.java trong de.uniwuerzburg.physik.pakma.gui.action.
Định nghĩa giao diện cơ sở cho toàn bộ các Hành động (Actions) kích hoạt từ Menu, Toolbar hoặc Phím tắt.
"""
from typing import Optional, Callable
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtCore import QObject
from util.resource_manager import get_icon


class ActionStrategy(QAction):
    """
    Lớp cơ sở cho các hành động giao diện (Ánh xạ từ ActionStrategy.java).
    Kế thừa QAction của PyQt6, tự động tích hợp:
      - Quản lý icon từ resource_manager và phím tắt Shortcuts.
      - Tự động định tuyến tín hiệu triggered -> execute().
      - Truy xuất ngữ cảnh động WidgetPanel & CommandProcessor của Tab đang hoạt động.
    """
    def __init__(self, text: str = "", parent: Optional[QObject] = None,
                 icon_name: Optional[str] = None, shortcut: Optional[str] = None,
                 panel_provider: Optional[Callable] = None):
        super().__init__(text, parent)
        self.panel_provider = panel_provider

        if icon_name:
            self.setIcon(get_icon(icon_name))

        if shortcut:
            self.setShortcut(QKeySequence(shortcut))

        self.triggered.connect(self.execute)

    def set_panel_provider(self, provider: Callable):
        """Thiết lập hàm cung cấp WidgetPanel của Tab đang hoạt động."""
        self.panel_provider = provider

    def get_panel(self):
        """Lấy WidgetPanel của Tab hiện tại thông qua panel_provider hoặc cấu trúc cha."""
        if callable(self.panel_provider):
            return self.panel_provider()
        if self.panel_provider is not None:
            return self.panel_provider

        parent = self.parent()
        if parent:
            if hasattr(parent, "get_current_panel"):
                return parent.get_current_panel()
            if hasattr(parent, "panel"):
                return parent.panel
            if hasattr(parent, "scene"):
                return parent.scene()
        return None

    def get_command_processor(self):
        """Lấy CommandProcessor liên kết với panel hiện tại."""
        panel = self.get_panel()
        if panel and hasattr(panel, "command_processor"):
            return panel.command_processor
        return None

    def execute(self):
        """Thực thi logic chính của Action. Các lớp con ghi đè phương thức này."""
        pass
