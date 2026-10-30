"""
Hint hệ trục tọa độ Oxy của workspace, ghim nổi ở góc DƯỚI-TRÁI của Canvas.

Theo chuẩn hệ trục Đề-các khoa học / vật lý:
  - Gốc O(0,0) nằm ở GÓC DƯỚI BÊN TRÁI của hình biểu diễn.
  - Trục Ox hướng SANG PHẢI (->).
  - Trục Oy hướng LÊN TRÊN (^).

Kiểu dáng: 2 trục BẰNG NHAU, XÁM MỜ TRONG SUỐT (slate, chuyển sắc từ đậm
ở gốc -> nhạt ở đỉnh + quầng halo mềm); chấm tròn đánh dấu gốc O;
nhãn O / x / y nghiêng trang nhã; mũi tên MỞ dạng chữ V. KHÔNG có hộp nền -
vẽ trực tiếp lên canvas.

Không tương tác: trong suốt với chuột (mouse-transparent) nên không cản trở
click / kéo chọn của canvas phía dưới.
"""
from PyQt6.QtWidgets import QFrame
from PyQt6.QtCore import Qt, QRect, QPointF
from PyQt6.QtGui import (QPainter, QPen, QColor, QFont, QLinearGradient,
                         QBrush)

from util.constants import (AXIS_HINT_OBJECT_NAME, AXIS_HINT_LEN,
                            AXIS_HINT_PAD, AXIS_HINT_FONT_PT,
                            AXIS_HINT_DOT_R, AXIS_HINT_RGB_ORIGIN,
                            AXIS_HINT_RGB_TIP)

_ARROW_DX = 9                # Mũi tên MỞ dạng V: độ dốc của cạnh theo trục
_ARROW_DY = 4                # Mũi tên MỞ dạng V: độ xòe vuông góc


class AxisHintOverlay(QFrame):
    """Vẽ hệ trục Oxy (O góc dưới-trái, Ox ->, Oy ^) chuyển sắc xanh, góc dưới-trái Canvas."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName(AXIS_HINT_OBJECT_NAME)
        # Không có hộp nền: chỉ nét vẽ lơ lửng trên canvas.
        # Không chặn sự kiện chuột: người dùng vẫn kéo/chọn được ở phía dưới.
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        side = AXIS_HINT_LEN + 2 * AXIS_HINT_PAD
        self.setFixedSize(side, side)   # Vuông: 2 trục bằng nhau mặc định

    # -- màu sắc dùng chung -------------------------------------------------
    @staticmethod
    def _rgba(rgb, alpha: int) -> QColor:
        c = QColor(*rgb)
        c.setAlpha(alpha)
        return c

    def _axis_gradient(self, x1, y1, x2, y2) -> QLinearGradient:
        """Chuyển sắc MỜ TRONG SUỐT: đậm hơn ở gốc, càng ra đỉnh càng mờ."""
        g = QLinearGradient(x1, y1, x2, y2)
        g.setColorAt(0.0, self._rgba(AXIS_HINT_RGB_ORIGIN, 160))
        g.setColorAt(1.0, self._rgba(AXIS_HINT_RGB_TIP, 75))
        return g

    def _draw_axes(self, p: QPainter, halo: bool):
        """Vẽ 2 trục + 2 mũi tên V; halo=True vẽ trước quầng sáng mềm dày.
        Gốc O nằm ở GÓC DƯỚI BÊN TRÁI: ox nhỏ, oy lớn.
        Trục Ox: ox -> xe (sang phải).
        Trục Oy: oy -> ye (HƯỚNG LÊN TRÊN, ye < oy).
        """
        ox = AXIS_HINT_PAD + 4
        oy = self.height() - (AXIS_HINT_PAD + 4)
        xe = ox + AXIS_HINT_LEN              # Đỉnh trục x (sang phải)
        ye = oy - AXIS_HINT_LEN              # Đỉnh trục y (HƯỚNG LÊN TRÊN)

        if halo:
            pen = QPen(self._rgba(AXIS_HINT_RGB_ORIGIN, 16))
            pen.setWidthF(5.5)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            p.setPen(pen)
            # Trục Ox
            p.drawLine(ox, oy, xe, oy)
            p.drawLine(xe - _ARROW_DX, oy - _ARROW_DY, xe, oy)
            p.drawLine(xe, oy, xe - _ARROW_DX, oy + _ARROW_DY)
            # Trục Oy (hướng lên trên)
            p.drawLine(ox, oy, ox, ye)
            p.drawLine(ox - _ARROW_DY, ye + _ARROW_DX, ox, ye)
            p.drawLine(ox, ye, ox + _ARROW_DY, ye + _ARROW_DX)
        else:
            # QPen chỉ mang 1 gradient/nét -> dùng 2 pen riêng cho 2 trục
            pen_x = QPen(self._axis_gradient(ox, oy, xe, oy), 2.0)
            pen_x.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen_y = QPen(self._axis_gradient(ox, oy, ox, ye), 2.0)
            pen_y.setCapStyle(Qt.PenCapStyle.RoundCap)
            # Trục Ox
            p.setPen(pen_x)
            p.drawLine(ox, oy, xe, oy)
            p.drawLine(xe - _ARROW_DX, oy - _ARROW_DY, xe, oy)
            p.drawLine(xe, oy, xe - _ARROW_DX, oy + _ARROW_DY)
            # Trục Oy (hướng lên trên)
            p.setPen(pen_y)
            p.drawLine(ox, oy, ox, ye)
            p.drawLine(ox - _ARROW_DY, ye + _ARROW_DX, ox, ye)
            p.drawLine(ox, ye, ox + _ARROW_DY, ye + _ARROW_DX)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        ox = AXIS_HINT_PAD + 4
        oy = self.height() - (AXIS_HINT_PAD + 4)
        xe = ox + AXIS_HINT_LEN
        ye = oy - AXIS_HINT_LEN

        # 1. Quầng sáng (halo) -> 2. Nét chính chuyển sắc
        self._draw_axes(p, halo=True)
        self._draw_axes(p, halo=False)

        # 3. Chấm tròn đánh dấu gốc O
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(self._rgba(AXIS_HINT_RGB_ORIGIN, 175)))
        p.drawEllipse(QPointF(ox, oy), AXIS_HINT_DOT_R, AXIS_HINT_DOT_R)

        f = QFont(self.font())
        f.setPointSize(AXIS_HINT_FONT_PT)
        f.setItalic(True)
        p.setFont(f)
        p.setPen(self._rgba(AXIS_HINT_RGB_ORIGIN, 195))

        # "O": Đặt phía dưới-trái gốc O
        p.drawText(QRect(ox - 18, oy + 2, 16, 14),
                   Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop, "O")
        # "x": Đặt ngay phía trên hoặc đầu mút trục Ox
        p.drawText(QRect(xe - _ARROW_DX - 2, oy + 4, 16, 14),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, "x")
        # "y": Đặt bên phải đỉnh trục Oy
        p.drawText(QRect(ox + _ARROW_DY + 3, ye - 2, 14, 14),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, "y")
        p.end()
