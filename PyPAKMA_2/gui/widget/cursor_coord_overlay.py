"""
Lớp phủ text mờ hiển thị tọa độ con trỏ (x, y) khi rê trên Workspace Canvas.
Theo chuẩn Oxy mới: trục Oy hướng lên (y = -scene_y).
Trong suốt với chuột (WA_TransparentForMouseEvents) để không cản trở thao tác vẽ/chọn.
"""
from PyQt6.QtWidgets import QFrame, QLabel, QHBoxLayout
from PyQt6.QtCore import Qt, QPoint, QRect, QRectF
from PyQt6.QtGui import QColor, QPainter, QPen
from util.resource_manager import scale_css_font_sizes


class CursorCoordOverlay(QFrame):
    """Text mờ, trong suốt hiển thị vị trí (x, y) của con trỏ khi rê trên Workspace."""

    # Biên đệm quét xóa vùng cũ trên viewport (logical px) nhằm chống vết hằn
    # do làm tròn 1-2 device-pixel của QWidgetBackingStore ở DPI lẻ (125%/150%/175%, Qt 6.11).
    _GHOST_CLEAR_PAD = 6

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("CursorCoordOverlay")
        # Hoàn toàn trong suốt với chuột để không cản trở thao tác vẽ, chọn, kéo
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)

        # `font-size: 11px` o day la QSS gan lien (inline) nen khong tu chay theo
        # co chu ung dung chon trong hop Cai dat -> phai phong theo ti le khi nap.
        # Nền và viền bo tròn tự vẽ thụt vào trong 1.5px trong paintEvent() thay vì
        # vẽ sát mép 0px bằng QSS để không lem pixel anti-alias ra ngoài geometry().
        self.setStyleSheet(scale_css_font_sizes("""
            QFrame#CursorCoordOverlay {
                background: transparent;
                border: none;
            }
            QLabel {
                color: rgba(51, 65, 85, 210);
                font-family: 'Segoe UI', 'SF Pro Text', 'Helvetica Neue', sans-serif;
                font-size: 11px;
                font-weight: 500;
                background: transparent;
            }
        """))

        lay = QHBoxLayout(self)
        # Chừa thêm 1px mỗi cạnh so với khung chữ để phần viền thụt 1.5px không sát chữ
        lay.setContentsMargins(7, 3, 7, 3)
        lay.setSpacing(0)

        self._lbl = QLabel("(0, 0)", self)
        lay.addWidget(self._lbl)

        self._last_xy = None
        self._last_pos = None
        self._last_text_len = 0

        self.adjustSize()
        self.hide()

    @property
    def coord_text(self) -> str:
        """Trả về nội dung tọa độ hiện tại đang hiển thị."""
        return self._lbl.text()

    def paintEvent(self, event):
        """Vẽ khung bo tròn bán trong suốt thụt vào trong 1.5px để không bao giờ lem ra ngoài biên."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)
        if rect.width() > 2.0 and rect.height() > 2.0:
            painter.setBrush(QColor(248, 250, 252, 185))
            painter.setPen(QPen(QColor(148, 163, 184, 130), 1.0))
            painter.drawRoundedRect(rect, 4.0, 4.0)
        painter.end()

    def _invalidate_parent_region(self, rect: QRect) -> None:
        """Đánh dấu vẽ lại vùng cũ + biên đệm trên viewport của QGraphicsView cha để xóa sạch vết hằn."""
        if rect is None or rect.isEmpty():
            return
        parent = self.parentWidget()
        if parent is None:
            return
        pad = self._GHOST_CLEAR_PAD
        vp = parent.viewport() if hasattr(parent, "viewport") and callable(parent.viewport) else None
        if vp is not None:
            vp_top_left = vp.mapFromParent(rect.topLeft())
            vp_rect = QRect(vp_top_left, rect.size()).adjusted(-pad, -pad, pad, pad)
            clipped = vp_rect.intersected(vp.rect())
            if not clipped.isEmpty():
                vp.update(clipped)
        else:
            parent.update(rect.adjusted(-pad, -pad, pad, pad))

    def hideEvent(self, event):
        """Quét sạch vùng cũ trên viewport ngay khi badge bị ẩn (rời chuột / resize)."""
        old_geom = self.geometry()
        super().hideEvent(event)
        self._invalidate_parent_region(old_geom)

    def update_coords(self, x: float, y: float, view_pos: QPoint, view_bounds: QRect):
        """Cập nhật tọa độ (x, y) và vị trí của badge theo con trỏ chuột (chống ghosting & layout thừa)."""
        was_visible = self.isVisible()
        old_geom = self.geometry() if was_visible else None

        ix = int(round(x))
        iy = int(round(y))
        xy = (ix, iy)
        if xy != self._last_xy:
            self._last_xy = xy
            txt = f"x: {ix}, y: {iy}"
            self._lbl.setText(txt)
            tlen = len(txt)
            # Chỉ adjustSize khi mới hiển thị, chuỗi dài thêm, hoặc co ngắn đáng kể (>= 4 ký tự)
            if self._last_text_len == 0 or tlen > self._last_text_len or (self._last_text_len - tlen) >= 4:
                self._last_text_len = tlen
                self.adjustSize()

        # Đặt lệch sang phải-dưới con trỏ 14px
        target_x = view_pos.x() + 14
        target_y = view_pos.y() + 14

        # Giới hạn không bị tràn ra ngoài khung nhìn view
        w = self.width()
        h = self.height()
        max_x = view_bounds.width() - w - 8
        max_y = view_bounds.height() - h - 8

        if target_x > max_x:
            target_x = view_pos.x() - w - 10
        if target_y > max_y:
            target_y = view_pos.y() - h - 10

        nx = max(4, target_x)
        ny = max(4, target_y)
        if self._last_pos != (nx, ny):
            self._last_pos = (nx, ny)
            self.move(nx, ny)
        if not was_visible:
            self.show()
            self.raise_()
        elif old_geom is not None and old_geom != self.geometry():
            self._invalidate_parent_region(old_geom)
