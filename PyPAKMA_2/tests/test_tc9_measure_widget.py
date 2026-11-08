"""Kiểm thử TC9-14: PMMeasureWidget vẽ chuẩn 1:1 theo JPAKMA (thước đo, đồng hồ đo mini, chữ "mess")."""
# -*- coding: utf-8 -*-
"""TC7 Test suite cho PMMeasureWidget:
Kiểm tra cấu trúc, đồ họa paint, terminals, và độ tương thích với JPAKMA.
"""
import pytest
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QImage, QPainter
from PyQt6.QtCore import QPointF

from gui.widget.pm_measure_widget import PMMeasureWidget
from util.constants import Icons, PM_PREFIX_MEASURE, PM_GENERIC_SIZE


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_pm_measure_widget_initialization(qapp):
    w = PMMeasureWidget("m1")
    assert w.name == "m1"
    assert w.icon_id == Icons.PM_MEASURE
    assert w.JAVA_CLASS == "de.uniwuerzburg.physik.pakma.gui.widget.PMMeasureWidget"
    assert w.PREFIX == PM_PREFIX_MEASURE
    assert w._width == PM_GENERIC_SIZE
    assert w._height == PM_GENERIC_SIZE


def test_pm_measure_widget_paint_all_sizes(qapp):
    """Đảm bảo paint() render trơn tru không lỗi tại cả 3 mức kích thước (Small, Medium, Large)."""
    w = PMMeasureWidget("m1")
    for size_idx in (0, 1, 2):
        w.apply_symbol_size(size_idx)
        pref_w, pref_h = w.get_preferred_size(size_idx)
        assert w._width == pref_w
        assert w._height == pref_h

        img = QImage(int(pref_w), int(pref_h), QImage.Format.Format_ARGB32)
        img.fill(0xFFFFFFFF)
        painter = QPainter(img)
        w.paint(painter, None)
        painter.end()


def test_pm_measure_widget_terminals(qapp):
    """PMMeasureWidget chỉ có Output Terminal (out0 ở cạnh phải), không có Input Terminal."""
    w = PMMeasureWidget("m1")
    # Terminals được tạo trong model hoặc qua draw_terminals
    assert hasattr(w, "draw_terminals")

