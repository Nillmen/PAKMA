"""
FormulaCompleterPopup: Menu IntelliSense nổi mini tu dong goi y nhom khi go @.
Ho tro kich hoat tuc thi khi go Trigger:
  - @ : Menu chon nhom (Bien / Ham / Doi tuong - tuy scope).
  - @v: Bien mo hinh tuong ung theo ngu canh (Variables).
  - @f: Cac ham toan hoc (Functions).
  - @o: Doi tuong tren scene (chi scope animation).
"""
from typing import List, Optional, Tuple
from PyQt6.QtWidgets import (
    QWidget, QFrame, QVBoxLayout, QListWidget, QListWidgetItem,
    QLabel, QGraphicsDropShadowEffect, QHBoxLayout, QApplication
)
from PyQt6.QtCore import Qt, pyqtSignal, QPoint, QRect
from PyQt6.QtGui import QColor, QFont


class CompleterItemWidget(QWidget):
    """Widget tùy biến hiển thị từng mục trong menu gợi ý với huy hiệu màu sắc."""
    def __init__(self, badge: str, badge_color: str, text: str, desc: str = "", parent: Optional[QWidget] = None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(6, 4, 6, 4)
        layout.setSpacing(8)

        # Badge: [fn] hoặc [var] hoặc [const]
        # Style tập trung trong resources/style/dialog.qss (objectName: completerBadge)
        # Màu nền badge là dữ liệu động -> thiết lập qua QPalette (không dùng inline CSS)
        lbl_badge = QLabel(badge, self)
        lbl_badge.setObjectName("completerBadge")
        palette = lbl_badge.palette()
        palette.setColor(lbl_badge.backgroundRole(), QColor(badge_color))
        lbl_badge.setPalette(palette)
        lbl_badge.setAutoFillBackground(True)
        layout.addWidget(lbl_badge)

        # Tên (Style: dialog.qss -> #completerText)
        lbl_text = QLabel(text, self)
        lbl_text.setObjectName("completerText")
        font = lbl_text.font()
        font.setBold(True)
        lbl_text.setFont(font)
        layout.addWidget(lbl_text)

        # Mô tả ngắn (Style: dialog.qss -> #completerDesc)
        if desc:
            lbl_desc = QLabel(desc, self)
            lbl_desc.setObjectName("completerDesc")
            layout.addWidget(lbl_desc)

        layout.addStretch()


class FormulaCompleterPopup(QFrame):
    """
    Cửa sổ popup gợi ý danh sách hàm và biến khi gõ @f, @v, @.
    """
    item_selected = pyqtSignal(str, bool)  # (selected_text, is_function)

    def __init__(self, parent: Optional[QWidget] = None):
        # Khong dung Qt.Popup: Popup grab toan bo ban phim/chuot, cup focus cua
        # o nhap lieu -> mat con tro nhap nham khi popup hien ra. Dung Tool
        # khong nhan focus de line edit giu nguyen focus + con tro nhap nham;
        # dieu huong Up/Down/Enter/Esc van di qua keyPressEvent cua line edit.
        super().__init__(
            parent,
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowDoesNotAcceptFocus,
        )
        self.setObjectName("formulaCompleterPopup")
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        # Styling: Tập trung trong resources/style/dialog.qss (selector QFrame#formulaCompleterPopup).
        # Bộ nạp dự phòng khi popup được mở độc lập trong môi trường kiểm thử.
        app = QApplication.instance()
        if app and not app.styleSheet():
            from util.resource_manager import load_stylesheet
            from util.constants import FILE_DIALOG_QSS
            dlg_css = load_stylesheet(FILE_DIALOG_QSS)
            if dlg_css:
                self.setStyleSheet(dlg_css)

        # Shadow effect
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 160))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(0)

        self.list_widget = QListWidget(self)
        # Khong duoc hut focus ve list khi click chon (giu focus cho line edit).
        self.list_widget.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.list_widget.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.list_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.list_widget.itemActivated.connect(self._on_item_activated)
        layout.addWidget(self.list_widget)

        self.all_items: List[Tuple[str, str, str, str, bool]] = []  # (badge, color, text, desc, is_func)
        self.setMinimumWidth(230)
        self.setMaximumHeight(200)

    def set_items(self, items: List[Tuple[str, str, str, str, bool]]):
        """
        Nạp danh sách items đầy đủ.
        Mỗi item: (badge, badge_color, text, desc, is_function)
        """
        self.all_items = items

    def filter_and_show(self, filter_prefix: str, pos: QPoint):
        """
        Lọc danh sách theo chuỗi tìm kiếm và hiển thị popup tại tọa độ pos.
        """
        self.list_widget.clear()
        query = filter_prefix.strip().lower()

        filtered = []
        for item in self.all_items:
            badge, color, text, desc, is_func = item
            if not query or query in text.lower():
                filtered.append(item)

        if not filtered:
            self.hide()
            return

        for badge, color, text, desc, is_func in filtered:
            list_item = QListWidgetItem(self.list_widget)
            list_item.setData(Qt.ItemDataRole.UserRole, (text, is_func))
            custom_widget = CompleterItemWidget(badge, color, text, desc)
            list_item.setSizeHint(custom_widget.sizeHint())
            self.list_widget.addItem(list_item)
            self.list_widget.setItemWidget(list_item, custom_widget)

        self.list_widget.setCurrentRow(0)

        # Tính toán chiều cao phù hợp
        count = self.list_widget.count()
        item_h = 32
        total_h = min(220, count * item_h + 10)
        self.resize(max(240, self.width()), total_h)

        self.move(pos)
        self.show()

    def select_current(self) -> bool:
        """Chọn mục hiện tại đang được đánh dấu (khi nhấn Enter/Tab)."""
        current_item = self.list_widget.currentItem()
        if current_item:
            self._on_item_activated(current_item)
            return True
        return False

    def select_next(self):
        """Di chuyển xuống dòng tiếp theo."""
        row = self.list_widget.currentRow()
        if row < self.list_widget.count() - 1:
            self.list_widget.setCurrentRow(row + 1)
        else:
            self.list_widget.setCurrentRow(0)

    def select_previous(self):
        """Di chuyển lên dòng trước đó."""
        row = self.list_widget.currentRow()
        if row > 0:
            self.list_widget.setCurrentRow(row - 1)
        else:
            self.list_widget.setCurrentRow(self.list_widget.count() - 1)

    def _on_item_activated(self, item: QListWidgetItem):
        data = item.data(Qt.ItemDataRole.UserRole)
        if data:
            text, is_func = data
            self.hide()
            self.item_selected.emit(text, is_func)
