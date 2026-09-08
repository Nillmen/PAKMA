"""
Ánh xạ từ ConnectionWidget.java, ConnectionLineWidget.java, PylonWidget.java & ConnectionRubberBandWidget.java.
Mũi tên quan hệ liên kết dữ liệu giữa hai Widget trên Tab Model.
Hỗ trợ đường gấp khúc qua các chốt PylonWidget có thể chỉnh sửa tự do và nhớ trạng thái khi lưu/nạp file.
Tự động tính toán lại đường vẽ và góc nhọn của mũi tên khi di chuyển các Node hoặc kéo rê chốt Pylon.
Hỗ trợ dây chun đàn hồi tương tác (ConnectionRubberBandWidget) khi kéo thả chuột để nối dây.
"""
import math
from PyQt6.QtWidgets import QGraphicsPathItem, QGraphicsItem, QMenu
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainterPath, QPen, QColor, QPolygonF, QBrush, QPainter

from util.constants import (
    ARROW_HEAD_SIZE, ARROW_DEST_OFFSET, ARROW_MIN_DISTANCE,
    ARROW_COLOR_NORMAL, ARROW_COLOR_SELECTED,
    ARROW_WIDTH_NORMAL, ARROW_WIDTH_SELECTED,
    RUBBERBAND_COLOR_SEARCHING, RUBBERBAND_COLOR_VALID,
    RUBBERBAND_COLOR_INVALID, RUBBERBAND_WIDTH,
    PYLON_SIZE, PYLON_COLOR_FILL, PYLON_COLOR_BORDER,
    PYLON_COLOR_SELECTED, PYLON_COLOR_HOVER,
    ATTR_VIA_COUNT, VIA_PREFIX, ATTR_FROM, ATTR_TO, TERM_SEP
)


class PylonWidget(QGraphicsItem):
    """
    Chốt bẻ góc đường nối (Ánh xạ chuẩn 1:1 từ PylonWidget.java).
    Điểm trung gian (Waypoint) cho phép người dùng bẻ gấp khúc đường nối mũi tên
    để luồn lách qua các khối khác trên sơ đồ vật lý.
    """
    def __init__(self, connection, pos: QPointF, parent=None):
        super().__init__(parent)
        self.connection = connection
        self.setPos(pos)
        self.setZValue(10)  # Nằm trên đường nối
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setAcceptHoverEvents(True)
        self._is_hovered = False

    def boundingRect(self) -> QRectF:
        s = PYLON_SIZE
        return QRectF(-s / 2 - 2, -s / 2 - 2, s + 4, s + 4)

    def paint(self, painter: QPainter, option, widget=None):
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        s = PYLON_SIZE
        rect = QRectF(-s / 2, -s / 2, s, s)

        # Nền chốt
        painter.fillRect(rect, QColor(PYLON_COLOR_FILL))

        # Viền chốt
        if self.isSelected():
            pen = QPen(QColor(PYLON_COLOR_SELECTED), 1.5)
        elif self._is_hovered:
            pen = QPen(QColor(PYLON_COLOR_HOVER), 1.5)
        else:
            pen = QPen(QColor(PYLON_COLOR_BORDER), 1.0)
        painter.setPen(pen)
        painter.drawRect(rect)

    def hoverEnterEvent(self, event):
        self._is_hovered = True
        self.update()
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self._is_hovered = False
        self.update()
        super().hoverLeaveEvent(event)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange and self.scene():
            # Khi chốt di chuyển, cập nhật đường vẽ của ConnectionWidget ngay lập tức
            if self.connection:
                self.connection.update_position()
        return super().itemChange(change, value)

    def contextMenuEvent(self, event):
        menu = QMenu()
        remove_action = menu.addAction("Remove pylon (Xóa chốt)")
        action = menu.exec(event.screenPos())
        if action == remove_action and self.connection:
            self.connection.remove_pylon(self)
        event.accept()

    def remove_self(self):
        """Xóa chốt khỏi Scene."""
        if self.scene():
            self.scene().removeItem(self)


class ConnectionWidget(QGraphicsPathItem):
    """
    Đường mũi tên liên kết giữa Widget nguồn và Widget đích (Ánh xạ từ ConnectionWidget.java).
    Hỗ trợ đường gấp khúc qua danh sách chốt PylonWidget, bảo lưu trạng thái và tương thích 100% với Java JPAKMA.
    """
    ARROW_SIZE = ARROW_HEAD_SIZE

    def __init__(self, source_widget, dest_widget, parent=None):
        super().__init__(parent)
        self.source = source_widget
        self.dest = dest_widget
        self.pylons: list[PylonWidget] = []

        # Đăng ký với 2 widget để nhận thông báo khi chúng di chuyển
        self.source.add_arrow(self)
        self.dest.add_arrow(self)

        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable
        )
        self.setZValue(-1)  # Nằm bên dưới các Node để không đè lên khối

        self.pen_normal = QPen(QColor(ARROW_COLOR_NORMAL), ARROW_WIDTH_NORMAL, Qt.PenStyle.SolidLine)
        self.pen_selected = QPen(QColor(ARROW_COLOR_SELECTED), ARROW_WIDTH_SELECTED, Qt.PenStyle.SolidLine)
        self.setPen(self.pen_normal)

        self.update_position()

    def update_position(self):
        """Tính toán lại đường nối đa giác (Polyline) và hình mũi tên tam giác khi Node hoặc chốt Pylon di chuyển."""
        if not self.source or not self.dest:
            return

        c1 = self.source.scenePos()
        c2 = self.dest.scenePos()

        # Xác định điểm mục tiêu đầu tiên để tính mép viền của Node nguồn (Boundary Clipping)
        first_target = self.pylons[0].scenePos() if self.pylons else c2
        if hasattr(self.source, "get_boundary_point"):
            start_point = c1 + self.source.get_boundary_point(first_target)
        else:
            start_point = c1

        # Xác định điểm gốc cuối cùng để tính mép viền của Node đích (Boundary Clipping)
        last_origin = self.pylons[-1].scenePos() if self.pylons else c1
        if hasattr(self.dest, "get_boundary_point"):
            end_point = c2 + self.dest.get_boundary_point(last_origin)
        else:
            dx = c2.x() - last_origin.x()
            dy = c2.y() - last_origin.y()
            dist = math.hypot(dx, dy)
            offset = ARROW_DEST_OFFSET
            ratio = max(0.0, (dist - offset) / dist) if dist > 0 else 0.0
            end_point = QPointF(last_origin.x() + dx * ratio, last_origin.y() + dy * ratio)

        # Tập hợp tất cả các điểm trên đường nối: [Start] + [Pylons] + [End]
        points = [start_point] + [p.scenePos() for p in self.pylons] + [end_point]

        # Kiểm tra khoảng cách tổng thể nếu không có chốt
        if len(points) == 2:
            dx = end_point.x() - start_point.x()
            dy = end_point.y() - start_point.y()
            if math.hypot(dx, dy) < ARROW_MIN_DISTANCE:
                self.setPath(QPainterPath())
                return

        # Dựng đường dẫn gấp khúc (Polyline Path)
        line_path = QPainterPath(points[0])
        for pt in points[1:]:
            line_path.lineTo(pt)
        self._line_path = line_path

        # Tính góc của mũi tên tại điểm kết thúc dựa trên đoạn cuối cùng
        last_pt = points[-2]
        arr_dx = end_point.x() - last_pt.x()
        arr_dy = end_point.y() - last_pt.y()
        angle = math.atan2(arr_dy, arr_dx)

        # Vẽ 2 cánh của mũi tên tam giác chạm đúng mép viền ngoài Node đích
        arrow_p1 = end_point - QPointF(
            math.cos(angle - math.pi / 7) * self.ARROW_SIZE,
            math.sin(angle - math.pi / 7) * self.ARROW_SIZE
        )
        arrow_p2 = end_point - QPointF(
            math.cos(angle + math.pi / 7) * self.ARROW_SIZE,
            math.sin(angle + math.pi / 7) * self.ARROW_SIZE
        )

        self._arrow_head = QPolygonF([end_point, arrow_p1, arrow_p2])

        # Kết hợp cho bounding rect và hit testing
        combined_path = QPainterPath(line_path)
        combined_path.addPolygon(self._arrow_head)
        self.setPath(combined_path)

    def insert_pylon_at(self, scene_pos: QPointF) -> PylonWidget:
        """
        Chèn một chốt Pylon mới tại vị trí chuột click.
        Tự động xác định đoạn thẳng gần nhất để chèn đúng thứ tự giữa các chốt hiện có.
        """
        if not self.source or not self.dest:
            return None

        c1 = self.source.scenePos()
        c2 = self.dest.scenePos()
        first_target = self.pylons[0].scenePos() if self.pylons else c2
        start_point = c1 + self.source.get_boundary_point(first_target) if hasattr(self.source, "get_boundary_point") else c1
        last_origin = self.pylons[-1].scenePos() if self.pylons else c1
        end_point = c2 + self.dest.get_boundary_point(last_origin) if hasattr(self.dest, "get_boundary_point") else c2

        points = [start_point] + [p.scenePos() for p in self.pylons] + [end_point]

        # Tìm đoạn thẳng gần nhất với scene_pos
        best_seg_idx = 0
        min_dist = float("inf")

        for i in range(len(points) - 1):
            p_a = points[i]
            p_b = points[i + 1]

            vx = p_b.x() - p_a.x()
            vy = p_b.y() - p_a.y()
            len_sq = vx * vx + vy * vy

            if len_sq == 0:
                dist = math.hypot(scene_pos.x() - p_a.x(), scene_pos.y() - p_a.y())
            else:
                ux = scene_pos.x() - p_a.x()
                uy = scene_pos.y() - p_a.y()
                t = max(0.0, min(1.0, (ux * vx + uy * vy) / len_sq))
                proj_x = p_a.x() + t * vx
                proj_y = p_a.y() + t * vy
                dist = math.hypot(scene_pos.x() - proj_x, scene_pos.y() - proj_y)

            if dist < min_dist:
                min_dist = dist
                best_seg_idx = i

        # Tạo PylonWidget mới và chèn vào danh sách tại vị trí tương ứng
        new_pylon = PylonWidget(self, scene_pos)
        self.pylons.insert(best_seg_idx, new_pylon)

        if self.scene():
            self.scene().addItem(new_pylon)

        self.update_position()
        return new_pylon

    def remove_pylon(self, pylon: PylonWidget):
        """Xóa một chốt Pylon khỏi đường nối và cập nhật lại đường vẽ."""
        if pylon in self.pylons:
            self.pylons.remove(pylon)
            pylon.remove_self()
            self.update_position()

    def clear_pylons(self):
        """Xóa toàn bộ các chốt Pylon con của đường nối này."""
        for pylon in list(self.pylons):
            pylon.remove_self()
        self.pylons.clear()
        self.update_position()

    def get_pylon_points(self) -> list[QPointF]:
        """Lấy danh sách tọa độ Scene của các chốt Pylon hiện có."""
        return [p.scenePos() for p in self.pylons]

    def set_pylons_from_points(self, points: list[QPointF]):
        """Khởi tạo lại các chốt Pylon từ danh sách tọa độ (khi nạp file)."""
        self.clear_pylons()
        for pt in points:
            pylon = PylonWidget(self, pt)
            self.pylons.append(pylon)
            if self.scene():
                self.scene().addItem(pylon)
        self.update_position()

    def to_model_dict(self) -> dict:
        """Xuất thuộc tính liên kết theo đúng chuẩn XML của Java JPAKMA."""
        source_name = getattr(self.source, "name", "src")
        dest_name = getattr(self.dest, "name", "dst")
        data = {
            "__CLASS__": "de.uniwuerzburg.physik.pakma.gui.widget.ConnectionWidget",
            "__PID__": "PM",
            ATTR_FROM: f"{source_name}{TERM_SEP}out0",
            ATTR_TO: f"{dest_name}{TERM_SEP}in0",
            ATTR_VIA_COUNT: len(self.pylons),
        }
        for idx, pylon in enumerate(self.pylons):
            pos = pylon.scenePos()
            data[f"{VIA_PREFIX}{idx}"] = (pos.x(), pos.y())
        return data

    def contextMenuEvent(self, event):
        """Menu chuột phải trên đường nối: Chèn chốt gập hoặc xóa liên kết."""
        menu = QMenu()
        insert_action = menu.addAction("Insert pylon (Chèn chốt gập)")
        remove_action = menu.addAction("Remove connection (Xóa liên kết)")

        action = menu.exec(event.screenPos())
        if action == insert_action:
            self.insert_pylon_at(event.scenePos())
        elif action == remove_action:
            self.remove_self()
        event.accept()

    def mouseDoubleClickEvent(self, event):
        """Nhấp đúp chuột lên đường nối để chèn nhanh chốt gập tại vị trí chuột."""
        self.insert_pylon_at(event.scenePos())
        event.accept()

    def paint(self, painter, option, widget=None):
        """Vẽ đường gấp khúc và đầu mũi tên nhọn (không tô fill mảng kín)."""
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        pen = self.pen_selected if self.isSelected() else self.pen_normal
        arrow_color = QColor(ARROW_COLOR_SELECTED if self.isSelected() else ARROW_COLOR_NORMAL)

        # 1. Vẽ đường gấp khúc (KHÔNG fill để tránh bị mảng đen)
        if hasattr(self, "_line_path") and not self._line_path.isEmpty():
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(self._line_path)

        # 2. Vẽ và tô đặc tam giác mũi tên
        if hasattr(self, "_arrow_head") and not self._arrow_head.isEmpty():
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(arrow_color))
            painter.drawPolygon(self._arrow_head)

    def remove_self(self):
        """Dọn dẹp liên kết và toàn bộ các chốt khi mũi tên bị xóa."""
        self.clear_pylons()
        if self.source:
            self.source.remove_arrow(self)
        if self.dest:
            self.dest.remove_arrow(self)
        if self.scene():
            self.scene().removeItem(self)


class ConnectionRubberBandWidget(QGraphicsPathItem):
    """
    Dây chun đàn hồi hiển thị liên kết tạm thời khi đang kéo thả chuột từ Node nguồn tới Node đích.
    Ánh xạ chuẩn 1:1 từ ConnectionRubberBandWidget.java & ConnectionRubberbandStrategy.java.
    """
    def __init__(self, source_widget, parent=None):
        super().__init__(parent)
        self.source = source_widget
        self.to_pos = source_widget.scenePos()
        self.to_widget = None
        self.setZValue(50)  # Nằm trên các đường nối bình thường

        self.pen_searching = QPen(QColor(RUBBERBAND_COLOR_SEARCHING), RUBBERBAND_WIDTH, Qt.PenStyle.DashLine)
        self.pen_valid = QPen(QColor(RUBBERBAND_COLOR_VALID), RUBBERBAND_WIDTH + 0.5, Qt.PenStyle.SolidLine)
        self.pen_invalid = QPen(QColor(RUBBERBAND_COLOR_INVALID), RUBBERBAND_WIDTH, Qt.PenStyle.DashLine)
        self.setPen(self.pen_searching)
        self._arrow_color = QColor(RUBBERBAND_COLOR_SEARCHING)

    def set_target_pos(self, scene_pos: QPointF, target_widget=None):
        """Cập nhật tọa độ đích và trạng thái kiểm tra tính hợp lệ của liên kết."""
        self.to_widget = target_widget
        if target_widget and target_widget != self.source:
            self.to_pos = target_widget.scenePos()
            self.setPen(self.pen_valid)
            arrow_color = QColor(RUBBERBAND_COLOR_VALID)
        elif target_widget == self.source:
            self.to_pos = scene_pos
            self.setPen(self.pen_invalid)
            arrow_color = QColor(RUBBERBAND_COLOR_INVALID)
        else:
            self.to_pos = scene_pos
            self.setPen(self.pen_searching)
            arrow_color = QColor(RUBBERBAND_COLOR_SEARCHING)

        self._update_path(arrow_color)

    def _update_path(self, arrow_color: QColor):
        """Vẽ lại đường dây chun và mũi tên tam giác bám theo chuột xuất phát từ mép viền."""
        if not self.source:
            return

        c1 = self.source.scenePos()
        if hasattr(self.source, "get_boundary_point"):
            p1 = c1 + self.source.get_boundary_point(self.to_pos)
        else:
            p1 = c1

        if self.to_widget and hasattr(self.to_widget, "get_boundary_point"):
            c2 = self.to_widget.scenePos()
            p2 = c2 + self.to_widget.get_boundary_point(p1)
        else:
            p2 = self.to_pos

        dx = p2.x() - p1.x()
        dy = p2.y() - p1.y()
        distance = math.hypot(dx, dy)

        if distance < 6:
            self.setPath(QPainterPath())
            return

        line_path = QPainterPath(p1)
        line_path.lineTo(p2)
        self._line_path = line_path

        angle = math.atan2(dy, dx)
        arrow_size = ARROW_HEAD_SIZE
        arrow_p1 = p2 - QPointF(
            math.cos(angle - math.pi / 7) * arrow_size,
            math.sin(angle - math.pi / 7) * arrow_size
        )
        arrow_p2 = p2 - QPointF(
            math.cos(angle + math.pi / 7) * arrow_size,
            math.sin(angle + math.pi / 7) * arrow_size
        )
        self._arrow_head = QPolygonF([p2, arrow_p1, arrow_p2])
        self._arrow_color = arrow_color

        combined_path = QPainterPath(line_path)
        combined_path.addPolygon(self._arrow_head)
        self.setPath(combined_path)

    def paint(self, painter, option, widget=None):
        """Vẽ dây chun đàn hồi và đầu mũi tên."""
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        if hasattr(self, "_line_path") and not self._line_path.isEmpty():
            painter.setPen(self.pen())
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(self._line_path)

        if hasattr(self, "_arrow_head") and not self._arrow_head.isEmpty():
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(self._arrow_color))
            painter.drawPolygon(self._arrow_head)

    def remove_self(self):
        """Dọn dẹp dây chun khi hoàn thành hoặc hủy bỏ."""
        if self.scene():
            self.scene().removeItem(self)
