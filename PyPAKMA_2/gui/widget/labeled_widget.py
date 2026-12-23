"""
Ánh xạ từ LabeledWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Hình chữ nhật đi kèm 4 nhãn văn bản ở 4 cạnh viền (trên, dưới, trái, phải).
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QFontMetrics

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE, SHAPE_FONT_SIZE_BOLD,
    SHAPE_PREFIX_LABEL_RECT, LABEL_RECT_DEFAULT_WIDTH, LABEL_RECT_DEFAULT_HEIGHT,
    RECT_COLOR_FILL, RECT_COLOR_BORDER, RECT_BORDER_WIDTH, RECT_CORNER_RADIUS,
    TEXT_COLOR_TEXT,
    ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_CLASS, ATTR_DASHES,
    ATTR_TOP_LABEL, ATTR_BOTTOM_LABEL, ATTR_LEFT_LABEL, ATTR_RIGHT_LABEL
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width
from util.text_scale import scaled_font_size


class LabeledWidget(Widget):
    """
    Hình chữ nhật có nhãn văn bản ở 4 phía biên (Ánh xạ từ LabeledWidget.java / labelrect.gif).
    """
    PREFIX = SHAPE_PREFIX_LABEL_RECT

    def __init__(self, name: str = f"{SHAPE_PREFIX_LABEL_RECT}1", parent=None,
                 width: float = LABEL_RECT_DEFAULT_WIDTH, height: float = LABEL_RECT_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self.supports_shear = True
        self.has_labels = True
        self.fill_color = QColor(RECT_COLOR_FILL)
        self.border_color = QColor(RECT_COLOR_BORDER)
        self.border_width = RECT_BORDER_WIDTH
        self._init_handles()
        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            if ATTR_COLOR not in self.model.data:
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if ATTR_BORDER_COLOR not in self.model.data and "bordercolor" not in self.model.data:
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            if ATTR_BORDER not in self.model.data:
                self.model.put(ATTR_BORDER, self.border_width)
        # Khởi tạo 4 nhãn mặc định đều là rỗng (chuẩn 1:1 JPAKMA)
        if not self.model.contains(ATTR_TOP_LABEL):
            self.model.put(ATTR_TOP_LABEL, "")
        if not self.model.contains(ATTR_BOTTOM_LABEL):
            self.model.put(ATTR_BOTTOM_LABEL, "")
        if not self.model.contains(ATTR_LEFT_LABEL):
            self.model.put(ATTR_LEFT_LABEL, "")
        if not self.model.contains(ATTR_RIGHT_LABEL):
            self.model.put(ATTR_RIGHT_LABEL, "")

    def _label_font(self) -> QFont:
        """Font của 4 nhãn biên (dùng chung từ lớp cha Widget)."""
        return self._border_label_font()

    def boundingRect(self) -> QRectF:
        """Mở rộng boundingRect bao trọn 4 nhãn biên ở cỡ chữ hiện hành."""
        return super().boundingRect()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ thân hình chữ nhật
        fill_color = self.color
        painter.setBrush(QBrush(fill_color if fill_color else QColor(RECT_COLOR_FILL)))
        border_col = (
            get_color(self.model, ATTR_BORDER_COLOR, None)
            or get_color(self.model, "bordercolor", None)
            or QColor(RECT_COLOR_BORDER)
        )
        pen_w = border_width(self.model, RECT_BORDER_WIDTH)
        if pen_w > 0:
            pen = QPen(border_col, pen_w)
            dashes = self.model.get_string(ATTR_DASHES, "") if (hasattr(self, "model") and self.model) else ""
            if dashes:
                dp = parse_dash_pattern(dashes)
                if dp:
                    pen.setDashPattern(dp)
            painter.setPen(pen)
        else:
            painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(r, RECT_CORNER_RADIUS, RECT_CORNER_RADIUS)

        # Viền chọn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), RECT_CORNER_RADIUS, RECT_CORNER_RADIUS)

        # 2. Vẽ 4 nhãn văn bản ở 4 biên (dùng chung từ lớp cha Widget)
        self._paint_border_labels(painter)

        painter.restore()

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho LabeledWidget (Labels, Geometry, Display)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.labels_sheet import LabelsSheet
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        pd.add_sheet(LabelsSheet(pd), PropertyDialog.FRONT)
        return pd

    def update_from_model(self):
        super().update_from_model()
        self.prepareGeometryChange()
        self.update()


    def _edit_label_dialog(self, attr_name: str, label_title: str):
        """Hộp thoại nhập nội dung nhãn (Ánh xạ EditWidgetLabelAction.java)."""
        from PyQt6.QtWidgets import QInputDialog
        cur_val = str(self.model.get(attr_name, "") or "")
        parent_widget = self.scene().views()[0] if (self.scene() and self.scene().views()) else None
        text, ok = QInputDialog.getText(parent_widget, f"Edit {label_title}", "Please enter a label text:", text=cur_val)
        if ok:
            self.model.put(attr_name, text)
            self.prepareGeometryChange()
            self.update()
