"""
Ánh xạ từ RotateModifier.java, RotatePolygonModifier.java và RotatePolygonControl.java
trong de.uniwuerzburg.physik.pakma.gui.widget và gui.control.

Bộ điều khiển xoay tương tác 360 độ trên Animation Canvas:
- Tâm xoay (Drehzentrum / SPOT_CENTER): Có thể kéo dời tự do đến bất kỳ vị trí nào trên Canvas (đỉnh, tâm, hoặc ngoài hình).
- Cần xoay (Anfasser / SPOT_HAND): Kéo rê chuột quanh tâm để xoay đối tượng 360 độ mượt mà.
- Lưu trữ chuẩn xác vào WidgetModel qua thuộc tính ATTR_ANGLE và ATTR_ROTATE_POINT.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QCursor, QPainterPath, QPainterPathStroker

from util.constants import (
    HOTSPOT_NONE, HOTSPOT_HAND, HOTSPOT_CENTER,
    ROTATE_HANDLE_SIZE, ROTATE_CENTER_SIZE,
    ROTATE_ARM_DEFAULT_RADIUS, ROTATE_ARM_WIDTH,
    COLOR_ROTATE_ARM, COLOR_ROTATE_CENTER_FILL, COLOR_ROTATE_CENTER_BORDER, COLOR_ROTATE_CENTER_DOT,
    COLOR_ROTATE_HAND_FILL, COLOR_ROTATE_HAND_BORDER, COLOR_ROTATE_ACTIVE,
    ATTR_ANGLE, ATTR_ROTATE_POINT, ATTR_TERM_ANGLE
)


class RotateModifier(QGraphicsItem):
    """
    Bộ điều khiển xoay tương tác đồ họa (Ánh xạ từ RotateModifier.java).
    Hiển thị tâm xoay (Center / Drehzentrum), cần xoay (Hand / Anfasser) và cánh tay đòn nối giữa 2 điểm.
    """
    def __init__(self, target_widget, parent=None):
        super().__init__(parent)
        self.widget = target_widget
        self.model = target_widget.model

        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setAcceptHoverEvents(True)
        self.setZValue(100)  # Luôn nổi lên trên Widget mục tiêu để thao tác dễ dàng
        self._ignore_position_change = False

        self.radius = ROTATE_ARM_DEFAULT_RADIUS
        self.hotspot = HOTSPOT_NONE
        self._dragging_spot = HOTSPOT_NONE
        self._last_mouse_angle: float = 0.0

        # Tọa độ Scene của tâm xoay và cần xoay
        self.center_pt = QPointF()
        self.hand_pt = QPointF()
        self.angle: float = 0.0
        self._last_widget_pos = QPointF(self.widget.pos()) if hasattr(self.widget, "pos") else QPointF()

        self.refit_all()

    def get_widget_center(self) -> QPointF:
        """Lấy tâm hình học của Widget mục tiêu theo tọa độ Scene."""
        if hasattr(self.widget, "rect") and hasattr(self.widget, "mapToScene"):
            return self.widget.mapToScene(self.widget.rect().center())
        if hasattr(self.widget, "sceneBoundingRect"):
            return self.widget.sceneBoundingRect().center()
        return self.widget.scenePos()

    def refit_all(self):
        """Khởi tạo hoặc tính toán lại toàn bộ vị trí tâm xoay và cần xoay (Ánh xạ refitAll())."""
        # 1. Nạp tâm xoay từ model hoặc mặc định là tâm của Widget
        rot_pt_data = self.model.get_point(ATTR_ROTATE_POINT, None)
        if rot_pt_data is not None:
            self.center_pt = QPointF(float(rot_pt_data[0]), float(rot_pt_data[1]))
        else:
            self.center_pt = self.get_widget_center()
            self.model.set_point(ATTR_ROTATE_POINT, self.center_pt.x(), self.center_pt.y())

        # 2. Nạp góc xoay từ model
        self.angle = self.model.get_double(ATTR_ANGLE, 0.0)

        # 3. Tính chiều dài cánh tay đòn thích ứng
        w_bounds = self.widget.rect() if hasattr(self.widget, "rect") else None
        half_w = (w_bounds.width() / 2.0) if w_bounds else 50.0
        w_center = self.get_widget_center()
        dist = math.hypot(w_center.x() - self.center_pt.x(), w_center.y() - self.center_pt.y())
        self.radius = max(ROTATE_ARM_DEFAULT_RADIUS, half_w + dist + 35.0)

        if hasattr(self, "widget") and self.widget:
            self._last_widget_pos = QPointF(self.widget.pos())

        self.refit()

    def refit(self):
        """Cập nhật tọa độ cần xoay (Hand) theo góc angle và tâm center_pt."""
        self.prepareGeometryChange()
        w_bounds = self.widget.rect() if hasattr(self.widget, "rect") else None
        half_w = (w_bounds.width() / 2.0) if w_bounds else 50.0
        w_center = self.get_widget_center()
        dist = math.hypot(w_center.x() - self.center_pt.x(), w_center.y() - self.center_pt.y())
        self.radius = max(ROTATE_ARM_DEFAULT_RADIUS, half_w + dist + 35.0)

        arm_len = 0.9 * self.radius
        hx = self.center_pt.x() + arm_len * math.cos(self.angle)
        hy = self.center_pt.y() + arm_len * math.sin(self.angle)
        self.hand_pt = QPointF(hx, hy)
        self.update()

    def rotate_to(self, scene_x: float, scene_y: float):
        """
        Tính góc quay tuyệt đối khi rê chuột tới tọa độ Scene (x, y).
        Đồng bộ trực tiếp với hệ tọa độ màn hình chuẩn và setRotation của Qt.
        """
        dx = scene_x - self.center_pt.x()
        dy = scene_y - self.center_pt.y()
        if math.hypot(dx, dy) < 1e-3:
            return
        ang = math.atan2(dy, dx)
        if ang < 0:
            ang += 2.0 * math.pi
        self.angle = ang % (2.0 * math.pi)

        # Lưu góc vào model và yêu cầu Widget vẽ lại
        self.model.set_double(ATTR_ANGLE, self.angle)
        if hasattr(self.widget, "set_angle_rad"):
            self.widget.set_angle_rad(self.angle)
        elif hasattr(self.widget, "update_rotation"):
            self.widget.update_rotation()

        self.refit()

    def update_from_widget(self, dx: float = 0.0, dy: float = 0.0):
        """Cập nhật vị trí tâm xoay và cần xoay khi Widget mục tiêu di chuyển hoặc thay đổi góc."""
        self.prepareGeometryChange()

        rot_pt_data = self.model.get_point(ATTR_ROTATE_POINT, None)
        if rot_pt_data is not None:
            self.center_pt = QPointF(float(rot_pt_data[0]), float(rot_pt_data[1]))
        elif dx != 0.0 or dy != 0.0:
            self.center_pt = QPointF(self.center_pt.x() + dx, self.center_pt.y() + dy)
            self.model.set_point(ATTR_ROTATE_POINT, self.center_pt.x(), self.center_pt.y())
        else:
            self.center_pt = self.get_widget_center()

        if hasattr(self, "widget") and self.widget:
            self._last_widget_pos = QPointF(self.widget.pos())

        # Cập nhật góc từ model
        self.angle = float(self.model.get_double(ATTR_ANGLE, 0.0))
        self.refit()

    def set_center(self, scene_x: float, scene_y: float):
        """Di chuyển tâm xoay đến tọa độ Scene mới mà không làm dịch chuyển Widget."""
        self.center_pt = QPointF(scene_x, scene_y)
        self.model.set_point(ATTR_ROTATE_POINT, scene_x, scene_y)

        # Cập nhật transformOriginPoint cho widget kèm bù trừ tọa độ để widget không bị giật
        if hasattr(self.widget, "mapToScene") and hasattr(self.widget, "setTransformOriginPoint"):
            ref_scene_before = self.widget.mapToScene(QPointF(0.0, 0.0))
            local_pivot = self.widget.mapFromScene(self.center_pt)
            self.widget.setTransformOriginPoint(local_pivot)
            ref_scene_after = self.widget.mapToScene(QPointF(0.0, 0.0))
            shift = ref_scene_after - ref_scene_before
            if abs(shift.x()) > 1e-4 or abs(shift.y()) > 1e-4:
                self.widget._ignore_rotate_point_shift = True
                try:
                    self.widget.setPos(self.widget.pos() - shift)
                finally:
                    self.widget._ignore_rotate_point_shift = False

        if hasattr(self, "widget") and self.widget:
            self._last_widget_pos = QPointF(self.widget.pos())

        self.refit()
        if hasattr(self.widget, "update"):
            self.widget.update()

    def get_hotspot(self, scene_pos: QPointF) -> int:
        """Kiểm tra con trỏ chuột nằm trên điểm nóng nào (Center hay Hand / Arm)."""
        r_hand = max(ROTATE_HANDLE_SIZE, 16.0)
        r_center = max(ROTATE_CENTER_SIZE, 16.0)

        # 1. Kiểm tra điểm nóng Cần xoay (Hand)
        if math.hypot(scene_pos.x() - self.hand_pt.x(), scene_pos.y() - self.hand_pt.y()) <= r_hand:
            return HOTSPOT_HAND

        # 2. Kiểm tra điểm nóng Tâm xoay (Center)
        if math.hypot(scene_pos.x() - self.center_pt.x(), scene_pos.y() - self.center_pt.y()) <= r_center:
            return HOTSPOT_CENTER

        # 3. Kiểm tra trục cánh tay đòn nối giữa Center và Hand
        v = self.hand_pt - self.center_pt
        len_sq = v.x() * v.x() + v.y() * v.y()
        if len_sq > 1e-4:
            w = scene_pos - self.center_pt
            c = (w.x() * v.x() + w.y() * v.y()) / len_sq
            if 0.0 <= c <= 1.0:
                proj = self.center_pt + v * c
                dist = math.hypot(scene_pos.x() - proj.x(), scene_pos.y() - proj.y())
                if dist <= 12.0:
                    return HOTSPOT_HAND

        return HOTSPOT_NONE

    def shape(self) -> QPainterPath:
        """
        Định nghĩa vùng bắt sự kiện chuột chính xác:
        Bao gồm 2 núm tương tác (Tâm xoay Center và Cần xoay Hand) cùng trục nối giữa chúng.
        Toàn bộ khu vực còn lại trong suốt để nhấp chuột xuyên xuống Widget bên dưới (kéo rê Widget).
        Dùng WindingFill + simplified() để tránh triệt tiêu giao nhau (OddEvenFill) làm rỗng ruột núm kéo.
        """
        path = QPainterPath()
        path.setFillRule(Qt.FillRule.WindingFill)
        r_c = max(ROTATE_CENTER_SIZE / 2.0 + 4.0, 16.0)
        path.addEllipse(self.center_pt, r_c, r_c)
        r_h = max(ROTATE_HANDLE_SIZE / 2.0 + 4.0, 16.0)
        path.addEllipse(self.hand_pt, r_h, r_h)

        # Thêm trục cánh tay đòn nối giữa Center và Hand vào shape để nhấp vào trục không bị hụt
        arm_line = QPainterPath()
        arm_line.moveTo(self.center_pt)
        arm_line.lineTo(self.hand_pt)
        stroker = QPainterPathStroker()
        stroker.setWidth(12.0)
        path.addPath(stroker.createStroke(arm_line))
        return path.simplified()

    def boundingRect(self) -> QRectF:
        """Vùng bao quanh toàn bộ cánh tay đòn, tâm và cần xoay."""
        pad = max(ROTATE_HANDLE_SIZE, ROTATE_CENTER_SIZE) + 8.0
        min_x = min(self.center_pt.x(), self.hand_pt.x()) - pad
        min_y = min(self.center_pt.y(), self.hand_pt.y()) - pad
        max_x = max(self.center_pt.x(), self.hand_pt.x()) + pad
        max_y = max(self.center_pt.y(), self.hand_pt.y()) + pad
        return QRectF(min_x, min_y, max_x - min_x, max_y - min_y)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        """Vẽ cánh tay đòn, núm vặn cần xoay và vòng tròn tâm xoay."""
        # Cơ chế tự dọn dẹp dự phòng: nếu đối tượng mục tiêu không còn tồn tại trên Scene
        if not self.widget or self.widget.scene() is None:
            if self.scene():
                self.scene().removeItem(self)
            return

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # 1. Vẽ đường cánh tay đòn nối giữa Center và Hand
        painter.setPen(QPen(QColor(COLOR_ROTATE_ARM), ROTATE_ARM_WIDTH, Qt.PenStyle.DashLine))
        painter.drawLine(self.center_pt, self.hand_pt)

        # 2. Vẽ núm Cần xoay (Hand - Anfasser)
        h_color = QColor(COLOR_ROTATE_ACTIVE) if (self.hotspot == HOTSPOT_HAND or self._dragging_spot == HOTSPOT_HAND) else QColor(COLOR_ROTATE_HAND_FILL)
        painter.setBrush(QBrush(h_color))
        painter.setPen(QPen(QColor(COLOR_ROTATE_HAND_BORDER), 1.5))
        r_h = ROTATE_HANDLE_SIZE / 2.0
        painter.drawEllipse(self.hand_pt, r_h, r_h)

        # 3. Vẽ Tâm xoay (Center - Drehzentrum)
        c_color = QColor(COLOR_ROTATE_ACTIVE) if (self.hotspot == HOTSPOT_CENTER or self._dragging_spot == HOTSPOT_CENTER) else QColor(COLOR_ROTATE_CENTER_BORDER)
        # Vòng tròn ngoài
        painter.setBrush(QBrush(QColor(COLOR_ROTATE_CENTER_FILL)))
        painter.setPen(QPen(c_color, 1.5))
        r_c = ROTATE_CENTER_SIZE / 2.0
        painter.drawEllipse(self.center_pt, r_c, r_c)
        # Chấm tâm nhỏ ở giữa
        painter.setBrush(QBrush(c_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(self.center_pt, 2.5, 2.5)

        painter.restore()

    # --- Mouse & Hover Events ---

    def hoverMoveEvent(self, event):
        scene_pos = event.scenePos() if hasattr(event, "scenePos") else event.pos()
        spot = self.get_hotspot(scene_pos)
        if spot != self.hotspot:
            self.hotspot = spot
            if spot == HOTSPOT_HAND:
                self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            elif spot == HOTSPOT_CENTER:
                self.setCursor(QCursor(Qt.CursorShape.SizeAllCursor))
            else:
                self.unsetCursor()
            self.update()
        super().hoverMoveEvent(event)

    def hoverLeaveEvent(self, event):
        self.hotspot = HOTSPOT_NONE
        self.unsetCursor()
        self.update()
        super().hoverLeaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            scene_pos = event.scenePos() if hasattr(event, "scenePos") else event.pos()
            self._dragging_spot = self.get_hotspot(scene_pos)
            if self._dragging_spot == HOTSPOT_HAND:
                self._orig_angle = self.angle
                # Part E: bao ve angleterm DETERMINED khoi thao tac xoay.
                w = self.widget
                if w is not None and hasattr(w, "_begin_formula_guard") and hasattr(w, "get_angle"):
                    start_angle = w.get_angle()
                    w._begin_formula_guard(
                        [ATTR_TERM_ANGLE],
                        snapshot=start_angle,
                        changed=lambda: abs(w.get_angle() - start_angle) > 1e-4,
                        restore=lambda: (w.set_angle_rad(start_angle)
                                         if hasattr(w, "set_angle_rad") else None),
                    )
                event.accept()
                self.update()
                return
            elif self._dragging_spot == HOTSPOT_CENTER:
                self._orig_center = QPointF(self.center_pt)
                event.accept()
                self.update()
                return
        event.ignore()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        scene_pos = event.scenePos() if hasattr(event, "scenePos") else event.pos()
        if self._dragging_spot == HOTSPOT_HAND:
            self.rotate_to(scene_pos.x(), scene_pos.y())
            self._refresh_dependents()
            event.accept()
            return
        elif self._dragging_spot == HOTSPOT_CENTER:
            self.set_center(scene_pos.x(), scene_pos.y())
            self._refresh_dependents()
            event.accept()
            return
        event.ignore()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._dragging_spot != HOTSPOT_NONE:
            spot = self._dragging_spot
            self._dragging_spot = HOTSPOT_NONE
            self.update()

            if spot == HOTSPOT_HAND and hasattr(self, "_orig_angle"):
                # Part E: hoi bao ve angleterm luc tha chuot. Cancel -> khophuc
                # goc cu va dong bo self.angle de khong push undo command.
                if hasattr(self.widget, "_finish_formula_guard"):
                    result = self.widget._finish_formula_guard()
                    if result == "cancelled":
                        self.angle = self._orig_angle
                        self.update()
                        event.accept()
                        return
                if abs(self.angle - self._orig_angle) > 1e-4:
                    from gui.command.rotate_widget_cmd import RotateWidgetCommand
                    processor = None
                    sc = self.scene()
                    if sc:
                        if hasattr(sc, "command_processor"):
                            processor = sc.command_processor
                        elif hasattr(sc, "views") and sc.views():
                            v = sc.views()[0]
                            if hasattr(v, "command_processor"):
                                processor = v.command_processor

                    cmd = RotateWidgetCommand(
                        self.widget,
                        old_angle=self._orig_angle,
                        new_angle=self.angle,
                        old_center=self.center_pt,
                        new_center=self.center_pt
                    )
                    if processor:
                        if hasattr(processor, "push"):
                            processor.push(cmd)
                        elif hasattr(processor, "execute"):
                            if hasattr(self.widget, "set_angle_rad"):
                                self.widget.set_angle_rad(self._orig_angle)
                            processor.execute(cmd)
            self._refresh_dependents()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _refresh_dependents(self):
        """Widget khối PHU THUOC (xterm/yterm tro den widget dang xoay) bam theo
        song khi xoay / di tam nguon, giong luc keo di chuyen."""
        w = self.widget
        if w is None:
            return
        from gui.widget.widget import Widget
        # cascade = refresh (widget khoi) + sync (mut cua loi xo/vector) lap lai
        # theo tung tang chuoi neo, nen vat o cuoi chuoi cung khong bi dung yen.
        Widget.cascade_formula_updates(w)

    def contextMenuEvent(self, event):
        """Menu ngữ cảnh: Thoát chế độ xoay hoặc xóa đối tượng."""
        if not self.widget or self.widget.scene() is None:
            if self.scene():
                self.scene().removeItem(self)
            event.accept()
            return

        from PyQt6.QtWidgets import QMenu
        from util.constants import MENU_DELETE, MENU_EXIT_ROTATE
        from util.i18n import tr
        menu = QMenu()
        act_exit = menu.addAction(tr("menu.exit_rotate", MENU_EXIT_ROTATE))
        act_del = menu.addAction(tr("action.delete", MENU_DELETE))
        chosen = menu.exec(event.screenPos())
        if chosen == act_exit:
            self.widget.exit_rotate_mode()
        elif chosen == act_del:
            if self.scene() and hasattr(self.scene(), "delete_selected"):
                self.widget.setSelected(True)
                self.scene().delete_selected()
        event.accept()

    def keyPressEvent(self, event):
        """Bắt sự kiện phím Delete / Backspace khi RotateModifier được kích hoạt."""
        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            if self.scene() and hasattr(self.scene(), "delete_selected"):
                self.scene().delete_selected()
                event.accept()
                return
        super().keyPressEvent(event)
