"""
Ánh xạ từ PinWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Chốt ghim trục quay cơ học (Mechanical Pivot Pin) định vị tâm quay cho các đối tượng trên Canvas.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    GAUGE_PREFIX_PIN, PIN_DIAMETER, PIN_COLOR_DEFAULT, PIN_COLOR_BORDER, PIN_COLOR_CENTER,
    ATTR_RIGID_CONNECTION, ATTR_ANGLE, ATTR_TARGET_COUNT, ATTR_TARGET_NAME, ATTR_TARGET_KEY,
    TARGET_CENTER, ATTR_FROM, ATTR_TO
)


class PinWidget(Widget):
    """
    Chốt ghim trục quay cơ học (Ánh xạ từ PinWidget.java / pinpoint.gif).
    Đường kính cố định 18px, đĩa tròn vàng kim, tâm đen và kim chỉ góc quay phi.
    """
    PREFIX = GAUGE_PREFIX_PIN

    def __init__(self, name: str = f"{GAUGE_PREFIX_PIN}1", parent=None,
                 width: float = PIN_DIAMETER, height: float = PIN_DIAMETER):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = False  # Chốt ghim có kích thước cố định chuẩn 18px

        # Cấu hình mặc định trong WidgetModel
        if not self.model.contains(ATTR_RIGID_CONNECTION):
            self.model.put(ATTR_RIGID_CONNECTION, 1)
            self.model.put(ATTR_ANGLE, 0.0)

    def propagate_pos_to_targets(self, new_center: QPointF):
        """Lan truyền vị trí tâm chốt ghim tới các đối tượng liên kết (targetName, targetKey)."""
        target_count = int(self.model.get(ATTR_TARGET_COUNT, 0))
        if target_count <= 0 or not self.scene():
            return

        items_by_name = {getattr(it, "name", ""): it for it in self.scene().items()}
        for i in range(target_count):
            t_name = str(self.model.get(f"{ATTR_TARGET_NAME}{i}", ""))
            t_key = str(self.model.get(f"{ATTR_TARGET_KEY}{i}", ""))
            target = items_by_name.get(t_name)
            if not target:
                continue

            if t_key == TARGET_CENTER:
                target.setPos(new_center)
                target.update()
            elif hasattr(target, "p_from") and hasattr(target, "p_to"):
                if t_key == ATTR_FROM:
                    old_to_scene = target.scenePos() + target.p_to
                    if hasattr(target, "set_endpoints"):
                        target.set_endpoints(new_center, old_to_scene)
                    else:
                        target.setPos(new_center)
                        target.p_to = target.mapFromScene(old_to_scene)
                        target.update()
                elif t_key == ATTR_TO:
                    old_from_scene = target.scenePos() + target.p_from
                    if hasattr(target, "set_endpoints"):
                        target.set_endpoints(old_from_scene, new_center)
                    else:
                        target.p_to = target.mapFromScene(new_center)
                        target.update()

    def apply_simulation_step(self, t: float, variables: Optional[dict] = None):
        """Cập nhật vị trí/góc quay chốt ghim và tự động kéo theo các đối tượng liên kết."""
        super().apply_simulation_step(t, variables)
        d = PIN_DIAMETER
        center = self.scenePos() + QPointF(d / 2.0, d / 2.0)
        self.propagate_pos_to_targets(center)

    def set_angle_rad(self, new_angle: float):
        """
        Cập nhật góc quay của PinWidget và xoay các đối tượng được ghim (targets)
        quanh tâm của PinWidget (Ánh xạ PinWidgetRotateCommand.java).
        """
        self.model.put(ATTR_ANGLE, new_angle)
        self.update()

        target_count = int(self.model.get(ATTR_TARGET_COUNT, 0))
        if target_count <= 0 or not self.scene():
            return

        center = self.scenePos() + QPointF(PIN_DIAMETER / 2.0, PIN_DIAMETER / 2.0)
        items_by_name = {getattr(it, "name", ""): it for it in self.scene().items()}

        for i in range(target_count):
            t_name = str(self.model.get(f"{ATTR_TARGET_NAME}{i}", ""))
            t_key = str(self.model.get(f"{ATTR_TARGET_KEY}{i}", ""))
            target = items_by_name.get(t_name)
            if not target:
                continue

            dist_key = f"pin_dist_{i}"
            dist = float(self.model.get(dist_key, 0.0))
            if dist <= 0.0:
                if hasattr(target, "p_from") and t_key in (ATTR_FROM, ATTR_TO):
                    pt = target.scenePos() + (target.p_to if t_key == ATTR_TO else target.p_from)
                    dist = math.hypot(pt.x() - center.x(), pt.y() - center.y())
                else:
                    dist = math.hypot(target.x() - center.x(), target.y() - center.y())
                if dist < 1.0:
                    dist = 95.0
                self.model.put(dist_key, dist)

            # Vị trí mới khi quay quanh tâm pivot (con lắc buông xuống: góc 0 là thẳng đứng, y hướng xuống)
            nx = center.x() + dist * math.sin(new_angle)
            ny = center.y() + dist * math.cos(new_angle)

            if t_key == "$center$":
                target.setPos(nx, ny)
                target.update()
            elif hasattr(target, "p_from") and hasattr(target, "p_to"):
                local_pt = target.mapFromScene(QPointF(nx, ny))
                if t_key == "from":
                    target.p_from = local_pt
                elif t_key == "to":
                    target.p_to = local_pt
                target.update()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()
        d = PIN_DIAMETER
        center_x = r.x() + d / 2.0
        center_y = r.y() + d / 2.0

        # Viền chọn sáng khi chốt được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.5, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawEllipse(QPointF(center_x, center_y), d / 2.0 + 3.0, d / 2.0 + 3.0)

        # 1. Đĩa tròn ngoài màu vàng kim đặc trưng
        pin_color = self.color if self.color else QColor(PIN_COLOR_DEFAULT)
        painter.setBrush(QBrush(pin_color))
        painter.setPen(QPen(QColor(PIN_COLOR_BORDER), 1.2))
        painter.drawEllipse(QPointF(center_x, center_y), d / 2.0 - 0.5, d / 2.0 - 0.5)

        # 2. Lỗ tâm trục tròn màu đen ở giữa (đường kính d / 3 = 6px)
        inner_radius = d / 6.0
        painter.setBrush(QBrush(QColor(PIN_COLOR_CENTER)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(center_x, center_y), inner_radius, inner_radius)

        # 3. Kim chỉ hướng góc quay (Radial angle line)
        phi = float(self.model.get(ATTR_ANGLE, 0.0))
        arm_len = d / 3.0 + 1.0
        tip_x = center_x + arm_len * math.cos(phi)
        tip_y = center_y + arm_len * math.sin(phi)
        painter.setPen(QPen(QColor(PIN_COLOR_CENTER), 1.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(QPointF(center_x, center_y), QPointF(tip_x, tip_y))

        painter.restore()

    def clear_connections(self):
        """Xóa tất cả các liên kết dây nối gắn vào chốt pin (Ánh xạ ClearPinConnectionAction.java)."""
        scene = self.scene()
        if not scene:
            return
        from gui.widget.connection_widget import ConnectionWidget
        conns_to_remove = []
        for item in scene.items():
            if isinstance(item, ConnectionWidget):
                if getattr(item, "source", None) == self or getattr(item, "target", None) == self:
                    conns_to_remove.append(item)
                elif hasattr(item, "from_name") and (item.from_name == self.name or getattr(item, "to_name", None) == self.name):
                    conns_to_remove.append(item)
        for conn in conns_to_remove:
            conn.remove_self()

    def get_context_menu(self):
        """Tạo menu chuột phải cho PinWidget với hành động Clear connections (Ánh xạ PinWidget.java)."""
        from util.constants import MENU_CLEAR_CONNECTIONS
        menu = super().get_context_menu()
        menu.addSeparator()
        act_clear = menu.addAction(MENU_CLEAR_CONNECTIONS)
        act_clear.triggered.connect(self.clear_connections)
        return menu
