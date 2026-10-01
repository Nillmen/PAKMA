"""
Ánh xạ từ PMCumulateWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Thẻ Tích phân / Tích lũy - Đồ họa: Khối hình xilanh tích phân gồm hộp lồng nhau, ống bơm (spritze) và ký hiệu ∫.
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QBrush, QPen, QColor, QFont, QPolygonF

from gui.widget.pm_widget import PMWidget
from gui.dlg.pm_cumulate_dialog import PMCumulateDialog
from util.constants import (
    Icons, PM_PREFIX_ACCUMULATE, PM_CUMULATE_WIDTH, PM_CUMULATE_HEIGHT,
    DEFAULT_ACCUMULATE_INITIAL, LABEL_COLOR_TEXT
)


class PMCumulateWidget(PMWidget):
    """
    Thẻ Tích phân / Tích lũy - Ánh xạ từ PMCumulateWidget.java.
    Đồ họa: Khối hình xilanh tích phân gồm hộp lồng nhau và ống bơm (spritze polygon) cùng ký hiệu ∫.
    """
    PREFIX = PM_PREFIX_ACCUMULATE
    DIALOG_CLASS = PMCumulateDialog
    JAVA_CLASS = "de.uniwuerzburg.physik.pakma.gui.widget.PMCumulateWidget"

    def __init__(self, name: str = f"{PM_PREFIX_ACCUMULATE}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_ACCUMULATE,
                         width=PM_CUMULATE_WIDTH, height=PM_CUMULATE_HEIGHT, parent=parent)
        if getattr(self, "initial_value", None) is None:
            self.initial_value = DEFAULT_ACCUMULATE_INITIAL

    def get_preferred_size(self, size_idx: int) -> tuple[float, float]:
        """Kích thước chuẩn khối tích phân theo symbolSize: 0 -> 68x36, 1 -> 102x54, 2 -> 153x81."""
        if size_idx == 1:
            return (102.0, 54.0)
        elif size_idx == 2:
            return (153.0, 81.0)
        return (68.0, 36.0)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()
        w = r.width()
        h = r.height()

        # Thuật toán tính kích thước xilanh chuẩn 1:1 từ PMCumulateWidget.java
        box_size = h - self.border_width - 1
        x_outer = r.right() - box_size - 1
        y_outer = r.top() + 1
        y_inner = y_outer + h / 6
        inner_size = h - 2 * (h / 6)
        x_inner = x_outer + (box_size - inner_size) / 2
        mid_y = r.center().y()

        spritze = QPolygonF([
            QPointF(r.left() + 2, mid_y - 0.22 * h),
            QPointF(x_outer + 0.05 * w, mid_y - 0.22 * h),
            QPointF(x_inner + 0.10 * w, mid_y),
            QPointF(x_outer + 0.05 * w, mid_y + 0.22 * h),
            QPointF(r.left() + 2, mid_y + 0.22 * h),
        ])

        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))

        # Vẽ 2 khối hộp bên phải
        painter.drawRect(QRectF(x_outer, y_outer, box_size, box_size))
        painter.drawRect(QRectF(x_inner, y_inner, inner_size, inner_size))

        # Vẽ hình ống tiêm / xilanh tích phân bên trái
        painter.drawPolygon(spritze)

        # In ký hiệu tích phân ∫ trong khoang nhỏ
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.setPen(QPen(QColor(LABEL_COLOR_TEXT)))
        painter.drawText(QRectF(x_inner, y_inner, inner_size, inner_size), Qt.AlignmentFlag.AlignCenter, "∫")

        self.draw_terminals(painter, has_input=True, has_output=True)
        self.draw_selection(painter)
        painter.restore()
