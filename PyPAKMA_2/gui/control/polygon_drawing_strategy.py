"""
Ánh xạ từ EditPolygonControl.java trong de.uniwuerzburg.physik.pakma.gui.control.
Chiến lược vẽ đa giác tự do điểm nối tiếp trên Canvas (Interactive Polygon Drawing Strategy):
  - Click chuột trái từng lần để thêm đỉnh mới.
  - Vẽ dây chun preview nối từ đỉnh trước tới con trỏ chuột.
  - Click lại gần điểm xuất phát P0 (hoặc bấm chuột phải, phím Enter/Space, double-click)
    để khép kín đa giác và tự động sinh ra PolygonWidget hoàn chỉnh.
  - Phím Backspace để xóa đỉnh vừa đặt, phím Escape để hủy vẽ.
"""
from typing import List, Optional
import math

from PyQt6.QtWidgets import (
    QGraphicsItem, QGraphicsSceneMouseEvent, QStyleOptionGraphicsItem, QWidget
)
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPolygonF, QKeyEvent

from gui.control.control_strategy import ControlStrategy
from gui.command.create_widget_cmd import CreateWidgetCommand
from gui.widget.polygon_widget import PolygonWidget
from util.constants import (
    Icons, ATTR_POINTS_COUNT, ATTR_IS_CLOSED, ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT,
    COLOR_POLY_DRAW_LINE, COLOR_POLY_DRAW_RUBBER,
    COLOR_POLY_DRAW_CLOSE, COLOR_POLY_DRAW_WHITE,
)


class PolygonRubberBandItem(QGraphicsItem):
    """Vật thể tạm thời hiển thị trên Scene trong lúc đang vẽ đa giác từng điểm."""

    def __init__(self, strategy: "PolygonDrawingStrategy"):
        super().__init__()
        self.strategy = strategy
        self.setZValue(100)  # Luôn nổi lên trên cùng trong lúc vẽ

    def boundingRect(self) -> QRectF:
        pts = list(self.strategy.points)
        if self.strategy.preview_pos is not None:
            pts.append(self.strategy.preview_pos)
        if not pts:
            return QRectF()
        min_x = min(p.x() for p in pts)
        max_x = max(p.x() for p in pts)
        min_y = min(p.y() for p in pts)
        max_y = max(p.y() for p in pts)
        margin = 25.0
        return QRectF(min_x - margin, min_y - margin,
                      (max_x - min_x) + 2 * margin, (max_y - min_y) + 2 * margin)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        pts = self.strategy.points
        if not pts:
            return

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # 1. Vẽ vùng đa giác mờ nếu đã có từ 3 điểm trở lên
        preview_pts = list(pts)
        preview_pos = self.strategy.preview_pos
        is_closing = self.strategy.is_near_start()

        if preview_pos is not None and not is_closing:
            preview_pts.append(preview_pos)

        if len(preview_pts) >= 3:
            painter.setBrush(QBrush(QColor(0, 102, 204, 30)))  # Nền xanh trong suốt 30 alpha
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawPolygon(QPolygonF(preview_pts))

        # 2. Vẽ các cạnh đã chốt (đường nét liền xanh đậm)
        pen_solid = QPen(QColor(COLOR_POLY_DRAW_LINE), 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        painter.setPen(pen_solid)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for i in range(len(pts) - 1):
            painter.drawLine(pts[i], pts[i + 1])

        # 3. Vẽ đoạn dây chun đang kéo bám theo con trỏ chuột
        if preview_pos is not None and len(pts) > 0:
            target_pt = pts[0] if is_closing else preview_pos
            pen_rubber = QPen(QColor(COLOR_POLY_DRAW_RUBBER), 1.5, Qt.PenStyle.DashLine)
            painter.setPen(pen_rubber)
            painter.drawLine(pts[-1], target_pt)

        # 4. Vẽ các điểm đỉnh đã chốt
        for i, pt in enumerate(pts):
            if i == 0:
                # Đỉnh xuất phát P0: viền xanh lá, nếu rê chuột lại gần thì phát sáng báo hiệu "bấm để đóng"
                if is_closing:
                    painter.setBrush(QBrush(QColor(COLOR_POLY_DRAW_CLOSE)))
                    painter.setPen(QPen(QColor(COLOR_POLY_DRAW_WHITE), 2.0))
                    painter.drawEllipse(pt, 6.0, 6.0)
                else:
                    painter.setBrush(QBrush(QColor(COLOR_POLY_DRAW_WHITE)))
                    painter.setPen(QPen(QColor(COLOR_POLY_DRAW_CLOSE), 2.0))
                    painter.drawEllipse(pt, 4.5, 4.5)
            else:
                painter.setBrush(QBrush(QColor(COLOR_POLY_DRAW_WHITE)))
                painter.setPen(QPen(QColor(COLOR_POLY_DRAW_LINE), 1.5))
                painter.drawEllipse(pt, 3.5, 3.5)

        painter.restore()


class PolygonDrawingStrategy(ControlStrategy):
    """
    Chiến lược vẽ đa giác tự do điểm nối tiếp (Ánh xạ từ EditPolygonControl.java).
    """

    def __init__(self, panel, start_pos: QPointF):
        super().__init__(panel)
        self.points: List[QPointF] = [start_pos]
        self.preview_pos: Optional[QPointF] = start_pos
        self.preview_item = PolygonRubberBandItem(self)
        if self.panel:
            self.panel.addItem(self.preview_item)
            for v in self.panel.views():
                v.setCursor(Qt.CursorShape.CrossCursor)

    def is_near_start(self, threshold: float = 12.0) -> bool:
        """Kiểm tra con trỏ chuột có đang nằm gần đỉnh xuất phát P0 hay không."""
        if len(self.points) < 3 or self.preview_pos is None:
            return False
        p0 = self.points[0]
        cur = self.preview_pos
        return math.hypot(p0.x() - cur.x(), p0.y() - cur.y()) <= threshold

    def mouse_move(self, event: QGraphicsSceneMouseEvent) -> bool:
        self.preview_pos = event.scenePos()
        if self.preview_item:
            self.preview_item.prepareGeometryChange()
            self.preview_item.update()
        return True

    def mouse_press(self, event: QGraphicsSceneMouseEvent) -> bool:
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.scenePos()

            # Nếu click lại gần điểm đầu tiên -> khép kín đa giác và hoàn tất
            if self.is_near_start():
                self.finish_drawing(is_closed=True)
                return True

            # Thêm đỉnh mới (nếu khoảng cách đủ rõ, tránh đúp click nhầm)
            if not self.points:
                self.points.append(pos)
            else:
                last_p = self.points[-1]
                if math.hypot(last_p.x() - pos.x(), last_p.y() - pos.y()) > 2.0:
                    self.points.append(pos)

            self.preview_pos = pos
            if self.preview_item:
                self.preview_item.prepareGeometryChange()
                self.preview_item.update()
            return True

        elif event.button() == Qt.MouseButton.RightButton:
            # Chuột phải: Hoàn tất đa giác nếu đã có >= 3 đỉnh, hoặc hủy nếu chưa đủ
            if len(self.points) >= 3:
                self.finish_drawing(is_closed=True)
            else:
                self.cleanup()
            return True

        return False

    def mouse_release(self, event: QGraphicsSceneMouseEvent) -> bool:
        return True

    def mouse_double_click(self, event: QGraphicsSceneMouseEvent) -> bool:
        # Bấm đúp chuột: kết thúc và chốt đa giác
        if len(self.points) >= 3:
            self.finish_drawing(is_closed=True)
            return True
        return False

    def key_press(self, event: QKeyEvent) -> bool:
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            if len(self.points) >= 3:
                self.finish_drawing(is_closed=True)
                return True
        elif event.key() == Qt.Key.Key_Escape:
            self.cleanup()
            return True
        elif event.key() == Qt.Key.Key_Backspace:
            if len(self.points) > 1:
                self.points.pop()
                if self.preview_item:
                    self.preview_item.prepareGeometryChange()
                    self.preview_item.update()
                return True
            else:
                self.cleanup()
                return True
        return False

    def finish_drawing(self, is_closed: bool = True):
        """Khép kín các điểm và sinh ra PolygonWidget trên Scene."""
        if len(self.points) < 3 or not self.panel:
            self.cleanup()
            return

        min_x = min(p.x() for p in self.points)
        max_x = max(p.x() for p in self.points)
        min_y = min(p.y() for p in self.points)
        max_y = max(p.y() for p in self.points)

        w = max(20.0, max_x - min_x)
        h = max(20.0, max_y - min_y)
        cx = (min_x + max_x) / 2.0
        cy = (min_y + max_y) / 2.0

        # Tọa độ đỉnh cục bộ quanh tâm (cx, cy)
        local_pts = [QPointF(p.x() - cx, p.y() - cy) for p in self.points]

        name = self.panel.generate_name(PolygonWidget.PREFIX)
        widget = PolygonWidget(name=name, parent=None, width=w, height=h)
        widget._scaling_points = True
        try:
            widget.setPos(cx, cy)
            widget.setRect(QRectF(-w / 2.0, -h / 2.0, w, h), update_pivot=True)
            widget._write_points(local_pts)
        finally:
            widget._scaling_points = False

        if hasattr(widget, "model") and widget.model:
            widget.model.put(ATTR_POINTS_COUNT, len(local_pts))
            widget.model.put(ATTR_IS_CLOSED, 1 if is_closed else 0)
            widget.model.put(ATTR_WIDTH, w)
            widget.model.put(ATTR_HEIGHT, h)
            # Lưu x/y theo quy ước chung (góc trên-trái = pos + rect.topLeft),
            # tránh ghi nhầm tâm (cx, cy) gây nhảy (w/2, h/2) khi mở/đóng Properties.
            widget.sync_model_position_from_geometry()

        doc = getattr(self.panel, "document", None) or getattr(self.panel, "doc", None)
        if doc is not None:
            widget.doc = doc
            if hasattr(widget, "model") and widget.model:
                widget.model.doc = doc
        if hasattr(widget, "set_design_mode"):
            widget.set_design_mode(bool(getattr(self.panel, "is_design_mode", True)))

        cmd = CreateWidgetCommand(self.panel, widget)
        processor = self.get_command_processor()
        if processor and hasattr(processor, "execute"):
            processor.execute(cmd)
        elif processor and hasattr(processor, "push"):
            cmd.do_it()
            processor.push(cmd)
        else:
            cmd.do_it()

        # Dọn dẹp preview và đưa công cụ về POINTER
        self.cleanup(reset_tool=True)

        # Chọn đối tượng mới tạo và bật ngay chế độ sửa đỉnh (Edit Path)
        widget.setSelected(True)
        widget.begin_vertex_edit()

    def cleanup(self, reset_tool: bool = True):
        """Dọn dẹp vật thể preview và giải phóng chế độ vẽ."""
        if self.preview_item:
            if self.panel and self.preview_item in self.panel.items():
                self.panel.removeItem(self.preview_item)
            self.preview_item = None

        if self.panel:
            mc = getattr(self.panel, "mouse_control", None)
            if mc:
                mc.polygon_strategy = None
                mc.state = "idle"
            if reset_tool:
                self.panel.current_tool = Icons.POINTER
                for v in self.panel.views():
                    v.unsetCursor()
                if hasattr(self.panel, "tool_finished"):
                    self.panel.tool_finished.emit()

