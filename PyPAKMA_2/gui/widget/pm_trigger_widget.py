"""
Ánh xạ từ PMTriggerWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Thẻ Kích hoạt - Đồ họa: Khối vuông vector với cờ kích hoạt bên trong.
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import QRectF
from PyQt6.QtGui import QPainter, QBrush, QPen

from gui.widget.pm_widget import PMWidget
from gui.dlg.pm_trigger_dialog import PMTriggerDialog
from util.constants import (
    Icons, PM_PREFIX_TRIGGER, PM_GENERIC_SIZE
)


class PMTriggerWidget(PMWidget):
    """
    Thẻ Kích hoạt - Ánh xạ từ PMTriggerWidget.java.
    Đồ họa: Khối vuông vector với cờ kích hoạt bên trong.
    """
    PREFIX = PM_PREFIX_TRIGGER
    DIALOG_CLASS = PMTriggerDialog
    JAVA_CLASS = "de.uniwuerzburg.physik.pakma.gui.widget.PMTriggerWidget"

    def __init__(self, name: str = f"{PM_PREFIX_TRIGGER}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_TRIGGER,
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

        # Thanh cờ kích hoạt (từ PMTriggerWidget.java)
        painter.fillRect(QRectF(r.left() + 0.30 * rw, r.top() + 0.22 * rw, 0.40 * rw, 0.56 * rw),
                         QBrush(self.border_color))

        self.draw_terminals(painter, has_input=True, has_output=True)
        self.draw_selection(painter)
        painter.restore()
