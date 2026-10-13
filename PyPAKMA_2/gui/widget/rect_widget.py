"""
Ánh xạ từ RectWidget.java & ImageWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Khối hình chữ nhật đồ họa tùy biến màu sắc, hỗ trợ ảnh nhúng (Embedded GIF / Image) và co giãn 8 chiều.
"""
import os
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPixmap, QPolygonF

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE,
    SHAPE_PREFIX_RECT, RECT_DEFAULT_WIDTH, RECT_DEFAULT_HEIGHT,
    RECT_COLOR_FILL, RECT_COLOR_BORDER, RECT_BORDER_WIDTH, RECT_CORNER_RADIUS,
    ATTR_IMAGE_DATA, ATTR_IMAGE_URL, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_COLOR,
    RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN
)


class RectWidget(Widget):
    """
    Khối hình chữ nhật đồ họa tùy biến màu sắc và hỗ trợ ảnh nhúng (Ánh xạ 1:1 từ RectWidget.java).
    """
    PREFIX = SHAPE_PREFIX_RECT

    def __init__(self, name: str = f"{SHAPE_PREFIX_RECT}1", parent=None,
                 width: float = RECT_DEFAULT_WIDTH, height: float = RECT_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self.supports_shear = True

        # Thuộc tính thẩm mỹ
        self.fill_color = QColor(RECT_COLOR_FILL)
        self.border_color = QColor(RECT_COLOR_BORDER)
        self.border_width = 0.0
        self.corner_radius = 0.0
        self._image_pixmap: QPixmap = None

        if hasattr(self, "model") and self.model:
            if "color" not in self.model.data:
                self.model.set_color("color", self.fill_color)
            if ATTR_BORDER_COLOR not in self.model.data:
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)

        self._load_image_from_model()
        self._init_handles()


    def _load_image_from_model(self):
        """Giải mã ảnh nhúng (hex GIF) hoặc nạp ảnh từ đường dẫn/URL theo chuẩn Java ImageWidget."""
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
        self._load_image_from_model()
        if hasattr(self, "model") and self.model:
            b_val = self.model.get_int(ATTR_BORDER, 0)
            self.border_width = float(b_val)
            bc = self.model.get_color(ATTR_BORDER_COLOR, None)
            if bc:
                self.border_color = bc

    def boundingRect(self) -> QRectF:
        """Khu vực bao quanh trong hệ tọa độ cục bộ (Qt tự tính toán affine transform trên scene)."""
        margin = RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 4.0
        return self._rect.adjusted(-margin, -margin, margin, margin)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # Trích xuất thuộc tính viền (dùng chung cho cả 2 nhánh)
        border_w = float(self.model.get_int("border", int(self.border_width))) if hasattr(self, "model") and self.model else self.border_width
        b_col = self.border_color
        if hasattr(self, "model") and self.model:
            bc = self.model.get_color("bordercolor", None)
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

        # 1. Nền: ảnh HOẶC màu tô
        if self._image_pixmap and not self._image_pixmap.isNull():
            if self.color and self.color.alpha() < 255:
                painter.setOpacity(self.color.alpha() / 255.0)
            painter.drawPixmap(r.toRect(), self._image_pixmap)
            painter.setOpacity(1.0)
        else:
            fill_col = self.color if self.color else self.fill_color
            painter.setBrush(QBrush(fill_col))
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

        # 2. Viền (border stroke) — LUÔN vẽ đè lên nền (match Java BorderWidget.paintWidget)
        if self._image_pixmap and not self._image_pixmap.isNull() and border_w > 0:
            pen = QPen(b_col, border_w)
            if dash_pattern:
                pen.setDashPattern(dash_pattern)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            if has_poly:
                painter.drawPolygon(poly)
            else:
                painter.drawRect(r)

        # 3. Khung viền đứt đoạn khi được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r.adjusted(1, 1, -1, -1))

        painter.restore()

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho RectWidget (OrtSheet, WinkelSheet, FarbSheet, Image)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.winkel_sheet import WinkelSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.image_dialog_sheet import ImageDialogSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(WinkelSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(ImageDialogSheet(pd))
        return pd
