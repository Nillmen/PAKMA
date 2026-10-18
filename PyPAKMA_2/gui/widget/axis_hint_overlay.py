"""
Hint he truc toa do Oxy cua workspace, ghim noi o goc TREN-TRAI cua Canvas.

Giong ZoomControlBar: duoc WidgetView tao ra nên DUNG CHUNG cho ca Tab
Animation va Tab Model (WidgetView la viewport ma ca 2 tab su dung).

Workspace PAKMA dung he truc man hinh: goc O o TREN-TRAI, truc x chi Sang
Phai, truc y chi Xuong Duoi. Hint ve 2 mui ten nay de nguoi dung biet chieu
toa do khi dat / doc vi tri doi tuong.

Kieu dang: 2 truc BANG NHAU, XAM MO TRONG SUOT (slate, chuyen sac tu dam
o goc -> nhat o dinh + quầng halo mem); cham tron danh dau goc O; nhan "O"
ngay PHIA TREN truc x, cheo doi xung 45 do qua 2 truc; mui ten MO dang V;
nhan x/y nghieng. KHONG co hop nen - ve truc tiep len canvas.

Khong tuong tac: trong suot voi chuong (mouse-transparent) nên khong chan
click/ken cua canvas duoi no.
"""
from PyQt6.QtWidgets import QFrame
from PyQt6.QtCore import Qt, QRect, QPointF
from PyQt6.QtGui import (QPainter, QPen, QColor, QFont, QLinearGradient,
                         QBrush)

from util.constants import (AXIS_HINT_OBJECT_NAME, AXIS_HINT_LEN,
                            AXIS_HINT_PAD, AXIS_HINT_FONT_PT,
                            AXIS_HINT_DOT_R, AXIS_HINT_RGB_ORIGIN,
                            AXIS_HINT_RGB_TIP)

_ARROW_DX = 9                # mui ten MO dang V: do doc cua canh theo truc
_ARROW_DY = 4                # mui ten MO dang V: do loe vuong goc


class AxisHintOverlay(QFrame):
    """Veo he truc Oxy (O tren-trai, x->, y v) chuyen sac xanh, goc tren-trai Canvas."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName(AXIS_HINT_OBJECT_NAME)
        # Khong co hop nen: chi net ve lo liti tren canvas.
        # Khong chan su kien chuong: nguoi dung van keo/chon duoc o phia duoi.
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        side = AXIS_HINT_LEN + 2 * AXIS_HINT_PAD
        self.setFixedSize(side, side)   # vuong: 2 truc bang nhau mac nhien

    # -- mau sac dung chung -------------------------------------------------
    @staticmethod
    def _rgba(rgb, alpha: int) -> QColor:
        c = QColor(*rgb)
        c.setAlpha(alpha)
        return c

    def _axis_gradient(self, x1, y1, x2, y2) -> QLinearGradient:
        """Chuyen sac MO TRONG SUOT: dam hon o goc, cang ra dinh cang mo."""
        g = QLinearGradient(x1, y1, x2, y2)
        g.setColorAt(0.0, self._rgba(AXIS_HINT_RGB_ORIGIN, 150))
        g.setColorAt(1.0, self._rgba(AXIS_HINT_RGB_TIP, 70))
        return g

    def _draw_axes(self, p: QPainter, halo: bool):
        """Ve 2 truc + 2 mui ten V; halo=True ve truoc quang sang mem day."""
        ox = oy = AXIS_HINT_PAD + 4          # goc O (he toa do widget)
        xe = ox + AXIS_HINT_LEN              # dinh truc x (sang phai)
        ye = oy + AXIS_HINT_LEN              # dinh truc y (xuong duoi) - BANG x

        if halo:
            pen = QPen(self._rgba(AXIS_HINT_RGB_ORIGIN, 16))
            pen.setWidthF(5.5)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            p.setPen(pen)
            p.drawLine(ox, oy, xe, oy)
            p.drawLine(xe - _ARROW_DX, oy - _ARROW_DY, xe, oy)
            p.drawLine(xe, oy, xe - _ARROW_DX, oy + _ARROW_DY)
            p.drawLine(ox, oy, ox, ye)
            p.drawLine(ox - _ARROW_DY, ye - _ARROW_DX, ox, ye)
            p.drawLine(ox, ye, ox + _ARROW_DY, ye - _ARROW_DX)
        else:
            # QPen chi mang 1 gradient/net -> dung 2 pen rieng cho 2 truc
            pen_x = QPen(self._axis_gradient(ox, oy, xe, oy), 2.0)
            pen_x.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen_y = QPen(self._axis_gradient(ox, oy, ox, ye), 2.0)
            pen_y.setCapStyle(Qt.PenCapStyle.RoundCap)
            p.setPen(pen_x)
            p.drawLine(ox, oy, xe, oy)
            p.drawLine(xe - _ARROW_DX, oy - _ARROW_DY, xe, oy)
            p.drawLine(xe, oy, xe - _ARROW_DX, oy + _ARROW_DY)
            p.setPen(pen_y)
            p.drawLine(ox, oy, ox, ye)
            p.drawLine(ox - _ARROW_DY, ye - _ARROW_DX, ox, ye)
            p.drawLine(ox, ye, ox + _ARROW_DY, ye - _ARROW_DX)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        ox = oy = AXIS_HINT_PAD + 4
        xe = ox + AXIS_HINT_LEN
        ye = oy + AXIS_HINT_LEN

        # 1. Quang sang (halo) -> 2. net chinh chuyen sac
        self._draw_axes(p, halo=True)
        self._draw_axes(p, halo=False)

        # 3. Cham tron danh dau goc O
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(self._rgba(AXIS_HINT_RGB_ORIGIN, 170)))
        p.drawEllipse(QPointF(ox, oy), AXIS_HINT_DOT_R, AXIS_HINT_DOT_R)

        f = QFont(self.font())
        f.setPointSize(AXIS_HINT_FONT_PT)
        f.setItalic(True)
        p.setFont(f)
        p.setPen(self._rgba(AXIS_HINT_RGB_ORIGIN, 190))
        # "O": cheo TREN-TRAI goc, cach deu 2 truc (doi xung qua goc) va
        # nam ben TRAI truc y: can phai cach truc y 5px, can duoi cach truc x 5px
        p.drawText(QRect(ox - 5 - 14, oy - 17, 14, 13),
                   Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom, "O")
        # "x": tren net truc ngang, dung ngay truoc mui V
        p.drawText(QRect(ox, oy - 17, xe - _ARROW_DX - 2 - ox, 13),
                   Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom, "x")
        # "y": ben TRAI net truc doc, dung ngay tren mui V
        p.drawText(QRect(ox - _ARROW_DY - 2 - 13, ye - _ARROW_DX - 13, 13, 13),
                   Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom, "y")
        p.end()
