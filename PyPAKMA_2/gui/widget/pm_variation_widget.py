"""
Ánh xạ từ PMVariationWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Thẻ Biến thiên - Đồ họa: Khối hàm bên trái nối 2 đường hội tụ sang khối biến thiên bên phải.
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import QRectF, QPointF
from PyQt6.QtGui import QPainter, QBrush, QPen

from gui.widget.pm_widget import PMWidget
from gui.dlg.pm_variation_dialog import PMVariationDialog
from util.constants import (
    Icons, PM_PREFIX_VARIATION, PM_VARIATION_WIDTH, PM_VARIATION_HEIGHT
)


class PMVariationWidget(PMWidget):
    """
    Thẻ Biến thiên - Ánh xạ từ PMVariationWidget.java.
    Đồ họa: Khối hàm bên trái nối 2 đường hội tụ sang khối biến thiên bên phải.
    """
    PREFIX = PM_PREFIX_VARIATION
    DIALOG_CLASS = PMVariationDialog
    JAVA_CLASS = "de.uniwuerzburg.physik.pakma.gui.widget.PMVariationWidget"

    def __init__(self, name: str = f"{PM_PREFIX_VARIATION}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_VARIATION,
                         width=PM_VARIATION_WIDTH, height=PM_VARIATION_HEIGHT, parent=parent)

    def get_preferred_size(self, size_idx: int) -> tuple[float, float]:
        """Kích thước chuẩn khối biến thiên theo symbolSize: 0 -> 63x24, 1 -> 95x36, 2 -> 143x54."""
        if size_idx == 1:
            return (95.0, 36.0)
        elif size_idx == 2:
            return (143.0, 54.0)
        return (63.0, 24.0)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()
        w = r.width()
        h = r.height()

        # Thuật toán chuẩn từ PMVariationWidget.java
        w_fg = 4.0 * w / 7
        x_fg = r.left() + self.border_width / 2
        y_fg = r.top() + self.border_width / 2
        width_fg = w_fg - self.border_width - 1
        height_fg = h - self.border_width - 1
        x_seg = x_fg + width_fg * 0.8

        height_dg = 2.0 * h / 3 - self.border_width - 1
        width_dg = height_dg
        x_dg = r.right() - width_dg - self.border_width
        y_dg = r.top() + (h - height_dg) / 2

        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))

        # Hộp chức năng bên trái
        painter.drawRect(QRectF(x_fg, y_fg, width_fg, height_fg))
        painter.drawLine(QPointF(x_seg, y_fg), QPointF(x_seg, y_fg + height_fg))

        # 2 đường thẳng hội tụ
        painter.drawLine(QPointF(x_fg + width_fg, y_dg), QPointF(x_dg, r.center().y()))
        painter.drawLine(QPointF(x_fg + width_fg, r.bottom() - (y_dg - r.top())), QPointF(x_dg, r.center().y()))

        # Hộp biến thiên bên phải
        painter.drawRect(QRectF(x_dg, y_dg, width_dg, height_dg))

        self.draw_terminals(painter, has_input=True, has_output=True)
        self.draw_selection(painter)
        painter.restore()
