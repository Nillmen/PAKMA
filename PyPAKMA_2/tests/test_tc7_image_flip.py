# -*- coding: utf-8 -*-
"""
Kiểm thử lật ảnh ngang/dọc (0.7.14, TC7-56 -> TC7-57).

  TC7-56  Tab Image nạp/lưu cờ lật; hàng ô lật chỉ hiện với widget vẽ pixmap;
          cả ba ngôn ngữ có nhãn dialog.flip_horizontal / dialog.flip_vertical.
  TC7-57  ImageWidget vẽ đúng chiều lật quanh tâm (so màu điểm ảnh).
"""
import json
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QImage, QPainter, QPixmap

from gui.dlg.image_dialog_sheet import ImageDialogSheet
from gui.dlg.property_dialog import PropertyDialog
from gui.widget.image_widget import ImageWidget
from gui.widget.rect_widget import RectWidget
from model.widget_model import WidgetModel
from util.constants import ATTR_IMAGE_FLIP_H, ATTR_IMAGE_FLIP_V

I18N_DIR = Path(__file__).resolve().parent.parent / "resources" / "i18n"

RED = QColor("#FF0000")
BLUE = QColor("#0000FF")


def _is_red(color: QColor) -> bool:
    return color.red() > 200 and color.green() < 80 and color.blue() < 80


def _is_blue(color: QColor) -> bool:
    return color.blue() > 200 and color.red() < 80 and color.green() < 80


def _make_pixmap() -> QPixmap:
    """Ảnh 20x10: dải đỏ bên trái (x < 5) và dải xanh trên cùng (y < 3)."""
    pm = QPixmap(20, 10)
    pm.fill(QColor("#FFFFFF"))
    painter = QPainter(pm)
    painter.fillRect(0, 0, 5, 10, RED)
    painter.fillRect(0, 0, 20, 3, BLUE)
    painter.end()
    return pm


def _render(widget) -> QImage:
    """Vẽ widget ra ảnh; widget có rect canh giữa gốc toạ độ nên phải dời."""
    rect = widget.rect()
    image = QImage(int(rect.width()), int(rect.height()),
                   QImage.Format.Format_ARGB32)
    image.fill(QColor("#FFFFFF"))
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
    painter.translate(-rect.left(), -rect.top())
    widget.paint(painter, None)
    painter.end()
    return image


# ---------------------------------------------------------------- TC7-56

def test_tc7_56_sheet_round_trips_flip_flags(qtbot):
    """TC7-56: cờ lật đọc từ model ra ô đánh dấu và ghi ngược lại model."""
    sheet = ImageDialogSheet()
    qtbot.addWidget(sheet)

    model = WidgetModel()
    model.put(ATTR_IMAGE_FLIP_H, 1)
    sheet.load_properties(model)
    assert sheet.cb_flip_h.isChecked() is True
    assert sheet.cb_flip_v.isChecked() is False

    sheet.cb_flip_h.setChecked(False)
    sheet.cb_flip_v.setChecked(True)
    saved = WidgetModel()
    sheet.save_properties(saved)
    assert saved.get(ATTR_IMAGE_FLIP_V) == 1
    assert not saved.contains(ATTR_IMAGE_FLIP_H), "Tắt lật thì phải xoá cờ cũ"

    # Hàng ô lật chỉ hiện với widget vẽ được pixmap (Rect chỉ tô kín khung).
    image_sheet = ImageDialogSheet(PropertyDialog(WidgetModel(), widget=ImageWidget(name="Bild1")))
    rect_sheet = ImageDialogSheet(PropertyDialog(WidgetModel(), widget=RectWidget(name="Rect1")))
    qtbot.addWidget(image_sheet)
    qtbot.addWidget(rect_sheet)
    assert image_sheet.flip_row.isVisibleTo(image_sheet) is True
    assert rect_sheet.flip_row.isVisibleTo(rect_sheet) is False

    for lang in ("vi", "en", "de"):
        data = json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8"))
        dialog = data.get("dialog") or {}
        for key in ("flip_horizontal", "flip_vertical"):
            assert dialog.get(key), f"{lang}: thiếu dialog.{key}"


# ---------------------------------------------------------------- TC7-57

def test_tc7_57_paint_flips_around_center(qapp):
    """TC7-57: lật ngang soi gương trái/phải, lật dọc soi gương trên/dưới."""
    widget = ImageWidget(name="Bild1", width=20.0, height=10.0)
    widget._pixmap = _make_pixmap()

    plain = _render(widget)
    assert _is_red(plain.pixelColor(2, 7)), "Mặc định: dải đỏ nằm bên trái"
    assert _is_blue(plain.pixelColor(10, 1))

    widget.model.put(ATTR_IMAGE_FLIP_H, 1)
    flipped_h = _render(widget)
    assert _is_red(flipped_h.pixelColor(17, 7)), "Lật ngang: đỏ sang phải"
    assert _is_blue(flipped_h.pixelColor(10, 1)), "Lật ngang không đổi trên/dưới"

    widget.model.remove(ATTR_IMAGE_FLIP_H)
    widget.model.put(ATTR_IMAGE_FLIP_V, 1)
    flipped_v = _render(widget)
    assert _is_blue(flipped_v.pixelColor(10, 8)), "Lật dọc: xanh xuống dưới"
    assert _is_red(flipped_v.pixelColor(2, 6)), "Lật dọc không đổi trái/phải"

    assert widget.flip_flags() == (False, True)
