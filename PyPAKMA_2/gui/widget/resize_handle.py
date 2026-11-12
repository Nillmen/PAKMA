"""
Điểm neo co giãn kích thước (ResizeHandle & HandlePosition).
Ánh xạ từ ResizeModifier.java trong JPAKMA.
Cung cấp 8 điểm neo co giãn kích thước hình chữ nhật nhỏ tại các vị trí biên/góc của Widget.
"""
from typing import TYPE_CHECKING
from PyQt6.QtWidgets import QGraphicsRectItem, QGraphicsItem
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QColor, QPen, QBrush, QCursor

from util.constants import (
    RESIZE_HANDLE_SIZE, COLOR_HANDLE_FILL, COLOR_HANDLE_BORDER, HANDLE_BORDER_WIDTH
)

if TYPE_CHECKING:
    from gui.widget.widget import Widget


class HandlePosition:
    """Vị trí của 8 điểm neo co giãn kích thước (Ánh xạ từ ResizeModifier)."""
    TOP_LEFT = 0
    TOP = 1
    TOP_RIGHT = 2
    RIGHT = 3
    BOTTOM_RIGHT = 4
    BOTTOM = 5
    BOTTOM_LEFT = 6
    LEFT = 7


# Toan bo 8 diem neo (4 goc + 4 giua canh) - mac dinh cho widget hop/pich thuoc.
ALL_HANDLES = (HandlePosition.TOP_LEFT, HandlePosition.TOP, HandlePosition.TOP_RIGHT,
               HandlePosition.RIGHT, HandlePosition.BOTTOM_RIGHT, HandlePosition.BOTTOM,
               HandlePosition.BOTTOM_LEFT, HandlePosition.LEFT)

# 2 goc doi (cheo nhau) - khop PAKMA Delphi: hinh hop keo gian bang 2 goc (relem.pas
# s_sR/e_sR), va JPAKMA ResizeModifier.java chi ve 4 goc (khong co giua canh).
TWO_CORNER_HANDLES = (HandlePosition.TOP_LEFT, HandlePosition.BOTTOM_RIGHT)

# 4 goc - danh cho cac doi tuong can giu ti le dong deu / khong can diem neo giua canh (vd: ClockWidget).
FOUR_CORNER_HANDLES = (HandlePosition.TOP_LEFT, HandlePosition.TOP_RIGHT,
                       HandlePosition.BOTTOM_RIGHT, HandlePosition.BOTTOM_LEFT)

# 4 diem tren vanh tiep xuc (tren, phai, duoi, trai) - danh cho OvalWidget / Elip
# giup cac diem neo nam truc tiep tren duong cong bien, khong bi lo lung o ngoai khoang khong.
CARDINAL_HANDLES = (HandlePosition.TOP, HandlePosition.RIGHT,
                    HandlePosition.BOTTOM, HandlePosition.LEFT)


class ResizeHandle(QGraphicsRectItem):
    """
    Điểm neo co giãn kích thước hình chữ nhật nhỏ tại 8 vị trí biên/góc của Widget.
    Ánh xạ từ ResizeModifier.java (HANDLE_WIDTH, HANDLE_HEIGHT, getHotSpot).
    """
    def __init__(self, position: int, parent: "Widget"):
        size = RESIZE_HANDLE_SIZE
        super().__init__(-size / 2, -size / 2, size, size, parent)
        self.position = position
        self.parent_widget: "Widget" = parent

        self.setBrush(QBrush(QColor(COLOR_HANDLE_FILL)))
        self.setPen(QPen(QColor(COLOR_HANDLE_BORDER), HANDLE_BORDER_WIDTH))
        self.setZValue(100)
        self.setAcceptHoverEvents(True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
        self._set_cursor()

    def _set_cursor(self):
        """Thiết lập con trỏ chuột định hướng thông minh tương ứng với từng góc/cạnh."""
        cursors = {
            HandlePosition.TOP_LEFT: Qt.CursorShape.SizeFDiagCursor,
            HandlePosition.TOP: Qt.CursorShape.SizeVerCursor,
            HandlePosition.TOP_RIGHT: Qt.CursorShape.SizeBDiagCursor,
            HandlePosition.RIGHT: Qt.CursorShape.SizeHorCursor,
            HandlePosition.BOTTOM_RIGHT: Qt.CursorShape.SizeFDiagCursor,
            HandlePosition.BOTTOM: Qt.CursorShape.SizeVerCursor,
            HandlePosition.BOTTOM_LEFT: Qt.CursorShape.SizeBDiagCursor,
            HandlePosition.LEFT: Qt.CursorShape.SizeHorCursor,
        }
        self.setCursor(QCursor(cursors.get(self.position, Qt.CursorShape.ArrowCursor)))

    def update_handle_pos(self, rect: QRectF):
        """Cập nhật tọa độ của điểm neo theo biên của Widget cha."""
        x, y, w, h = rect.x(), rect.y(), rect.width(), rect.height()
        positions = {
            HandlePosition.TOP_LEFT: (x, y),
            HandlePosition.TOP: (x + w / 2, y),
            HandlePosition.TOP_RIGHT: (x + w, y),
            HandlePosition.RIGHT: (x + w, y + h / 2),
            HandlePosition.BOTTOM_RIGHT: (x + w, y + h),
            HandlePosition.BOTTOM: (x + w / 2, y + h),
            HandlePosition.BOTTOM_LEFT: (x, y + h),
            HandlePosition.LEFT: (x, y + h / 2),
        }
        pos = positions.get(self.position, (0.0, 0.0))
        self.setPos(pos[0], pos[1])

    def mousePressEvent(self, event):
        """Bắt đầu thao tác kéo thả co giãn kích thước."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.parent_widget.start_resizing(self.position, event.scenePos())
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        """Cập nhật kích thước mới khi đang kéo rê chuột trên điểm neo."""
        self.parent_widget.continue_resizing(self.position, event.scenePos())
        event.accept()

    def mouseReleaseEvent(self, event):
        """Kết thúc thao tác co giãn kích thước."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.parent_widget.end_resizing()
            event.accept()
        else:
            super().mouseReleaseEvent(event)
