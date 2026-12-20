"""
Ánh xạ từ VectorWidget.java / SimpleArrowWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (simplearrow.gif).
Mũi tên vector toán học / vật lý (v, F, a) hỗ trợ đầy đủ 7 kiểu đầu/đuôi (Arrowhead, Arrowtail, Flat, Ring,
Left hook, Right hook, None), thân đơn/thân kép (Shaft style), độ dày nét và nét đứt (Dashes).
Kế thừa ArrowWidget và dùng ArrowWidgetModifier: kéo điểm ngọn để vừa xoay 360 độ vừa co giãn độ dài vector.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPainterPath

from gui.widget.arrow_widget import ArrowWidget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_VECTOR, VECTOR_DEFAULT_WIDTH, VECTOR_DEFAULT_HEIGHT,
    VECTOR_COLOR_LINE, VECTOR_COLOR_HEAD, VECTOR_LINE_WIDTH,
    ATTR_DESIGN_HEAD, ATTR_DESIGN_FOOT, ATTR_DESIGN_SHAFT,
    ATTR_BORDER_COLOR, ATTR_LINE_WIDTH, ATTR_LINE_DASHES, ATTR_ALL_DASHED,
    ATTR_HEAD_POS, ATTR_TAIL_POS, ATTR_BREADTH,
    ARROW_DESIGN_NONE, ARROW_DESIGN_ANGLE, ARROW_DESIGN_BACKANGLE,
    ARROW_DESIGN_FLAT, ARROW_DESIGN_RING, ARROW_DESIGN_LHOOK,
    ARROW_DESIGN_RHOOK, ARROW_DESIGN_HEUER,
    ARROW_DESIGN_SIMPLE_SHAFT, ARROW_DESIGN_DOUBLE_SHAFT
)


class VectorWidget(ArrowWidget):
    """
    Mũi tên vector toán học / vật lý (v, F, a) (Ánh xạ 1:1 từ VectorWidget.java / simplearrow.gif).
    Hỗ trợ 7 kiểu đầu/đuôi, thân đơn/kép, nét đứt, bám sát hướng vector 360 độ.
    """
    PREFIX = SHAPE_PREFIX_VECTOR
    # SimpleArrowSheet (Vector Properties) quản lý Line Width & Dashes; Display chỉ giữ màu thân/đầu & Opacity.
    supports_border_width = False
    supports_dashes = False

    def __init__(self, name: str = f"{SHAPE_PREFIX_VECTOR}1", parent=None,
                 width: float = VECTOR_DEFAULT_WIDTH, height: float = VECTOR_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)

        self.line_color = QColor(VECTOR_COLOR_LINE)
        self.head_color = QColor(VECTOR_COLOR_HEAD)
        # Dong bo fill_color / border_color (thuoc ke ArrowWidget) voi line/head
        # de base Widget.update_from_model set fill_color = model['color'] (line)
        # khong gay ra drift khi mo Properties ROI + OK khong sua.
        self.fill_color = QColor(self.line_color)
        self.border_color = QColor(self.head_color)
        self.line_width = VECTOR_LINE_WIDTH
        self.breadth = 20.0
        self.head_design = ARROW_DESIGN_ANGLE
        self.foot_design = ARROW_DESIGN_FLAT
        self.shaft_design = ARROW_DESIGN_SIMPLE_SHAFT
        self.dashes: Optional[str] = None
        self.all_dashed: bool = False
        self.head_pos: float = 1.0
        self.tail_pos: float = 0.0

        if hasattr(self, "model") and self.model:
            self._load_vector_attrs_from_model()
            has_color = "color" in self.model.data
            has_border = "bordercolor" in self.model.data or ATTR_BORDER_COLOR in self.model.data
            if has_color:
                c = get_color(self.model, "color", None)
                if c:
                    self.line_color = QColor(c)
                    self.fill_color = QColor(c)
            else:
                self.model.set_color("color", self.line_color)
            if has_border:
                hc = (get_color(self.model, "bordercolor", None)
                      or get_color(self.model, ATTR_BORDER_COLOR, None))
                if hc:
                    self.head_color = QColor(hc)
                    self.border_color = QColor(hc)
            elif has_color:
                # File JPAKMA cũ chỉ lưu `color` (không có bordercolor) -> đầu/chân kế thừa màu thân.
                self.head_color = QColor(self.line_color)
                self.border_color = QColor(self.line_color)
            else:
                self.model.set_color("bordercolor", self.head_color)

    def _load_vector_attrs_from_model(self):
        """Nạp các thuộc tính thiết kế vector từ WidgetModel."""
        if not hasattr(self, "model") or not self.model:
            return
        self.head_design = self.model.get_int(ATTR_DESIGN_HEAD, ARROW_DESIGN_ANGLE)
        if self.head_design == ARROW_DESIGN_HEUER:
            self.head_design = ARROW_DESIGN_ANGLE
        self.foot_design = self.model.get_int(ATTR_DESIGN_FOOT, ARROW_DESIGN_FLAT)
        if self.foot_design == ARROW_DESIGN_HEUER:
            self.foot_design = ARROW_DESIGN_ANGLE
        self.shaft_design = self.model.get_int(ATTR_DESIGN_SHAFT, ARROW_DESIGN_SIMPLE_SHAFT)
        self.breadth = self.model.get_double(ATTR_BREADTH, 20.0)
        self.line_width = self.model.get_double(ATTR_LINE_WIDTH, VECTOR_LINE_WIDTH)
        dash_str = self.model.get(ATTR_LINE_DASHES, None)
        self.dashes = str(dash_str).strip() if dash_str else None
        self.all_dashed = self.model.get_bool(ATTR_ALL_DASHED, False)
        self.head_pos = max(0.0, min(1.0, self.model.get_double(ATTR_HEAD_POS, 1.0)))
        self.tail_pos = max(0.0, min(1.0, self.model.get_double(ATTR_TAIL_POS, 0.0)))

    def update_from_model(self):
        """Cập nhật tọa độ, kích thước và kiểu dáng vector sau khi lưu PropertyDialog."""
        super().update_from_model()
        self._load_vector_attrs_from_model()
        # Vector co 2 mau rieng biet (line_color + head_color). Base class
        # Widget/ArrowWidget chi sync fill_color va border_color; 2 attr nay
        # phai duoc cap nhat o day de phan anh mau user chon trong FarbSheet.
        if hasattr(self, "model") and self.model:
            c = get_color(self.model, "color", None)
            if c:
                self.line_color = QColor(c)
                self.fill_color = QColor(c)
            hc = (get_color(self.model, "bordercolor", None)
                  or get_color(self.model, ATTR_BORDER_COLOR, None))
            if hc:
                self.head_color = QColor(hc)
                self.border_color = QColor(hc)
            elif c:
                self.head_color = QColor(c)
                self.border_color = QColor(c)
        self.update()

    def _apply_dash_pattern(self, pen: QPen, dash_str: Optional[str]):
        """Thiết lập mẫu nét đứt cho QPen từ chuỗi cấu hình (ví dụ: '5 5', '10 5')."""
        if not dash_str:
            pen.setStyle(Qt.PenStyle.SolidLine)
            return
        try:
            parts = [float(p) for p in dash_str.replace(",", " ").split() if p.strip()]
            if len(parts) >= 2:
                pen.setDashPattern(parts)
            else:
                pen.setStyle(Qt.PenStyle.DashLine)
        except Exception:
            pen.setStyle(Qt.PenStyle.DashLine)

    def _draw_design_shape(self, painter: QPainter, design: int, pos: QPointF,
                           ux: float, uy: float, nx: float, ny: float, is_tip: bool):
        """
        Vẽ chi tiết hình dáng đầu/đuôi vector theo 7 kiểu chuẩn:
        0: None, 1: Angle, 2: Backangle, 3: Flat, 4: Ring, 5: Left Hook, 6: Right Hook.
        (Giá trị legacy 7/Heuer được ánh xạ về 1/Angle để tương thích file .pap cũ.)
        """
        if design == ARROW_DESIGN_NONE:
            return

        breadth = max(6.0, self.breadth)
        b2 = breadth / 2.0
        # Chiều dài đầu mũi tên (dọc theo vector)
        l = 2.0 * breadth / 3.0

        # Hướng quay ngược về phía thân vector:
        # Nếu là đầu ngọn (is_tip = True): quay lùi về phía gốc (-ux, -uy)
        # Nếu là đuôi gốc (is_tip = False): quay tiến về phía ngọn (ux, uy)
        dir_x = -ux if is_tip else ux
        dir_y = -uy if is_tip else uy

        if design in (ARROW_DESIGN_ANGLE, ARROW_DESIGN_HEUER):
            # 1. Mũi nhọn chuẩn (Arrowhead): 2 cánh xòe về phía thân
            p_barb1 = pos + QPointF(dir_x * l + nx * b2, dir_y * l + ny * b2)
            p_barb2 = pos + QPointF(dir_x * l - nx * b2, dir_y * l - ny * b2)
            painter.drawLine(pos, p_barb1)
            painter.drawLine(pos, p_barb2)

        elif design == ARROW_DESIGN_BACKANGLE:
            # 2. Mũi vát ngược (Backangle): 2 cánh xòe hướng ra ngoài
            p_barb1 = pos - QPointF(dir_x * l + nx * b2, dir_y * l + ny * b2)
            p_barb2 = pos - QPointF(dir_x * l - nx * b2, dir_y * l - ny * b2)
            painter.drawLine(pos, p_barb1)
            painter.drawLine(pos, p_barb2)

        elif design == ARROW_DESIGN_FLAT:
            # 3. Thanh chắn vuông góc (Flat)
            foot_b = max(4.0, breadth - 2.0) / 2.0
            p_a = pos + QPointF(nx * foot_b, ny * foot_b)
            p_b = pos - QPointF(nx * foot_b, ny * foot_b)
            painter.drawLine(p_a, p_b)

        elif design == ARROW_DESIGN_RING:
            # 4. Khuyên tròn rỗng (Ring)
            ring_r = max(4.0, self.line_width * 2.2)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(pos, ring_r, ring_r)

        elif design == ARROW_DESIGN_LHOOK:
            # 5. Móc câu trái (Left hook)
            p_barb = pos + QPointF(dir_x * l + nx * b2, dir_y * l + ny * b2)
            painter.drawLine(pos, p_barb)

        elif design == ARROW_DESIGN_RHOOK:
            # 6. Móc câu phải (Right hook)
            p_barb = pos + QPointF(dir_x * l - nx * b2, dir_y * l - ny * b2)
            painter.drawLine(pos, p_barb)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        """Vẽ vector hoàn chỉnh với thân đơn/kép, đầu/đuôi đa kiểu dáng và nét đứt."""
        p1 = self.p_from
        p2 = self.p_to
        if math.isnan(p1.x()) or math.isnan(p1.y()) or math.isnan(p2.x()) or math.isnan(p2.y()):
            return

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        dx = p2.x() - p1.x()
        dy = p2.y() - p1.y()
        length = math.hypot(dx, dy)
        if length < 1e-4:
            length = 1e-4

        # Vector chỉ phương đơn vị dọc theo vector (từ gốc p1 đến ngọn p2)
        ux = dx / length
        uy = dy / length

        # Vector pháp tuyến vuông góc
        nx = -uy
        ny = ux

        # Vị trí thực tế của đầu và đuôi theo head_pos và tail_pos
        p_tail = p1 + QPointF(dx * self.tail_pos, dy * self.tail_pos)
        p_tip = p1 + QPointF(dx * self.head_pos, dy * self.head_pos)

        from gui.util.bitmap_mask import resolve_active_mask, paint_segment_mask
        from util.constants import MASK_MODE_OVERLAY
        mask_pm, mask_spec = resolve_active_mask(self)

        if mask_pm is None or mask_spec.mode == MASK_MODE_OVERLAY:
            # Nếu đầu hoặc đuôi là Ring, thụt thân lại một khoảng để không cắt ngang vòng tròn
            ring_offset = self.line_width * 2.2
            p_shaft_start = p_tail + QPointF(ux * ring_offset, uy * ring_offset) if self.foot_design == ARROW_DESIGN_RING else p_tail
            p_shaft_end = p_tip - QPointF(ux * ring_offset, uy * ring_offset) if self.head_design == ARROW_DESIGN_RING else p_tip

            # 1. Bút vẽ thân (Shaft pen)
            pen_shaft = QPen(self.line_color, max(1.0, self.line_width),
                              Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            self._apply_dash_pattern(pen_shaft, self.dashes)

            # 2. Bút vẽ đầu & đuôi (Decorations pen)
            pen_decor = QPen(self.head_color if self.head_color else self.line_color,
                             max(1.0, self.line_width),
                             Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            if self.all_dashed:
                self._apply_dash_pattern(pen_decor, self.dashes)

            # 3. Vẽ thân vector (Thân đơn hoặc Thân kép)
            painter.setPen(pen_shaft)
            if self.shaft_design == ARROW_DESIGN_DOUBLE_SHAFT:
                # Hai đường song song cách nhau bởi line_width
                off_x = nx * max(2.0, self.line_width)
                off_y = ny * max(2.0, self.line_width)
                painter.drawLine(p_shaft_start + QPointF(off_x, off_y), p_shaft_end + QPointF(off_x, off_y))
                painter.drawLine(p_shaft_start - QPointF(off_x, off_y), p_shaft_end - QPointF(off_x, off_y))
            else:
                painter.drawLine(p_shaft_start, p_shaft_end)

            # 4. Vẽ đuôi vector (Foot decoration)
            painter.setPen(pen_decor)
            self._draw_design_shape(painter, self.foot_design, p_tail, ux, uy, nx, ny, is_tip=False)

            # 5. Vẽ đầu vector (Head decoration)
            self._draw_design_shape(painter, self.head_design, p_tip, ux, uy, nx, ny, is_tip=True)

        if mask_pm is not None:
            paint_segment_mask(painter, self, mask_pm, mask_spec, p_tail, p_tip,
                               default_thickness=max(20.0, self.breadth))

        painter.restore()
        self._draw_p1p2_markers(painter)

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho VectorWidget (SimpleArrowSheet, EndpunktSheet, FarbSheet, CoordinateSystemSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.simple_arrow_sheet import SimpleArrowSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.bitmap_mask_sheet import BitmapMaskSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        self._add_point_binding_sheets(pd)
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(BitmapMaskSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        # P1/P2 lo 2 điểm; bỏ Endpunkt/Fusspunkt để tránh trùng.
        pd.add_sheet(SimpleArrowSheet(pd), PropertyDialog.FRONT)
        return pd
