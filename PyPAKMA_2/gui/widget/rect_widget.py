"""
Ánh xạ từ RectWidget.java & ImageWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Khối hình chữ nhật đồ họa tùy biến màu sắc, hỗ trợ ảnh nhúng (Embedded GIF / Image),
co giãn bằng 2 điểm chéo P1 (trên-trái) / P2 (dưới-phải) như PAKMA.
"""
import os
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPixmap, QPolygonF

from gui.widget.widget import Widget
from gui.widget.resize_handle import TWO_CORNER_HANDLES
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_PREFIX_RECT, RECT_DEFAULT_WIDTH, RECT_DEFAULT_HEIGHT,
    RECT_COLOR_FILL, RECT_COLOR_BORDER, RECT_BORDER_WIDTH, RECT_CORNER_RADIUS,
    ATTR_IMAGE_DATA, ATTR_IMAGE_URL, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_COLOR,
    ATTR_CLASS, RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN, POINT_MARKER_MARGIN
)
from util.shape_style import border_width, is_filled


class RectWidget(Widget):
    """
    Khối hình chữ nhật đồ họa tùy biến màu sắc và hỗ trợ ảnh nhúng (Ánh xạ 1:1 từ RectWidget.java).
    """
    PREFIX = SHAPE_PREFIX_RECT
    # Tab Display hien checkbox 'To nen' cho widget nay (xem farb_sheet.py).
    supports_fill = True
    # PAKMA định nghĩa hình hộp bằng 2 điểm chéo P1 (trên-trái) / P2 (dưới-phải)
    # nên chỉ cần 2 tay nắm kéo. TÁI DÙNG cơ chế chung ở lớp Widget
    # (resize_handle_positions), không viết lại phép kéo.
    resize_handle_positions = TWO_CORNER_HANDLES
    # Phase 3: Rect tham gia ràng buộc P1/P2 live (khi cờ cài đặt bật).
    supports_point_binding = True
    supports_image_mask = True
    mask_kind = "shape"
    mask_supports_clip = False

    def __init__(self, name: str = f"{SHAPE_PREFIX_RECT}1", parent=None,
                 width: float = RECT_DEFAULT_WIDTH, height: float = RECT_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self.supports_shear = True
        self.has_labels = True

        # Thuộc tính thẩm mỹ
        self.fill_color = QColor(RECT_COLOR_FILL)
        self.border_color = QColor(RECT_COLOR_BORDER)
        self.border_width = RECT_BORDER_WIDTH
        self.corner_radius = RECT_CORNER_RADIUS
        self._image_pixmap: QPixmap = None

        # Seed gia tri mac dinh vao model CHI cho widget MOI (keo tu toolbar).
        # Widget nap tu file (model da co __CLASS__) giu nguyen du lieu file.
        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            self.model.set_color(ATTR_COLOR, self.fill_color)
            self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            self.model.put(ATTR_BORDER, self.border_width)

        self._load_image_from_model()
        self._init_handles()


    def _load_image_from_model(self):
        """Giải mã ảnh nhúng (hex GIF) hoặc nạp ảnh từ đường dẫn/URL theo chuẩn Java ImageWidget."""
        self._image_pixmap = None
        if not hasattr(self, "model") or not self.model:
            return

        embedded_hex = self.model.get_string(ATTR_IMAGE_DATA, "")
        if embedded_hex:
            try:
                data = bytes.fromhex(embedded_hex)
                pm = QPixmap()
                if pm.loadFromData(data):
                    self._image_pixmap = pm
                    return
            except Exception:
                pass

        img_path = self.model.get_string(ATTR_IMAGE_URL, "")
        if img_path:
            from util.resource_manager import get_image_path
            base = os.path.basename(img_path)
            res_path = get_image_path(base)
            if os.path.exists(res_path):
                self._image_pixmap = QPixmap(res_path)
            elif os.path.exists(img_path):
                self._image_pixmap = QPixmap(img_path)

    def update_from_model(self):
        """Cập nhật lại hình học, ảnh nhúng, viền và màu sắc từ model."""
        super().update_from_model()
        self._mask_embed_cache = None
        self._mask_prepared_cache = None
        self._image_pixmap = None
        self._load_image_from_model()
        if hasattr(self, "model") and self.model:
            # Doc border tu model; file khong co key -> 0 (giong JPAKMA default).
            self.border_width = border_width(self.model, 0.0)
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                self.border_color = bc

    def boundingRect(self) -> QRectF:
        """Khu vực bao quanh trong hệ tọa độ cục bộ (mở rộng cho 4 nhãn biên nếu có)."""
        margin = max(RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 4.0, POINT_MARKER_MARGIN)
        return self._expand_bounding_rect_for_labels(
            self._rect.adjusted(-margin, -margin, margin, margin)
        )

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # Trích xuất thuộc tính viền (model là source of truth)
        border_w = 0.0
        b_col = self.border_color
        filled = True
        if hasattr(self, "model") and self.model:
            border_w = border_width(self.model, 0.0)
            filled = is_filled(self.model)
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                b_col = bc
        from util.dash_utils import parse_dash_pattern
        dashes_str = self.model.get_string("dashes", "") if hasattr(self, "model") and self.model else ""
        dash_pattern = parse_dash_pattern(dashes_str) if dashes_str else []

        # Kiểm tra polygon (sheared rect p00..p03)
        has_poly = False
        poly = None
        if hasattr(self, "model") and self.model and self.model.contains("p00") and self.model.contains("p01"):
            p0 = self.model.get_point("p00", None)
            p1 = self.model.get_point("p01", None)
            p2 = self.model.get_point("p02", None)
            p3 = self.model.get_point("p03", None)
            if p0 and p1 and p2 and p3:
                poly = QPolygonF([
                    self.mapFromScene(QPointF(float(p0[0]), float(p0[1]))),
                    self.mapFromScene(QPointF(float(p1[0]), float(p1[1]))),
                    self.mapFromScene(QPointF(float(p2[0]), float(p2[1]))),
                    self.mapFromScene(QPointF(float(p3[0]), float(p3[1])))
                ])
                has_poly = True

        # 1. Nền: Bitmap Mask (Image/MultiImage liên kết hoặc ảnh nhúng) HOẶC màu tô + viền
        from gui.util.bitmap_mask import resolve_active_mask, paint_shape_mask
        from util.constants import MASK_MODE_OVERLAY
        mask_pm, mask_spec = resolve_active_mask(self)
        if mask_pm is None and self._image_pixmap and not self._image_pixmap.isNull():
            mask_pm = self._image_pixmap

        if mask_pm is None or mask_spec.mode == MASK_MODE_OVERLAY:
            fill_col = self.color if self.color else self.fill_color
            painter.setBrush(QBrush(fill_col) if filled else Qt.BrushStyle.NoBrush)
            if border_w > 0:
                pen = QPen(b_col, border_w)
                if dash_pattern:
                    pen.setDashPattern(dash_pattern)
                painter.setPen(pen)
            else:
                painter.setPen(Qt.PenStyle.NoPen)
            if has_poly:
                painter.drawPolygon(poly)
            else:
                painter.drawRect(r)

        if mask_pm is not None:
            paint_shape_mask(painter, self, mask_pm, mask_spec, r, clip_path=None)

        # 3. Khung viền đứt đoạn khi được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r.adjusted(1, 1, -1, -1))

        # 4. Marker P1/P2 (như PAKMA) khi được chọn: pill đẩy ngoài 2 góc chéo hộp bao.
        if self.isSelected() and self.resize_handle_positions == TWO_CORNER_HANDLES:
            self.paint_bbox_point_markers(painter, r)

        # 5. Vẽ 4 nhãn biên (Top / Bottom / Left / Right) nếu có
        self._paint_border_labels(painter)

        painter.restore()

    def collect_point_marker_specs(self) -> list:
        from gui.widget.point_marker_overlay import bbox_marker_specs
        return bbox_marker_specs(self, self.rect())

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho RectWidget (Geometry, Display, Coordinate system).
        Ảnh được tách riêng sang đối tượng ImageWidget; RectWidget vẫn giữ
        render `_image_pixmap` để tương thích ngược khi mở file JPAKMA cũ."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.bitmap_mask_sheet import BitmapMaskSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        # Tab Geometry thống nhất: Đa điểm (P1/P2) mặc định + 1 điểm & Kích thước (Công thức).
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(BitmapMaskSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        return pd
