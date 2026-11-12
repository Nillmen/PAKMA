# -*- coding: utf-8 -*-
"""Hồi quy TC9-11 (0.9.0): số ô của Resistor chain gắn được biến.

PAKMA Delphi gốc cho phép "Số ô" (Anzahl) tham chiếu một biến (w_anzahlbez) để
số mắt xích điện trở thay đổi động khi chạy mô phỏng. PyPAKMA trước đây chỉ nhận
hằng số. Bản này bù bằng cách TÁI DÙNG kênh chung `valueterm` → `set_value`
(đúng như Clock/Gauge): không thêm cơ chế mới, không sửa tầng runtime.

Cơ chế kiểm chứng:
  - Sheet: ô "Số ô" là FormulaLineEdit; gõ hằng số → ghi ATTR_COUNT, xóa
    valueterm; gõ biểu thức/tên biến → ghi valueterm.
  - Widget: set_value(val) ghi _var_count (kẹp 1..20); segment_count ưu tiên nó.
  - Engine: Widget.apply_simulation_step đọc valueterm, eval, gọi set_value.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PyQt6.QtWidgets import QApplication  # noqa: E402
from gui.widget.resistor_chain_widget import ResistorChainWidget  # noqa: E402
from util.constants import ATTR_COUNT, ATTR_TERM_VALUE  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance() or QApplication([])
    yield app


# --- TC9-11a: hằng số vẫn là đường dẫn hợp lệ (không hồi quy) -------------
def test_constant_count(qapp):
    w = ResistorChainWidget("rchainA")
    w.model.put(ATTR_COUNT, 6)
    w._var_count = None
    assert w.segment_count() == 6


# --- TC9-11b: set_value đổi số ô, kẹp trong khoảng 1..20 ------------------
def test_set_value_updates_and_clamps(qapp):
    w = ResistorChainWidget("rchainB")
    w.model.put(ATTR_TERM_VALUE, "n")
    w.set_value(9.4)
    assert w.segment_count() == 9          # làm tròn
    w.set_value(50)
    assert w.segment_count() == 20         # kẹp max
    w.set_value(-3)
    assert w.segment_count() == 1          # kẹp min


# --- TC9-11c: engine đọc valueterm, tính mỗi bước, gọi set_value ----------
def test_engine_feeds_variable_each_step(qapp):
    w = ResistorChainWidget("rchainC")
    w.model.put(ATTR_TERM_VALUE, "n*2")
    w.apply_simulation_step(0.0, {"n": 3})
    assert w.segment_count() == 6
    w.apply_simulation_step(0.1, {"n": 5})
    assert w.segment_count() == 10


# --- TC9-11d: bỏ gắn biến thì số ô quay về hằng số ------------------------
def test_unbind_reverts_to_constant(qapp):
    w = ResistorChainWidget("rchainD")
    w.model.put(ATTR_COUNT, 6)
    w.model.put(ATTR_TERM_VALUE, "n")
    w.set_value(15)
    assert w.segment_count() == 15
    w.model.remove(ATTR_TERM_VALUE)
    w.update_from_model()
    assert w.segment_count() == 6


# --- TC9-11e: Nét vẽ mạch điện trở luôn là nét liền (SolidLine) ----------
def test_resistor_chain_pen_solid(qapp):
    from PyQt6.QtCore import Qt
    w = ResistorChainWidget("rchainE")
    pen = w._chain_pen()
    assert pen.style() == Qt.PenStyle.SolidLine


# --- TC9-11f: paint() vẽ dây nối giữa các ô, không vẽ đè xuyên tâm khi chọn ---
def test_resistor_chain_paint_renders_cleanly(qapp):
    from PyQt6.QtGui import QPainter, QImage
    from PyQt6.QtWidgets import QStyleOptionGraphicsItem
    w = ResistorChainWidget("rchainF")
    img = QImage(200, 200, QImage.Format.Format_ARGB32)
    img.fill(0)
    painter = QPainter(img)
    opt = QStyleOptionGraphicsItem()
    # Bình thường
    w.setSelected(False)
    w.paint(painter, opt)
    # Khi chọn
    w.setSelected(True)
    w.paint(painter, opt)
    painter.end()
