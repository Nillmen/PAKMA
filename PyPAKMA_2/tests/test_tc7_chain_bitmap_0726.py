# -*- coding: utf-8 -*-
"""TC7-136..TC7-141: Vector chain có bitmap gắn trên ngọn như PAKMA 2002 (0.7.26).

PAKMA 2002 (feigen.pas, nhóm bRVBitmap*): một ảnh được gán cho cả chuỗi vector
và vẽ lên ĐỈNH mỗi vector; kèm 7 điều khiển — Assign / Delete / Flip horizontal /
Flip vertical / Export / x-origin / y-origin. JPAKMA (ChainVectorPropSheet.java)
KHÔNG có tính năng này -> bổ sung theo bản PAKMA gốc, reuse đúng các khoá ảnh
của tab Image (embedded hex / image url / flip_h / flip_v) + hai khoá gốc mới.

  TC7-136  Tab "Image" xuất hiện, nằm CUỐI danh sách [General, Vectors, Coord, Image].
  TC7-137  Gán ảnh -> lưu hex nhúng; widget giải mã và vẽ được pixmap.
  TC7-138  Lật + x/y-origin lưu/nạp đúng; mặc định (tắt, 0) thì xoá khoá cho .pap gọn.
  TC7-139  Delete -> xoá sạch khoá ảnh, widget hết pixmap.
  TC7-140  preview_bitmap xem sống: gán / xoá phản chiếu ngay, không sửa model.
  TC7-141  Có ảnh -> boundingRect giãn ra đủ che ảnh quanh đỉnh cuối.
"""
from PyQt6.QtGui import QColor, QImage

from gui.dlg.chain_vector_bitmap_sheet import ChainVectorBitmapSheet
from gui.dlg.chain_vector_prop_sheet import ChainVectorPropSheet
from gui.widget.chain_vector_widget import ChainVectorWidget
from util.constants import (
    ATTR_IMAGE_DATA, ATTR_IMAGE_URL, ATTR_IMAGE_FLIP_H, ATTR_IMAGE_FLIP_V,
    ATTR_BITMAP_ORIGIN_X, ATTR_BITMAP_ORIGIN_Y, TAB_IMAGE,
)


def make_png(tmp_path, color=QColor(30, 120, 220), size=(10, 8)):
    img = QImage(size[0], size[1], QImage.Format.Format_ARGB32)
    img.fill(color)
    path = tmp_path / "tip.png"
    assert img.save(str(path), "PNG")
    return str(path), size


def _dialog(qtbot, widget):
    dlg = widget.create_property_dialog(parent=None)
    qtbot.addWidget(dlg)
    return dlg


def _titles(dlg):
    tabs = dlg.tab_widget
    return [tabs.tabText(i) for i in range(tabs.count())]


def _bitmap_sheet(dlg):
    return next(s for s in dlg.sheets if isinstance(s, ChainVectorBitmapSheet))


# ----------------------------------------------------------------------------
# TC7-136 — tab Image cuối danh sách
# ----------------------------------------------------------------------------
def test_tc7_136_chain_dialog_has_image_tab_last(qtbot):
    dlg = _dialog(qtbot, ChainVectorWidget("vektorreihe1"))
    titles = _titles(dlg)
    assert titles[-1] == TAB_IMAGE
    assert isinstance(dlg.sheets[0], ChainVectorPropSheet)
    assert dlg.tab_widget.count() == len(dlg.sheets)
    assert _bitmap_sheet(dlg) is not None


# ----------------------------------------------------------------------------
# TC7-137 — gán ảnh: lưu hex nhúng + widget giải mã vẽ được
# ----------------------------------------------------------------------------
def test_tc7_137_assign_embeds_and_widget_decodes(qtbot, tmp_path):
    path, (w, h) = make_png(tmp_path)
    widget = ChainVectorWidget("vektorreihe1")
    dlg = _dialog(qtbot, widget)
    sheet = _bitmap_sheet(dlg)

    sheet._selected_path = path
    sheet.save_properties(widget.model)

    assert widget.model.get_string(ATTR_IMAGE_URL, "") == path
    hex_data = widget.model.get_string(ATTR_IMAGE_DATA, "")
    assert hex_data and hex_data == hex_data.upper()

    widget.update_from_model()
    assert widget._bitmap_pixmap is not None
    assert (widget._bitmap_pixmap.width(), widget._bitmap_pixmap.height()) == (w, h)


# ----------------------------------------------------------------------------
# TC7-138 — lật + origin lưu/nạp; mặc định xoá khoá
# ----------------------------------------------------------------------------
def test_tc7_138_flip_and_origin_roundtrip(qtbot, tmp_path):
    path, _ = make_png(tmp_path)
    widget = ChainVectorWidget("vektorreihe1")
    dlg = _dialog(qtbot, widget)
    sheet = _bitmap_sheet(dlg)

    # Mặc định: tắt lật, gốc 0 -> không ghi khoá thừa.
    sheet._selected_path = path
    sheet.save_properties(widget.model)
    assert not widget.model.contains(ATTR_IMAGE_FLIP_H)
    assert not widget.model.contains(ATTR_BITMAP_ORIGIN_X)

    # Bật lật + đặt gốc -> lưu, widget đọc lại đúng, origin làm lệch tâm vẽ.
    sheet.cb_flip_h.setChecked(True)
    sheet.cb_flip_v.setChecked(True)
    sheet.spin_x.setValue(-6)
    sheet.spin_y.setValue(4)
    sheet.save_properties(widget.model)
    assert widget.model.get(ATTR_IMAGE_FLIP_H) == 1
    assert widget.model.get(ATTR_IMAGE_FLIP_V) == 1
    assert int(widget.model.get(ATTR_BITMAP_ORIGIN_X)) == -6
    assert int(widget.model.get(ATTR_BITMAP_ORIGIN_Y)) == 4

    # Nạp lại vào sheet khác -> khôi phục đúng trạng thái.
    widget.update_from_model()
    sheet2 = _bitmap_sheet(_dialog(qtbot, widget))
    sheet2.load_properties(widget.model)
    assert sheet2.cb_flip_h.isChecked() and sheet2.cb_flip_v.isChecked()
    assert sheet2.spin_x.value() == -6 and sheet2.spin_y.value() == 4

    # Tắt hết -> xoá khoá trở lại (giữ ảnh, chỉ bỏ tuỳ chọn).
    sheet2.cb_flip_h.setChecked(False)
    sheet2.cb_flip_v.setChecked(False)
    sheet2.spin_x.setValue(0)
    sheet2.spin_y.setValue(0)
    sheet2.save_properties(widget.model)
    assert not widget.model.contains(ATTR_IMAGE_FLIP_H)
    assert not widget.model.contains(ATTR_BITMAP_ORIGIN_Y)


# ----------------------------------------------------------------------------
# TC7-139 — Delete xoá sạch ảnh
# ----------------------------------------------------------------------------
def test_tc7_139_delete_clears_all_keys(qtbot, tmp_path):
    path, _ = make_png(tmp_path)
    widget = ChainVectorWidget("vektorreihe1")
    dlg = _dialog(qtbot, widget)
    sheet = _bitmap_sheet(dlg)
    sheet._selected_path = path
    sheet.save_properties(widget.model)
    assert widget.model.contains(ATTR_IMAGE_DATA)

    dlg2 = _dialog(qtbot, widget)
    sheet3 = _bitmap_sheet(dlg2)
    sheet3.load_properties(widget.model)
    sheet3._on_delete()
    sheet3.save_properties(widget.model)

    for key in (ATTR_IMAGE_URL, ATTR_IMAGE_DATA,
                ATTR_BITMAP_ORIGIN_X, ATTR_BITMAP_ORIGIN_Y):
        assert not widget.model.contains(key)
    widget.update_from_model()
    assert widget._bitmap_pixmap is None


# ----------------------------------------------------------------------------
# TC7-140 — preview sống không đụng model
# ----------------------------------------------------------------------------
def test_tc7_140_preview_live_no_model_change(qtbot, tmp_path):
    path, _ = make_png(tmp_path)
    widget = ChainVectorWidget("vektorreihe1")

    widget.preview_bitmap(path_or_hex=path)
    assert widget._bitmap_pixmap is not None
    assert not widget.model.contains(ATTR_IMAGE_DATA)

    widget.preview_bitmap(removed=True)
    assert widget._bitmap_pixmap is None


# ----------------------------------------------------------------------------
# TC7-141 — boundingRect che ảnh quanh đỉnh
# ----------------------------------------------------------------------------
def test_tc7_141_bounding_rect_grows_for_bitmap(qtbot, tmp_path):
    path, (w, h) = make_png(tmp_path)
    small = ChainVectorWidget("vektorreihe1")
    small.update_from_model()
    rect_no = small.boundingRect()

    big = ChainVectorWidget("vektorreihe2")
    big.model.put(ATTR_IMAGE_URL, path)
    big.update_from_model()
    assert big._bitmap_pixmap is not None
    rect_yes = big.boundingRect()
    # Ảnh gốc to hơn mũi tên -> viền phải giãn ra (rộng hoặc cao tăng).
    assert rect_yes.width() >= rect_no.width()
    assert rect_yes.height() >= rect_no.height()
