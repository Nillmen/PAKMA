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

    def __init__(self, parent=None, width=MODEL_CANVAS_WIDTH, height=MODEL_CANVAS_HEIGHT):
        super().__init__(parent)
        self.default_width = width
        self.default_height = height
        
        # Mở rộng không gian làm việc ảo vô cực
        half_w = CANVAS_VIRTUAL_WIDTH / 2
        half_h = CANVAS_VIRTUAL_HEIGHT / 2
        self.setSceneRect(-half_w, -half_h, CANVAS_VIRTUAL_WIDTH, CANVAS_VIRTUAL_HEIGHT)
        
        self.show_grid = True
        self.grid_size = DEFAULT_GRID_SIZE
        self.current_tool = Icons.POINTER
        self._arrow_source: Optional[Widget] = None
        self._rubberband: Optional[ConnectionRubberBandWidget] = None
        self._name_counters = {}

    def set_tool(self, tool_id: str):
        """Thiết lập công cụ vẽ đang được chọn."""
        self.current_tool = tool_id
        if tool_id != Icons.PM_EFFECT_ARROW:
            self._cancel_rubberband()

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
        """Sinh tên tự động tăng và đảm bảo duy nhất trong Scene."""
        idx = self._name_counters.get(prefix, 1)
        existing_names = {
            item.name for item in self.items() if isinstance(item, Widget)
        }
        while f"{prefix}{idx}" in existing_names:
            idx += 1
        self._name_counters[prefix] = idx + 1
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
        """Xử lý tạo Widget hoặc bắt đầu kéo dây chun ConnectionRubberBandWidget khi nhấp chuột trên Canvas."""
        scene_pos = event.scenePos() if hasattr(event, "scenePos") else event.position()
        if event.button() == Qt.MouseButton.LeftButton:
            # 1. Chế độ tạo Widget của Tab Model
            if self.current_tool in PM_WIDGET_MAP:
                widget_cls = PM_WIDGET_MAP[self.current_tool]
                prefix = getattr(widget_cls, "PREFIX", "w")
                name = self.generate_name(prefix)
                widget = widget_cls(name=name)
                widget.setPos(scene_pos)
                self.addItem(widget)

                # Chọn đối tượng mới tạo
                self.clearSelection()
                widget.setSelected(True)

                # Tự động trả về công cụ Pointer
                self.current_tool = Icons.POINTER
                self.widget_created.emit(widget)
                self.tool_finished.emit()
                event.accept()
                return

            # 2. Chế độ tạo Widget của Tab Animation (Shapes & Gauges)
            elif self.current_tool in ANIMATION_WIDGET_MAP:
                widget_cls = ANIMATION_WIDGET_MAP[self.current_tool]
                prefix = getattr(widget_cls, "PREFIX", "item")
                name = self.generate_name(prefix)
                widget = widget_cls(name=name)
                widget.setPos(scene_pos)
                self.addItem(widget)

                # Chọn đối tượng mới tạo (tự kích hoạt 8 điểm neo)
                self.clearSelection()
                widget.setSelected(True)

                # Tự động trả về công cụ Pointer
                self.current_tool = Icons.POINTER
                self.widget_created.emit(widget)
                self.tool_finished.emit()
                event.accept()
                return

            # 3. Chế độ nối dây Effect Arrow kéo thả dây chun (Rubberband)
            elif self.current_tool == Icons.PM_EFFECT_ARROW:
                clicked_item = self._find_widget_at(scene_pos)

                if clicked_item:
                    if self._arrow_source is None:
                        # Bắt đầu kéo dây chun từ Node nguồn
                        self._arrow_source = clicked_item
                        self.clearSelection()
                        clicked_item.setSelected(True)
                        self._rubberband = ConnectionRubberBandWidget(clicked_item)
                        self.addItem(self._rubberband)
                        self._rubberband.set_target_pos(scene_pos)
                    else:
                        # Nhấp lần 2 (nếu người dùng dùng chế độ Click-Click)
                        if self._arrow_source != clicked_item:
                            arrow = ConnectionWidget(self._arrow_source, clicked_item)
                            self.addItem(arrow)
                        self._cancel_rubberband()
                        self.current_tool = Icons.POINTER
                        self.tool_finished.emit()
                else:
                    # Nhấp vào khoảng trống => Hủy liên kết mũi tên
                    self._cancel_rubberband()
                    self.current_tool = Icons.POINTER
                    self.tool_finished.emit()

                event.accept()
                return

        elif event.button() == Qt.MouseButton.RightButton:
            # Nhấp chuột phải hủy công cụ đang chọn / hủy dây chun, về Pointer
            if self.current_tool != Icons.POINTER or self._rubberband is not None:
                self._cancel_rubberband()
                self.current_tool = Icons.POINTER
                self.tool_finished.emit()
                event.accept()
                return

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        """Xử lý kéo căng dây chun đàn hồi theo con trỏ chuột theo thời gian thực."""
        scene_pos = event.scenePos() if hasattr(event, "scenePos") else event.position()
        if self._rubberband is not None:
            # Tìm xem chuột có đang rê qua một Widget khác hay không
            hover_item = self._find_widget_at(scene_pos)
            self._rubberband.set_target_pos(scene_pos, hover_item)
            event.accept()
            return

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        """Xử lý nhả chuột trên Node đích để hoàn tất liên kết kéo thả dây chun."""
        scene_pos = event.scenePos() if hasattr(event, "scenePos") else event.position()
        if self._rubberband is not None and self._arrow_source is not None:
            released_item = self._find_widget_at(scene_pos)

            # Nếu nhả chuột trúng Node đích hợp lệ (khác Node nguồn) -> Hoàn tất nối dây ngay lập tức!
            if released_item and released_item != self._arrow_source:
                arrow = ConnectionWidget(self._arrow_source, released_item)
                self.addItem(arrow)
                self._cancel_rubberband()
                self.current_tool = Icons.POINTER
                self.tool_finished.emit()
                event.accept()
                return

            # Nếu nhả chuột tại chính Node nguồn (người dùng vừa click khởi đầu) -> Giữ dây chun tiếp tục theo chuột
            elif released_item == self._arrow_source:
                event.accept()
                return

            # Nếu nhả chuột vào khoảng trống khi đang kéo giữ chuột (Drag) -> Hủy bỏ
            else:
                p1 = self._arrow_source.scenePos()
                dist = math.hypot(scene_pos.x() - p1.x(), scene_pos.y() - p1.y())
                if dist > 15:
                    self._cancel_rubberband()
                    self.current_tool = Icons.POINTER
                    self.tool_finished.emit()
                    event.accept()
                    return

        super().mouseReleaseEvent(event)

    def keyPressEvent(self, event):
        """Phím Delete / Backspace để xóa các đối tượng đang được chọn, ESC để hủy công cụ."""
        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            self.delete_selected()
            event.accept()
            return
        elif event.key() == Qt.Key.Key_Escape:
            self._cancel_rubberband()
            self.current_tool = Icons.POINTER
            self.tool_finished.emit()
            event.accept()
            return
        super().keyPressEvent(event)

    def delete_selected(self):
        """Xóa các đối tượng đang chọn và dọn dẹp các đường liên kết liên quan."""
        selected = list(self.selectedItems())
        if not selected:
            return

        from gui.widget.rotate_modifier import RotateModifier

        # 1. Xử lý các RotateModifier nếu có trong danh sách chọn (thoát xoay an toàn hoặc xóa modifier)
        for item in selected:
            if isinstance(item, RotateModifier):
                if item.widget:
                    item.widget.exit_rotate_mode()
                elif item in self.items():
                    self.removeItem(item)

        # 2. Xóa các chốt Pylon riêng lẻ nếu được chọn
        for item in selected:
            if isinstance(item, PylonWidget):
                if item.connection:
                    item.connection.remove_pylon(item)

        # 3. Xóa các mũi tên
        for item in selected:
            if isinstance(item, ConnectionWidget):
                item.remove_self()

        # 4. Xóa các Widget và tự động xóa các mũi tên nối vào nó cùng RotateModifier
        for item in selected:
            if isinstance(item, Widget):
                if hasattr(item, "exit_rotate_mode"):
                    item.exit_rotate_mode()
                for arrow in list(item.connected_arrows):
                    arrow.remove_self()
                self.removeItem(item)

    def delete_all(self):
        """Xóa toàn bộ đối tượng trên Canvas và đặt lại bộ đếm tên."""
        self._cancel_rubberband()
        for item in list(self.items()):
            if isinstance(item, Widget):
                if hasattr(item, "exit_rotate_mode"):
                    item.exit_rotate_mode()
            if isinstance(item, ConnectionWidget):
                item.remove_self()
            elif isinstance(item, Widget):
                for arrow in list(item.connected_arrows):
                    arrow.remove_self()
                self.removeItem(item)
            else:
                self.removeItem(item)

        self._name_counters.clear()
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
