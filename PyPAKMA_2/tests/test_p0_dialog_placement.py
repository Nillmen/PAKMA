# -*- coding: utf-8 -*-
"""Test P0.1 (Phan J - Buoc 1): gioi han kich thuoc PropertyDialog theo man hinh,
dat vi tri ne doi tuong dang chon, va gioi han chieu cao bang luat su kien."""
import pytest
from PyQt6.QtCore import QRect, QSize
from PyQt6.QtWidgets import QGraphicsScene, QGraphicsView

from gui.dlg.dialog_scroll_fit import (
    compute_bounded_dialog_size,
    compute_non_overlapping_pos,
    dialog_available_bounds,
    item_global_rect,
)
from gui.dlg.on_change_script_sheet import OnChangeScriptSheet
from gui.dlg.property_dialog import PropertyDialog
from gui.widget.rect_widget import RectWidget
from model.widget_model import WidgetModel


@pytest.mark.parametrize("w,h", [(600, 500), (1024, 700), (1280, 800)])
def test_compute_bounded_dialog_size_respects_screen_ratios(w, h):
    avail = QRect(0, 0, w, h)
    init_sz, min_sz = compute_bounded_dialog_size(avail)
    assert init_sz.width() <= min(420, int(w * 0.6))
    assert init_sz.height() <= min(520, int(h * 0.7))
    assert min_sz.width() <= init_sz.width()
    assert min_sz.height() <= init_sz.height()
    assert init_sz.height() < h


def test_compute_non_overlapping_pos_prefers_right_then_left():
    bounds = QRect(0, 0, 1280, 800)
    dlg_size = QSize(420, 480)

    # Vat o ben trai -> dat hop thoai ben PHAI, khong chong lan
    anchor_left = QRect(100, 150, 80, 60)
    pos_r = compute_non_overlapping_pos(dlg_size, anchor_left, bounds, gap=24)
    dlg_rect_r = QRect(pos_r, dlg_size)
    assert not dlg_rect_r.intersects(anchor_left)
    assert pos_r.x() >= anchor_left.right() + 24
    assert bounds.contains(dlg_rect_r)

    # Vat sat mep phai -> dat hop thoai ben TRAI, khong chong lan
    anchor_right = QRect(1100, 150, 100, 60)
    pos_l = compute_non_overlapping_pos(dlg_size, anchor_right, bounds, gap=24)
    dlg_rect_l = QRect(pos_l, dlg_size)
    assert not dlg_rect_l.intersects(anchor_right)
    assert dlg_rect_l.right() <= anchor_right.left() - 24
    assert bounds.contains(dlg_rect_l)

    # Vat o nua phai man hinh nhung ben phai VAN du cho cho hop thoai:
    # phai chon ben TRAI vi vung trong ben trai rong hon ben phai!
    anchor_mid_right = QRect(760, 300, 60, 60)  # left_space=760 > right_space=460 (>= 420+24)
    pos_widest = compute_non_overlapping_pos(dlg_size, anchor_mid_right, bounds, gap=24)
    dlg_rect_w = QRect(pos_widest, dlg_size)
    assert not dlg_rect_w.intersects(anchor_mid_right)
    assert dlg_rect_w.right() <= anchor_mid_right.left() - 24
    assert bounds.contains(dlg_rect_w)

    # Vat o nua trai -> chon ben PHAI (vung trong rong hon) va can giua doc quanh vat
    anchor_mid_left = QRect(320, 380, 60, 40)  # right_space=900 > left_space=320
    pos_r2 = compute_non_overlapping_pos(dlg_size, anchor_mid_left, bounds, gap=24)
    dlg_rect_r2 = QRect(pos_r2, dlg_size)
    assert not dlg_rect_r2.intersects(anchor_mid_left)
    assert pos_r2.x() >= anchor_mid_left.right() + 24
    assert abs(dlg_rect_r2.center().y() - anchor_mid_left.center().y()) <= 2
    assert bounds.contains(dlg_rect_r2)


def test_compute_non_overlapping_pos_uses_vertical_or_clamped_fallback():
    # Man hinh nho 600x500: hop thoai 360x350 luon nam gon trong bounds
    bounds = QRect(0, 0, 600, 500)
    dlg_size = QSize(360, 350)
    anchor = QRect(20, 20, 120, 80)

    pos = compute_non_overlapping_pos(dlg_size, anchor, bounds, gap=24)
    dlg_rect = QRect(pos, dlg_size)
    assert bounds.contains(dlg_rect)
    # Ben phai anchor (140 + 24 = 164; 164 + 360 = 524 <= 600) -> khong chong lan
    assert not dlg_rect.intersects(anchor)

    # Truong hop man hinh qua nho khong co cho 0-overlap -> van clamp trong bounds
    # va chon mep it chong lan nhat (khong de giua vat)
    tiny_bounds = QRect(0, 0, 450, 400)
    center_anchor = QRect(40, 40, 120, 120)
    pos_fb = compute_non_overlapping_pos(QSize(340, 320), center_anchor, tiny_bounds, gap=24)
    dlg_rect_fb = QRect(pos_fb, QSize(340, 320))
    assert tiny_bounds.contains(dlg_rect_fb)
    # Phai day sat mep phai (x = 450 - 340 = 110) thay vi dat x = 40 de kin vat
    assert pos_fb.x() > center_anchor.left()


def test_property_dialog_bounded_size_and_table_height_and_placement(qtbot):
    scene = QGraphicsScene(0, 0, 800, 600)
    view = QGraphicsView(scene)
    view.resize(800, 600)
    view.show()
    qtbot.addWidget(view)

    wm = WidgetModel("Rect1")
    rect = RectWidget(wm)
    rect.setPos(80, 120)
    scene.addItem(rect)

    dlg = PropertyDialog(wm, parent=view, widget=rect)
    sheet = OnChangeScriptSheet(owner=dlg)
    dlg.add_sheet(sheet)

    # Bang luat su kien da bi gioi han chieu cao de khong chiem trong vo ich
    assert 100 <= sheet.table.minimumHeight() <= 140
    assert sheet.table.maximumHeight() == 220

    avail = dialog_available_bounds(dlg)
    assert dlg.minimumHeight() <= 360
    assert dlg.height() <= min(520, int(avail.height() * 0.7))

    dlg.show()
    qtbot.wait(20)
    assert dlg._positioned_once is True

    anchor = item_global_rect(rect, view=view)
    if anchor is not None and avail.width() >= dlg.width() + anchor.width() + 60:
        assert not dlg.geometry().intersects(anchor)
    dlg.close()


def test_on_change_script_sheet_columns_fit_combo_text(qtbot):
    """Cac cot combo (When/Event/Do/Target) KHONG bi ep chi con mui ten."""
    wm = WidgetModel("btn1")
    dlg = PropertyDialog(wm)
    sheet = OnChangeScriptSheet(owner=dlg)
    dlg.add_sheet(sheet)
    qtbot.addWidget(dlg)

    sheet._on_add_rule()
    for col in (sheet.COL_WIDGET, sheet.COL_EVENT, sheet.COL_ACTION, sheet.COL_TARGET):
        combo = sheet.table.cellWidget(0, col)
        assert combo is not None
        assert sheet.table.columnWidth(col) >= combo.sizeHint().width()
    assert sheet.table.columnWidth(sheet.COL_PARAMS) >= 140

