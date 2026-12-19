"""
Ánh xạ từ TextWidget.java & TextAreaWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (text.gif).
Hộp văn bản / Ghi chú trên Canvas hoạt họa.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRect, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QFontMetrics, QFontMetricsF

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

        # 2. Chế độ vẽ chữ theo khung:
        # - Chữ 1 dòng (không có \n) trong khung thấp hoặc không có khoảng trắng:
        #   co giãn vừa khít khung như JPAKMA (TextWidget.java + BorderWidget.java),
        #   tránh khóa sàn 8-10pt gây cắt cụt 4 cạnh ở các nhãn nhỏ (vd mondlandung.pap 48x12).
        # - Chữ có \n hoặc chuỗi có khoảng trắng tràn ngang trong khung đủ cao (>= 2 dòng):
        #   tự động xuống dòng (TextWordWrap) và co xuống tối thiểu TEXT_MIN_FONT_SIZE.
        display_text = self.content or ""
        if display_text and r.width() > 1.0 and r.height() > 1.0:
            col = self.color if self.color else self.text_color
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
            painter.setClipRect(r)
            painter.setPen(QPen(col))

            avail_w = max(4.0, r.width() - 6.0)
            avail_h = max(4.0, r.height() - 2.0)
            use_wrap = "\n" in display_text
            if not use_wrap and any(ch.isspace() for ch in display_text) and r.height() >= 30.0:
                probe_font = QFont(SHAPE_FONT_FAMILY, max(10, int(r.height() * 0.80)), QFont.Weight.Normal)
                probe_fm = QFontMetrics(probe_font)
                probe_size = probe_font.pointSize()
                while probe_size > 10 and probe_fm.horizontalAdvance(display_text) > avail_w:
                    probe_size -= 1
                    probe_font.setPointSize(probe_size)
                    probe_fm = QFontMetrics(probe_font)
                if probe_fm.horizontalAdvance(display_text) > avail_w:
                    use_wrap = True

            if use_wrap:
                wrap_flags = Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap
                font_size = max(TEXT_MIN_FONT_SIZE, int(r.height() * 0.45))
                font = QFont(SHAPE_FONT_FAMILY, font_size, QFont.Weight.Normal)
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
                text_rect = r.adjusted(2.0, 1.0, -2.0, -1.0)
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
                self._paint_single_line(painter, r, display_text)
            painter.restore()

        painter.restore()

    @staticmethod
    def _paint_single_line(painter: QPainter, r: QRectF, display_text: str) -> None:
        """Vẽ 1 dòng chữ co giãn mượt vừa khít khung r (độc lập DPI, khớp JPAKMA TextWidget)."""
        ref_font = QFont(SHAPE_FONT_FAMILY)
        ref_font.setPixelSize(48)
        ref_font.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
        fm = QFontMetricsF(ref_font)
        tbr = fm.tightBoundingRect(display_text)
        left_over = max(0.0, -tbr.left()) if tbr.width() > 0.0 else 0.0
        adv = max(fm.horizontalAdvance(display_text), tbr.right() + left_over)
        ref_top = max(fm.capHeight() * 1.15, -tbr.top() if tbr.height() > 0.0 else 0.0)
        ref_bot = max(fm.descent(), tbr.bottom() if tbr.height() > 0.0 else 0.0)
        ref_w = max(1.0, float(adv))
        ref_h = max(1.0, float(ref_top + ref_bot))

        pad_x = min(3.0, r.width() * 0.03)
        pad_y = min(1.0, r.height() * 0.04)
        box_w = max(1.0, r.width() - 2.0 * pad_x)
        box_h = max(1.0, r.height() - 2.0 * pad_y)
        sx = box_w / ref_w
        sy = box_h / ref_h
        unif = min(sx, sy)
        cap_h = max(1.0, float(fm.capHeight()))
        # Giữ nguyên tỉ lệ 1:1 cho nhãn bình thường; chỉ nâng nhẹ scale_y (tối đa nén ngang ~28%)
        # khi khung quá nhỏ khiến chiều cao chữ hoa dưới 7 px (vd nhãn 12 px của mondlandung.pap).
        if sx < sy and unif * cap_h < 7.0:
            scale_x = sx
            scale_y = min(sy, sx / 0.72, 7.2 / cap_h)
        else:
            scale_x = scale_y = unif

        painter.translate(r.center().x(), r.center().y())
        painter.scale(scale_x, scale_y)
        painter.setFont(ref_font)
        x0 = -ref_w / 2.0 + left_over
        y0 = (ref_top - ref_bot) / 2.0
        painter.drawText(int(round(x0)), int(round(y0)), display_text)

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
            # Chuẩn JPAKMA (TextWidget.java:92-95): canvas hiển thị ATTR_TEXT; chỉ fallback
            # sang text-script/textterm khi chưa có ATTR_TEXT (tránh hiện công thức thô
            # và tránh _flush_dirty_widgets ghi đè ngược kết quả của setText() lúc chạy).
            if self.model.contains(ATTR_TEXT):
                self.content = self.model.get_string(ATTR_TEXT, "")
            else:
                self.content = (self.model.get_string(ATTR_TEXT_SCRIPT, "")
                                or self.model.get_string(ATTR_TEXT_TERM, ""))
            self.update()
