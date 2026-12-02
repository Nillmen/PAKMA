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
    ATTR_XMIN, ATTR_XMAX, ATTR_YMIN, ATTR_YMAX, ATTR_GRID, ATTR_FETCHED,
    ATTR_VALUE_0, ATTR_VALUE_1, ATTR_TARGET_0, ATTR_TARGET_1,
    ATTR_BORDER_COLOR, ATTR_DASHES,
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

    def get_pad_rect(self) -> QRectF:
        """Khu vực làm việc cảm ứng bên trong đường viền (trừ diện tích 2 thanh cuộn phải và dưới)."""
        r = self.rect()
        sb = self.SB_SIZE
        return QRectF(r.left() + 1.0, r.top() + 1.0, max(20.0, r.width() - sb - 2.0), max(20.0, r.height() - sb - 2.0))

    def val_to_pos(self, vx: float, vy: float) -> QPointF:
        """Chuyển đổi giá trị vật lý (vx, vy) sang tọa độ điểm cục bộ trên Pad."""
        xmin = float(self.model.get(ATTR_XMIN, TOUCHPAD_MIN_X))
        xmax = float(self.model.get(ATTR_XMAX, TOUCHPAD_MAX_X))
        ymin = float(self.model.get(ATTR_YMIN, TOUCHPAD_MIN_Y))
        ymax = float(self.model.get(ATTR_YMAX, TOUCHPAD_MAX_Y))

        pad_r = self.get_pad_rect()
        norm_x = (vx - xmin) / (xmax - xmin) if xmax != xmin else 0.5
        norm_y = (vy - ymin) / (ymax - ymin) if ymax != ymin else 0.5

        px = pad_r.left() + norm_x * pad_r.width()
        py = pad_r.bottom() - norm_y * pad_r.height()
        return QPointF(px, py)

    def pos_to_val(self, pt: QPointF) -> tuple[float, float]:
        """Chuyển đổi tọa độ điểm chuột cục bộ sang giá trị vật lý (vx, vy)."""
        xmin = float(self.model.get(ATTR_XMIN, TOUCHPAD_MIN_X))
        xmax = float(self.model.get(ATTR_XMAX, TOUCHPAD_MAX_X))
        ymin = float(self.model.get(ATTR_YMIN, TOUCHPAD_MIN_Y))
        ymax = float(self.model.get(ATTR_YMAX, TOUCHPAD_MAX_Y))

        pad_r = self.get_pad_rect()
        norm_x = (pt.x() - pad_r.left()) / pad_r.width() if pad_r.width() > 0 else 0.5
        norm_y = (pad_r.bottom() - pt.y()) / pad_r.height() if pad_r.height() > 0 else 0.5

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

        # 1. Khung viền ngoài toàn bộ Touchpad (tôn trọng màu viền / độ dày / nét đứt từ Display)
        b_col = QColor(TOUCHPAD_COLOR_FRAME_BORDER)
        b_w = 1.0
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

        # 2. Mặt Pad cảm ứng (Tông màu hồng nhạt hoặc pha từ thuộc tính color của model)
        painter.setPen(QPen(QColor(TOUCHPAD_COLOR_FRAME_BORDER), 1.0))
        # Màu nền pad
        pad_bg = QColor(TOUCHPAD_COLOR_PAD_WHITE)
        if self.color:
            # Pha màu color lên nền trắng
            r_c, g_c, b_c, a_c = self.color.red(), self.color.green(), self.color.blue(), self.color.alpha()
            alpha_f = a_c / 255.0
            pad_bg = QColor(
                int(255 * (1 - alpha_f) + r_c * alpha_f),
                int(255 * (1 - alpha_f) + g_c * alpha_f),
                int(255 * (1 - alpha_f) + b_c * alpha_f)
            )
        else:
            pad_bg = QColor(TOUCHPAD_COLOR_PAD_DEFAULT)

        painter.setBrush(QBrush(pad_bg))
        painter.drawRect(pad_r)

        # 3. Lưới tọa độ (Grid) nếu được bật
        if self.model.get(ATTR_GRID, False):
            painter.setPen(QPen(QColor(TOUCHPAD_COLOR_GRID), 1.0, Qt.PenStyle.DotLine))
            mid_x = pad_r.left() + pad_r.width() / 2.0
            mid_y = pad_r.top() + pad_r.height() / 2.0
            painter.drawLine(QPointF(mid_x, pad_r.top()), QPointF(mid_x, pad_r.bottom()))
            painter.drawLine(QPointF(pad_r.left(), mid_y), QPointF(pad_r.right(), mid_y))

        # 4. Thanh cuộn dọc (Scrollbar V) bên phải
        v_track = QRectF(pad_r.right(), r.top() + 1.0, sb, pad_r.height())
        self._paint_scrollbar_v(painter, v_track)

        # 5. Thanh cuộn ngang (Scrollbar H) bên dưới
        h_track = QRectF(r.left() + 1.0, pad_r.bottom(), pad_r.width(), sb)
        self._paint_scrollbar_h(painter, h_track)

        # 6. Khối vuông góc nối ở góc dưới - phải
        corner_rect = QRectF(pad_r.right(), pad_r.bottom(), sb, sb)
        painter.setPen(QPen(QColor(TOUCHPAD_COLOR_SB_BORDER), 1.0))
        painter.setBrush(QBrush(QColor(TOUCHPAD_COLOR_SB_CORNER)))
        painter.drawRect(corner_rect)

        # 7. Vẽ điểm con trỏ chữ thập (Crosshair Point) trên mặt Pad
        vx = float(self.model.get(ATTR_VALUE_0, 0.0))
        vy = float(self.model.get(ATTR_VALUE_1, 0.0))
        cross_pt = self.val_to_pos(vx, vy)

        # Vòng tròn hồng tâm nhỏ màu đỏ hoặc đen viền trắng
        painter.setPen(QPen(Qt.GlobalColor.black, 1.2))
        painter.setBrush(QBrush(Qt.GlobalColor.black))
        painter.drawEllipse(cross_pt, 2.5, 2.5)

        self._paint_border_labels(painter)
        painter.restore()

    def _paint_scrollbar_v(self, painter: QPainter, track: QRectF):
        """Vẽ thanh cuộn dọc phong cách Java Swing cổ điển."""
        # Nền rãnh trượt
        painter.setPen(QPen(QColor(TOUCHPAD_COLOR_SB_BORDER), 1.0))
        painter.setBrush(QBrush(QColor(TOUCHPAD_COLOR_SB_TRACK)))
        painter.drawRect(track)

        btn_size = track.width()
        # Nút mũi tên lên
        up_btn = QRectF(track.left(), track.top(), btn_size, btn_size)
        self._paint_button(painter, up_btn, "up")

        # Nút mũi tên xuống
        down_btn = QRectF(track.left(), track.bottom() - btn_size, btn_size, btn_size)
        self._paint_button(painter, down_btn, "down")

        # Con trượt (Thumb)
        usable_h = track.height() - 2 * btn_size
        if usable_h > 15:
            thumb_h = max(14.0, usable_h * 0.3)
            # Tọa độ Y theo vy (chuẩn hóa [0, 1])
            ymin = float(self.model.get(ATTR_YMIN, TOUCHPAD_MIN_Y))
            ymax = float(self.model.get(ATTR_YMAX, TOUCHPAD_MAX_Y))
            vy = float(self.model.get(ATTR_VALUE_1, 0.0))
            norm_y = (vy - ymin) / (ymax - ymin) if ymax != ymin else 0.5
            # Y = 1 ở trên cùng, Y = 0 ở dưới cùng
            thumb_y = track.top() + btn_size + (1.0 - norm_y) * (usable_h - thumb_h)
            thumb_rect = QRectF(track.left() + 1, thumb_y, btn_size - 2, thumb_h)
            self._paint_thumb(painter, thumb_rect, horizontal=False)

    def _paint_scrollbar_h(self, painter: QPainter, track: QRectF):
        """Vẽ thanh cuộn ngang phong cách Java Swing cổ điển."""
        # Nền rãnh trượt
        painter.setPen(QPen(QColor(TOUCHPAD_COLOR_SB_BORDER), 1.0))
        painter.setBrush(QBrush(QColor(TOUCHPAD_COLOR_SB_TRACK)))
        painter.drawRect(track)

        btn_size = track.height()
        # Nút mũi tên trái
        left_btn = QRectF(track.left(), track.top(), btn_size, btn_size)
        self._paint_button(painter, left_btn, "left")

        # Nút mũi tên phải
        right_btn = QRectF(track.right() - btn_size, track.top(), btn_size, btn_size)
        self._paint_button(painter, right_btn, "right")

        # Con trượt (Thumb)
        usable_w = track.width() - 2 * btn_size
        if usable_w > 15:
            thumb_w = max(14.0, usable_w * 0.3)
            xmin = float(self.model.get(ATTR_XMIN, TOUCHPAD_MIN_X))
            xmax = float(self.model.get(ATTR_XMAX, TOUCHPAD_MAX_X))
            vx = float(self.model.get(ATTR_VALUE_0, 0.0))
            norm_x = (vx - xmin) / (xmax - xmin) if xmax != xmin else 0.5
            thumb_x = track.left() + btn_size + norm_x * (usable_w - thumb_w)
            thumb_rect = QRectF(thumb_x, track.top() + 1, thumb_w, btn_size - 2)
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

    def mousePressEvent(self, event):
        """Nhấp chuột vào pad để di chuyển tâm chữ thập."""
        if event.button() == Qt.MouseButton.LeftButton and not getattr(self, "is_design_mode", False):
            pad_r = self.get_pad_rect()
            if pad_r.contains(event.pos()):
                self._is_dragging_pad = True
                vx, vy = self.pos_to_val(event.pos())
                self.model.put(ATTR_VALUE_0, vx)
                self.model.put(ATTR_VALUE_1, vy)
                self._dispatch_to_engine(vx, vy)
                self.update()
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        """Kéo rê chuột cập nhật tọa độ thời gian thực."""
        if self._is_dragging_pad and not getattr(self, "is_design_mode", False):
            vx, vy = self.pos_to_val(event.pos())
            self.model.put(ATTR_VALUE_0, vx)
            self.model.put(ATTR_VALUE_1, vy)
            self._dispatch_to_engine(vx, vy)
            self.update()
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        """Thả chuột kết thúc kéo pad."""
        if event.button() == Qt.MouseButton.LeftButton and self._is_dragging_pad:
            self._is_dragging_pad = False
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def get_value(self, idx: int = 0) -> float:
        """Lấy giá trị theo trục (0: trục X / value0, 1: trục Y / value1)."""
        if idx == 0:
            return float(self.model.get(ATTR_VALUE_0, 0.0))
        elif idx == 1:
            return float(self.model.get(ATTR_VALUE_1, 0.0))
        return float(self.model.get("value", 0.0))

    def set_value(self, *args):
        """Thiết lập giá trị (hỗ trợ set_value(v) hoặc set_value(idx, v))."""
        if len(args) == 1:
            self.model.put(ATTR_VALUE_0, float(args[0]))
        elif len(args) >= 2:
            idx = int(args[0])
            val = float(args[1])
            if idx == 0:
                self.model.put(ATTR_VALUE_0, val)
            elif idx == 1:
                self.model.put(ATTR_VALUE_1, val)
        self.update()

    def _dispatch_to_engine(self, vx: float, vy: float):
        """Lan truyền tọa độ mới vào PMEEngine thời gian thực (Interactive Steering)."""
        try:
            from pme.pme_engine import PMEEngine
            engine = PMEEngine.get_instance()
            if engine:
                t0 = self.model.get(ATTR_TARGET_0) or f"{self.name}_x"
                t1 = self.model.get(ATTR_TARGET_1) or f"{self.name}_y"
                engine.update_variable(t0, vx)
                engine.update_variable(t1, vy)
        except Exception:
            pass

    def get_context_menu(self):
        """Tạo menu chuột phải cho TouchpadWidget với checkbox Draw grid (Ánh xạ TouchpadWidget.java)."""
        menu = super().get_context_menu()
        menu.addSeparator()
        from util.i18n import tr
        act_grid = menu.addAction(tr("menu.draw_grid", MENU_DRAW_GRID))
        act_grid.setCheckable(True)
        act_grid.setChecked(bool(self.model.get(ATTR_GRID, False)))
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
