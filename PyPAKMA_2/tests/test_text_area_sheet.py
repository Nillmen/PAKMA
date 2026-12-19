# -*- coding: utf-8 -*-
"""Kiem thu tab "Text" cua TextArea: HTML mode + Alignment (TextAreaSheet.java).

JPAKMA: TextWidget dung TextSheet (chi co o chu + Script mode), TextAreaWidget
dung TextAreaSheet (+ HTML mode + Alignment). PyPAKMA truoc day dung chung
TextSheet cho ca hai -> thieu 2 dieu khien nay.
"""
from conftest import FakeOwner, put_on_scene
from gui.dlg.text_sheet import TextAreaSheet, TextSheet
from gui.widget.text_area_widget import TextAreaWidget
from gui.widget.text_widget import TextWidget
from model.widget_model import WidgetModel
from util.constants import (
    ALIGN_CENTER, ALIGN_LEFT, ALIGN_RIGHT, ATTR_ALIGN, ATTR_HTML, ATTR_TEXT,
    ATTR_NUMBER_FORMAT, ATTR_TEXT_SCRIPT, ATTR_TEXT_TERM, TAB_TEXT,
)
from util.math_util import format_decimal


def make_model(**attrs):
    model = WidgetModel("textarea1")
    for key, value in attrs.items():
        model.put(key, value)
    return model


def make_sheet(qtbot, model=None):
    owner = FakeOwner(model)
    qtbot.addWidget(owner)
    sheet = TextAreaSheet(owner)
    qtbot.addWidget(sheet)
    return sheet


# ---------------- Co du 2 dieu khien moi ----------------

def test_text_area_sheet_has_html_and_alignment(qtbot):
    sheet = make_sheet(qtbot)
    assert sheet.chk_html.text() == "HTML mode"
    assert [sheet.cb_align.itemText(i) for i in range(sheet.cb_align.count())] == [
        ALIGN_LEFT, ALIGN_CENTER, ALIGN_RIGHT,
    ]


def test_plain_text_sheet_has_no_html_controls(qtbot):
    """TextWidget (mot dong) giu nguyen TextSheet: khong co HTML/Alignment."""
    owner = FakeOwner()
    qtbot.addWidget(owner)
    sheet = TextSheet(owner)
    qtbot.addWidget(sheet)
    assert not hasattr(sheet, "chk_html")
    assert not hasattr(sheet, "cb_align")


# ---------------- Doc / ghi thuoc tinh ----------------

def test_load_reads_html_and_align(qtbot):
    model = make_model(**{ATTR_TEXT: "ghi chu", ATTR_HTML: 1, ATTR_ALIGN: 2})
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    assert sheet.chk_html.isChecked() is True
    assert sheet.cb_align.currentIndex() == 2


def test_load_defaults_when_attrs_missing(qtbot):
    model = make_model(**{ATTR_TEXT: "abc"})
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    assert sheet.chk_html.isChecked() is False
    assert sheet.cb_align.currentIndex() == 0


def test_save_writes_html_and_align(qtbot):
    model = make_model()
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    sheet.edit_text.setText("noi dung moi")
    sheet.chk_html.setChecked(True)
    sheet.cb_align.setCurrentIndex(1)
    sheet.save_properties(model)
    assert model.get_bool(ATTR_HTML) is True
    assert model.get_int(ATTR_ALIGN) == 1
    assert model.get_string(ATTR_TEXT) == "noi dung moi"


def test_save_untick_clears_html(qtbot):
    model = make_model(**{ATTR_HTML: 1, ATTR_ALIGN: 2})
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    sheet.chk_html.setChecked(False)
    sheet.cb_align.setCurrentIndex(0)
    sheet.save_properties(model)
    assert model.get_bool(ATTR_HTML) is False
    assert model.get_int(ATTR_ALIGN) == 0


# ---------------- FT-02: Script mode va HTML mode loai trau nhau ----------------

def test_html_mode_unchecks_script_mode(qtbot):
    """Bat HTML mode thi Script mode phai tat (khong con chan nut OK)."""
    model = make_model(**{ATTR_TEXT_SCRIPT: "20 + 5*t"})
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    assert sheet.chk_script.isChecked() is True
    sheet.chk_html.setChecked(True)
    assert sheet.chk_script.isChecked() is False


def test_script_mode_unchecks_html_mode(qtbot):
    model = make_model(**{ATTR_HTML: 1})
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    assert sheet.chk_html.isChecked() is True
    sheet.chk_script.setChecked(True)
    assert sheet.chk_html.isChecked() is False


def test_html_content_passes_validation(qtbot):
    """Noi dung HTML khong bi coi la bieu thuc sai cu phap -> Save Guard khong chan."""
    model = make_model()
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    sheet.chk_html.setChecked(True)
    sheet.edit_text.setText("<b>x</b>")
    assert sheet.edit_text.is_valid() is True


def test_save_html_mode_writes_single_key(qtbot):
    """HTML mode chi ghi text + html, khong roi text-script/textterm (mau thuan)."""
    model = make_model()
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    sheet.chk_html.setChecked(True)
    sheet.edit_text.setText("<b>x</b>")
    sheet.save_properties(model)
    assert model.get_string(ATTR_TEXT) == "<b>x</b>"
    assert model.get_bool(ATTR_HTML) is True
    assert not model.contains(ATTR_TEXT_SCRIPT)
    assert not model.contains(ATTR_TEXT_TERM)


# ---------------- Noi vao hop thoai dung widget ----------------

def tab_index_of(dlg, sheet):
    """Tab cua PropertyDialog boc sheet trong QScrollArea -> phai mo lop."""
    for i in range(dlg.tab_widget.count()):
        page = dlg.tab_widget.widget(i)
        wrapped = getattr(page, "widget", lambda: None)()
        if wrapped is sheet:
            return i
    return -1


def test_text_area_dialog_uses_text_area_sheet(qtbot):
    widget = TextAreaWidget("textarea1")
    dlg = widget.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    sheet = [s for s in dlg.sheets if isinstance(s, TextAreaSheet)][0]
    # JPAKMA dat TextAreaSheet o FRONT -> tab dau tien ten "Text".
    idx = tab_index_of(dlg, sheet)
    assert idx == 0
    assert dlg.tab_widget.tabText(idx) == TAB_TEXT


def test_text_widget_dialog_keeps_plain_text_sheet(qtbot):
    widget = TextWidget("text1")
    dlg = widget.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    assert not any(isinstance(s, TextAreaSheet) for s in dlg.sheets)
    assert any(type(s) is TextSheet for s in dlg.sheets)


# ---------------- FT-07: Font UI round-trip ----------------

def test_font_round_trip(qtbot):
    """Luu font -> doc lai -> van giu dung family/size/style."""
    model = make_model(**{"text": "hello"})
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    # Dat gia tri font
    sheet.spin_font_size.setValue(18)
    sheet.chk_bold.setChecked(True)
    sheet.chk_italic.setChecked(False)
    sheet.save_properties(model)
    assert model.get_int("fontsize") == 18
    assert model.get_int("fontstyle") == 1  # bold only
    # Mo lai
    reopened = make_sheet(qtbot, model)
    reopened.load_properties(model)
    assert reopened.spin_font_size.value() == 18
    assert reopened.chk_bold.isChecked() is True
    assert reopened.chk_italic.isChecked() is False


def test_font_style_bold_italic_combined(qtbot):
    model = make_model(**{"text": "hi"})
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    sheet.chk_bold.setChecked(True)
    sheet.chk_italic.setChecked(True)
    sheet.save_properties(model)
    assert model.get_int("fontstyle") == 3  # bold | italic


# ---------------- FT-07: Number format (TextFormatPane.java) ----------------

def test_number_format_presets_and_pattern_state(qtbot):
    """Combo = 2 muc dich (default/custom) + 6 mau co san; o Pattern chi bat khi custom."""
    model = make_model(**{ATTR_TEXT: "abc"})
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    assert sheet.cb_format.count() == 2 + len(TextAreaSheet.FORMAT_PRESETS)
    assert sheet.cb_format.currentIndex() == 0
    assert sheet.edit_format.isEnabled() is False
    sheet.cb_format.setCurrentIndex(2)      # "0.##"
    assert sheet.edit_format.text() == "0.##"
    assert sheet.edit_format.isEnabled() is False
    sheet.cb_format.setCurrentIndex(1)      # custom
    assert sheet.edit_format.isEnabled() is True


def test_number_format_stock_round_trip(qtbot):
    model = make_model(**{ATTR_TEXT: "abc"})
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    sheet.cb_format.setCurrentIndex(3)      # "0.###E0"
    sheet.save_properties(model)
    assert model.get_string(ATTR_NUMBER_FORMAT) == "0.###E0"
    reopened = make_sheet(qtbot, model)
    reopened.load_properties(model)
    assert reopened.cb_format.currentIndex() == 3
    assert reopened.edit_format.text() == "0.###E0"


def test_number_format_custom_round_trip(qtbot):
    model = make_model(**{ATTR_TEXT: "abc"})
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    sheet.cb_format.setCurrentIndex(1)
    sheet.edit_format.setText("#,##0.0")
    sheet.save_properties(model)
    assert model.get_string(ATTR_NUMBER_FORMAT) == "#,##0.0"
    reopened = make_sheet(qtbot, model)
    reopened.load_properties(model)
    assert reopened.cb_format.currentIndex() == 1
    assert reopened.edit_format.isEnabled() is True
    assert reopened.edit_format.text() == "#,##0.0"


def test_number_format_default_removes_key(qtbot):
    """TextFormatPane.saveProperties: muc default -> xoa key, .pap khong bi ban."""
    model = make_model(**{ATTR_TEXT: "abc", ATTR_NUMBER_FORMAT: "0.##"})
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    assert sheet.cb_format.currentIndex() == 2
    sheet.cb_format.setCurrentIndex(0)
    sheet.save_properties(model)
    assert not model.contains(ATTR_NUMBER_FORMAT)


def test_format_decimal_parity_with_decimal_format(qtbot):
    assert format_decimal(1234.5678, "0.##") == "1234.57"
    assert format_decimal(3.14159, "0.00 s") == "3.14 s"
    assert format_decimal(0.5, "00%") == "50%"
    assert format_decimal(1234.0, "0.###E0") == "1.234E3"
    assert format_decimal(0.0012, "0.###E0") == "1.2E-3"
    assert format_decimal(1234567.89, "#,##0.0") == "1,234,567.9"


def test_number_format_applied_to_text_script(qtbot):
    """TextAreaWidget.getFunctionScript: co 'format' thi boc format(pattern, ...)."""
    widget = TextAreaWidget("textarea1")
    put_on_scene(widget)
    widget.model.put(ATTR_TEXT_SCRIPT, "1234.5678")
    widget.model.put(ATTR_NUMBER_FORMAT, "0.##")
    widget.apply_simulation_step(0.0)
    assert widget.content == "1234.57"


def test_text_script_without_format_keeps_old_rounding(qtbot):
    widget = TextAreaWidget("textarea2")
    put_on_scene(widget)
    widget.model.put(ATTR_TEXT_SCRIPT, "3.14159")
    widget.apply_simulation_step(0.0)
    assert widget.content == "3.14"


def test_text_widget_fit_to_content_and_aspect_ratio(qtbot):
    """TextWidget có keep_aspect_ratio = True và fit_to_content ôm sát chữ."""
    w = TextWidget("tw1", text="Hello World")
    assert w.keep_aspect_ratio is True
    old_rect = w.rect()
    w.fit_to_content()
    new_rect = w.rect()
    assert new_rect.width() > 0
    assert new_rect.height() > 0


def test_text_area_url_load_and_save(qtbot):
    """TextAreaSheet hỗ trợ nạp và lưu thuộc tính url (tệp ngoại vi)."""
    from util.constants import ATTR_URL
    model = make_model()
    model.put(ATTR_URL, "resources/notes.txt")
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)
    assert sheet.ed_url.text() == "resources/notes.txt"

    sheet.ed_url.setText("new_file.html")
    saved = WidgetModel("textarea1")
    sheet.save_properties(saved)
    assert saved.get_string(ATTR_URL) == "new_file.html"

    sheet._on_clear_file()
    sheet.save_properties(saved)
    assert not saved.contains(ATTR_URL)


def test_text_area_widget_file_source_and_scroll(tmp_path, qapp):
    """TextAreaWidget đọc tệp ngoại vi, tự cập nhật và hỗ trợ cuộn bánh xe chuột."""
    from PyQt6.QtCore import QPoint
    from util.constants import ATTR_URL

    class _Wheel:
        def __init__(self, notches: int):
            self._delta = QPoint(0, int(notches * 120))
        def angleDelta(self) -> QPoint:
            return self._delta

    doc_file = tmp_path / "sample.html"
    doc_file.write_text("<html><body>First version</body></html>", encoding="utf-8")

    widget = TextAreaWidget(name="textarea_test", width=200, height=80)
    widget.model.put(ATTR_URL, str(doc_file))

    text, is_html, _ = widget.source_spec()
    assert "First version" in text and is_html is True

    # Cập nhật tệp
    doc_file.write_text("<html><body>Updated version</body></html>", encoding="utf-8")
    text, _, _ = widget.source_spec()
    assert "Updated version" in text

    # Cuộn bánh xe chuột
    long_content = "Line \n" * 50
    widget.model.remove(ATTR_URL)
    widget.model.put(ATTR_TEXT, long_content)
    # Render để cập nhật _last_doc_height
    from PyQt6.QtGui import QImage, QPainter, QColor
    img = QImage(200, 80, QImage.Format.Format_ARGB32)
    p = QPainter(img)
    widget.paint(p, None)
    p.end()

    assert widget.max_scroll() > 0.0
    assert widget.scroll_by_wheel(_Wheel(-1)) is True
    assert widget._scroll > 0.0
    assert widget.scroll_by_wheel(_Wheel(1)) is True


def test_text_widget_default_text_shown_in_property_dialog(qtbot):
    """TextWidget tạo mới đồng bộ 'Text Note' vào model -> mở Properties không bị rỗng."""
    from util.constants import TEXT_DEFAULT_CONTENT
    w = TextWidget("text1")
    assert w.model.get_string(ATTR_TEXT, "") == TEXT_DEFAULT_CONTENT

    dlg = w.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    sheet = [s for s in dlg.sheets if type(s) is TextSheet][0]
    assert sheet.edit_multiline.toPlainText() == TEXT_DEFAULT_CONTENT
    assert sheet.edit_text.text() == TEXT_DEFAULT_CONTENT


def test_text_sheet_preserves_multiline_and_switches_script_mode(qtbot):
    """TextSheet / TextAreaSheet giữ nguyên nhiều dòng khi tắt Script mode, chuyển FormulaLineEdit khi bật."""
    multiline = "Dòng 1: giải thích dài\nDòng 2: mô tả chi tiết"
    model = make_model(**{ATTR_TEXT: multiline})
    sheet = make_sheet(qtbot, model)
    sheet.load_properties(model)

    assert sheet._text_stack.currentWidget() is sheet.edit_multiline
    assert sheet.edit_multiline.toPlainText() == multiline
    assert sheet.get_standard_input_target() is sheet.edit_multiline

    saved = WidgetModel("textarea1")
    sheet.save_properties(saved)
    assert saved.get_string(ATTR_TEXT) == multiline

    # Bật Script mode -> chuyển sang FormulaLineEdit
    sheet.chk_script.setChecked(True)
    assert sheet._text_stack.currentWidget() is sheet._script_page
    assert sheet.get_standard_input_target() is sheet.edit_text
    sheet.edit_text.setText("2*t + 1")
    sheet.save_properties(saved)
    assert saved.get_string(ATTR_TEXT_SCRIPT) == "2*t + 1"


def test_text_widget_wraps_long_text_without_crashing(qapp):
    """TextWidget tự xuống dòng cho chuỗi dài hoặc đa dòng và fit_to_content tính đủ dòng."""
    from PyQt6.QtGui import QColor, QImage, QPainter
    w = TextWidget("tw_long", width=120.0, height=48.0,
                   text="Đây là một dòng ghi chú rất dài cần tự xuống dòng trong khung")
    img = QImage(160, 80, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    p = QPainter(img)
    p.translate(80.0, 40.0)
    w.paint(p, None)
    p.end()
    # Phải vẽ ra pixel chữ bên trong khung
    has_ink = any(img.pixelColor(x, y).lightness() < 128
                  for x in range(25, 135) for y in range(20, 60))
    assert has_ink

    w2 = TextWidget("tw_multi", width=120.0, height=40.0, text="Line 1\nLine 2\nLine 3")
    w2.fit_to_content()
    assert w2.rect().height() >= 36.0


def test_ort_position_xy_rows_stay_compact_beside_anchor(qtbot):
    """OrtSheet Location (Formula): khoảng cách dọc giữa X và Y không bị Anchor kéo giãn."""
    from gui.dlg.ort_sheet import OrtSheet
    from gui.widget.rect_widget import RectWidget
    from util.constants import POS_SOURCE_LOCATION

    rect = RectWidget("rect1")
    dlg = rect.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    ort = [s for s in dlg.sheets if isinstance(s, OrtSheet)][0]
    ort.set_pos_source(POS_SOURCE_LOCATION)
    dlg.show()
    qtbot.wait(50)

    # Khoảng cách gồm đúng 1 khe cố định (16px) cho formulaStatusLabel để khi báo lỗi
    # X/Y đứng yên 0px, nhưng vẫn gọn (không bị Anchor kéo giãn ~50px như lỗi cũ).
    gap = ort.edit_y.geometry().top() - ort.edit_x.geometry().bottom()
    assert gap <= 24, f"Khoảng cách dọc giữa X và Y quá lớn ({gap}px)"


def test_text_widget_prefers_text_over_textterm_and_keeps_set_text(qtbot):
    """TextWidget ưu tiên ATTR_TEXT như JPAKMA; setText() + update_from_model() không bị ghi đè về textterm."""
    from pme.script.script_context import ScriptContext

    w = TextWidget("TextWidget5", width=56.0, height=12.0, text="Schubkraft:0N")
    w.model.put(ATTR_TEXT, "Schubkraft:0N")
    w.model.put(ATTR_TEXT_TERM, '"Schubkraft:"+int(F_schub+0.5)+"N"')
    w.update_from_model()
    assert w.content == "Schubkraft:0N"

    # Script goi setText() roi _flush_dirty_widgets goi update_from_model() -> van giu gia tri so moi
    scene = put_on_scene(w)
    ctx = ScriptContext(scene)
    try:
        ctx.get_widget("TextWidget5").setText("Schubkraft:1000N")
        ctx._flush_dirty_widgets()
        assert w.content == "Schubkraft:1000N"

        # Dat chuoi rong qua setText("") cung khong bi nhay nguoc ve textterm
        ctx.get_widget("TextWidget5").setText("")
        ctx._flush_dirty_widgets()
        assert w.content == ""
    finally:
        ctx.stop()

    # Model khong co ATTR_TEXT -> fallback sang ATTR_TEXT_SCRIPT
    w_only = TextWidget("tw_script")
    w_only.model.remove(ATTR_TEXT)
    w_only.model.put(ATTR_TEXT_SCRIPT, "20 + 5*t")
    w_only.update_from_model()
    assert w_only.content == "20 + 5*t"


def test_text_widget_compact_single_line_fits_without_clipping(qtbot):
    """Khung nhỏ 12px (mondlandung.pap) co chữ vừa khít, không chạm/cắt mép trên-dưới-trái-phải."""
    from PyQt6.QtGui import QColor, QImage, QPainter

    for label, width, height in (
        ("Schubkraft:0N", 56.0, 12.0),
        ("Gesamtmasse: 27456kg", 80.0, 12.0),
        ("v:-39.0m/s", 48.0, 12.0),
    ):
        w = TextWidget("tw_small", width=width, height=height, text=label)
        w.model.set_color("color", QColor(0, 0, 255))
        w.update_from_model()
        # Vẽ phóng đại 4x trên nền trắng với viền ngoài 8px để đo chính xác mực không tràn biên
        scale = 4
        pad = 8
        iw = int(width * scale) + 2 * pad
        ih = int(height * scale) + 2 * pad
        img = QImage(iw, ih, QImage.Format.Format_ARGB32)
        img.fill(QColor(255, 255, 255))
        painter = QPainter(img)
        painter.translate(pad + width * scale / 2.0, pad + height * scale / 2.0)
        painter.scale(scale, scale)
        painter.setPen(QColor(0, 0, 255))
        # Gọi _paint_single_line KHÔNG setClipRect để phát hiện thật sự nếu chữ tràn khỏi khung r
        TextWidget._paint_single_line(painter, w.rect(), label)
        painter.end()

        ink_xs = []
        ink_ys = []
        for y in range(ih):
            for x in range(iw):
                c = img.pixelColor(x, y)
                if c.red() < 200 or c.green() < 200 or c.blue() < 200:
                    ink_xs.append(x)
                    ink_ys.append(y)
        assert ink_xs and ink_ys, f"{label} không có pixel chữ nào"
        assert min(ink_xs) >= pad, f"{label} bị tràn/cắt mép trái"
        assert max(ink_xs) < iw - pad, f"{label} bị tràn/cắt mép phải"
        assert min(ink_ys) >= pad, f"{label} bị tràn/cắt mép trên"
        assert max(ink_ys) < ih - pad, f"{label} bị tràn/cắt mép dưới"
        assert (max(ink_xs) - min(ink_xs)) >= width * scale * 0.65




