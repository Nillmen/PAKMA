"""
Ánh xạ từ PMFunctionWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Thẻ Hàm số - Đồ họa: Khối chữ nhật vector có vạch phân cách khoang 80% (xSegmentLine).
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QPainter, QBrush, QPen

from gui.widget.pm_widget import PMWidget
from gui.dlg.pm_function_dialog import PMFunctionDialog
from util.constants import (
    Icons, PM_PREFIX_FUNCTION, PM_FUNCTION_WIDTH, PM_FUNCTION_HEIGHT,
    DEFAULT_FUNCTION_FORMULA
)


class PMFunctionWidget(PMWidget):
    """
    Thẻ Hàm số - Ánh xạ từ PMFunctionWidget.java.
    Đồ họa: Khối chữ nhật vector có vạch chia khoang 80%.
    """
    PREFIX = PM_PREFIX_FUNCTION
    DIALOG_CLASS = PMFunctionDialog
    JAVA_CLASS = "de.uniwuerzburg.physik.pakma.gui.widget.PMFunctionWidget"

    def __init__(self, name: str = f"{PM_PREFIX_FUNCTION}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_FUNCTION,
                         width=PM_FUNCTION_WIDTH, height=PM_FUNCTION_HEIGHT, parent=parent)
        if not getattr(self, "formula", None) or self.formula == "0":
            self.formula = DEFAULT_FUNCTION_FORMULA

    def get_preferred_size(self, size_idx: int) -> tuple[float, float]:
        """Kích thước chuẩn khối hàm theo symbolSize: 0 -> 36x24, 1 -> 54x36, 2 -> 81x54."""
        if size_idx == 1:
            return (54.0, 36.0)
        elif size_idx == 2:
            return (81.0, 54.0)
        return (36.0, 24.0)

    def get_default_label_offset(self) -> QPointF:
        """Khối hàm số mặc định đặt nhãn ở khoang bên trái."""
        return QPointF(-self._width * 0.1, 0)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()

        # Vẽ hình chữ nhật nền
        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawRect(r)

        # Vạch phân cách xSegmentLine (80% chiều ngang từ PMFunctionWidget.java)
        x_seg = r.left() + r.width() * 0.8
        painter.drawLine(QPointF(x_seg, r.top()), QPointF(x_seg, r.bottom()))

        # Cổng vào bên trái, Cổng ra bên phải
        self.draw_terminals(painter, has_input=True, has_output=True)
        self.draw_selection(painter)
        painter.restore()
