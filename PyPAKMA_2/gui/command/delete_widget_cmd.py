"""
Lệnh xóa Widget trên Canvas có bảo toàn và phục hồi liên kết nối (Ánh xạ từ DeleteWidgetCommand.java).
"""
from gui.command.command import Command
from util.constants import CMD_DELETE_WIDGET
from util.i18n import tr
from gui.widget.widget import Widget
from gui.widget.connection import ConnectionWidget, PylonWidget


class DeleteWidgetCommand(Command):
    """
    Xóa một hoặc nhiều Widget khỏi Canvas.
    Tự động ghi nhớ và khôi phục toàn vẹn các mũi tên liên kết (ConnectionWidget)
    và chốt gập Pylon khi Undo.
    """
    def __init__(self, panel, items):
        if not isinstance(items, (list, tuple, set)):
            items = [items]
        self.panel = panel
        self.items = list(items)

        names = [getattr(w, 'name', w.__class__.__name__) for w in self.items if isinstance(w, Widget)]
        desc_target = ", ".join(names[:3])
        if len(names) > 3:
            desc_target += f" (+{len(names)-3})"
        desc = f"{tr('cmd.delete_widget', CMD_DELETE_WIDGET)}: {desc_target or 'Items'}"
        super().__init__(description=desc)

        # Lưu lại danh sách các mũi tên liên quan bị ảnh hưởng
        self.associated_arrows: list[ConnectionWidget] = []
        self._record_associated_arrows()
        # Snapshot model của các widget có liên kết điểm P1/P2 bị gỡ khi xóa vật đích (phục vụ Undo)
        self._detached_point_snapshots: list = []

    def _record_associated_arrows(self):
        seen_arrows = set()
        for item in self.items:
            if isinstance(item, ConnectionWidget):
                seen_arrows.add(item)
            elif isinstance(item, Widget):
                for arrow in getattr(item, "connected_arrows", []):
                    seen_arrows.add(arrow)
        self.associated_arrows = list(seen_arrows)

    def _rollback_partial_delete(self, removed_widgets, removed_arrows):
        """Khoi phuc nguyen trang cac widget & mui ten da go neu nguoi dung bam Cancel giua chung."""
        for item in removed_widgets:
            if item.scene() is not self.panel:
                self.panel.addItem(item)
            if hasattr(self.panel, "widget_added"):
                self.panel.widget_added.emit(item)
        for arrow in removed_arrows:
            if arrow.scene() is not self.panel:
                self.panel.addItem(arrow)
            if arrow.source and hasattr(arrow.source, "connected_arrows"):
                if arrow not in arrow.source.connected_arrows:
                    arrow.source.connected_arrows.append(arrow)
            dest = getattr(arrow, "dest", getattr(arrow, "target", None))
            if dest and hasattr(dest, "connected_arrows"):
                if arrow not in dest.connected_arrows:
                    dest.connected_arrows.append(arrow)
            if hasattr(arrow, "update_position"):
                arrow.update_position()
            elif hasattr(arrow, "update_path"):
                arrow.update_path()
        self.panel.update()

    def do_it(self) -> bool:
        from gui.widget.rotate_modifier import RotateModifier

        total_ops = len(self.items) + len(self.associated_arrows)
        progress = None
        if total_ops >= 40:
            from util.task_progress import TaskProgress
            parent_win = None
            views = self.panel.views() if hasattr(self.panel, "views") else []
            if views:
                parent_win = views[0].window()
            progress = TaskProgress(
                parent=parent_win,
                label=tr("ui.deleting_selected", "Deleting objects..."),
                total=total_ops,
                threshold=80,
                cancel_text=tr("common.cancel", "Cancel"),
                title=tr("ui.delete_title", "Delete"),
            )

        removed_arrows = []
        removed_widgets = []
        try:
            # 1. Xử lý RotateModifier
            for item in self.items:
                if isinstance(item, RotateModifier):
                    if item.widget:
                        item.widget.exit_rotate_mode()
                    elif item.scene() is self.panel:
                        self.panel.removeItem(item)

            # 2. Xóa các mũi tên liên quan trước
            for arrow in self.associated_arrows:
                if progress is not None and progress.tick():
                    self._rollback_partial_delete(removed_widgets, removed_arrows)
                    return False
                if arrow.scene() is self.panel:
                    arrow.remove_self()
                    removed_arrows.append(arrow)

            # 3. Xóa các Pylon riêng lẻ nếu có
            for item in self.items:
                if isinstance(item, PylonWidget) and item.connection:
                    item.connection.remove_pylon(item)

            # 4. Gỡ các Widget khỏi Canvas
            deleted_names = set()
            deleting_set = set(self.items)
            for item in self.items:
                if progress is not None and progress.tick():
                    self._rollback_partial_delete(removed_widgets, removed_arrows)
                    return False
                if isinstance(item, Widget):
                    for nm in (getattr(item, "name", ""), getattr(getattr(item, "model", None), "name", "")):
                        s = (nm or "").strip().lower()
                        if s:
                            deleted_names.add(s)
                    if hasattr(item, "exit_rotate_mode"):
                        item.exit_rotate_mode()
                    if item.scene() is self.panel:
                        self.panel.removeItem(item)
                        removed_widgets.append(item)
                    if hasattr(self.panel, "widget_removed"):
                        self.panel.widget_removed.emit(item)

            # 5. Tự động gỡ liên kết điểm P1/P2/... và khóa coordsys/coordsysidx của các vật
            #    còn lại đang trỏ vào vật vừa xóa (lưu snapshot để Ctrl+Z khôi phục nguyên vẹn).
            self._detached_point_snapshots = []
            if deleted_names:
                from util.constants import ATTR_COORDSYS, ATTR_COORDSYS_IDX
                from util.point_binding import (
                    detach_point_bindings_for_targets,
                    point_binding_targets,
                )
                for other in list(self.panel.items()):
                    if other in deleting_set or not isinstance(other, Widget):
                        continue
                    if getattr(other, "_is_handle", False) or getattr(other, "_is_modifier", False):
                        continue
                    mdl = getattr(other, "model", None)
                    if mdl is None:
                        continue
                    pts = getattr(other, "point_names", ("P1", "P2"))
                    has_pb_ref = bool(
                        getattr(other, "supports_point_binding", False)
                        and (point_binding_targets(mdl, pts) & deleted_names)
                    )
                    cs_val = str(mdl.get(ATTR_COORDSYS) or mdl.get("coordSys") or "").strip().lower()
                    has_cs_ref = bool(cs_val and cs_val in deleted_names)
                    if not has_pb_ref and not has_cs_ref:
                        continue
                    old_data = dict(mdl.data)
                    old_props = (
                        dict(mdl.properties)
                        if isinstance(getattr(mdl, "properties", None), dict)
                        else None
                    )
                    changed_any = False
                    if has_pb_ref and detach_point_bindings_for_targets(
                        mdl, pts, deleted_names, geometry=other.point_adapter()
                    ):
                        changed_any = True
                    if has_cs_ref:
                        mdl.remove(ATTR_COORDSYS)
                        mdl.remove("coordSys")
                        mdl.remove(ATTR_COORDSYS_IDX)
                        changed_any = True
                    if changed_any:
                        self._detached_point_snapshots.append((other, old_data, old_props))

            self.panel.clearSelection()
            self.panel.update()
            return True
        finally:
            if progress is not None:
                progress.finish()

    def undo_it(self) -> bool:
        # 1. Khôi phục lại các Widget vào Scene
        restored_widgets = []
        for item in self.items:
            if isinstance(item, Widget):
                if item not in self.panel.items():
                    self.panel.addItem(item)
                if hasattr(self.panel, "widget_added"):
                    self.panel.widget_added.emit(item)
                restored_widgets.append(item)

        # 1b. Khôi phục nguyên vẹn các liên kết điểm P1/P2 đã tự gỡ ở bước xóa
        for other, old_data, old_props in getattr(self, "_detached_point_snapshots", []):
            mdl = getattr(other, "model", None)
            if mdl is None:
                continue
            mdl.data.clear()
            mdl.data.update(old_data)
            if old_props is not None and isinstance(getattr(mdl, "properties", None), dict):
                mdl.properties.clear()
                mdl.properties.update(old_props)
        if restored_widgets:
            Widget.cascade_formula_updates(*restored_widgets)

        # 2. Khôi phục lại các mũi tên liên kết
        for arrow in self.associated_arrows:
            if arrow not in self.panel.items():
                self.panel.addItem(arrow)
            # Đảm bảo mũi tên được gắn vào danh sách connected_arrows của source và target
            if arrow.source and hasattr(arrow.source, "connected_arrows"):
                if arrow not in arrow.source.connected_arrows:
                    arrow.source.connected_arrows.append(arrow)
            dest = getattr(arrow, "dest", getattr(arrow, "target", None))
            if dest and hasattr(dest, "connected_arrows"):
                if arrow not in dest.connected_arrows:
                    dest.connected_arrows.append(arrow)
            if hasattr(arrow, "update_position"):
                arrow.update_position()
            elif hasattr(arrow, "update_path"):
                arrow.update_path()

        # Chọn lại các đối tượng vừa được khôi phục
        self.panel.clearSelection()
        for item in self.items:
            if hasattr(item, "setSelected"):
                item.setSelected(True)

        self.panel.update()
        return True
