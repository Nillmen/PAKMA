"""
Ánh xạ từ Widget.java & ResizeModifier.java.
Lớp cơ sở cho toàn bộ các đối tượng đồ họa (Widgets) hiển thị trên Canvas.
Kế thừa QGraphicsItem để tận dụng tối đa khả năng tăng tốc phần cứng C++ của Qt.
Hỗ trợ 8 điểm neo Resize (ResizeHandle) co giãn linh hoạt khi được chọn.
"""
import math
from typing import Optional, List, Any
from PyQt6.QtWidgets import QGraphicsItem, QGraphicsRectItem, QStyleOptionGraphicsItem, QWidget, QMenu
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPixmap, QCursor

from util.resource_manager import get_image_path
from util.constants import (
    WIDGET_ICON_WIDTH, WIDGET_ICON_HEIGHT, WIDGET_PADDING,
    WIDGET_LABEL_HEIGHT, WIDGET_MIN_WIDTH,
    WIDGET_LABEL_FONT_FAMILY, WIDGET_LABEL_FONT_SIZE, WIDGET_LABEL_COLOR,
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    RESIZE_HANDLE_SIZE, RESIZE_HANDLE_MARGIN, COLOR_HANDLE_FILL, COLOR_HANDLE_BORDER, HANDLE_BORDER_WIDTH,
    SHAPE_MIN_WIDTH, SHAPE_MIN_HEIGHT, MENU_PROPERTIES, MENU_DELETE, MENU_ROTATE,
    ATTR_ANGLE, ATTR_ROTATE_POINT, COLOR_FALLBACK_GRAY
)



class HandlePosition:
    """Vị trí của 8 điểm neo co giãn kích thước (Ánh xạ từ ResizeModifier)."""
    TOP_LEFT = 0
    TOP = 1
    TOP_RIGHT = 2
    RIGHT = 3
    BOTTOM_RIGHT = 4
    BOTTOM = 5
    BOTTOM_LEFT = 6
    LEFT = 7


class ResizeHandle(QGraphicsRectItem):
    """
    Điểm neo co giãn kích thước hình chữ nhật nhỏ tại 8 vị trí biên/góc của Widget.
    Ánh xạ từ ResizeModifier.java (HANDLE_WIDTH, HANDLE_HEIGHT, getHotSpot).
    """
    def __init__(self, position: int, parent: "Widget"):
        size = RESIZE_HANDLE_SIZE
        super().__init__(-size / 2, -size / 2, size, size, parent)
        self.position = position
        self.parent_widget: "Widget" = parent

        self.setBrush(QBrush(QColor(COLOR_HANDLE_FILL)))
        self.setPen(QPen(QColor(COLOR_HANDLE_BORDER), HANDLE_BORDER_WIDTH))
        self.setZValue(100)
        self.setAcceptHoverEvents(True)
        self._set_cursor()

    def _set_cursor(self):
        """Thiết lập con trỏ chuột định hướng thông minh tương ứng với từng góc/cạnh."""
        cursors = {
            HandlePosition.TOP_LEFT: Qt.CursorShape.SizeFDiagCursor,
            HandlePosition.TOP: Qt.CursorShape.SizeVerCursor,
            HandlePosition.TOP_RIGHT: Qt.CursorShape.SizeBDiagCursor,
            HandlePosition.RIGHT: Qt.CursorShape.SizeHorCursor,
            HandlePosition.BOTTOM_RIGHT: Qt.CursorShape.SizeFDiagCursor,
            HandlePosition.BOTTOM: Qt.CursorShape.SizeVerCursor,
            HandlePosition.BOTTOM_LEFT: Qt.CursorShape.SizeBDiagCursor,
            HandlePosition.LEFT: Qt.CursorShape.SizeHorCursor,
        }
        self.setCursor(QCursor(cursors.get(self.position, Qt.CursorShape.ArrowCursor)))

    def update_handle_pos(self, rect: QRectF):
        """Cập nhật tọa độ của điểm neo theo biên của Widget cha."""
        x, y, w, h = rect.x(), rect.y(), rect.width(), rect.height()
        positions = {
            HandlePosition.TOP_LEFT: (x, y),
            HandlePosition.TOP: (x + w / 2, y),
            HandlePosition.TOP_RIGHT: (x + w, y),
            HandlePosition.RIGHT: (x + w, y + h / 2),
            HandlePosition.BOTTOM_RIGHT: (x + w, y + h),
            HandlePosition.BOTTOM: (x + w / 2, y + h),
            HandlePosition.BOTTOM_LEFT: (x, y + h),
            HandlePosition.LEFT: (x, y + h / 2),
        }
        pos = positions.get(self.position, (0.0, 0.0))
        self.setPos(pos[0], pos[1])

    def mousePressEvent(self, event):
        """Bắt đầu thao tác kéo thả co giãn kích thước."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.parent_widget.start_resizing(self.position, event.scenePos())
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        """Cập nhật kích thước mới khi đang kéo rê chuột trên điểm neo."""
        self.parent_widget.continue_resizing(self.position, event.scenePos())
        event.accept()

    def mouseReleaseEvent(self, event):
        """Kết thúc thao tác co giãn kích thước."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.parent_widget.end_resizing()
            event.accept()
        else:
            super().mouseReleaseEvent(event)


class Widget(QGraphicsItem):
    """
    Lớp cơ sở cho mọi Widget trên màn hình (Ánh xạ từ Widget.java).
    Hỗ trợ:
      - Tự động di chuyển (ItemIsMovable) và chọn (ItemIsSelectable).
      - Vẽ Icon và nhãn tên (Label) tự động căn giữa.
      - Hiển thị viền khung chọn chuẩn xác khi nhấp chuột.
      - Tự động cập nhật các đường dây ConnectionWidget kết nối khi di chuyển/co giãn.
      - Hỗ trợ 8 điểm neo co giãn (ResizeHandle) cho các Widget hoạt cảnh (Animation).
    """
    ICON_WIDTH = WIDGET_ICON_WIDTH
    ICON_HEIGHT = WIDGET_ICON_HEIGHT
    PADDING = WIDGET_PADDING
    LABEL_HEIGHT = WIDGET_LABEL_HEIGHT

    def __init__(self, name: Any = "", icon_id: str = None, parent=None,
                 width: float = None, height: float = None, model=None):
        super().__init__(parent)
        if hasattr(name, "name") and hasattr(name, "get"):
            actual_name = str(name.name)
            self.model = name
        else:
            actual_name = str(name)
            from model.widget_model import WidgetModel
            self.model = model or WidgetModel(name=actual_name)

        self.name = actual_name
        self.icon_id = icon_id
        self._pixmap = None
        
        # Kích thước cơ sở
        w = width if width is not None else max(self.ICON_WIDTH + self.PADDING * 2, WIDGET_MIN_WIDTH)
        h = height if height is not None else (self.ICON_HEIGHT + self.LABEL_HEIGHT + self.PADDING * 2)
        self._rect = QRectF(-w / 2, -h / 2, w, h)

        if self.model:
            if "x" not in self.model.data:
                self.model.put("x", 0)
            if "y" not in self.model.data:
                self.model.put("y", 0)
            if "width" not in self.model.data:
                self.model.put("width", int(w) if float(w).is_integer() else w)
            if "height" not in self.model.data:
                self.model.put("height", int(h) if float(h).is_integer() else h)
        
        # Khả năng co giãn và xoay (mặc định False cho các Node của Tab Model)
        self.is_resizable = False
        self.is_rotatable = False
        self.is_design_mode = False  # Chế độ thiết kế / tương tác
        self._rotate_modifier = None
        self._labels = {}

        # Danh sách các mũi tên ConnectionWidget đang cắm vào/ra khỏi widget này
        self.connected_arrows = []

        # Thiết lập các cờ đồ họa cốt lõi của Qt
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setAcceptHoverEvents(True)

        # 8 điểm neo co giãn kích thước (Resize Handles)
        self.handles: List[ResizeHandle] = []
        self._active_handle_pos: Optional[int] = None
        self._drag_start_rect: Optional[QRectF] = None
        self._drag_start_pos: Optional[QPointF] = None

    def _init_handles(self):
        """Khởi tạo 8 điểm neo co giãn kích thước khi is_resizable = True."""
        if not self.handles and self.is_resizable:
            self.handles = [ResizeHandle(i, self) for i in range(8)]
            self._layout_handles()
            self._update_handles_visibility()

    def rect(self) -> QRectF:
        """Trả về hình chữ nhật kích thước nội dung của Widget."""
        return self._rect

    @property
    def color(self) -> Optional[QColor]:
        """Màu sắc của Widget từ WidgetModel (Ánh xạ từ Widget.java getColor)."""
        if self.model and self.model.contains("color"):
            c = self.model.get("color")
            if isinstance(c, QColor):
                return c
            elif c is not None:
                return QColor(str(c))
        return None

    @color.setter
    def color(self, val: Any):
        if self.model:
            self.model.put("color", val)
            self.update()

    def setRect(self, r: QRectF):
        """Thiết lập kích thước nội dung mới, đồng thời cập nhật các điểm neo và liên kết."""
        self.prepareGeometryChange()
        old_rect = QRectF(self._rect)
        self._rect = r
        if hasattr(self, "model") and self.model:
            self.model.put("width", r.width())
            self.model.put("height", r.height())

            # Cập nhật tâm xoay tỷ lệ theo kích thước mới (Ánh xạ từ AlternResizeTransformCommand.java)
            if old_rect.width() > 0 and old_rect.height() > 0 and (r != old_rect):
                pt_data = self.model.get_point(ATTR_ROTATE_POINT, None)
                if pt_data is not None:
                    old_pivot_scene = QPointF(float(pt_data[0]), float(pt_data[1]))
                    old_local = self.mapFromScene(old_pivot_scene)
                    u = (old_local.x() - old_rect.left()) / old_rect.width()
                    v = (old_local.y() - old_rect.top()) / old_rect.height()
                    new_local = QPointF(r.left() + u * r.width(), r.top() + v * r.height())
                    new_pivot_scene = self.mapToScene(new_local)
                else:
                    new_pivot_scene = self.mapToScene(r.center())

                self.model.set_point(ATTR_ROTATE_POINT, new_pivot_scene.x(), new_pivot_scene.y())
                if self._rotate_modifier is not None:
                    self._rotate_modifier.center_pt = new_pivot_scene
                    self._rotate_modifier.refit()
                # Lưu ý: Không gọi update_transform_origin() trong từng frame kéo chuột co giãn
                # để giữ cố định điểm neo (anchor). update_transform_origin() được gọi trong end_resizing().

        self._layout_handles()
        self.notify_connections_changed()
        self.update()

    @property
    def width(self) -> float:
        return self._rect.width()

    @width.setter
    def width(self, val: float):
        self.set_custom_size(val, self.height)

    @property
    def height(self) -> float:
        return self._rect.height()

    @height.setter
    def height(self, val: float):
        self.set_custom_size(self.width, val)

    def set_custom_size(self, width: float, height: float):
        """Thiết lập kích thước tùy chỉnh với ràng buộc kích thước tối thiểu (Min Size)."""
        w = max(SHAPE_MIN_WIDTH, width)
        h = max(SHAPE_MIN_HEIGHT, height)
        self.setRect(QRectF(-w / 2, -h / 2, w, h))

    def get_label(self, pos: str = "top") -> str:
        """Lấy nội dung nhãn viền theo vị trí ('top', 'bottom', 'left', 'right')."""
        return self._labels.get(str(pos).lower(), "")

    def set_label(self, pos: str, text: str):
        """Thiết lập nội dung nhãn viền theo vị trí ('top', 'bottom', 'left', 'right')."""
        self._labels[str(pos).lower()] = str(text)
        self.update()

    def _layout_handles(self):
        """Định vị lại 8 điểm neo trên các biên của hình chữ nhật nội dung."""
        if not self.handles:
            return
        r = self.rect()
        for h in self.handles:
            h.update_handle_pos(r)

    def _update_handles_visibility(self):
        """Hiển thị điểm neo chỉ khi Widget được chọn và hỗ trợ co giãn."""
        show = self.is_resizable and self.isSelected()
        for h in self.handles:
            h.setVisible(show)

    def start_resizing(self, handle_pos: int, scene_pos: QPointF):
        """Bắt đầu kéo co giãn từ một điểm neo xác định."""
        self._active_handle_pos = handle_pos
        self._drag_start_rect = QRectF(self._rect)
        self._drag_start_pos = scene_pos

    def continue_resizing(self, handle_pos: int, scene_pos: QPointF):
        """Tính toán biến thiên chuột và áp dụng kích thước mới với ràng buộc tối thiểu."""
        if self._drag_start_rect is None or self._drag_start_pos is None:
            return

        # Tính toán biến thiên theo hệ tọa độ cục bộ của đối tượng để chuẩn xác ngay cả khi đã xoay
        local_start = self.mapFromScene(self._drag_start_pos)
        local_curr = self.mapFromScene(scene_pos)
        delta = local_curr - local_start
        dx = delta.x()
        dy = delta.y()

        r = QRectF(self._drag_start_rect)
        pos = handle_pos

        # Thay đổi cạnh trái
        if pos in (HandlePosition.TOP_LEFT, HandlePosition.LEFT, HandlePosition.BOTTOM_LEFT):
            new_left = self._drag_start_rect.left() + dx
            if self._drag_start_rect.right() - new_left >= SHAPE_MIN_WIDTH:
                r.setLeft(new_left)
            else:
                r.setLeft(self._drag_start_rect.right() - SHAPE_MIN_WIDTH)

        # Thay đổi cạnh phải
        if pos in (HandlePosition.TOP_RIGHT, HandlePosition.RIGHT, HandlePosition.BOTTOM_RIGHT):
            new_right = self._drag_start_rect.right() + dx
            if new_right - self._drag_start_rect.left() >= SHAPE_MIN_WIDTH:
                r.setRight(new_right)
            else:
                r.setRight(self._drag_start_rect.left() + SHAPE_MIN_WIDTH)

        # Thay đổi cạnh trên
        if pos in (HandlePosition.TOP_LEFT, HandlePosition.TOP, HandlePosition.TOP_RIGHT):
            new_top = self._drag_start_rect.top() + dy
            if self._drag_start_rect.bottom() - new_top >= SHAPE_MIN_HEIGHT:
                r.setTop(new_top)
            else:
                r.setTop(self._drag_start_rect.bottom() - SHAPE_MIN_HEIGHT)

        # Thay đổi cạnh dưới
        if pos in (HandlePosition.BOTTOM_LEFT, HandlePosition.BOTTOM, HandlePosition.BOTTOM_RIGHT):
            new_bottom = self._drag_start_rect.bottom() + dy
            if new_bottom - self._drag_start_rect.top() >= SHAPE_MIN_HEIGHT:
                r.setBottom(new_bottom)
            else:
                r.setBottom(self._drag_start_rect.top() + SHAPE_MIN_HEIGHT)

        self.setRect(r)

    def end_resizing(self):
        """Kết thúc thao tác kéo thả co giãn."""
        self._active_handle_pos = None
        self._drag_start_rect = None
        self._drag_start_pos = None
        self.update_transform_origin()

    @property
    def pixmap(self) -> QPixmap:
        """Nạp và cache ảnh QPixmap để vẽ hiệu năng cao."""
        if self._pixmap is None and self.icon_id:
            full_path = get_image_path(self.icon_id)
            self._pixmap = QPixmap(full_path)
        return self._pixmap

    def boundingRect(self) -> QRectF:
        """
        Khu vực bao quanh bao gồm nội dung, nhãn và lề cho các điểm neo Resize.
        Đảm bảo Qt không bị xé hình hay để lại bóng vệt mờ khi di chuyển.
        """
        if self.is_resizable:
            margin = RESIZE_HANDLE_SIZE + RESIZE_HANDLE_MARGIN + 4.0
            return self._rect.adjusted(-margin, -margin, margin, margin)
        else:
            w = max(self.ICON_WIDTH + self.PADDING * 2, WIDGET_MIN_WIDTH)
            h = self.ICON_HEIGHT + self.LABEL_HEIGHT + self.PADDING * 2
            return QRectF(-w / 2, -h / 2, w, h)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        """Vẽ Icon, nhãn tên và viền chọn (Selection Box) cho các Node chuẩn."""
        rect = self.boundingRect()

        # 1. Vẽ khung chọn khi được Click (Selection highlight)
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.5, Qt.PenStyle.DashLine))
            fill_color = QColor(COLOR_SELECTION_FILL)
            fill_color.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(fill_color))
            painter.drawRoundedRect(rect.adjusted(1, 1, -1, -1), 3, 3)

        # 2. Vẽ Icon ở nửa trên
        pm = self.pixmap
        cx = rect.center().x()
        from gui.widget.pm_widget import PMWidget
        if pm and not pm.isNull():
            icon_x = cx - pm.width() / 2
            icon_y = rect.top() + self.PADDING
            painter.drawPixmap(int(icon_x), int(icon_y), pm)
        elif isinstance(self, PMWidget):
            # Fallback nếu không có icon (chỉ dành cho Node mô hình Tab Model)
            painter.setPen(QPen(Qt.GlobalColor.black, 1))
            painter.setBrush(QBrush(QColor(COLOR_FALLBACK_GRAY)))
            painter.drawRect(int(cx - 12), int(rect.top() + self.PADDING), 24, 24)

        # 3. Vẽ nhãn tên (Label) ở nửa dưới (CHỈ vẽ cho Node mô hình Tab Model, không vẽ cho Tab Animation)
        if isinstance(self, PMWidget):
            painter.setPen(QPen(QColor(WIDGET_LABEL_COLOR)))
            font = QFont(WIDGET_LABEL_FONT_FAMILY, WIDGET_LABEL_FONT_SIZE, QFont.Weight.Bold)
            painter.setFont(font)
            text_rect = QRectF(rect.left(), rect.bottom() - self.LABEL_HEIGHT - 2,
                               rect.width(), self.LABEL_HEIGHT)
            painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, self.name)

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value):
        """Xử lý cập nhật điểm neo khi thay đổi vùng chọn và cập nhật đường liên kết khi di chuyển."""
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange:
            show = bool(value)
            if not show and self._rotate_modifier is not None:
                self.exit_rotate_mode()
            if self.is_resizable and self._rotate_modifier is None:
                for h in self.handles:
                    h.setVisible(show)
        elif change == QGraphicsItem.GraphicsItemChange.ItemSceneChange:
            # Widget đang bị gỡ khỏi Scene (value is None) -> Dọn dẹp RotateModifier ngay lập tức
            if value is None and self._rotate_modifier is not None:
                self.exit_rotate_mode()
        elif change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            new_pos = value
            old_pos = self.pos()
            dx = new_pos.x() - old_pos.x()
            dy = new_pos.y() - old_pos.y()

            # 1. Cập nhật x, y và dời RotatePoint theo AlternMoveTransformCommand của Java JPAKMA
            if hasattr(self, "model") and self.model:
                self.model.put("x", new_pos.x())
                self.model.put("y", new_pos.y())
                if not getattr(self, "_ignore_rotate_point_shift", False):
                    pt = self.model.get_point(ATTR_ROTATE_POINT, None)
                    if pt is not None:
                        self.model.set_point(ATTR_ROTATE_POINT, float(pt[0]) + dx, float(pt[1]) + dy)

            # 2. Dời các điểm của RotateModifier theo thời gian thực nếu đang mở
            if self._rotate_modifier is not None:
                if not getattr(self, "_ignore_rotate_point_shift", False):
                    self._rotate_modifier.center_pt += QPointF(dx, dy)
                    self._rotate_modifier.hand_pt += QPointF(dx, dy)
                    self._rotate_modifier.prepareGeometryChange()
                    self._rotate_modifier.update()

            if self.scene():
                self.notify_connections_changed()
            return new_pos

        return super().itemChange(change, value)

    def notify_connections_changed(self):
        """Thông báo cho toàn bộ các đường dây kết nối vẽ lại theo tọa độ mới."""
        for arrow in self.connected_arrows:
            arrow.update_position()

    def add_arrow(self, arrow):
        """Đăng ký một mũi tên kết nối."""
        if arrow not in self.connected_arrows:
            self.connected_arrows.append(arrow)

    def remove_arrow(self, arrow):
        """Hủy đăng ký mũi tên khi bị xóa."""
        if arrow in self.connected_arrows:
            self.connected_arrows.remove(arrow)

    def mouseDoubleClickEvent(self, event):
        """Sự kiện nhấp đúp chuột -> Mở hộp thoại Properties."""
        self.open_properties_dialog()
        super().mouseDoubleClickEvent(event)

    def create_property_dialog(self, parent=None):
        """Ánh xạ từ Widget.createPropertyDialog() của Java JPAKMA.
        Cung cấp hộp thoại thuộc tính chuẩn (OrtSheet + FarbSheet) làm fallback cho mọi Widget."""
        if not hasattr(self, "model") or not self.model:
            return None
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet

        pd = PropertyDialog(self.model, parent=parent)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        return pd


    def update_from_model(self):
        """Cập nhật lại hình học và màu sắc của Widget từ WidgetModel sau khi lưu PropertyDialog."""
        if hasattr(self, "model") and self.model:
            # 1. Cập nhật vị trí
            x = self.model.get("x", None)
            y = self.model.get("y", None)
            if x is not None and y is not None:
                try:
                    self.setPos(float(x), float(y))
                except (ValueError, TypeError):
                    pass

            # 2. Cập nhật kích thước
            w = self.model.get("width", None)
            h = self.model.get("height", None)
            if w is not None and h is not None:
                try:
                    fw, fh = float(w), float(h)
                    self._rect = QRectF(-fw / 2, -fh / 2, fw, fh)
                    self._layout_handles()
                except (ValueError, TypeError):
                    pass

            # 3. Cập nhật màu sắc nếu có thuộc tính fill_color
            c = self.model.get_color("color", None)
            if c and hasattr(self, "fill_color"):
                self.fill_color = c

            # 4. Cập nhật màu viền nếu có thuộc tính border_color
            bc = self.model.get_color("bordercolor", None)
            if bc and hasattr(self, "border_color"):
                self.border_color = bc

            # 5. Cập nhật góc quay nếu là đối tượng hỗ trợ xoay
            if getattr(self, "is_rotatable", False) or self.model.contains(ATTR_ANGLE):
                ang = float(self.model.get_double(ATTR_ANGLE, 0.0))
                self.set_angle_rad(ang)

            self.update()

    def apply_simulation_step(self, t: float, variables: Optional[dict] = None):
        """
        Cập nhật trạng thái động học của Widget theo thời gian thực (Bước 4.7 - Dynamic Animation Binding).
        Đánh giá các biểu thức x_term, y_term, angle_term, width_term, height_term, value_term.
        """
        from util.math_util import eval_math_term, eval_point_term

        ctx = dict(variables) if variables else {}
        ctx["t"] = t

        if not hasattr(self, "model") or not self.model:
            return

        # 1. Đánh giá vị trí (x_term, y_term)
        x_term = self.model.get("x_term") or self.model.get("x-term")
        y_term = self.model.get("y_term") or self.model.get("y-term")

        cur_x = self.x()
        cur_y = self.y()
        updated_pos = False

        if x_term:
            new_x = eval_math_term(str(x_term), ctx)
            if new_x is not None:
                cur_x = new_x
                updated_pos = True

        if y_term:
            new_y = eval_math_term(str(y_term), ctx)
            if new_y is not None:
                cur_y = new_y
                updated_pos = True

        if updated_pos:
            self.setPos(cur_x, cur_y)

        # 2. Đánh giá góc quay (angle_term / phi_term)
        ang_term = self.model.get("angle_term") or self.model.get("angle-term") or self.model.get("phi_term")
        if ang_term and (getattr(self, "is_rotatable", False) or hasattr(self, "set_angle_rad")):
            new_ang = eval_math_term(str(ang_term), ctx)
            if new_ang is not None:
                self.set_angle_rad(new_ang)

        # 3. Đánh giá kích thước (width_term, height_term)
        w_term = self.model.get("width_term") or self.model.get("width-term")
        h_term = self.model.get("height_term") or self.model.get("height-term")
        if w_term or h_term:
            cur_w = self._rect.width()
            cur_h = self._rect.height()
            if w_term:
                nw = eval_math_term(str(w_term), ctx)
                if nw is not None and nw > 1.0:
                    cur_w = nw
            if h_term:
                nh = eval_math_term(str(h_term), ctx)
                if nh is not None and nh > 1.0:
                    cur_h = nh
            self.setRect(QRectF(-cur_w / 2, -cur_h / 2, cur_w, cur_h))

        # 4. Đánh giá giá trị đo (value_term) cho các thiết bị đo hoặc thanh trượt
        val_term = self.model.get("value_term") or self.model.get("value-term") or self.model.get("valueterm")
        if val_term and hasattr(self, "set_value"):
            new_val = eval_math_term(str(val_term), ctx)
            if new_val is not None:
                self.set_value(new_val)

        # 5. Nếu là GraphWidget: Cập nhật các đường cong có term_x_func, term_y_func
        if hasattr(self, "curves") and hasattr(self, "add_point"):
            for idx, curve in enumerate(self.curves):
                px = eval_math_term(curve.term_x_func, ctx) if curve.term_x_func else t
                py = eval_math_term(curve.term_y_func, ctx) if curve.term_y_func else None
                if px is not None and py is not None:
                    self.add_point(idx, px, py)

        self.update()

    def open_properties_dialog(self):
        """Mở hộp thoại thuộc tính chuyên biệt cho Widget."""
        parent_view = None
        if self.scene() and self.scene().views():
            parent_view = self.scene().views()[0]

        # 1. Ưu tiên mở qua DIALOG_CLASS chuyên biệt (cho các khối PMWidget thuộc Tab Model)
        dialog_cls = getattr(self, "DIALOG_CLASS", None)
        if dialog_cls:
            dlg = dialog_cls(self, parent=parent_view)
            dlg.exec()
            return

        # 2. Hoặc mở qua create_property_dialog() (PropertyDialog đa tab cho Animation Widgets)
        pd = self.create_property_dialog(parent=parent_view)
        if pd:
            if pd.exec():
                self.update_from_model()
            return
        else:
            print(f"[Widget] Chưa có hộp thoại thuộc tính cho: {self.name}")


    def enter_rotate_mode(self):
        """Kích hoạt chế độ xoay đối tượng 360 độ qua RotateModifier (Ánh xạ từ RotateWidgetAction.java)."""
        if not self.scene():
            return
        if self._rotate_modifier is None:
            from gui.widget.rotate_modifier import RotateModifier
            self._rotate_modifier = RotateModifier(self)
            self.scene().addItem(self._rotate_modifier)
        else:
            self._rotate_modifier.refit_all()
        self.update_transform_origin()
        # Ẩn 8 điểm neo co giãn tạm thời trong khi đang xoay
        for h in self.handles:
            h.setVisible(False)
        self.update()

    def exit_rotate_mode(self):
        """Thoát chế độ xoay và hoàn trả lại các điểm neo ban đầu."""
        if self._rotate_modifier is not None:
            mod = self._rotate_modifier
            self._rotate_modifier = None
            sc = self.scene() or (mod.scene() if hasattr(mod, "scene") else None)
            if sc and mod in sc.items():
                sc.removeItem(mod)
        if self.isSelected() and self.is_resizable:
            for h in self.handles:
                h.setVisible(True)
        self.update()

    def update_transform_origin(self):
        """
        Tính toán và cố định transformOriginPoint theo tâm xoay ATTR_ROTATE_POINT.
        Có bù trừ pos để widget tuyệt đối không bị giật/nhảy vị trí trên Scene khi rotation != 0.
        """
        pivot_scene = self.get_rotate_point()
        local_pivot = self.mapFromScene(pivot_scene)
        old_origin = self.transformOriginPoint()

        if (local_pivot - old_origin).manhattanLength() < 1e-4:
            return

        if abs(self.rotation()) > 1e-4:
            ref_before = self.mapToScene(QPointF(0.0, 0.0))
            self.setTransformOriginPoint(local_pivot)
            ref_after = self.mapToScene(QPointF(0.0, 0.0))
            shift = ref_after - ref_before
            if shift.manhattanLength() > 1e-4:
                self._ignore_rotate_point_shift = True
                try:
                    self.setPos(self.pos() - shift)
                finally:
                    self._ignore_rotate_point_shift = False
        else:
            self.setTransformOriginPoint(local_pivot)

    def set_angle_rad(self, angle_rad: float):
        """Thiết lập góc quay theo Radian sử dụng cơ chế transform gốc của Qt."""
        self.prepareGeometryChange()
        if hasattr(self, "model") and self.model:
            self.model.set_double(ATTR_ANGLE, angle_rad)

        self.setRotation(math.degrees(angle_rad))
        self.update()

    def get_rotate_point(self) -> QPointF:
        """Lấy tâm xoay theo tọa độ Scene (không gọi sceneBoundingRect để tránh đệ quy)."""
        if hasattr(self, "model") and self.model:
            pt = self.model.get_point(ATTR_ROTATE_POINT, None)
            if pt is not None:
                return QPointF(float(pt[0]), float(pt[1]))
        if hasattr(self, "rect"):
            return self.mapToScene(self.rect().center())
        return self.scenePos()

    def get_angle(self) -> float:
        """Lấy góc quay hiện tại theo Radian."""
        if hasattr(self, "model") and self.model:
            return float(self.model.get_double(ATTR_ANGLE, 0.0))
        return 0.0

    def update_rotation(self):
        """Cập nhật hiển thị khi góc quay hoặc tâm quay thay đổi."""
        self.update_transform_origin()
        self.set_angle_rad(self.get_angle())

    def contextMenuEvent(self, event):
        """Menu ngữ cảnh khi nhấp chuột phải vào Widget (Ánh xạ getContextMenu() từ Java)."""
        menu = QMenu()
        act_props = menu.addAction(MENU_PROPERTIES)

        # Tính năng Rotate cho các Widget đồ họa / Shape biến đổi (Ánh xạ từ TransformWidgetBase trong Java)
        # Nhóm 1 tương tác (InteractiveWidgetBase: Button, Choice, Option, Scrollbar, Touchpad, EditField) không có xoay
        act_rot = None
        if getattr(self, "is_rotatable", False):
            if self._rotate_modifier is not None:
                act_rot = menu.addAction("Exit Rotate")
            else:
                act_rot = menu.addAction(MENU_ROTATE)

        menu.addSeparator()
        act_del = menu.addAction(MENU_DELETE)

        chosen = menu.exec(event.screenPos())
        if chosen == act_props:
            self.open_properties_dialog()
        elif act_rot and chosen == act_rot:
            if self._rotate_modifier is not None:
                self.exit_rotate_mode()
            else:
                self.enter_rotate_mode()
        elif chosen == act_del:
            self.exit_rotate_mode()
            if self.scene() and hasattr(self.scene(), "delete_selected"):
                self.setSelected(True)
                self.scene().delete_selected()
        event.accept()

    def set_design_mode(self, design: bool):
        """Thiết lập chế độ thiết kế / tương tác (Ánh xạ 1:1 từ setDesignMode trong Widget.java)."""
        self.is_design_mode = bool(design)
