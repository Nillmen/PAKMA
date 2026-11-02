"""0.8.6 (TC7-94 -> TC7-99): goc xien (Angle of shear) HOAT DONG THAT.

Truoc 0.8.6: `shearangle`/`shearterm` chi duoc OrtSheet luon/nap vao model,
KHONG co cho nao doc de ve -> nhap 100 hay bat cu gia tri nao hinh cung khong
bi lech (chuc nang no).

Fix (gui/widget/widget.py):
- Widget.set_shear_deg(beta_do): ap QTransform().shear(tan(beta), 0) len
  ma trận transform goc cua item (rotation() la tinh chat rieng -> khong xung
  dot). Goi ve (-90, 90] va kep |beta| <= 80 de tan() huu han.
- update_from_model (block 4b): doc `shearangle` (DO) -> ap khi luu dialog
  hoac nap file .pap.
- apply_simulation_step (block 3b): danh gia `shearterm` -> hinh xien chay
  theo cong thuc/thoi gian.

Don vi: model luu DO (OrtSheet luu nguyen van so nguoi dung go), khong doi.
"""
import math

from PyQt6.QtCore import QPointF

from gui.widget.widget_panel import WidgetPanel
from gui.widget.rect_widget import RectWidget
from gui.widget.triangle_widget import TriangleWidget
from util.constants import ATTR_SHEAR_ANGLE, ATTR_TERM_SHEAR_ANGLE


def _rect(qtbot, **_):
    scene = WidgetPanel(width=600, height=600)
    scene.setSceneRect(0, 0, 600, 600)
    r = RectWidget(name="h1")
    r.setPos(QPointF(300, 300))
    scene.addItem(r)
    return r


# ------------------------------------------------------------- TC7-94

def test_tc7_94_dat_shear_ap_dung_he_so_tan(qtbot):
    """Goi set_shear_deg(30) -> item mang he so xien ngang tan(30) o m21."""
    r = _rect(qtbot)
    r.set_shear_deg(30.0)
    t = r.transform()
    assert t.m21() == round(math.tan(math.radians(30.0)), 12) or \
        abs(t.m21() - math.tan(math.radians(30.0))) < 1e-9
    assert abs(t.m11() - 1.0) < 1e-9          # khong phong to/thu
    assert abs(t.m12()) < 1e-9                # chi xien ngang (x theo y)


# ------------------------------------------------------------- TC7-95

def test_tc7_95_update_from_model_doc_shearangle(qtbot):
    """Duong thiet ke: model shearangle=45 (DO) -> update_from_model ap xien tan(45)=1."""
    r = _rect(qtbot)
    r.model.put(ATTR_SHEAR_ANGLE, 45.0)
    r.update_from_model()
    assert abs(r.transform().m21() - math.tan(math.radians(45.0))) < 1e-9


# ------------------------------------------------------------- TC7-96

def test_tc7_96_shear_0_khong_lam_bien_dang(qtbot):
    """0 do = dung thang: ma tran xien la identity (m21 = 0)."""
    r = _rect(qtbot)
    r.set_shear_deg(45.0)
    assert abs(r.transform().m21()) > 0.5
    r.set_shear_deg(0.0)
    assert abs(r.transform().m21()) < 1e-12
    assert r.transform().isIdentity()


# ------------------------------------------------------------- TC7-97

def test_tc7_97_goc_100_khong_vo_hanh_meo_lon(qtbot):
    """ nguoi dung hoi: nhap 100 -> tan(100) am, meo nguoc rat manh, van huu han."""
    r = _rect(qtbot)
    r.set_shear_deg(100.0)
    sh = r.transform().m21()
    assert math.isfinite(sh)
    assert sh < 0                              # 100 do -> xien nguoc
    assert abs(sh - math.tan(math.radians(-80.0))) < 1e-9


# ------------------------------------------------------------- TC7-98

def test_tc7_98_runtime_shearterm_chay_theo_t(qtbot):
    """Duong thoi gian: shearterm = '2*t' -> tai t=10 hinh xien 20 do."""
    r = _rect(qtbot)
    r.model.put(ATTR_TERM_SHEAR_ANGLE, "2*t")
    r.apply_simulation_step(10.0, {})
    assert abs(r.transform().m21() - math.tan(math.radians(20.0))) < 1e-9


# ------------------------------------------------------------- TC7-99

def test_tc7_99_widget_khong_ho_tro_shear_bo_qua(qtbot):
    """TriangleWidget supports_shear=False -> set_shear_deg khong doi transform."""
    scene = WidgetPanel(width=600, height=600)
    scene.setSceneRect(0, 0, 600, 600)
    tri = TriangleWidget(name="t1")
    tri.setPos(QPointF(300, 300))
    scene.addItem(tri)
    assert getattr(tri, "supports_shear", False) is False
    tri.set_shear_deg(45.0)
    assert tri.transform().isIdentity()
