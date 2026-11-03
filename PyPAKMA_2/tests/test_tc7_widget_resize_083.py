"""Hoi quy 0.8.3 (TC7-190 -> TC7-192): o nhap lieu (EditWidget) keo resize bi loi.

Nguoi dung bao: "input field khong phong to / thu nho duoc". Do khong phai thiet
ke co y (EditWidget dat is_resizable = True, co 8 diem neo) - day la loi crash im
lang. Nguyen nhan: lop co so Widget.setRect(r, update_pivot) duoc continue_resizing
goi bang setRect(..., update_pivot=True), nhung EditWidget ghi de setRect(r) THIEU
tham so update_pivot -> TypeError moi keo resize -> o gi nguyen kich thuoc.

Polymorphism phai giu dung chu ky: moi lop ghi de setRect deu phai nhan
update_pivot va chuyen xuong lop co (polygon_widget da dung, chi EditWidget thieu).
"""
from PyQt6.QtCore import QPointF

from conftest import put_on_scene
from gui.widget.edit_widget import EditWidget
from gui.widget.polygon_widget import PolygonWidget
from gui.widget.resize_handle import HandlePosition
from gui.widget.widget import Widget


def _keo(scene, w, goi, dx, dy):
    """Mo phong keo mot diem neo resize tren Scene (bat dau tu can cua goi)."""
    c = w.scenePos()
    r = w.rect()
    neo = {
        HandlePosition.RIGHT: QPointF(c.x() + r.width() / 2, c.y()),
        HandlePosition.BOTTOM: QPointF(c.x(), c.y() + r.height() / 2),
    }[goi]
    w.start_resizing(goi, neo)
    w.continue_resizing(goi, QPointF(neo.x() + dx, neo.y() + dy))
    w.end_resizing()


# ------------------------------------------------------------- TC7-190

def test_tc7_190_o_nhap_lieu_keo_resize_duoc(qapp):
    """Loi nguoi dung bao: o nhap lieu khong phong/thu duoc. Sau fix, keo RIGHT
    lam be rong tang, keo BOTTOM lam chieu cao tang - khong con TypeError."""
    w = EditWidget("e1")
    put_on_scene(w)
    rong_cu, cao_cu = w.rect().width(), w.rect().height()

    _keo(None, w, HandlePosition.RIGHT, 60, 0)
    assert w.rect().width() > rong_cu

    _keo(None, w, HandlePosition.BOTTOM, 0, 40)
    assert w.rect().height() > cao_cu


# ------------------------------------------------------------- TC7-191

def test_tc7_191_chu_ky_setRect_cua_moi_widget_co_dieu_kien_update_pivot(qapp):
    """Khoa chat lou loi: moi lop ghi de setRect phai con chap nhan update_pivot
    nhu lop co so, neu khong continue_resizing se crash rieng widget do."""
    import inspect
    for cls in (Widget, EditWidget, PolygonWidget):
        tham_so = inspect.signature(cls.setRect).parameters
        assert "update_pivot" in tham_so, f"{cls.__name__}.setRect thieu update_pivot"


# ------------------------------------------------------------- TC7-192

def test_tc7_192_keo_resize_khong_vang_mat_gia_tri(qapp):
    """Keo resize luc dang mo inline editor phai tu luu gia tri (khong lot noi
    dung), va gia tri so van con sau khi do kich thuoc."""
    w = EditWidget("e2")
    put_on_scene(w)
    w.model.put("value", "3.5")
    _keo(None, w, HandlePosition.RIGHT, 50, 0)
    assert w.get_value() == "3.5"
