"""
Ánh xạ từ ScrollbarWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (scrollbar.gif).
Thanh trượt điều khiển số liệu trên Canvas hoạt họa.
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QLinearGradient, QPolygonF, QFont

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    INPUT_PREFIX_SCROLLBAR, SCROLLBAR_DEFAULT_WIDTH, SCROLLBAR_DEFAULT_HEIGHT,
    SCROLLBAR_COLOR_TRACK, SCROLLBAR_COLOR_THUMB_TOP, SCROLLBAR_COLOR_THUMB_MID,
    SCROLLBAR_COLOR_THUMB_BOT, SCROLLBAR_COLOR_THUMB_BORDER, SCROLLBAR_COLOR_GRIP,
    SCROLLBAR_COLOR_BORDER, SCROLLBAR_COLOR_ARROW,
    ATTR_SB_MIN, ATTR_SB_MAX, ATTR_SB_INC, ATTR_SB_MIN_LABEL, ATTR_SB_MAX_LABEL,
    ATTR_SB_VALUE_LABEL, ATTR_SB_MIN_LABEL_PRE, ATTR_SB_MIN_LABEL_POST,
    ATTR_SB_MAX_LABEL_PRE, ATTR_SB_MAX_LABEL_POST, ATTR_SB_VALUE_LABEL_PRE,
    ATTR_SB_VALUE_LABEL_POST, ATTR_SB_RANGE_FORMAT, ATTR_SB_INTVALUE,
    ATTR_VALUE, ATTR_TARGET_VAR, ATTR_CLASS, ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_DASHES,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD, TEXT_COLOR_TEXT
)
from util.dash_utils import parse_dash_pattern
from util.math_util import format_decimal
from util.shape_style import border_width


def range_label(value: float, pattern: str) -> str:
    """Nhãn Min/Max/Value theo key `rangeformat` (ScrollbarWidget.java:207/214/221).

    Có mẫu -> DecimalFormat; không có mẫu (file .pap cũ chưa ghi key) -> giữ
    cách hiển thị cũ `%g` để không đổi hình ảnh của dự án cũ.
    """
    fmt = (pattern or "").strip()
    if fmt:
        return format_decimal(value, fmt)
    return f"{value:g}"


class ScrollbarWidget(Widget):
    """
    Thanh trượt điều khiển số liệu trên Canvas (Ánh xạ 1:1 từ ScrollbarWidget.java / scrollbar.gif).
    Hỗ trợ tự động chuyển đổi giữa thanh trượt Dọc (Vertical, mặc định) và Ngang (Horizontal) theo tỷ lệ w/h.
    Hỗ trợ tương tác 2 chiều thời gian thực với PMEEngine và dynamic animation via valueterm.
    """
    PREFIX = INPUT_PREFIX_SCROLLBAR

    def __init__(self, name: str = f"{INPUT_PREFIX_SCROLLBAR}1", parent=None,
                 width: float = SCROLLBAR_DEFAULT_WIDTH, height: float = SCROLLBAR_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.has_labels = True
        self._is_dragging_thumb = False
        self._thumb_rect = QRectF()
        self.setCacheMode(self.CacheMode.DeviceCoordinateCache)

        # Màu/viền khởi tạo khớp 100% với Preview ở tab Display (FarbSheet)
        self.fill_color = QColor(SCROLLBAR_COLOR_TRACK)
        self.border_color = QColor(SCROLLBAR_COLOR_BORDER)
        self.border_width = 1.0
        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            if not self.model.contains(ATTR_COLOR):
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if not self.model.contains(ATTR_BORDER_COLOR):
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            if not self.model.contains(ATTR_BORDER):
                self.model.put(ATTR_BORDER, 1)

        # Khởi tạo mặc định chuẩn Java JPAKMA
        if not self.model.contains(ATTR_SB_MIN):
            self.model.put(ATTR_SB_MIN, 0.0)
        if not self.model.contains(ATTR_SB_MAX):
            self.model.put(ATTR_SB_MAX, 100.0)
        if not self.model.contains(ATTR_SB_INC):
            self.model.put(ATTR_SB_INC, 1.0)
        if not self.model.contains(ATTR_VALUE):
            self.model.put(ATTR_VALUE, 0.0)
        if not self.model.contains(ATTR_SB_INTVALUE):
            self.model.put(ATTR_SB_INTVALUE, 0)
        if not self.model.contains(ATTR_SB_RANGE_FORMAT):
            self.model.put(ATTR_SB_RANGE_FORMAT, "0")

        self.current_value = float(self.model.get(ATTR_VALUE, 0.0))
        self._init_handles()

    def boundingRect(self) -> QRectF:
        """Mở rộng boundingRect để bao phủ nhãn Min/Max/Value và 4 nhãn biên."""
        r = super().boundingRect()
        is_vertical = self.rect().height() >= self.rect().width()
        if is_vertical:
            base = r.adjusted(-25.0, -25.0, 120.0, 25.0)
        else:
            base = r.adjusted(-60.0, -25.0, 60.0, 35.0)
        return self._expand_bounding_rect_for_labels(base)

    def set_value(self, val: float):
        """Thiết lập giá trị hiện tại của thanh trượt (Ánh xạ setValue từ ScrollbarWidget.java)."""
        sb_min = float(self.model.get(ATTR_SB_MIN, 0.0))
        sb_max = float(self.model.get(ATTR_SB_MAX, 100.0))
        sb_inc = float(self.model.get(ATTR_SB_INC, 1.0))

        min_v = min(sb_min, sb_max)
        max_v = max(sb_min, sb_max)
        clamped = max(min_v, min(max_v, float(val)))
        if sb_inc > 0:
            steps = round((clamped - sb_min) / sb_inc)
            clamped = max(min_v, min(max_v, sb_min + steps * sb_inc))
            self.model.put(ATTR_SB_INTVALUE, int(steps))

        self.current_value = clamped
        self.model.put(ATTR_VALUE, clamped)
        self.update()

    def update_from_model(self):
        """Đồng bộ kích thước, màu sắc và kẹp lại giá trị hiện tại trong dải [min, max]."""
        super().update_from_model()
        if hasattr(self, "model") and self.model:
            c = get_color(self.model, ATTR_COLOR, None)
            if c:
                self.fill_color = QColor(c)
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                self.border_color = QColor(bc)
            self.border_width = border_width(self.model, 1.0)
            cur = float(self.model.get(ATTR_VALUE, self.current_value))
            self.set_value(cur)

    def _calc_ratio(self) -> float:
        """Tính tỷ lệ vị trí con trượt trong khoảng [0.0, 1.0]."""
        sb_min = float(self.model.get(ATTR_SB_MIN, 0.0))
        sb_max = float(self.model.get(ATTR_SB_MAX, 100.0))
        val = float(self.model.get(ATTR_VALUE, self.current_value))
        rng = sb_max - sb_min
        if rng == 0.0:
            return 0.0
        ratio = (val - sb_min) / rng
        return max(0.0, min(1.0, ratio))

    def _value_from_pos(self, pt: QPointF) -> float:
        """Tính toán giá trị tương ứng từ vị trí chuột."""
        r = self.rect()
        is_vertical = r.height() >= r.width()
        sb_min = float(self.model.get(ATTR_SB_MIN, 0.0))
        sb_max = float(self.model.get(ATTR_SB_MAX, 100.0))

        if is_vertical:
            btn_h = min(14.0, max(8.0, r.height() * 0.22))
            avail_h = r.height() - 2 * btn_h
            thumb_h = min(max(18.0, avail_h * 0.45), avail_h - 2.0)
            travel = avail_h - thumb_h
            if travel <= 0:
                return sb_min
            # Java vertical: TOP is max, BOTTOM is min
            rel_y = (r.bottom() - btn_h - thumb_h / 2.0) - pt.y()
            ratio = max(0.0, min(1.0, rel_y / travel))
        else:
            btn_w = min(14.0, max(8.0, r.width() * 0.22))
            avail_w = r.width() - 2 * btn_w
            thumb_w = min(max(18.0, avail_w * 0.45), avail_w - 2.0)
            travel = avail_w - thumb_w
            if travel <= 0:
                return sb_min
            # Horizontal: LEFT is min, RIGHT is max
            rel_x = pt.x() - (r.left() + btn_w + thumb_w / 2.0)
            ratio = max(0.0, min(1.0, rel_x / travel))

        val = sb_min + ratio * (sb_max - sb_min)
        sb_inc = float(self.model.get(ATTR_SB_INC, 1.0))
        if sb_inc > 0:
            steps = round((val - sb_min) / sb_inc)
            val = sb_min + steps * sb_inc
        return val

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()
        is_vertical = r.height() >= r.width()
        ratio = self._calc_ratio()

        # 1. Vẽ rãnh trượt nền ngoài (tôn trọng màu nền / viền / nét đứt từ tab Display)
        track_col = QColor(SCROLLBAR_COLOR_TRACK)
        b_col = QColor(SCROLLBAR_COLOR_BORDER)
        b_w = 1.0
        dash_pattern = []
        anim = getattr(self, "_anim_color", None)
        if isinstance(anim, QColor) and anim.isValid():
            track_col = QColor(anim)
        elif hasattr(self, "model") and self.model:
            mc = get_color(self.model, ATTR_COLOR, None)
            if mc:
                track_col = QColor(mc)
        if hasattr(self, "model") and self.model:
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                b_col = QColor(bc)
            b_w = border_width(self.model, 1.0)
            ds = self.model.get_string(ATTR_DASHES, "") or ""
            if ds:
                dash_pattern = parse_dash_pattern(ds)
        painter.setBrush(QBrush(track_col))
        if b_w > 0:
            pen = QPen(b_col, b_w)
            if dash_pattern:
                pen.setDashPattern(dash_pattern)
            painter.setPen(pen)
        else:
            painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRect(r)

        luma = 0.299 * track_col.red() + 0.587 * track_col.green() + 0.114 * track_col.blue()
        arrow_col = QColor("#F8FAFC") if luma < 128.0 else QColor(SCROLLBAR_COLOR_ARROW)

        if is_vertical:
            # === CHẾ ĐỘ THANH TRƯỢT DỌC (VERTICAL) ===
            btn_h = min(14.0, max(8.0, r.height() * 0.22))

            # Nút mũi tên trên (Top Button)
            top_btn_r = QRectF(r.left(), r.top(), r.width(), btn_h)
            painter.setPen(QPen(QColor(SCROLLBAR_COLOR_BORDER), 0.8))
            painter.drawLine(QPointF(r.left(), top_btn_r.bottom()), QPointF(r.right(), top_btn_r.bottom()))

            cx = r.center().x()
            top_cy = top_btn_r.center().y()
            arrow_w = min(7.0, r.width() * 0.4)
            arrow_h = min(4.5, btn_h * 0.5)
            up_arrow = QPolygonF([
                QPointF(cx, top_cy - arrow_h / 2.0),
                QPointF(cx - arrow_w / 2.0, top_cy + arrow_h / 2.0),
                QPointF(cx + arrow_w / 2.0, top_cy + arrow_h / 2.0)
            ])
            painter.setBrush(QBrush(arrow_col))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawPolygon(up_arrow)

            # Nút mũi tên dưới (Bottom Button)
            bot_btn_r = QRectF(r.left(), r.bottom() - btn_h, r.width(), btn_h)
            painter.setPen(QPen(QColor(SCROLLBAR_COLOR_BORDER), 0.8))
            painter.drawLine(QPointF(r.left(), bot_btn_r.top()), QPointF(r.right(), bot_btn_r.top()))

            bot_cy = bot_btn_r.center().y()
            down_arrow = QPolygonF([
                QPointF(cx, bot_cy + arrow_h / 2.0),
                QPointF(cx - arrow_w / 2.0, bot_cy - arrow_h / 2.0),
                QPointF(cx + arrow_w / 2.0, bot_cy - arrow_h / 2.0)
            ])
            painter.setBrush(QBrush(arrow_col))
            painter.drawPolygon(down_arrow)

            # Con trượt động (Thumb Elevator) - di chuyển theo ratio (TOP = 1.0 / Max, BOTTOM = 0.0 / Min)
            avail_h = r.height() - 2 * btn_h
            if avail_h > 4.0:
                thumb_h = min(max(18.0, avail_h * 0.45), avail_h - 2.0)
                travel = avail_h - thumb_h
                thumb_y = (r.bottom() - btn_h - thumb_h) - ratio * travel
                thumb_r = QRectF(r.left() + 1.0, thumb_y, r.width() - 2.0, thumb_h)
                self._thumb_rect = thumb_r

                # Gradient màu xanh nhạt chuẩn giao diện Java Swing
                grad = QLinearGradient(thumb_r.topLeft(), thumb_r.bottomLeft())
                grad.setColorAt(0.0, QColor(SCROLLBAR_COLOR_THUMB_TOP))
                grad.setColorAt(0.5, QColor(SCROLLBAR_COLOR_THUMB_MID))
                grad.setColorAt(1.0, QColor(SCROLLBAR_COLOR_THUMB_BOT))
                painter.setBrush(QBrush(grad))
                painter.setPen(QPen(QColor(SCROLLBAR_COLOR_THUMB_BORDER), 1.0))
                painter.drawRect(thumb_r)

                # 3 rãnh gờ ngang đặc trưng trên thân con trượt
                grip_cx = thumb_r.center().x()
                grip_cy = thumb_r.center().y()
                grip_w = min(18.0, thumb_r.width() * 0.65)
                painter.setPen(QPen(QColor(SCROLLBAR_COLOR_GRIP), 1.0))
                painter.drawLine(QPointF(grip_cx - grip_w / 2.0, grip_cy - 2.5),
                                 QPointF(grip_cx + grip_w / 2.0, grip_cy - 2.5))
                painter.drawLine(QPointF(grip_cx - grip_w / 2.0, grip_cy),
                                 QPointF(grip_cx + grip_w / 2.0, grip_cy))
                painter.drawLine(QPointF(grip_cx - grip_w / 2.0, grip_cy + 2.5),
                                 QPointF(grip_cx + grip_w / 2.0, grip_cy + 2.5))

        else:
            # === CHẾ ĐỘ THANH TRƯỢT NGANG (HORIZONTAL) ===
            btn_w = min(14.0, max(8.0, r.width() * 0.22))

            # Nút mũi tên trái (Left Button)
            left_btn_r = QRectF(r.left(), r.top(), btn_w, r.height())
            painter.setPen(QPen(QColor(SCROLLBAR_COLOR_BORDER), 0.8))
            painter.drawLine(QPointF(left_btn_r.right(), r.top()), QPointF(left_btn_r.right(), r.bottom()))

            cy = r.center().y()
            left_cx = left_btn_r.center().x()
            arrow_w = min(4.5, btn_w * 0.5)
            arrow_h = min(7.0, r.height() * 0.4)
            left_arrow = QPolygonF([
                QPointF(left_cx - arrow_w / 2.0, cy),
                QPointF(left_cx + arrow_w / 2.0, cy - arrow_h / 2.0),
                QPointF(left_cx + arrow_w / 2.0, cy + arrow_h / 2.0)
            ])
            painter.setBrush(QBrush(arrow_col))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawPolygon(left_arrow)

            # Nút mũi tên phải (Right Button)
            right_btn_r = QRectF(r.right() - btn_w, r.top(), btn_w, r.height())
            painter.setPen(QPen(QColor(SCROLLBAR_COLOR_BORDER), 0.8))
            painter.drawLine(QPointF(right_btn_r.left(), r.top()), QPointF(right_btn_r.left(), r.bottom()))

            right_cx = right_btn_r.center().x()
            right_arrow = QPolygonF([
                QPointF(right_cx + arrow_w / 2.0, cy),
                QPointF(right_cx - arrow_w / 2.0, cy - arrow_h / 2.0),
                QPointF(right_cx - arrow_w / 2.0, cy + arrow_h / 2.0)
            ])
            painter.setBrush(QBrush(arrow_col))
            painter.drawPolygon(right_arrow)

            # Con trượt động (Thumb Elevator) - di chuyển theo ratio (LEFT = 0.0 / Min, RIGHT = 1.0 / Max)
            avail_w = r.width() - 2 * btn_w
            if avail_w > 4.0:
                thumb_w = min(max(18.0, avail_w * 0.45), avail_w - 2.0)
                travel = avail_w - thumb_w
                thumb_x = r.left() + btn_w + ratio * travel
                thumb_r = QRectF(thumb_x, r.top() + 1.0, thumb_w, r.height() - 2.0)
                self._thumb_rect = thumb_r

                grad = QLinearGradient(thumb_r.topLeft(), thumb_r.topRight())
                grad.setColorAt(0.0, QColor(SCROLLBAR_COLOR_THUMB_TOP))
                grad.setColorAt(0.5, QColor(SCROLLBAR_COLOR_THUMB_MID))
                grad.setColorAt(1.0, QColor(SCROLLBAR_COLOR_THUMB_BOT))
                painter.setBrush(QBrush(grad))
                painter.setPen(QPen(QColor(SCROLLBAR_COLOR_THUMB_BORDER), 1.0))
                painter.drawRect(thumb_r)

                # 3 rãnh gờ dọc đặc trưng trên thân con trượt
                grip_cx = thumb_r.center().x()
                grip_cy = thumb_r.center().y()
                grip_h = min(18.0, thumb_r.height() * 0.65)
                painter.setPen(QPen(QColor(SCROLLBAR_COLOR_GRIP), 1.0))
                painter.drawLine(QPointF(grip_cx - 2.5, grip_cy - grip_h / 2.0),
                                 QPointF(grip_cx - 2.5, grip_cy + grip_h / 2.0))
                painter.drawLine(QPointF(grip_cx, grip_cy - grip_h / 2.0),
                                 QPointF(grip_cx, grip_cy + grip_h / 2.0))
                painter.drawLine(QPointF(grip_cx + 2.5, grip_cy - grip_h / 2.0),
                                 QPointF(grip_cx + 2.5, grip_cy + grip_h / 2.0))

        # 2. Vẽ các nhãn Min, Max, Value (nếu được kích hoạt theo chuẩn ScrollBarDialogSheet)
        sb_min = float(self.model.get(ATTR_SB_MIN, 0.0))
        sb_max = float(self.model.get(ATTR_SB_MAX, 100.0))
        cur_val = float(self.model.get(ATTR_VALUE, self.current_value))

        font = QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD)
        painter.setFont(font)
        painter.setPen(QPen(QColor(TEXT_COLOR_TEXT)))
        fm = painter.fontMetrics()

        # ScrollbarWidget.java: numFormat = DecimalFormat(ATTR_RANGE_FORMAT)
        fmt_pattern = str(self.model.get(ATTR_SB_RANGE_FORMAT, "") or "")

        def _fmt(val: float) -> str:
            return range_label(val, fmt_pattern)

        if is_vertical:
            if self.model.get_bool(ATTR_SB_MAX_LABEL, False):
                pre = str(self.model.get(ATTR_SB_MAX_LABEL_PRE, ""))
                post = str(self.model.get(ATTR_SB_MAX_LABEL_POST, ""))
                txt = f"{pre}{_fmt(sb_max)}{post}"
                w_txt = max(r.width() + 20.0, float(fm.horizontalAdvance(txt)) + 8.0)
                top_rect = QRectF(r.center().x() - w_txt / 2.0, r.top() - 16.0, w_txt, 14.0)
                painter.drawText(top_rect, Qt.AlignmentFlag.AlignCenter, txt)

            if self.model.get_bool(ATTR_SB_MIN_LABEL, False):
                pre = str(self.model.get(ATTR_SB_MIN_LABEL_PRE, ""))
                post = str(self.model.get(ATTR_SB_MIN_LABEL_POST, ""))
                txt = f"{pre}{_fmt(sb_min)}{post}"
                w_txt = max(r.width() + 20.0, float(fm.horizontalAdvance(txt)) + 8.0)
                bot_rect = QRectF(r.center().x() - w_txt / 2.0, r.bottom() + 2.0, w_txt, 14.0)
                painter.drawText(bot_rect, Qt.AlignmentFlag.AlignCenter, txt)

            if self.model.get_bool(ATTR_SB_VALUE_LABEL, False):
                pre = str(self.model.get(ATTR_SB_VALUE_LABEL_PRE, ""))
                post = str(self.model.get(ATTR_SB_VALUE_LABEL_POST, ""))
                txt = f"{pre}{_fmt(cur_val)}{post}"
                w_txt = max(50.0, float(fm.horizontalAdvance(txt)) + 12.0)
                val_rect = QRectF(r.right() + 4.0, r.top(), w_txt, r.height())
                painter.drawText(val_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, txt)
        else:
            if self.model.get_bool(ATTR_SB_MIN_LABEL, False):
                pre = str(self.model.get(ATTR_SB_MIN_LABEL_PRE, ""))
                post = str(self.model.get(ATTR_SB_MIN_LABEL_POST, ""))
                txt = f"{pre}{_fmt(sb_min)}{post}"
                w_txt = max(36.0, float(fm.horizontalAdvance(txt)) + 6.0)
                left_rect = QRectF(r.left() - w_txt - 4.0, r.top(), w_txt, r.height())
                painter.drawText(left_rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, txt)

            if self.model.get_bool(ATTR_SB_MAX_LABEL, False):
                pre = str(self.model.get(ATTR_SB_MAX_LABEL_PRE, ""))
                post = str(self.model.get(ATTR_SB_MAX_LABEL_POST, ""))
                txt = f"{pre}{_fmt(sb_max)}{post}"
                w_txt = max(36.0, float(fm.horizontalAdvance(txt)) + 6.0)
                right_rect = QRectF(r.right() + 4.0, r.top(), w_txt, r.height())
                painter.drawText(right_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, txt)

            if self.model.get_bool(ATTR_SB_VALUE_LABEL, False):
                pre = str(self.model.get(ATTR_SB_VALUE_LABEL_PRE, ""))
                post = str(self.model.get(ATTR_SB_VALUE_LABEL_POST, ""))
                txt = f"{pre}{_fmt(cur_val)}{post}"
                w_txt = max(r.width(), float(fm.horizontalAdvance(txt)) + 12.0)
                # Theo chuẩn ScrollbarWidget.java, nhãn giá trị của thanh trượt ngang nằm ở DƯỚI (BOTTOM)
                val_rect = QRectF(r.center().x() - w_txt / 2.0, r.bottom() + 2.0, w_txt, 16.0)
                painter.drawText(val_rect, Qt.AlignmentFlag.AlignCenter, txt)

        # Viền chọn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r.adjusted(1, 1, -1, -1))

        self._paint_border_labels(painter)
        painter.restore()

    def _step_delta(self) -> float:
        """Bước tăng/giảm một nấc khi bấm nút mũi tên đầu thanh trượt."""
        sb_min = float(self.model.get(ATTR_SB_MIN, 0.0))
        sb_max = float(self.model.get(ATTR_SB_MAX, 100.0))
        sb_inc = float(self.model.get(ATTR_SB_INC, 1.0))
        mag = sb_inc if sb_inc > 0 else max(1e-6, abs(sb_max - sb_min) * 0.05)
        return mag if sb_max >= sb_min else -mag

    def mousePressEvent(self, event):
        """Nhấp chuột vào nút mũi tên (±inc) hoặc rãnh/con trượt trên Scrollbar (chế độ Run)."""
        if event.button() == Qt.MouseButton.LeftButton and not self._is_design_mode_active():
            r = self.rect()
            pos = event.pos()
            if r.contains(pos):
                is_vertical = r.height() >= r.width()
                cur = self.get_value()
                step = self._step_delta()
                if is_vertical:
                    btn_h = min(14.0, max(8.0, r.height() * 0.22))
                    top_btn_r = QRectF(r.left(), r.top(), r.width(), btn_h)
                    bot_btn_r = QRectF(r.left(), r.bottom() - btn_h, r.width(), btn_h)
                    if top_btn_r.contains(pos):
                        self.set_value(cur + step)
                        self._dispatch_to_engine(self.current_value)
                        event.accept()
                        return
                    if bot_btn_r.contains(pos):
                        self.set_value(cur - step)
                        self._dispatch_to_engine(self.current_value)
                        event.accept()
                        return
                else:
                    btn_w = min(14.0, max(8.0, r.width() * 0.22))
                    left_btn_r = QRectF(r.left(), r.top(), btn_w, r.height())
                    right_btn_r = QRectF(r.right() - btn_w, r.top(), btn_w, r.height())
                    if left_btn_r.contains(pos):
                        self.set_value(cur - step)
                        self._dispatch_to_engine(self.current_value)
                        event.accept()
                        return
                    if right_btn_r.contains(pos):
                        self.set_value(cur + step)
                        self._dispatch_to_engine(self.current_value)
                        event.accept()
                        return

                self._is_dragging_thumb = True
                new_val = self._value_from_pos(pos)
                self.set_value(new_val)
                self._dispatch_to_engine(self.current_value)
                event.accept()
                return
        try:
            super().mousePressEvent(event)
        except TypeError:
            pass

    def mouseMoveEvent(self, event):
        """Kéo con trượt cập nhật giá trị thời gian thực."""
        if self._is_dragging_thumb and not self._is_design_mode_active():
            new_val = self._value_from_pos(event.pos())
            self.set_value(new_val)
            self._dispatch_to_engine(self.current_value)
            event.accept()
            return
        try:
            super().mouseMoveEvent(event)
        except TypeError:
            pass

    def mouseReleaseEvent(self, event):
        """Thả chuột kết thúc kéo thanh trượt."""
        if event.button() == Qt.MouseButton.LeftButton and self._is_dragging_thumb:
            self._is_dragging_thumb = False
            event.accept()
            return
        try:
            super().mouseReleaseEvent(event)
        except TypeError:
            pass

    def get_value(self) -> float:
        """Lấy giá trị hiện tại của thanh cuộn."""
        return float(self.model.get(ATTR_VALUE, self.current_value))

    def _dispatch_to_engine(self, new_val: float):
        """Lan truyền giá trị mới vào PMEEngine thời gian thực (PMMeasure, Event Board & biến đích)."""
        try:
            from pme.pme_engine import PMEEngine
            engine = PMEEngine.get_instance()
            if engine:
                target_var = (self.model.get_string(ATTR_TARGET_VAR, "") or "").strip() or self.name
                engine.set_gui_control_value(self.name, new_val)
                engine.update_variable(target_var, new_val)
                if engine.is_running() and hasattr(engine, "rule_engine") and target_var != self.name:
                    engine.rule_engine.notify_widget_changed(self.name)
        except Exception:
            pass

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính cho ScrollbarWidget (ScrollBarDialogSheet, OrtSheet, FarbSheet, OnChangeScriptSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.scrollbar_dialog_sheet import ScrollBarDialogSheet
        from gui.dlg.on_change_script_sheet import OnChangeScriptSheet
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        # JPAKMA ScrollBarWidget.java: addSheet(new ScrollBarDialogSheet(...), FRONT).
        pd.add_sheet(ScrollBarDialogSheet(pd), PropertyDialog.FRONT)
        # JPAKMA InteractiveWidgetBase: tab Event script luon them cuoi (BACK).
        pd.add_sheet(OnChangeScriptSheet(pd))
        return pd
