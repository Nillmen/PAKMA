"""
Ánh xạ từ PolygonWidget.java & TransformWidgetBase.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Đa giác tự do (Polygon) cấu thành từ N đỉnh điểm (p00, p01, p02...) trên Canvas hoạt họa.
"""
import math
from typing import Optional, List
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPolygonF

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    COLOR_HANDLE_FILL,
    SHAPE_PREFIX_POLYGON, POLYGON_DEFAULT_WIDTH, POLYGON_DEFAULT_HEIGHT,
    POLYGON_COLOR_FILL, POLYGON_COLOR_BORDER, POLYGON_BORDER_WIDTH,
    ATTR_POINTS_COUNT, ATTR_IS_CLOSED
)
from util.shape_style import border_width, is_filled


class PolygonWidget(Widget):
    """
    Đa giác đồ họa tự do N đỉnh trên Canvas (Ánh xạ từ PolygonWidget.java / poly.gif).
    """
    PREFIX = SHAPE_PREFIX_POLYGON
    # Tab Display hien checkbox 'To nen' cho widget nay (xem farb_sheet.py).
    supports_fill = True

    def __init__(self, name: str = f"{SHAPE_PREFIX_POLYGON}1", parent=None,
                 width: float = POLYGON_DEFAULT_WIDTH, height: float = POLYGON_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self._init_handles()

        if hasattr(self, "model") and self.model:
            from util.constants import POLYGON_COLOR_FILL, POLYGON_COLOR_BORDER
            if "color" not in self.model.data:
                self.model.set_color("color", QColor(POLYGON_COLOR_FILL))
            if "bordercolor" not in self.model.data:
                self.model.set_color("bordercolor", QColor(POLYGON_COLOR_BORDER))

        # Khởi tạo mặc định đa giác 3 đỉnh (tam giác cân) vừa khít self.rect()
        if not self.model.contains(ATTR_POINTS_COUNT):
            self.model.put(ATTR_POINTS_COUNT, 3)
            self.model.put(ATTR_IS_CLOSED, True)
            r = self.rect()
            # 3 đỉnh: đỉnh trên giữa, đáy phải, đáy trái khớp chuẩn với khung r
            self.model.put("p00", (0.0, r.top()))
            self.model.put("p01", (r.right(), r.bottom()))
            self.model.put("p02", (r.left(), r.bottom()))

    def get_points(self) -> QPolygonF:
        """Lấy danh sách các đỉnh của đa giác từ WidgetModel và ánh xạ vừa khít khung rect()."""
        poly = QPolygonF()
        count = int(self.model.get(ATTR_POINTS_COUNT, 3))
        raw_pts = []

        for i in range(count):
            key = f"p{i:02d}"
            pt_data = self.model.get(key)
            if pt_data is not None:
                if isinstance(pt_data, (tuple, list)) and len(pt_data) >= 2:
                    raw_pts.append(QPointF(float(pt_data[0]), float(pt_data[1])))
                elif hasattr(pt_data, "x") and hasattr(pt_data, "y"):
                    raw_pts.append(QPointF(float(pt_data.x()), float(pt_data.y())))
                elif isinstance(pt_data, str) and "," in pt_data:
                    parts = pt_data.split(",")
                    raw_pts.append(QPointF(float(parts[0]), float(parts[1])))

        r = self.rect()
        if not raw_pts:
            poly.append(QPointF(0.0, r.top()))
            poly.append(QPointF(r.right(), r.bottom()))
            poly.append(QPointF(r.left(), r.bottom()))
            return poly

        min_x = min(p.x() for p in raw_pts)
        max_x = max(p.x() for p in raw_pts)
        min_y = min(p.y() for p in raw_pts)
        max_y = max(p.y() for p in raw_pts)
        span_x = max(1.0, max_x - min_x)
        span_y = max(1.0, max_y - min_y)

        # Nếu các điểm đã nằm chuẩn trong khung cục bộ r (sai số nhỏ)
        if min_x >= r.left() - 2.0 and max_x <= r.right() + 2.0 and min_y >= r.top() - 2.0 and max_y <= r.bottom() + 2.0:
            for p in raw_pts:
                poly.append(p)
        else:
            # Nếu điểm từ file cũ ở dạng tuyệt đối hoặc dương [0, w], ánh xạ tỉ lệ vào khung r
            for idx, p in enumerate(raw_pts):
                u = (p.x() - min_x) / span_x
                v = (p.y() - min_y) / span_y
                local_x = r.left() + u * r.width()
                local_y = r.top() + v * r.height()
                poly.append(QPointF(local_x, local_y))
                self.model.put(f"p{idx:02d}", (local_x, local_y))

        return poly

    def boundingRect(self) -> QRectF:
        """Bao trọn cả khung chọn và toàn bộ các đỉnh đa giác để tuyệt đối không bị khuất/xén hình."""
        from util.constants import RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN
        margin = RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 6.0
        poly_r = self.get_points().boundingRect()
        return self._rect.united(poly_r).adjusted(-margin, -margin, margin, margin)

    def setRect(self, r: QRectF):
        """Khi co giãn kích thước từ bất kỳ điểm neo nào, co giãn tỉ lệ các đỉnh đa giác."""
        old_r = self._rect
        if old_r.width() > 0 and old_r.height() > 0:
            count = int(self.model.get(ATTR_POINTS_COUNT, 3))
            for i in range(count):
                key = f"p{i:02d}"
                pt_data = self.model.get(key)
                if pt_data is not None:
                    px = float(pt_data[0]) if isinstance(pt_data, (tuple, list)) else float(pt_data.x())
                    py = float(pt_data[1]) if isinstance(pt_data, (tuple, list)) else float(pt_data.y())
                    u = (px - old_r.left()) / old_r.width()
                    v = (py - old_r.top()) / old_r.height()
                    new_px = r.left() + u * r.width()
                    new_py = r.top() + v * r.height()
                    self.model.put(key, (new_px, new_py))

        super().setRect(r)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        poly = self.get_points()

        # 1. Vẽ thân đa giác
        fill_col = self.color if self.color else QColor(POLYGON_COLOR_FILL)
        painter.setBrush(QBrush(fill_col) if is_filled(self.model) else Qt.BrushStyle.NoBrush)
        border_col = self.model.get("bordercolor", POLYGON_COLOR_BORDER)
        pen_w = border_width(self.model, POLYGON_BORDER_WIDTH)
        if pen_w > 0:
            painter.setPen(QPen(QColor(border_col), pen_w))
        else:
            painter.setPen(Qt.PenStyle.NoPen)

        is_closed = self.model.get(ATTR_IS_CLOSED, True)
        if is_closed:
            painter.drawPolygon(poly)
        else:
            painter.drawPolyline(poly)

        # 2. Khung viền chọn khi đang được chọn
        if self.isSelected():
            r = self.rect()
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r.adjusted(1, 1, -1, -1))

            # Vẽ các chấm tròn nhỏ tại từng đỉnh để hỗ trợ nhận diện đỉnh
            painter.setBrush(QBrush(QColor(COLOR_HANDLE_FILL)))
            painter.setPen(QPen(QColor(POLYGON_COLOR_BORDER), 1.2))
            for pt in poly:
                painter.drawEllipse(pt, 3.0, 3.0)

        painter.restore()

    def get_context_menu(self):
        """Tạo menu chuột phải cho PolygonWidget với hành động Edit path (Ánh xạ PolygonWidget.java)."""
        from util.constants import MENU_EDIT_PATH
        from util.i18n import tr
        menu = super().get_context_menu()
        menu.addSeparator()
        act_edit_path = menu.addAction(tr("menu.edit_path", MENU_EDIT_PATH))
        act_edit_path.triggered.connect(self._edit_path_dialog)
        return menu

    def _edit_path_dialog(self):
        """Mở hộp thoại chỉnh sửa số lượng và tọa độ các đỉnh của đa giác."""
        from PyQt6.QtWidgets import QInputDialog
        cur_count = int(self.model.get(ATTR_POINTS_COUNT, 3))
        parent_view = self.scene().views()[0] if (self.scene() and self.scene().views()) else None
        num, ok = QInputDialog.getInt(parent_view, "Edit Polygon Path", "Enter number of vertices (points):", cur_count, 3, 30, 1)
        if ok and num != cur_count:
            self.model.put(ATTR_POINTS_COUNT, num)
            # Tự động phân bổ lại N đỉnh đều theo hình elip nội tiếp
            import math
            r = self.rect()
            cx, cy = 0.0, 0.0
            rx, ry = r.width() / 2.0, r.height() / 2.0
            for i in range(num):
                angle = -math.pi / 2 + (2 * math.pi * i) / num
                px = cx + rx * math.cos(angle)
                py = cy + ry * math.sin(angle)
                self.model.put(f"p{i:02d}", (px, py))
            self.update()

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho PolygonWidget (Ort, Winkel, Farb,
        Coordinate system).
        Khop JPAKMA: PolygonWidget extends TransformWidgetBase -> AnimWidgetBase
        => khong co Image nhung CO Coordinate system."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.winkel_sheet import WinkelSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(WinkelSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        return pd

