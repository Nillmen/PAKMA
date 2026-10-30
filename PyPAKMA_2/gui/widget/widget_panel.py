"""
Ánh xạ từ WidgetPanel.java & ConnectionRubberbandStrategy.java.
Panel sân khấu đồ họa trung tâm của PyPAKMA (Canvas QGraphicsScene).
Quản lý lưới tọa độ thông minh vô cực, sinh tên đối tượng, xử lý sự kiện đặt Widget và liên kết ConnectionWidget.
Hỗ trợ tạo cả PM Widgets (Tab Model) và Shapes / Gauges (Tab Animation).
Hỗ trợ kéo thả dây chun đàn hồi trực quan (ConnectionRubberBandWidget) theo chuẩn 1:1 Java gốc.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QGraphicsScene
from PyQt6.QtCore import Qt, QRectF, QPointF, QLineF, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPen

from util.constants import (
    Icons, MODEL_CANVAS_WIDTH, MODEL_CANVAS_HEIGHT,
    DEFAULT_GRID_SIZE, CANVAS_MAJOR_GRID_MULTIPLE, CANVAS_MIN_SCREEN_GRID,
    CANVAS_BG_COLOR, CANVAS_GRID_COLOR,
    CANVAS_MAJOR_GRID_COLOR,
    CANVAS_VIRTUAL_WIDTH, CANVAS_VIRTUAL_HEIGHT
)
from gui.widget.widget import Widget
from gui.widget.pm_widgets import PM_WIDGET_MAP
from gui.widget.connection import ConnectionWidget, ConnectionRubberBandWidget, PylonWidget
from gui.widget.shapes import (
    RectWidget, OvalWidget, SpringWidget, ArrowWidget,
    VectorWidget, BarWidget, TextWidget, ButtonWidget, ScrollbarWidget,
    ChoiceWidget, OptionWidget, TouchpadWidget, EditWidget,
    LabeledWidget, PolygonWidget, ChainVectorWidget, MultiVectorWidget,
    TextAreaWidget, PinWidget, CoordinateWidget, MouseMeasureWidget,
    ImageWidget, MultiImageWidget
)
from gui.widget.gauges import (
    AnalogGaugeWidget, DigitGaugeWidget, ThermometerWidget, LinearGaugeWidget
)
from gui.widget.graphwidget import GraphWidget
from gui.widget.plotter3d import Plotter3DWidget
from gui.widget.video_widget import VideoWidget
from gui.command.command_processor import CommandProcessor
from gui.control.canvas_mouse_control import CanvasMouseControl

# Bản đồ liên kết đầy đủ toàn bộ các công cụ tạo Widget trên Tab Animation (Xóa bỏ 100% Fallback)
ANIMATION_WIDGET_MAP = {
    # --- Nhóm 1: Input Controls ---
    Icons.INPUT_BUTTON: ButtonWidget,
    Icons.INPUT_SCROLLBAR: ScrollbarWidget,
    Icons.INPUT_CHOICE: ChoiceWidget,
    Icons.INPUT_OPTION: OptionWidget,
    Icons.INPUT_TOUCHPAD: TouchpadWidget,
    Icons.INPUT_EDITFIELD: EditWidget,

    # --- Nhóm 2: Shapes & Drawing ---
    Icons.SHAPE_RECT: RectWidget,
    Icons.SHAPE_OVAL: OvalWidget,
    Icons.SHAPE_LABEL_RECT: LabeledWidget,
    Icons.SHAPE_BAR: BarWidget,
    Icons.SHAPE_SPRING: SpringWidget,
    Icons.SHAPE_ARROW: ArrowWidget,          # Mũi tên khối bản to (fatarrow.gif)
    Icons.SHAPE_VECTOR: VectorWidget,        # Vector lực/vận tốc thanh mảnh (simplearrow.gif)
    Icons.SHAPE_CHAIN_VECTOR: ChainVectorWidget,
    Icons.SHAPE_MULTI_VECTOR: MultiVectorWidget,
    Icons.SHAPE_POLYGON: PolygonWidget,
    Icons.SHAPE_TEXT: TextWidget,
    Icons.SHAPE_TEXTAREA: TextAreaWidget,

    # --- Nhóm 3: Gauges & Measurement ---
    Icons.GAUGE_PIN: PinWidget,
    Icons.GAUGE_GRAPH: GraphWidget,
    Icons.GAUGE_ANALOG: AnalogGaugeWidget,
    Icons.GAUGE_LINEAR: LinearGaugeWidget,
    Icons.GAUGE_DIGITAL: DigitGaugeWidget,
    Icons.GAUGE_THERMOMETER: ThermometerWidget,
    Icons.GAUGE_MOUSE: MouseMeasureWidget,
    Icons.GAUGE_COORDINATE: CoordinateWidget,
    Icons.GAUGE_PLOTTER3D: Plotter3DWidget,
    Icons.GAUGE_IMAGE_MATRIX: MultiImageWidget,
    Icons.VIDEO: VideoWidget,          # Mo rong PyPAKMA: phat video that (MP4/AVI)
}



class WidgetPanel(QGraphicsScene):
    """
    Panel đồ họa trung tâm của PyPAKMA (Ánh xạ từ WidgetPanel.java).
    Hỗ trợ:
      - Lưới tọa độ thông minh tự sinh vô cực, tự thích ứng theo độ zoom (LOD).
      - Tự động tạo Widget khi nhấp chuột với công cụ đang chọn (Tab Model & Animation).
      - Tạo liên kết kéo thả dây chun đàn hồi ConnectionRubberBandWidget trực tiếp giữa 2 Node.
      - Tự động đặt tên theo quy tắc prefix (c1, c2, f1, rect1, spring1...).
      - Xóa đối tượng và tự động dọn dẹp các đường liên kết liên quan.
    """
    tool_finished = pyqtSignal()
    widget_created = pyqtSignal(object)
    widget_removed = pyqtSignal(object)
    widget_added = pyqtSignal(object)

    def __init__(self, parent=None, width=MODEL_CANVAS_WIDTH, height=MODEL_CANVAS_HEIGHT):
        super().__init__(parent)
        self.default_width = width
        self.default_height = height
        
        # Không gian làm việc mở rộng đối xứng vô tận cho phép kéo rê (pan) và thu phóng (zoom) 360 độ tự do
        half_w = max(width, CANVAS_VIRTUAL_WIDTH) / 2
        half_h = max(height, CANVAS_VIRTUAL_HEIGHT) / 2
        self.setSceneRect(-half_w, -half_h, half_w * 2, half_h * 2)
        
        self.show_grid = True
        self.grid_size = DEFAULT_GRID_SIZE
        self.current_tool = Icons.POINTER
        self._arrow_source: Optional[Widget] = None
        self._rubberband: Optional[ConnectionRubberBandWidget] = None

        # Bộ xử lý hoàn tác Undo/Redo độc lập cho Tab này (Per-View CommandProcessor)
        self.command_processor = CommandProcessor()
        # Bộ điều phối trạng thái chuột và bàn phím trung tâm (State Machine)
        self.mouse_control = CanvasMouseControl(self)
        self.is_design_mode: bool = True

    def set_design_mode(self, design: bool):
        """Thiết lập chế độ thiết kế / tương tác cho Scene và toàn bộ các Widget (Ánh xạ từ WidgetPanel.java)."""
        self.is_design_mode = bool(design)
        if not design:
            self.clearSelection()
        for item in self.items():
            if isinstance(item, Widget):
                item.set_design_mode(design)

    def set_tool(self, tool_id: str):
        """Thiết lập công cụ vẽ đang được chọn."""
        self.current_tool = tool_id
        if tool_id == Icons.POINTER:
            self._cancel_rubberband()
            for v in self.views():
                v.unsetCursor()
        else:
            if tool_id != Icons.PM_EFFECT_ARROW:
                self._cancel_rubberband()
            for v in self.views():
                v.setCursor(Qt.CursorShape.CrossCursor)

    def _cancel_rubberband(self):
        """Hủy bỏ trạng thái kéo dây chun tạm thời."""
        if self._rubberband:
            self._rubberband.remove_self()
            self._rubberband = None
        self._arrow_source = None

    def _find_widget_at(self, scene_pos: QPointF) -> Optional[Widget]:
        """Tìm đối tượng Widget tại tọa độ chỉ định, bỏ qua dây chun và các item trung gian."""
        for item in self.items(scene_pos):
            if item == self._rubberband:
                continue
            curr = item
            while curr and not isinstance(curr, Widget):
                curr = curr.parentItem()
            if isinstance(curr, Widget):
                return curr
        return None

    def toggle_grid(self, visible: bool = None):
        """Bật / tắt hiển thị đường lưới tọa độ."""
        if visible is None:
            self.show_grid = not self.show_grid
        else:
            self.show_grid = visible
        self.update()

    def generate_name(self, prefix: str) -> str:
        """Sinh tên duy nhất: lấy số đầu tiên (từ 1) chưa bị trùng trong Scene.

        Ánh xạ 1:1 Document.getDefaultName() trong JPAKMA: luôn tái sử dụng
        số còn trống, nên sau khi đổi tên hoặc xóa đối tượng, số đó được
        cấp phát lại cho đối tượng mới (khớp hành vi bản gốc).
        """
        existing_names = {
            item.name for item in self.items() if isinstance(item, Widget)
        }
        idx = 1
        while f"{prefix}{idx}" in existing_names:
            idx += 1
        return f"{prefix}{idx}"

    def drawBackground(self, painter: QPainter, rect: QRectF):
        """Vẽ màu nền trắng và hệ thống lưới tọa độ thông minh tự sinh phủ toàn bộ vùng nhìn thấy."""
        super().drawBackground(painter, rect)
        painter.save()

        # 1. Nền trắng Canvas
        painter.fillRect(rect, QColor(CANVAS_BG_COLOR))

        # 2. Hệ thống lưới thông minh tự sinh phủ toàn bộ Viewport
        if self.show_grid:
            transform = painter.worldTransform()
            scale = transform.m11() if transform.m11() > 0 else 1.0

            grid = self.grid_size
            major_grid = grid * CANVAS_MAJOR_GRID_MULTIPLE

            left = int(math.floor(rect.left())) - (int(math.floor(rect.left())) % grid)
            top = int(math.floor(rect.top())) - (int(math.floor(rect.top())) % grid)

            minor_lines = []
            major_lines = []

            # Quét và phân loại các đường kẻ dọc
            x = float(left)
            while x <= rect.right():
                line = QLineF(x, rect.top(), x, rect.bottom())
                if abs(round(x)) % major_grid == 0:
                    major_lines.append(line)
                else:
                    minor_lines.append(line)
                x += grid

            # Quét và phân loại các đường kẻ ngang
            y = float(top)
            while y <= rect.bottom():
                line = QLineF(rect.left(), y, rect.right(), y)
                if abs(round(y)) % major_grid == 0:
                    major_lines.append(line)
                else:
                    minor_lines.append(line)
                y += grid

            # Vẽ lưới phụ (chỉ vẽ khi khoảng cách điểm ảnh trên màn hình >= CANVAS_MIN_SCREEN_GRID)
            if scale * grid >= CANVAS_MIN_SCREEN_GRID and minor_lines:
                minor_pen = QPen(QColor(CANVAS_GRID_COLOR), 1.0, Qt.PenStyle.SolidLine)
                painter.setPen(minor_pen)
                painter.drawLines(minor_lines)

            # Vẽ lưới chính (luôn hiển thị rõ nét)
            if major_lines:
                major_pen = QPen(QColor(CANVAS_MAJOR_GRID_COLOR), 1.0, Qt.PenStyle.SolidLine)
                painter.setPen(major_pen)
                painter.drawLines(major_lines)

        painter.restore()

    def mousePressEvent(self, event):
        """Xử lý sự kiện nhấn chuột thông qua State Machine CanvasMouseControl."""
        if self.mouse_control and self.mouse_control.mouse_press(event):
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        """Xử lý sự kiện rê chuột thông qua State Machine CanvasMouseControl."""
        if self.mouse_control and self.mouse_control.mouse_move(event):
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        """Xử lý sự kiện nhả chuột thông qua State Machine CanvasMouseControl."""
        if self.mouse_control and self.mouse_control.mouse_release(event):
            return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        """Xử lý nhấp đúp chuột mở PropertyDialog hoặc InlineEditor."""
        if self.mouse_control and self.mouse_control.mouse_double_click(event):
            return
        super().mouseDoubleClickEvent(event)

    def keyPressEvent(self, event):
        """Xử lý phím tắt thông qua CanvasMouseControl (Delete, Backspace, Escape)."""
        if self.mouse_control and self.mouse_control.key_press(event):
            return
        super().keyPressEvent(event)

    def delete_selected(self):
        """Xóa các đối tượng đang chọn qua DeleteWidgetCommand có lưu lịch sử Undo."""
        selected = list(self.selectedItems())
        if not selected:
            return

        from gui.command.delete_widget_cmd import DeleteWidgetCommand
        cmd = DeleteWidgetCommand(self, selected)
        if self.command_processor:
            self.command_processor.execute(cmd)
        else:
            cmd.execute(None)

    def delete_all(self):
        """Xóa toàn bộ đối tượng trên Canvas, đồng bộ UI và bảo đảm vùng vẽ
        được cập nhật lại hoàn toàn (tránh đối tượng 'ma' còn sót trên màn hình)."""
        self._cancel_rubberband()
        # Gom vùng bao của mọi item TRƯỚC khi xóa để sau đó ép repaint đúng vùng
        # (kể cả khi item nằm ngoài sceneRect hoặc để lại vệt pixel cũ).
        dirty = QRectF()
        for item in list(self.items()):
            try:
                sb = item.sceneBoundingRect()
                if sb.isValid() and not sb.isEmpty():
                    dirty = dirty.united(sb) if not dirty.isNull() else QRectF(sb)
            except Exception:
                pass

            # --- BƯỚC PHỤ: dọn kết nối / rotation. Những bước này KHÔNG được
            #     phép chặn việc gỡ item khỏi scene (xem lý giải bên dưới).
            try:
                if isinstance(item, Widget):
                    if hasattr(item, "exit_rotate_mode"):
                        item.exit_rotate_mode()
                    if isinstance(item, ConnectionWidget):
                        item.remove_self()
                    else:
                        for arrow in list(getattr(item, "connected_arrows", []) or []):
                            try:
                                arrow.remove_self()
                            except Exception:
                                pass
                        try:
                            item.connected_arrows.clear()
                        except Exception:
                            pass
            except Exception:
                pass

            # --- BƯỚC QUYẾT ĐỊNH: buộc item ra khỏi scene, bất kể bước phụ ở
            #     trên có ném exception. Trước đây removeItem() nằm CÙNG một
            #     khối try với dọn mũi tên kết nối: khi một ConnectionWidget
            #     trong connected_arrows đã bị destroy ở tầng C++ (thường xảy ra
            #     sau khi nối dây Physical Model / chạy mô phỏng),
            #     arrow.remove_self() ném lỗi -> except -> continue -> bỏ qua
            #     luôn removeItem, khiến đối tượng (vd. spring) VẪN CÒN trên
            #     canvas mà không báo lỗi (người dùng tưởng đã xóa nhưng chưa).
            try:
                self.removeItem(item)
            except Exception:
                pass

            # --- Đồng bộ UI đang theo dõi scene (Widget Control Center,
            #     GroupFrame...). delete_all trước đây BỎ SÓT bước emit này (khác
            #     với DeleteWidgetCommand của phím Delete) khiến table vẫn giữ
            #     tham chiếu đối tượng đã xóa.
            if isinstance(item, Widget) and hasattr(self, "widget_removed"):
                try:
                    self.widget_removed.emit(item)
                except Exception:
                    pass

        self.update()
        if not dirty.isNull():
            self.update(dirty)
        # ÉP từng view lập lại TOÀN BỘ viewport một cách ĐỘC LẬP với hình học
        # của item (không dựa vào dirty-rect của item — vốn có thể là NaN/Inf sau
        # lỗi "giãn thành đường thẳng", khiên scene.update() theo vùng bị bỏ qua).
        # Đây là cách duy nhất cạo sạch "bóng ma" (ghost): đối tượng ĐÃ bị gỡ
        # khỏi scene.items() (nên app tưởng đã xóa, tên cũng được cấp phát lại)
        # nhưng vẫn còn in đốm pixel trên backing store của view.
        for v in self.views():
            try:
                # Xóa mọi cache nền/bit-mapped để ve lại từ drawBackground goc.
                v.resetCachedContent()
            except Exception:
                pass
            try:
                v.viewport().update()
                # repaint() dong bo: ve lai ngap toan viewport (drawBackground
                # lat ngap toàn bộ vùng nhìn thấy -> chon moi vet pixel cu).
                v.viewport().repaint()
            except Exception:
                pass

    def snapshot_design_state(self) -> dict:
        """Chụp model.data của mọi Widget để phục hồi trạng thái thiết kế.

        Chuyển từ PMEEngine._snapshot_design_geometry: việc đọc model của Widget
        trên Scene thuộc lớp hiển thị, tầng PME không cần (và không được) biết.
        """
        snapshot = {}
        for item in self.items():
            if not (isinstance(item, Widget) and getattr(item, "model", None)):
                continue
            try:
                snapshot[id(item)] = dict(item.model.data)
            except Exception:
                pass
        return snapshot

    def restore_design_state(self, snapshot: dict) -> None:
        """Phục hồi model.data từ snapshot và vẽ lại Widget theo trạng thái thiết kế.

        Đối xứng với snapshot_design_state(); thay cho
        PMEEngine._restore_design_geometry.
        """
        snapshot = snapshot or {}
        for item in self.items():
            if not (isinstance(item, Widget) and getattr(item, "model", None)):
                continue
            saved = snapshot.get(id(item))
            if saved is not None:
                try:
                    item.model.data.clear()
                    item.model.data.update(saved)
                except Exception:
                    pass
            # Màu động (colortermr/g/b/alpha) không được giữ lại sau khi dừng.
            reset_color = getattr(item, "reset_dynamic_color", None)
            if callable(reset_color):
                reset_color()
            update = getattr(item, "update_from_model", None)
            if callable(update):
                try:
                    update()
                except Exception:
                    pass
        self.update()

    def clear_stamped_canvas(self) -> int:
        """
        Dọn sạch vệt quỹ đạo mô phỏng (Stamps / Trajectory Trails) trên Canvas
        (Ánh xạ 1:1 từ ClearCanvasAction.java & clearStampCanvas() trong Java JPAKMA).
        Chỉ xóa các dấu vết in tạm thời do hoạt họa mô phỏng sinh ra, bảo toàn 100% các Widget chính.
        """
        removed_count = 0
        for item in list(self.items()):
            # Các đối tượng vệt in mô phỏng hoặc đường vết quỹ đạo được đánh dấu _is_stamp = True
            if getattr(item, "_is_stamp", False):
                self.removeItem(item)
                removed_count += 1
        self.update()
        return removed_count
