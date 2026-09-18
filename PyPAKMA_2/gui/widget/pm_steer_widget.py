"""
Ánh xạ từ PMSteerWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Thẻ Điều khiển - Đồ họa: Khối vuông vector với cần gạt joystick bên trong.
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QPainter, QBrush, QPen, QPolygonF

from gui.widget.pm_widget import PMWidget
from gui.dlg.pm_steer_dialog import PMSteerDialog
from util.constants import (
    Icons, PM_PREFIX_STEER, PM_GENERIC_SIZE
)


class PMSteerWidget(PMWidget):
    """
    Thẻ Điều khiển - Ánh xạ từ PMSteerWidget.java.
    Đồ họa: Khối vuông vector với cần gạt joystick bên trong.
    """
    PREFIX = PM_PREFIX_STEER
    DIALOG_CLASS = PMSteerDialog
    JAVA_CLASS = "de.uniwuerzburg.physik.pakma.gui.widget.PMSteerWidget"

    def __init__(self, name: str = f"{PM_PREFIX_STEER}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_STEER,
                         width=PM_GENERIC_SIZE, height=PM_GENERIC_SIZE, parent=parent)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()
        rw = r.width()
        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawRect(r)

        # Cần gạt joystick (từ PMSteerWidget.java)
        poly = QPolygonF([
            QPointF(r.left() + 0.25 * rw, r.top() + 0.75 * rw),
            QPointF(r.left() + 0.75 * rw, r.top() + 0.75 * rw),
            QPointF(r.left() + 0.65 * rw, r.top() + 0.55 * rw),
            QPointF(r.left() + 0.35 * rw, r.top() + 0.55 * rw)
        ])
        painter.drawPolygon(poly)
        painter.drawLine(QPointF(r.center().x(), r.top() + 0.55 * rw),
                         QPointF(r.center().x(), r.top() + 0.28 * rw))
        painter.setBrush(QBrush(self.border_color))
        painter.drawEllipse(QPointF(r.center().x(), r.top() + 0.28 * rw), 2.5, 2.5)

        self.draw_terminals(painter, has_input=True, has_output=False)
        self.draw_selection(painter)
        painter.restore()
