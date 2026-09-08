"""
Ánh xạ từ ArrowWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (fatarrow.gif).
Mũi tên khối bản to với thân dày đa giác khối và đầu mũi tên lớn.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPolygonF

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD,
    SHAPE_PREFIX_ARROW, ARROW_DEFAULT_WIDTH, ARROW_DEFAULT_HEIGHT,
    ARROW_SHAPE_COLOR_FILL, ARROW_SHAPE_COLOR_BORDER, ARROW_SHAPE_BORDER_WIDTH,
    ARROW_HEAD_MAX_LEN
)


class ArrowWidget(Widget):
    """
    Mũi tên khối bản to (Ánh xạ từ ArrowWidget.java / fatarrow.gif).
    Thân dày hình đa giác khối và đầu mũi tên lớn.
    """
    PREFIX = SHAPE_PREFIX_ARROW

    def __init__(self, name: str = f"{SHAPE_PREFIX_ARROW}1", parent=None,
                 width: float = ARROW_DEFAULT_WIDTH, height: float = ARROW_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True

        self.fill_color = QColor(ARROW_SHAPE_COLOR_FILL)
        self.border_color = QColor(ARROW_SHAPE_COLOR_BORDER)
        self.border_width = ARROW_SHAPE_BORDER_WIDTH

        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Khung viền đứt đoạn khi được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(-1, -1, 1, 1), 3, 3)

        # 2. Tính toán tọa độ thân và mũi tên
        cy = r.center().y()
        stem_h2 = (r.height() * 0.36) / 2.0
        head_len = min(r.width() * 0.35, ARROW_HEAD_MAX_LEN)
        head_h2 = (r.height() * 0.85) / 2.0
        neck_x = r.right() - head_len

        poly = QPolygonF([
            QPointF(r.left(), cy - stem_h2),
            QPointF(neck_x, cy - stem_h2),
            QPointF(neck_x, cy - head_h2),
            QPointF(r.right(), cy),
            QPointF(neck_x, cy + head_h2),
            QPointF(neck_x, cy + stem_h2),
            QPointF(r.left(), cy + stem_h2),
        ])

        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width,
                            Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.drawPolygon(poly)

        # 3. Nhãn tên nằm bên trong thân mũi tên
        painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD, QFont.Weight.Bold))
        painter.setPen(QPen(Qt.GlobalColor.white))
        text_w = max(10.0, neck_x - r.left())
        text_rect = QRectF(r.left(), cy - stem_h2, text_w, stem_h2 * 2)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, self.name)

        painter.restore()
