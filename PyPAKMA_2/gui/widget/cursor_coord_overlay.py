"""
Lớp phủ text mờ hiển thị tọa độ con trỏ (x, y) khi rê trên Workspace Canvas.
Theo chuẩn Oxy mới: trục Oy hướng lên (y = -scene_y).
Trong suốt với chuột (WA_TransparentForMouseEvents) để không cản trở thao tác vẽ/chọn.
"""
from PyQt6.QtWidgets import QFrame, QLabel, QHBoxLayout
from PyQt6.QtCore import Qt, QPoint, QRect
from util.resource_manager import scale_css_font_sizes


class CursorCoordOverlay(QFrame):
    """Text mờ, trong suốt hiển thị vị trí (x, y) của con trỏ khi rê trên Workspace."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("CursorCoordOverlay")
        # Hoàn toàn trong suốt với chuột để không cản trở thao tác vẽ, chọn, kéo
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        # `font-size: 11px` o day la QSS gan lien (inline) nen khong tu chay theo
        # co chu ung dung chon trong hop Cai dat -> phai phong theo ti le khi nap.
        self.setStyleSheet(scale_css_font_sizes("""
            QFrame#CursorCoordOverlay {
                background-color: rgba(248, 250, 252, 175);
                border: 1px solid rgba(148, 163, 184, 120);
                border-radius: 4px;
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
        lay.setContentsMargins(6, 2, 6, 2)
        lay.setSpacing(0)

        self._lbl = QLabel("(0, 0)", self)
        lay.addWidget(self._lbl)

        self.adjustSize()
        self.hide()

    @property
    def coord_text(self) -> str:
        """Trả về nội dung tọa độ hiện tại đang hiển thị."""
        return self._lbl.text()

    def update_coords(self, x: float, y: float, view_pos: QPoint, view_bounds: QRect):
        """Cập nhật tọa độ (x, y) và vị trí của badge theo con trỏ chuột."""
        ix = int(round(x))
        iy = int(round(y))
        self._lbl.setText(f"x: {ix}, y: {iy}")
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

        self.move(max(4, target_x), max(4, target_y))
        if not self.isVisible():
            self.show()
            self.raise_()
