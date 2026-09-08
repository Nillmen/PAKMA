"""
Ánh xạ từ WidgetPanel.java.
Panel sân khấu đồ họa trung tâm của PyPAKMA (Canvas QGraphicsScene).
Quản lý lưới tọa độ thông minh vô cực, sinh tên đối tượng, xử lý sự kiện đặt Widget và liên kết ConnectionWidget.
Hỗ trợ tạo cả PM Widgets (Tab Model) và Shapes / Gauges (Tab Animation).
"""
import math
from PyQt6.QtWidgets import QGraphicsScene
from PyQt6.QtCore import Qt, QRectF, QPointF, QLineF, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPen, QTransform

from util.constants import (
    Icons, MODEL_CANVAS_WIDTH, MODEL_CANVAS_HEIGHT,
    DEFAULT_GRID_SIZE, CANVAS_MAJOR_GRID_MULTIPLE, CANVAS_MIN_SCREEN_GRID,
    CANVAS_BG_COLOR, CANVAS_GRID_COLOR,
    CANVAS_MAJOR_GRID_COLOR,
    CANVAS_VIRTUAL_WIDTH, CANVAS_VIRTUAL_HEIGHT
)
from gui.widget.widget import Widget
from gui.widget.pm_widgets import PM_WIDGET_MAP
from gui.widget.connection import ConnectionWidget
from gui.widget.shapes import RectWidget, OvalWidget, SpringWidget, ArrowWidget
from gui.widget.gauges import AnalogGaugeWidget, DigitGaugeWidget, ThermometerWidget

# Bản đồ liên kết các công cụ tạo Widget trên Tab Animation
ANIMATION_WIDGET_MAP = {
    Icons.SHAPE_RECT: RectWidget,
    Icons.SHAPE_OVAL: OvalWidget,
    Icons.SHAPE_SPRING: SpringWidget,
    Icons.SHAPE_ARROW: ArrowWidget,
    Icons.SHAPE_VECTOR: ArrowWidget,
    Icons.GAUGE_ANALOG: AnalogGaugeWidget,
    Icons.GAUGE_DIGITAL: DigitGaugeWidget,
    Icons.GAUGE_THERMOMETER: ThermometerWidget,
}


class WidgetPanel(QGraphicsScene):
    """
    Panel đồ họa trung tâm của PyPAKMA (Ánh xạ từ WidgetPanel.java).
    Hỗ trợ:
      - Lưới tọa độ thông minh tự sinh vô cực, tự thích ứng theo độ zoom (LOD).
      - Tự động tạo Widget khi nhấp chuột với công cụ đang chọn (Tab Model & Animation).
      - Tạo liên kết ConnectionWidget 2 bước giữa 2 Node.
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
        self._arrow_source = None
        self._name_counters = {}

    def set_tool(self, tool_id: str):
        """Thiết lập công cụ vẽ đang được chọn."""
        self.current_tool = tool_id
        if tool_id != Icons.PM_EFFECT_ARROW:
            self._arrow_source = None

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
        """Xử lý tạo Widget hoặc tạo ConnectionWidget khi nhấp chuột trên Canvas."""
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

            # 3. Chế độ liên kết mũi tên ConnectionWidget
            elif self.current_tool == Icons.PM_EFFECT_ARROW:
                clicked_item = self.itemAt(scene_pos, QTransform())
                while clicked_item and not isinstance(clicked_item, Widget):
                    clicked_item = clicked_item.parentItem()

                if clicked_item and isinstance(clicked_item, Widget):
                    if self._arrow_source is None:
                        # Nhấp lần 1: Chọn Node nguồn
                        self._arrow_source = clicked_item
                        self.clearSelection()
                        clicked_item.setSelected(True)
                    else:
                        # Nhấp lần 2: Nối tới Node đích
                        if self._arrow_source != clicked_item:
                            arrow = ConnectionWidget(self._arrow_source, clicked_item)
                            self.addItem(arrow)
                        self._arrow_source = None
                        self.current_tool = Icons.POINTER
                        self.tool_finished.emit()
                else:
                    # Nhấp vào khoảng trống => Hủy liên kết mũi tên
                    self._arrow_source = None
                    self.current_tool = Icons.POINTER
                    self.tool_finished.emit()

                event.accept()
                return

        elif event.button() == Qt.MouseButton.RightButton:
            # Nhấp chuột phải hủy công cụ đang chọn, về Pointer
            if self.current_tool != Icons.POINTER:
                self._arrow_source = None
                self.current_tool = Icons.POINTER
                self.tool_finished.emit()
                event.accept()
                return

        super().mousePressEvent(event)

    def keyPressEvent(self, event):
        """Phím Delete / Backspace để xóa các đối tượng đang được chọn."""
        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            self.delete_selected()
            event.accept()
            return
        super().keyPressEvent(event)

    def delete_selected(self):
        """Xóa các đối tượng đang chọn và dọn dẹp các đường liên kết liên quan."""
        selected = list(self.selectedItems())
        if not selected:
            return

        # 1. Xóa các mũi tên trước
        for item in selected:
            if isinstance(item, ConnectionWidget):
                item.remove_self()

        # 2. Xóa các Widget và tự động xóa các mũi tên nối vào nó
        for item in selected:
            if isinstance(item, Widget):
                for arrow in list(item.connected_arrows):
                    arrow.remove_self()
                self.removeItem(item)

    def delete_all(self):
        """Xóa toàn bộ đối tượng trên Canvas và đặt lại bộ đếm tên."""
        for item in list(self.items()):
            if isinstance(item, ConnectionWidget):
                item.remove_self()
            elif isinstance(item, Widget):
                for arrow in list(item.connected_arrows):
                    arrow.remove_self()
                self.removeItem(item)
            else:
                self.removeItem(item)

        self._name_counters.clear()
        self._arrow_source = None
        self.update()


# Bí danh tương thích ngược
WorkspaceScene = WidgetPanel
