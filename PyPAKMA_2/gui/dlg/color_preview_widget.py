"""
Khung xem trước màu sắc hiển thị cả nền, viền và độ trong suốt (Checkerboard alpha).
Phục vụ các hộp thoại chọn màu và thuộc tính đồ họa.
"""
from typing import List, Optional

from PyQt6.QtWidgets import QFrame
from PyQt6.QtGui import QColor, QPainter, QPen, QPainterPath
from PyQt6.QtCore import Qt, QRectF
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
        painter.end()


class ShapePreviewWidget(QFrame):
    """Xem trước HÌNH THẬT với đủ thuộc tính: màu tô, độ trong suốt,
    màu viền, độ dày nét, kiểu nét (dash) và tô/rỗng.

    Dùng ở tab Display: mọi chỉnh sửa phía trên thấy ngay kết quả.
    """

    def __init__(self, parent=None, shape: str = "rect"):
        super().__init__(parent)
        self.setObjectName("shapePreviewFrame")
        self.setMinimumHeight(64)
        self.fill_color = QColor(COLOR_TEXT_WHITE)
        self.border_color = QColor(COLOR_TEXT_BLACK)
        self.border_width = 1.0
        self.dash_pattern: List[float] = []
        self.filled = True
        self._shape = shape if shape in ("rect", "oval") else "rect"

    def set_state(self, fill: QColor, border: QColor, width: float = 1.0,
                  dash_pattern: Optional[List[float]] = None,
                  filled: bool = True, shape: Optional[str] = None):
        """Cập nhật toàn bộ trạng thái xem trước trong một lần gọi."""
        self.fill_color = fill
        self.border_color = border
        self.border_width = float(width)
        self.dash_pattern = list(dash_pattern or [])
        self.filled = bool(filled)
        if shape in ("rect", "oval"):
            self._shape = shape
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = self.rect()

        # Nen phang: ben ngoai hinh khong ve caro (caro sat mep hinh trong
        # nhu net dut, de gay nham voi kieu net dang chon).
        painter.fillRect(r, QColor(COLOR_CHECKER_LIGHT))

        margin = 6.0 + self.border_width / 2.0
        body = r.adjusted(int(margin), int(margin), -int(margin), -int(margin))
        if body.width() <= 0 or body.height() <= 0:
            painter.end()
            return

        path = QPainterPath()
        body_f = QRectF(body)
        if self._shape == "oval":
            path.addEllipse(body_f)
        else:
            path.addRect(body_f)

        # Caro chi hien BEN TRONG hinh -> thay do trong suot cua mau to.
        painter.save()
        painter.setClipPath(path)
        grid = 6
        for y in range(0, r.height(), grid):
            for x in range(0, r.width(), grid):
                col = (QColor(COLOR_CHECKER_LIGHT)
                       if ((x // grid) + (y // grid)) % 2 == 0
                       else QColor(COLOR_CHECKER_DARK))
                painter.fillRect(x, y, grid, grid, col)
        painter.restore()

        painter.setBrush(self.fill_color if self.filled else Qt.BrushStyle.NoBrush)
        if self.border_width > 0:
            pen = QPen(self.border_color, self.border_width)
            if self.dash_pattern:
                pen.setDashPattern(self.dash_pattern)
            painter.setPen(pen)
        else:
            painter.setPen(Qt.PenStyle.NoPen)

        painter.drawPath(path)
        painter.end()
