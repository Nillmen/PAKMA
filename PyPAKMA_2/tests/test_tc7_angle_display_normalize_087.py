"""0.8.7 (TC7-100 -> TC7-105): roi o goc -> tu viet lai SO tuong duong gon hon.

Yeu cau nguoi dung: go 9999999999 vao "Angle of rotation"/"Angle of shear" thi
sau khi roi khoi textbox, o phai hien gia tri THAT duoc ap dung (279 / -80),
khong de nguyen so khong.

Triet ly (giong Unity/Blender): KHONG chan so lon - chi quy ve dang tuong duong.
- Rotation: [0, 360) do hoac [0, 2pi) rad (Qt quay 9999999999° y het 279°).
- Shear: giong 1-1 widget.set_shear_deg - goi (-90, 90] + kep |beta| <= 80.
- Cong thuc (khong phai so thuan): GIU NGUYEN, khong bao tu sua chu nguoi dung.
"""
import math

from gui.dlg.ort_sheet import AngleControls


def _goi_editing_finished(field):
    """Mô phỏng rời ô: editingFinished là tín hiệu nên emit trực tiếp được."""
    field.editingFinished.emit()


# ------------------------------------------------------------- TC7-100

def test_tc7_100_rotation_so_lon_quy_ve_0_360(qtbot):
    c = AngleControls()
    c.edit_angle.setText("9999999999")
    _goi_editing_finished(c.edit_angle)
    assert c.edit_angle.text() == str(int(9999999999 % 360))      # "279"


# ------------------------------------------------------------- TC7-101

def test_tc7_101_rotation_am_quy_ve_duong(qtbot):
    c = AngleControls()
    c.edit_angle.setText("-45")
    _goi_editing_finished(c.edit_angle)
    assert c.edit_angle.text() == "315"


# ------------------------------------------------------------- TC7-102

def test_tc7_102_rotation_rad_quy_ve_0_2pi(qtbot):
    c = AngleControls()
    c.rad_rad.setChecked(True)
    c.edit_angle.setText("7")
    _goi_editing_finished(c.edit_angle)
    assert abs(float(c.edit_angle.text()) - (7.0 % (2 * math.pi))) < 1e-6


# ------------------------------------------------------------- TC7-103

def test_tc7_103_shear_so_lon_hien_dung_gia_tri_ap_dung(qtbot):
    """9999999999 -> goi (-90,90] = -81 -> kep -80; 100 -> -80; 20 giu nguyen."""
    c = AngleControls()
    c.edit_shear.setText("9999999999")
    _goi_editing_finished(c.edit_shear)
    assert c.edit_shear.text() == "-80"
    c.edit_shear.setText("100")
    _goi_editing_finished(c.edit_shear)
    assert c.edit_shear.text() == "-80"
    c.edit_shear.setText("20")
    _goi_editing_finished(c.edit_shear)
    assert c.edit_shear.text() == "20"


# ------------------------------------------------------------- TC7-104

def test_tc7_104_cong_thuc_khong_bi_dong(qtbot):
    """KHONG tu sua cong thuc: 'theta(t)'/'2*t' roi o van nguyen van."""
    c = AngleControls()
    c.edit_angle.setText("theta(t)")
    _goi_editing_finished(c.edit_angle)
    assert c.edit_angle.text() == "theta(t)"
    c.edit_shear.setText("2*t")
    _goi_editing_finished(c.edit_shear)
    assert c.edit_shear.text() == "2*t"


# ------------------------------------------------------------- TC7-105

def test_tc7_105_so_hien_thi_cho_ra_cung_hinh_dang(qtbot):
    """Gia tri o sau quy doi PHAI cho he so xien giong het gia tri cu (widget
    set_shear_deg duoc goi bang so nao thi hinh cung xoay - dong bo 1-1)."""
    from PyQt6.QtCore import QPointF
    from gui.widget.widget_panel import WidgetPanel
    from gui.widget.rect_widget import RectWidget
    scene = WidgetPanel(width=600, height=600)
    scene.setSceneRect(0, 0, 600, 600)
    r = RectWidget(name="h1")
    r.setPos(QPointF(300, 300))
    scene.addItem(r)
    c = AngleControls()
    c.edit_shear.setText("9999999999")
    _goi_editing_finished(c.edit_shear)
    r.set_shear_deg(9999999999.0)
    sh_cu = r.transform().m21()
    r.set_shear_deg(float(c.edit_shear.text()))
    assert abs(r.transform().m21() - sh_cu) < 1e-12


# ------------------------------------------------------------- TC7-106

def test_tc7_106_bo_gan_chung_ap_dung_cho_moi_o_goc(qtbot):
    """`install_angle_wrap` là bộ dùng chung: radian gói [0,2pi), công thức
    không bị động — endpunkt/pin/chain/multi đều nối qua nó nên chỉ cần
    test trực tiếp một lần (không nhân bản 4 sheet)."""
    from PyQt6.QtWidgets import QLineEdit
    from gui.input.formula_line_edit import install_angle_wrap

    field = QLineEdit()
    qtbot.addWidget(field)
    install_angle_wrap(field, lambda: False)      # radian (chain/multi)
    field.setText("9")
    field.editingFinished.emit()
    assert abs(float(field.text()) - (9.0 % (2 * math.pi))) < 1e-6

    field.setText("phi(t)")
    field.editingFinished.emit()
    assert field.text() == "phi(t)"               # công thức giữ nguyên
