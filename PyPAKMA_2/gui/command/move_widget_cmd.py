"""
Lệnh di chuyển Widget trên Canvas (Ánh xạ từ MoveWidgetCommand.java).
"""
from PyQt6.QtCore import QPointF
from gui.command.command import Command
from util.constants import CMD_MOVE_WIDGET, ATTR_X, ATTR_Y
from util.i18n import tr


class MoveWidgetCommand(Command):
    """
    Di chuyển một hoặc nhiều Widget từ vị trí cũ sang vị trí mới.
    Hỗ trợ hoàn tác (Undo) đưa về vị trí cũ và làm lại (Redo).
    """
    def __init__(self, widget_or_moves, old_pos=None, new_pos=None):
        """
        widget_or_moves: có thể là:
          - widget (kết hợp với tham số old_pos, new_pos)
          - tuple (widget, old_pos, new_pos)
          - dict {widget: (old_pos, new_pos)}
        """
        if old_pos is not None and new_pos is not None:
            self.moves = {widget_or_moves: (QPointF(old_pos), QPointF(new_pos))}
            names = getattr(widget_or_moves, "name", widget_or_moves.__class__.__name__)
        elif isinstance(widget_or_moves, tuple) and len(widget_or_moves) == 3:
            w, old_p, new_p = widget_or_moves
            self.moves = {w: (QPointF(old_p), QPointF(new_p))}
            names = getattr(w, "name", w.__class__.__name__)
        elif isinstance(widget_or_moves, dict):
            self.moves = {w: (QPointF(op), QPointF(np)) for w, (op, np) in widget_or_moves.items()}
            names = ", ".join([getattr(w, "name", w.__class__.__name__) for w in list(self.moves.keys())[:3]])
        else:
            self.moves = {}
            names = "Items"

        desc = f"{tr('cmd.move_widget', CMD_MOVE_WIDGET)}: {names}"
        super().__init__(description=desc)

    def _apply_positions(self, is_undo: bool = False) -> bool:
        for widget, (old_pos, new_pos) in self.moves.items():
            target_pos = old_pos if is_undo else new_pos
            prev_pos = widget.pos()
            dx = target_pos.x() - prev_pos.x()
            dy = target_pos.y() - prev_pos.y()
            widget.setPos(target_pos)

            # Dong bo vao Model theo DUNG quy uoc toa do cua tung loai widget
            # (giong het Widget.itemChange): widget khoi (Rect/Oval/...) luu
            # goc tren-trai KHONG XOAY (x = pos + rect.topLeft() = pos - w/2);
            # widget 2 diem muc (Arrow/Vector/Spring/Bar) luu diem FROM (= pos).
            # TRUOC day ep `x = int(round(pos))` (TAM + lam tron) -> khi mo
            # Properties, OrtSheet cong them w/2,h/2 vao gia tri dang luu thanh
            # ra TAM moi -> vat THE NHAY cheo xuong ben phai (va bi "lam tron").
            if hasattr(widget, "model") and widget.model:
                if hasattr(widget, "p_from") and hasattr(widget, "p_to"):
                    mx, my = target_pos.x(), target_pos.y()
                elif hasattr(widget, "model_xy_from_pos"):
                    mx, my = widget.model_xy_from_pos(target_pos)
                else:
                    r_tl = widget.rect().topLeft()
                    mx, my = target_pos.x() + r_tl.x(), target_pos.y() + r_tl.y()
                widget.model.put(ATTR_X, mx)
                widget.model.put(ATTR_Y, my)
                widget.model.put("Pos", (target_pos.x(), target_pos.y()))

            # Cập nhật đường nối liên quan
            if hasattr(widget, "connected_arrows"):
                for arrow in widget.connected_arrows:
                    if hasattr(arrow, "update_position"):
                        arrow.update_position()
                    elif hasattr(arrow, "update_path"):
                        arrow.update_path()

            # Cập nhật RotateModifier nếu đang bật
            if getattr(widget, "_rotate_modifier", None):
                widget._rotate_modifier.update_from_widget()

        # Cac mui ten, loi xo, vector dang neo cong thuc va widget khoi PHU
        # THUOC o moi tang cua chuoi neo cung phai bam theo (undo/redo di chuyen
        # cung duong dan nhu luc keo tuong tac).
        if self.moves:
            from gui.widget.widget import Widget
            Widget.cascade_formula_updates(*list(self.moves.keys()))

        if self.moves:
            sample_w = next(iter(self.moves.keys()))
            if sample_w.scene():
                sample_w.scene().update()
        return True

    def do_it(self) -> bool:
        return self._apply_positions(is_undo=False)

    def undo_it(self) -> bool:
        return self._apply_positions(is_undo=True)
