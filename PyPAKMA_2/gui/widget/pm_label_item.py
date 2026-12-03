"""
Ánh xạ từ LabeledWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Nhãn tên thông minh có thể di chuyển tự do (Smart Draggable Label - PMLabelItem).
Kế thừa QGraphicsItem, là đối tượng con (child) của PMWidget:
  - Bám dính tự động theo khối cha khi khối cha di chuyển.
  - Cho phép nhấp chọn và kéo rê tự do tới bất kỳ vị trí nào quanh khối cha để né dây nối.
  - Khi được chọn hoặc rê chuột (hover), vẽ một đường gióng nét đứt (Tether/Leader Line)
    nối từ nhãn về mép viền của khối cha (Boundary Clipping).
  - Tự động đo đạc độ dài tên bằng QFontMetrics và vẽ badge nền bo góc tinh tế.
"""
import math
from typing import Optional, TYPE_CHECKING
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget, QGraphicsItem, QMenu
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont, QFontMetrics
)

from util.constants import (
    LABEL_FONT_FAMILY, LABEL_FONT_SIZE, LABEL_COLOR_TEXT,
    LABEL_COLOR_BG, LABEL_COLOR_BORDER, LABEL_COLOR_SELECTED,
    LABEL_TETHER_COLOR, COLOR_PM_LABEL_BG, COLOR_PM_LABEL_BORDER,
    MENU_PROPERTIES
)
from util.i18n import tr

if TYPE_CHECKING:
    from gui.widget.pm_widget import PMWidget


class PMLabelItem(QGraphicsItem):
    """
    Nhãn tên thông minh có thể di chuyển tự do (Smart Draggable Label).
    Kế thừa QGraphicsItem, là đối tượng con (child) của PMWidget.
    """
    def __init__(self, parent_pm_widget: "PMWidget", text: str = "", default_offset: QPointF = QPointF(0, 28)):
        super().__init__(parent=parent_pm_widget)
        self.parent_widget = parent_pm_widget
        self._text = text
        self.setPos(default_offset)
        self.setZValue(20)  # Nằm trên khối cha và đường nối

        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setAcceptHoverEvents(True)
        self._is_hovered = False
        self._dragging_label = False
        self._update_hover_cursor()

    def _is_inside_parent(self) -> bool:
        """Nhãn đang nằm lọt trong thân khối cha (vd PMConstant, PMFunction mặc định)."""
        if math.hypot(self.pos().x(), self.pos().y()) < 12.0:
            return True
        if self.parent_widget is not None and callable(getattr(self.parent_widget, "rect", None)):
            return self.parent_widget.rect().contains(self.pos())
        return False

    def _update_hover_cursor(self, modifiers=Qt.KeyboardModifier.NoModifier):
        if self._is_inside_parent() and not (modifiers & Qt.KeyboardModifier.AltModifier):
            self.setCursor(Qt.CursorShape.ArrowCursor)
        else:
            self.setCursor(Qt.CursorShape.OpenHandCursor)

    def text(self) -> str:
        return self._text

    def set_text(self, text: str):
        self.prepareGeometryChange()
        self._text = text
        self.update()

    def _get_font(self) -> QFont:
        return QFont(LABEL_FONT_FAMILY, LABEL_FONT_SIZE, QFont.Weight.Bold)

    def boundingRect(self) -> QRectF:
        font = self._get_font()
        fm = QFontMetrics(font)
        text_width = fm.horizontalAdvance(self._text) if self._text else 20
        text_height = fm.height()
        pad_x = 6.0
        pad_y = 2.0
        w = text_width + pad_x * 2
        h = text_height + pad_y * 2
        badge_rect = QRectF(-w / 2, -h / 2, w, h)

        if (self.isSelected() or self._is_hovered) and self.parent_widget:
            boundary_in_parent = self.parent_widget.get_boundary_point(self.scenePos())
            boundary_in_label = boundary_in_parent - self.pos()
            tether_rect = QRectF(QPointF(0, 0), boundary_in_label).normalized()
            return badge_rect.united(tether_rect).adjusted(-4, -4, 4, 4)

        return badge_rect.adjusted(-2, -2, 2, 2)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        font = self._get_font()
        fm = QFontMetrics(font)
        text_width = fm.horizontalAdvance(self._text) if self._text else 20
        text_height = fm.height()
        pad_x = 6.0
        pad_y = 2.0
        w = text_width + pad_x * 2
        h = text_height + pad_y * 2
        badge_rect = QRectF(-w / 2, -h / 2, w, h)

        is_inside = self._is_inside_parent()

        # 1. Vẽ đường gióng nét đứt (Tether line) khi được chọn hoặc hover (và không nằm trong tâm khối)
        if (self.isSelected() or self._is_hovered) and not is_inside and self.parent_widget:
            boundary_in_parent = self.parent_widget.get_boundary_point(self.scenePos())
            boundary_in_label = boundary_in_parent - self.pos()

            # Vẽ đường nét đứt
            pen_tether = QPen(QColor(LABEL_TETHER_COLOR), 1.2, Qt.PenStyle.DashLine)
            painter.setPen(pen_tether)
            painter.drawLine(QPointF(0, 0), boundary_in_label)

            # Điểm neo nhỏ tại mép khối cha
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor(LABEL_COLOR_SELECTED)))
            painter.drawEllipse(boundary_in_label, 2.5, 2.5)

        # 2. Vẽ badge nền nhãn hoặc vẽ chữ trực tiếp
        if is_inside and not self.isSelected() and not self._is_hovered:
            painter.setFont(font)
            painter.setPen(QPen(QColor(LABEL_COLOR_TEXT)))
            painter.drawText(badge_rect, Qt.AlignmentFlag.AlignCenter, self._text)
        else:
            if self.isSelected():
                border_pen = QPen(QColor(LABEL_COLOR_SELECTED), 1.5)
                bg_brush = QBrush(QColor(COLOR_PM_LABEL_BG))
            elif self._is_hovered:
                border_pen = QPen(QColor(COLOR_PM_LABEL_BORDER), 1.2)
                bg_brush = QBrush(QColor(LABEL_COLOR_BG))
            else:
                border_pen = QPen(QColor(LABEL_COLOR_BORDER), 1.0)
                bg_brush = QBrush(QColor(LABEL_COLOR_BG))

            painter.setPen(border_pen)
            painter.setBrush(bg_brush)
            painter.drawRoundedRect(badge_rect, 4.0, 4.0)

            painter.setFont(font)
            painter.setPen(QPen(QColor(LABEL_COLOR_TEXT)))
            painter.drawText(badge_rect, Qt.AlignmentFlag.AlignCenter, self._text)

        painter.restore()

    def hoverEnterEvent(self, event):
        self._is_hovered = True
        self._update_hover_cursor(event.modifiers())
        self.prepareGeometryChange()
        self.update()
        super().hoverEnterEvent(event)

    def hoverMoveEvent(self, event):
        self._update_hover_cursor(event.modifiers())
        super().hoverMoveEvent(event)

    def hoverLeaveEvent(self, event):
        self._is_hovered = False
        self.prepareGeometryChange()
        self.update()
        super().hoverLeaveEvent(event)

    def mousePressEvent(self, event):
        # Khi nhãn nằm trong thân khối (PMConstant/PMFunction), kéo chuột trái bình thường
        # sẽ nhường sự kiện cho khối cha để kéo cả khối; giữ Alt để tách kéo riêng nhãn.
        if (
            event.button() == Qt.MouseButton.LeftButton
            and self._is_inside_parent()
            and not (event.modifiers() & Qt.KeyboardModifier.AltModifier)
        ):
            self._dragging_label = False
            event.ignore()
            return
        self._dragging_label = True
        self.setCursor(Qt.CursorShape.ClosedHandCursor)
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        self._dragging_label = False
        self._update_hover_cursor(event.modifiers())
        super().mouseReleaseEvent(event)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            self.prepareGeometryChange()
            if self.parent_widget:
                self.parent_widget.label_pos = value
        elif change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange:
            self.prepareGeometryChange()
        return super().itemChange(change, value)

    def mouseDoubleClickEvent(self, event):
        """Nhấp đúp chuột vào nhãn sẽ mở hộp thoại thuộc tính của khối cha."""
        if hasattr(self.parent_widget, "open_properties_dialog"):
            self.parent_widget.open_properties_dialog()
        event.accept()

    def contextMenuEvent(self, event):
        """Menu ngữ cảnh trên nhãn: Đặt lại vị trí gốc hoặc mở Properties."""
        menu = QMenu()
        act_reset = menu.addAction(tr("menu.reset_label_position", "Reset label position"))
        menu.addSeparator()
        act_props = menu.addAction(tr("menu.properties", MENU_PROPERTIES))
        action = menu.exec(event.screenPos())
        if action == act_reset and self.parent_widget:
            self.setPos(self.parent_widget.get_default_label_offset())
        elif action == act_props and hasattr(self.parent_widget, "open_properties_dialog"):
            self.parent_widget.open_properties_dialog()
        event.accept()
