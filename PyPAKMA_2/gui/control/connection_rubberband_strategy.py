"""
Ánh xạ từ ConnectionRubberbandStrategy.java.
Chiến lược kiểm soát chuột khi kéo thả dây chun đàn hồi để tạo liên kết nối dây giữa 2 Widget.
"""
from PyQt6.QtWidgets import QGraphicsSceneMouseEvent, QToolTip
from PyQt6.QtGui import QCursor
from gui.control.control_strategy import ControlStrategy
from gui.widget.connection import ConnectionRubberBandWidget, ConnectionWidget
from gui.command.connection_cmd import CreateConnectionCommand
from gui.widget.widget import Widget
from pme.pm_connection_table import would_create_algebraic_cycle, extract_formula_identifiers
from util.constants import ATTR_FORMULA
from util.i18n import tr


class ConnectionRubberbandStrategy(ControlStrategy):
    """
    Chiến lược nối dây tương tác (Ánh xạ từ ConnectionRubberbandStrategy.java).
    Quản lý vòng đời dây chun kéo thả, chặn sớm chu trình đại số (GAP-01) và
    tự động tạo ConnectionWidget qua CreateConnectionCommand khi nhả chuột trúng đích hợp lệ.
    """
    def __init__(self, panel, source_widget):
        super().__init__(panel)
        self.source_widget = source_widget
        self.rubberband = ConnectionRubberBandWidget(source_widget)
        if self.panel:
            self.panel.addItem(self.rubberband)

    def _collect_panel_graph(self):
        """Thu thap danh sach canh (day noi U bien trong formula) va loai nut tren panel."""
        edges: list[tuple[str, str]] = []
        node_types: dict[str, str] = {}
        name_map: dict[str, str] = {}
        if not self.panel:
            return edges, node_types

        widgets = []
        for it in self.panel.items():
            if isinstance(it, ConnectionWidget):
                src = getattr(it, "source_widget", None) or getattr(it, "from_widget", None)
                dst = getattr(it, "target_widget", None) or getattr(it, "to_widget", None)
                s_name = getattr(src, "name", "") if src is not None else ""
                d_name = getattr(dst, "name", "") if dst is not None else ""
                if s_name and d_name:
                    edges.append((s_name, d_name))
            elif isinstance(it, Widget) and getattr(it, "name", ""):
                wtype = (
                    getattr(getattr(it, "model", None), "widget_type", "")
                    or it.__class__.__name__
                )
                node_types[it.name] = wtype
                name_map[it.name] = it.name
                disp = getattr(getattr(it, "model", None), "display_name", "")
                if disp:
                    name_map[disp] = it.name
                widgets.append(it)

        # Hop nhat bien tham chieu trong formula (GAP-02)
        for w in widgets:
            wm = getattr(w, "model", None)
            if wm is None:
                continue
            formula = wm.get(ATTR_FORMULA, "") or getattr(w, "formula", "") or getattr(wm, "expression", "") or ""
            for ident in extract_formula_identifiers(str(formula)):
                src_n = name_map.get(ident)
                if src_n:
                    edges.append((src_n, w.name))
        return edges, node_types

    def _check_cycle_error(self, target) -> str:
        """Tra ve chuoi ly do neu noi source -> target tao vong dai so cam, nguoc lai ''."""
        if not target or target == self.source_widget or not isinstance(target, Widget):
            return ""
        src_name = getattr(self.source_widget, "name", "")
        dst_name = getattr(target, "name", "")
        if not src_name or not dst_name:
            return ""
        edges, node_types = self._collect_panel_graph()
        if would_create_algebraic_cycle(edges, node_types, src_name, dst_name):
            return tr(
                "model.cycle_blocked",
                "Circular algebraic dependency detected ({src} -> {dst}). Use a Cumulate node to break the loop."
            ).format(src=src_name, dst=dst_name)
        return ""

    def mouse_move(self, event: QGraphicsSceneMouseEvent) -> bool:
        if not self.rubberband:
            return False

        scene_pos = event.scenePos()
        target = self._find_target_at(scene_pos)
        err = self._check_cycle_error(target)
        self.rubberband.set_target_pos(scene_pos, target, is_invalid=bool(err))
        if err:
            QToolTip.showText(QCursor.pos(), err)
        else:
            QToolTip.hideText()
        return True

    def mouse_release(self, event: QGraphicsSceneMouseEvent) -> bool:
        if not self.rubberband:
            return False

        scene_pos = event.scenePos()
        target = self._find_target_at(scene_pos)
        err = self._check_cycle_error(target)

        # Nếu thả trúng widget đích hợp lệ, khác nguồn và KHÔNG tạo chu trình đại số cấm
        if target and target != self.source_widget and isinstance(target, Widget) and not err:
            processor = self.get_command_processor()
            cmd = CreateConnectionCommand(self.panel, self.source_widget, target)
            if processor:
                processor.execute(cmd)
            else:
                cmd.execute(None)
        elif err:
            QToolTip.showText(QCursor.pos(), err)

        self.cleanup()
        return True

    def _find_target_at(self, scene_pos):
        if not self.panel:
            return None
        for item in self.panel.items(scene_pos):
            if item == self.rubberband:
                continue
            curr = item
            while curr and not isinstance(curr, Widget):
                curr = curr.parentItem()
            if isinstance(curr, Widget) and curr != self.source_widget:
                return curr
        return None

    def cleanup(self):
        """Xóa dây chun tạm thời khỏi Scene."""
        if self.rubberband:
            self.rubberband.remove_self()
            self.rubberband = None
