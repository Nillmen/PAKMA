"""
Ánh xạ từ OvalWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Khối hình bầu dục / quả cầu tròn đồ họa tùy biến màu sắc, ảnh nhúng và co giãn 8 chiều.
"""
import os
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPixmap, QPainterPath

from gui.widget.widget import Widget
from gui.widget.resize_handle import TWO_CORNER_HANDLES
from gui.util.color_codec import get_color
from util.dash_utils import parse_dash_pattern
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN, POINT_MARKER_MARGIN,
    SHAPE_PREFIX_OVAL, OVAL_DEFAULT_WIDTH, OVAL_DEFAULT_HEIGHT,
    OVAL_COLOR_FILL, OVAL_COLOR_BORDER, OVAL_BORDER_WIDTH,
    ATTR_START_ANGLE, ATTR_ARC_ANGLE, ATTR_BORDER_START_ANGLE, ATTR_BORDER_ARC_ANGLE,
    ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_DASHES, ATTR_COLOR,
    ATTR_IMAGE_DATA, ATTR_IMAGE_URL, ATTR_CLASS
)
from util.shape_style import border_width, is_filled


class OvalWidget(Widget):
    """
    Khối hình bầu dục / quả cầu tròn đồ họa (Ánh xạ từ OvalWidget.java).
    """
    PREFIX = SHAPE_PREFIX_OVAL
    # 2 tay nắm GÓC chéo P1 (trên-trái) / P2 (dưới-phải) như rect và mô hình
    # ràng buộc P1/P2 (adapter bbox) — nhất quán với marker P1/P2 trên canvas.
    resize_handle_positions = TWO_CORNER_HANDLES
    DEFAULT_WIDTH = OVAL_DEFAULT_WIDTH
    DEFAULT_HEIGHT = OVAL_DEFAULT_HEIGHT
    # Tab Display hien checkbox 'To nen' cho widget nay (xem farb_sheet.py).
    supports_fill = True
    # Ràng buộc P1/P2 (Phase 3): oval là hình khối bbox -> dùng adapter bbox
    # (P1 = góc trên-trái, P2 = góc dưới-phải), giống rect.
    supports_point_binding = True
    supports_image_mask = True
    mask_kind = "shape"
    mask_supports_clip = True

    # Hằng số thuộc tính XML (Ánh xạ 1:1 từ OvalWidget.java)
    ATTR_STARTANGLE = ATTR_START_ANGLE
    ATTR_ARCANGLE = ATTR_ARC_ANGLE
    ATTR_BORDERSTARTANGLE = ATTR_BORDER_START_ANGLE
    ATTR_BORDERARCANGLE = ATTR_BORDER_ARC_ANGLE

    def anchor_picker_layout(self) -> tuple:
        """Oval khong co goc: 5 diem neo (tam + 4 diem giua canh)."""
        return (
            ("top", 0, 1), ("left", 1, 0), ("center", 1, 1),
            ("right", 1, 2), ("bottom", 2, 1),
        )

    def __init__(self, name: str = f"{SHAPE_PREFIX_OVAL}1", parent=None,
                 width: float = OVAL_DEFAULT_WIDTH, height: float = OVAL_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self.supports_shear = True

        # Thuộc tính kiểu dáng / phong cách từ constants (Style & Aesthetics)
        self.fill_color = QColor(OVAL_COLOR_FILL)
        self.border_color = QColor(OVAL_COLOR_BORDER)
        self.border_width = OVAL_BORDER_WIDTH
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
        """Giải mã ảnh nhúng (hex) hoặc nạp ảnh từ đường dẫn/URL (chuẩn ImageWidget.java)."""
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
            self.border_width = border_width(self.model, 0.0)
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                self.border_color = bc

    def boundingRect(self) -> QRectF:
        """Khu vực bao quanh trong hệ tọa độ cục bộ (Qt tự tính toán affine transform trên scene)."""
        margin = max(RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 4.0, POINT_MARKER_MARGIN)
        return self._rect.adjusted(-margin, -margin, margin, margin)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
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
        dashes_str = self.model.get_string(ATTR_DASHES, "") if hasattr(self, "model") and self.model else ""
        dash_pattern = parse_dash_pattern(dashes_str) if dashes_str else []

        aa = int(self.model.get(self.ATTR_ARCANGLE, -1)) if hasattr(self, "model") and self.model else -1
        sa = int(self.model.get(self.ATTR_STARTANGLE, 0)) if hasattr(self, "model") and self.model else 0

        # 1. Nền: Bitmap Mask (Image/MultiImage liên kết hoặc ảnh nhúng) HOẶC màu tô + viền
        from gui.util.bitmap_mask import resolve_active_mask, paint_shape_mask
        from util.constants import MASK_MODE_CLIP, MASK_MODE_OVERLAY
        mask_pm, mask_spec = resolve_active_mask(self)
        if mask_pm is None and self._image_pixmap and not self._image_pixmap.isNull():
            mask_pm = self._image_pixmap

        def _oval_clip_path() -> QPainterPath:
            cp = QPainterPath()
            if aa >= 0:
                cp.moveTo(r.center())
                cp.arcTo(r, float(sa), float(aa))
                cp.closeSubpath()
            else:
                cp.addEllipse(r)
            return cp

        def _draw_oval_border():
            if border_w <= 0:
                return
            pen = QPen(b_col, border_w)
            if dash_pattern:
                pen.setDashPattern(dash_pattern)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            b2 = border_w / 2.0
            r_b = r.adjusted(b2, b2, -b2, -b2)
            if aa >= 0:
                baa = int(self.model.get(self.ATTR_BORDERARCANGLE, aa)) if self.model else aa
                bsa = int(self.model.get(self.ATTR_BORDERSTARTANGLE, sa)) if self.model else sa
                painter.drawArc(r_b, int(bsa * 16), int(baa * 16))
            else:
                painter.drawEllipse(r_b)

        if mask_pm is None or mask_spec.mode == MASK_MODE_OVERLAY:
            if border_w > 0:
                pen = QPen(b_col, border_w)
                if dash_pattern:
                    pen.setDashPattern(dash_pattern)
                painter.setPen(pen)
            else:
                painter.setPen(Qt.PenStyle.NoPen)
            fill_col = self.color if self.color else self.fill_color
            painter.setBrush(QBrush(fill_col) if filled else Qt.BrushStyle.NoBrush)

            if aa >= 0:
                painter.drawPie(r, int(sa * 16), int(aa * 16))
                _draw_oval_border()
            else:
                painter.drawEllipse(r)
                _draw_oval_border()

        if mask_pm is not None:
            clip_p = _oval_clip_path() if mask_spec.mode == MASK_MODE_CLIP else None
            # Tương thích JPAKMA: ảnh nhúng cũ trên OvalWidget (không có maskmode) vẫn cắt elip gọn
            if clip_p is None and mask_spec.has_embedded and not (self.model and self.model.contains("maskmode")):
                painter.save()
                painter.setClipPath(_oval_clip_path())
                paint_shape_mask(painter, self, mask_pm, mask_spec, r, clip_path=None)
                painter.restore()
            else:
                paint_shape_mask(painter, self, mask_pm, mask_spec, r, clip_path=clip_p)
            if mask_spec.mode == MASK_MODE_CLIP:
                _draw_oval_border()

        # 3. Khung viền đứt đoạn khi được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawEllipse(r.adjusted(1, 1, -1, -1))
            # Hộp bao NÉT ĐỨT nối P1 (trên-trái) và P2 (dưới-phải) — giúp hình
            # dung vùng chữ nhật mà 4 neo góc đang điều khiển.
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.0, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(r)

        # 4. Marker P1/P2 khi được chọn: pill đẩy ngoài 2 góc hộp bao (giống rect).
        if self.isSelected():
            self.paint_bbox_point_markers(painter, r)

        painter.restore()

    def collect_point_marker_specs(self) -> list:
        from gui.widget.point_marker_overlay import bbox_marker_specs
        return bbox_marker_specs(self, self.rect())

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho OvalWidget (Geometry, Display, Coordinate system).
        Ảnh được tách riêng sang đối tượng ImageWidget; OvalWidget vẫn giữ
        render `_image_pixmap` để tương thích ngược khi mở file JPAKMA cũ."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.bitmap_mask_sheet import BitmapMaskSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
        from gui.dlg.oval_arc_sheet import OvalArcSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(BitmapMaskSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        pd.add_sheet(OvalArcSheet(pd))
        return pd
