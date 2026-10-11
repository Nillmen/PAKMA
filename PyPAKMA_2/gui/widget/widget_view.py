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
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.NoAnchor)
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

    def center_on_content(self):
        """Căn giữa góc nhìn vào toàn bộ nội dung hiện có trên Canvas."""
        scene = self.scene()
        if scene:
            import math
            rect = scene.itemsBoundingRect()
            if not (math.isnan(rect.x()) or math.isnan(rect.y()) or math.isnan(rect.width()) or math.isnan(rect.height())):
                if not rect.isEmpty() and rect.width() > 0 and rect.height() > 0:
                    vp_w = self.viewport().width()
                    vp_h = self.viewport().height()
                    if vp_w > 50 and vp_h > 50:
                        cx = rect.center().x()
                        cy = rect.center().y()
                        if rect.width() > vp_w:
                            cx = rect.left() + vp_w / 2.0 - 20.0
                        if rect.height() > vp_h:
                            cy = rect.top() + vp_h / 2.0 - 20.0
                        self.centerOn(cx, cy)
                        return
                    self.centerOn(rect.center())
                    return
            # Fallback: tính bounding box an toàn trên các item hợp lệ
            from PyQt6.QtCore import QRectF
            valid_rect = QRectF()
            for item in scene.items():
                if item.isVisible():
                    br = item.sceneBoundingRect()
                    if not (math.isnan(br.x()) or math.isnan(br.y()) or math.isnan(br.width()) or math.isnan(br.height())):
                        valid_rect = valid_rect.united(br)
            if valid_rect.isValid() and not valid_rect.isEmpty() and valid_rect.width() > 0:
                self.centerOn(valid_rect.center())
                return
        # Nếu chưa có đối tượng, căn vào tâm gốc tọa độ
        self.centerOn(0, 0)

    def scroll_to_origin(self):
        """Đưa góc nhìn về vị trí căn giữa nội dung."""
        self.center_on_content()

    def center_on_default_bounds(self):
        """Căn góc nhìn vào nội dung hiện có."""
        self.center_on_content()

    def zoom_in(self):
        """Phóng to góc nhìn 1 nấc."""
        factor = ZOOM_STEP_FACTOR
        new_zoom = self._zoom_level * factor
        if new_zoom <= ZOOM_MAX:
            self._zoom_level = new_zoom
            self.scale(factor, factor)
            self.zoom_changed.emit(self._zoom_level)

    def zoom_out(self):
        """Thu nhỏ góc nhìn 1 nấc."""
        factor = 1.0 / ZOOM_STEP_FACTOR
        new_zoom = self._zoom_level * factor
        if new_zoom >= ZOOM_MIN:
            self._zoom_level = new_zoom
            self.scale(factor, factor)
            self.zoom_changed.emit(self._zoom_level)

    def reset_zoom(self):
        """Đặt lại mức zoom về 1.0 (100%) và căn giữa vào nội dung."""
        self._zoom_level = ZOOM_DEFAULT
        self.resetTransform()
        self.zoom_changed.emit(self._zoom_level)
        self.center_on_content()

    def showEvent(self, event):
        """Khi hiển thị View lần đầu, tự động căn giữa vào nội dung sau khi layout hoàn tất."""
        super().showEvent(event)
        if not hasattr(self, "_init_centered"):
            self._init_centered = True
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(0, self.center_on_content)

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
            item = self.itemAt(event.pos())
            is_shift = bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
            is_ctrl = bool(event.modifiers() & Qt.KeyboardModifier.ControlModifier)

            # Trường hợp 3a: Nhấp vào vùng trống
            if item is None:
                if is_shift:
                    # Giữ Shift trên vùng trống -> Kéo hộp quét chọn vùng (RubberBand)
                    self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
                    super().mousePressEvent(event)
                    return
                else:
                    # Nhấp vào vùng trống không giữ Shift/Ctrl -> Tự động bỏ chọn các đối tượng đang chọn
                    if not is_ctrl and self.scene():
                        self.scene().clearSelection()

                    # Nhấp vào vùng trống -> Kéo rê góc nhìn (Pan Camera)
                    self._is_panning = True
                    self._pan_start = event.pos()
                    self.setCursor(Qt.CursorShape.ClosedHandCursor)
                    event.accept()
                    return

            # Trường hợp 3b: Nhấp trúng Widget/Item
            if is_shift and not is_ctrl:
                # Đồng bộ phím Shift để Qt QGraphicsScene nhận diện tương đương Ctrl (Multi-selection)
                synthetic_event = QMouseEvent(
                    event.type(),
                    event.position(),
                    event.scenePosition(),
                    event.globalPosition(),
                    event.button(),
                    event.buttons(),
                    event.modifiers() | Qt.KeyboardModifier.ControlModifier,
                    event.pointingDevice()
                )
                super().mousePressEvent(synthetic_event)
                return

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
            curr_tool = getattr(self.scene(), "current_tool", Icons.POINTER)
            if curr_tool != Icons.POINTER:
                self.setCursor(Qt.CursorShape.CrossCursor)
            else:
                self.unsetCursor()
            event.accept()
            return

        if self.dragMode() == QGraphicsView.DragMode.RubberBandDrag:
            self.setDragMode(QGraphicsView.DragMode.NoDrag)

        if (event.modifiers() & Qt.KeyboardModifier.ShiftModifier) and not (event.modifiers() & Qt.KeyboardModifier.ControlModifier):
            synthetic_event = QMouseEvent(
                event.type(),
                event.position(),
                event.scenePosition(),
                event.globalPosition(),
                event.button(),
                event.buttons(),
                event.modifiers() | Qt.KeyboardModifier.ControlModifier,
                event.pointingDevice()
            )
            super().mouseReleaseEvent(synthetic_event)
            return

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
