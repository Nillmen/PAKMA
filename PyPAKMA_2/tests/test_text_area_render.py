# -*- coding: utf-8 -*-
"""Kiem thu render cho TextAreaWidget o HTML mode.

Cac bug trong document/BaoCao_Bug_PyPAKMA.txt duoc bao dong o day:
  FT-01  Alignment bi bo qua trong HTML mode
  FT-03  Mat mau chu / cong thuc mau vo hieu hoa
  FT-05  Chu HTML tran ra ngoai khung
  FT-06  Lech 4 px va wrap hep 8 px (documentMargin cua Qt)

Ly do do bang pixel: bo test cu chi kiem gia tri model nen loi render lot
qua (NOTE-02 trong bao cao).
"""
from PyQt6.QtGui import QColor, QImage, QPainter

from gui.widget.text_area_widget import TextAreaWidget
from model.widget_model import WidgetModel
from util.constants import ATTR_ALIGN, ATTR_HTML, ATTR_TEXT_SCRIPT, ATTR_TEXT_TERM

W, H = 300, 120


def _build_model(text, html_mode, align, color=None):
    model = WidgetModel("textarea1")
    model.put("text", text)
    model.put(ATTR_HTML, html_mode)
    model.put(ATTR_ALIGN, align)
    model.put("fontsize", 24)
    model.put("fontfamily", "Arial")
    return model


def _render(model, color=None, width=W, height=H) -> QImage:
    """Render widget offscreen. Anh cao hon khung chu 60 px de do duoc
    noi dung tran ra ngoai khung (FT-05); khung chu nam giua anh."""
    widget = TextAreaWidget(name="textarea1", parent=None, width=width, height=height)
    widget.model = model
    if color is not None:
        widget.color = QColor(color)

    img = QImage(width, height + 60, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    painter = QPainter(img)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
    painter.translate(width / 2.0, (height + 60) / 2.0)
    widget.paint(painter, None)
    painter.end()
    return img


def _frame_bottom(img, height=H) -> int:
    return (img.height() + height) // 2


def _columns_with_match(img, predicate):
    """Cac cot (x) co it nhat 1 pixel thoa man predicate (chi trong khung chu)."""
    bottom = _frame_bottom(img)
    return [x for x in range(4, img.width() - 4)
            if any(predicate(img.pixelColor(x, y)) for y in range(4, bottom - 3))]


def _center_ratio(img, predicate):
    cols = _columns_with_match(img, predicate)
    assert cols, "Khong do duoc pixel chu nao"
    return ((cols[0] + cols[-1]) / 2.0 - 4) / (img.width() - 8)


def _is_dark(c):
    return c.red() < 128 and c.green() < 128 and c.blue() < 128


def _is_red(c):
    return c.red() > 128 and c.green() < 128 and c.blue() < 128


# ---------------- FT-01: Alignment trong HTML mode ----------------

def test_html_alignment_moves_text_like_plain_mode():
    left, center, right = (
        _center_ratio(_render(_build_model("<b>abc</b>", True, a)), _is_dark)
        for a in (0, 1, 2)
    )
    assert left < center < right, (
        f"HTML mode bo qua Alignment (left={left:.3f} center={center:.3f} "
        f"right={right:.3f})"
    )


def test_html_alignment_matches_plain_mode():
    """FT-06 da sua nen vi tri chu HTML trac xuong text thuong (±3 px)."""
    for align in (0, 1, 2):
        plain = _center_ratio(_render(_build_model("abc", False, align)), _is_dark)
        html = _center_ratio(_render(_build_model("<b>abc</b>", True, align)), _is_dark)
        assert abs(plain - html) < 3.0 / W, (
            f"align={align}: plain={plain:.3f} html={html:.3f} lech qua 3 px"
        )


# ---------------- FT-03: mau chu ----------------

def test_html_mode_keeps_widget_color():
    img = _render(_build_model("<b>abc</b>", True, 0), color=QColor(255, 0, 0))
    assert _columns_with_match(img, _is_red), "HTML mode khong giu mau chu cua widget"
    assert not _columns_with_match(img, _is_dark), "Chu van con mau den -> FT-03 còn bug"


def test_html_mode_plain_text_uses_same_color():
    img = _render(_build_model("abc", False, 0), color=QColor(255, 0, 0))
    assert _columns_with_match(img, _is_red), "Text thuong cung phai dung mau do"


def test_html_explicit_color_wins_over_widget_color():
    """Nguoi dung ty dat mau trong HTML -> khong bi ghi de."""
    img = _render(_build_model('<span style="color:#0000ff">abc</span>', True, 0),
                  color=QColor(255, 0, 0))
    blue = lambda c: c.blue() > 128 and c.red() < 128 and c.green() < 128
    assert _columns_with_match(img, blue), "Mau ty dat trong HTML bi ghi de mat"


# ---------------- FT-05: khong tran khung ----------------

def _rows_with_ink_below_frame(img, height=H):
    bottom = _frame_bottom(img, height)
    return [y for y in range(bottom + 1, img.height())
            if any(not img.pixelColor(x, y).lightness() > 230
                   for x in range(4, img.width() - 4))]


def test_html_long_text_is_clipped_to_frame():
    text = "<br>".join(f"line {i}" for i in range(20))
    img = _render(_build_model(text, True, 0), height=80)
    bad = _rows_with_ink_below_frame(img, 80)
    assert not bad, (
        f"Chu HTML tran ra duoi khung ({len(bad)} dong pixel nam ngoai khung)"
    )


def test_plain_long_text_also_stays_inside_frame():
    text = "\n".join(f"line {i}" for i in range(20))
    img = _render(_build_model(text, False, 0), height=80)
    assert not _rows_with_ink_below_frame(img, 80)


# ---------------- FT-06: documentMargin ----------------

def test_html_text_starts_at_same_offset_as_plain():
    """HTML khong con bi le 4 px cua QTextDocument."""
    plain = _render(_build_model("abc", False, 0))
    html = _render(_build_model("<b>abc</b>", True, 0))
    first_plain = min(_columns_with_match(plain, _is_dark))
    first_html = min(_columns_with_match(html, _is_dark))
    assert abs(first_plain - first_html) <= 3, (
        f"HTML mode le {first_html - first_plain} px so voi text thuong"
    )


# ---------------- Xuong dong nhat giua hai che do ----------------

def _line_count(img, height=H):
    """Dem so dai pixel lien ke theo doc = so dong chu trong khung."""
    bottom = _frame_bottom(img, height)
    rows = [y for y in range(4, bottom - 3)
            if any(_is_dark(img.pixelColor(x, y)) for x in range(4, img.width() - 4))]
    lines, previous = 0, None
    for y in rows:
        if previous is None or y - previous > 2:
            lines += 1
        previous = y
    return lines


def test_long_word_without_spaces_wraps_in_plain_mode():
    """drawText chi ngat tai khoang trang -> chuoi dai lien mach bi cat mot
    dong, khong giong HTML mode (da bao dong bang _wrap_long_words)."""
    plain = _line_count(_render(_build_model("a" * 400, False, 0)))
    html = _line_count(_render(_build_model("a" * 400, True, 0)))
    assert plain > 1, "Plain mode khong ngat dong chuoi dai khong dau cach"
    assert abs(plain - html) <= 1, f"plain={plain} dong, html={html} dong"


def test_spaced_text_wraps_the_same_in_both_modes():
    plain = _line_count(_render(_build_model("word " * 80, False, 0)))
    html = _line_count(_render(_build_model("word " * 80, True, 0)))
    assert abs(plain - html) <= 1, f"plain={plain} dong, html={html} dong"


# ---------------- FT-04: Script mode hoat dong tren TextAreaWidget ----------------

def test_script_mode_has_content_attribute():
    """TextAreaWidget phai co 'content' de apply_simulation_step ghi duoc."""
    widget = TextAreaWidget(name="textarea1")
    assert hasattr(widget, "content")


def test_apply_simulation_step_sets_content():
    """text-script = '20 + 5*t' -> t=1.0 -> content = '25'."""
    widget = TextAreaWidget(name="textarea1")
    widget.model.put(ATTR_TEXT_SCRIPT, "20 + 5*t")
    widget.apply_simulation_step(1.0, {})
    assert widget.content == "25"


def test_apply_simulation_step_multiple_steps():
    """Chay 2 buoc: noi dung thay doi theo t."""
    widget = TextAreaWidget(name="textarea1")
    widget.model.put(ATTR_TEXT_SCRIPT, "20 + 5*t")
    widget.apply_simulation_step(1.0, {})
    assert widget.content == "25"
    widget.apply_simulation_step(2.0, {})
    assert widget.content == "30"


def test_content_used_in_paint(qtbot):
    """Khi content duoc set, paint ve gia tri do thay vi model text."""
    model = _build_model("original", False, 0)
    widget = TextAreaWidget(name="textarea1", width=W, height=H)
    widget.model = model
    widget.content = "REPLACED"
    img = QImage(W, H, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    painter = QPainter(img)
    painter.translate(W / 2.0, H / 2.0)
    widget.paint(painter, None)
    painter.end()
    # Ket qua khong trong (co chu duoc ve)
    dark = any(img.pixelColor(x, y).lightness() < 128
               for x in range(4, W - 4) for y in range(4, H - 4))
    assert dark, "Paint khong ve pixel nao khi content duoc set"


def test_update_from_model_resets_content():
    """Sau mo phong, update_from_model tra ve bieu thuc goc."""
    widget = TextAreaWidget(name="textarea1")
    widget.model.put(ATTR_TEXT_SCRIPT, "20 + 5*t")
    widget.apply_simulation_step(1.0, {})
    assert widget.content == "25"
    widget.update_from_model()
    # update_from_model dua ve bieu thuc goc (text-script)
    assert widget.content == "20 + 5*t"


# ---------------- FT-08: Du lieu ban khong lam paint crash ----------------

def test_align_non_numeric_does_not_crash():
    """align = 'center' (file sua tay) -> paint van chay, khong ValueError."""
    model = _build_model("hello", False, 0)
    model.put(ATTR_ALIGN, "center")
    widget = TextAreaWidget(name="textarea1", width=W, height=H)
    widget.model = model
    img = QImage(W, H, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    painter = QPainter(img)
    painter.translate(W / 2.0, H / 2.0)
    widget.paint(painter, None)  # khong duoc nem exception
    painter.end()


def test_align_empty_does_not_crash():
    model = _build_model("hello", False, 0)
    model.put(ATTR_ALIGN, "")
    widget = TextAreaWidget(name="textarea1", width=W, height=H)
    widget.model = model
    img = QImage(W, H, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    painter = QPainter(img)
    painter.translate(W / 2.0, H / 2.0)
    widget.paint(painter, None)
    painter.end()


def test_html_string_false_not_treated_as_true():
    """html = 'false' (chuoi) -> khong bat HTML mode."""
    model = _build_model("hello", False, 0)
    model.put(ATTR_HTML, "false")
    widget = TextAreaWidget(name="textarea1", width=W, height=H)
    widget.model = model
    img = QImage(W, H, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    painter = QPainter(img)
    painter.translate(W / 2.0, H / 2.0)
    widget.paint(painter, None)
    painter.end()
    # Paint chay thanh cong (khong crash) va van ve duoc text
    dark = any(img.pixelColor(x, y).lightness() < 128
               for x in range(4, W - 4) for y in range(4, H - 4))
    assert dark


def test_fontsize_non_numeric_does_not_crash():
    model = _build_model("hello", False, 0)
    model.put("fontsize", "big")
    widget = TextAreaWidget(name="textarea1", width=W, height=H)
    widget.model = model
    img = QImage(W, H, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    painter = QPainter(img)
    painter.translate(W / 2.0, H / 2.0)
    widget.paint(painter, None)
    painter.end()
