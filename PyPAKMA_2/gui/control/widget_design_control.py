"""
Ánh xạ từ WidgetDesignControl.java trong de.uniwuerzburg.physik.pakma.gui.control.
Chiến lược điều khiển tương tác di chuyển, chọn và mở hộp thoại thuộc tính cho Widget trên Canvas.
"""
from typing import Dict
from PyQt6.QtWidgets import QGraphicsSceneMouseEvent
from PyQt6.QtCore import Qt, QPointF
from gui.control.control_strategy import ControlStrategy
from gui.command.move_widget_cmd import MoveWidgetCommand
from gui.widget.widget import Widget
from gui.widget.arrow_widget import ArrowWidget


class WidgetDesignControl(ControlStrategy):
    """
    Bộ điều khiển tương tác thiết kế Widget (Ánh xạ từ WidgetDesignControl.java).
    Theo dõi thao tác kéo chuột di chuyển (Drag Move) của một hoặc nhiều Widget,
    khi nhả chuột tự động đẩy MoveWidgetCommand vào CommandProcessor để hoàn tác Undo/Redo.
    """
    def __init__(self, panel=None):
        super().__init__(panel)
        self.origin: QPointF = None
        self.start_positions: Dict[Widget, QPointF] = {}
        self.is_dragging = False

    def mouse_press(self, event: QGraphicsSceneMouseEvent) -> bool:
        if event.button() != Qt.MouseButton.LeftButton:
            return False

        scene_pos = event.scenePos()
        found_widgets = self._get_widgets_at(scene_pos)
        if not found_widgets:
            return False

        modifiers = event.modifiers()
        multi_select = bool(modifiers & (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier))
        is_alt = bool(modifiers & Qt.KeyboardModifier.AltModifier)

        if is_alt and len(found_widgets) > 1:
            # Nhấn giữ Alt + Click để duyệt xoay vòng (cycle) qua các widget chồng lên nhau
            selected_idx = -1
            for idx, w in enumerate(found_widgets):
                if w.isSelected():
                    selected_idx = idx
                    break
            next_idx = (selected_idx + 1) % len(found_widgets)
            clicked_widget = found_widgets[next_idx]
            if self.panel:
                self.panel.clearSelection()
            clicked_widget.setSelected(True)
        else:
            clicked_widget = self._find_widget_at(scene_pos)
            if clicked_widget is None:
                return False

            # Nếu đối tượng chưa được chọn và không nhấn giữ Ctrl/Shift -> Chọn riêng nó
            if not clicked_widget.isSelected() and not multi_select:
                if self.panel:
                    self.panel.clearSelection()
                clicked_widget.setSelected(True)
            # Khi multi_select=True, Qt QGraphicsItem sẽ tự động đảo trạng thái vùng chọn chuẩn xác trên mouseReleaseEvent

        # Ghi nhận tọa độ ban đầu của toàn bộ các Widget đang được chọn
        self.origin = scene_pos
        self.start_positions = {}
        if self.panel:
            for item in self.panel.selectedItems():
                if isinstance(item, Widget):
                    self.start_positions[item] = item.scenePos()

        # Chot baseline tinh do lech tuy doi cho ArrowWidget co dau goc (from)
        # bi neo elastic, de itemChange khong cong don delta gay bung no hinh hoc
        for item_widget in self.start_positions:
            if isinstance(item_widget, ArrowWidget):
                item_widget._pin_from_drag_baseline = (
                    QPointF(item_widget.pos()), QPointF(item_widget.p_to))

        self.is_dragging = True
        return False  # Để Qt tiếp tục xử lý kéo thả mặc định của QGraphicsItem

    def mouse_move(self, event: QGraphicsSceneMouseEvent) -> bool:
        if not self.is_dragging:
            return False

        # Khi đang kéo rê chuột, đồng bộ vị trí các mũi tên liên kết và bộ điều khiển xoay theo thời gian thực
        if self.panel:
            for item in self.panel.selectedItems():
                if isinstance(item, Widget):
                    for arrow in getattr(item, "connected_arrows", []):
                        if hasattr(arrow, "update_position"):
                            arrow.update_position()
                        elif hasattr(arrow, "update_path"):
                            arrow.update_path()
                    if getattr(item, "_rotate_modifier", None):
                        item._rotate_modifier.update_from_widget()
                    ArrowWidget.sync_attached_endpoints(item)
        return False

    def mouse_release(self, event: QGraphicsSceneMouseEvent) -> bool:
        if not self.is_dragging:
            return False

        self.is_dragging = False
        if not self.start_positions:
            return False

        # Phát hiện những Widget thực sự bị dịch chuyển vị trí
        moves = {}
        for widget, old_pos in self.start_positions.items():
            new_pos = widget.scenePos()
            dx = new_pos.x() - old_pos.x()
            dy = new_pos.y() - old_pos.y()
            if abs(dx) >= 1.0 or abs(dy) >= 1.0:
                moves[widget] = (old_pos, new_pos)

        # Nếu có di chuyển -> đẩy MoveWidgetCommand vào CommandProcessor
        if moves:
            processor = self.get_command_processor()
            cmd = MoveWidgetCommand(moves)
            if processor:
                # Trả widget về old_pos tạm thời để do_it() của Command áp dụng đồng bộ lên model
                for widget, (old_pos, _) in moves.items():
                    widget.setPos(old_pos)
                processor.execute(cmd)
            else:
                cmd.execute(None)

        # Xoa baseline keo than cua cac ArrowWidget da keo (can lam TRUOC khi
        # clear start_positions de con duyet duoc danh sach widget lien quan)
        for widget in list(self.start_positions.keys()):
            if isinstance(widget, ArrowWidget):
                widget._pin_from_drag_baseline = None

        self.start_positions.clear()
        self.origin = None
        return False

    def mouse_double_click(self, event: QGraphicsSceneMouseEvent) -> bool:
        """Nhấp đúp chuột để mở hộp thoại thuộc tính hoặc bộ soạn thảo trực tiếp."""
        if event.button() != Qt.MouseButton.LeftButton:
            return False

        scene_pos = event.scenePos()
        clicked_widget = self._find_widget_at(scene_pos)
        if not clicked_widget:
            return False

        # 1. Nếu là EditWidget: kích hoạt inline editor
        if hasattr(clicked_widget, "show_inline_editor"):
            clicked_widget.show_inline_editor()
            return True

        # 2. Ưu tiên mở qua open_properties_dialog() (xử lý toàn diện PMWidget DIALOG_CLASS & Animation create_property_dialog)
        if hasattr(clicked_widget, "open_properties_dialog"):
            clicked_widget.open_properties_dialog()
            return True

        # 3. Fallback mở hộp thoại thuộc tính PropertyDialog
        parent_view = None
        if self.panel and self.panel.views():
            parent_view = self.panel.views()[0]

        if hasattr(clicked_widget, "create_property_dialog"):
            dlg = clicked_widget.create_property_dialog(parent=parent_view)
            if dlg:
                if dlg.exec():
                    clicked_widget.update_from_model()
                    if hasattr(clicked_widget, "model") and hasattr(clicked_widget.model, "name") and clicked_widget.model.name:
                        clicked_widget.name = clicked_widget.model.name
                    if self.panel:
                        self.panel.update()
                return True
        elif hasattr(clicked_widget, "show_property_dialog"):
            clicked_widget.show_property_dialog(parent_view)
            return True

        return False

    def _get_widgets_at(self, scene_pos: QPointF):
        """Lấy danh sách toàn bộ Widget chứa tọa độ scene_pos theo thứ tự Z-order từ trên xuống."""
        if not self.panel:
            return []
        found_widgets = []
        for item in self.panel.items(scene_pos):
            if hasattr(self.panel, "marquee_box") and item == getattr(self.panel, "marquee_box", None):
                continue
            curr = item
            while curr and not isinstance(curr, Widget):
                curr = curr.parentItem()
            if isinstance(curr, Widget) and curr not in found_widgets:
                found_widgets.append(curr)
        return found_widgets

    def _find_widget_at(self, scene_pos: QPointF) -> Widget:
        found_widgets = self._get_widgets_at(scene_pos)
        if not found_widgets:
            return None

        # Nếu có widget nào dưới chuột đang được chọn, ưu tiên tuyệt đối đối tượng đó.
        # Ngăn chặn trường hợp đối tượng B nằm đè lên A nhưng không chọn cướp click/double-click của A.
        for w in found_widgets:
            if w.isSelected():
                return w

        return found_widgets[0]
