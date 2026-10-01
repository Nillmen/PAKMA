"""
Ánh xạ từ PropertyDialogSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Lớp cơ sở trừu tượng cho mọi Tab thuộc tính trong hộp thoại PropertyDialog đa tab.
"""
from typing import Optional, TYPE_CHECKING
from PyQt6.QtWidgets import QWidget, QGroupBox, QLayout, QVBoxLayout
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt

from util.constants import ATTR_SCRIPT_SUFFIX

if TYPE_CHECKING:
    from gui.dlg.property_dialog import PropertyDialog
    from model.widget_model import WidgetModel


class PropertyDialogSheet(QWidget):
    """
    Lớp cơ sở trừu tượng cho các Tab thuộc tính (Property Sheets).
    Ánh xạ 1:1 từ PropertyDialogSheet.java.
    """
    SCRIPT_SUFFIX = ATTR_SCRIPT_SUFFIX

    def __init__(self, owner: Optional['PropertyDialog'] = None, title: str = "", icon: Optional[QIcon] = None, parent=None):
        super().__init__(parent or owner)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.owner = owner
        self.title = title
        self.icon = icon

    def get_owner(self) -> Optional['PropertyDialog']:
        return self.owner

    def get_title(self) -> str:
        return self.title

    def get_icon(self) -> Optional[QIcon]:
        return self.icon

    def sheet_enter(self) -> bool:
        """Được gọi khi người dùng chuyển sang Tab này."""
        return True

    def sheet_leave(self) -> bool:
        """Được gọi khi người dùng rời khỏi Tab này."""
        return True

    def get_input_assistance(self) -> Optional[QWidget]:
        """Trả về cửa sổ trợ giúp nhập liệu toán học / cú pháp nếu có."""
        return None

    def load_properties(self, model: 'WidgetModel'):
        """Đọc và nạp các giá trị thuộc tính từ WidgetModel vào giao diện."""
        pass

    def save_properties(self, model: 'WidgetModel'):
        """Lưu lại các giá trị từ giao diện vào WidgetModel."""
        pass

    def create_sub_panel(self, text: str, layout: Optional[QLayout] = None) -> QGroupBox:
        """Tạo khung viền QGroupBox chuẩn có tiêu đề (ánh xạ createSubPanel)."""
        box = QGroupBox(text, self)
        if layout is not None:
            box.setLayout(layout)
        return box
