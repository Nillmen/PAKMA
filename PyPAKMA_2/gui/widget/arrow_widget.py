"""
Ánh xạ từ ArrowWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (fatarrow.gif).
Lớp cơ sở cho toàn bộ các mũi tên và lò xo 2 đầu (Arrow, Vector, Spring).
Quản lý 2 điểm mút (Fusspunkt / from và Endpunkt / to) qua ArrowWidgetModifier.
Cho phép xoay 360 độ và co giãn chiều dài tương tác trực tiếp khi kéo điểm ngọn.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget, QGraphicsItem
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPolygonF, QPainterPath, QPainterPathStroker

from gui.widget.widget import Widget
from gui.widget.arrow_widget_modifier import ArrowWidgetModifier
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD,
    SHAPE_PREFIX_ARROW, ARROW_DEFAULT_WIDTH, ARROW_DEFAULT_HEIGHT,
    ARROW_SHAPE_COLOR_FILL, ARROW_SHAPE_COLOR_BORDER, ARROW_SHAPE_BORDER_WIDTH,
    HOTSPOT_FROM, HOTSPOT_TO, ATTR_FROM, ATTR_TO, ATTR_BREADTH,
    ATTR_X, ATTR_Y, ATTR_COLOR, ATTR_BORDER_COLOR,
    ATTR_DESIGN_HEAD, DESIGN_HEAD_DEFAULT, DESIGN_HEAD_HAT
)


class ArrowWidget(Widget):
    """
    Mũi tên khối bản to (Ánh xạ từ ArrowWidget.java / fatarrow.gif).
    Thân dày hình đa giác khối và đầu mũi tên lớn, định hướng tự do 360 độ qua 2 điểm mút.
    """
    PREFIX = SHAPE_PREFIX_ARROW

    def __init__(self, name: str = f"{SHAPE_PREFIX_ARROW}1", parent=None,
                 width: float = ARROW_DEFAULT_WIDTH, height: float = ARROW_DEFAULT_HEIGHT):
        self._in_init = True
        super().__init__(name=name, parent=parent, width=width, height=height)
        # Các đối tượng 2 điểm mút không dùng 8 hộp co giãn tĩnh mà dùng ArrowWidgetModifier
        self.is_resizable = False
        self.is_rotatable = False

        self.fill_color = QColor(ARROW_SHAPE_COLOR_FILL)
        self.border_color = QColor(ARROW_SHAPE_COLOR_BORDER)
        self.border_width = ARROW_SHAPE_BORDER_WIDTH
        self.breadth = max(24.0, height)
        self.head_design = DESIGN_HEAD_DEFAULT

        # 2 điểm mút cục bộ (Local Coordinates)
        self.p_from = QPointF(0.0, 0.0)
        self.p_to = QPointF(width, 0.0)

        # Khởi tạo dữ liệu from / to trong model nếu chưa có
        if hasattr(self, "model") and self.model:
            self.head_design = self.model.get_int(ATTR_DESIGN_HEAD, DESIGN_HEAD_DEFAULT)
            pt_from = self.model.get_point(ATTR_FROM, None)
            pt_to = self.model.get_point(ATTR_TO, None)
            if pt_from is not None and pt_to is not None:
                fx, fy = float(pt_from[0]), float(pt_from[1])
                tx, ty = float(pt_to[0]), float(pt_to[1])
                self.p_from = QPointF(0.0, 0.0)
                self.p_to = QPointF(tx - fx, ty - fy)
                self.setPos(fx, fy)
                self.model.put(ATTR_X, fx)
                self.model.put(ATTR_Y, fy)
            else:
                sp = self.scenePos()
                self.model.set_point(ATTR_FROM, sp.x(), sp.y())
                self.model.set_point(ATTR_TO, sp.x() + width, sp.y())
                self.model.put(ATTR_X, sp.x())
                self.model.put(ATTR_Y, sp.y())
                self.model.put(ATTR_BREADTH, self.breadth)
            if "color" not in self.model.data:
                self.model.set_color("color", self.fill_color)
            if ATTR_BORDER_COLOR not in self.model.data:
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
        self._in_init = False


        # Bộ điều khiển 2 điểm mút (ArrowWidgetModifier)
        self.arrow_modifier = ArrowWidgetModifier(self)
        self.arrow_modifier.update_positions(self.p_from, self.p_to)

    def boundingRect(self) -> QRectF:
        p1 = self.p_from
        p2 = self.p_to
        if math.isnan(p1.x()) or math.isnan(p1.y()):
            p1 = QPointF(0.0, 0.0)
        if math.isnan(p2.x()) or math.isnan(p2.y()):
            p2 = p1
        margin = max(getattr(self, "breadth", 24.0), getattr(self, "head_size", 20.0), 24.0) + 12.0
        min_x = min(p1.x(), p2.x()) - margin
        min_y = min(p1.y(), p2.y()) - margin
        max_x = max(p1.x(), p2.x()) + margin
        max_y = max(p1.y(), p2.y()) + margin
        return QRectF(min_x, min_y, max_x - min_x, max_y - min_y)

    def shape(self) -> QPainterPath:
        """Định nghĩa đường bao tương tác chuột chính xác theo dải thân (tránh chiếm toàn bộ bounding box chữ nhật)."""
        p1 = self.p_from
        p2 = self.p_to
        if math.isnan(p1.x()) or math.isnan(p1.y()) or math.isnan(p2.x()) or math.isnan(p2.y()):
            return super().shape()
        path = QPainterPath()
        path.moveTo(p1)
        path.lineTo(p2)
        stroker = QPainterPathStroker()
        stroke_w = max(getattr(self, "breadth", 24.0), getattr(self, "head_size", 20.0), 24.0) + 6.0
        stroker.setWidth(stroke_w)
        stroker.setCapStyle(Qt.PenCapStyle.RoundCap)
        stroker.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        return stroker.createStroke(path)

    def start_dragging_endpoint(self, spot_type: int, scene_pos: QPointF):
        """Bắt đầu kéo rê điểm mút."""
        self._is_dragging_endpoint = True
        self._drag_spot_type = spot_type
        self._drag_start_from = self.mapToScene(self.p_from)
        self._drag_start_to = self.mapToScene(self.p_to)
        if spot_type == HOTSPOT_FROM:
            self._drag_fixed_tip_scene = self.mapToScene(self.p_to)
        elif spot_type == HOTSPOT_TO:
            self._drag_fixed_tail_scene = self.mapToScene(self.p_from)

    def continue_dragging_endpoint(self, spot_type: int, scene_pos: QPointF):
        """Kéo rê điểm mút -> Vừa xoay 360 độ vừa thay đổi chiều dài theo thời gian thực."""
        if spot_type == HOTSPOT_TO:
            tail_scene = getattr(self, "_drag_fixed_tail_scene", None)
            if tail_scene is None:
                tail_scene = self.mapToScene(self.p_from)
                self._drag_fixed_tail_scene = tail_scene
            self.set_endpoints(tail_scene, scene_pos)
        elif spot_type == HOTSPOT_FROM:
            tip_scene = getattr(self, "_drag_fixed_tip_scene", None)
            if tip_scene is None:
                tip_scene = self.mapToScene(self.p_to)
                self._drag_fixed_tip_scene = tip_scene
            self.set_endpoints(scene_pos, tip_scene)

    def end_dragging_endpoint(self, spot_type: int, scene_pos: QPointF):
        """Kết thúc kéo rê điểm mút và ghi nhận hoàn tác qua ArrowWidgetCommand."""
        self._is_dragging_endpoint = False
        self._drag_fixed_tip_scene = None
        self._drag_fixed_tail_scene = None

        if hasattr(self, "arrow_modifier") and self.arrow_modifier:
            self.arrow_modifier.update_positions(self.p_from, self.p_to)
        self.update()

        # Đẩy ArrowWidgetCommand vào CommandProcessor phục vụ Undo/Redo
        old_from = getattr(self, "_drag_start_from", None)
        old_to = getattr(self, "_drag_start_to", None)
        cur_from = self.mapToScene(self.p_from)
        cur_to = self.mapToScene(self.p_to)

        if old_from and old_to and ((cur_from - old_from).manhattanLength() > 0.5 or (cur_to - old_to).manhattanLength() > 0.5):
            from gui.command.arrow_widget_cmd import ArrowWidgetCommand
            cmd = ArrowWidgetCommand(self, old_from, old_to, cur_from, cur_to)
            processor = None
            sc = self.scene()
            if sc:
                if hasattr(sc, "command_processor"):
                    processor = sc.command_processor
                elif hasattr(sc, "views") and sc.views():
                    v = sc.views()[0]
                    if hasattr(v, "command_processor"):
                        processor = v.command_processor

            if processor and hasattr(processor, "push"):
                processor.push(cmd)
            elif processor and hasattr(processor, "undo_stack"):
                processor.undo_stack.append(cmd)
                if hasattr(processor, "can_undo_changed"):
                    processor.can_undo_changed.emit(True)
                if hasattr(processor, "command_executed"):
                    processor.command_executed.emit(cmd)

    def set_to_point(self, x: float, y: float):
        """Cập nhật điểm ngọn (To point) và đồng bộ vào WidgetModel."""
        self.prepareGeometryChange()
        self.p_to = QPointF(x, y)

        if hasattr(self, "model") and self.model:
            scene_from = self.mapToScene(self.p_from)
            scene_to = self.mapToScene(self.p_to)
            self.model.set_point(ATTR_FROM, scene_from.x(), scene_from.y())
            self.model.set_point(ATTR_TO, scene_to.x(), scene_to.y())
            self.model.put(ATTR_X, scene_from.x())
            self.model.put(ATTR_Y, scene_from.y())

        if hasattr(self, "arrow_modifier") and self.arrow_modifier:
            self.arrow_modifier.update_positions(self.p_from, self.p_to)

    def set_endpoints(self, scene_from: QPointF, scene_to: QPointF):
        """Cập nhật tọa độ 2 điểm mút (Gốc & Ngọn) từ Scene Coordinates."""
        self._in_init = True
        self.setPos(scene_from)
        self._in_init = False
        self.prepareGeometryChange()
        self.p_from = QPointF(0.0, 0.0)
        self.p_to = QPointF(scene_to.x() - scene_from.x(), scene_to.y() - scene_from.y())
        if hasattr(self, "model") and self.model:
            self.model.set_point(ATTR_FROM, scene_from.x(), scene_from.y())
            self.model.set_point(ATTR_TO, scene_to.x(), scene_to.y())
            self.model.put(ATTR_X, scene_from.x())
            self.model.put(ATTR_Y, scene_from.y())
        if hasattr(self, "arrow_modifier") and self.arrow_modifier:
            self.arrow_modifier.update_positions(self.p_from, self.p_to)
        self.update()

    def set_polar(self, length: float, angle_rad: float):
        """Đặt điểm ngọn theo độ dài và góc xoay radian."""
        dx = length * math.cos(angle_rad)
        dy = -length * math.sin(angle_rad)
        self.set_to_point(self.p_from.x() + dx, self.p_from.y() + dy)

    def set_length(self, length: float):
        """Thay đổi độ dài của vector / mũi tên theo phương hiện tại."""
        dx = self.p_to.x() - self.p_from.x()
        dy = self.p_to.y() - self.p_from.y()
        cur_len = math.hypot(dx, dy)
        if cur_len > 1e-4:
            scale = length / cur_len
            self.set_to_point(self.p_from.x() + dx * scale, self.p_from.y() + dy * scale)
        else:
            self.set_to_point(self.p_from.x() + length, self.p_from.y())

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange:
            self.arrow_modifier.set_visible(bool(value))
            if value and hasattr(self, "arrow_modifier"):
                self.arrow_modifier.update_positions(self.p_from, self.p_to)
        elif change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            if getattr(self, "_ignore_position_change", False) or getattr(self, "_in_init", False) or getattr(self, "_is_dragging_endpoint", False):
                return super().itemChange(change, value)
            if hasattr(self, "model") and self.model:
                new_pos = value
                dx = self.p_to.x() - self.p_from.x()
                dy = self.p_to.y() - self.p_from.y()
                self.model.set_point(ATTR_FROM, new_pos.x(), new_pos.y())
                self.model.set_point(ATTR_TO, new_pos.x() + dx, new_pos.y() + dy)
        return super().itemChange(change, value)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        """Vẽ mũi tên khối đa giác 360 độ từ p_from đến p_to."""
        p1 = self.p_from
        p2 = self.p_to
        if math.isnan(p1.x()) or math.isnan(p1.y()) or math.isnan(p2.x()) or math.isnan(p2.y()):
            return

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        dx = p2.x() - p1.x()
        dy = p2.y() - p1.y()
        length = math.hypot(dx, dy)
        if length < 1.0:
            length = 1.0

        # Vector đơn vị hướng theo mũi tên
        mx = dx / length
        my = dy / length

        # Vector pháp tuyến vuông góc
        nx = -my
        ny = mx

        breadth = self.breadth

        if getattr(self, "head_design", DESIGN_HEAD_DEFAULT) == DESIGN_HEAD_HAT:
            # Hat Design (Ánh xạ 1:1 từ updatePathHatDesign trong ArrowWidget.java / PAKMA cổ điển)
            hat_scale = 1.2
            hat_length = min(14.0, length)
            neck_x = p2.x() - mx * hat_length
            neck_y = p2.y() - my * hat_length
            stem_w = breadth * 0.5

            poly = QPolygonF([
                QPointF(p1.x() + nx * stem_w, p1.y() + ny * stem_w),
                QPointF(neck_x + nx * stem_w, neck_y + ny * stem_w),
                QPointF(neck_x + nx * stem_w * hat_scale, neck_y + ny * stem_w * hat_scale),
                p2,  # Đỉnh nhọn mũi tên
                QPointF(neck_x - nx * stem_w * hat_scale, neck_y - ny * stem_w * hat_scale),
                QPointF(neck_x - nx * stem_w, neck_y - ny * stem_w),
                QPointF(p1.x() - nx * stem_w, p1.y() - ny * stem_w),
            ])
        else:
            # Default Design (Khối 7 điểm chuẩn xác 1:1 theo ArrowWidget.java)
            stem_h2 = breadth * 0.22  # Bề dày nửa thân
            head_h2 = breadth * 0.5   # Bề rộng nửa đầu mũi tên
            head_len = min(length * 0.4, breadth * 1.3)

            neck_x = p2.x() - mx * head_len
            neck_y = p2.y() - my * head_len

            poly = QPolygonF([
                QPointF(p1.x() + nx * stem_h2, p1.y() + ny * stem_h2),
                QPointF(neck_x + nx * stem_h2, neck_y + ny * stem_h2),
                QPointF(neck_x + nx * head_h2, neck_y + ny * head_h2),
                p2,  # Đỉnh nhọn mũi tên
                QPointF(neck_x - nx * head_h2, neck_y - ny * head_h2),
                QPointF(neck_x - nx * stem_h2, neck_y - ny * stem_h2),
                QPointF(p1.x() - nx * stem_h2, p1.y() - ny * stem_h2),
            ])

        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width,
                            Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.drawPolygon(poly)

        painter.restore()

    def update_from_model(self):
        """Cập nhật tọa độ và kích thước từ model sau khi lưu PropertyDialog."""
        super().update_from_model()
        if hasattr(self, "model") and self.model:
            pt_from = self.model.get_point(ATTR_FROM, None)
            pt_to = self.model.get_point(ATTR_TO, None)
            if pt_from is not None and pt_to is not None:
                fx, fy = float(pt_from[0]), float(pt_from[1])
                tx, ty = float(pt_to[0]), float(pt_to[1])
                if math.isnan(fx) or math.isnan(fy):
                    fx, fy = 0.0, 0.0
                if math.isnan(tx) or math.isnan(ty):
                    tx, ty = fx, fy
                self.prepareGeometryChange()
                self.p_from = QPointF(0.0, 0.0)
                self.p_to = QPointF(tx - fx, ty - fy)
                self._in_init = True
                self.setPos(fx, fy)
                self._in_init = False
                self.model.put("x", fx)
                self.model.put("y", fy)
                if hasattr(self, "arrow_modifier") and self.arrow_modifier:
                    self.arrow_modifier.update_positions(self.p_from, self.p_to)

            b = self.model.get_double(ATTR_BREADTH, -1.0)
            if b > 0:
                self.breadth = b

            self.head_design = self.model.get_int(ATTR_DESIGN_HEAD, DESIGN_HEAD_DEFAULT)

            c = self.model.get_color("color", None)
            if c:
                if hasattr(self, "fill_color"):
                    self.fill_color = c
                if hasattr(self, "line_color"):
                    self.line_color = c
                if hasattr(self, "head_color"):
                    self.head_color = c
                if hasattr(self, "spring_color"):
                    self.spring_color = c

            bc = self.model.get_color("bordercolor", None)
            if bc and hasattr(self, "border_color"):
                self.border_color = bc

            self.update()

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho ArrowWidget (ArrowSheet, EndpunktSheet, FarbSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.simple_arrow_sheet import ArrowSheet
        from gui.dlg.fusspunkt_sheet import EndpunktSheet
        from gui.dlg.farb_sheet import FarbSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(ArrowSheet(pd))
        pd.add_sheet(EndpunktSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        return pd
