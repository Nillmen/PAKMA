"""
Ánh xạ từ PMConstantWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Thẻ Hằng số - Đồ họa: Khối tròn vector nền trắng, viền xanh đậm 2px, nhãn mặc định ở tâm.
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QBrush, QPen

from gui.widget.pm_widget import PMWidget
from gui.dlg.pm_constant_dialog import PMConstantDialog
from util.constants import (
    Icons, PM_PREFIX_CONSTANT, PM_CONSTANT_SIZE, DEFAULT_CONSTANT_VALUE
)


class PMConstantWidget(PMWidget):
    """
    Thẻ Hằng số - Ánh xạ từ PMConstantWidget.java.
    Đồ họa: Khối tròn vector nền trắng, viền xanh đậm 2px, tên hằng số ở giữa.
    """
    PREFIX = PM_PREFIX_CONSTANT
    DIALOG_CLASS = PMConstantDialog
    JAVA_CLASS = "de.uniwuerzburg.physik.pakma.gui.widget.PMConstantWidget"

    def __init__(self, name: str = f"{PM_PREFIX_CONSTANT}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_CONSTANT,
                         width=PM_CONSTANT_SIZE, height=PM_CONSTANT_SIZE, parent=parent)
        if getattr(self, "value", None) is None:
            self.value = DEFAULT_CONSTANT_VALUE

    def get_preferred_size(self, size_idx: int) -> tuple[float, float]:
        """Kích thước chuẩn khối hằng số theo symbolSize: 0 -> 24x24, 1 -> 36x36, 2 -> 54x54."""
        if size_idx == 1:
            return (36.0, 36.0)
        elif size_idx == 2:
            return (54.0, 54.0)
        return (24.0, 24.0)

    def get_default_label_offset(self) -> QPointF:
        """Khối tròn hằng số mặc định đặt nhãn ở tâm."""
        return QPointF(0, 0)

    def get_boundary_point(self, target_scene_pos: QPointF) -> QPointF:
        """Giao điểm chính xác với đường tròn bán kính r."""
        delta = target_scene_pos - self.scenePos()
        dx = delta.x()
        dy = delta.y()
        r = self._width / 2
        length = (dx * dx + dy * dy) ** 0.5
        if length < 1e-6:
            return QPointF(r, 0)
        return QPointF(dx / length * r, dy / length * r)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()

        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawEllipse(r)

        # Cổng ra bên phải (Hằng số chỉ có Output)
        self.draw_terminals(painter, has_input=False, has_output=True)
        self.draw_selection(painter)
        painter.restore()
