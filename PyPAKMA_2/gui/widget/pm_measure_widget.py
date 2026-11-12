"""
Ánh xạ từ PMMeasureWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Thẻ Đo lường cảm biến - Đồ họa: Khối vuông viền xanh, thước đo và đồng hồ kim mini bên trong.
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QBrush, QPen, QFont

from gui.widget.pm_widget import PMWidget
from gui.dlg.pm_measure_dialog import PMMeasureDialog
from util.constants import (
    Icons, PM_PREFIX_MEASURE, PM_GENERIC_SIZE, APP_FONT_FAMILY
)


class PMMeasureWidget(PMWidget):
    """
    Thẻ Đo lường cảm biến - Ánh xạ từ PMMeasureWidget.java.
    Đồ họa: Khối vuông viền xanh, thước đo và đồng hồ kim mini bên trong, kèm chữ "mess".
    """
    PREFIX = PM_PREFIX_MEASURE
    DIALOG_CLASS = PMMeasureDialog
    JAVA_CLASS = "de.uniwuerzburg.physik.pakma.gui.widget.PMMeasureWidget"

    def __init__(self, name: str = f"{PM_PREFIX_MEASURE}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_MEASURE,
                         width=PM_GENERIC_SIZE, height=PM_GENERIC_SIZE, parent=parent)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()
        rw = r.width()
        rh = r.height()

        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawRect(r)

        # 1. Vẽ thước đo và vòng đồng hồ đo lường mini (chuẩn 1:1 từ PMMeasureWidget.java)
        painter.drawLine(QPointF(r.left() + 0.25 * rw, r.top() + 0.25 * rh),
                         QPointF(r.left() + 0.70 * rw, r.top() + 0.25 * rh))
        painter.drawEllipse(QRectF(r.left() + 0.50 * rw, r.top() + 0.25 * rh, 0.30 * rw, 0.30 * rh))

        # 2. Dòng chữ "mess" chuẩn theo PMMeasureWidget.java và icon pm_measure.gif
        font_size = max(6, int(rw * 0.24))
        painter.setFont(QFont(APP_FONT_FAMILY, font_size, QFont.Weight.Bold))
        painter.setPen(QPen(self.border_color))
        text_rect = QRectF(r.left() + 2.0, r.top() + 0.48 * rh, rw - 4.0, 0.44 * rh)
        painter.drawText(text_rect, int(Qt.AlignmentFlag.AlignCenter), "mess")

        self.draw_terminals(painter, has_input=False, has_output=True)
        self.draw_selection(painter)
        painter.restore()
