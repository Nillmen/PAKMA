"""
Ánh xạ từ RectWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Khối hình chữ nhật đồ họa tùy biến màu sắc và co giãn 8 chiều (Resize Handles).
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE,
    SHAPE_PREFIX_RECT, RECT_DEFAULT_WIDTH, RECT_DEFAULT_HEIGHT,
    RECT_COLOR_FILL, RECT_COLOR_BORDER, RECT_BORDER_WIDTH, RECT_CORNER_RADIUS
)


class RectWidget(Widget):
    """
    Khối hình chữ nhật đồ họa tùy biến màu sắc và co giãn (Ánh xạ từ RectWidget.java).
    """
    PREFIX = SHAPE_PREFIX_RECT

    def __init__(self, name: str = f"{SHAPE_PREFIX_RECT}1", parent=None,
                 width: float = RECT_DEFAULT_WIDTH, height: float = RECT_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True

        # Thuộc tính thẩm mỹ từ constants
        self.fill_color = QColor(RECT_COLOR_FILL)
        self.border_color = QColor(RECT_COLOR_BORDER)
        self.border_width = RECT_BORDER_WIDTH
        self.corner_radius = RECT_CORNER_RADIUS

        self._init_handles()

    def boundingRect(self) -> QRectF:
        """Khu vực bao quanh trong hệ tọa độ cục bộ (Qt tự tính toán affine transform trên scene)."""
        from util.constants import RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN
        margin = RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 4.0
        return self._rect.adjusted(-margin, -margin, margin, margin)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ thân hình chữ nhật bo góc nhẹ
        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawRoundedRect(r, self.corner_radius, self.corner_radius)

        # 2. Khung viền đứt đoạn khi được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), self.corner_radius, self.corner_radius)

        painter.restore()

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho RectWidget (OrtSheet, WinkelSheet, FarbSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.winkel_sheet import WinkelSheet
        from gui.dlg.farb_sheet import FarbSheet

        pd = PropertyDialog(self.model, parent=parent)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(WinkelSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        return pd
