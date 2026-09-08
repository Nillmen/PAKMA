"""
Ánh xạ từ ActionStrategy.java.
Định nghĩa giao diện cơ sở cho toàn bộ các Hành động (Actions) kích hoạt từ Menu, Toolbar hoặc Phím tắt.
"""
from PyQt6.QtGui import QAction
from PyQt6.QtCore import QObject


class ActionStrategy(QAction):
    """
    Lớp cơ sở cho các hành động giao diện (Ánh xạ từ ActionStrategy.java).
    Kế thừa QAction của PyQt6, tích hợp bộ xử lý ngữ cảnh và cập nhật trạng thái bật/tắt (enabled/disabled).
    """
    def __init__(self, text: str = "", parent: QObject = None):
        super().__init__(text, parent)

    def execute(self):
        """Thực thi logic chính của Action."""
        pass
