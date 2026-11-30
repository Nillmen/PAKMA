# -*- coding: utf-8 -*-
"""Nhãn tên đối tượng nổi trên Canvas (Show element names).

Thay thế việc vẽ trực tiếp trong WidgetPanel.drawForeground() vốn gây để lại
vết hằn (ghosting) khi kéo vật, không kéo thả được và không có đường nối:
- Là QGraphicsItem độc lập (_is_modifier=True) với boundingRect() bao trọn
  cả hộp nhãn lẫn đường gạch nối (leader line) -> 0 vết hằn trên workspace.
- Hỗ trợ kéo thả tự do vị trí nhãn (ghi nhớ độ lệch tương đối theo vật);
  nhấp đúp chuột để đưa nhãn về vị trí mặc định phía trên vật.
- Khi ấn vào, di chuột qua hoặc kéo nhãn ra xa vật: vẽ đường gạch nét đứt
  ánh trực tiếp vào tâm/thân đối tượng sở hữu để nhận diện rõ ràng.
"""
from typing import Optional

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QBrush, QColor, QFont, QFontMetricsF, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget

from util.constants import (
    NAME_TAG_PAD_X, NAME_TAG_PAD_Y, NAME_TAG_CORNER_RADIUS, NAME_TAG_DEFAULT_GAP,
    NAME_TAG_DOT_RADIUS_ACTIVE, NAME_TAG_DOT_RADIUS_IDLE, NAME_TAG_Z_VALUE,
    NAME_TAG_FONT_SIZE, NAME_TAG_LEADER_WIDTH_ACTIVE, NAME_TAG_LEADER_WIDTH_IDLE,
    NAME_TAG_LEADER_IDLE_ALPHA,
    COLOR_NAME_TAG_ACCENT, COLOR_NAME_TAG_ACTIVE_BG, COLOR_NAME_TAG_WHITE,
    COLOR_NAME_TAG_IDLE_BG, COLOR_NAME_TAG_IDLE_BORDER,
)


class ElementNameTagItem(QGraphicsItem):
    """Hộp nhãn tên nổi kéo-thả được, có đường gạch nét đứt nối vào đối tượng chủ."""

    _is_modifier = True
    _is_name_tag = True

    def __init__(self, owner):
        super().__init__(None)
        self.owner = owner
        self._pressed = False
        self._hovered = False
        self._syncing = False
        self._drag_start_scene: Optional[QPointF] = None
        self._drag_start_pos: Optional[QPointF] = None
        self._text = ""
        self._pill_rect = QRectF(-20.0, -10.0, 40.0, 20.0)

        # KHÔNG bật ItemIsMovable của Qt: QGraphicsItem::mouseMoveEvent mặc định
        # sẽ kéo theo TẤT CẢ widget đang được chọn trong scene khi kéo nhãn!
        # Thay vào đó, tự xử lý kéo riêng nhãn trong mousePress/Move/Release.
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setAcceptHoverEvents(True)
        self.setZValue(NAME_TAG_Z_VALUE)
        self.setCursor(Qt.CursorShape.OpenHandCursor)

        saved_off = getattr(owner, "_name_tag_offset", None)
        if isinstance(saved_off, QPointF):
            self._offset = QPointF(saved_off)
        else:
            self._offset = self.default_offset()

        self.sync_from_owner()

    # ------------------------------------------------------------------ hình học
    def _owner_visual_bounds_scene(self) -> QRectF:
        """Hộp bao hiển thị thực tế của đối tượng chủ theo tọa độ Scene."""
        owner = self.owner
        if owner is None:
            return QRectF()
        if hasattr(owner, "p_from") and hasattr(owner, "p_to"):
            p1 = owner.mapToScene(owner.p_from)
            p2 = owner.mapToScene(owner.p_to)
            return QRectF(p1, p2).normalized()
        if hasattr(owner, "rect") and callable(owner.rect):
            return owner.mapRectToScene(owner.rect())
        return owner.mapRectToScene(owner.boundingRect())

    def owner_anchor_scene(self) -> QPointF:
        """Điểm neo trên đối tượng chủ nơi đường gạch nối (leader line) chỉ vào."""
        owner = self.owner
        if owner is None:
            return QPointF()
        if hasattr(owner, "p_from") and hasattr(owner, "p_to"):
            p1 = owner.mapToScene(owner.p_from)
            p2 = owner.mapToScene(owner.p_to)
            return QPointF((p1.x() + p2.x()) * 0.5, (p1.y() + p2.y()) * 0.5)
        if hasattr(owner, "rect") and callable(owner.rect):
            return owner.mapToScene(owner.rect().center())
        return owner.scenePos()

    def default_offset(self) -> QPointF:
        """Độ lệch mặc định từ tâm đối tượng lên ngay phía trên mép trên của nó."""
        bounds = self._owner_visual_bounds_scene()
        anchor = self.owner_anchor_scene()
        return QPointF(
            bounds.center().x() - anchor.x(),
            (bounds.top() - NAME_TAG_DEFAULT_GAP) - anchor.y(),
        )

    def is_moved(self) -> bool:
        """True nếu người dùng đã kéo nhãn lệch khỏi vị trí mặc định."""
        delta = self._offset - self.default_offset()
        return delta.manhattanLength() > 2.0

    def _font(self) -> QFont:
        f = QFont()
        f.setPointSize(NAME_TAG_FONT_SIZE)
        f.setBold(True)
        return f

    def _refresh_metrics(self):
        name = (getattr(self.owner, "name", "") or "").strip() if self.owner is not None else ""
        if name == self._text and not self._pill_rect.isEmpty():
            return
        self._text = name
        fm = QFontMetricsF(self._font())
        w = max(24.0, fm.horizontalAdvance(name) + 2.0 * NAME_TAG_PAD_X)
        h = max(16.0, fm.height() + 2.0 * NAME_TAG_PAD_Y)
        self._pill_rect = QRectF(-w / 2.0, -h / 2.0, w, h)

    def sync_from_owner(self):
        """Cập nhật tên, kích thước và vị trí nhãn theo đối tượng chủ (không gây vết hằn)."""
        if self.owner is None:
            return
        self.prepareGeometryChange()
        self._refresh_metrics()
        saved_off = getattr(self.owner, "_name_tag_offset", None)
        if isinstance(saved_off, QPointF):
            self._offset = QPointF(saved_off)
        else:
            self._offset = self.default_offset()
        target_pos = self.owner_anchor_scene() + self._offset
        self._syncing = True
        try:
            if (self.pos() - target_pos).manhattanLength() > 1e-6:
                self.setPos(target_pos)
        finally:
            self._syncing = False
        self.update()

    def reset_position(self):
        """Đưa nhãn về vị trí mặc định ngay phía trên đối tượng chủ."""
        if self.owner is not None:
            self.owner._name_tag_offset = None
        self._offset = self.default_offset()
        self.sync_from_owner()

    def should_draw_leader(self) -> bool:
        """Hiện đường gạch nối khi đang ấn, di chuột qua hoặc đã kéo nhãn ra khỏi vị trí mặc định."""
        return self._pressed or self._hovered or self.is_moved()

    def _anchor_local(self) -> QPointF:
        return self.mapFromScene(self.owner_anchor_scene())

    def _leader_start_local(self, target_local: QPointF) -> QPointF:
        """Điểm xuất phát trên biên hộp nhãn hướng về đối tượng chủ."""
        dx, dy = target_local.x(), target_local.y()
        if abs(dx) < 1e-6 and abs(dy) < 1e-6:
            return QPointF(0.0, 0.0)
        hw = self._pill_rect.width() / 2.0
        hh = self._pill_rect.height() / 2.0
        sx = hw / abs(dx) if abs(dx) > 1e-6 else float("inf")
        sy = hh / abs(dy) if abs(dy) > 1e-6 else float("inf")
        t = min(sx, sy, 1.0)
        return QPointF(dx * t, dy * t)

    def boundingRect(self) -> QRectF:
        rect = QRectF(self._pill_rect)
        margin = NAME_TAG_DOT_RADIUS_ACTIVE + 4.0
        if self.owner is not None:
            # Luôn bao trọn điểm neo của vật chủ để Qt dọn sạch hoàn toàn đường gạch nối (0 ghosting).
            # Lưu ý: không dùng QRectF(anc, anc) vì width=height=0 (isEmpty) bị QRectF.united() bỏ qua!
            anc = self._anchor_local()
            left = min(rect.left(), anc.x())
            top = min(rect.top(), anc.y())
            right = max(rect.right(), anc.x())
            bottom = max(rect.bottom(), anc.y())
            rect = QRectF(left, top, right - left, bottom - top)
        return rect.adjusted(-margin, -margin, margin, margin)

    def shape(self) -> QPainterPath:
        """Chỉ vùng hộp nhãn nhận thao tác chuột — không che các vật nằm dưới đường nối."""
        path = QPainterPath()
        path.addRoundedRect(self._pill_rect, NAME_TAG_CORNER_RADIUS, NAME_TAG_CORNER_RADIUS)
        return path

    # ------------------------------------------------------------------ vẽ
    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem,
              widget: Optional[QWidget] = None):
        if not self._text:
            return
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        from util.app_settings import AppSettings, DEFAULT_ELEMENT_NAME_COLOR
        try:
            name_col = QColor(AppSettings.get_instance().element_name_color())
        except Exception:
            name_col = QColor(DEFAULT_ELEMENT_NAME_COLOR)

        active = self._pressed or self._hovered
        accent = QColor(COLOR_NAME_TAG_ACCENT)

        # 1. Đường gạch nét đứt ánh vào đối tượng chủ
        if self.should_draw_leader() and self.owner is not None:
            target = self._anchor_local()
            start = self._leader_start_local(target)
            if (target - start).manhattanLength() > 2.0:
                if active:
                    line_col = accent
                    line_w = NAME_TAG_LEADER_WIDTH_ACTIVE
                    dot_r = NAME_TAG_DOT_RADIUS_ACTIVE
                else:
                    line_col = QColor(name_col)
                    line_col.setAlpha(NAME_TAG_LEADER_IDLE_ALPHA)
                    line_w = NAME_TAG_LEADER_WIDTH_IDLE
                    dot_r = NAME_TAG_DOT_RADIUS_IDLE
                pen = QPen(line_col, line_w, Qt.PenStyle.DashLine)
                pen.setCapStyle(Qt.PenCapStyle.RoundCap)
                painter.setPen(pen)
                painter.drawLine(start, target)

                # Chấm tròn tại điểm neo trên đối tượng để nhìn rõ thuộc vật nào
                painter.setPen(QPen(QColor(COLOR_NAME_TAG_WHITE), 1.2))
                painter.setBrush(QBrush(line_col))
                painter.drawEllipse(target, dot_r, dot_r)

        # 2. Hộp nhãn nổi (pill)
        if active:
            painter.setBrush(QBrush(QColor(COLOR_NAME_TAG_ACTIVE_BG)))
            painter.setPen(QPen(accent, 1.5))
        else:
            painter.setBrush(QBrush(QColor(*COLOR_NAME_TAG_IDLE_BG)))
            painter.setPen(QPen(QColor(*COLOR_NAME_TAG_IDLE_BORDER), 1.0))
        painter.drawRoundedRect(self._pill_rect, NAME_TAG_CORNER_RADIUS, NAME_TAG_CORNER_RADIUS)

        # 3. Tên đối tượng
        painter.setFont(self._font())
        painter.setPen(QPen(accent if active else name_col, 1.0))
        painter.drawText(self._pill_rect, Qt.AlignmentFlag.AlignCenter, self._text)
        painter.restore()

    # ------------------------------------------------------------------ tương tác
    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged and not self._syncing:
            if self.owner is not None:
                self.prepareGeometryChange()
                self._offset = self.pos() - self.owner_anchor_scene()
                self.owner._name_tag_offset = QPointF(self._offset)
                self.update()
        return super().itemChange(change, value)

    def hoverEnterEvent(self, event):
        self._hovered = True
        self.prepareGeometryChange()
        self.update()
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self._hovered = False
        self.prepareGeometryChange()
        self.update()
        super().hoverLeaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._pressed = True
            self._drag_start_scene = QPointF(event.scenePos())
            self._drag_start_pos = QPointF(self.pos())
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            self.prepareGeometryChange()
            self.update()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._pressed and self._drag_start_scene is not None and self._drag_start_pos is not None:
            delta = event.scenePos() - self._drag_start_scene
            self.setPos(self._drag_start_pos + delta)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._pressed:
            self._pressed = False
            self._drag_start_scene = None
            self._drag_start_pos = None
            self.setCursor(Qt.CursorShape.OpenHandCursor)
            self.prepareGeometryChange()
            self.update()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.reset_position()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)
