"""
Lệnh xoay Widget trên Canvas (Ánh xạ từ RotateTransformWidgetCommand.java).
"""
from PyQt6.QtCore import QPointF
from gui.command.command import Command
from util.constants import CMD_ROTATE_WIDGET, ATTR_ANGLE, ATTR_ROTATE_POINT
from util.i18n import tr


class RotateWidgetCommand(Command):
    """
    Xoay Widget quanh tâm xoay theo một góc nhất định.
    Hỗ trợ hoàn tác (Undo) và làm lại (Redo).
    """
    def __init__(self, widget, old_angle: float, new_angle: float, old_center=None, new_center=None):
        desc = f"{tr('cmd.rotate_widget', CMD_ROTATE_WIDGET)}: {getattr(widget, 'name', widget.__class__.__name__)}"
        super().__init__(description=desc)
        self.widget = widget
        self.old_angle = float(old_angle)
        self.new_angle = float(new_angle)
        self.old_center = QPointF(old_center) if old_center is not None else None
        self.new_center = QPointF(new_center) if new_center is not None else None

    def _apply_rotation(self, angle: float, center: QPointF = None) -> bool:
        if center is not None and hasattr(self.widget, "model") and self.widget.model:
            self.widget.model.set_point(ATTR_ROTATE_POINT, center.x(), center.y())
            if hasattr(self.widget, "update_transform_origin"):
                self.widget.update_transform_origin()

        if hasattr(self.widget, "set_angle_rad"):
            self.widget.set_angle_rad(angle)
        else:
            import math
            self.widget.setRotation(math.degrees(angle))
            if hasattr(self.widget, "model") and self.widget.model:
                self.widget.model.put(ATTR_ANGLE, float(angle))

        if getattr(self.widget, "_rotate_modifier", None):
            self.widget._rotate_modifier.update_from_widget()

        # Undo/redo cua lenh xoay phai truyen bang chuoi neo: xoay vat 100px lam
        # `<w>.rightx` doi 50px, nen vat neo vao no lech nguyen 50px neu khong
        # cascade (RotateModifier da lam dieu nay luc xoay tuong tac, con o day
        # chua tung duoc nut - cung lop bug Phase 60).
        from gui.widget.widget import Widget
        Widget.cascade_formula_updates(self.widget)

        if self.widget.scene():
            self.widget.scene().update()
        return True

    def do_it(self) -> bool:
        return self._apply_rotation(self.new_angle, self.new_center)

    def undo_it(self) -> bool:
        return self._apply_rotation(self.old_angle, self.old_center)
