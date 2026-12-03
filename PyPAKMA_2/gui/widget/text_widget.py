"""
Ánh xạ từ TextWidget.java & TextAreaWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (text.gif).
Hộp văn bản / Ghi chú trên Canvas hoạt họa.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRect, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QFontMetrics

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE,
    SHAPE_PREFIX_TEXT, TEXT_DEFAULT_WIDTH, TEXT_DEFAULT_HEIGHT,
    TEXT_COLOR_BG, TEXT_COLOR_BORDER, TEXT_COLOR_TEXT, TEXT_DEFAULT_CONTENT,
    TEXT_MIN_FONT_SIZE, TEXT_SCROLLBAR_COLOR,
    ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_CLASS, ATTR_DASHES,
    ATTR_TEXT, ATTR_TEXT_SCRIPT, ATTR_TEXT_TERM,
)
from util.dash_utils import parse_dash_pattern
from util.i18n import tr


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
        self.border_color = QColor(Qt.GlobalColor.black)
        # Đồng bộ nội dung và màu chữ mặc định vào WidgetModel (giống TextAreaWidget / TextViewWidget)
        # để khi mở Properties thì ô Text và tab Display khớp đúng hiển thị trên canvas.
        if hasattr(self, "model") and self.model is not None:
            if text is not None or not self.model.contains(ATTR_TEXT):
                self.model.put(ATTR_TEXT, self.content)
            if ATTR_CLASS not in self.model.data and ATTR_COLOR not in self.model.data:
                self.model.set_color(ATTR_COLOR, self.text_color)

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
            # Ở chế độ hoạt họa thông thường, chỉ vẽ viền nếu border > 0 (hỗ trợ nét đứt ATTR_DASHES)
            border_val = self.model.get_int(ATTR_BORDER, 0) if (hasattr(self, "model") and self.model) else 0
            if border_val > 0:
                bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                      or get_color(self.model, "bordercolor", QColor(Qt.GlobalColor.black))) if self.model else QColor(Qt.GlobalColor.black)
                pen = QPen(bc, float(border_val))
                ds = self.model.get_string(ATTR_DASHES, "") if self.model else ""
                if ds:
                    dp = parse_dash_pattern(ds)
                    if dp:
                        pen.setDashPattern(dp)
                painter.setPen(pen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawRect(r)

        # 2. Cỡ chữ co giãn theo khung:
        # - Chữ 1 dòng ngắn: giữ nguyên co giãn vừa khít khung như JPAKMA.
        # - Chữ dài vượt khung hoặc có nhiều dòng (\n): tự động xuống dòng
        #   (TextWordWrap) và co chữ xuống tối thiểu TEXT_MIN_FONT_SIZE để
        #   tránh bị cắt cụt 2 bên; đồng thời clip gọn trong khung.
        display_text = self.content or ""
        avail_w = max(4.0, r.width() - 6.0)
        avail_h = max(4.0, r.height() - 2.0)
        base_size = max(10, int(r.height() * 0.80))
        font = QFont(SHAPE_FONT_FAMILY, base_size, QFont.Weight.Normal)
        fm = QFontMetrics(font)

        use_wrap = "\n" in display_text
        if not use_wrap:
            font_size = base_size
            while font_size > 10 and fm.horizontalAdvance(display_text) > avail_w:
                font_size -= 1
                font.setPointSize(font_size)
                fm = QFontMetrics(font)
            if fm.horizontalAdvance(display_text) > avail_w:
                use_wrap = True

        overflow_vertical = False
        if use_wrap:
            wrap_flags = Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap
            font_size = min(base_size, max(TEXT_MIN_FONT_SIZE, int(r.height() * 0.45)))
            font.setPointSize(font_size)
            fm = QFontMetrics(font)
            measure_rect = QRect(0, 0, int(avail_w), 100000)
            br = fm.boundingRect(measure_rect, wrap_flags, display_text)
            while font_size > TEXT_MIN_FONT_SIZE and (
                br.height() > avail_h or br.width() > avail_w + 1.0
            ):
                font_size -= 1
                font.setPointSize(font_size)
                fm = QFontMetrics(font)
                br = fm.boundingRect(measure_rect, wrap_flags, display_text)
            overflow_vertical = br.height() > avail_h + 1.0

        painter.setFont(font)

        # 3. Màu chữ từ thuộc tính color trong model (clip gọn trong khung)
        col = self.color if self.color else self.text_color
        painter.setPen(QPen(col))
        painter.save()
        painter.setClipRect(r)
        text_rect = r.adjusted(2.0, 1.0, -2.0, -1.0)
        if use_wrap:
            align_v = Qt.AlignmentFlag.AlignTop if overflow_vertical else Qt.AlignmentFlag.AlignVCenter
            painter.drawText(
                text_rect,
                Qt.AlignmentFlag.AlignHCenter | align_v | Qt.TextFlag.TextWordWrap,
                display_text,
            )
            if overflow_vertical and self._is_design_mode_active():
                hint_font = QFont(SHAPE_FONT_FAMILY, TEXT_MIN_FONT_SIZE, QFont.Weight.Bold)
                painter.setFont(hint_font)
                painter.setPen(QPen(QColor(TEXT_SCROLLBAR_COLOR)))
                painter.drawText(
                    r.adjusted(2.0, 0.0, -3.0, -1.0),
                    Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom,
                    "\u2026",
                )
        else:
            painter.drawText(r, Qt.AlignmentFlag.AlignCenter, display_text)
        painter.restore()

        painter.restore()

    def fit_to_content(self):
        """Thu gọn/mở rộng khung vừa khít với kích thước nội dung chữ (hỗ trợ cả đa dòng)."""
        r = self.rect()
        display_text = self.content or "Text"
        lines = display_text.splitlines() or [display_text]
        if len(lines) == 1:
            font_size = max(10, int(r.height() * 0.80))
        else:
            font_size = max(10, min(14, int(r.height() / max(1, len(lines)) * 0.75)))
        font = QFont(SHAPE_FONT_FAMILY, font_size, QFont.Weight.Normal)
        fm = QFontMetrics(font)
        text_w = max((fm.horizontalAdvance(line) for line in lines), default=0)
        text_h = fm.lineSpacing() * len(lines)
        new_w = max(24.0, float(text_w + 14.0))
        new_h = max(18.0, float(text_h + 6.0))
        cx, cy = r.center().x(), r.center().y()
        self.setRect(QRectF(cx - new_w / 2.0, cy - new_h / 2.0, new_w, new_h))

    def get_context_menu(self):
        menu = super().get_context_menu()
        if self._is_design_mode_active():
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
        from gui.dlg.text_sheet import TextSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        # JPAKMA TextWidget.java: addSheet(new TextSheet(pd, LT("Text")), PropertyDialog.FRONT)
        pd.add_sheet(TextSheet(pd), PropertyDialog.FRONT)
        return pd

    def update_from_model(self):
        super().update_from_model()
        if hasattr(self, "model") and self.model:
            script_txt = (self.model.get_string(ATTR_TEXT_SCRIPT, "")
                          or self.model.get_string(ATTR_TEXT_TERM, ""))
            if script_txt:
                self.content = script_txt
            elif self.model.contains(ATTR_TEXT):
                self.content = self.model.get_string(ATTR_TEXT, "")
            self.update()
