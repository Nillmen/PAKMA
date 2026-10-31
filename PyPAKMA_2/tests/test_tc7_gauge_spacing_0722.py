# -*- coding: utf-8 -*-
"""TC7-116..TC7-119: tách ô "Spacing" khỏi "Graduation" ở đồng hồ thang đo (0.7.22).

  TC7-116  Tab "Scale" của đồng hồ có thêm ô Spacing (số vạch nhỏ giữa hai vạch
           có số) đúng hai ô Graduation + Spacing của SkalenProperties Java.
  TC7-117  Nạp theo thứ tự tickratio -> majorTicks -> mặc định widget; chỉ ghi
           khoá mới khi người dùng thật sự đổi (tệp .pap cũ không bị thêm khoá).
  TC7-118  Đồng hồ kim dùng tickratio khi vẽ vạch chính/nhãn.
  TC7-119  Đồng hồ thanh (Linear) không còn cứng "cứ 2 vạch có số một lần" mà
           đọc tickratio/majorTicks.
"""
import pytest

from PyQt6.QtGui import QColor, QImage, QPainter

from conftest import FakeOwner
from gui.dlg.scaled_gauge_dialog_sheet import ScaledGaugeDialogSheet
from gui.widget.gauges.analog_gauge import AnalogGaugeWidget
from gui.widget.gauges.linear_gauge_widget import LinearGaugeWidget
from util.constants import ATTR_TICKRATIO, ANALOG_DEFAULT_MAJOR_TICKS


def make_sheet(qtbot, widget):
    owner = FakeOwner(widget=widget)
    qtbot.addWidget(owner)
    sheet = ScaledGaugeDialogSheet(owner)
    qtbot.addWidget(sheet)
    return sheet


def _render(widget, extra=8):
    """Đếm điểm ảnh sẫm màu của widget (boundingRect có gốc âm nên phải dịch)."""
    r = widget.rect()
    width, height = int(r.width()) + extra, int(r.height()) + extra
    img = QImage(width, height, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    painter = QPainter(img)
    painter.translate(-r.left(), -r.top())
    widget.paint(painter, None)
    painter.end()
    return sum(1 for y in range(0, height, 2) for x in range(0, width, 2)
               if img.pixelColor(x, y).lightness() < 200)


# ----------------------------------------------------------------------------
# TC7-116 — có ô Spacing
# ----------------------------------------------------------------------------
def test_tc7_116_sheet_has_spacing_field(qtbot):
    gauge = AnalogGaugeWidget("dongho1")
    sheet = make_sheet(qtbot, gauge)

    assert sheet.edit_step is not None
    assert sheet.edit_spacing is not None
    assert sheet.edit_spacing.kind == "int"
    assert sheet.edit_spacing.min_value == 1
    # Hai ô nằm cạnh nhau trong cùng khung "Scale Limits"
    assert sheet.edit_spacing.parent() is sheet.edit_step.parent()


# ----------------------------------------------------------------------------
# TC7-117 — nạp ưu tiên, chỉ ghi khi đổi
# ----------------------------------------------------------------------------
def test_tc7_117_load_priority_and_write_only_on_change(qtbot):
    gauge = AnalogGaugeWidget("dongho1")
    sheet = make_sheet(qtbot, gauge)
    model = gauge.model

    # Không có khoá nào -> hiện mặc định của widget, lưu không ghi thêm gì
    sheet.load_properties(model)
    assert sheet.edit_spacing.text() == str(ANALOG_DEFAULT_MAJOR_TICKS)
    sheet.save_properties(model)
    assert ATTR_TICKRATIO not in model.data

    # Người dùng đổi -> ghi tickratio
    sheet.edit_spacing.setText("5")
    sheet.save_properties(model)
    assert int(model.get(ATTR_TICKRATIO)) == 5

    # Nạp lại thấy đúng giá trị đã lưu
    sheet2 = make_sheet(qtbot, gauge)
    sheet2.load_properties(model)
    assert sheet2.edit_spacing.text() == "5"

    # "majorTicks" (PyPAKMA cũ của Linear gauge) được đọc nếu chưa có tickratio
    linear = LinearGaugeWidget("thanh1")
    model_l = linear.model
    model_l.put("majorTicks", 3)
    sheet3 = make_sheet(qtbot, linear)
    sheet3.load_properties(model_l)
    assert sheet3.edit_spacing.text() == "3"
    # Không đổi gì -> không bị ghi đè bằng tickratio (giữ key cũ)
    sheet3.save_properties(model_l)
    assert ATTR_TICKRATIO not in model_l.data
    # Có cả hai khoá -> tickratio thắng (giống AbstractGauge.update_from_model)
    model_l.put(ATTR_TICKRATIO, 4)
    sheet3.load_properties(model_l)
    assert sheet3.edit_spacing.text() == "4"


# ----------------------------------------------------------------------------
# TC7-118 — đồng hồ kim đọc tickratio
# ----------------------------------------------------------------------------
def test_tc7_118_analog_gauge_uses_tickratio(qtbot):
    gauge = AnalogGaugeWidget("dongho1")
    gauge.model.put("min", 0.0)
    gauge.model.put("max", 100.0)
    gauge.model.put("tickstep", 5.0)
    gauge.update_from_model()
    assert gauge.major_ticks == ANALOG_DEFAULT_MAJOR_TICKS

    gauge.model.put(ATTR_TICKRATIO, 4)
    gauge.update_from_model()
    assert gauge.major_ticks == 4

    # Giá trị <= 0 bị kẹp về 1 (đừng để vạch chính biến mất)
    gauge.model.put(ATTR_TICKRATIO, 0)
    gauge.update_from_model()
    assert gauge.major_ticks == 1

    gauge.model.put(ATTR_TICKRATIO, 8)
    gauge.update_from_model()
    dense = _render(gauge)
    gauge.model.put(ATTR_TICKRATIO, 2)
    gauge.update_from_model()
    sparse = _render(gauge)
    assert dense != sparse


# ----------------------------------------------------------------------------
# TC7-119 — đồng hồ thanh đọc tickratio / majorTicks
# ----------------------------------------------------------------------------
def test_tc7_119_linear_gauge_uses_ratio(qtbot):
    gauge = LinearGaugeWidget("thanh1")
    gauge.model.put("min", 0.0)
    gauge.model.put("max", 100.0)
    gauge.model.put("tickstep", 5.0)
    gauge.update_from_model()

    with_default = _render(gauge)
    gauge.model.put(ATTR_TICKRATIO, 5)
    gauge.update_from_model()
    with_ratio = _render(gauge)
    assert with_default != with_ratio

    # Key cũ của PyPAKMA vẫn có hiệu lực khi không có tickratio
    gauge.model.remove(ATTR_TICKRATIO)
    gauge.model.put("majorTicks", 10)
    gauge.update_from_model()
    assert _render(gauge) != with_ratio
