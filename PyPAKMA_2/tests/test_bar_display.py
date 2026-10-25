"""Tab Display cua BarWidget: vien phai lay tu model (do day / kieu net),
khong dung hang so cung nhu truoc day."""
import pytest
from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QColor, QImage, QPainter
from PyQt6.QtWidgets import QStyleOptionGraphicsItem

from gui.widget.bar_widget import BarWidget

FILL = QColor("#ff0000")
BORDER = QColor("#0000ff")


@pytest.fixture(autouse=True)
def _need_qapp(qapp):
    """BarWidget la QWidget -> phai co QApplication truoc khi tao."""
    return qapp


def make_bar(model_border=None, dashes=None):
    bar = BarWidget(name="bar1")
    bar.color = QColor(FILL)
    bar.p_from = QPointF(20.0, 50.0)
    bar.p_to = QPointF(120.0, 50.0)
    bar.breadth = 20.0
    bar.model.set_color("color", FILL)
    bar.model.set_color("bordercolor", BORDER)
    bar.model.set_color("border_color", BORDER)
    if model_border is not None:
        bar.model.put("border", model_border)
    if dashes is not None:
        bar.model.put("dashes", dashes)
    return bar


def render(bar, width=160, height=100):
    img = QImage(width, height, QImage.Format.Format_ARGB32)
    img.fill(QColor("#ffffff"))
    painter = QPainter(img)
    bar.paint(painter, QStyleOptionGraphicsItem(), None)
    painter.end()
    return img


def test_border_width_zero_draws_no_border():
    """border=0 -> khong con vien (truoc day luon ve 1.5 px)."""
    img = render(make_bar(model_border=0))
    # y=41 nam trong dai ma vien 6 px se phu; khong co vien -> mau to.
    assert img.pixelColor(70, 41) == QColor(FILL)
    assert img.pixelColor(70, 50) == QColor(FILL)


def test_border_width_from_model():
    """border=6 -> vien day 6 px, mau lay tu border_color."""
    img = render(make_bar(model_border=6))
    assert img.pixelColor(70, 41) == QColor(BORDER)
    assert img.pixelColor(70, 50) == QColor(FILL)


def test_missing_border_key_keeps_default_width():
    """File cu khong co key 'border' -> van ve vien mac dinh 1.5 px."""
    img = render(make_bar(model_border=None))
    # Vien 1.5 px phu mep tren (y=40) nen pixel bi tron vien xanh, khong con thuan do.
    px = img.pixelColor(70, 40)
    assert px.blue() > px.red()
    assert img.pixelColor(70, 50) == QColor(FILL)


def test_dashes_make_pen_dashed():
    """Co 'dashes' -> vien dut doan: doc theo mep tren phai co ca vien lan mau to."""
    img = render(make_bar(model_border=6, dashes="- "))
    row = {img.pixelColor(x, 41).name() for x in range(22, 118)}
    assert QColor(BORDER).name() in row
    assert QColor(FILL).name() in row


def test_fill_color_from_model():
    """Mau to lay tu key 'color' (Display ghi vao day)."""
    bar = make_bar(model_border=6)
    bar.color = QColor("#00ff00")
    img = render(bar)
    assert img.pixelColor(70, 50) == QColor("#00ff00")
