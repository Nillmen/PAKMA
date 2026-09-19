"""
Khung xem trước màu sắc hiển thị cả nền, viền và độ trong suốt (Checkerboard alpha).
Phục vụ các hộp thoại chọn màu và thuộc tính đồ họa.
"""
from PyQt6.QtWidgets import QFrame
from PyQt6.QtGui import QColor, QPainter
from util.constants import (
    COLOR_TEXT_WHITE, COLOR_TEXT_BLACK, COLOR_CHECKER_LIGHT, COLOR_CHECKER_DARK
)


class ColorPreviewWidget(QFrame):
    """Khung xem trước màu sắc hiển thị cả nền, viền và độ trong suốt (Checkerboard alpha)."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("colorPreviewFrame")
        self.setFixedHeight(36)
        self.fill_color = QColor(COLOR_TEXT_WHITE)
        self.border_color = QColor(COLOR_TEXT_BLACK)

    def set_colors(self, fill: QColor, border: QColor):
        self.fill_color = fill
        self.border_color = border
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        r = self.rect()

        # Vẽ nền bàn cờ caro (Checkerboard) tượng trưng cho Alpha
        grid = 6
        for y in range(0, r.height(), grid):
            for x in range(0, r.width(), grid):
                col = QColor(COLOR_CHECKER_LIGHT) if ((x // grid) + (y // grid)) % 2 == 0 else QColor(COLOR_CHECKER_DARK)
                painter.fillRect(x, y, grid, grid, col)

        # Tô màu và viền
        painter.setBrush(self.fill_color)
        painter.setPen(self.border_color)
        painter.drawRect(r)
