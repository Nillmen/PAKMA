"""
Ánh xạ từ PylonWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Chốt bẻ góc đường nối - Điểm trung gian (Waypoint) cho phép người dùng bẻ gấp khúc đường nối mũi tên
để luồn lách qua các khối khác trên sơ đồ vật lý.
"""
from typing import TYPE_CHECKING
from PyQt6.QtWidgets import QGraphicsItem, QMenu
from PyQt6.QtCore import QPointF, QRectF
from PyQt6.QtGui import QPen, QColor, QPainter

from util.constants import (
    PYLON_SIZE, PYLON_COLOR_FILL, PYLON_COLOR_BORDER,
    PYLON_COLOR_SELECTED, PYLON_COLOR_HOVER,
    MENU_Z_ORDER, ACTION_BRING_TO_FRONT, ACTION_SEND_TO_BACK, ACTION_DELETE
)
from util.i18n import tr

if TYPE_CHECKING:
    from gui.widget.connection_widget import ConnectionWidget


class PylonWidget(QGraphicsItem):
    """
    Chốt bẻ góc đường nối (Ánh xạ chuẩn 1:1 từ PylonWidget.java).
    Điểm trung gian (Waypoint) cho phép người dùng bẻ gấp khúc đường nối mũi tên
    để luồn lách qua các khối khác trên sơ đồ vật lý.
    """
    def __init__(self, connection: "ConnectionWidget", pos: QPointF, parent=None):
        super().__init__(parent)
        self.connection = connection
        self.setPos(pos)
        self.setZValue(10)  # Nằm trên đường nối
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setAcceptHoverEvents(True)
        self._is_hovered = False

    def boundingRect(self) -> QRectF:
        s = PYLON_SIZE
        return QRectF(-s / 2 - 2, -s / 2 - 2, s + 4, s + 4)

    def paint(self, painter: QPainter, option, widget=None):
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        s = PYLON_SIZE
        rect = QRectF(-s / 2, -s / 2, s, s)

        # Nền chốt
        painter.fillRect(rect, QColor(PYLON_COLOR_FILL))

        # Viền chốt
        if self.isSelected():
            pen = QPen(QColor(PYLON_COLOR_SELECTED), 1.5)
        elif self._is_hovered:
            pen = QPen(QColor(PYLON_COLOR_HOVER), 1.5)
        else:
            pen = QPen(QColor(PYLON_COLOR_BORDER), 1.0)
        painter.setPen(pen)
        painter.drawRect(rect)

    def hoverEnterEvent(self, event):
        self._is_hovered = True
        self.update()
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self._is_hovered = False
        self.update()
        super().hoverLeaveEvent(event)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange and self.scene():
            # Khi chốt di chuyển, cập nhật đường vẽ của ConnectionWidget ngay lập tức
            if self.connection:
                self.connection.update_position()
        return super().itemChange(change, value)

    def contextMenuEvent(self, event):
        menu = QMenu()
        remove_action = menu.addAction(tr("menu.remove_pylon", "Remove pylon"))
        menu.addSeparator()
        sub_z = menu.addMenu(tr("menu.z_order", MENU_Z_ORDER))
        act_front = sub_z.addAction(tr("action.bring_to_front", ACTION_BRING_TO_FRONT))
        act_front.triggered.connect(self.move_to_front)
        act_back = sub_z.addAction(tr("action.send_to_back", ACTION_SEND_TO_BACK))
        act_back.triggered.connect(self.move_to_back)
        menu.addSeparator()
        act_del = menu.addAction(tr("action.delete", ACTION_DELETE))

        action = menu.exec(event.screenPos())
        if (action == remove_action or action == act_del) and self.connection:
            self.connection.remove_pylon(self)
        event.accept()

    def remove_self(self):
        """Xóa chốt khỏi Scene."""
        if self.scene():
            self.scene().removeItem(self)
