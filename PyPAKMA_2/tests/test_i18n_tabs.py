# -*- coding: utf-8 -*-
"""Tiêu đề tab của hộp thoại Thuộc tính phải dịch được theo catalog.

Lỗi cũ: tiêu đề tab lấy thẳng hằng số tiếng Anh (TAB_TEXT, TAB_LOCATION...) nên
đổi ngôn ngữ không đổi tên tab. Test này chặn việc quên thêm khoá "tab.*".
"""
from gui.dlg.property_dialog_sheet import TITLE_KEYS, PropertyDialogSheet
from util.i18n import I18nManager


def test_moi_tieu_de_tab_co_ban_dich(qapp):
    mgr = I18nManager.get_instance()
    cu = mgr.get_language()
    try:
        for lang in ("en", "vi", "de"):
            mgr.set_language(lang)
            for title, key in TITLE_KEYS.items():
                hien = PropertyDialogSheet(title=title).get_title()
                assert hien.strip(), f"{lang}: tiêu đề tab rỗng cho {title!r}"
                assert hien != key, f"{lang}.json thiếu khoá {key} (tab {title!r})"
    finally:
        mgr.set_language(cu)
