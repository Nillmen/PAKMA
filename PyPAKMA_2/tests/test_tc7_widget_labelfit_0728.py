"""Hồi quy cùng họ lỗi "phóng to là cắt chữ" - 0.7.28.

Sau GraphWidget (0.7.27), rà các widget khác dùng scaled_font_size nhưng vẽ chữ
trong khung cao/rộng CO DINH -> keo to bi cat. Da sua:

- coordinate_widget.py: ten truc x/y ve theo baseline, lech khoi nhan so (de len nhau).
- analog_gauge.py / thermometer.py: nhan mo ta dung chieu cao = do font (thay 14/12).
- labeled_widget.py: 4 nhan bien + boundingRect mo theo metrics cua chu.

 Cac test duoi day khoa lai: phong to thi chu van con hien (band co chu > band
 trong) va le boundingRect cua nhan hinh mo ra theo co chu.
"""
from PyQt6.QtGui import QImage, QPainter, QColor

from gui.widget.coordinate_widget import CoordinateWidget
from gui.widget.labeled_widget import LabeledWidget
from gui.widget.gauges.analog_gauge import AnalogGaugeWidget
from gui.widget.gauges.thermometer import ThermometerWidget
from util.constants import ATTR_TOP_LABEL, ATTR_LEFT_LABEL


def _render_band(widget, band_top, band_bottom, step=2):
    """Dem diem anh sam mau trong mot dai doc cua rect (ty le 0..1 tu tren xuong).

    band_top/band_bottom la phan tram chieu cao rect, dung de tach vung chua
    nhan mo ta khoi phan than widget.
    """
    r = widget.rect()
    width, height = int(r.width()), int(r.height())
    img = QImage(width, height, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    painter = QPainter(img)
    painter.translate(-r.left(), -r.top())
    widget.paint(painter, None)
    painter.end()
    y0, y1 = int(band_top * height), int(band_bottom * height)
    return sum(1 for y in range(max(0, y0), min(height, y1), step)
               for x in range(0, width, step)
               if img.pixelColor(x, y).lightness() < 200)


# ----------------------------------------------------------------------------
# TC7-146 — nhan hinh: le boundingRect mo theo co chu khi phong to
# ----------------------------------------------------------------------------
def test_labeled_boundingrect_grows_with_font():
    lw = LabeledWidget("l1")
    lw.model.put(ATTR_TOP_LABEL, "Nhan tren")
    lw.model.put(ATTR_LEFT_LABEL, "Nhan trai")

    r0 = lw.rect()
    top0 = r0.top() - lw.boundingRect().top()
    left0 = r0.left() - lw.boundingRect().left()

    lw.height = 400.0
    r1 = lw.rect()
    assert (r1.top() - lw.boundingRect().top()) > top0     # le tren mo ra
    assert (r1.left() - lw.boundingRect().left()) >= left0  # le trai khong bo hep


# ----------------------------------------------------------------------------
# TC7-147 — so sanh co chu vs khong chu o kich thuoc lon (khong bi cat mat)
# ----------------------------------------------------------------------------
def _caption_band_delta(widget, text_key, band):
    widget.model.put(text_key, "AP SUAT 12")
    with_text = _render_band(widget, *band)
    widget.model.put(text_key, "")
    without_text = _render_band(widget, *band)
    return with_text, without_text


def test_analog_caption_present_at_large_size():
    g = AnalogGaugeWidget("a1")
    g.width, g.height = 360.0, 300.0
    with_text, without_text = _caption_band_delta(g, "text", (0.82, 1.0))
    assert with_text > without_text   # chu xuong duoc ve, khong bi cat het


def test_thermometer_header_present_at_large_size():
    th = ThermometerWidget("t1")
    th.width, th.height = 160.0, 300.0
    with_text, without_text = _caption_band_delta(th, "text", (0.0, 0.14))
    assert with_text > without_text   # tieu de dau duoc ve, khong bi cat het


# ----------------------------------------------------------------------------
# TC7-148 — coordinate: ve o kich thuoc lon + moi huong truc khong loi
# ----------------------------------------------------------------------------
def test_coordinate_paints_large_all_directions():
    for xd in (0, 1):
        for yd in (0, 1):
            ax = CoordinateWidget("ax1")
            ax.model.put("xdirection", xd)
            ax.model.put("ydirection", yd)
            ax.width, ax.height = 400.0, 320.0
            assert _render_band(ax, 0.0, 1.0, step=3) > 0
