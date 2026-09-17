"""
Ánh xạ từ OvalWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Khối hình bầu dục / quả cầu tròn đồ họa tùy biến màu sắc và co giãn 8 chiều.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_OVAL, OVAL_DEFAULT_WIDTH, OVAL_DEFAULT_HEIGHT,
    OVAL_COLOR_FILL, OVAL_COLOR_BORDER, OVAL_BORDER_WIDTH
)


class OvalWidget(Widget):
    """
    Khối hình bầu dục / quả cầu tròn đồ họa (Ánh xạ từ OvalWidget.java).
    """
    PREFIX = SHAPE_PREFIX_OVAL

    def __init__(self, name: str = f"{SHAPE_PREFIX_OVAL}1", parent=None,
                 width: float = OVAL_DEFAULT_WIDTH, height: float = OVAL_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self.supports_shear = True

        # Thuộc tính thẩm mỹ từ constants
        self.fill_color = QColor(OVAL_COLOR_FILL)
        self.border_color = QColor(OVAL_COLOR_BORDER)
        self.border_width = OVAL_BORDER_WIDTH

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

        # 1. Kiểm tra xem có cấu hình hình quạt / cung tròn (Arc/Pie) hay không
        aa = int(self.model.get("arcAngle", -1)) if hasattr(self, "model") and self.model else -1
        sa = int(self.model.get("startAngle", 0)) if hasattr(self, "model") and self.model else 0

        border_w = float(self.model.get_int("border", int(self.border_width))) if hasattr(self, "model") and self.model else self.border_width
        b_col = self.border_color
        if hasattr(self, "model") and self.model:
            bc = self.model.get_color("bordercolor", None)
            if bc:
                b_col = bc

        # Thiết lập bút vẽ viền (hỗ trợ nét đứt dashes)
        from util.dash_utils import parse_dash_pattern
        dashes_str = self.model.get_string("dashes", "") if hasattr(self, "model") and self.model else ""
        dash_pattern = parse_dash_pattern(dashes_str) if dashes_str else []

        if border_w > 0:
            pen = QPen(b_col, border_w)
            if dash_pattern:
                pen.setDashPattern(dash_pattern)
            painter.setPen(pen)
        else:
            painter.setPen(Qt.PenStyle.NoPen)

        fill_col = self.color if self.color else self.fill_color
        painter.setBrush(QBrush(fill_col))

        if aa >= 0:
            # Vẽ hình quạt tròn (Pie slice) theo góc độ Java (sa, aa tính bằng độ)
            # Qt drawPie nhận góc theo 1/16 độ
            painter.drawPie(r, int(sa * 16), int(aa * 16))

            # Vẽ viền cung riêng biệt nếu có cấu hình
            if border_w > 0:
                baa = int(self.model.get("borderArcAngle", aa))
                bsa = int(self.model.get("borderStartAngle", sa))
                b2 = border_w / 2.0
                r_arc = r.adjusted(b2, b2, -b2, -b2)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawArc(r_arc, int(bsa * 16), int(baa * 16))
        else:
            # Vẽ toàn bộ hình bầu dục
            painter.drawEllipse(r)
            if border_w > 0:
                b2 = border_w / 2.0
                r_b = r.adjusted(b2, b2, -b2, -b2)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawEllipse(r_b)

        # 2. Khung viền đứt đoạn khi được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawEllipse(r.adjusted(1, 1, -1, -1))

        painter.restore()

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho OvalWidget (OrtSheet, WinkelSheet, FarbSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.winkel_sheet import WinkelSheet
        from gui.dlg.farb_sheet import FarbSheet

        pd = PropertyDialog(self.model, parent=parent)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(WinkelSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        return pd
