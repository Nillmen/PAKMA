"""
Lệnh thay đổi 2 điểm mút (from, to) của ArrowWidget, VectorWidget, SpringWidget, BarWidget.
Ánh xạ 1:1 từ ArrowWidgetCommand.java trong de.uniwuerzburg.physik.pakma.gui.command.
"""
from PyQt6.QtCore import QPointF
from gui.command.command import Command
from util.constants import CMD_CHANGE_ENDPOINTS, ATTR_FROM, ATTR_TO, ATTR_X, ATTR_Y
from util.i18n import tr


class ArrowWidgetCommand(Command):
    """
    Thay đổi tọa độ 2 điểm mút (from, to) của đối tượng dạng Arrow/Vector/Spring/Bar.
    Hỗ trợ hoàn tác (Undo) và làm lại (Redo) chuẩn xác 1:1 theo ArrowWidgetCommand.java.
    """
    def __init__(self, widget, old_from: QPointF, old_to: QPointF, new_from: QPointF, new_to: QPointF):
        desc = f"{tr('cmd.change_endpoints', CMD_CHANGE_ENDPOINTS)}: {getattr(widget, 'name', widget.__class__.__name__)}"
        super().__init__(description=desc)
        self.widget = widget
        self.old_from = QPointF(old_from)
        self.old_to = QPointF(old_to)
        self.new_from = QPointF(new_from)
        self.new_to = QPointF(new_to)

    def _apply_points(self, p_from: QPointF, p_to: QPointF) -> bool:
        if hasattr(self.widget, "set_endpoints"):
            self.widget.set_endpoints(p_from, p_to)
        else:
            self.widget.setPos(p_from)
            if hasattr(self.widget, "prepareGeometryChange"):
                self.widget.prepareGeometryChange()
            if hasattr(self.widget, "p_from"):
                self.widget.p_from = QPointF(0.0, 0.0)
            if hasattr(self.widget, "p_to"):
                self.widget.p_to = QPointF(p_to.x() - p_from.x(), p_to.y() - p_from.y())

        # Đồng bộ vào WidgetModel
        if hasattr(self.widget, "model") and self.widget.model:
            self.widget.model.set_point(ATTR_FROM, p_from.x(), p_from.y())
            self.widget.model.set_point(ATTR_TO, p_to.x(), p_to.y())
            self.widget.model.put(ATTR_X, p_from.x())
            self.widget.model.put(ATTR_Y, p_from.y())

        if hasattr(self.widget, "arrow_modifier") and self.widget.arrow_modifier:
            self.widget.arrow_modifier.update_positions(self.widget.p_from, self.widget.p_to)

        # Undo/redo cua lenh diem mut cung phai truyen bang chuoi neo: widget khoi
        # co `xterm = <v>.endx ...` se lech nguyen do lech cua diem mut neu khong
        # cascade (cung lop bug da sua cho move/resize o Phase 60).
        from gui.widget.widget import Widget
        Widget.cascade_formula_updates(self.widget)

        if self.widget.scene():
            self.widget.scene().update()
        return True

    def do_it(self) -> bool:
        return self._apply_points(self.new_from, self.new_to)

    def undo_it(self) -> bool:
        return self._apply_points(self.old_from, self.old_to)
