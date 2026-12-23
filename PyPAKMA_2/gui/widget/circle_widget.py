"""
Bổ sung cho bộ linh kiện PAKMA Borland Delphi 5.0:
  pakconst.pas: zKreis (id 6) -> TKreis-Komponente
  msutils.pas : zeichne_kreis(DC, Start, Ende, l_farb, f_farb)
                r = round(abstand_p_p(Start, Ende))
                ellipse(DC, Start.x - r, Start.y - r, Start.x + r, Start.y + r)

Hình tròn 2 điểm điều khiển:
  - Điểm 1 (p_from / Fusspunkt): Tâm hình tròn.
  - Điểm 2 (p_to / Endpunkt): Điểm nằm trên chu vi hình tròn xác định bán kính R.
  - Kế thừa ArrowWidget để dùng lại cơ chế 2 điểm mút (ArrowWidgetModifier)
    và liên kết công thức / mô phỏng, có thể kéo nhỏ đến R = 0 (biến mất hoàn toàn).
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPainterPath

from gui.widget.arrow_widget import ArrowWidget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_CIRCLE, CIRCLE_DEFAULT_RADIUS, CIRCLE_DEFAULT_WIDTH, CIRCLE_DEFAULT_HEIGHT,
    CIRCLE_COLOR_FILL, CIRCLE_COLOR_BORDER, CIRCLE_BORDER_WIDTH,
    ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_DASHES, ATTR_COLOR, ATTR_CLASS,
    ATTR_FROM, ATTR_TO, ATTR_BREADTH, ATTR_DESIGN_HEAD,
    CORNER_ANCHORS, POINT_MARKER_MARGIN,
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width, is_filled


class CircleWidget(ArrowWidget):
    """
    Hình tròn 2 điểm điều khiển (Ánh xạ TKreis của PAKMA Delphi: zKreis).
    - Tâm tại p_from (0, 0 cục bộ).
    - Điểm mút p_to nằm trên vành tròn xác định bán kính R = hypot(p_to.x, p_to.y).
    - Kéo p_to về trùng p_from thì R = 0 (hình tròn co lại biến mất hoàn toàn).
    - Tab Properties hỗ trợ FarbSheet (màu tô, viền), CoordinateSystemSheet và EndpunktSheet (công thức tọa độ 2 điểm).
    """
    PREFIX = SHAPE_PREFIX_CIRCLE
    DEFAULT_WIDTH = CIRCLE_DEFAULT_WIDTH
    DEFAULT_HEIGHT = CIRCLE_DEFAULT_HEIGHT
    supports_fill = True
    # Ràng buộc P1/P2 (Phase 3): circle là 2 điểm from(tâm)/to(vành).
    supports_point_binding = True
    point_geometry_kind = "fromto"
    supports_image_mask = True
    mask_kind = "shape"
    mask_supports_clip = True

    def __init__(self, name: str = f"{SHAPE_PREFIX_CIRCLE}1", parent=None,
                 width: float = CIRCLE_DEFAULT_WIDTH, height: float = CIRCLE_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)

        # Loại bỏ các thuộc tính đặc thù của mũi tên/vector
        self.breadth = None
        self.head_design = None
        if hasattr(self, "model") and self.model:
            self.model.remove(ATTR_BREADTH)
            self.model.remove(ATTR_DESIGN_HEAD)

        self.fill_color = QColor(CIRCLE_COLOR_FILL)
        self.border_color = QColor(CIRCLE_COLOR_BORDER)
        self.border_width = CIRCLE_BORDER_WIDTH

        # Khởi tạo mặc định cho widget mới (chưa có trong file .pap)
        # Điểm mút p_to mặc định đặt tại (CIRCLE_DEFAULT_RADIUS, 0) để có bán kính ban đầu
        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            self.model.set_color(ATTR_COLOR, self.fill_color)
            self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            self.model.put(ATTR_BORDER, self.border_width)
            self.p_from = QPointF(0.0, 0.0)
            self.p_to = QPointF(CIRCLE_DEFAULT_RADIUS, 0.0)
            sp = self.scenePos()
            self.model.set_point(ATTR_FROM, sp.x(), sp.y())
            self.model.set_point(ATTR_TO, sp.x() + CIRCLE_DEFAULT_RADIUS, sp.y())

        # Đảm bảo to_handle có ZValue cao hơn from_handle để khi R = 0 (2 điểm trùng nhau),
        # người dùng click chuột vẫn nắm được to_handle để kéo dãn bán kính ra ngoài.
        if hasattr(self, "arrow_modifier") and self.arrow_modifier:
            if hasattr(self.arrow_modifier, "to_handle"):
                self.arrow_modifier.to_handle.setZValue(51)
            self.arrow_modifier.update_positions(self.p_from, self.p_to)

    # ------------------------------------------------------------------
    # Bán kính & Hình học
    # ------------------------------------------------------------------
    def radius(self) -> float:
        """Bán kính R = khoảng cách giữa tâm (p_from) và điểm trên vành (p_to)."""
        return math.hypot(self.p_to.x() - self.p_from.x(), self.p_to.y() - self.p_from.y())

    def set_radius(self, r: float):
        """Thay đổi bán kính hình tròn (giữ nguyên hướng của p_to hiện tại)."""
        cur_r = self.radius()
        if cur_r > 1e-4:
            scale = float(r) / cur_r
            dx = (self.p_to.x() - self.p_from.x()) * scale
            dy = (self.p_to.y() - self.p_from.y()) * scale
        else:
            dx = float(r)
            dy = 0.0
        self.set_to_point(self.p_from.x() + dx, self.p_from.y() + dy)

    def rect(self) -> QRectF:
        """Khu vực nội dung hình chữ nhật ngoại tiếp hình tròn."""
        r = self.radius()
        return QRectF(-r, -r, 2.0 * r, 2.0 * r)

    def boundingRect(self) -> QRectF:
        """Khu vực bao quanh bao gồm cả viền và bán kính thao tác."""
        r = self.radius()
        if math.isnan(r) or not math.isfinite(r):
            r = 0.0
        margin = max(self._border_thickness() + 4.0, POINT_MARKER_MARGIN)
        return QRectF(-r - margin, -r - margin, 2.0 * (r + margin), 2.0 * (r + margin))

    def shape(self) -> QPainterPath:
        """Vùng bắt tương tác chuột. Khi R = 0 vẫn giữ một đĩa nhỏ bán kính 6px để chọn được."""
        path = QPainterPath()
        r = self.radius()
        if math.isnan(r) or not math.isfinite(r):
            r = 0.0
        hit_r = max(r, 6.0)
        path.addEllipse(QPointF(0.0, 0.0), hit_r, hit_r)
        return path

    def anchor_names(self) -> tuple:
        """Hỗ trợ cả điểm neo 2 mút, 4 hướng chính và 4 điểm vành chéo (tách x/y và gộp)."""
        return (
            "center", "centerx", "centery",
            "startx", "starty", "endx", "endy", "middlex", "middley",
            "left", "leftx", "lefty",
            "right", "rightx", "righty",
            "top", "topx", "topy",
            "bottom", "bottomx", "bottomy",
        ) + CORNER_ANCHORS

    def get_anchor_scene_pos(self, anchor: str) -> Optional[QPointF]:
        """Tọa độ Scene của điểm neo (rotation-safe qua mapToScene)."""
        anch = (anchor or "center").strip().lower()
        r = self.radius()
        if anch in ("center", "centerx", "centery", "start", "startx", "starty", "p1"):
            return self.mapToScene(self.p_from)
        if anch in ("end", "endx", "endy", "p2"):
            return self.mapToScene(self.p_to)
        if anch in ("left", "leftx", "lefty"):
            return self.mapToScene(QPointF(-r, 0.0))
        if anch in ("right", "rightx", "righty"):
            return self.mapToScene(QPointF(r, 0.0))
        if anch in ("top", "topx", "topy"):
            return self.mapToScene(QPointF(0.0, -r))
        if anch in ("bottom", "bottomx", "bottomy"):
            return self.mapToScene(QPointF(0.0, r))
        if anch in ("middle", "middlex", "middley"):
            mid = QPointF((self.p_from.x() + self.p_to.x()) / 2.0,
                          (self.p_from.y() + self.p_to.y()) / 2.0)
            return self.mapToScene(mid)
        # 4 neo cheo: tren hinh TRON nen nam TREN VANH (goc 45 do), khong phai goc
        # hop bao nhu vat khoi. d = r/sqrt(2) -> |(d, d)| = r.
        d = r / math.sqrt(2.0)
        corners = {
            "topleft": (-d, -d), "topleftx": (-d, -d), "toplefty": (-d, -d),
            "topright": (d, -d), "toprightx": (d, -d), "toprighty": (d, -d),
            "bottomleft": (-d, d), "bottomleftx": (-d, d), "bottomlefty": (-d, d),
            "bottomright": (d, d), "bottomrightx": (d, d), "bottomrighty": (d, d),
        }
        if anch in corners:
            px, py = corners[anch]
            return self.mapToScene(QPointF(px, py))
        return super().get_anchor_scene_pos(anchor)

    def relative_ref_points(self) -> list:
        """Circle: gộp P1 vào Center (P1) để hết trùng lặp; đủ 8 điểm trên vành (gồm 4 góc 45°) + P2."""
        return [
            ("Center", "Center (P1)"),
            ("P2", "Perimeter (P2)"),
            ("Top", "Top"),
            ("Bottom", "Bottom"),
            ("Left", "Left"),
            ("Right", "Right"),
            ("TopLeft", "TopLeft (45°)"),
            ("TopRight", "TopRight (45°)"),
            ("BottomLeft", "BottomLeft (45°)"),
            ("BottomRight", "BottomRight (45°)"),
        ]

    def canonical_ref_point(self, ref_point: str) -> str:
        low = (ref_point or "").strip().lower()
        if low in ("p1", "start"):
            return "Center"
        if low == "end":
            return "P2"
        return (ref_point or "").strip()

    # ------------------------------------------------------------------
    # Thuộc tính giao diện & Phong cách
    # ------------------------------------------------------------------
    def _border_thickness(self) -> float:
        if hasattr(self, "model") and self.model:
            return max(0.0, border_width(self.model, CIRCLE_BORDER_WIDTH))
        return self.border_width

    def _border_color(self) -> QColor:
        if hasattr(self, "model") and self.model:
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                return QColor(bc)
        return self.border_color

    def _fill_color(self) -> QColor:
        anim = getattr(self, "_anim_color", None)
        if isinstance(anim, QColor) and anim.isValid():
            return QColor(anim)
        if hasattr(self, "model") and self.model:
            c = get_color(self.model, ATTR_COLOR, None)
            if c:
                return QColor(c)
        return self.color if self.color else self.fill_color

    def _dash_pattern(self):
        if hasattr(self, "model") and self.model:
            dashes_str = self.model.get_string(ATTR_DASHES, "") or ""
            if dashes_str:
                return parse_dash_pattern(dashes_str)
        return []

    def update_from_model(self):
        """Đồng bộ lại hình học và thuộc tính màu sắc từ model."""
        super().update_from_model()
        self.border_width = self._border_thickness()
        self.breadth = None
        self.head_design = None

    # ------------------------------------------------------------------
    # Vẽ
    # ------------------------------------------------------------------
    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem,
              widget: Optional[QWidget] = None):
        r = self.radius()
        if math.isnan(r) or not math.isfinite(r):
            return

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        center = self.p_from  # Luôn là (0, 0) cục bộ
        border_w = self._border_thickness()
        filled = is_filled(self.model) if hasattr(self, "model") and self.model else True

        # Vẽ hình tròn khi bán kính > 0 (nếu r == 0 thì co nhỏ biến mất hoàn toàn)
        if r > 0.001:
            from gui.util.bitmap_mask import resolve_active_mask, paint_shape_mask
            from util.constants import MASK_MODE_CLIP, MASK_MODE_OVERLAY
            mask_pm, mask_spec = resolve_active_mask(self)

            def _draw_circle_border():
                if border_w > 0:
                    pen = QPen(self._border_color(), border_w, Qt.PenStyle.SolidLine)
                    dash = self._dash_pattern()
                    if dash:
                        pen.setDashPattern(dash)
                    painter.setPen(pen)
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.drawEllipse(center, r, r)

            if mask_pm is None or mask_spec.mode == MASK_MODE_OVERLAY:
                if border_w > 0:
                    pen = QPen(self._border_color(), border_w, Qt.PenStyle.SolidLine)
                    dash = self._dash_pattern()
                    if dash:
                        pen.setDashPattern(dash)
                    painter.setPen(pen)
                else:
                    painter.setPen(Qt.PenStyle.NoPen)

                painter.setBrush(QBrush(self._fill_color()) if filled else Qt.BrushStyle.NoBrush)
                painter.drawEllipse(center, r, r)

            if mask_pm is not None:
                c_rect = QRectF(center.x() - r, center.y() - r, 2.0 * r, 2.0 * r)
                clip_p = None
                if mask_spec.mode == MASK_MODE_CLIP:
                    clip_p = QPainterPath()
                    clip_p.addEllipse(c_rect)
                paint_shape_mask(painter, self, mask_pm, mask_spec, c_rect, clip_path=clip_p)
                if mask_spec.mode == MASK_MODE_CLIP:
                    _draw_circle_border()

        # Trạng thái được chọn (Selected)
        if self.isSelected():
            sel_pen = QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine)
            painter.setPen(sel_pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)

            if r > 0.001:
                # Vòng nét đứt bao quanh viền hình tròn
                painter.drawEllipse(center, r + 1.0, r + 1.0)
                # Đường nối từ tâm đến điểm mút bán kính hiển thị quan hệ bán kính
                radius_pen = QPen(QColor(COLOR_SELECTION_BORDER), 1.0, Qt.PenStyle.DotLine)
                painter.setPen(radius_pen)
                painter.drawLine(self.p_from, self.p_to)
            else:
                # Khi R = 0 (hình tròn đã biến mất), hiển thị dấu chấm tròn định vị tâm
                painter.drawEllipse(center, 4.0, 4.0)

        # Marker P1/P2 khi được chọn: P1 = tâm (pill nền tương phản), P2 = đẩy ra ngoài vành.
        if self.isSelected():
            self.paint_circle_point_markers(painter, self.p_from, self.p_to)

        painter.restore()

    # ------------------------------------------------------------------
    # Hộp thoại thuộc tính đa tab
    # ------------------------------------------------------------------
    def collect_point_marker_specs(self) -> list:
        from gui.widget.point_marker_overlay import circle_marker_specs
        return circle_marker_specs(self, self.p_from, self.p_to)

    def create_property_dialog(self, parent=None):
        """
        Tạo hộp thoại thuộc tính đa tab cho CircleWidget (PAKMA Delphi TKreis):
        - PointBindingSheet P1 (Tâm = from) và P2 (điểm vành = to), 5 chế độ
          như PAKMA (adapter from/to).
        - FarbSheet (Màu / Viền / Nét đứt)
        - CoordinateSystemSheet (Hệ tọa độ)

        Thay cho CircleCenterSheet/CircleRadiusSheet cũ: PAKMA định nghĩa Kreis
        bằng 2 điểm Start/Ende, nên P1/P2 là mô hình đúng và tổng quát hơn.
        """
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.bitmap_mask_sheet import BitmapMaskSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        # Tab Geometry thống nhất (song song P1/P2 và Công thức Tâm/Chu vi-Bán kính) đặt TRƯỚC Display.
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(BitmapMaskSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        return pd

