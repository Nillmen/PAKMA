"""
Ánh xạ từ TouchpadWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Bàn điều khiển cảm ứng 2D (Touchpad) theo dõi và cung cấp giá trị tọa độ (x, y) trên Canvas hoạt họa.
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    COLOR_HANDLE_FILL, BAR_COLOR_BORDER,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD,
    INPUT_PREFIX_TOUCHPAD, TOUCHPAD_DEFAULT_WIDTH, TOUCHPAD_DEFAULT_HEIGHT,
    TOUCHPAD_MIN_X, TOUCHPAD_MAX_X, TOUCHPAD_MIN_Y, TOUCHPAD_MAX_Y,
    TOUCHPAD_COLOR_BG, TOUCHPAD_COLOR_BORDER, TOUCHPAD_COLOR_GRID, TOUCHPAD_COLOR_CROSS,
    ATTR_XMIN, ATTR_XMAX, ATTR_YMIN, ATTR_YMAX, ATTR_GRID, ATTR_FETCHED
)


class TouchpadWidget(Widget):
    """
    Bàn di chuột cảm ứng 2D trên Canvas hoạt họa (Ánh xạ từ TouchpadWidget.java / touchpad.gif).
    """
    PREFIX = INPUT_PREFIX_TOUCHPAD

    def __init__(self, name: str = f"{INPUT_PREFIX_TOUCHPAD}1", parent=None,
                 width: float = TOUCHPAD_DEFAULT_WIDTH, height: float = TOUCHPAD_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._is_dragging_pad = False
        self._init_handles()

        # Thiết lập dải giá trị mặc định trong model
        if not self.model.contains(ATTR_XMIN):
            self.model.put(ATTR_XMIN, TOUCHPAD_MIN_X)
            self.model.put(ATTR_XMAX, TOUCHPAD_MAX_X)
            self.model.put(ATTR_YMIN, TOUCHPAD_MIN_Y)
            self.model.put(ATTR_YMAX, TOUCHPAD_MAX_Y)
            self.model.put(ATTR_GRID, True)
            self.model.put("value0", 0.0)  # Tọa độ X ban đầu
            self.model.put("value1", 0.0)  # Tọa độ Y ban đầu

    def get_pad_rect(self) -> QRectF:
        """Khu vực làm việc cảm ứng bên trong đường viền có khoảng đệm."""
        r = self.rect()
        return r.adjusted(8.0, 8.0, -8.0, -8.0)

    def val_to_pos(self, vx: float, vy: float) -> QPointF:
        """Chuyển đổi giá trị vật lý (vx, vy) sang tọa độ điểm cục bộ trên Pad."""
        xmin = float(self.model.get(ATTR_XMIN, TOUCHPAD_MIN_X))
        xmax = float(self.model.get(ATTR_XMAX, TOUCHPAD_MAX_X))
        ymin = float(self.model.get(ATTR_YMIN, TOUCHPAD_MIN_Y))
        ymax = float(self.model.get(ATTR_YMAX, TOUCHPAD_MAX_Y))

        pad_r = self.get_pad_rect()
        # Chuẩn hóa về [0, 1]
        norm_x = (vx - xmin) / (xmax - xmin) if xmax != xmin else 0.5
        norm_y = (vy - ymin) / (ymax - ymin) if ymax != ymin else 0.5

        # Y hướng lên trên (toạ độ toán học) nên đảo chiều Y màn hình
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

        # Kẹp trong [0, 1]
        norm_x = max(0.0, min(1.0, norm_x))
        norm_y = max(0.0, min(1.0, norm_y))

        vx = xmin + norm_x * (xmax - xmin)
        vy = ymin + norm_y * (ymax - ymin)
        return vx, vy

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ khung vỏ ngoài
        painter.setBrush(QBrush(QColor(TOUCHPAD_COLOR_BG)))
        painter.setPen(QPen(QColor(TOUCHPAD_COLOR_BORDER), 1.5))
        painter.drawRoundedRect(r, 6.0, 6.0)

        # Viền chọn khi đối tượng đang được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 6.0, 6.0)

        # 2. Vùng Pad cảm ứng bên trong
        pad_r = self.get_pad_rect()
        painter.setBrush(QBrush(QColor(COLOR_HANDLE_FILL)))
        painter.setPen(QPen(QColor(TOUCHPAD_COLOR_BORDER), 1.0))
        painter.drawRect(pad_r)

        # 3. Lưới tọa độ bên trong Pad (nếu grid=True)
        if self.model.get(ATTR_GRID, True):
            painter.setPen(QPen(QColor(TOUCHPAD_COLOR_GRID), 1.0, Qt.PenStyle.DotLine))
            # Trục giữa ngang và dọc
            mid_x = pad_r.left() + pad_r.width() / 2.0
            mid_y = pad_r.top() + pad_r.height() / 2.0
            painter.drawLine(QPointF(mid_x, pad_r.top()), QPointF(mid_x, pad_r.bottom()))
            painter.drawLine(QPointF(pad_r.left(), mid_y), QPointF(pad_r.right(), mid_y))

        # 4. Vẽ điểm tâm chữ thập (Crosshair Handle)
        vx = float(self.model.get("value0", 0.0))
        vy = float(self.model.get("value1", 0.0))
        cross_pt = self.val_to_pos(vx, vy)

        # Đường gióng nét đứt
        painter.setPen(QPen(QColor(TOUCHPAD_COLOR_CROSS), 1.0, Qt.PenStyle.DashLine))
        painter.drawLine(QPointF(pad_r.left(), cross_pt.y()), QPointF(pad_r.right(), cross_pt.y()))
        painter.drawLine(QPointF(cross_pt.x(), pad_r.top()), QPointF(cross_pt.x(), pad_r.bottom()))

        # Tâm tròn chữ thập màu đỏ nổi bật
        painter.setBrush(QBrush(QColor(TOUCHPAD_COLOR_CROSS)))
        painter.setPen(QPen(QColor(COLOR_HANDLE_FILL), 1.2))
        painter.drawEllipse(cross_pt, 4.5, 4.5)

        # 5. Hiển thị thông số tọa độ nhỏ ở góc trên bên trái
        painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD))
        painter.setPen(QPen(QColor(BAR_COLOR_BORDER)))
        coord_txt = f"({vx:+.2f}, {vy:+.2f})"
        painter.drawText(pad_r.adjusted(4, 2, 0, 0), Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft, coord_txt)

        painter.restore()

    def mousePressEvent(self, event):
        """Nhấp chuột vào pad để di chuyển tâm chữ thập."""
        if event.button() == Qt.MouseButton.LeftButton and not getattr(self, "is_design_mode", False):
            pad_r = self.get_pad_rect()
            if pad_r.contains(event.pos()):
                self._is_dragging_pad = True
                vx, vy = self.pos_to_val(event.pos())
                self.model.put("value0", vx)
                self.model.put("value1", vy)
                self.update()
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        """Kéo rê chuột cập nhật tọa độ thời gian thực."""
        if self._is_dragging_pad and not getattr(self, "is_design_mode", False):
            vx, vy = self.pos_to_val(event.pos())
            self.model.put("value0", vx)
            self.model.put("value1", vy)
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
