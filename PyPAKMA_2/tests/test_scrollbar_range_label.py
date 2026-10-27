"""Nhan Min/Max/Value cua ScrollbarWidget phai theo key `rangeformat`.

Truoc day `ATTR_SB_RANGE_FORMAT` chi duoc ghi/ doc trong ScrollBarDialogSheet
nhung luc ve nhan van dung `f"{value:g}"` -> nguoi dung doi "Number format"
ma hinh khong doi. Cac test duoi day khoa lai hanh vi dung (ScrollbarWidget.java:
numFormat = DecimalFormat(ATTR_RANGE_FORMAT)).
"""
from PyQt6.QtGui import QColor, QImage, QPainter
from PyQt6.QtWidgets import QStyleOptionGraphicsItem

from gui.widget.scrollbar_widget import ScrollbarWidget, range_label
from util.constants import (
    ATTR_SB_RANGE_FORMAT, ATTR_SB_VALUE_LABEL, ATTR_VALUE,
)

WHITE = QColor("#ffffff")


def test_range_label_uses_pattern():
    """Mau kieu DecimalFormat -> dung so chu so thap phan / hau to chu."""
    assert range_label(2.5, "0.0") == "2.5"
    assert range_label(2.5, "0") == "2"          # lam tron ve so nguyen
    assert range_label(1.5, "0.00 m/s") == "1.50 m/s"


def test_range_label_falls_back_without_pattern():
    """File .pap cu chua co key (hoac mau rong) -> giu cach hien thi cu `%g`."""
    assert range_label(2.5, "") == "2.5"
    assert range_label(0.5, "   ") == "0.5"
    assert range_label(2.5, "abc") == "2.5"      # mau khong co ky tu so


def make_scrollbar(value=12.3456, pattern=None):
    sb = ScrollbarWidget(name="scrollbar1")
    sb.model.put(ATTR_VALUE, value)
    sb.model.put(ATTR_SB_VALUE_LABEL, True)
    if pattern is not None:
        sb.model.put(ATTR_SB_RANGE_FORMAT, pattern)
    return sb


def render(sb, width=300, height=220):
    img = QImage(width, height, QImage.Format.Format_ARGB32)
    img.fill(WHITE)
    painter = QPainter(img)
    # rect() cua widget nam giua goc toa do -> doi sang giua anh.
    painter.translate(120.0, 90.0)
    sb.paint(painter, QStyleOptionGraphicsItem(), None)
    painter.end()
    return img


def label_ink(img):
    """So pixel khong phai nen trong vung nhan Value (ben phai thanh truot)."""
    count = 0
    for y in range(58, 122):
        for x in range(142, 200):
            if img.pixelColor(x, y) != WHITE:
                count += 1
    return count


def test_paint_formats_value_label_with_rangeformat():
    """Doi `rangeformat` -> so chu so cua nhan Value doi theo (khong bi bo qua)."""
    ink_short = label_ink(render(make_scrollbar(pattern="0")))
    ink_long = label_ink(render(make_scrollbar(pattern="0.00000")))
    ink_legacy = label_ink(render(make_scrollbar(pattern="")))

    assert ink_short > 0, "nhan Value phai duoc ve"
    assert ink_long > ink_short, "mau 0.00000 phai rong hon mau 0"
    # Khong co mau (file .pap cu) -> f"{value:g}" = "12.3456" nhu truoc day.
    assert ink_legacy != ink_short
