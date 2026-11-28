"""
Ánh xạ từ TextWidget.java & TextAreaWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (text.gif).
Hộp văn bản / Ghi chú trên Canvas hoạt họa.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE,
    SHAPE_PREFIX_TEXT, TEXT_DEFAULT_WIDTH, TEXT_DEFAULT_HEIGHT,
    TEXT_COLOR_BG, TEXT_COLOR_BORDER, TEXT_COLOR_TEXT, TEXT_DEFAULT_CONTENT,
    ATTR_BORDER
)


class TextWidget(Widget):
    """
    Hộp văn bản / Ghi chú trên Canvas (Ánh xạ từ TextWidget.java & TextAreaWidget.java / text.gif).
    """
    PREFIX = SHAPE_PREFIX_TEXT
    # Giữ tỉ lệ khi kéo góc để chữ và khung nở đều cùng nhau, không bị thừa khoảng trắng dọc
    keep_aspect_ratio = True
    # P1-only (PAKMA 2002: ed_text): chỉ đặt vị trí, giữ nguyên kích thước khung.
    supports_point_binding = True
    point_geometry_kind = "single"
    point_names = ("P1",)

    def __init__(self, name: str = f"{SHAPE_PREFIX_TEXT}1", parent=None,
                 width: float = TEXT_DEFAULT_WIDTH, height: float = TEXT_DEFAULT_HEIGHT,
                 text: str = None):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self.supports_shear = True
        self.content = str(text) if text is not None else TEXT_DEFAULT_CONTENT
        self.text_color = QColor(TEXT_COLOR_TEXT)

        self._init_handles()

    @property
    def text(self) -> str:
        return self.content

    @text.setter
    def text(self, val: str):
        self.content = str(val)
        self.update()

    def set_text(self, val: str):
        self.text = val

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Viền chọn khi đang được chọn trong chế độ thiết kế
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r.adjusted(1, 1, -1, -1))
        else:
            # Ở chế độ hoạt họa thông thường, chỉ vẽ viền nếu border > 0
            border_val = self.model.get_int(ATTR_BORDER, 0) if (hasattr(self, "model") and self.model) else 0
            if border_val > 0:
                bc = get_color(self.model, "bordercolor", QColor(Qt.GlobalColor.black)) if self.model else QColor(Qt.GlobalColor.black)
                painter.setPen(QPen(bc, float(border_val)))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawRect(r)

        # 2. Cỡ chữ co giãn tỷ lệ theo chiều cao khung và tự động vừa vặn (Chuẩn BorderWidget của Java JPAKMA)
        from PyQt6.QtGui import QFontMetrics
        display_text = self.content
        # Tăng hệ số chiếm dụng lên 0.80 (thay vì 0.55) để chữ vừa khít khung, không dư thừa khoảng trống trên dưới
        font_size = max(10, int(r.height() * 0.80))
        font = QFont(SHAPE_FONT_FAMILY, font_size, QFont.Weight.Normal)
        fm = QFontMetrics(font)
        while font_size > 10 and fm.horizontalAdvance(display_text) > max(1.0, r.width() - 4.0):
            font_size -= 1
            font.setPointSize(font_size)
            fm = QFontMetrics(font)

        painter.setFont(font)

        # 3. Màu chữ từ thuộc tính color trong model
        col = self.color if self.color else self.text_color
        painter.setPen(QPen(col))
        painter.drawText(r, Qt.AlignmentFlag.AlignCenter, display_text)

        painter.restore()

    def fit_to_content(self):
        """Thu gọn khung vừa khít với kích thước nội dung chữ (triệt tiêu khoảng trống thừa)."""
        from PyQt6.QtGui import QFont, QFontMetrics
        r = self.rect()
        display_text = self.content or "Text"
        font_size = max(10, int(r.height() * 0.80))
        font = QFont(SHAPE_FONT_FAMILY, font_size, QFont.Weight.Normal)
        fm = QFontMetrics(font)
        text_w = fm.horizontalAdvance(display_text)
        text_h = fm.height()
        new_w = max(20.0, float(text_w + 12.0))
        new_h = max(15.0, float(text_h + 4.0))
        cx, cy = r.center().x(), r.center().y()
        self.setRect(QRectF(cx - new_w / 2.0, cy - new_h / 2.0, new_w, new_h))

    def get_context_menu(self):
        menu = super().get_context_menu()
        if self.is_design_mode:
            act_fit = menu.addAction(tr("menu.fit_to_text", "Fit frame to text"))
            act_fit.triggered.connect(self.fit_to_content)
        return menu

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho TextWidget (Text, Ort, Winkel, Farb,
        Coordinate system).
        Khop JPAKMA: TextWidget extends BorderWidget -> TransformWidgetBase ->
        AnimWidgetBase => khong co Image nhung CO Coordinate system."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.point_binding_sheet import PointBindingSheet
        from gui.dlg.text_sheet import TextSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
        from util.point_geometry import SINGLE

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(PointBindingSheet(pd, "P1", geometry=SINGLE, points=("P1",)))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        # JPAKMA TextWidget.java: addSheet(new TextSheet(pd, LT("Text")), PropertyDialog.FRONT)
        pd.add_sheet(TextSheet(pd), PropertyDialog.FRONT)
        return pd

    def update_from_model(self):
        super().update_from_model()
        if hasattr(self, "model") and self.model:
            script_txt = self.model.get_string("text-script", "")
            if script_txt:
                self.content = script_txt
            else:
                self.content = self.model.get_string("text", self.content)
            self.update()
