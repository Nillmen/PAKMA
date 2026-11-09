# -*- coding: utf-8 -*-
"""
TC9-19 (0.9.1): Kiểm thử các ô công thức ở đối tượng Arrow, Spring, Circle, Line...
có đầy đủ tính năng thông báo kiểm tra tính đúng/sai của dữ liệu nhập vào (cả nhãn
kết quả tính toán tức thời và cảnh báo lỗi cú pháp).
"""
import pytest
from PyQt6.QtWidgets import QApplication

from gui.widget.arrow_widget import ArrowWidget
from gui.widget.spring_widget import SpringWidget
from gui.input.formula_line_edit import SHOW_RESULT_LABELS


def test_arrow_formula_check_correct_and_invalid(qtbot):
    """ArrowWidget: ô công thức hiển thị kết quả đúng và thông báo lỗi sai trực tiếp."""
    assert SHOW_RESULT_LABELS is True
    w = ArrowWidget("arrow1")
    dlg = w.create_property_dialog()
    qtbot.addWidget(dlg)
    dlg.show()
    qtbot.wait(20)

    # 1. Tab Arrow (FusspunktSheet)
    sheet_arrow = dlg.sheets[0]
    sheet_arrow.edit_x.setText("125")
    sheet_arrow.edit_x._run_validation()
    assert sheet_arrow.res_x.text() == "= 125"
    assert sheet_arrow.res_x.property("state") == "determined"
    assert sheet_arrow.res_x.isVisible()

    sheet_arrow.edit_x.setText("100 +++ 20")
    sheet_arrow.edit_x._run_validation()
    assert "\u26a0" in sheet_arrow.res_x.text()
    assert sheet_arrow.res_x.property("state") == "invalid"
    assert sheet_arrow.res_x.isVisible()

    # 2. Tab End point (EndpunktSheet)
    sheet_end = dlg.sheets[1]
    dlg.tab_widget.setCurrentIndex(1)
    qtbot.wait(20)

    sheet_end.edit_x.setText("250")
    sheet_end.edit_x._run_validation()
    assert sheet_end.res_x.text() == "= 250"
    assert sheet_end.res_x.property("state") == "determined"
    assert sheet_end.res_x.isVisible()

    sheet_end.edit_x.setText("100 +++ 20")
    sheet_end.edit_x._run_validation()
    assert "\u26a0" in sheet_end.res_x.text()
    assert sheet_end.res_x.property("state") == "invalid"


def test_spring_formula_check_polar_and_cartesian(qtbot):
    """SpringWidget: chuyển giữa Cartesian và Polar kiểm tra đúng các ô tương ứng."""
    assert SHOW_RESULT_LABELS is True
    w = SpringWidget("spring1")
    dlg = w.create_property_dialog()
    qtbot.addWidget(dlg)
    dlg.show()
    qtbot.wait(20)

    sheet_spring = dlg.sheets[0]
    sheet_spring.edit_y.setText("-50")
    sheet_spring.edit_y._run_validation()
    assert sheet_spring.res_y.text() == "= -50"
    assert sheet_spring.res_y.isVisible()

    # EndpunktSheet Polar mode
    sheet_end = dlg.sheets[1]
    dlg.tab_widget.setCurrentIndex(1)
    qtbot.wait(20)
    sheet_end.rb_polar.setChecked(True)

    sheet_end.edit_length.setText("80")
    sheet_end.edit_length._run_validation()
    assert sheet_end.res_len.text() == "= 80"
    assert sheet_end.res_len.isVisible()

    sheet_end.edit_length.setText("80 // 2")
    sheet_end.edit_length._run_validation()
    assert "\u26a0" in sheet_end.res_len.text()
    assert sheet_end.res_len.property("state") == "invalid"


def test_sheet_leave_arms_validation_errors(qtbot):
    """Rời tab (sheet_leave) kích hoạt arm lỗi cho các ô nhập của tab cũ."""
    w = ArrowWidget("arrow2")
    dlg = w.create_property_dialog()
    qtbot.addWidget(dlg)
    dlg.show()
    qtbot.wait(20)

    sheet_arrow = dlg.sheets[0]
    sheet_arrow.edit_x.setText("bad+++")
    sheet_arrow.edit_x._run_validation()

    # Rời tab 0 sang tab 1 (chuyển tab trên tab_widget tự động gọi sheet_leave)
    dlg.tab_widget.setCurrentIndex(1)
    assert sheet_arrow.edit_x._errors_visible is True
