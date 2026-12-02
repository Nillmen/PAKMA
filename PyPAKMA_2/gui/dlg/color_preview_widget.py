"""
Khung xem trước màu sắc hiển thị cả nền, viền và độ trong suốt (Checkerboard alpha).
Phục vụ các hộp thoại chọn màu và thuộc tính đồ họa.
"""
from typing import List, Optional

from PyQt6.QtWidgets import QFrame
from PyQt6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen, QPolygonF
from PyQt6.QtCore import Qt, QPointF, QRectF
from util.constants import (
    COLOR_TEXT_WHITE, COLOR_TEXT_BLACK, COLOR_CHECKER_LIGHT, COLOR_CHECKER_DARK,
    SHAPE_FONT_FAMILY, TEXT_DEFAULT_CONTENT,
)

SUPPORTED_PREVIEW_SHAPES = (
    "rect", "oval", "triangle", "arrow",
    "text", "line", "spring", "scale", "axes", "vector",
)


def _is_very_light(color: QColor) -> bool:
    """True nếu màu rất sáng (trắng / gần trắng) cần nền tương phản tối hơn để nhìn rõ."""
    if color is None or not color.isValid():
        return False
    luma = 0.299 * color.red() + 0.587 * color.green() + 0.114 * color.blue()
    return luma > 210.0


def _draw_checkerboard(painter: QPainter, r: QRectF, dark: bool = False, grid: int = 6):
    c1 = QColor(71, 85, 105) if dark else QColor(COLOR_CHECKER_LIGHT)
    c2 = QColor(51, 65, 85) if dark else QColor(COLOR_CHECKER_DARK)
    x0, y0 = int(r.left()), int(r.top())
    x1, y1 = int(r.right()) + 1, int(r.bottom()) + 1
    for y in range(y0, y1, grid):
        row_idx = (y - y0) // grid
        for x in range(x0, x1, grid):
            col_idx = (x - x0) // grid
            col = c1 if (row_idx + col_idx) % 2 == 0 else c2
            painter.fillRect(x, y, grid, grid, col)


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
    """Xem trước HÌNH THẬT với đủ thuộc tính: màu tô / màu chữ / màu nét, độ trong suốt,
    màu viền, độ dày nét, kiểu nét (dash) và tô/rỗng.

    Dùng ở tab Display: mọi chỉnh sửa phía trên thấy ngay kết quả khớp với Canvas.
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
        self._shape = shape if shape in SUPPORTED_PREVIEW_SHAPES else "rect"
        self.preview_text: str = TEXT_DEFAULT_CONTENT
        self.preview_bg: Optional[QColor] = None
        self.preview_font_family: str = SHAPE_FONT_FAMILY
        self.preview_bold: bool = False
        self.preview_italic: bool = False

    def set_state(self, fill: QColor, border: QColor, width: float = 1.0,
                  dash_pattern: Optional[List[float]] = None,
                  filled: bool = True, shape: Optional[str] = None,
                  preview_text: Optional[str] = None,
                  preview_bg: Optional[QColor] = None,
                  preview_font_family: Optional[str] = None,
                  preview_bold: bool = False,
                  preview_italic: bool = False):
        """Cập nhật toàn bộ trạng thái xem trước trong một lần gọi."""
        self.fill_color = fill
        self.border_color = border
        self.border_width = float(width)
        self.dash_pattern = list(dash_pattern or [])
        self.filled = bool(filled)
        if shape in SUPPORTED_PREVIEW_SHAPES:
            self._shape = shape
        if preview_text is not None:
            self.preview_text = preview_text
        self.preview_bg = QColor(preview_bg) if (isinstance(preview_bg, QColor) and preview_bg.isValid()) else None
        if preview_font_family:
            self.preview_font_family = preview_font_family
        self.preview_bold = bool(preview_bold)
        self.preview_italic = bool(preview_italic)
        self.update()

    def _make_border_pen(self, color: Optional[QColor] = None,
                         width: Optional[float] = None) -> QPen:
        pen = QPen(color if color is not None else self.border_color,
                   self.border_width if width is None else width)
        if self.dash_pattern:
            pen.setDashPattern(self.dash_pattern)
        return pen

    def _paint_canvas_backdrop(self, painter: QPainter, body_f: QRectF,
                               fg_color: QColor, explicit_bg: Optional[QColor] = None) -> bool:
        """Tô nền bên trong khung xem trước cho đối tượng chữ / nét / trục.
        Trả về True nếu đang dùng nền tối (để vẽ viền gợi ý phù hợp).
        """
        if explicit_bg is not None and explicit_bg.isValid():
            if explicit_bg.alpha() < 255:
                painter.save()
                painter.setClipRect(body_f)
                _draw_checkerboard(painter, body_f, dark=False)
                painter.restore()
            painter.fillRect(body_f, explicit_bg)
            return not _is_very_light(explicit_bg) and (
                0.299 * explicit_bg.red() + 0.587 * explicit_bg.green() + 0.114 * explicit_bg.blue() < 128.0
            )

        dark_bg = _is_very_light(fg_color)
        if fg_color.alpha() < 255:
            painter.save()
            painter.setClipRect(body_f)
            _draw_checkerboard(painter, body_f, dark=dark_bg)
            painter.restore()
        else:
            painter.fillRect(body_f, QColor(51, 65, 85) if dark_bg else QColor(255, 255, 255))
        return dark_bg

    def _paint_subtle_guide_or_border(self, painter: QPainter, body_f: QRectF, dark_bg: bool):
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if self.border_width > 0:
            painter.setPen(self._make_border_pen())
        else:
            guide = QColor(100, 116, 139) if dark_bg else QColor(226, 232, 240)
            painter.setPen(QPen(guide, 1.0))
        painter.drawRect(body_f)

    def _paint_text_preview(self, painter: QPainter, body_f: QRectF):
        dark_bg = self._paint_canvas_backdrop(painter, body_f, self.fill_color, self.preview_bg)
        self._paint_subtle_guide_or_border(painter, body_f, dark_bg)

        text_rect = body_f.adjusted(8.0, 4.0, -8.0, -4.0)
        sample = (self.preview_text or "").strip() or TEXT_DEFAULT_CONTENT
        font = QFont(self.preview_font_family or SHAPE_FONT_FAMILY, 13)
        font.setBold(self.preview_bold)
        font.setItalic(self.preview_italic)
        fm = QFontMetrics(font)
        avail_w = max(24.0, text_rect.width())
        size = 13
        while size > 9 and fm.horizontalAdvance(sample) > avail_w:
            size -= 1
            font.setPointSize(size)
            fm = QFontMetrics(font)
        elided = fm.elidedText(sample, Qt.TextElideMode.ElideRight, int(avail_w))

        painter.save()
        painter.setClipRect(text_rect)
        painter.setFont(font)
        painter.setPen(QPen(self.fill_color))
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, elided)
        painter.restore()

    def _paint_line_preview(self, painter: QPainter, body_f: QRectF):
        dark_bg = self._paint_canvas_backdrop(painter, body_f, self.fill_color)
        guide = QColor(100, 116, 139) if dark_bg else QColor(226, 232, 240)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(guide, 1.0))
        painter.drawRect(body_f)

        pen_w = max(1.0, self.border_width)
        pen = QPen(self.fill_color, pen_w, Qt.PenStyle.SolidLine,
                   Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        if self.dash_pattern:
            pen.setDashPattern(self.dash_pattern)
        cy = body_f.center().y()
        pad = 16.0
        painter.setPen(pen)
        painter.drawLine(QPointF(body_f.left() + pad, cy), QPointF(body_f.right() - pad, cy))

    def _paint_spring_preview(self, painter: QPainter, body_f: QRectF):
        dark_bg = self._paint_canvas_backdrop(painter, body_f, self.fill_color)
        guide = QColor(100, 116, 139) if dark_bg else QColor(226, 232, 240)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(guide, 1.0))
        painter.drawRect(body_f)

        pad = 16.0
        x0 = body_f.left() + pad
        x1 = body_f.right() - pad
        cy = body_f.center().y()
        span = max(20.0, x1 - x0)
        lead = min(14.0, span * 0.15)
        amp = min(12.0, body_f.height() * 0.30)
        coils = 6

        path = QPainterPath()
        path.moveTo(x0, cy)
        sx = x0 + lead
        path.lineTo(sx, cy)
        coil_span = max(8.0, span - 2.0 * lead)
        step = coil_span / (4.0 * coils)
        for i in range(coils):
            path.lineTo(sx + (4 * i + 1) * step, cy - amp)
            path.lineTo(sx + (4 * i + 3) * step, cy + amp)
        path.lineTo(x1 - lead, cy)
        path.lineTo(x1, cy)

        pen = QPen(self.fill_color, max(1.0, self.border_width), Qt.PenStyle.SolidLine,
                   Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        if self.dash_pattern:
            pen.setDashPattern(self.dash_pattern)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)

    def _paint_scale_preview(self, painter: QPainter, body_f: QRectF):
        dark_bg = self._paint_canvas_backdrop(painter, body_f, self.fill_color)
        guide = QColor(100, 116, 139) if dark_bg else QColor(226, 232, 240)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(guide, 1.0))
        painter.drawRect(body_f)

        pad = 16.0
        x0 = body_f.left() + pad
        x1 = body_f.right() - pad
        y_base = body_f.bottom() - 12.0

        base_pen = QPen(self.fill_color, max(1.0, self.border_width))
        if self.dash_pattern:
            base_pen.setDashPattern(self.dash_pattern)
        painter.setPen(base_pen)
        painter.drawLine(QPointF(x0, y_base), QPointF(x1, y_base))

        tick_col = QColor(self.border_color)
        tick_col.setAlpha(self.fill_color.alpha())
        major_h = min(16.0, body_f.height() * 0.38)
        minor_h = major_h * 0.55
        total = 10
        for i in range(total + 1):
            tx = x0 + (x1 - x0) * (i / float(total))
            is_major = (i % 2 == 0)
            painter.setPen(QPen(tick_col, 1.2 if is_major else 0.9))
            painter.drawLine(QPointF(tx, y_base), QPointF(tx, y_base - (major_h if is_major else minor_h)))

    def _paint_axes_preview(self, painter: QPainter, body_f: QRectF):
        dark_bg = self._paint_canvas_backdrop(painter, body_f, self.fill_color)
        self._paint_subtle_guide_or_border(painter, body_f, dark_bg)

        inner = body_f.adjusted(10.0, 6.0, -10.0, -6.0)
        cx = inner.center().x()
        cy = inner.center().y()
        pen = QPen(self.fill_color, 1.8, Qt.PenStyle.SolidLine,
                   Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        # Trục X và trục Y
        painter.drawLine(QPointF(inner.left(), cy), QPointF(inner.right(), cy))
        painter.drawLine(QPointF(cx, inner.bottom()), QPointF(cx, inner.top()))
        # Đầu mũi tên +X và +Y
        ah = 5.0
        painter.drawLine(QPointF(inner.right(), cy), QPointF(inner.right() - ah, cy - ah * 0.6))
        painter.drawLine(QPointF(inner.right(), cy), QPointF(inner.right() - ah, cy + ah * 0.6))
        painter.drawLine(QPointF(cx, inner.top()), QPointF(cx - ah * 0.6, inner.top() + ah))
        painter.drawLine(QPointF(cx, inner.top()), QPointF(cx + ah * 0.6, inner.top() + ah))

    def _paint_vector_preview(self, painter: QPainter, body_f: QRectF):
        dark_bg = self._paint_canvas_backdrop(painter, body_f, self.fill_color)
        guide = QColor(100, 116, 139) if dark_bg else QColor(226, 232, 240)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(guide, 1.0))
        painter.drawRect(body_f)

        pad = 18.0
        x0 = body_f.left() + pad
        x_tip = body_f.right() - pad
        cy = body_f.center().y()
        head_len = 13.0
        head_half = 6.5

        painter.setPen(QPen(self.fill_color, 2.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(QPointF(x0, cy), QPointF(max(x0, x_tip - head_len + 2.0), cy))

        head_col = QColor(self.border_color)
        head_col.setAlpha(self.fill_color.alpha())
        head = QPolygonF([
            QPointF(x_tip, cy),
            QPointF(x_tip - head_len, cy - head_half),
            QPointF(x_tip - head_len, cy + head_half),
        ])
        painter.setBrush(head_col)
        painter.setPen(QPen(head_col, 1.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.drawPolygon(head)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        r = self.rect()

        # Nen phang: ben ngoai hinh khong ve caro (caro sat mep hinh trong
        # nhu net dut, de gay nham voi kieu net dang chon).
        painter.fillRect(r, QColor(COLOR_CHECKER_LIGHT))

        margin = 6.0 + self.border_width / 2.0
        body = r.adjusted(int(margin), int(margin), -int(margin), -int(margin))
        if body.width() <= 0 or body.height() <= 0:
            painter.end()
            return

        body_f = QRectF(body)

        if self._shape == "text":
            self._paint_text_preview(painter, body_f)
            painter.end()
            return
        if self._shape == "line":
            self._paint_line_preview(painter, body_f)
            painter.end()
            return
        if self._shape == "spring":
            self._paint_spring_preview(painter, body_f)
            painter.end()
            return
        if self._shape == "scale":
            self._paint_scale_preview(painter, body_f)
            painter.end()
            return
        if self._shape == "axes":
            self._paint_axes_preview(painter, body_f)
            painter.end()
            return
        if self._shape == "vector":
            self._paint_vector_preview(painter, body_f)
            painter.end()
            return

        path = QPainterPath()
        if self._shape == "oval":
            path.addEllipse(body_f)
        elif self._shape == "triangle":
            tri_w = min(body_f.width(), body_f.height() * 2.2)
            cx = body_f.center().x()
            path.addPolygon(QPolygonF([
                QPointF(cx, body_f.top()),
                QPointF(cx + tri_w / 2.0, body_f.bottom()),
                QPointF(cx - tri_w / 2.0, body_f.bottom()),
            ]))
            path.closeSubpath()
        elif self._shape == "arrow":
            aw = min(body_f.width(), body_f.height() * 3.4)
            x0 = body_f.center().x() - aw / 2.0
            x1 = body_f.center().x() + aw / 2.0
            cy = body_f.center().y()
            shaft_h = body_f.height() * 0.44
            head_x = x0 + aw * 0.62
            path.addPolygon(QPolygonF([
                QPointF(x0, cy - shaft_h / 2.0),
                QPointF(head_x, cy - shaft_h / 2.0),
                QPointF(head_x, body_f.top()),
                QPointF(x1, cy),
                QPointF(head_x, body_f.bottom()),
                QPointF(head_x, cy + shaft_h / 2.0),
                QPointF(x0, cy + shaft_h / 2.0),
            ]))
            path.closeSubpath()
        else:
            path.addRect(body_f)

        # Caro chi hien BEN TRONG hinh -> thay do trong suot cua mau to.
        painter.save()
        painter.setClipPath(path)
        _draw_checkerboard(painter, QRectF(r), dark=False)
        painter.restore()

        painter.setBrush(self.fill_color if self.filled else Qt.BrushStyle.NoBrush)
        if self.border_width > 0:
            painter.setPen(self._make_border_pen())
        else:
            painter.setPen(Qt.PenStyle.NoPen)

        painter.drawPath(path)
        painter.end()
