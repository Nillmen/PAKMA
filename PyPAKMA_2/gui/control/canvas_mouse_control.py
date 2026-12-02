"""
Ánh xạ từ CanvasMouseControl.java trong de.uniwuerzburg.physik.pakma.gui.control.
Bộ điều phối trạng thái chuột trung tâm (State Machine) quản lý toàn bộ tương tác trên Canvas:
  - Chọn đơn, chọn đa đối tượng, hộp chọn vùng Marquee Selection Box nét đứt.
  - Tạo mới Widget qua CreateWidgetCommand.
  - Kéo di chuyển Widget đồng bộ MoveWidgetCommand.
  - Nối dây qua ConnectionRubberbandStrategy & CreateConnectionCommand.
  - Thao tác chốt gập qua PylonWidgetControl.
  - Xóa đối tượng qua DeleteWidgetCommand khi bấm Delete.
"""
from typing import Optional
from PyQt6.QtWidgets import QGraphicsSceneMouseEvent
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QKeyEvent

from gui.control.control_strategy import ControlStrategy
from gui.control.selection_box import MarqueeSelectionBox
from gui.control.widget_design_control import WidgetDesignControl
from gui.control.pylon_widget_control import PylonWidgetControl
from gui.control.connection_rubberband_strategy import ConnectionRubberbandStrategy

from gui.command.delete_widget_cmd import DeleteWidgetCommand
from gui.widget.widget import Widget
from gui.widget.pylon_widget import PylonWidget
from gui.widget.connection_widget import ConnectionWidget
from util.constants import Icons


class CanvasMouseControl(ControlStrategy):
    """
    Bộ điều phối tương tác chuột và bàn phím trung tâm của Canvas (CanvasMouseControl.java).
    """
    STATE_IDLE = "idle"
    STATE_MARQUEE = "marquee"
    STATE_RUBBERBAND = "rubberband"
    STATE_POLYGON_DRAWING = "polygon_drawing"

    def __init__(self, panel=None):
        super().__init__(panel)
        self.state = self.STATE_IDLE
        self.widget_design_control = WidgetDesignControl(panel)
        self.pylon_control = PylonWidgetControl(panel)
        self.rubberband_strategy: Optional[ConnectionRubberbandStrategy] = None
        self.polygon_strategy = None
        self.marquee_box = MarqueeSelectionBox()
        self.marquee_origin: Optional[QPointF] = None

    def set_panel(self, panel):
        self.panel = panel
        self.widget_design_control.panel = panel
        self.pylon_control.panel = panel

    def mouse_press(self, event: QGraphicsSceneMouseEvent) -> bool:
        if not self.panel:
            return False

        # Nếu không ở chế độ thiết kế (Presentation / Simulation Running), để các Widget tự nhận tương tác chuột
        if not getattr(self.panel, "is_design_mode", True):
            return False

        scene_pos = event.scenePos()
        current_tool = getattr(self.panel, "current_tool", Icons.POINTER)

        # Đang trong trạng thái vẽ đa giác điểm nối tiếp
        if self.state == self.STATE_POLYGON_DRAWING and self.polygon_strategy:
            res = self.polygon_strategy.mouse_press(event)
            event.accept()
            return res

        # Xử lý chuột phải: Hủy công cụ vẽ / hủy nối dây về POINTER
        if event.button() == Qt.MouseButton.RightButton:
            if current_tool != Icons.POINTER or self.rubberband_strategy is not None or self.polygon_strategy is not None:
                self.cancel_active_tool()
                event.accept()
                return True
            return False

        if event.button() != Qt.MouseButton.LeftButton:
            return False

        # Khởi động vẽ Polygon tương tác nếu đang chọn công cụ Polygon (Ánh xạ EditPolygonControl.java)
        if current_tool == Icons.SHAPE_POLYGON:
            from gui.control.polygon_drawing_strategy import PolygonDrawingStrategy
            self.polygon_strategy = PolygonDrawingStrategy(self.panel, scene_pos)
            self.state = self.STATE_POLYGON_DRAWING
            event.accept()
            return True

        # 1. Chế độ tạo Widget (Node Tab Model hoặc Shape/Gauge Tab Animation)
        #    Tạo qua WidgetPanel.create_widget_at: CÙNG một đường tạo dùng chung
        #    với menu chuột phải "Add Component > <nhóm> > Component".
        from gui.widget.widget_panel import PM_WIDGET_MAP, ANIMATION_WIDGET_MAP

        if current_tool in PM_WIDGET_MAP or current_tool in ANIMATION_WIDGET_MAP:
            self.panel.create_widget_at(current_tool, scene_pos)

            # Giữ nguyên công cụ hiện tại để cho phép người dùng tạo liên tiếp nhiều đối tượng cùng loại (như Constant, Function,...).
            # Chỉ thoát chế độ tạo đối tượng khi người dùng chọn Pointer (mũi tên trên cùng),
            # nhấp chuột phải trên Canvas, hoặc bấm phím Escape.
            event.accept()
            return True

        # 2. Chế độ nối dây Effect Arrow bằng dây chun đàn hồi
        if current_tool == Icons.PM_EFFECT_ARROW:
            clicked_widget = self._find_widget_at(scene_pos)
            if clicked_widget:
                self.rubberband_strategy = ConnectionRubberbandStrategy(self.panel, clicked_widget)
                self.state = self.STATE_RUBBERBAND
                event.accept()
                return True
            else:
                # Nhấp ra khoảng trống Canvas: Không hủy công cụ nối dây, bỏ chọn các item
                # Người dùng có thể nhấn phím Escape, nhấp chuột phải hoặc chọn Pointer để thoát
                self.panel.clearSelection()
                event.accept()
                return True

        # 3. Chế độ POINTER (Mặc định): Phân tích đối tượng dưới con trỏ chuột
        name_tag = self._find_name_tag_at(scene_pos)
        if name_tag:
            # Ưu tiên kéo thả trực tiếp hộp nhãn tên (Show element names), không kích hoạt marquee hay kéo vật.
            self.widget_design_control.cancel_drag()
            return False

        rotate_mod = self._find_rotate_modifier_at(scene_pos)
        if rotate_mod:
            # Ưu tiên cao nhất cho bộ điều khiển xoay: Giữ nguyên chọn widget và giao quyền cho RotateModifier
            if rotate_mod.widget:
                rotate_mod.widget.setSelected(True)
            self.widget_design_control.cancel_drag()
            return False

        arrow_handle = self._find_arrow_handle_at(scene_pos)
        if arrow_handle:
            # Giao quyền điều khiển 2 điểm mút cho ArrowHandle, ngăn WidgetDesignControl kéo thân
            if hasattr(arrow_handle, "widget") and arrow_handle.widget:
                arrow_handle.widget.setSelected(True)
            self.widget_design_control.cancel_drag()
            return False

        resize_handle = self._find_resize_handle_at(scene_pos)
        if resize_handle:
            # Nham vao diem neo co gian ResizeHandle -> giao quyen cho no xu ly
            # keo resize (mousePressEvent cua chinh no goi start_resizing). NGAN
            # WidgetDesignControl ghi start_positions va theo doi keo THAN, vi
            # resize doi pos (giu canh doi lap co dinh) se danh danh la DI CHUYEN
            # va bam nham hop thoai "Formula will be removed" cua vi tri
            # (xterm/yterm) - resize khong he cham vao location.
            self.widget_design_control.cancel_drag()
            return False

        pylon = self._find_pylon_at(scene_pos)
        if pylon:
            return self.pylon_control.mouse_press(event)

        widget = self._find_widget_at(scene_pos)
        if widget:
            return self.widget_design_control.mouse_press(event)

        # 4. Nhấp vào vùng trống Canvas -> Hộp chọn vùng chữ nhật (Marquee Selection Box)
        #    Chỉ kích hoạt Marquee khi giữ Shift hoặc Ctrl (khớp quy ước WidgetView:
        #    nhấp/kéo vùng trống không giữ phím là bỏ chọn/Pan, tránh lỗi tự bật
        #    chọn nhiều khi nhấp sát mép nhãn tên hoặc tay nắm).
        modifiers = event.modifiers()
        multi_select = bool(modifiers & (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier))
        if not multi_select:
            self.panel.clearSelection()
            event.accept()
            return True

        self.state = self.STATE_MARQUEE
        self.marquee_origin = scene_pos
        self.marquee_box.update_bounds(scene_pos, scene_pos)
        if self.marquee_box not in self.panel.items():
            self.panel.addItem(self.marquee_box)

        event.accept()
        return True

    def mouse_move(self, event: QGraphicsSceneMouseEvent) -> bool:
        # Kéo hộp chọn vùng chữ nhật Marquee Selection
        if self.state == self.STATE_MARQUEE:
            if self.marquee_origin:
                scene_pos = event.scenePos()
                self.marquee_box.update_bounds(self.marquee_origin, scene_pos)
                intersected_widgets = self.marquee_box.select_items_in_scene(self.panel)

                # Cập nhật trạng thái được chọn cho các Widget trong Scene
                for item in self.panel.items():
                    if isinstance(item, Widget):
                        item.setSelected(item in intersected_widgets)
            event.accept()
            return True

        # Kéo dây chun đàn hồi
        if self.state == self.STATE_RUBBERBAND and self.rubberband_strategy:
            res = self.rubberband_strategy.mouse_move(event)
            event.accept()
            return res

        # Vẽ đa giác điểm nối tiếp tương tác
        if self.state == self.STATE_POLYGON_DRAWING and self.polygon_strategy:
            res = self.polygon_strategy.mouse_move(event)
            event.accept()
            return res

        # Kéo chốt Pylon
        if self.pylon_control.is_dragging:
            return self.pylon_control.mouse_move(event)

        # Kéo di chuyển Widget
        if self.widget_design_control.is_dragging:
            return self.widget_design_control.mouse_move(event)

        return False

    def after_mouse_press(self, event: QGraphicsSceneMouseEvent):
        if self.widget_design_control.is_dragging:
            self.widget_design_control.after_mouse_press(event)

    def after_mouse_move(self, event: QGraphicsSceneMouseEvent):
        if self.widget_design_control.is_dragging:
            self.widget_design_control.after_mouse_move(event)

    def mouse_release(self, event: QGraphicsSceneMouseEvent) -> bool:
        # Kết thúc kéo hộp chọn vùng chữ nhật Marquee
        if self.state == self.STATE_MARQUEE:
            self.state = self.STATE_IDLE
            if self.marquee_box in self.panel.items():
                self.panel.removeItem(self.marquee_box)
            self.marquee_origin = None
            event.accept()
            return True

        # Hoàn tất nối dây chun
        if self.state == self.STATE_RUBBERBAND and self.rubberband_strategy:
            res = self.rubberband_strategy.mouse_release(event)
            self.rubberband_strategy = None
            self.state = self.STATE_IDLE
            # Giữ nguyên công cụ nối dây PM_EFFECT_ARROW để người dùng tiếp tục kéo dây nối các đối tượng khác.
            # Chỉ thoát chế độ nối dây khi người dùng chủ động chọn công cụ khác, nhấn Escape hoặc nhấp chuột phải.
            event.accept()
            return res

        # Nhả chuột khi đang vẽ đa giác
        if self.state == self.STATE_POLYGON_DRAWING and self.polygon_strategy:
            res = self.polygon_strategy.mouse_release(event)
            event.accept()
            return res

        # Kết thúc kéo chốt Pylon
        if self.pylon_control.is_dragging:
            return self.pylon_control.mouse_release(event)

        # Kết thúc kéo di chuyển Widget
        if self.widget_design_control.is_dragging:
            return self.widget_design_control.mouse_release(event)

        return False

    def mouse_double_click(self, event: QGraphicsSceneMouseEvent) -> bool:
        if not getattr(self.panel, "is_design_mode", True):
            return False
        # Đang vẽ đa giác -> bấm đúp chuột để chốt và kết thúc đa giác
        if self.state == self.STATE_POLYGON_DRAWING and self.polygon_strategy:
            res = self.polygon_strategy.mouse_double_click(event)
            event.accept()
            return res
        # Nhấp đúp lên nhãn tên -> để ElementNameTagItem tự đưa nhãn về vị trí mặc định
        if self._find_name_tag_at(event.scenePos()):
            return False
        # Chuyển tiếp cho widget_design_control để mở hộp thoại hoặc bộ soạn thảo
        return self.widget_design_control.mouse_double_click(event)

    def key_press(self, event: QKeyEvent) -> bool:
        if not self.panel or not getattr(self.panel, "is_design_mode", True):
            return False

        # Đang vẽ đa giác: xử lý phím Enter (chốt), Esc (hủy), Backspace (xóa đỉnh)
        if self.state == self.STATE_POLYGON_DRAWING and self.polygon_strategy:
            if self.polygon_strategy.key_press(event):
                event.accept()
                return True

        # Phím Delete / Backspace: Xóa các đối tượng đang chọn qua DeleteWidgetCommand
        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            selected = list(self.panel.selectedItems())
            if selected:
                cmd = DeleteWidgetCommand(self.panel, selected)
                processor = self.get_command_processor()
                if processor:
                    processor.execute(cmd)
                else:
                    cmd.execute(None)
                event.accept()
                return True

        # Phím Escape: Hủy trạng thái hiện tại về POINTER
        elif event.key() == Qt.Key.Key_Escape:
            self.cancel_active_tool()
            event.accept()
            return True

        return False

    def cancel_active_tool(self):
        """Hủy công cụ hiện tại hoặc thao tác kéo dở dang, trở về POINTER."""
        if self.state == self.STATE_MARQUEE:
            self.state = self.STATE_IDLE
            if self.marquee_box in self.panel.items():
                self.panel.removeItem(self.marquee_box)
            self.marquee_origin = None

        if self.rubberband_strategy:
            self.rubberband_strategy.cleanup()
            self.rubberband_strategy = None
            self.state = self.STATE_IDLE

        if self.polygon_strategy:
            self.polygon_strategy.cleanup(reset_tool=False)
            self.polygon_strategy = None
            self.state = self.STATE_IDLE

        if self.panel:
            self.panel.current_tool = Icons.POINTER
            for v in self.panel.views():
                v.unsetCursor()
            if hasattr(self.panel, "tool_finished"):
                self.panel.tool_finished.emit()

    def _find_widget_at(self, scene_pos: QPointF) -> Optional[Widget]:
        if not self.panel:
            return None
        found_widgets = []
        for item in self.panel.items(scene_pos):
            if item == self.marquee_box:
                continue
            curr = item
            while curr and not isinstance(curr, Widget):
                curr = curr.parentItem()
            if isinstance(curr, Widget) and curr not in found_widgets:
                found_widgets.append(curr)

        # Ưu tiên widget đang được chọn dưới con trỏ chuột
        for w in found_widgets:
            if w.isSelected():
                return w

        return found_widgets[0] if found_widgets else None

    def _find_pylon_at(self, scene_pos: QPointF) -> Optional[PylonWidget]:
        if not self.panel:
            return None
        for item in self.panel.items(scene_pos):
            if isinstance(item, PylonWidget):
                return item
        return None

    def _find_name_tag_at(self, scene_pos: QPointF):
        """Tìm nhãn tên nổi ElementNameTagItem dưới con trỏ chuột (có vùng đệm nhỏ 2px)."""
        if not self.panel:
            return None
        from PyQt6.QtCore import QRectF
        hit_rect = QRectF(scene_pos.x() - 2.0, scene_pos.y() - 2.0, 4.0, 4.0)
        for item in self.panel.items(hit_rect):
            if getattr(item, "_is_name_tag", False) and item.isVisible():
                return item
        return None

    def _find_rotate_modifier_at(self, scene_pos: QPointF):
        """Tìm bộ điều khiển xoay RotateModifier dưới con trỏ chuột."""
        if not self.panel:
            return None
        from gui.widget.rotate_modifier import RotateModifier
        from util.constants import HOTSPOT_NONE
        for item in self.panel.items(scene_pos):
            if isinstance(item, RotateModifier):
                return item
        for item in self.panel.items():
            if isinstance(item, RotateModifier):
                if item.get_hotspot(scene_pos) != HOTSPOT_NONE:
                    return item
        return None

    def _find_arrow_handle_at(self, scene_pos: QPointF):
        """Tìm điểm neo ArrowHandle (Fusspunkt/Endpunkt) dưới con trỏ chuột."""
        if not self.panel:
            return None
        from gui.widget.arrow_widget_modifier import ArrowHandle
        for item in self.panel.items(scene_pos):
            if isinstance(item, ArrowHandle) and item.isVisible():
                return item
        return None

    def _find_resize_handle_at(self, scene_pos: QPointF):
        """Tìm điểm neo co giãn ResizeHandle (block resize) dưới con trỏ chuột."""
        if not self.panel:
            return None
        from gui.widget.resize_handle import ResizeHandle
        for item in self.panel.items(scene_pos):
            if isinstance(item, ResizeHandle) and item.isVisible():
                return item
        return None


