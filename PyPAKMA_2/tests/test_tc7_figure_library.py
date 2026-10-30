# -*- coding: utf-8 -*-
"""
Kiểm thử thư viện hình mẫu dựng sẵn (0.7.13, TC7-51 -> TC7-55).

  TC7-51  Catalog 31 hình khớp đúng tệp PNG: đủ, đúng kích thước, mở được.
  TC7-52  Tab Image liệt kê đủ nút; bấm nút -> chọn ảnh và BẬT Embed.
  TC7-53  Mở lại hộp thoại: ảnh đang dùng là hình mẫu được đánh dấu lại.
  TC7-54  Cả ba ngôn ngữ vi/en/de đều có đủ khoá figures.*.
  TC7-55  ImageWidget giữ tỉ lệ ảnh khi "Scale to fit" (không kéo méo).
"""
import json
from pathlib import Path

from PyQt6.QtGui import QPixmap

from gui.dlg.image_dialog_sheet import ImageDialogSheet
from gui.widget.image_widget import ImageWidget
from model.widget_model import WidgetModel
from util.constants import ATTR_IMAGE_URL
from util.figure_library import FIGURES, figure_by_legacy, figure_path

I18N_DIR = Path(__file__).resolve().parent.parent / "resources" / "i18n"


# ---------------------------------------------------------------- TC7-51

def test_tc7_51_catalog_covers_every_png(qapp):
    """TC7-51: catalog và thư mục resources/figures khớp nhau từng tệp."""
    assert len(FIGURES) == 31

    folder = Path(figure_path(FIGURES[0])).parent
    on_disk = {p.name for p in folder.glob("*.png")}
    assert {f.file for f in FIGURES} == on_disk, "Catalog phải khớp đúng tệp PNG"

    for figure in FIGURES:
        pm = QPixmap(figure_path(figure))
        assert not pm.isNull(), figure.file
        assert (pm.width(), pm.height()) == (figure.width, figure.height), figure.file

    # Nhận diện theo tên resource gốc của PAKMA (để đọc .pap cũ).
    assert figure_by_legacy("FAHRRAD").key == "fahrrad"
    assert figure_by_legacy("jogger_lauf").key == "jogger_lauf"
    assert figure_by_legacy("khong-co") is None


# ---------------------------------------------------------------- TC7-52

def test_tc7_52_sheet_lists_and_picks_figures(qtbot):
    """TC7-52: bấm một hình mẫu -> chọn đúng tệp, bật Embed, hiện preview."""
    sheet = ImageDialogSheet()
    qtbot.addWidget(sheet)

    assert len(sheet.figure_buttons) == len(FIGURES)
    assert all(btn.toolTip() for _figure, btn in sheet.figure_buttons), \
        "Mỗi nút phải có tooltip đã dịch"

    figure, btn = sheet.figure_buttons[0]
    btn.click()
    assert sheet._selected_path == figure_path(figure)
    assert sheet.cb_embed.isChecked() is True, "Hình mẫu phải nhúng để .pap tự chứa"
    assert sheet.preview.scene().items(), "Phải có ảnh xem trước"


# ---------------------------------------------------------------- TC7-53

def test_tc7_53_existing_figure_is_highlighted(qtbot):
    """TC7-53: mở lại hộp thoại -> nút của hình đang dùng được đánh dấu."""
    sheet = ImageDialogSheet()
    qtbot.addWidget(sheet)

    model = WidgetModel()
    model.put(ATTR_IMAGE_URL, figure_path(FIGURES[3]))
    sheet.load_properties(model)

    checked = [figure.key for figure, btn in sheet.figure_buttons if btn.isChecked()]
    assert checked == [FIGURES[3].key]

    # Ảnh tự chọn từ máy không khớp hình mẫu nào -> bỏ đánh dấu hết.
    sheet._highlight_figure("C:/tmp/khong-phai-hinh-mau.png")
    assert not any(btn.isChecked() for _figure, btn in sheet.figure_buttons)


# ---------------------------------------------------------------- TC7-54

def test_tc7_54_figure_keys_localized():
    """TC7-54: vi/en/de có đủ nhãn cho mọi hình mẫu."""
    for lang in ("vi", "en", "de"):
        data = json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8"))
        section = data.get("figures") or {}
        assert section.get("title"), f"{lang}: thiếu figures.title"
        for figure in FIGURES:
            assert section.get(figure.key), f"{lang}: thiếu figures.{figure.key}"


# ---------------------------------------------------------------- TC7-55

def test_tc7_55_image_widget_keeps_aspect(qtbot):
    """TC7-55: khung 100x100 với hình 53x27 -> khung vẽ giữ đúng tỉ lệ."""
    widget = ImageWidget(name="Bild1", width=100.0, height=100.0)
    widget.set_image_file(figure_path(FIGURES[0]))  # fahrrad 53x27

    target = widget._image_target_rect()
    assert abs(target.width() / target.height() - 53 / 27) < 0.01
    assert widget.rect().contains(target)

    # Tắt "Scale to fit" -> vẽ đúng kích thước gốc (JPAKMA scaleToFit=false).
    widget.model.put("scale", 0)
    natural = widget._image_target_rect()
    assert (round(natural.width()), round(natural.height())) == (53, 27)
