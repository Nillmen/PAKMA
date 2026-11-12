# -*- coding: utf-8 -*-
"""
Kiểm thử TextViewWidget - khung xem văn bản/HTML chỉ đọc (0.7.15, TC7-61 -> TC7-64).

  TC7-61  Đăng ký đủ chuỗi: palette -> ANIMATION_WIDGET_MAP/LABELS/GROUPS ->
          bảng nạp .pap (JAVA_CLASS_TO_WIDGET); nhãn có đủ 3 ngôn ngữ.
  TC7-62  Nguồn nội dung: text / HTML / tệp cục bộ (tự nạp lại khi tệp đổi) /
          địa chỉ mạng chỉ hiện chữ / tệp thiếu báo lỗi đã dịch.
  TC7-63  Vẽ ra ảnh: nền xám nhạt + viền đen; cuộn bằng lăn chuột có giới hạn.
  TC7-64  Tab "Text view" nạp/lưu url, chế độ HTML và độ dày khung.
"""
import json
from pathlib import Path

from PyQt6.QtCore import QPoint
from PyQt6.QtGui import QColor, QImage, QPainter

from gui.dlg.property_dialog import PropertyDialog
from gui.dlg.text_view_sheet import TextViewSheet
from gui.graph_view import JAVA_CLASS_TO_WIDGET
from gui.widget.text_view_widget import TextViewWidget
from gui.widget.widget_panel import (
    ANIMATION_WIDGET_GROUPS, ANIMATION_WIDGET_LABELS, ANIMATION_WIDGET_MAP,
)
from gui.widget.widget_view import WidgetView
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_BORDER, ATTR_HTML, ATTR_TEXT, ATTR_URL, Icons,
    SHAPE_PREFIX_TEXTVIEW, TEXTVIEW_COLOR_BG, TEXTVIEW_SCROLL_STEP,
)
from util.i18n import tr

I18N_DIR = Path(__file__).resolve().parent.parent / "resources" / "i18n"

LONG_TEXT = "\n".join(f"Line {i}" for i in range(80))


class _Wheel:
    """Sự kiện lăn chuột giả: đủ API mà scroll_by_wheel cần."""

    def __init__(self, notches: int):
        self._delta = QPoint(0, int(notches * 120))

    def angleDelta(self) -> QPoint:
        return self._delta


def _render(widget) -> QImage:
    rect = widget.rect()
    image = QImage(int(rect.width()), int(rect.height()),
                   QImage.Format.Format_ARGB32)
    image.fill(QColor("#FFFFFF"))
    painter = QPainter(image)
    painter.translate(-rect.left(), -rect.top())
    widget.paint(painter, None)
    painter.end()
    return image


# ---------------------------------------------------------------- TC7-61

def test_tc7_61_registered_in_palette_and_loader(qapp):
    """TC7-61: component có mặt ở mọi bảng đăng ký và nhãn đủ 3 ngôn ngữ."""
    assert SHAPE_PREFIX_TEXTVIEW == "textview"
    assert ANIMATION_WIDGET_MAP[Icons.SHAPE_TEXTVIEW] is TextViewWidget
    assert Icons.SHAPE_TEXTVIEW in ANIMATION_WIDGET_LABELS
    # Ẩn khỏi palette toolbar để hợp nhất tính năng vào TextArea (vẫn giữ trong loader để nạp file cũ)
    in_group = [icon for _key, _default, _collapsed, icons in ANIMATION_WIDGET_GROUPS
                for icon in icons if icon == Icons.SHAPE_TEXTVIEW]
    assert in_group == [], "Đã ẩn khỏi nhóm palette để tinh giản, hợp nhất vào TextArea"

    # Nạp từ .pap: tên class Java trỏ thẳng lớp mới (không còn alias TextAreaWidget).
    assert JAVA_CLASS_TO_WIDGET["TextViewWidget"] is TextViewWidget
    assert TextViewWidget.__name__ in JAVA_CLASS_TO_WIDGET

    assert tr("ui.tool_textview") not in ("", "ui.tool_textview"), "Thiếu bản dịch nhãn"
    for lang in ("vi", "en", "de"):
        data = json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8"))
        assert data["ui"].get("tool_textview"), f"{lang}: thiếu ui.tool_textview"
        assert data["tab"].get("text_view"), f"{lang}: thiếu tab.text_view"
        assert data["widget"]["textview"].get("file_missing"), lang


# ---------------------------------------------------------------- TC7-62

def test_tc7_62_source_text_html_and_remote(qapp):
    """TC7-62a: text thường/HTML nhận đúng kiểu; URL mạng chỉ hiện chữ."""
    widget = TextViewWidget(name=f"{SHAPE_PREFIX_TEXTVIEW}1")

    # Nội dung mẫu là trang HTML -> document dựng bằng setHtml.
    text, is_html, _sig = widget.source_spec()
    assert is_html is True and "<html" in text.lower()

    widget.model.put(ATTR_TEXT, "Ghi chú thuần")
    widget.model.put(ATTR_HTML, 0)
    assert widget.source_spec()[1] is False

    widget.model.put(ATTR_URL, "https://example.org/trang.html")
    text, is_html, signature = widget.source_spec()
    assert text == "https://example.org/trang.html"
    assert is_html is False and signature[0] == "remote"

    widget.model.put(ATTR_URL, r"C:\khong\co\tep.html")
    text, is_html, signature = widget.source_spec()
    assert signature[0] == "missing" and "C:\\khong\\co\\tep.html" in text
    assert is_html is False


def test_tc7_62b_local_file_reloads_when_changed(qapp, tmp_path):
    """TC7-62b: tệp HTML cục bộ được đọc, tự đọc lại khi nội dung đổi."""
    page = tmp_path / "trang.html"
    page.write_text("<html><body>Ban dau</body></html>", encoding="utf-8")

    widget = TextViewWidget(name=f"{SHAPE_PREFIX_TEXTVIEW}2")
    widget.model.put(ATTR_URL, str(page))
    text, is_html, _sig = widget.source_spec()
    assert "Ban dau" in text and is_html is True

    page.write_text("<html><body>Da sua</body></html>", encoding="utf-8")
    text, _is_html, _sig = widget.source_spec()
    assert "Da sua" in text, "Tệp đổi thì phải đọc lại, không dùng cache cũ"

    # file:// URL cũng phải hiểu được.
    widget.model.put(ATTR_URL, page.as_uri())
    assert "Da sua" in widget.source_spec()[0]


# ---------------------------------------------------------------- TC7-63

def test_tc7_63_paints_frame_and_scrolls(qapp):
    """TC7-63: nền xám + viền đen như Java; lăn chuột cuộn trong giới hạn."""
    widget = TextViewWidget(name=f"{SHAPE_PREFIX_TEXTVIEW}3",
                            width=200.0, height=100.0)
    widget.model.put(ATTR_TEXT, "ngan")
    widget.model.put(ATTR_HTML, 0)
    widget.model.put(ATTR_BORDER, 4)
    assert widget.max_scroll() == 0.0
    assert widget.scroll_by_wheel(_Wheel(1)) is False, "Nội dung ngắn thì nhả sự kiện"

    image = _render(widget)
    bg = image.pixelColor(4, 4)
    assert bg.name().lower() == TEXTVIEW_COLOR_BG.lower(), "Nền lấy màu LIGHT_GRAY"
    border = image.pixelColor(1, 5)
    assert border.red() < 60 and border.green() < 60 and border.blue() < 60

    widget.model.put(ATTR_TEXT, LONG_TEXT)
    widget.update_from_model()
    limit = widget.max_scroll()
    assert limit > 0.0, "Nội dung dài hơn khung thì phải cuộn được"

    assert widget.scroll_by_wheel(_Wheel(1)) is False, "Đang ở đầu trang thì nhả sự kiện"
    assert widget.scroll_by_wheel(_Wheel(-1)) is True, "Lăn xuống thì cuộn xuống"
    assert widget._scroll == min(limit, TEXTVIEW_SCROLL_STEP)
    widget.scroll_by_wheel(_Wheel(1))
    assert widget._scroll == 0.0
    for _ in range(50):
        widget.scroll_by_wheel(_Wheel(1))
    assert widget._scroll == 0.0, "Cuộn lên quá đầu trang phải kẹp ở 0"
    for _ in range(50):
        widget.scroll_by_wheel(_Wheel(-1))
    assert widget._scroll == limit, "Cuộn xuống quá cuối phải kẹp ở giới hạn"

    # WidgetView chuyển tiếp lăn chuột cho widget nội dung trước khi zoom.
    assert hasattr(WidgetView, "_forward_wheel_to_item")


# ---------------------------------------------------------------- TC7-64

def test_tc7_64_sheet_round_trips_source(qtbot):
    """TC7-64: tab nguồn đọc/ghi url, chế độ HTML và độ dày khung."""
    widget = TextViewWidget(name=f"{SHAPE_PREFIX_TEXTVIEW}4")
    dialog = PropertyDialog(widget.model, widget=widget)
    sheet = TextViewSheet(dialog)
    qtbot.addWidget(sheet)

    sheet.load_properties(widget.model)
    assert sheet.ed_url.text() == ""
    assert sheet.chk_html.isChecked() is True
    assert sheet.spin_border.value() == 1

    sheet.ed_url.setText("resources/help.html")
    sheet.chk_html.setChecked(False)
    sheet.spin_border.setValue(3)
    sheet.edit_text.setPlainText("Noi dung moi")

    saved = WidgetModel()
    sheet.save_properties(saved)
    assert saved.get_string(ATTR_URL) == "resources/help.html"
    assert saved.get(ATTR_HTML) == 0
    assert saved.get_int(ATTR_BORDER) == 3
    assert saved.get_string(ATTR_TEXT) == "Noi dung moi"

    sheet._on_clear()
    sheet.save_properties(saved)
    assert not saved.contains(ATTR_URL), "Bỏ liên kết thì xoá hẳn khóa url"
