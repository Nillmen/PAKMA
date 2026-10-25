# -*- coding: utf-8 -*-
"""Kiểm thử tab Display (FarbSheet) và các thay đổi hình học đi kèm.

Chạy: python -m pytest tests -q
18 test: tiêu đề tab, tick Fill, độ dày viền, màu viền, độ mờ, kiểu nét,
hình xem trước và autofit của hộp thoại thuộc tính.
"""
import pytest
from PyQt6.QtWidgets import QDialog, QWidget

from gui.dlg.dialog_scroll_fit import DialogWidthAutoFitMixin
from gui.dlg.farb_sheet import FarbSheet
from gui.widget.oval_widget import OvalWidget
from gui.widget.rect_widget import RectWidget
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_BORDER, ATTR_DASHES, ATTR_FILLED, DASHES_DASH, DASHES_DOT,
    LINE_STYLE_DASH, LINE_STYLE_DOT, TAB_DISPLAY,
)
from util.dash_utils import parse_dash_pattern


class FakeOwner(QWidget):
    """Owner tối thiểu của PropertyDialogSheet: chỉ cần thuộc tính ``widget``."""

    def __init__(self, widget=None):
        super().__init__()
        self.widget = widget
        self.model = WidgetModel("owner")


def make_sheet(qtbot, widget=None) -> FarbSheet:
    """Tạo FarbSheet với owner giả (giữ tham chiếu để Qt không thu dọn)."""
    owner = FakeOwner(widget)
    qtbot.addWidget(owner)
    sheet = FarbSheet(owner)
    qtbot.addWidget(sheet)
    return sheet


# ---------------- Tiêu đề + trạng thái mặc định ----------------

def test_tab_title_is_display(qtbot):
    sheet = make_sheet(qtbot)
    assert TAB_DISPLAY == "Display"
    assert sheet.get_title() == "Display"


def test_new_shape_is_filled_by_default(qtbot):
    sheet = make_sheet(qtbot, RectWidget())
    sheet.load_properties(WidgetModel("rect"))
    assert sheet.cb_fill.isChecked()
    assert not sheet.cb_fill.isHidden()


def test_open_then_ok_writes_nothing(qtbot):
    model = WidgetModel("rect")
    sheet = make_sheet(qtbot, RectWidget())
    sheet.load_properties(model)
    sheet.save_properties(model)
    assert model.keys() == []


# ---------------- Tick Fill (hình rỗng) ----------------

def test_uncheck_fill_writes_zero(qtbot):
    model = WidgetModel("rect")
    sheet = make_sheet(qtbot, RectWidget())
    sheet.load_properties(model)
    sheet.cb_fill.setChecked(False)
    sheet.save_properties(model)
    assert int(model.get(ATTR_FILLED)) == 0


def test_check_fill_again_removes_key(qtbot):
    model = WidgetModel("rect")
    model.put(ATTR_FILLED, 0)
    sheet = make_sheet(qtbot, RectWidget())
    sheet.load_properties(model)
    assert not sheet.cb_fill.isChecked()
    sheet.cb_fill.setChecked(True)
    sheet.save_properties(model)
    assert not model.contains(ATTR_FILLED)


def test_unsupported_fill_hides_checkbox(qtbot):
    model = WidgetModel("text")
    owner_widget = object()  # widget không khai báo supports_fill
    sheet = make_sheet(qtbot, owner_widget)
    sheet.load_properties(model)
    assert sheet.cb_fill.isHidden()
    sheet.cb_fill.setChecked(False)
    sheet.save_properties(model)
    assert not model.contains(ATTR_FILLED)


# ---------------- Độ dày viền ----------------

def test_load_existing_line_width(qtbot):
    model = WidgetModel("rect")
    model.put(ATTR_BORDER, 5)
    sheet = make_sheet(qtbot, RectWidget())
    sheet.load_properties(model)
    assert sheet.spin_width.value() == 5
    assert sheet.cb_border.isChecked()


def test_zero_width_unchecks_border(qtbot):
    model = WidgetModel("rect")
    model.put(ATTR_BORDER, 0)
    sheet = make_sheet(qtbot, RectWidget())
    sheet.load_properties(model)
    assert not sheet.cb_border.isChecked()


def test_uncheck_border_writes_zero(qtbot):
    model = WidgetModel("rect")
    model.put(ATTR_BORDER, 3)
    sheet = make_sheet(qtbot, RectWidget())
    sheet.load_properties(model)
    sheet.cb_border.setChecked(False)
    sheet.save_properties(model)
    assert model.get_double(ATTR_BORDER) == 0.0


def test_change_width_is_saved(qtbot):
    model = WidgetModel("rect")
    sheet = make_sheet(qtbot, RectWidget())
    sheet.load_properties(model)
    sheet.spin_width.setValue(7)
    sheet.save_properties(model)
    assert model.get_double(ATTR_BORDER) == 7.0


def test_recheck_border_restores_one_pixel(qtbot):
    """Bật lại Viền khi độ dày đang 0 -> nâng lên 1 px để nhìn thấy kết quả."""
    model = WidgetModel("rect")
    model.put(ATTR_BORDER, 0)
    sheet = make_sheet(qtbot, RectWidget())
    sheet.load_properties(model)
    assert sheet.spin_width.value() == 0
    sheet.cb_border.setChecked(True)
    sheet.save_properties(model)
    assert model.get_double(ATTR_BORDER) == 1.0


def test_border_color_is_saved(qtbot):
    model = WidgetModel("rect")
    model.put(ATTR_BORDER, 2)
    sheet = make_sheet(qtbot, RectWidget())
    sheet.load_properties(model)
    sheet.border_swatches[4].click()  # preset "#EF4444"
    sheet.save_properties(model)
    assert model.get_color("bordercolor").name().lower() == "#ef4444"
    assert model.get_double(ATTR_BORDER) == 2.0


# ---------------- Độ mờ + kiểu nét + xem trước ----------------

def test_alpha_slider_updates_preview(qtbot):
    sheet = make_sheet(qtbot, RectWidget())
    sheet.load_properties(WidgetModel("rect"))
    sheet.slider_alpha.setValue(128)
    assert sheet.shape_preview.fill_color.alpha() == 128


def test_style_change_updates_preview(qtbot):
    sheet = make_sheet(qtbot, RectWidget())
    sheet.load_properties(WidgetModel("rect"))
    sheet._set_style(LINE_STYLE_DASH)
    assert sheet.shape_preview.dash_pattern


def test_style_combo_has_icons_and_no_text(qtbot):
    sheet = make_sheet(qtbot, RectWidget())
    sheet.load_properties(WidgetModel("rect"))
    assert sheet.combo_style.count() == 3
    for index in range(sheet.combo_style.count()):
        assert sheet.combo_style.itemText(index) == ""
        assert not sheet.combo_style.itemIcon(index).isNull()


def test_oval_uses_ellipse_preview(qtbot):
    sheet = make_sheet(qtbot, OvalWidget())
    sheet.load_properties(WidgetModel("oval"))
    assert sheet.shape_preview._shape == "oval"


# ---------------- Chuỗi nét ghi ra file ----------------

def test_dash_and_dot_styles_use_jpakma_strings(qtbot):
    model = WidgetModel("rect")
    sheet = make_sheet(qtbot, RectWidget())
    sheet.load_properties(model)
    sheet._set_style(LINE_STYLE_DASH)
    sheet.save_properties(model)
    assert DASHES_DASH == "- "
    assert model.get_string(ATTR_DASHES) == "- "

    model_dot = WidgetModel("rect2")
    sheet_dot = make_sheet(qtbot, RectWidget())
    sheet_dot.load_properties(model_dot)
    sheet_dot._set_style(LINE_STYLE_DOT)
    sheet_dot.save_properties(model_dot)
    assert DASHES_DOT == ". "
    assert model_dot.get_string(ATTR_DASHES) == ". "


def test_legacy_numeric_dashes_are_parsed(qtbot):
    # File cũ PyPAKMA ghi "4,4" (độ dài nét, khoảng trống) thay vì ký tự nét.
    assert parse_dash_pattern("4,4") == [4.0, 4.0]
    assert parse_dash_pattern("2,2") == [2.0, 2.0]


# ---------------- Autofit chiều ngang ----------------

class _FitDialog(DialogWidthAutoFitMixin, QDialog):
    """Dialog tối giản dùng mixin để kiểm tra autofit."""


def test_autofit_does_not_shrink_by_default(qtbot):
    dialog = _FitDialog()
    qtbot.addWidget(dialog)
    dialog.resize(600, 400)
    content = QWidget(dialog)
    dialog._register_autofit_containers([content], min_width=0)
    assert dialog.width() == 600


def test_autofit_shrinks_when_enabled(qtbot):
    dialog = _FitDialog()
    qtbot.addWidget(dialog)
    dialog.resize(600, 400)
    content = QWidget(dialog)
    dialog._register_autofit_containers([content], min_width=0, allow_shrink=True)
    assert dialog.width() < 600
