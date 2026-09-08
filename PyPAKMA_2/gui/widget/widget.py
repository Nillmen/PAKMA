"""
Ánh xạ từ Widget.java.
Lớp cơ sở cho toàn bộ các đối tượng đồ họa (Widgets) hiển thị trên Canvas.
Kế thừa QGraphicsItem để tận dụng tối đa khả năng tăng tốc phần cứng C++ của Qt.
"""
from PyQt6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget, QMenu
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPixmap

from util.resource_manager import get_icon, get_image_path
from util.constants import (
    WIDGET_ICON_WIDTH, WIDGET_ICON_HEIGHT, WIDGET_PADDING,
    WIDGET_LABEL_HEIGHT, WIDGET_MIN_WIDTH,
    WIDGET_LABEL_FONT_FAMILY, WIDGET_LABEL_FONT_SIZE, WIDGET_LABEL_COLOR,
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA
)


class Widget(QGraphicsItem):
    """
    Lớp cơ sở cho mọi Widget trên màn hình (Ánh xạ từ Widget.java).
    Hỗ trợ:
      - Tự động di chuyển (ItemIsMovable) và chọn (ItemIsSelectable).
      - Vẽ Icon và nhãn tên (Label) tự động căn giữa.
      - Hiển thị viền khung chọn chuẩn xác khi nhấp chuột.
      - Tự động cập nhật các đường dây ConnectionWidget kết nối khi di chuyển.
    """
    ICON_WIDTH = WIDGET_ICON_WIDTH
    ICON_HEIGHT = WIDGET_ICON_HEIGHT
    PADDING = WIDGET_PADDING
    LABEL_HEIGHT = WIDGET_LABEL_HEIGHT

    def __init__(self, name: str = "widget", icon_id: str = None, parent=None):
        super().__init__(parent)
        self.name = name
        self.icon_id = icon_id
        self._pixmap = None
        
        # Danh sách các mũi tên ConnectionWidget đang cắm vào/ra khỏi widget này
        self.connected_arrows = []

        # Thiết lập các cờ đồ họa cốt lõi của Qt
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setAcceptHoverEvents(True)

    @property
    def pixmap(self) -> QPixmap:
        """Nạp và cache ảnh QPixmap để vẽ hiệu năng cao."""
        if self._pixmap is None and self.icon_id:
            full_path = get_image_path(self.icon_id)
            self._pixmap = QPixmap(full_path)
        return self._pixmap

    def boundingRect(self) -> QRectF:
        """Khu vực bao quanh bao gồm cả icon và nhãn tên."""
        w = max(self.ICON_WIDTH + self.PADDING * 2, WIDGET_MIN_WIDTH)
        h = self.ICON_HEIGHT + self.LABEL_HEIGHT + self.PADDING * 2
        return QRectF(-w / 2, -h / 2, w, h)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        """Vẽ Icon, nhãn tên và viền chọn (Selection Box)."""
        rect = self.boundingRect()

        # 1. Vẽ khung chọn khi được Click (Selection highlight)
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.5, Qt.PenStyle.DashLine))
            fill_color = QColor(COLOR_SELECTION_FILL)
            fill_color.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(fill_color))
            painter.drawRoundedRect(rect.adjusted(1, 1, -1, -1), 3, 3)

        # 2. Vẽ Icon ở nửa trên
        pm = self.pixmap
        if pm and not pm.isNull():
            icon_x = -pm.width() / 2
            icon_y = rect.top() + self.PADDING
            painter.drawPixmap(int(icon_x), int(icon_y), pm)
        else:
            # Fallback nếu không có icon: vẽ hộp hình chữ nhật nhỏ
            painter.setPen(QPen(Qt.GlobalColor.black, 1))
            painter.setBrush(QBrush(QColor(220, 220, 220)))
            painter.drawRect(-12, int(rect.top() + self.PADDING), 24, 24)

        # 3. Vẽ nhãn tên (Label) ở nửa dưới
        painter.setPen(QPen(QColor(WIDGET_LABEL_COLOR)))
        font = QFont(WIDGET_LABEL_FONT_FAMILY, WIDGET_LABEL_FONT_SIZE, QFont.Weight.Bold)
        painter.setFont(font)
        text_rect = QRectF(rect.left(), rect.bottom() - self.LABEL_HEIGHT - 2,
                           rect.width(), self.LABEL_HEIGHT)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, self.name)

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value):
        """Khi tọa độ Widget thay đổi -> tự động cập nhật các mũi tên kết nối."""
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange and self.scene():
            for arrow in self.connected_arrows:
                arrow.update_position()
        return super().itemChange(change, value)

    def add_arrow(self, arrow):
        """Đăng ký một mũi tên kết nối."""
        if arrow not in self.connected_arrows:
            self.connected_arrows.append(arrow)

    def remove_arrow(self, arrow):
        """Hủy đăng ký mũi tên khi bị xóa."""
        if arrow in self.connected_arrows:
            self.connected_arrows.remove(arrow)

    def mouseDoubleClickEvent(self, event):
        """Sự kiện nhấp đúp chuột -> Mở hộp thoại Properties."""
        self.open_properties_dialog()
        super().mouseDoubleClickEvent(event)

    def open_properties_dialog(self):
        """Mở hộp thoại thuộc tính chuyên biệt cho Widget."""
        dialog_cls = getattr(self, "DIALOG_CLASS", None)
        if dialog_cls:
            parent_view = None
            if self.scene() and self.scene().views():
                parent_view = self.scene().views()[0]
            dlg = dialog_cls(self, parent=parent_view)
            dlg.exec()
        else:
            print(f"[Widget] Chưa có hộp thoại thuộc tính cho: {self.name}")

    def contextMenuEvent(self, event):
        """Menu ngữ cảnh khi nhấp chuột phải vào Widget."""
        menu = QMenu()
        act_props = menu.addAction("Properties...")
        menu.addSeparator()
        act_del = menu.addAction("Delete")

        chosen = menu.exec(event.screenPos())
        if chosen == act_props:
            self.open_properties_dialog()
        elif chosen == act_del:
            if self.scene() and hasattr(self.scene(), "delete_selected"):
                self.setSelected(True)
                self.scene().delete_selected()
        event.accept()


# Bí danh tương thích ngược
BaseWidget = Widget
