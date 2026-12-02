"""
Bổ sung cho bộ linh kiện PAKMA Borland Delphi 5.0:
  fneuelemente.pas: brechteckkette -> mrechteckketteclick
  pakconst.pas    : zWiderstandskette (id 4) -> TResistorChain (Rechteckkette)
Dãy N ô vuông mắc nối tiếp giữa 2 điểm mút - dùng vẽ điện trở / dây dẫn có
nhiều phần tử trong mạch điện (giống ký hiệu "khung điện trở" của PAKMA gốc).
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPolygonF

from gui.widget.arrow_widget import ArrowWidget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_RESISTOR_CHAIN, RESISTOR_CHAIN_DEFAULT_WIDTH, RESISTOR_CHAIN_DEFAULT_HEIGHT,
    RESISTOR_CHAIN_COUNT, RESISTOR_CHAIN_COLOR_FILL, RESISTOR_CHAIN_COLOR_BORDER,
    RESISTOR_CHAIN_BORDER_WIDTH, RESISTOR_CHAIN_BREADTH,
    RESISTOR_CHAIN_MIN_COUNT, RESISTOR_CHAIN_MAX_COUNT,
    ATTR_CHAIN_FACTOR_LENGTH, RESISTOR_CHAIN_FACTOR_LENGTH,
    RESISTOR_CHAIN_FACTOR_MIN, RESISTOR_CHAIN_FACTOR_MAX,
    RESISTOR_CHAIN_AUTO_WIDTH_FACTOR, RESISTOR_CHAIN_MIN_WIDTH,
    ATTR_BREADTH, ATTR_COUNT, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_COLOR, ATTR_DASHES,
    ATTR_TERM_VALUE, POINT_MARKER_MARGIN,
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width


class ResistorChainWidget(ArrowWidget):
    """
    Dãy ô vuông mắc nối tiếp (Ánh xạ TResistorChain của PAKMA Delphi).

    Số ô lấy từ ATTR_COUNT, chiều cao ô từ ATTR_BREADTH, màu / viền / nét đứt
    dùng chung tab FarbSheet như RectWidget.
    """
    PREFIX = SHAPE_PREFIX_RESISTOR_CHAIN
    # Tab Resistor chain quản lý độ dày nét (ATTR_BORDER); mạch điện trở luôn vẽ nét liền.
    supports_border_width = False
    supports_dashes = False

    def __init__(self, name: str = f"{SHAPE_PREFIX_RESISTOR_CHAIN}1", parent=None,
                 width: float = RESISTOR_CHAIN_DEFAULT_WIDTH,
                 height: float = RESISTOR_CHAIN_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.fill_color = QColor(RESISTOR_CHAIN_COLOR_FILL)
        self.border_color = QColor(RESISTOR_CHAIN_COLOR_BORDER)
        self.border_width = RESISTOR_CHAIN_BORDER_WIDTH
        self.breadth = RESISTOR_CHAIN_BREADTH
        # 0.9.0: số ô chạy theo biến (PAKMA w_anzahlbez). Giá trị tạm của mỗi
        # bước mô phỏng; None = không gắn biến -> dùng hằng số ATTR_COUNT.
        self._var_count: Optional[int] = None

        if hasattr(self, "model") and self.model:
            if ATTR_COLOR not in self.model.data:
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if ATTR_BORDER_COLOR not in self.model.data:
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            if ATTR_BORDER not in self.model.data:
                self.model.put(ATTR_BORDER, self.border_width)
            if ATTR_COUNT not in self.model.data:
                self.model.put(ATTR_COUNT, RESISTOR_CHAIN_COUNT)
            if ATTR_BREADTH not in self.model.data:
                self.model.put(ATTR_BREADTH, self.breadth)

    # ------------------------------------------------------------------
    # Thuộc tính hiển thị
    # ------------------------------------------------------------------
    def segment_count(self) -> int:
        # Ưu tiên số ô đang chạy theo biến (do set_value ghi mỗi bước, cùng
        # kênh valueterm/set_value với Clock); không có biến thì dùng hằng số.
        if self._var_count is not None:
            c = self._var_count
        elif hasattr(self, "model") and self.model:
            c = self.model.get_int(ATTR_COUNT, RESISTOR_CHAIN_COUNT)
        else:
            c = RESISTOR_CHAIN_COUNT
        return max(RESISTOR_CHAIN_MIN_COUNT, min(RESISTOR_CHAIN_MAX_COUNT, int(c)))

    def set_value(self, val):
        """Widget.apply_simulation_step() gọi mỗi bước khi model có `valueterm`
        (số ô gắn biến). Chỉ giữ giá trị tạm của bước chạy, không ghi lại vào
        model — đây không phải thuộc tính cần lưu."""
        try:
            v = int(round(float(val)))
        except (TypeError, ValueError):
            return
        self._var_count = max(RESISTOR_CHAIN_MIN_COUNT,
                              min(RESISTOR_CHAIN_MAX_COUNT, v))
        self.update()

    def update_from_model(self):
        super().update_from_model()
        # Bỏ gắn biến (valueterm rỗng) -> số ô quay về hằng số ATTR_COUNT.
        if not (hasattr(self, "model") and self.model
                and self.model.get_string(ATTR_TERM_VALUE, "")):
            self._var_count = None
        self.update()

    def chain_breadth(self) -> float:
        return self._layout()[1]

    def box_length(self) -> float:
        """Chiều dài một ô sau khi nhân f_l (PAKMA W_laenge)."""
        return self._layout()[0]

    def factor_length(self) -> float:
        """PAKMA f_l: Factor of rectangle length (0..1.5, mặc định 1)."""
        raw = RESISTOR_CHAIN_FACTOR_LENGTH
        if hasattr(self, "model") and self.model:
            raw = self.model.get_double(ATTR_CHAIN_FACTOR_LENGTH, RESISTOR_CHAIN_FACTOR_LENGTH)
        try:
            raw = float(raw)
        except (TypeError, ValueError):
            raw = RESISTOR_CHAIN_FACTOR_LENGTH
        return max(RESISTOR_CHAIN_FACTOR_MIN, min(RESISTOR_CHAIN_FACTOR_MAX, raw))

    def line_width(self, breadth: float = None) -> float:
        """PAKMA l_breite: 0 = tự động = round(0.5 * sqrt(bề rộng ô)), tối thiểu 1."""
        raw = RESISTOR_CHAIN_BORDER_WIDTH
        if hasattr(self, "model") and self.model:
            raw = border_width(self.model, RESISTOR_CHAIN_BORDER_WIDTH)
        try:
            raw = float(raw)
        except (TypeError, ValueError):
            raw = RESISTOR_CHAIN_BORDER_WIDTH
        if raw > 0:
            return raw
        b = self.chain_breadth() if breadth is None else breadth
        if not math.isfinite(b) or b <= 0:
            return max(1.0, round(0.5 * math.sqrt(max(0.0, RESISTOR_CHAIN_BREADTH))))
        return max(1.0, round(0.5 * math.sqrt(b)))

    def _layout(self) -> tuple:
        """(box_len, breadth, ux, uy, lead) - dựng một lần, không đệ quy.

        Bám công thức TWiderstandkette.Get_autobreite: chiều dài ô = 2/3 bước
        chia (giữ nguyên cách xếp cũ của PyPAKMA), nhân thêm f_l; bề rộng ô
        0 = tự động = 0.35 * chiều dài ô (tối thiểu 2).
        """
        p1, p2 = self.p_from, self.p_to
        dx = p2.x() - p1.x()
        dy = p2.y() - p1.y()
        length = math.hypot(dx, dy)
        if not math.isfinite(length) or length < 1e-4:
            return 1.0, max(RESISTOR_CHAIN_MIN_WIDTH, 6.0), 1.0, 0.0, 0.0

        ux, uy = dx / length, dy / length

        raw = RESISTOR_CHAIN_BREADTH
        if hasattr(self, "model") and self.model:
            raw = self.model.get_double(ATTR_BREADTH, RESISTOR_CHAIN_BREADTH)
        try:
            raw = float(raw)
        except (TypeError, ValueError):
            raw = RESISTOR_CHAIN_BREADTH
        auto_width = raw <= 0
        est_breadth = RESISTOR_CHAIN_BREADTH if auto_width else max(6.0, raw)

        n = self.segment_count()
        # 2 đầu chừa một đoạn dây dẫn ngắn nối vào ô đầu / ô cuối.
        lead = min(length * 0.12, est_breadth * 0.9)
        usable = max(1.0, length - 2.0 * lead)
        # Get_autobreite: W_laenge := round(0.6666 * W_lr / W_anzahl) roi * f_l
        base_len = max(1.0, 0.6666 * usable / n)

        box_len = max(1.0, base_len * self.factor_length())
        if auto_width:
            breadth = max(RESISTOR_CHAIN_MIN_WIDTH,
                          RESISTOR_CHAIN_AUTO_WIDTH_FACTOR * box_len)
        else:
            breadth = max(6.0, raw)
        return box_len, breadth, ux, uy, lead

    def _chain_colors(self):
        anim = getattr(self, "_anim_color", None)
        has_anim = isinstance(anim, QColor) and anim.isValid()
        fill_col = QColor(anim) if has_anim else (self.color if self.color else self.fill_color)
        b_col = self.border_color
        if hasattr(self, "model") and self.model:
            if not has_anim:
                fc = get_color(self.model, ATTR_COLOR, None)
                if fc:
                    fill_col = fc
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                b_col = bc
        return fill_col, b_col

    def _chain_pen(self) -> QPen:
        # PAKMA Borland Delphi 5.0 (elemente.pas TWiderstandkette.Zeichnen):
        # temp_linienmuster := ps_solid (mạch điện trở luôn dùng nét liền).
        b_w = self.line_width()   # PAKMA l_breite; 0 = tự động
        _, b_col = self._chain_colors()
        return QPen(b_col, max(0.4, b_w), Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.MiterJoin)

    # ------------------------------------------------------------------
    # Hình học
    # ------------------------------------------------------------------
    def _boxes(self):
        """Danh sách hình bình hành (4 điểm) của từng ô, tính theo p_from -> p_to."""
        p1, p2 = self.p_from, self.p_to
        box_len, breadth, ux, uy, lead = self._layout()
        length = math.hypot(p2.x() - p1.x(), p2.y() - p1.y())
        if length < 1e-4:
            return [], p1, p2

        half_b = breadth / 2.0
        nx, ny = -uy * half_b, ux * half_b

        n = self.segment_count()
        # Ô thứ i đặt giữa bước chia thứ i (PAKMA: tâm tại start + (2i-1)*W_pos),
        # nhờ vậy f_l > 1 chỉ làm các ô dài ra/chồng nhau chứ không tràn khỏi 2 mũi.
        usable = max(1.0, length - 2.0 * lead)
        step = usable / n
        boxes = []
        for i in range(n):
            c = lead + (i + 0.5) * step
            a_off = max(0.0, c - box_len / 2.0)
            b_off = min(length, c + box_len / 2.0)
            a = p1 + QPointF(ux * a_off, uy * a_off)
            b = p1 + QPointF(ux * b_off, uy * b_off)
            boxes.append(QPolygonF([
                a + QPointF(nx, ny),
                b + QPointF(nx, ny),
                b - QPointF(nx, ny),
                a - QPointF(nx, ny),
            ]))
        return boxes, p1, p2

    def boundingRect(self) -> QRectF:
        p1, p2 = self.p_from, self.p_to
        if math.isnan(p1.x()) or math.isnan(p1.y()):
            p1 = QPointF(0.0, 0.0)
        if math.isnan(p2.x()) or math.isnan(p2.y()):
            p2 = p1
        margin = max(self.chain_breadth() / 2.0 + self.line_width() + 8.0, POINT_MARKER_MARGIN)
        min_x = min(p1.x(), p2.x()) - margin
        min_y = min(p1.y(), p2.y()) - margin
        max_x = max(p1.x(), p2.x()) + margin
        max_y = max(p1.y(), p2.y()) + margin
        return QRectF(min_x, min_y, max_x - min_x, max_y - min_y)

    # ------------------------------------------------------------------
    # Vẽ
    # ------------------------------------------------------------------
    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem,
              widget: Optional[QWidget] = None):
        p1, p2 = self.p_from, self.p_to
        if math.isnan(p1.x()) or math.isnan(p1.y()) or math.isnan(p2.x()) or math.isnan(p2.y()):
            return

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        boxes, start, end = self._boxes()
        _, b_col = self._chain_colors()
        pen = self._chain_pen()
        fill_col, _ = self._chain_colors()

        # 1. Dây dẫn kết nối (nét liền SolidLine, chạy ngoài các ô)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if boxes:
            first_pts = boxes[0]
            last_pts = boxes[-1]
            # Nối từ start đến đầu ô đầu tiên
            painter.drawLine(start, QPointF((first_pts[0].x() + first_pts[3].x()) / 2.0,
                                            (first_pts[0].y() + first_pts[3].y()) / 2.0))
            # Nối giữa các ô liền kề
            for i in range(len(boxes) - 1):
                cur_out = QPointF((boxes[i][1].x() + boxes[i][2].x()) / 2.0,
                                  (boxes[i][1].y() + boxes[i][2].y()) / 2.0)
                next_in = QPointF((boxes[i + 1][0].x() + boxes[i + 1][3].x()) / 2.0,
                                  (boxes[i + 1][0].y() + boxes[i + 1][3].y()) / 2.0)
                painter.drawLine(cur_out, next_in)
            # Nối từ đuôi ô cuối cùng đến end
            painter.drawLine(QPointF((last_pts[1].x() + last_pts[2].x()) / 2.0,
                                     (last_pts[1].y() + last_pts[2].y()) / 2.0), end)
        else:
            painter.drawLine(start, end)

        # 2. Các ô điện trở
        painter.setBrush(QBrush(fill_col))
        painter.setPen(pen)
        for box in boxes:
            painter.drawPolygon(box)

        # 3. Viền chọn khi đang được chọn (không vẽ đè nét cắt ngang các ô)
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            for box in boxes:
                painter.drawPolygon(box)

        painter.restore()
        self._draw_p1p2_markers(painter)

    # ------------------------------------------------------------------
    # Thuộc tính
    # ------------------------------------------------------------------
    def create_property_dialog(self, parent=None):
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.resistor_chain_sheet import ResistorChainSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        self._add_point_binding_sheets(pd)
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        pd.add_sheet(ResistorChainSheet(pd), PropertyDialog.FRONT)
        return pd
