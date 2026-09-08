"""
Ánh xạ từ JScrollPane và Viewport camera trong JPAKMA.
Điều khiển Camera, Zoom mượt mà (Mouse Wheel), Kéo rê góc nhìn (Pan Canvas)
và vùng chọn nhiều đối tượng (Rubberband Selection).
"""
from PyQt6.QtWidgets import QGraphicsView
from PyQt6.QtCore import Qt, QPoint, pyqtSignal
from PyQt6.QtGui import QPainter, QWheelEvent, QKeyEvent, QMouseEvent

from util.constants import Icons, ZOOM_DEFAULT, ZOOM_MIN, ZOOM_MAX, ZOOM_STEP_FACTOR


class WidgetView(QGraphicsView):
    """
    Khung nhìn đồ họa (Camera Viewport) hỗ trợ:
      - Kéo rê khung nhìn khi kéo chuột trên vùng trống (hoặc chuột giữa).
      - Di chuyển đối tượng khi nhấp trực tiếp vào Widget.
      - Giữ phím Shift + Kéo chuột để quét hộp chọn nhiều đối tượng (Rubberband).
      - Lăn chuột (Mouse Wheel) để phóng to / thu nhỏ mượt mà theo vị trí con trỏ.
      - Phím tắt Ctrl + 0 để đưa mức Zoom về 100% chuẩn ban đầu.
    """
    zoom_changed = pyqtSignal(float)

    def __init__(self, scene=None, parent=None):
        super().__init__(scene, parent)
        self.setRenderHints(
            QPainter.RenderHint.Antialiasing |
            QPainter.RenderHint.SmoothPixmapTransform
        )
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)

        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        self._zoom_level = ZOOM_DEFAULT
        self._is_panning = False
        self._pan_start = QPoint()

    @property
    def zoom_level(self) -> float:
        """Trả về hệ số phóng đại hiện tại."""
        return self._zoom_level

    def center_on_default_bounds(self):
        """Căn giữa khung nhìn vào vùng làm việc mặc định (0, 0, default_width, default_height)."""
        scene = self.scene()
        if scene and hasattr(scene, "default_width") and hasattr(scene, "default_height"):
            self.centerOn(scene.default_width / 2, scene.default_height / 2)
        elif scene:
            self.centerOn(scene.sceneRect().center())

    def reset_zoom(self):
        """Đặt lại mức zoom về 1.0 (100%) và căn giữa vùng làm việc mặc định."""
        self._zoom_level = ZOOM_DEFAULT
        self.resetTransform()
        self.zoom_changed.emit(self._zoom_level)
        self.center_on_default_bounds()

    def showEvent(self, event):
        """Khi hiển thị View lần đầu, tự động căn giữa vào vùng làm việc mặc định."""
        super().showEvent(event)
        if not hasattr(self, "_init_centered"):
            self._init_centered = True
            self.center_on_default_bounds()

    def mousePressEvent(self, event: QMouseEvent):
        """
        Xử lý thông minh giữa:
          1. Kéo góc nhìn (Pan) khi nhấp vào vùng trống.
          2. Di chuyển Widget khi nhấp trúng đối tượng.
          3. Quét chọn nhiều đối tượng (Rubberband) khi giữ Shift.
          4. Thực thi công cụ khi Toolbar đang chọn tool khác Pointer.
        """
        current_scene = self.scene()
        active_tool = getattr(current_scene, "current_tool", Icons.POINTER)

        # 1. Nếu đang chọn công cụ vẽ (không phải Pointer) -> chuyển thẳng cho Scene xử lý
        if active_tool != Icons.POINTER:
            super().mousePressEvent(event)
            return

        # 2. Chuột giữa luôn dùng để kéo khung nhìn
        if event.button() == Qt.MouseButton.MiddleButton:
            self._is_panning = True
            self._pan_start = event.pos()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return

        # 3. Chuột trái
        if event.button() == Qt.MouseButton.LeftButton:
            # Nếu giữ Shift -> Quét chọn nhiều đối tượng
            if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
                super().mousePressEvent(event)
                return

            item = self.itemAt(event.pos())
            if item is None:
                # Nhấp vào vùng trống -> Kéo rê góc nhìn (Pan Camera)
                self._is_panning = True
                self._pan_start = event.pos()
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
                event.accept()
                return
            else:
                # Nhấp trúng Widget -> Di chuyển đối tượng
                super().mousePressEvent(event)
                return

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        """Thực hiện kéo góc nhìn khi cờ _is_panning đang bật."""
        if self._is_panning:
            delta = event.pos() - self._pan_start
            self._pan_start = event.pos()
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() - delta.x()
            )
            self.verticalScrollBar().setValue(
                self.verticalScrollBar().value() - delta.y()
            )
            event.accept()
            return

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        """Kết thúc kéo rê hoặc kết thúc hộp quét chọn."""
        if self._is_panning:
            self._is_panning = False
            self.unsetCursor()
            event.accept()
            return

        if self.dragMode() == QGraphicsView.DragMode.RubberBandDrag:
            self.setDragMode(QGraphicsView.DragMode.NoDrag)

        super().mouseReleaseEvent(event)

    def wheelEvent(self, event: QWheelEvent):
        """Lăn chuột để phóng to / thu nhỏ mượt mà theo vị trí con trỏ."""
        delta = event.angleDelta().y()
        if delta == 0:
            return

        factor = ZOOM_STEP_FACTOR if delta > 0 else (1.0 / ZOOM_STEP_FACTOR)
        new_zoom = self._zoom_level * factor

        # Giới hạn zoom từ ZOOM_MIN đến ZOOM_MAX
        if ZOOM_MIN <= new_zoom <= ZOOM_MAX:
            self._zoom_level = new_zoom
            self.scale(factor, factor)
            self.zoom_changed.emit(self._zoom_level)

        event.accept()

    def keyPressEvent(self, event: QKeyEvent):
        """Phím tắt Ctrl + 0 để reset zoom về 100%."""
        if (event.modifiers() & Qt.KeyboardModifier.ControlModifier) and event.key() == Qt.Key.Key_0:
            self.reset_zoom()
            event.accept()
            return

        super().keyPressEvent(event)


# Bí danh tương thích ngược
WorkspaceView = WidgetView
