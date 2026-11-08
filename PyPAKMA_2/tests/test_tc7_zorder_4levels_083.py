# -*- coding: utf-8 -*-
"""
Kiem tu tu dong cho goi 0.8.3 - thu tu chong hinh (z-order) du 4 bac.

Bo nay N NOI TIEP danh so TC7 cua goi toolbar run-controls (ket thuc o
TC7-201). Doi chieu PAKMA 2002 (bEbenenGruppeHoch/Runter): ngoai len-dinh /
xuong-day, can nang/ha TUNG BAC de xep chen chinh xac giua cac hinh chong nhau.

Noi dung:
  TC7-202  move_forward/move_back chi dich dung MOT bac (khong nhay len dinh
           hay xuong day); van undo duoc qua command_processor.
  TC7-203  Menu chuot phai muc Z-Order hien du 4 dong theo thu tu: Bring to
           Front / Bring Forward / Send Backward / Send to Back.
"""
from gui.widget.widget_panel import WidgetPanel
from gui.widget.pm_widgets import PMConstantWidget


def _front_to_back(widgets):
    """Tra ve ten widget sap xep tu tren cung xuong duoi theo zValue."""
    return [w._test_tag for w in sorted(widgets, key=lambda w: -w.zValue())]


def _make_panel_with_stack():
    """Panel that (co command_processor) + 3 khoi PM chong nhau A<day, B, C<ngoi."""
    panel = WidgetPanel(width=600, height=600)
    widgets = []
    for tag, z in (("A", 1.0), ("B", 2.0), ("C", 3.0)):
        w = PMConstantWidget(name=tag.lower())
        w._test_tag = tag
        panel.addItem(w)
        # zValue cao hon = ngoi tren cung (trung voi thu tu rank cua ZOrderCommand).
        w.setZValue(z)
        widgets.append(w)
    by_tag = {w._test_tag: w for w in widgets}
    return panel, by_tag


# ------------------------------------------------------------- TC7-202

def test_tc7_202_nang_ha_tung_bac_dung_mot_bac():
    panel, by_tag = _make_panel_with_stack()
    a, b, c = by_tag["A"], by_tag["B"], by_tag["C"]

    # Trang thai ban dau: C (ngoi) > B > A (day).
    assert _front_to_back([a, b, c]) == ["C", "B", "A"]

    # A dang duoi cung -> nang mot bac: chi vuot B, van duoi C (khong nhay len dinh).
    a.move_forward()
    assert _front_to_back([a, b, c]) == ["C", "A", "B"], \
        "move_forward phai dich A len dung MOT bac"

    # A bay gio o gia -> ha mot bac: ve lai duoi B.
    a.move_back()
    assert _front_to_back([a, b, c]) == ["C", "B", "A"], \
        "move_back phai dich A xuong dung MOT bac"

    # C dang tren cung -> ha mot bac: xuong duoi B nhung van tren A.
    c.move_back()
    assert _front_to_back([a, b, c]) == ["B", "C", "A"]

    # Undo cua lenh bac-nhat: tro ve dinh (C len dau B).
    assert panel.command_processor.undo() is True
    assert _front_to_back([a, b, c]) == ["C", "B", "A"]


# ------------------------------------------------------------- TC7-203

def test_tc7_203_menu_z_order_du_4_muc_theo_thu_tu():
    panel, by_tag = _make_panel_with_stack()
    w = by_tag["A"]

    menu = w.get_context_menu()
    zsub = next(
        (act.menu() for act in menu.actions()
         if act.menu() is not None
         and "Bring to Front" in [a.text() for a in act.menu().actions() if a.text()]),
        None,
    )
    assert zsub is not None, "phai tim thay menu con Z-Order"

    texts = [a.text() for a in zsub.actions() if a.text()]
    assert texts == [
        "Bring to Front",
        "Bring Forward",
        "Send Backward",
        "Send to Back",
    ], f"menu Z-Order phai du 4 dong theo thu tu, nhan duoc: {texts}"


def test_context_menu_has_top_level_delete():
    panel, by_tag = _make_panel_with_stack()
    w = by_tag["A"]
    menu = w.get_context_menu()
    root_actions = [a.text().split("\t")[0].strip() for a in menu.actions() if not a.isSeparator()]
    assert "Delete" in root_actions, f"Delete action phai co mat o cap ngoai cung cua context menu: {root_actions}"

