"""
Ánh xạ từ ArrowWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (fatarrow.gif).
Lớp cơ sở cho toàn bộ các mũi tên và lò xo 2 đầu (Arrow, Vector, Spring).
Quản lý 2 điểm mút (Fusspunkt / from và Endpunkt / to) qua ArrowWidgetModifier.
Cho phép xoay 360 độ và co giãn chiều dài tương tác trực tiếp khi kéo điểm ngọn.
"""
import math
import re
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
    ATTR_DESIGN_HEAD, DESIGN_HEAD_DEFAULT, DESIGN_HEAD_HAT,
    ATTR_ATTACH_MODE_END, ATTR_ATTACH_MODE_START, ATTACH_MODE_ELASTIC, ATTACH_MODE_TETHER,
    ATTR_ATTACH_TARGET_END, ATTR_ATTACH_TARGET_START, ATTR_ATTACH_ANCHOR_END, ATTR_ATTACH_ANCHOR_START,
    ATTR_START_X_TERM, ATTR_START_Y_TERM, ATTR_END_X_TERM, ATTR_END_Y_TERM,
    ANCHOR_TO_PROPERTY, OBJECT_PROPERTIES,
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
            # KHONG tu dong seed model['color'] / model['border_color'] o day nua.
            # Ly do: cac subclass (SpringWidget, VectorWidget) dat mau rieng SAU
            # super().__init__(). Neu parent da seed model.color = ARROW default
            # thi check 'if color not in model' cua subclass se TRUE -> subclass
            # giu nguyen gia tri dung cua no. Nhung neu parent seed truoc thi
            # subclass bo qua, model.color van la ARROW default -> Sai mau.
            # Cach an toan: de subclass tu seed, parent khong seed.
        self._in_init = False


        # Bộ điều khiển 2 điểm mút (ArrowWidgetModifier)
        self.arrow_modifier = ArrowWidgetModifier(self)
        self.arrow_modifier.update_positions(self.p_from, self.p_to)

    def boundingRect(self) -> QRectF:
        self._resolve_dynamic_endpoints()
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
        # (Duong net dut tether KHONG nam trong boundingRect nua - render o cap Scene
        #  trong WidgetPanel.drawForeground de khong gay ghost trail khi keo nhanh
        #  va khong lam phat shape click-testing cua than object.)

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
        """Cập nhật tọa độ 2 điểm mút (Gốc & Ngọn) từ Scene Coordinates.

        CHAN gia tri non-finite (NaN/Inf): day la net chan cuoi cung de khong
        bao gio commit hinh hoc vo ly -> sinh boundingRect NaN -> object thoat
        khoi scene.items() (app tuong da xoa) nhung van con in 'bong ma' tren
        view. Nho do, loi ghost dien ra du la Oval hay Rect (khong ph thuoc
        loai doi tuong duoc dinh).
        """
        if not (math.isfinite(scene_from.x()) and math.isfinite(scene_from.y())
                and math.isfinite(scene_to.x()) and math.isfinite(scene_to.y())):
            return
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

    def _resolve_dynamic_endpoints(self):
        """Recompute endpoint local coords from current target scene position.
        Matches Java ArrowWidget.getStartPoint()/getEndPoint() which always
        dynamically resolve elastic attachments at paint time."""
        if getattr(self, '_in_init', True) or getattr(self, '_resolving', False):
            return
        self._resolving = True
        try:
            self._do_resolve_endpoints()
        finally:
            self._resolving = False

    def _do_resolve_endpoints(self):
        if not hasattr(self, 'model') or not self.model:
            return
        # Resolve END (tip) endpoint
        t_name, t_anchor, t_mode = self.get_attached_target_info("to")
        if t_name and t_mode == ATTACH_MODE_ELASTIC:
            target = self.find_widget_by_name(t_name)
            if target:
                scene_pt = self.calc_anchor_scene_pos(target, t_anchor)
                local_pt = self.mapFromScene(scene_pt)
                if not (math.isfinite(local_pt.x()) and math.isfinite(local_pt.y())):
                    return
                if (abs(self.p_to.x() - local_pt.x()) > 0.5 or
                        abs(self.p_to.y() - local_pt.y()) > 0.5):
                    self.prepareGeometryChange()
                    self.p_to = local_pt
        # Resolve START (tail) endpoint — XU LY DOI XUOI voi END.
        # Bat bien (invariant) cua ArrowWidget: p_from LUON = (0,0) va pos()
        # = vi tri Scene cua diem from. Khi from bi neo elastic va dich the di
        # chuyen, ta TINH TIEN pos() toi neo MOI va GIU mui (tip) tai vi tri
        # Scene hien tai (quy p_to ve toa do local cua origin moi). Nho khong
        # bac thang p_from khoi (0,0) va co chan _ignore_position_change, resolve
        # khong con tai-enter itemChange gay bung toa do nua.
        s_name, s_anchor, s_mode = self.get_attached_target_info("from")
        if s_name and s_mode == ATTACH_MODE_ELASTIC:
            target = self.find_widget_by_name(s_name)
            if target:
                scene_pt = self.calc_anchor_scene_pos(target, s_anchor)
                if not (math.isfinite(scene_pt.x()) and math.isfinite(scene_pt.y())):
                    return
                if (abs(self.pos().x() - scene_pt.x()) > 0.5 or
                        abs(self.pos().y() - scene_pt.y()) > 0.5):
                    # Vi tri Scene hien tai cua mui (from + p_to, p_from = 0/0).
                    tip_scene = self.mapToScene(
                        QPointF(self.p_from.x() + self.p_to.x(),
                                self.p_from.y() + self.p_to.y()))
                    self.prepareGeometryChange()
                    self._ignore_position_change = True
                    self.setPos(scene_pt)
                    self._ignore_position_change = False
                    self.p_from = QPointF(0.0, 0.0)
                    self.p_to = self.mapFromScene(tip_scene)
                    if hasattr(self, 'arrow_modifier') and self.arrow_modifier:
                        self.arrow_modifier.update_positions(
                            self.p_from, self.p_to)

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

                # Kiểm tra xem các đầu mút có đang được gắn vào đối tượng nào không
                t_to, anch_to, mode_to = self.get_attached_target_info("to")
                t_from, anch_from, mode_from = self.get_attached_target_info("from")

                tw_to = self.find_widget_by_name(t_to) if t_to else None
                tw_from = self.find_widget_by_name(t_from) if t_from else None

                pinned_to = self.calc_anchor_scene_pos(tw_to, anch_to) if (tw_to and mode_to == ATTACH_MODE_ELASTIC) else None
                pinned_from = self.calc_anchor_scene_pos(tw_from, anch_from) if (tw_from and mode_from == ATTACH_MODE_ELASTIC) else None

                if pinned_to is not None and pinned_from is not None:
                    # Cả 2 đầu đều bị khóa cố định vào 2 vật thể: Không cho phép dịch chuyển vị trí rời khỏi
                    self.prepareGeometryChange()
                    self.p_from = QPointF(0.0, 0.0)
                    self.p_to = QPointF(pinned_to.x() - pinned_from.x(), pinned_to.y() - pinned_from.y())
                    self.model.set_point(ATTR_FROM, pinned_from.x(), pinned_from.y())
                    self.model.set_point(ATTR_TO, pinned_to.x(), pinned_to.y())
                    if hasattr(self, "arrow_modifier") and self.arrow_modifier:
                        self.arrow_modifier.update_positions(self.p_from, self.p_to)
                    self.update()
                    return pinned_from

                elif pinned_to is not None:
                    # Đầu ngọn (to) gắn chặt vào vật thể (ví dụ đỉnh ball):
                    # Khi người dùng kéo rê thân lò xo, đầu from di chuyển theo chuột, còn đầu to giữ nguyên ở đỉnh ball!
                    self.prepareGeometryChange()
                    scene_from = new_pos
                    self.p_from = QPointF(0.0, 0.0)
                    self.p_to = QPointF(pinned_to.x() - scene_from.x(), pinned_to.y() - scene_from.y())
                    self.model.set_point(ATTR_FROM, scene_from.x(), scene_from.y())
                    self.model.set_point(ATTR_TO, pinned_to.x(), pinned_to.y())
                    self.model.put(ATTR_X, scene_from.x())
                    self.model.put(ATTR_Y, scene_from.y())
                    if hasattr(self, "arrow_modifier") and self.arrow_modifier:
                        self.arrow_modifier.update_positions(self.p_from, self.p_to)
                    self.update()
                    return scene_from

                elif pinned_from is not None:
                    # Đầu gốc (from) gắn chặt vào vật thể (ví dụ tường/trần):
                    # Gốc luôn neo tại vật thể; điểm ngọn theo ĐỘ LỆCH TÍCH LŨY
                    # của thao tác kéo tính từ lúc bấm chuột (tính tuyệt đối theo
                    # baseline), KHÔNG cộng dồn delta mỗi frame. Lỗi cũ: p_to +=
                    # delta liên tục trong khi self.pos() bị ghim -> delta là tổng
                    # lệch -> p_to bùng nổ, lò xo giãn thành đường thẳng cực nhanh
                    # và sinh tọa độ vượt ngưỡng khiên không xóa được nữa.
                    self.prepareGeometryChange()
                    base = getattr(self, "_pin_from_drag_baseline", None)
                    if base is None:
                        base = (QPointF(self.pos()), QPointF(self.p_to))
                        self._pin_from_drag_baseline = base
                    base_pos, base_p_to = base
                    delta = QPointF(new_pos.x() - base_pos.x(), new_pos.y() - base_pos.y())
                    self.p_to = QPointF(base_p_to.x() + delta.x(), base_p_to.y() + delta.y())
                    self.model.set_point(ATTR_FROM, pinned_from.x(), pinned_from.y())
                    self.model.set_point(ATTR_TO, pinned_from.x() + self.p_to.x(), pinned_from.y() + self.p_to.y())
                    if hasattr(self, "arrow_modifier") and self.arrow_modifier:
                        self.arrow_modifier.update_positions(self.p_from, self.p_to)
                    self.update()
                    return pinned_from

                else:
                    # Không có đầu nào bị khóa elastic: tịnh tiến tự do cả 2 đầu
                    dx = self.p_to.x() - self.p_from.x()
                    dy = self.p_to.y() - self.p_from.y()
                    self.model.set_point(ATTR_FROM, new_pos.x(), new_pos.y())
                    self.model.set_point(ATTR_TO, new_pos.x() + dx, new_pos.y() + dy)
                    if mode_to == ATTACH_MODE_TETHER or mode_from == ATTACH_MODE_TETHER:
                        # tether render o scene-level: pha scene.update() de ve lai
                        # duong net dut (va xoa vet cu) moi frame di chuyen
                        if self.scene():
                            self.scene().update()
        return super().itemChange(change, value)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        """Vẽ mũi tên khối đa giác 360 độ từ p_from đến p_to."""
        self._resolve_dynamic_endpoints()
        p1 = self.p_from
        p2 = self.p_to
        if (math.isnan(p1.x()) or math.isnan(p1.y()) or math.isnan(p2.x()) or math.isnan(p2.y())
                or math.isinf(p1.x()) or math.isinf(p1.y()) or math.isinf(p2.x()) or math.isinf(p2.y())):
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
        # Tether line render o scene-level (WidgetPanel.drawForeground)

    def get_attached_target_info(self, spot: str = "to") -> tuple[Optional[str], Optional[str], str]:
        """
        Lấy thông tin đối tượng đích được gắn vào mút (spot = 'to' hoặc 'from').
        Trả về: (target_name, anchor_point, attach_mode)
        """
        if not hasattr(self, "model") or not self.model:
            return None, None, ATTACH_MODE_ELASTIC

        if spot == "to":
            mode = self.model.get_string(ATTR_ATTACH_MODE_END, ATTACH_MODE_ELASTIC)
            t_name = self.model.get_string(ATTR_ATTACH_TARGET_END, "")
            anch = self.model.get_string(ATTR_ATTACH_ANCHOR_END, "")
            xterm = self.model.get_string(ATTR_END_X_TERM, "")
            yterm = self.model.get_string(ATTR_END_Y_TERM, "")
        else:
            mode = self.model.get_string(ATTR_ATTACH_MODE_START, ATTACH_MODE_ELASTIC)
            t_name = self.model.get_string(ATTR_ATTACH_TARGET_START, "")
            anch = self.model.get_string(ATTR_ATTACH_ANCHOR_START, "")
            xterm = self.model.get_string(ATTR_START_X_TERM, "")
            yterm = self.model.get_string(ATTR_START_Y_TERM, "")

        if t_name and anch:
            return t_name, anch, mode

        # Fallback phân tích từ biểu thức xterm / yterm
        combined = f"{xterm} {yterm}".strip()
        if not combined:
            return None, None, mode

        m = re.search(r"<([\w\s]+)>", combined)
        if m:
            target_name = m.group(1).strip()
        else:
            m = re.search(r"\b([a-zA-Z_]\w*)\.(get[a-zA-Z0-9_]*|[xywh]|width|height|pos|center|top|bottom|left|right|centerx|centery|leftx|lefty|rightx|righty|topx|topy|bottomx|bottomy)\b", combined)
            if m:
                target_name = m.group(1).strip()
            else:
                return None, None, mode

        lower_comb = combined.lower()
        if ".topy" in lower_comb or ".top" in lower_comb:
            anchor = "topy"
        elif ".bottomy" in lower_comb or ".bottom" in lower_comb:
            anchor = "bottomy"
        elif ".leftx" in lower_comb or ".left" in lower_comb:
            anchor = "leftx"
        elif ".rightx" in lower_comb or ".right" in lower_comb:
            anchor = "rightx"
        elif ".centery" in lower_comb:
            anchor = "centery"
        elif ".centerx" in lower_comb:
            anchor = "centerx"
        else:
            anchor = "center"

        return target_name, anchor, mode

    def find_widget_by_name(self, name: str) -> Optional[Widget]:
        """Tìm Widget trên Scene theo tên (hoặc model name)."""
        scene = self.scene()
        if not scene or not name:
            return None
        target_clean = name.strip().lower()
        for it in scene.items():
            if isinstance(it, Widget):
                if getattr(it, "_is_handle", False) or getattr(it, "_is_modifier", False):
                    continue
                w_name = getattr(it, "name", "").strip().lower()
                m_name = it.model.name.strip().lower() if hasattr(it, "model") and it.model and hasattr(it.model, "name") else ""
                if w_name == target_clean or m_name == target_clean:
                    return it
        return None

    @staticmethod
    def calc_anchor_scene_pos(target_widget: Widget, anchor: str = "center") -> QPointF:
        """Tọa Scene cua diem neo tren target (ho tro 10 property + backward compat)."""
        if hasattr(target_widget, "rect") and hasattr(target_widget, "mapToScene"):
            r = target_widget.rect()
            cx = r.center().x()
            cy = r.center().y()
            # Resolve backward-compat alias: "top"→"topy", "x"→"centerx", etc.
            anch = (anchor or "center").strip().lower()
            prop = ANCHOR_TO_PROPERTY.get(anch, anch)
            # Map property name → local coordinate
            if prop == "centerx":
                local_pt = QPointF(cx, cy)
            elif prop == "centery":
                local_pt = QPointF(cx, cy)
            elif prop == "leftx":
                local_pt = QPointF(r.left(), cy)
            elif prop == "lefty":
                local_pt = QPointF(r.left(), cy)
            elif prop == "rightx":
                local_pt = QPointF(r.right(), cy)
            elif prop == "righty":
                local_pt = QPointF(r.right(), cy)
            elif prop == "topx":
                local_pt = QPointF(cx, r.top())
            elif prop == "topy":
                local_pt = QPointF(cx, r.top())
            elif prop == "bottomx":
                local_pt = QPointF(cx, r.bottom())
            elif prop == "bottomy":
                local_pt = QPointF(cx, r.bottom())
            else:
                local_pt = QPointF(cx, cy)  # fallback center
            return target_widget.mapToScene(local_pt)
        elif hasattr(target_widget, "scenePos"):
            return target_widget.scenePos()
        return QPointF(0.0, 0.0)

    def get_tether_scene_points(self) -> dict[str, QPointF]:
        """Trả về tọa độ Scene của điểm neo của các vật thể được kết nối ở chế độ ATTACH_MODE_TETHER."""
        res = {}
        scene = self.scene()
        if not scene or not hasattr(self, "model") or not self.model:
            return res

        for spot in ("from", "to"):
            target_name, anchor, mode = self.get_attached_target_info(spot)
            if mode == ATTACH_MODE_TETHER and target_name:
                tw = self.find_widget_by_name(target_name)
                if tw and tw.scene() == scene:
                    res[spot] = self.calc_anchor_scene_pos(tw, anchor or "center")
        return res

    def paint_tether_line(self, painter: QPainter):
        """Vẽ đường nét đứt chỉ báo liên kết (Tether line) khi ở chế độ ATTACH_MODE_TETHER.
        Duoc goi tu Scene-level (WidgetPanel.drawForeground) voi painter dang o
        HE TOA DO SCENE (khong phai toa do local cua item)."""
        tethers = self.get_tether_scene_points()
        if not tethers:
            return

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        tether_pen = QPen(QColor(0, 150, 255, 200), 1.6, Qt.PenStyle.DashLine, Qt.PenCapStyle.RoundCap)
        tether_pen.setDashPattern([4, 4])
        painter.setPen(tether_pen)

        for spot, scene_pt in tethers.items():
            p_anchor = scene_pt  # Scene coordinates: giu nguyen toa do scene
            p_end = self.mapToScene(self.p_to if spot == "to" else self.p_from)

            # Vẽ đường gióng nét đứt
            painter.drawLine(p_end, p_anchor)

            # Vẽ điểm chốt chỉ báo liên kết ở đầu đối tượng đích
            painter.setBrush(QBrush(QColor(0, 150, 255, 180)))
            painter.setPen(QPen(QColor(255, 255, 255, 220), 1.2))
            painter.drawEllipse(p_anchor, 3.5, 3.5)

            # Vẽ điểm chốt ở đầu mút
            painter.setBrush(QBrush(QColor(255, 255, 255, 220)))
            painter.setPen(QPen(QColor(0, 150, 255, 220), 1.2))
            painter.drawEllipse(p_end, 2.5, 2.5)

        painter.restore()

    @classmethod
    def sync_attached_endpoints(cls, target_widget: Widget):
        """Đồng bộ thời gian thực các đối tượng lò xo/vector/mũi tên gắn mút vào target_widget."""
        scene = target_widget.scene()
        if not scene:
            return
        target_name = getattr(target_widget, "name", "").strip().lower()
        if not target_name:
            return

        for item in scene.items():
            if isinstance(item, ArrowWidget) and item != target_widget:
                if getattr(item, "_is_handle", False) or getattr(item, "_is_modifier", False):
                    continue
                # Kiểm tra cả 2 mút: 'to' (ngọn) và 'from' (gốc)
                t_to, anch_to, mode_to = item.get_attached_target_info("to")
                t_from, anch_from, mode_from = item.get_attached_target_info("from")

                need_update = False
                cur_from = item.mapToScene(item.p_from)
                cur_to = item.mapToScene(item.p_to)

                new_from = cur_from
                new_to = cur_to

                if t_to and t_to.lower() == target_name:
                    if mode_to == ATTACH_MODE_ELASTIC:
                        new_to = item.calc_anchor_scene_pos(target_widget, anch_to)
                        need_update = True
                    elif mode_to == ATTACH_MODE_TETHER:
                        # Chi can repaint (tether render o scene-level, khong ping
                        # vao boundingRect nen khong can prepareGeometryChange)
                        item.update()
                        if item.scene():
                            item.scene().update()

                if t_from and t_from.lower() == target_name:
                    if mode_from == ATTACH_MODE_ELASTIC:
                        new_from = item.calc_anchor_scene_pos(target_widget, anch_from)
                        need_update = True
                    elif mode_from == ATTACH_MODE_TETHER:
                        item.update()
                        if item.scene():
                            item.scene().update()

                if need_update:
                    item.set_endpoints(new_from, new_to)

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
                # ArrowWidget ve bang fill_color + border_color (than mui ten khoi).
                # KHONG broadcast sang line_color / head_color / spring_color -
                # VectorWidget va SpringWidget co mau rieng va tu cap nhat
                # trong update_from_model cua lop do (tranh loi "OK -> doi mau").
                if hasattr(self, "fill_color"):
                    self.fill_color = c

            bc = self.model.get_color("bordercolor", None)
            if bc and hasattr(self, "border_color"):
                self.border_color = bc

            self.update()

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho ArrowWidget (ArrowSheet, EndpunktSheet, FarbSheet, CoordinateSystemSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.simple_arrow_sheet import ArrowSheet
        from gui.dlg.endpunkt_sheet import EndpunktSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        # JPAKMA ArrowWidget.java: Fusspunkt + Endpunkt deu gan FRONT.
        # Thu tu them nguoc de Endpunkt nam sau Arrow trong tabs.
        pd.add_sheet(EndpunktSheet(pd), PropertyDialog.FRONT)
        pd.add_sheet(ArrowSheet(pd), PropertyDialog.FRONT)
        return pd
