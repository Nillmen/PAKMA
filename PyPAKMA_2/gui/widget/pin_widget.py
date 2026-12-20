"""
Ánh xạ từ PinWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Chốt ghim trục quay cơ học (Mechanical Pivot Pin) định vị tâm quay cho các đối tượng trên Canvas.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget, QGraphicsItem
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width as _border_width
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    GAUGE_PREFIX_PIN, PIN_DIAMETER, PIN_COLOR_DEFAULT, PIN_COLOR_BORDER, PIN_COLOR_CENTER,
    ATTR_RIGID_CONNECTION, ATTR_ANGLE, ATTR_TARGET_COUNT, ATTR_TARGET_NAME, ATTR_TARGET_KEY,
    ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_CLASS, ATTR_DASHES,
    TARGET_CENTER, ATTR_FROM, ATTR_TO, ATTR_X, ATTR_Y
)


class PinWidget(Widget):
    """
    Chốt ghim trục quay cơ học (Ánh xạ từ PinWidget.java / pinpoint.gif).
    Đường kính cố định 18px, đĩa tròn vàng kim, tâm đen và kim chỉ góc quay phi.
    DesignTool (JPAKMA PinWidget.java line 27): chi hien khi soan thao,
    tu dong AN khi bam Play.
    """
    PREFIX = GAUGE_PREFIX_PIN
    IS_DESIGN_TOOL = True
    # Pin không dùng Qt RotateModifier (xoay qua set_angle_rad riêng + kim chỉ hướng),
    # nhưng vẫn nhận công thức góc `angleterm` lúc mô phỏng.
    supports_angle_term = True

    def relative_ref_points(self) -> list:
        return [("Center", "Center")]

    def __init__(self, name: str = f"{GAUGE_PREFIX_PIN}1", parent=None,
                 width: float = PIN_DIAMETER, height: float = PIN_DIAMETER):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = False  # Chốt ghim có kích thước cố định chuẩn 18px
        self.fill_color = QColor(PIN_COLOR_DEFAULT)
        self.border_color = QColor(PIN_COLOR_BORDER)
        self.border_width = 1.2

        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            if ATTR_COLOR not in self.model.data:
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if ATTR_BORDER_COLOR not in self.model.data and "bordercolor" not in self.model.data:
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            if ATTR_BORDER not in self.model.data:
                self.model.put(ATTR_BORDER, self.border_width)

        # Cấu hình mặc định trong WidgetModel
        if not self.model.contains(ATTR_RIGID_CONNECTION):
            self.model.put(ATTR_RIGID_CONNECTION, 1)
            self.model.put(ATTR_ANGLE, 0.0)

    def translate_targets(self, dx: float, dy: float):
        """
        Dịch chuyển các đối tượng liên kết theo delta (dx, dy) khi chốt ghim di chuyển
        (Ánh xạ 1:1 từ PinWidgetMoveCommand.java trong Java JPAKMA).
        """
        if abs(dx) < 1e-6 and abs(dy) < 1e-6:
            return
        target_count = int(self.model.get(ATTR_TARGET_COUNT, 0))
        is_rigid = int(self.model.get(ATTR_RIGID_CONNECTION, 1)) == 1
        if target_count <= 0 or not self.scene() or not is_rigid:
            return

        if hasattr(self, "_pin_anchors") and self._pin_anchors:
            for k, (orig_pt, orig_ang) in list(self._pin_anchors.items()):
                self._pin_anchors[k] = (QPointF(orig_pt.x() + dx, orig_pt.y() + dy), orig_ang)

        items_by_name = {getattr(it, "name", ""): it for it in self.scene().items()}
        for i in range(target_count):
            t_name = str(self.model.get(f"{ATTR_TARGET_NAME}{i}", ""))
            t_key = str(self.model.get(f"{ATTR_TARGET_KEY}{i}", ""))
            target = items_by_name.get(t_name)
            if not target:
                continue

            if hasattr(target, "p_from") and hasattr(target, "p_to"):
                cur_from = target.mapToScene(target.p_from)
                cur_to = target.mapToScene(target.p_to)
                if t_key == ATTR_FROM or t_key == "from":
                    new_from = QPointF(cur_from.x() + dx, cur_from.y() + dy)
                    if hasattr(target, "set_endpoints"):
                        target.set_endpoints(new_from, cur_to)
                elif t_key == ATTR_TO or t_key == "to":
                    new_to = QPointF(cur_to.x() + dx, cur_to.y() + dy)
                    if hasattr(target, "set_endpoints"):
                        target.set_endpoints(cur_from, new_to)
                else:
                    new_from = QPointF(cur_from.x() + dx, cur_from.y() + dy)
                    new_to = QPointF(cur_to.x() + dx, cur_to.y() + dy)
                    if hasattr(target, "set_endpoints"):
                        target.set_endpoints(new_from, new_to)
            else:
                target.setPos(target.x() + dx, target.y() + dy)
                if hasattr(target, "model") and target.model:
                    target.model.put(ATTR_X, target.x())
                    target.model.put(ATTR_Y, target.y())
                target.update()

    def apply_simulation_step(self, t: float, variables: Optional[dict] = None,
                              *, skip_graph: bool = False):
        """Cập nhật góc quay / vị trí chốt ghim và tịnh tiến các đối tượng liên kết nếu pin di chuyển."""
        old_pos = self.scenePos()
        super().apply_simulation_step(t, variables, skip_graph=skip_graph)
        new_pos = self.scenePos()
        dx = new_pos.x() - old_pos.x()
        dy = new_pos.y() - old_pos.y()
        if abs(dx) > 1e-4 or abs(dy) > 1e-4:
            self.translate_targets(dx, dy)

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            if not getattr(self, "_in_init", False) and not getattr(self, "_ignore_position_change", False):
                old_pos = self.pos()
                new_pos = value
                dx = new_pos.x() - old_pos.x()
                dy = new_pos.y() - old_pos.y()
                if abs(dx) > 1e-4 or abs(dy) > 1e-4:
                    self.translate_targets(dx, dy)
        return super().itemChange(change, value)

    def set_angle_rad(self, new_angle: float):
        """
        Cập nhật góc quay của PinWidget và xoay các đối tượng được ghim (targets)
        quanh tâm của PinWidget bằng phép quay Affine (Ánh xạ PinWidgetRotateCommand.java).
        """
        target_count = int(self.model.get(ATTR_TARGET_COUNT, 0))
        is_rigid = int(self.model.get(ATTR_RIGID_CONNECTION, 1)) == 1

        if target_count > 0 and self.scene() and is_rigid:
            center = self.scenePos()
            items_by_name = {getattr(it, "name", ""): it for it in self.scene().items()}

            if not hasattr(self, "_pin_anchors"):
                self._pin_anchors = {}

            for i in range(target_count):
                t_name = str(self.model.get(f"{ATTR_TARGET_NAME}{i}", ""))
                t_key = str(self.model.get(f"{ATTR_TARGET_KEY}{i}", ""))
                target = items_by_name.get(t_name)
                if not target:
                    continue

                anchor_key = (t_name, t_key)
                if anchor_key not in self._pin_anchors:
                    # Ghi nhận tọa độ neo mốc ban đầu và góc xoay ban đầu
                    orig_angle = float(self.model.get(ATTR_ANGLE, 0.0))
                    if hasattr(target, "p_from") and hasattr(target, "p_to"):
                        if t_key == ATTR_FROM or t_key == "from":
                            orig_pt = target.mapToScene(target.p_from)
                        else:
                            orig_pt = target.mapToScene(target.p_to)
                    else:
                        orig_pt = target.scenePos()
                    self._pin_anchors[anchor_key] = (orig_pt, orig_angle)

                orig_pt, orig_angle = self._pin_anchors[anchor_key]
                # Phép quay quanh tâm chốt với góc d_theta = orig_angle - new_angle (chuẩn JPAKMA)
                d_theta = orig_angle - new_angle
                dx = orig_pt.x() - center.x()
                dy = orig_pt.y() - center.y()
                cos_t = math.cos(d_theta)
                sin_t = math.sin(d_theta)
                nx = center.x() + dx * cos_t - dy * sin_t
                ny = center.y() + dx * sin_t + dy * cos_t
                new_target_scene = QPointF(nx, ny)

                if hasattr(target, "p_from") and hasattr(target, "p_to"):
                    if hasattr(target, "set_endpoints"):
                        cur_from_scene = target.mapToScene(target.p_from)
                        cur_to_scene = target.mapToScene(target.p_to)
                        if t_key == ATTR_FROM or t_key == "from":
                            target.set_endpoints(new_target_scene, cur_to_scene)
                        else:
                            target.set_endpoints(cur_from_scene, new_target_scene)
                    else:
                        local_pt = target.mapFromScene(new_target_scene)
                        if t_key == ATTR_FROM or t_key == "from":
                            target.p_from = local_pt
                        else:
                            target.p_to = local_pt
                        target.update()
                elif t_key == TARGET_CENTER or t_key == "$center$":
                    target.setPos(new_target_scene)
                    if hasattr(target, "model") and target.model:
                        r = target.rect() if hasattr(target, "rect") else target.boundingRect()
                        target.model.put(ATTR_X, new_target_scene.x() - r.width() / 2.0)
                        target.model.put(ATTR_Y, new_target_scene.y() - r.height() / 2.0)
                    target.update()
                else:
                    target.setPos(new_target_scene)
                    if hasattr(target, "model") and target.model:
                        target.model.put(ATTR_X, new_target_scene.x())
                        target.model.put(ATTR_Y, new_target_scene.y())
                    target.update()

        self.angle_rad = float(new_angle)
        self.model.put(ATTR_ANGLE, new_angle)
        self.update()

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

        # 1. Đĩa tròn ngoài màu vàng kim đặc trưng (tôn trọng màu & viền Display)
        pin_color = self.color if self.color else QColor(PIN_COLOR_DEFAULT)
        painter.setBrush(QBrush(pin_color))
        b_col = (
            get_color(self.model, ATTR_BORDER_COLOR, None)
            or get_color(self.model, "bordercolor", None)
            or QColor(PIN_COLOR_BORDER)
        )
        b_w = _border_width(self.model, 1.2)
        if b_w > 0:
            pen = QPen(b_col, b_w)
            dashes = self.model.get_string(ATTR_DASHES, "") or ""
            if dashes:
                pat = parse_dash_pattern(dashes)
                if pat:
                    pen.setDashPattern(pat)
            painter.setPen(pen)
        else:
            painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(center_x, center_y), d / 2.0 - 0.5, d / 2.0 - 0.5)

        # 2. Lỗ tâm trục tròn màu đen ở giữa (đường kính d / 3 = 6px)
        inner_radius = d / 6.0
        painter.setBrush(QBrush(QColor(PIN_COLOR_CENTER)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(center_x, center_y), inner_radius, inner_radius)

        # 3. Kim chỉ hướng góc quay (Radial angle line)
        # Đồng bộ chiều toán học ngược chiều kim đồng hồ (-sin trên trục Y-xuống của Qt),
        # khớp phép quay mục tiêu trong set_angle_rad() (d_theta = orig_angle - new_angle).
        phi = float(self.model.get(ATTR_ANGLE, 0.0))
        arm_len = d / 3.0 + 1.0
        tip_x = center_x + arm_len * math.cos(phi)
        tip_y = center_y - arm_len * math.sin(phi)
        painter.setPen(QPen(QColor(PIN_COLOR_CENTER), 1.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(QPointF(center_x, center_y), QPointF(tip_x, tip_y))

        painter.restore()

    def clear_connections(self):
        """Xóa tất cả các liên kết của PinWidget (Ánh xạ PinWidgetClearCommand.java)."""
        if hasattr(self, "model") and self.model:
            cnt = int(self.model.get(ATTR_TARGET_COUNT, 0))
            for i in range(cnt):
                self.model.remove(f"{ATTR_TARGET_NAME}{i}")
                self.model.remove(f"{ATTR_TARGET_KEY}{i}")
                self.model.remove(f"targetPoint{i}")
            self.model.remove(ATTR_TARGET_COUNT)
        if hasattr(self, "_pin_anchors"):
            self._pin_anchors.clear()
        self.update()

    def get_context_menu(self):
        """Tạo menu chuột phải cho PinWidget với hành động Clear connections (Ánh xạ PinWidget.java)."""
        from util.constants import MENU_CLEAR_CONNECTIONS
        from util.i18n import tr
        menu = super().get_context_menu()
        menu.addSeparator()
        act_clear = menu.addAction(tr("menu.clear_connections", MENU_CLEAR_CONNECTIONS))
        act_clear.triggered.connect(self.clear_connections)
        return menu

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính chuẩn JPAKMA cho PinWidget (Pin, Display, Coordinate system).
        Không gắn OrtSheet để tránh ghi đè X/Y/Angle do PinDialogSheet quản lý."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.pin_dialog_sheet import PinDialogSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        # JPAKMA PinWidget.java: addSheet(new PinDialogSheet(pd, ...), FRONT).
        # Title co dinh "Pin" (nhat quan voi cac sheet khac, dich duoc qua i18n).
        pd.add_sheet(PinDialogSheet(pd), PropertyDialog.FRONT)
        return pd

