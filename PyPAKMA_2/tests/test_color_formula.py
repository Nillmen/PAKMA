# -*- coding: utf-8 -*-
"""Kiem thu 4 o cong thuc mau R/G/B/Opacity (key chuan JPAKMA colortermr/g/b/alpha).

JPAKMA: FarbDialogSheet.java cho gao so hoac bieu thuc vao 4 o; so = mau tinh,
bieu thuc = mau doi khi chay (AnimWidgetBase.getColorScript).
PyPAKMA truoc day: tab Display chi co bang mau, key dong lai dat ten rieng
(`colorr-script`) nen mo file JPAKMA khong chay mau dong.
"""
from PyQt6.QtCore import QRectF
from PyQt6.QtGui import QColor

from conftest import FakeOwner, put_on_scene
from gui.dlg.farb_sheet import FarbSheet
from gui.util.color_codec import get_color
from gui.widget.rect_widget import RectWidget
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_ALPHA, ATTR_COLOR, ATTR_COLOR_TERM, ATTR_COLOR_SCRIPT, ATTR_COLOR_R_SCRIPT,
    ATTR_TERM_COLOR_ALPHA, ATTR_TERM_COLOR_B, ATTR_TERM_COLOR_G, ATTR_TERM_COLOR_R,
    GRP_COLOR_FORMULA,
)
from util.i18n import tr

TERM_KEYS = (ATTR_TERM_COLOR_R, ATTR_TERM_COLOR_G, ATTR_TERM_COLOR_B,
             ATTR_TERM_COLOR_ALPHA)


def make_model(color=QColor(10, 20, 30), **attrs):
    model = WidgetModel("rect1")
    model.set_color(ATTR_COLOR, QColor(color))
    for key, value in attrs.items():
        model.put(key, value)
    return model


def make_sheet(qtbot, model=None) -> FarbSheet:
    """FarbSheet tren owner gia, da nap model (dung that cua tab Display)."""
    model = model or make_model()
    owner = FakeOwner(model)
    qtbot.addWidget(owner)
    sheet = FarbSheet(owner)
    qtbot.addWidget(sheet)
    sheet.load_properties(model)
    return sheet


def stepped(**attrs):
    """RectWidget co san tren Scene, chay mot buoc tai t = 1.0 voi `**attrs`."""
    widget = RectWidget("rect1")
    put_on_scene(widget)
    base = get_color(widget.model, ATTR_COLOR)
    for key, value in attrs.items():
        widget.model.put(key, value)
    widget.apply_simulation_step(1.0, {})
    return widget, base


# ---------------- 4 o trong tab Display ----------------

def test_display_tab_has_four_color_fields(qtbot):
    sheet = make_sheet(qtbot)
    assert list(sheet.color_term_edits) == list(TERM_KEYS)
    # So voi chinh gia tri da dich (khong hard-code tieng Anh).
    title = tr('dialog.grp_color_formula', GRP_COLOR_FORMULA)
    assert all(edit.parent().title() == title
               for edit in sheet.color_term_edits.values())


def test_number_is_static_color_not_a_term(qtbot):
    model = make_model()
    sheet = make_sheet(qtbot, model)
    sheet.color_term_edits[ATTR_TERM_COLOR_R].setText("128")
    sheet.save_properties(model)
    assert model.get(ATTR_TERM_COLOR_R) is None
    assert get_color(model, ATTR_COLOR).red() == 128


def test_expression_is_saved_as_term(qtbot):
    model = make_model()
    sheet = make_sheet(qtbot, model)
    sheet.color_term_edits[ATTR_TERM_COLOR_G].setText("127+128*sin(t)")
    sheet.save_properties(model)
    assert model.get(ATTR_TERM_COLOR_G) == "127+128*sin(t)"
    # Bieu thuc khong doi mau tinh -> file khong bi ghi de 'color'.
    assert get_color(model, ATTR_COLOR).green() == 20


def test_replacing_term_with_number_removes_key(qtbot):
    model = make_model(**{ATTR_TERM_COLOR_R: "255"})
    sheet = make_sheet(qtbot, model)
    assert sheet.color_term_edits[ATTR_TERM_COLOR_R].text() == "255"
    sheet.color_term_edits[ATTR_TERM_COLOR_R].setText("40")
    sheet.save_properties(model)
    assert model.get(ATTR_TERM_COLOR_R) is None
    assert get_color(model, ATTR_COLOR).red() == 40


def test_load_fills_empty_fields_with_static_channels(qtbot):
    model = make_model(**{ATTR_TERM_COLOR_B: "t*2"})
    edits = make_sheet(qtbot, model).color_term_edits
    assert edits[ATTR_TERM_COLOR_R].text() == "10"
    assert edits[ATTR_TERM_COLOR_G].text() == "20"
    assert edits[ATTR_TERM_COLOR_B].text() == "t*2"
    assert edits[ATTR_TERM_COLOR_ALPHA].text() == "255"


def test_load_reads_legacy_channel_key(qtbot):
    """File cu luu `colorr-script`: van hien dung trong o Red."""
    model = make_model(**{ATTR_COLOR_R_SCRIPT: "t*3"})
    sheet = make_sheet(qtbot, model)
    assert sheet.color_term_edits[ATTR_TERM_COLOR_R].text() == "t*3"
    # Nhap so tinh thi xoa ca key cu -> 1 kenh chi con 1 nguon.
    sheet.color_term_edits[ATTR_TERM_COLOR_R].setText("10")
    sheet.save_properties(model)
    assert model.get(ATTR_COLOR_R_SCRIPT) is None


def test_opacity_number_moves_the_slider(qtbot):
    model = make_model()
    sheet = make_sheet(qtbot, model)
    sheet.color_term_edits[ATTR_TERM_COLOR_ALPHA].setText("128")
    assert sheet.slider_alpha.value() == 128
    assert sheet.current_alpha == 128
    sheet.save_properties(model)
    assert model.get_int(ATTR_ALPHA) == 128


def test_out_of_range_number_wraps_like_jpakma(qtbot):
    """JPAKMA dung Math.abs(v) % 256 -> 300 thanh 44."""
    model = make_model()
    sheet = make_sheet(qtbot, model)
    sheet.color_term_edits[ATTR_TERM_COLOR_R].setText("300")
    sheet.save_properties(model)
    assert get_color(model, ATTR_COLOR).red() == 44


def test_untouched_sheet_does_not_write_term_keys(qtbot):
    model = make_model()
    sheet = make_sheet(qtbot, model)
    sheet.save_properties(model)
    assert all(model.get(key) is None for key in TERM_KEYS)


def test_color_formula_group_explains_itself(qtbot):
    """Tooltip cua o bi ket qua kiem tra ghi de -> giai thich phai nam tren nhom."""
    sheet = make_sheet(qtbot)
    box = sheet.color_term_edits[ATTR_TERM_COLOR_R].parent()
    assert "sin(t)" in box.toolTip()


def test_non_numeric_term_does_not_break_the_tab(qtbot):
    """`#ff0000` khong phai so nguyen -> bieu thuc; mo tab khong duoc loi."""
    model = make_model(**{ATTR_TERM_COLOR_R: "#ff0000"})
    sheet = make_sheet(qtbot, model)               # load + preview khong raise
    assert sheet.color_term_edits[ATTR_TERM_COLOR_R].text() == "#ff0000"
    assert sheet._preview_color().red() == 10      # giu kenh tinh


# ---------------- UX: xoa het de gao lai ----------------

def test_clearing_a_field_keeps_it_empty(qtbot):
    """Tieu chi cu: xoa o la ma the tu nap lai con so -> khong gao duoc."""
    model = make_model(**{ATTR_TERM_COLOR_R: "t*2"})
    sheet = make_sheet(qtbot, model)
    edit = sheet.color_term_edits[ATTR_TERM_COLOR_R]
    edit.clear()
    assert edit.text() == ""
    sheet.save_properties(model)
    assert model.get(ATTR_TERM_COLOR_R) is None


def test_expression_survives_a_swatch_click(qtbot):
    """Bam mau khac trong bang mau khong duoc lam mat cong thuc dang go."""
    sheet = make_sheet(qtbot)
    edit = sheet.color_term_edits[ATTR_TERM_COLOR_G]
    edit.setText("127+128*sin(t)")
    index = next(i for i, swatch in enumerate(sheet.fill_swatches)
                 if swatch.isEnabled())
    sheet.fill_swatches[index].click()             # duong that: user bam o mau
    assert edit.text() == "127+128*sin(t)"


def test_field_keeps_current_channel_value_but_hides_it(qtbot):
    """0.7.6: bo nhan '= 10' canh o cong thuc, nhung gia tri kenh VAN duoc
    theo doi ngam (live preview / luu mau van dung so that)."""
    model = make_model(**{ATTR_TERM_COLOR_R: "t*2"})
    sheet = make_sheet(qtbot, model)
    edit = sheet.color_term_edits[ATTR_TERM_COLOR_R]
    label = sheet.color_term_results[ATTR_TERM_COLOR_R]
    # Khong con con so tinh duoc hien canh o nhap.
    assert label.text() == ""
    assert not label.isVisible()
    # Backend van giu gia tri kenh hien tai.
    assert edit._current_value == 10
    assert sheet.color_term_edits[ATTR_TERM_COLOR_ALPHA]._current_value == 255


def test_focused_field_is_not_refilled(qtbot):
    """O dang duoc go (co focus) duoc giu nguyen, ke ca khi no la so."""
    sheet = make_sheet(qtbot)
    edit = sheet.color_term_edits[ATTR_TERM_COLOR_R]
    edit.setText("12")
    # Platform offscreen khong bao gio giao focus that -> gia lap moc focus.
    edit.hasFocus = lambda: True
    sheet.current_fill = QColor(1, 2, 3)
    sheet._refresh_preview()
    assert edit.text() == "12"


# ---------------- Dong khi chay (apply_simulation_step) ----------------

def test_runtime_reads_jpakma_channel_keys():
    widget, base = stepped(**{ATTR_TERM_COLOR_R: "200"})
    assert widget.color.red() == 200
    # Kenh khong co bieu thuc giu mau tinh (AnimWidgetBase.java:240-247).
    assert widget.color.green() == base.green()
    assert widget.color.blue() == base.blue()


def test_runtime_evaluates_expression_with_time():
    widget, _base = stepped(**{ATTR_TERM_COLOR_R: "127+128*t"})
    assert widget.color.red() == 255  # 127 + 128*1 = 255


def test_runtime_alpha_term():
    widget, base = stepped(**{ATTR_TERM_COLOR_ALPHA: "100"})
    assert widget.color.alpha() == 100
    assert widget.color.red() == base.red()


def test_runtime_wraps_out_of_range_channel():
    widget, _base = stepped(**{ATTR_TERM_COLOR_R: "300"})
    assert widget.color.red() == 44


def test_runtime_keeps_static_channel_on_garbage_term():
    """Bieu thuc khong ra so (chuoi, inf) -> GIU kenh tinh, khong bam 0 den."""
    widget, base = stepped(**{ATTR_TERM_COLOR_R: "'red'",
                              ATTR_TERM_COLOR_G: "1e400"})
    assert widget.color.red() == base.red()
    assert widget.color.green() == base.green()


def test_runtime_resolves_object_reference_in_channel():
    """`<rect2>.width` phai tinh duoc luc chay (nhu cac term vi tri)."""
    widget = RectWidget("rect1")
    other = RectWidget("rect2")
    put_on_scene(widget, other)
    other._rect = QRectF(0, 0, 100, 40)
    widget.model.put(ATTR_TERM_COLOR_R, "<rect2>.width")
    widget.apply_simulation_step(1.0, {})
    assert widget.color.red() == 100


def test_runtime_does_not_write_into_model():
    """Mau dong chi nam o widget; model (va file .pap) giu nguyen mau thiet ke."""
    widget, base = stepped(**{ATTR_TERM_COLOR_R: "200"})
    assert get_color(widget.model, ATTR_COLOR).red() == base.red()


def test_update_from_model_restores_design_color():
    widget, base = stepped(**{ATTR_TERM_COLOR_R: "200"})
    assert widget.color.red() == 200
    widget.update_from_model()
    assert widget.color.red() == base.red()


def test_reset_dynamic_color_restores_design_color():
    """Moc reset dung khi dung/Reset (pme_engine._restore_design_geometry)."""
    widget, base = stepped(**{ATTR_TERM_COLOR_R: "200"})
    widget.reset_dynamic_color()
    assert widget.color.red() == base.red()


def test_legacy_colorterm_still_works():
    """File cu dung `colorterm` (so dong goi ARGB) van phai chay."""
    widget = RectWidget("rect1")
    put_on_scene(widget)
    widget.model.put(ATTR_COLOR_TERM, 0x00FF0000)   # R = 255
    widget.apply_simulation_step(0.0, {})
    assert widget.color.red() == 255


# ---------------- CL-01: cong thuc mau chung dang `colorterm` ----------------

def test_shared_term_shown_in_all_rgb_boxes(qtbot):
    """Mo file cu: 3 o R/G/B phai hieu bieu thuc chung, khong phai so tinh."""
    model = make_model(**{ATTR_COLOR_TERM: "100+50*sin(t)"})
    sheet = make_sheet(qtbot, model)
    for key in (ATTR_TERM_COLOR_R, ATTR_TERM_COLOR_G, ATTR_TERM_COLOR_B):
        assert sheet.color_term_edits[key].text() == "100+50*sin(t)"
        assert sheet.color_term_edits[key].property("isTerm") is True


def test_shared_term_color_script_also_recognised(qtbot):
    model = make_model(**{ATTR_COLOR_SCRIPT: "2*t"})
    sheet = make_sheet(qtbot, model)
    assert sheet.color_term_edits[ATTR_TERM_COLOR_R].text() == "2*t"


def test_typing_static_number_clears_shared_term(qtbot):
    """Gao 10 vao o Red: key chung phai het hieu luc, Red dung o 10 tinh."""
    model = make_model(**{ATTR_COLOR_TERM: "100+50*sin(t)"})
    sheet = make_sheet(qtbot, model)
    sheet.color_term_edits[ATTR_TERM_COLOR_R].setText("10")
    sheet.save_properties(model)
    assert not model.contains(ATTR_COLOR_TERM)
    assert not model.contains(ATTR_COLOR_SCRIPT)
    assert model.get_string(ATTR_TERM_COLOR_R) == "10"


def test_static_number_round_trips_as_number(qtbot):
    """Luu roi mo lai: o Red hien so 10 (khong bi danh dau la bieu thuc)."""
    model = make_model(**{ATTR_COLOR_TERM: "100+50*sin(t)"})
    sheet = make_sheet(qtbot, model)
    sheet.color_term_edits[ATTR_TERM_COLOR_R].setText("10")
    sheet.save_properties(model)
    reopened = make_sheet(qtbot, model)
    assert reopened.color_term_edits[ATTR_TERM_COLOR_R].text() == "10"
    assert reopened.color_term_edits[ATTR_TERM_COLOR_R].property("isTerm") is False
    assert not reopened.color_term_edits[ATTR_TERM_COLOR_G].property("isTerm")


def test_untouched_shared_term_survives_save(qtbot):
    """Mo roi luu ngay (round-trip): file cu khong bi doi thanh 3 key rieng."""
    model = make_model(**{ATTR_COLOR_TERM: "100+50*sin(t)"})
    sheet = make_sheet(qtbot, model)
    sheet.save_properties(model)
    assert model.get_string(ATTR_COLOR_TERM) == "100+50*sin(t)"
    assert not model.contains(ATTR_TERM_COLOR_R)
    assert not model.contains(ATTR_TERM_COLOR_G)
    assert not model.contains(ATTR_TERM_COLOR_B)


def test_per_channel_key_wins_over_shared_term(qtbot):
    """Uu tien giong Widget.apply_simulation_step: co colortermr thi o Red dung no."""
    model = make_model(**{ATTR_COLOR_TERM: "100+50*sin(t)",
                          ATTR_TERM_COLOR_R: "2*t"})
    sheet = make_sheet(qtbot, model)
    assert sheet.color_term_edits[ATTR_TERM_COLOR_R].text() == "2*t"
    assert sheet.color_term_edits[ATTR_TERM_COLOR_G].text() == "100+50*sin(t)"
    sheet.save_properties(model)
    assert model.contains(ATTR_COLOR_TERM)   # kenh G/B van thuoc key chung
