# -*- coding: utf-8 -*-
"""
Kiểm thử thông báo thân thiện với người dùng (0.7.15, TC7-65 -> TC7-66).

  TC7-65  build_error_box: câu thường nằm ở phần chính, traceback nằm sau nút
          "Show Details" (detailedText).
  TC7-66  Mở/Lưu thất bại gọi hộp báo thân thiện: tên tệp trong lời nhắn, chi
          tiết kỹ thuật tách riêng; đủ khóa i18n ở cả ba ngôn ngữ.
"""
import json
from pathlib import Path

from PyQt6.QtWidgets import QWidget

from gui.main_view import MainView
from gui.util.user_message import build_error_box

I18N_DIR = Path(__file__).resolve().parent.parent / "resources" / "i18n"


# ---------------------------------------------------------------- TC7-65

def test_tc7_65_error_box_separates_detail(qtbot):
    """TC7-65: chi tiết kỹ thuật không lẫn vào câu thông báo chính."""
    host = QWidget()
    qtbot.addWidget(host)

    box = build_error_box(host, "Open PAKMA Project",
                          "Could not open \"a.pap\".",
                          detail="C:/x/a.pap\n\nValueError: bad xml\n\nTraceback ...")
    qtbot.addWidget(box)
    assert box.text() == "Could not open \"a.pap\"."
    assert "Traceback" not in box.text()
    assert "ValueError: bad xml" in box.detailedText()
    assert box.windowTitle() == "Open PAKMA Project"

    empty = build_error_box(host, "Title", "Message only")
    qtbot.addWidget(empty)
    assert empty.detailedText() == ""


# ---------------------------------------------------------------- TC7-66

def test_tc7_66_open_failure_shows_friendly_message(qtbot, monkeypatch):
    """TC7-66a: tệp hỏng -> lời nhắn có tên tệp, traceback chỉ ở phần chi tiết."""
    host = QWidget()
    qtbot.addWidget(host)

    captured = {}

    def _fake_show_error(parent, title, message, detail=""):
        captured.update(parent=parent, title=title, message=message, detail=detail)

    monkeypatch.setattr("gui.util.user_message.show_error", _fake_show_error)

    MainView._report_open_failure(host, "C:/tai-lieu/hong.pap",
                                  ValueError("bad xml in element"))
    assert captured["parent"] is host
    assert "hong.pap" in captured["message"]
    assert "ValueError" not in captured["message"], "Không lộ kiểu lỗi ra lời nhắn"
    assert "ValueError: bad xml in element" in captured["detail"]

    # Trong luồng thật, ngoại lệ có traceback -> chi tiết phải giữ traceback đó.
    captured.clear()
    try:
        raise ValueError("bad xml in element")
    except ValueError as exc:
        MainView._report_open_failure(host, "C:/tai-lieu/hong.pap", exc)
    assert "Traceback" in captured["detail"], "Chi tiết vẫn đủ để gỡ lỗi"

    # Tệp không tồn tại: báo ngay, không im lặng như trước.
    captured.clear()
    MainView._report_open_missing(host, "Z:/khong/co.pap")
    assert "Z:/khong/co.pap" in captured["message"]
    assert captured["detail"] == ""

    # Lưu thất bại không kèm exception: lời nhắn + đường dẫn đầy đủ ở chi tiết.
    captured.clear()
    MainView._report_save_failure(host, "C:/tai-lieu/chi-doc.pap")
    assert "chi-doc.pap" in captured["message"]
    assert captured["detail"] == "C:/tai-lieu/chi-doc.pap"


def test_tc7_66b_i18n_keys_for_messages():
    """TC7-66b: các khóa thông báo mới có đủ ba ngôn ngữ, cùng bộ {placeholder}."""
    keys = ("open_missing", "open_failed", "save_failed", "project_saved", "untitled")
    catalogs = {}
    for lang in ("vi", "en", "de"):
        data = json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8"))
        catalogs[lang] = data["ui"]
        for key in keys:
            assert data["ui"].get(key), f"{lang}: thiếu ui.{key}"

    import re
    placeholders = re.compile(r"\{([A-Za-z0-9_]+)\}")
    for key in keys:
        base = set(placeholders.findall(catalogs["en"][key]))
        for lang in ("vi", "de"):
            assert set(placeholders.findall(catalogs[lang][key])) == base, \
                f"{lang}: placeholder lệch ở ui.{key}"
