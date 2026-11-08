"""
Ánh xạ từ LabeledWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Hình chữ nhật đi kèm 4 nhãn văn bản ở 4 cạnh viền (trên, dưới, trái, phải).
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QFontMetrics

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE, SHAPE_FONT_SIZE_BOLD,
    SHAPE_PREFIX_LABEL_RECT, LABEL_RECT_DEFAULT_WIDTH, LABEL_RECT_DEFAULT_HEIGHT,
    RECT_COLOR_FILL, RECT_COLOR_BORDER, RECT_BORDER_WIDTH, RECT_CORNER_RADIUS,
    TEXT_COLOR_TEXT,
    ATTR_TOP_LABEL, ATTR_BOTTOM_LABEL, ATTR_LEFT_LABEL, ATTR_RIGHT_LABEL
)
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
        self._init_handles()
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
        """Font của 4 nhãn biên (co giãn theo chiều cao widget)."""
        return QFont(SHAPE_FONT_FAMILY, scaled_font_size(SHAPE_FONT_SIZE_BOLD, self.rect().height(), LABEL_RECT_DEFAULT_HEIGHT))

    def boundingRect(self) -> QRectF:
        """Mở rộng boundingRect bao trọn 4 nhãn biên ở CỠ CHỮ HIỆN HÀNH.

        Lệch biên tính theo đúng metrics của font nhãn (không dùng 45/20 cố
        định) để khi phóng to, nhãn trên/dưới/trái/phải không bị cắt ngoài viền.
        """
        r = super().boundingRect()
        fm = QFontMetrics(self._label_font())
        vert = max(20.0, fm.height() + 8.0)
        left_w = fm.horizontalAdvance(str(self.model.get(ATTR_LEFT_LABEL, ""))) + 10.0
        right_w = fm.horizontalAdvance(str(self.model.get(ATTR_RIGHT_LABEL, ""))) + 10.0
        horiz = max(45.0, left_w, right_w)
        return r.adjusted(-horiz, -vert, horiz, vert)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ thân hình chữ nhật
        fill_color = self.color
        painter.setBrush(QBrush(fill_color if fill_color else QColor(RECT_COLOR_FILL)))
        border_col = self.model.get("bordercolor", RECT_COLOR_BORDER)
        painter.setPen(QPen(QColor(border_col), RECT_BORDER_WIDTH))
        painter.drawRoundedRect(r, RECT_CORNER_RADIUS, RECT_CORNER_RADIUS)

        # Viền chọn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), RECT_CORNER_RADIUS, RECT_CORNER_RADIUS)

        # 2. Vẽ 4 nhãn văn bản ở 4 biên (cao/rộng theo metrics chữ -> không cắt khi to)
        painter.setFont(self._label_font())
        painter.setPen(QPen(QColor(TEXT_COLOR_TEXT)))
        fm = painter.fontMetrics()
        lh = fm.height()

        top_txt = self.model.get(ATTR_TOP_LABEL, "")
        if top_txt:
            top_rect = QRectF(r.left(), r.top() - lh - 2.0, r.width(), lh)
            painter.drawText(top_rect, Qt.AlignmentFlag.AlignCenter, str(top_txt))

        bot_txt = self.model.get(ATTR_BOTTOM_LABEL, "")
        if bot_txt:
            bot_rect = QRectF(r.left(), r.bottom() + 2.0, r.width(), lh)
            painter.drawText(bot_rect, Qt.AlignmentFlag.AlignCenter, str(bot_txt))

        left_txt = self.model.get(ATTR_LEFT_LABEL, "")
        if left_txt:
            lw = fm.horizontalAdvance(str(left_txt)) + 6.0
            left_rect = QRectF(r.left() - lw - 4.0, r.top(), lw, r.height())
            painter.drawText(left_rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, str(left_txt))

        right_txt = self.model.get(ATTR_RIGHT_LABEL, "")
        if right_txt:
            rw = fm.horizontalAdvance(str(right_txt)) + 6.0
            right_rect = QRectF(r.right() + 4.0, r.top(), rw, r.height())
            painter.drawText(right_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, str(right_txt))

        painter.restore()

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho LabeledWidget (Labels, Geometry, Display)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.labels_sheet import LabelsSheet
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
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
