"""
Ánh xạ từ TouchpadWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Bàn điều khiển cảm ứng 2D (Touchpad) với 2 thanh cuộn cổ điển (Scrollbars) và mặt di chuột.
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPolygonF

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    COLOR_HANDLE_FILL, BAR_COLOR_BORDER,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD,
    INPUT_PREFIX_TOUCHPAD, TOUCHPAD_DEFAULT_WIDTH, TOUCHPAD_DEFAULT_HEIGHT,
    TOUCHPAD_MIN_X, TOUCHPAD_MAX_X, TOUCHPAD_MIN_Y, TOUCHPAD_MAX_Y,
    TOUCHPAD_COLOR_BG, TOUCHPAD_COLOR_BORDER, TOUCHPAD_COLOR_GRID, TOUCHPAD_COLOR_CROSS,
    TOUCHPAD_COLOR_FRAME_BORDER, TOUCHPAD_COLOR_PAD_WHITE, TOUCHPAD_COLOR_PAD_DEFAULT,
    TOUCHPAD_COLOR_SB_BORDER, TOUCHPAD_COLOR_SB_CORNER, TOUCHPAD_COLOR_SB_TRACK,
    TOUCHPAD_COLOR_SB_BTN_BORDER, TOUCHPAD_COLOR_SB_ARROW,
    TOUCHPAD_COLOR_SB_THUMB_BG, TOUCHPAD_COLOR_SB_THUMB_GRIP,
    ATTR_XMIN, ATTR_XMAX, ATTR_YMIN, ATTR_YMAX, ATTR_GRID, ATTR_FETCHED, ATTR_INVERT_Y,
    ATTR_VALUE_0, ATTR_VALUE_1, ATTR_TARGET_0, ATTR_TARGET_1,
    ATTR_CLASS, ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_DASHES,
    MENU_DRAW_GRID
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width


class TouchpadWidget(Widget):
    """
    Bàn di chuột cảm ứng 2D trên Canvas hoạt họa (Ánh xạ chuẩn 1:1 từ TouchpadWidget.java / touchpad.gif).
    Bao gồm mặt cảm ứng (TouchPanel), thanh cuộn dọc bên phải (sbV) và thanh cuộn ngang bên dưới (sbH).
    """
    PREFIX = INPUT_PREFIX_TOUCHPAD
    SB_SIZE = 15.0  # Độ rộng thanh cuộn chuẩn Java Swing

    def __init__(self, name: str = f"{INPUT_PREFIX_TOUCHPAD}1", parent=None,
                 width: float = TOUCHPAD_DEFAULT_WIDTH, height: float = TOUCHPAD_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.has_labels = True
        self._is_dragging_pad = False
        self._drag_mode: Optional[str] = None
        self._drag_thumb_offset: float = 0.0

        # Màu mặc định khớp 100% giữa canvas và Preview trong tab Display (FarbSheet)
        self.fill_color = QColor(TOUCHPAD_COLOR_PAD_DEFAULT)
        self.border_color = QColor(TOUCHPAD_COLOR_FRAME_BORDER)
        self.border_width = 1.0

        # Seed màu/viền mặc định vào model CHỈ cho đối tượng mới tạo từ bảng công cụ
        # (giữ nguyên dữ liệu tệp .pap cũ khi có ATTR_CLASS).
        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            if not self.model.contains(ATTR_COLOR):
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if not self.model.contains(ATTR_BORDER_COLOR):
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            if not self.model.contains(ATTR_BORDER):
                self.model.put(ATTR_BORDER, 1)

        self._init_handles()

        # Thiết lập dải giá trị mặc định trong model
        if not self.model.contains(ATTR_XMIN):
            self.model.put(ATTR_XMIN, TOUCHPAD_MIN_X)
            self.model.put(ATTR_XMAX, TOUCHPAD_MAX_X)
            self.model.put(ATTR_YMIN, TOUCHPAD_MIN_Y)
            self.model.put(ATTR_YMAX, TOUCHPAD_MAX_Y)
            self.model.put(ATTR_GRID, False)
            self.model.put(ATTR_VALUE_0, 0.0)  # Tọa độ X ban đầu
            self.model.put(ATTR_VALUE_1, 0.0)  # Tọa độ Y ban đầu

    def _get_bounds(self) -> tuple[float, float, float, float]:
        """Đọc dải giá trị (xmin, xmax, ymin, ymax) an toàn từ model."""
        xmin = float(self.model.get_double(ATTR_XMIN, TOUCHPAD_MIN_X))
        xmax = float(self.model.get_double(ATTR_XMAX, TOUCHPAD_MAX_X))
        ymin = float(self.model.get_double(ATTR_YMIN, TOUCHPAD_MIN_Y))
        ymax = float(self.model.get_double(ATTR_YMAX, TOUCHPAD_MAX_Y))
        if xmin > xmax:
            xmin, xmax = xmax, xmin
        if ymin > ymax:
            ymin, ymax = ymax, ymin
        return xmin, xmax, ymin, ymax

    def _default_invert_y(self) -> bool:
        """Mặc định Y-xuống (True) cho tệp gốc do JPAKMA tạo; Y-lên (False) cho PyPAKMA 2."""
        doc = None
        scene = self.scene()
        if scene is not None:
            doc = getattr(scene, "document", None)
        if doc is None and hasattr(self, "model") and self.model is not None:
            doc = getattr(self.model, "doc", None)
        creator = str(getattr(doc, "creator", "") or "").strip().upper()
        return creator.startswith("JPAKMA")

    def is_y_inverted(self) -> bool:
        """True nếu trục Y hướng xuống (ymin ở mép trên, ymax ở mép dưới — chuẩn JPAKMA)."""
        mdl = getattr(self, "model", None)
        if mdl is not None and mdl.contains(ATTR_INVERT_Y):
            return bool(mdl.get_bool(ATTR_INVERT_Y, False))
        return self._default_invert_y()

    def update_from_model(self):
        """Đồng bộ hình học, màu sắc/viền và kẹp giá trị hiện tại trong dải X/Y."""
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
            xmin, xmax, ymin, ymax = self._get_bounds()
            vx = float(self.model.get_double(ATTR_VALUE_0, 0.0))
            vy = float(self.model.get_double(ATTR_VALUE_1, 0.0))
            cvx = max(xmin, min(xmax, vx))
            cvy = max(ymin, min(ymax, vy))
            if cvx != vx:
                self.model.put(ATTR_VALUE_0, cvx)
            if cvy != vy:
                self.model.put(ATTR_VALUE_1, cvy)
        self.update()

    def get_pad_rect(self) -> QRectF:
        """Khu vực làm việc cảm ứng bên trong đường viền (trừ diện tích 2 thanh cuộn phải và dưới)."""
        r = self.rect()
        sb = self.SB_SIZE
        return QRectF(r.left() + 1.0, r.top() + 1.0, max(20.0, r.width() - sb - 2.0), max(20.0, r.height() - sb - 2.0))

    def get_v_scrollbar_rect(self) -> QRectF:
        """Khung hình chữ nhật của thanh cuộn dọc bên phải."""
        r = self.rect()
        pad_r = self.get_pad_rect()
        return QRectF(pad_r.right(), r.top() + 1.0, self.SB_SIZE, pad_r.height())

    def get_h_scrollbar_rect(self) -> QRectF:
        """Khung hình chữ nhật của thanh cuộn ngang bên dưới."""
        r = self.rect()
        pad_r = self.get_pad_rect()
        return QRectF(r.left() + 1.0, pad_r.bottom(), pad_r.width(), self.SB_SIZE)

    def _v_scrollbar_parts(self, track: QRectF):
        """Tính khung nút lên/xuống và con trượt dọc (dùng chung cho vẽ và bắt chuột)."""
        btn_size = min(track.width(), track.height() / 2.0)
        up_btn = QRectF(track.left(), track.top(), track.width(), btn_size)
        down_btn = QRectF(track.left(), track.bottom() - btn_size, track.width(), btn_size)
        usable_h = track.height() - 2.0 * btn_size
        thumb_rect = None
        thumb_h = 0.0
        if usable_h > 15.0:
            thumb_h = max(14.0, usable_h * 0.3)
            _, _, ymin, ymax = self._get_bounds()
            vy = float(self.model.get_double(ATTR_VALUE_1, 0.0))
            norm_y = (vy - ymin) / (ymax - ymin) if ymax != ymin else 0.5
            norm_y = max(0.0, min(1.0, norm_y))
            screen_frac_y = norm_y if self.is_y_inverted() else (1.0 - norm_y)
            thumb_y = track.top() + btn_size + screen_frac_y * (usable_h - thumb_h)
            thumb_rect = QRectF(track.left() + 1.0, thumb_y, track.width() - 2.0, thumb_h)
        return up_btn, down_btn, thumb_rect, btn_size, usable_h, thumb_h

    def _h_scrollbar_parts(self, track: QRectF):
        """Tính khung nút trái/phải và con trượt ngang (dùng chung cho vẽ và bắt chuột)."""
        btn_size = min(track.height(), track.width() / 2.0)
        left_btn = QRectF(track.left(), track.top(), btn_size, track.height())
        right_btn = QRectF(track.right() - btn_size, track.top(), btn_size, track.height())
        usable_w = track.width() - 2.0 * btn_size
        thumb_rect = None
        thumb_w = 0.0
        if usable_w > 15.0:
            thumb_w = max(14.0, usable_w * 0.3)
            xmin, xmax, _, _ = self._get_bounds()
            vx = float(self.model.get_double(ATTR_VALUE_0, 0.0))
            norm_x = (vx - xmin) / (xmax - xmin) if xmax != xmin else 0.5
            norm_x = max(0.0, min(1.0, norm_x))
            thumb_x = track.left() + btn_size + norm_x * (usable_w - thumb_w)
            thumb_rect = QRectF(thumb_x, track.top() + 1.0, thumb_w, track.height() - 2.0)
        return left_btn, right_btn, thumb_rect, btn_size, usable_w, thumb_w

    def val_to_pos(self, vx: float, vy: float, clamp: bool = True) -> QPointF:
        """Chuyển đổi giá trị vật lý (vx, vy) sang tọa độ điểm cục bộ trên Pad."""
        xmin, xmax, ymin, ymax = self._get_bounds()

        pad_r = self.get_pad_rect()
        norm_x = (vx - xmin) / (xmax - xmin) if xmax != xmin else 0.5
        norm_y = (vy - ymin) / (ymax - ymin) if ymax != ymin else 0.5
        if clamp:
            norm_x = max(0.0, min(1.0, norm_x))
            norm_y = max(0.0, min(1.0, norm_y))

        px = pad_r.left() + norm_x * pad_r.width()
        py = (pad_r.top() + norm_y * pad_r.height()) if self.is_y_inverted() else (pad_r.bottom() - norm_y * pad_r.height())
        return QPointF(px, py)

    def pos_to_val(self, pt: QPointF) -> tuple[float, float]:
        """Chuyển đổi tọa độ điểm chuột cục bộ sang giá trị vật lý (vx, vy)."""
        xmin, xmax, ymin, ymax = self._get_bounds()

        pad_r = self.get_pad_rect()
        norm_x = (pt.x() - pad_r.left()) / pad_r.width() if pad_r.width() > 0 else 0.5
        if pad_r.height() > 0:
            norm_y = (pt.y() - pad_r.top()) / pad_r.height() if self.is_y_inverted() else (pad_r.bottom() - pt.y()) / pad_r.height()
        else:
            norm_y = 0.5

        norm_x = max(0.0, min(1.0, norm_x))
        norm_y = max(0.0, min(1.0, norm_y))

        vx = xmin + norm_x * (xmax - xmin)
        vy = ymin + norm_y * (ymax - ymin)
        return vx, vy

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()
        sb = self.SB_SIZE
        pad_r = self.get_pad_rect()

        # 1. Mặt Pad cảm ứng (khớp màu mặc định #ECCFCF hoặc màu người dùng/màu động)
        painter.setPen(QPen(QColor(TOUCHPAD_COLOR_FRAME_BORDER), 1.0))
        base_col = self.color
        if base_col is not None and base_col.isValid():
            r_c, g_c, b_c, a_c = base_col.red(), base_col.green(), base_col.blue(), base_col.alpha()
            alpha_f = a_c / 255.0
            pad_bg = QColor(
                int(255 * (1.0 - alpha_f) + r_c * alpha_f),
                int(255 * (1.0 - alpha_f) + g_c * alpha_f),
                int(255 * (1.0 - alpha_f) + b_c * alpha_f),
            )
        else:
            pad_bg = QColor(self.fill_color)

        painter.setBrush(QBrush(pad_bg))
        painter.drawRect(pad_r)

        # 2. Lưới tọa độ (Grid) chuẩn JPAKMA: trục gốc (0, 0) đậm + ô lưới tương phản tốt
        if hasattr(self, "model") and self.model and self.model.get_bool(ATTR_GRID, False):
            self._paint_grid(painter, pad_r, pad_bg)

        # 3. Thanh cuộn dọc (Scrollbar V) bên phải
        v_track = self.get_v_scrollbar_rect()
        self._paint_scrollbar_v(painter, v_track)

        # 4. Thanh cuộn ngang (Scrollbar H) bên dưới
        h_track = self.get_h_scrollbar_rect()
        self._paint_scrollbar_h(painter, h_track)

        # 5. Khối vuông góc nối ở góc dưới - phải
        corner_rect = QRectF(pad_r.right(), pad_r.bottom(), sb, sb)
        painter.setPen(QPen(QColor(TOUCHPAD_COLOR_SB_BORDER), 1.0))
        painter.setBrush(QBrush(QColor(TOUCHPAD_COLOR_SB_CORNER)))
        painter.drawRect(corner_rect)

        # 6. Khung viền ngoài toàn bộ Touchpad (tôn trọng màu viền / độ dày / nét đứt từ Display)
        b_col = QColor(self.border_color)
        b_w = self.border_width
        dash_pattern = []
        if hasattr(self, "model") and self.model:
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                b_col = QColor(bc)
            b_w = border_width(self.model, 1.0)
            ds = self.model.get_string(ATTR_DASHES, "") or ""
            if ds:
                dash_pattern = parse_dash_pattern(ds)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if b_w > 0:
            fpen = QPen(b_col, b_w)
            if dash_pattern:
                fpen.setDashPattern(dash_pattern)
            painter.setPen(fpen)
            painter.drawRect(r)

        # Viền chọn khi đối tượng đang được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r.adjusted(1, 1, -1, -1))

        # 7. Vẽ điểm con trỏ (Crosshair Point) trên mặt Pad, tự thích ứng nền sáng/tối
        vx = float(self.model.get_double(ATTR_VALUE_0, 0.0))
        vy = float(self.model.get_double(ATTR_VALUE_1, 0.0))
        cross_pt = self.val_to_pos(vx, vy, clamp=True)
        luma = 0.299 * pad_bg.red() + 0.587 * pad_bg.green() + 0.114 * pad_bg.blue()
        if luma < 128.0:
            painter.setPen(QPen(Qt.GlobalColor.black, 1.2))
            painter.setBrush(QBrush(Qt.GlobalColor.white))
        else:
            painter.setPen(QPen(Qt.GlobalColor.white, 1.0))
            painter.setBrush(QBrush(Qt.GlobalColor.black))
        painter.drawEllipse(cross_pt, 3.0, 3.0)

        self._paint_border_labels(painter)
        painter.restore()

    def _paint_grid(self, painter: QPainter, pad_r: QRectF, pad_bg: QColor):
        """Vẽ hệ lưới tọa độ chuẩn JPAKMA: trục gốc (0, 0) đậm nét + ô lưới đều trong pad_r."""
        painter.save()
        painter.setClipRect(pad_r.adjusted(0.5, 0.5, -0.5, -0.5))

        luma = 0.299 * pad_bg.red() + 0.587 * pad_bg.green() + 0.114 * pad_bg.blue()
        if luma < 128.0:
            minor_col = QColor(248, 250, 252, 90)
            axis_col = QColor(255, 255, 255, 200)
        else:
            minor_col = QColor(51, 65, 85, 85)
            axis_col = QColor(30, 41, 59, 185)

        xmin, xmax, ymin, ymax = self._get_bounds()
        has_x0 = (xmin <= 0.0 <= xmax) and (xmax > xmin)
        has_y0 = (ymin <= 0.0 <= ymax) and (ymax > ymin)
        origin = self.val_to_pos(0.0, 0.0, clamp=False)
        x_anchor = origin.x() if has_x0 else pad_r.center().x()
        y_anchor = origin.y() if has_y0 else pad_r.center().y()

        grid_gap = max(14.0, min(28.0, min(pad_r.width(), pad_r.height()) / 5.0))

        # Các đường lưới phụ song song trục Y và X tỏa đều từ gốc neo
        painter.setPen(QPen(minor_col, 1.0, Qt.PenStyle.SolidLine))
        step = grid_gap
        while x_anchor + step < pad_r.right():
            x = x_anchor + step
            painter.drawLine(QPointF(x, pad_r.top()), QPointF(x, pad_r.bottom()))
            step += grid_gap
        step = grid_gap
        while x_anchor - step > pad_r.left():
            x = x_anchor - step
            painter.drawLine(QPointF(x, pad_r.top()), QPointF(x, pad_r.bottom()))
            step += grid_gap

        step = grid_gap
        while y_anchor + step < pad_r.bottom():
            y = y_anchor + step
            painter.drawLine(QPointF(pad_r.left(), y), QPointF(pad_r.right(), y))
            step += grid_gap
        step = grid_gap
        while y_anchor - step > pad_r.top():
            y = y_anchor - step
            painter.drawLine(QPointF(pad_r.left(), y), QPointF(pad_r.right(), y))
            step += grid_gap

        # Trục gốc (0, 0) đậm nét khi 0 nằm trong dải giá trị; ngược lại vẽ đường tâm nét đứt mảnh
        if has_x0:
            painter.setPen(QPen(axis_col, 1.6, Qt.PenStyle.SolidLine))
        else:
            painter.setPen(QPen(minor_col, 1.0, Qt.PenStyle.DashLine))
        painter.drawLine(QPointF(x_anchor, pad_r.top()), QPointF(x_anchor, pad_r.bottom()))

        if has_y0:
            painter.setPen(QPen(axis_col, 1.6, Qt.PenStyle.SolidLine))
        else:
            painter.setPen(QPen(minor_col, 1.0, Qt.PenStyle.DashLine))
        painter.drawLine(QPointF(pad_r.left(), y_anchor), QPointF(pad_r.right(), y_anchor))

        painter.restore()

    def _paint_scrollbar_v(self, painter: QPainter, track: QRectF):
        """Vẽ thanh cuộn dọc phong cách Java Swing cổ điển."""
        painter.setPen(QPen(QColor(TOUCHPAD_COLOR_SB_BORDER), 1.0))
        painter.setBrush(QBrush(QColor(TOUCHPAD_COLOR_SB_TRACK)))
        painter.drawRect(track)

        up_btn, down_btn, thumb_rect, _btn_size, _usable_h, _thumb_h = self._v_scrollbar_parts(track)
        self._paint_button(painter, up_btn, "up")
        self._paint_button(painter, down_btn, "down")
        if thumb_rect is not None:
            self._paint_thumb(painter, thumb_rect, horizontal=False)

    def _paint_scrollbar_h(self, painter: QPainter, track: QRectF):
        """Vẽ thanh cuộn ngang phong cách Java Swing cổ điển."""
        painter.setPen(QPen(QColor(TOUCHPAD_COLOR_SB_BORDER), 1.0))
        painter.setBrush(QBrush(QColor(TOUCHPAD_COLOR_SB_TRACK)))
        painter.drawRect(track)

        left_btn, right_btn, thumb_rect, _btn_size, _usable_w, _thumb_w = self._h_scrollbar_parts(track)
        self._paint_button(painter, left_btn, "left")
        self._paint_button(painter, right_btn, "right")
        if thumb_rect is not None:
            self._paint_thumb(painter, thumb_rect, horizontal=True)

    def _paint_button(self, painter: QPainter, r: QRectF, direction: str):
        """Vẽ nút bấm đầu thanh cuộn kèm mũi tên chỉ hướng."""
        painter.setPen(QPen(QColor(TOUCHPAD_COLOR_SB_BTN_BORDER), 1.0))
        painter.setBrush(QBrush(QColor(TOUCHPAD_COLOR_SB_CORNER)))
        painter.drawRect(r)

        # Mũi tên nhỏ 3 điểm
        cx = r.center().x()
        cy = r.center().y()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(TOUCHPAD_COLOR_SB_ARROW)))
        if direction == "up":
            poly = QPolygonF([QPointF(cx, cy - 2), QPointF(cx - 3, cy + 2), QPointF(cx + 3, cy + 2)])
        elif direction == "down":
            poly = QPolygonF([QPointF(cx, cy + 2), QPointF(cx - 3, cy - 2), QPointF(cx + 3, cy - 2)])
        elif direction == "left":
            poly = QPolygonF([QPointF(cx - 2, cy), QPointF(cx + 2, cy - 3), QPointF(cx + 2, cy + 3)])
        else:  # right
            poly = QPolygonF([QPointF(cx + 2, cy), QPointF(cx - 2, cy - 3), QPointF(cx - 2, cy + 3)])
        painter.drawPolygon(poly)

    def _paint_thumb(self, painter: QPainter, r: QRectF, horizontal: bool):
        """Vẽ con trượt thanh cuộn với 2 vạch gân nhỏ ở giữa."""
        painter.setPen(QPen(QColor(TOUCHPAD_COLOR_SB_BTN_BORDER), 1.0))
        painter.setBrush(QBrush(QColor(TOUCHPAD_COLOR_SB_THUMB_BG)))
        painter.drawRect(r)

        # Vẽ 2 vạch gân nhỏ
        painter.setPen(QPen(QColor(TOUCHPAD_COLOR_SB_THUMB_GRIP), 1.0))
        cx = r.center().x()
        cy = r.center().y()
        if horizontal:
            painter.drawLine(QPointF(cx - 2, r.top() + 3), QPointF(cx - 2, r.bottom() - 3))
            painter.drawLine(QPointF(cx + 2, r.top() + 3), QPointF(cx + 2, r.bottom() - 3))
        else:
            painter.drawLine(QPointF(r.left() + 3, cy - 2), QPointF(r.right() - 3, cy - 2))
            painter.drawLine(QPointF(r.left() + 3, cy + 2), QPointF(r.right() - 3, cy + 2))

    def _apply_values(self, vx: float, vy: float, dispatch: bool = True):
        """Ghi tọa độ (vx, vy) đã kẹp trong dải [min, max], cập nhật vẽ và đẩy vào engine."""
        xmin, xmax, ymin, ymax = self._get_bounds()
        cvx = max(xmin, min(xmax, float(vx)))
        cvy = max(ymin, min(ymax, float(vy)))
        self.model.put(ATTR_VALUE_0, cvx)
        self.model.put(ATTR_VALUE_1, cvy)
        if dispatch:
            self._dispatch_to_engine(cvx, cvy)
        self.update()

    def _vy_from_v_track(self, y_pos: float, track: QRectF, btn_size: float,
                         usable_h: float, thumb_h: float) -> float:
        """Quy đổi vị trí chuột dọc trên thanh cuộn sang giá trị Y vật lý."""
        _, _, ymin, ymax = self._get_bounds()
        span = max(1.0, usable_h - thumb_h)
        thumb_top = y_pos - self._drag_thumb_offset
        frac = (thumb_top - (track.top() + btn_size)) / span
        frac = max(0.0, min(1.0, frac))
        norm_y = frac if self.is_y_inverted() else (1.0 - frac)
        return ymin + norm_y * (ymax - ymin)

    def _vx_from_h_track(self, x_pos: float, track: QRectF, btn_size: float,
                         usable_w: float, thumb_w: float) -> float:
        """Quy đổi vị trí chuột ngang trên thanh cuộn sang giá trị X vật lý."""
        xmin, xmax, _, _ = self._get_bounds()
        span = max(1.0, usable_w - thumb_w)
        thumb_left = x_pos - self._drag_thumb_offset
        frac = (thumb_left - (track.left() + btn_size)) / span
        frac = max(0.0, min(1.0, frac))
        return xmin + frac * (xmax - xmin)

    def mousePressEvent(self, event):
        """Nhấp chuột vào pad hoặc 2 thanh cuộn dọc/ngang để chỉnh tọa độ (chế độ Run)."""
        if event.button() == Qt.MouseButton.LeftButton and not self._is_design_mode_active():
            pos = event.pos()
            pad_r = self.get_pad_rect()
            if pad_r.contains(pos):
                self._is_dragging_pad = True
                self._drag_mode = "pad"
                vx, vy = self.pos_to_val(pos)
                self._apply_values(vx, vy)
                event.accept()
                return

            xmin, xmax, ymin, ymax = self._get_bounds()
            cur_x = float(self.model.get_double(ATTR_VALUE_0, 0.0))
            cur_y = float(self.model.get_double(ATTR_VALUE_1, 0.0))

            v_track = self.get_v_scrollbar_rect()
            if v_track.contains(pos):
                up_btn, down_btn, thumb_rect, btn_size, usable_h, thumb_h = self._v_scrollbar_parts(v_track)
                step_y = (ymax - ymin) * 0.05 if ymax > ymin else 0.1
                delta_y = -step_y if self.is_y_inverted() else step_y
                if up_btn.contains(pos):
                    self._apply_values(cur_x, cur_y + delta_y)
                elif down_btn.contains(pos):
                    self._apply_values(cur_x, cur_y - delta_y)
                elif thumb_rect is not None and thumb_rect.contains(pos):
                    self._drag_mode = "scroll_v"
                    self._drag_thumb_offset = pos.y() - thumb_rect.top()
                elif usable_h > 15.0:
                    self._drag_mode = "scroll_v"
                    self._drag_thumb_offset = thumb_h / 2.0
                    new_y = self._vy_from_v_track(pos.y(), v_track, btn_size, usable_h, thumb_h)
                    self._apply_values(cur_x, new_y)
                event.accept()
                return

            h_track = self.get_h_scrollbar_rect()
            if h_track.contains(pos):
                left_btn, right_btn, thumb_rect, btn_size, usable_w, thumb_w = self._h_scrollbar_parts(h_track)
                step_x = (xmax - xmin) * 0.05 if xmax > xmin else 0.1
                if left_btn.contains(pos):
                    self._apply_values(cur_x - step_x, cur_y)
                elif right_btn.contains(pos):
                    self._apply_values(cur_x + step_x, cur_y)
                elif thumb_rect is not None and thumb_rect.contains(pos):
                    self._drag_mode = "scroll_h"
                    self._drag_thumb_offset = pos.x() - thumb_rect.left()
                elif usable_w > 15.0:
                    self._drag_mode = "scroll_h"
                    self._drag_thumb_offset = thumb_w / 2.0
                    new_x = self._vx_from_h_track(pos.x(), h_track, btn_size, usable_w, thumb_w)
                    self._apply_values(new_x, cur_y)
                event.accept()
                return

        try:
            super().mousePressEvent(event)
        except TypeError:
            pass

    def mouseMoveEvent(self, event):
        """Kéo rê chuột trên mặt pad hoặc thanh cuộn cập nhật tọa độ thời gian thực."""
        if not self._is_design_mode_active():
            if self._drag_mode == "pad" or self._is_dragging_pad:
                vx, vy = self.pos_to_val(event.pos())
                self._apply_values(vx, vy)
                event.accept()
                return
            if self._drag_mode == "scroll_v":
                v_track = self.get_v_scrollbar_rect()
                _, _, _, btn_size, usable_h, thumb_h = self._v_scrollbar_parts(v_track)
                if usable_h > 15.0:
                    cur_x = float(self.model.get_double(ATTR_VALUE_0, 0.0))
                    new_y = self._vy_from_v_track(event.pos().y(), v_track, btn_size, usable_h, thumb_h)
                    self._apply_values(cur_x, new_y)
                event.accept()
                return
            if self._drag_mode == "scroll_h":
                h_track = self.get_h_scrollbar_rect()
                _, _, _, btn_size, usable_w, thumb_w = self._h_scrollbar_parts(h_track)
                if usable_w > 15.0:
                    cur_y = float(self.model.get_double(ATTR_VALUE_1, 0.0))
                    new_x = self._vx_from_h_track(event.pos().x(), h_track, btn_size, usable_w, thumb_w)
                    self._apply_values(new_x, cur_y)
                event.accept()
                return
        try:
            super().mouseMoveEvent(event)
        except TypeError:
            pass

    def mouseReleaseEvent(self, event):
        """Thả chuột kết thúc kéo pad hoặc thanh cuộn."""
        if event.button() == Qt.MouseButton.LeftButton and (self._is_dragging_pad or self._drag_mode is not None):
            self._is_dragging_pad = False
            self._drag_mode = None
            event.accept()
            return
        try:
            super().mouseReleaseEvent(event)
        except TypeError:
            pass

    def hoverMoveEvent(self, event):
        """Chế độ Fetch mode (JPAKMA): tự bám chuột trong mặt pad không cần giữ nút trái."""
        if (not self._is_design_mode_active()
                and hasattr(self, "model") and self.model
                and self.model.get_bool(ATTR_FETCHED, False)):
            if self.get_pad_rect().contains(event.pos()):
                vx, vy = self.pos_to_val(event.pos())
                self._apply_values(vx, vy)
        super().hoverMoveEvent(event)

    def get_value(self, idx: int = 0) -> float:
        """Lấy giá trị theo trục (0: trục X / value0, 1: trục Y / value1)."""
        if idx == 0:
            return float(self.model.get_double(ATTR_VALUE_0, 0.0))
        elif idx == 1:
            return float(self.model.get_double(ATTR_VALUE_1, 0.0))
        return float(self.model.get_double("value", 0.0))

    def set_value(self, *args):
        """Thiết lập giá trị đã kẹp theo dải (hỗ trợ set_value(v) hoặc set_value(idx, v))."""
        xmin, xmax, ymin, ymax = self._get_bounds()
        if len(args) == 1:
            self.model.put(ATTR_VALUE_0, max(xmin, min(xmax, float(args[0]))))
        elif len(args) >= 2:
            idx = int(args[0])
            val = float(args[1])
            if idx == 0:
                self.model.put(ATTR_VALUE_0, max(xmin, min(xmax, val)))
            elif idx == 1:
                self.model.put(ATTR_VALUE_1, max(ymin, min(ymax, val)))
        self.update()

    def _dispatch_to_engine(self, vx: float, vy: float):
        """Lan truyền tọa độ mới vào PMEEngine thời gian thực (PMMeasure, Event Board & biến đích)."""
        try:
            from pme.pme_engine import PMEEngine
            engine = PMEEngine.get_instance()
            if engine:
                t0 = (self.model.get_string(ATTR_TARGET_0, "") or "").strip() or f"{self.name}_x"
                t1 = (self.model.get_string(ATTR_TARGET_1, "") or "").strip() or f"{self.name}_y"
                # Đồng bộ snapshot cho tên chính (PMMeasure chọn 'pad1') và hai trục mặc định
                engine.set_gui_control_value(self.name, vx)
                engine.set_gui_control_value(f"{self.name}_x", vx)
                engine.set_gui_control_value(f"{self.name}_y", vy)
                engine.update_variable(t0, vx)
                engine.update_variable(t1, vy)
                if engine.is_running() and hasattr(engine, "rule_engine") and self.name not in (t0, t1):
                    engine.rule_engine.notify_widget_changed(self.name)
        except Exception:
            pass

    def get_context_menu(self):
        """Tạo menu chuột phải cho TouchpadWidget với checkbox Draw grid (Ánh xạ TouchpadWidget.java)."""
        menu = super().get_context_menu()
        menu.addSeparator()
        from util.i18n import tr
        act_grid = menu.addAction(tr("menu.draw_grid", MENU_DRAW_GRID))
        act_grid.setCheckable(True)
        act_grid.setChecked(self.model.get_bool(ATTR_GRID, False))
        act_grid.toggled.connect(self._toggle_grid)
        return menu

    def _toggle_grid(self, checked: bool):
        """Bật / tắt vẽ lưới tọa độ trên Touchpad."""
        self.model.put(ATTR_GRID, checked)
        self.update()

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính cho TouchpadWidget (TouchpadDialogSheet, OrtSheet, FarbSheet, OnChangeScriptSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.touchpad_dialog_sheet import TouchpadDialogSheet
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.on_change_script_sheet import OnChangeScriptSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(TouchpadDialogSheet(pd), PropertyDialog.FRONT)
        # JPAKMA InteractiveWidgetBase: tab Event script luon them cuoi (BACK).
        pd.add_sheet(OnChangeScriptSheet(pd))
        return pd
