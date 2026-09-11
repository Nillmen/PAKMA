"""
Hộp chọn vùng chữ nhật đàn hồi nét đứt (Marquee Selection Box) trên Canvas.
Ánh xạ chuẩn theo cơ chế chọn vùng của Java JPAKMA.
"""
from PyQt6.QtWidgets import QGraphicsRectItem, QGraphicsItem
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPen, QBrush, QColor
from util.constants import (
    COLOR_SELECTION_BOX_FILL, COLOR_SELECTION_BOX_BORDER, SELECTION_BOX_ALPHA
)


class MarqueeSelectionBox(QGraphicsRectItem):
    """
    Khung chọn vùng chữ nhật đàn hồi viền nét đứt khi kéo rê chuột trên vùng trống Canvas.
    Tự động bao bọc và chọn đồng loạt các đối tượng đồ họa bên trong hoặc cắt qua vùng chọn.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setZValue(1000)  # Luôn hiển thị trên cùng trong lúc kéo chọn

        pen = QPen(QColor(COLOR_SELECTION_BOX_BORDER), 1.0, Qt.PenStyle.DashLine)
        fill_color = QColor(COLOR_SELECTION_BOX_FILL)
        fill_color.setAlpha(SELECTION_BOX_ALPHA)
        brush = QBrush(fill_color)

        self.setPen(pen)
        self.setBrush(brush)

    def update_bounds(self, start_pos: QPointF, current_pos: QPointF):
        """Cập nhật hình chữ nhật chuẩn hóa giữa điểm bắt đầu và điểm chuột hiện tại."""
        rect = QRectF(start_pos, current_pos).normalized()
        self.setRect(rect)

    def select_items_in_scene(self, scene, mode: Qt.ItemSelectionMode = Qt.ItemSelectionMode.IntersectsItemShape):
        """Chọn các đối tượng trong Scene nằm trong hoặc cắt qua hình chữ nhật của hộp chọn."""
        if not scene:
            return []

        rect = self.rect()
        # Bỏ qua nếu hộp chọn quá nhỏ (ví dụ chỉ vừa click chuột < 3px)
        if rect.width() < 3 and rect.height() < 3:
            return []

        items = scene.items(rect, mode)
        selected_widgets = []

        from gui.widget.widget import Widget
        for item in items:
            if item == self:
                continue
            curr = item
            while curr and not isinstance(curr, Widget):
                curr = curr.parentItem()
            if isinstance(curr, Widget) and curr not in selected_widgets:
                selected_widgets.append(curr)

        return selected_widgets
