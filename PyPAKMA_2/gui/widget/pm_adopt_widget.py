"""
Ánh xạ từ PMAdoptWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Thẻ Kế thừa giá trị - Đồ họa: Khối vuông vector với công tắc chuyển mạch bên trong.
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QPainter, QBrush, QPen

from gui.widget.pm_widget import PMWidget
from gui.dlg.pm_adopt_dialog import PMAdoptDialog
from util.constants import (
    Icons, PM_PREFIX_ADOPT, PM_GENERIC_SIZE
)


class PMAdoptWidget(PMWidget):
    """
    Thẻ Kế thừa giá trị - Ánh xạ từ PMAdoptWidget.java.
    Đồ họa: Khối vuông vector với công tắc chuyển mạch bên trong.
    """
    PREFIX = PM_PREFIX_ADOPT
    DIALOG_CLASS = PMAdoptDialog
    JAVA_CLASS = "de.uniwuerzburg.physik.pakma.gui.widget.PMAdoptWidget"

    def __init__(self, name: str = f"{PM_PREFIX_ADOPT}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_ADOPT,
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

        # Ký hiệu công tắc chuyển tiếp (từ PMAdoptWidget.java)
        cy = r.center().y()
        painter.drawLine(QPointF(r.left() + 0.20 * rw, cy), QPointF(r.left() + 0.40 * rw, cy))
        painter.drawLine(QPointF(r.left() + 0.40 * rw, cy), QPointF(r.left() + 0.55 * rw, r.top() + 0.25 * rw))
        painter.drawLine(QPointF(r.left() + 0.65 * rw, cy), QPointF(r.left() + 0.80 * rw, cy))
        painter.setBrush(QBrush(self.border_color))
        painter.drawEllipse(QPointF(r.left() + 0.70 * rw, cy), 2, 2)

        self.draw_terminals(painter, has_input=True, has_output=True)
        self.draw_selection(painter)
        painter.restore()
