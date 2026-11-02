"""0.8.9 (TC7-110 -> TC7-112): hint (QToolTip) bị chốt bằng QSS, không còn ăn
theme tối của hệ điều hành.

Bối cảnh: máy Win10 bật dark mode hiện hint nền đen chữ trắng, máy Win11 hiện
nền vàng — vì chỉ đặt palette thì một số bản Qt/theme OS vẫn chèn màu riêng.
Nay apply_app_stylesheet luôn nối quy tắc QToolTip (sinh từ các hằng
gui_constants) vào CUỐI stylesheet — QSS ưu tiên cao hơn palette và theme OS —
nên mọi hệ điều hành hiện giống hệt nhau.
"""
from PyQt6.QtGui import QPalette

from util.constants import (
    PALETTE_TOOLTIP_BASE, PALETTE_TOOLTIP_TEXT, PALETTE_TOOLTIP_BORDER,
)
from util.resource_manager import apply_app_stylesheet, apply_light_palette, tooltip_lock_css


def test_tc7_110_quy_tac_dung_dac_hang_mau_cua_palette(qapp):
    """QToolTip rule phải lấy ĐÚNG hex từ gui_constants — không định nghĩa màu thứ hai."""
    css = tooltip_lock_css()
    assert f"background-color: {PALETTE_TOOLTIP_BASE}" in css
    assert f"color: {PALETTE_TOOLTIP_TEXT}" in css
    assert f"border: 1px solid {PALETTE_TOOLTIP_BORDER}" in css


def test_tc7_111_stylesheet_toan_cuc_chua_quy_tac_tooltip(qapp):
    """apply_app_stylesheet nối rule vào stylesheet thật của app (cuối file, không nhân đôi)."""
    old_css = qapp.styleSheet()
    try:
        apply_app_stylesheet(qapp)
        css = qapp.styleSheet()
        assert "QToolTip" in css
        # Rule nằm CUỐI cùng -> độ ưu tiên cao nhất khi Qt xét chồng chéo QSS.
        assert css.rstrip().endswith("}"), "quy tắc QToolTip phải là khối cuối stylesheet"
        assert css.count("QToolTip {") == 1, "rule tooltip bị nhân đôi qua các lần nạp"
    finally:
        qapp.setStyleSheet(old_css)


def test_tc7_112_palette_va_qss_cung_mot_mau_hint(qapp):
    """Palette (apply_light_palette) và QSS chốt cùng một màu — hai đường một nguồn."""
    old_pal = qapp.palette()
    try:
        apply_light_palette(qapp)
        pal = qapp.palette()
        assert pal.color(QPalette.ColorRole.ToolTipBase).name() == PALETTE_TOOLTIP_BASE
        assert pal.color(QPalette.ColorRole.ToolTipText).name() == PALETTE_TOOLTIP_TEXT
    finally:
        qapp.setPalette(old_pal)
