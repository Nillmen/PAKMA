# -*- coding: utf-8 -*-
"""TC7-124..TC7-127: tab Image có nút "Export image" như PAKMA 2002 (0.7.24).

PAKMA 2002 (feigen.dfm / feigen.pas): cùng hàng với nút gán ảnh
`bBenutzerBitmapZuweisen` có `bBenutzerBitmapExportieren` ("&Export",
TSavePictureDialog sdBenutzerBitmapExportieren, title "Export bitmap"); handler
ghi NGUYÊN ảnh gốc ra file người dùng chọn, không áp lật ngang/dọc. JPAKMA
(ImageDialogSheet.java) không có nút này.

  TC7-124  Nút Export tồn tại, chỉ bật khi thật sự có ảnh.
  TC7-125  export_payload: ảnh vừa chọn > ảnh nhúng (hex) > file URL.
  TC7-126  Bấm Export ghi tệp đúng nội dung ảnh gốc (kể cả khi đang lật) và
           KHÔNG sửa model -> tệp .pap không đổi.
  TC7-127  Chọn đuôi khác định dạng gốc -> chuyển mã bằng Qt; không có ảnh ->
           báo trên dòng trạng thái, không sinh tệp.
"""
from pathlib import Path

import pytest
from PyQt6.QtGui import QColor, QImage, QPixmap
from PyQt6.QtWidgets import QFileDialog

from gui.dlg.image_dialog_sheet import ImageDialogSheet
from gui.dlg.property_dialog import PropertyDialog
from gui.widget.image_widget import ImageWidget
from model.widget_model import WidgetModel
from util.constants import ATTR_IMAGE_DATA, ATTR_IMAGE_FLIP_H, ATTR_IMAGE_URL


def make_sheet(qtbot, widget=None, model=None):
    """Sheet có owner thật (PropertyDialog) để _current_model() lấy được model."""
    if widget is None:
        widget = ImageWidget(name="Bild1")
    if model is None:
        model = widget.model
    dlg = PropertyDialog(model, widget=widget)
    qtbot.addWidget(dlg)
    sheet = ImageDialogSheet(dlg)
    qtbot.addWidget(sheet)
    return sheet, model


def make_png(path: Path, color=QColor(200, 30, 30), size=(9, 7)) -> Path:
    img = QImage(size[0], size[1], QImage.Format.Format_ARGB32)
    img.fill(color)
    assert img.save(str(path), "PNG")
    return path


def make_bmp(path: Path, size=(6, 5)) -> Path:
    img = QImage(size[0], size[1], QImage.Format.Format_ARGB32)
    img.fill(QColor(10, 200, 10))
    assert img.save(str(path), "BMP")
    return path


# ----------------------------------------------------------------------------
# TC7-124 — nút Export và trạng thái bật/tắt
# ----------------------------------------------------------------------------
def test_tc7_124_export_button_enabled_only_with_image(qtbot, tmp_path):
    url = str(make_png(tmp_path / "a.png"))
    sheet, model = make_sheet(qtbot)
    assert sheet.btn_export.text() == "Export image..."
    assert sheet.btn_export.isEnabled() is False

    # Mở hộp thoại cho đối tượng đã có URL ảnh -> bật
    model.put(ATTR_IMAGE_URL, url)
    sheet.load_properties(model)
    assert sheet.btn_export.isEnabled() is True

    # Ảnh nhúng (không cần file trên máy) -> bật
    only_embed = WidgetModel("Bild2")
    only_embed.put(ATTR_IMAGE_DATA, Path(url).read_bytes().hex().upper())
    sheet2, _ = make_sheet(qtbot, model=only_embed)
    sheet2.load_properties(only_embed)
    assert sheet2.btn_export.isEnabled() is True

    # URL trỏ tệp không tồn tại (mở tệp ở máy khác) -> không bật
    ghost = WidgetModel("Bild3")
    ghost.put(ATTR_IMAGE_URL, str(tmp_path / "khong_ton_tai.png"))
    sheet3, _ = make_sheet(qtbot, model=ghost)
    sheet3.load_properties(ghost)
    assert sheet3.btn_export.isEnabled() is False

    # Bấm Remove image -> tắt lại
    sheet._selected_path = url
    sheet._on_remove_image()
    assert sheet.btn_export.isEnabled() is False


# ----------------------------------------------------------------------------
# TC7-125 — thứ tự ưu tiên của nội dung xuất
# ----------------------------------------------------------------------------
def test_tc7_125_export_payload_priority(qtbot, tmp_path):
    png_a = make_png(tmp_path / "a.png", QColor(200, 30, 30))
    png_b = make_png(tmp_path / "b.png", QColor(30, 30, 200))
    raw_a, raw_b = png_a.read_bytes(), png_b.read_bytes()

    # Không có gì -> rỗng
    sheet, model = make_sheet(qtbot)
    sheet.load_properties(model)
    assert sheet.export_payload() == (b"", "")

    # URL trong model
    model.put(ATTR_IMAGE_URL, str(png_a))
    sheet.load_properties(model)
    data, name = sheet.export_payload()
    assert data == raw_a and name == "a.png"

    # Ảnh nhúng thắng URL (nhúng là ảnh thật mà tệp .pap đang mang)
    model.put(ATTR_IMAGE_DATA, raw_b.hex().upper())
    sheet.load_properties(model)
    data, name = sheet.export_payload()
    assert data == raw_b
    assert name == "a.png", "Tên gợi ý lấy theo URL, không bịa tên mới"

    # Ảnh vừa chọn trong hộp thoại thắng tất cả (chưa kịp lưu vào model)
    sheet._selected_path = str(png_a)
    data, name = sheet.export_payload()
    assert data == raw_a and name == "a.png"

    # Ảnh nhúng không kèm URL -> tên gợi ý theo đối tượng + đuôi thật
    only_embed = WidgetModel("Bild2")
    only_embed.put(ATTR_IMAGE_DATA, raw_b.hex().upper())
    sheet2, _ = make_sheet(qtbot, model=only_embed)
    sheet2.load_properties(only_embed)
    data, name = sheet2.export_payload()
    assert data == raw_b and name == "Bild2.png"


# ----------------------------------------------------------------------------
# TC7-126 — ghi tệp đúng ảnh gốc, không sửa model
# ----------------------------------------------------------------------------
def test_tc7_126_export_writes_original_and_leaves_model(qtbot, tmp_path,
                                                         monkeypatch):
    src = make_png(tmp_path / "a.png")
    raw = src.read_bytes()
    out = tmp_path / "export" / " copied.png"
    out.parent.mkdir()

    sheet, model = make_sheet(qtbot)
    model.put(ATTR_IMAGE_URL, str(src))
    model.put(ATTR_IMAGE_FLIP_H, 1)      # PAKMA xuất ảnh gốc, bỏ qua cờ lật
    sheet.load_properties(model)
    before = dict(model.data)

    monkeypatch.setattr(QFileDialog, "getSaveFileName",
                        staticmethod(lambda *a, **k: (str(out), "")))
    sheet._on_export_image()

    assert out.read_bytes() == raw
    assert dict(model.data) == before, "Export không được sửa model"
    assert "copied.png" in sheet.lbl_status.text()

    # Tên không có phần mở -> nối đuôi theo định dạng ảnh thật (như PAKMA '.bmp')
    out2 = tmp_path / "export" / "noext"
    monkeypatch.setattr(QFileDialog, "getSaveFileName",
                        staticmethod(lambda *a, **k: (str(out2), "")))
    sheet._on_export_image()
    assert Path(str(out2) + ".png").read_bytes() == raw


# ----------------------------------------------------------------------------
# TC7-127 — chuyển mã khi đổi đuôi; không có ảnh thì chỉ báo
# ----------------------------------------------------------------------------
def test_tc7_127_convert_format_and_missing_image(qtbot, tmp_path, monkeypatch):
    src = make_png(tmp_path / "a.png", QColor(200, 30, 30), size=(9, 7))
    out = tmp_path / "as.bmp"

    sheet, model = make_sheet(qtbot)
    model.put(ATTR_IMAGE_URL, str(src))
    sheet.load_properties(model)

    monkeypatch.setattr(QFileDialog, "getSaveFileName",
                        staticmethod(lambda *a, **k: (str(out), "")))
    sheet._on_export_image()

    # Đuôi .bmp nhưng ảnh gốc là PNG -> tệp ra phải thật sự là BMP
    data = out.read_bytes()
    assert data[:2] == b"BM"
    assert ImageDialogSheet.sniff_image_format(data) == "bmp"
    pm = QPixmap()
    assert pm.loadFromData(data)
    assert pm.size().width() == 9 and pm.size().height() == 7

    # BMP -> PNG cũng chuyển được
    out2 = tmp_path / "as.png"
    bmp = make_bmp(tmp_path / "c.bmp")
    model.put(ATTR_IMAGE_URL, str(bmp))
    sheet.load_properties(model)
    monkeypatch.setattr(QFileDialog, "getSaveFileName",
                        staticmethod(lambda *a, **k: (str(out2), "")))
    sheet._on_export_image()
    assert out2.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"

    # Không có ảnh -> báo trên nhãn trạng thái, không hộp thoại chặn, không tệp
    empty, _m = make_sheet(qtbot)
    empty.load_properties(WidgetModel("Bild9"))
    target = tmp_path / "never.bmp"
    monkeypatch.setattr(QFileDialog, "getSaveFileName",
                        staticmethod(lambda *a, **k: (str(target), "")))
    empty._on_export_image()
    assert empty.lbl_status.text() == "No image to export"
    assert not target.exists()


# ----------------------------------------------------------------------------
# Chuỗi mới phải có mặt ở cả 3 ngôn ngữ (khoá dialog.export_* đi kèm 0.7.24)
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("lang", ("vi", "en", "de"))
def test_export_keys_translated(lang):
    import json
    catalog = json.loads(
        (Path(__file__).resolve().parents[1] / "resources" / "i18n" /
         f"{lang}.json").read_text(encoding="utf-8"))["dialog"]
    for key in ("export_image", "export_image_title", "export_no_image",
                "export_done", "export_failed"):
        assert catalog.get(key), f"{lang}.json thiếu dialog.{key}"
