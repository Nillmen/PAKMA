# -*- coding: utf-8 -*-
"""
Kiem tu tu dong cho goi 0.8.3 (TC7-171 -> TC7-182): bo dem bo khi tang co chu.

Nguoi dung bao: mo hop Cai dat o co chu 16pt thi TEN KHUNG (QGroupBox) de len
chu ben trong. Do do truc tiep tren 13 hop thoai con phat them lou thu hai cung
nguyen nhan: `font-size: Npx` trong QSS KHONG chay theo app.setFont(), nen nut
van 11px / combo van 12px du user da chon co chu lon nhat.

Mot nguyen nhan - QSS chi nhan don vi px co dinh, khong mo theo co chu - nen
hai lieu phap: (1) le tren cua khung do vung style that cua ten
(SC_GroupBoxLabel) roi moi nong va keo hop thoai cao ra dung bang, (2) px
font-size trong QSS duoc phong theo ti le co chu luc nap.

Lou thu ba cung kieu: chieu rong/cao CO DINH dat bang px trong PYTHON
(setFixedWidth(64), setMinimumHeight(26), setMaximumHeight(28)) cung khong no
theo chu -> o %, combo, spinbox bi cat. TC7-183 -> TC7-189 kiem ba helper
`fit_fixed_width` / `fit_minimum_height` / `install_input_height_fit` khac phuc
ma van gi nguyen hinh dang o 9pt.
"""
import re

import pytest
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (QComboBox, QDialog, QGroupBox, QLabel, QPushButton,
                             QSpinBox, QStyle, QStyleOptionGroupBox, QVBoxLayout,
                             QWidget)

from util.app_settings import (AppSettings, DEFAULT_UI_FONT_SIZE,
                               UI_FONT_SIZE_MAX)
from util.constants import APP_FONT_FAMILY, FILE_DIALOG_QSS
from util.resource_manager import (apply_app_stylesheet, load_stylesheet,
                                   scale_css_font_sizes, ui_font_scale)
from gui.dlg.dialog_scroll_fit import (apply_group_title_clearance,
                                       apply_input_height_fit, fit_fixed_width,
                                       fit_minimum_height, group_title_clearance,
                                       install_group_title_clearance,
                                       install_input_height_fit)

# Le tren ma SettingsDialog._add_group() tu dat (box.setContentsMargins(8, 2, 8, 6)).
LE_THEO_THIET_KE = 2


class _FakeStore:
    """Kho QSettings gia de test khong vit vao registry that."""

    def __init__(self, initial=None):
        self.data = dict(initial or {})

    def value(self, key, default=None):
        return self.data.get(key, default)

    def setValue(self, key, value):
        self.data[key] = value

    def remove(self, key):
        self.data.pop(key, None)

    def sync(self):
        pass


@pytest.fixture
def store():
    """AppSettings gia, tach khoi QSettings that (test doc co chu mac dinh 9pt)."""
    settings = AppSettings(store=_FakeStore())
    AppSettings._instance = settings
    yield settings
    AppSettings._instance = None


@pytest.fixture(autouse=True)
def _lan_font_va_qss(qapp):
    """Tra lai font + stylesheet cua app sau test (qapp dung chung ca phien)."""
    font, css = qapp.font(), qapp.styleSheet()
    yield
    qapp.setFont(font)
    qapp.setStyleSheet(css)


@pytest.fixture
def clearance(qapp):
    """Bat bo loc le ten khung nhu app that (PakmaApplication.setup), roi go bo."""
    filt = install_group_title_clearance(qapp)
    yield filt
    qapp.removeEventFilter(filt)


def _dat_font(qapp, store, size):
    """Dung lai chuoi bo loc cua MainFrame._on_setting_changed khi doi co chu."""
    store.set_ui_font_size(size)
    qapp.setFont(QFont(APP_FONT_FAMILY, size))
    apply_app_stylesheet(qapp)      # nap lai QSS: px font-size duoc phong theo


def _flush(qapp, n=5):
    """Chay vong lap su kien de lich keo cao cua so (singleShot 0) duoc thuc thi."""
    for _ in range(n):
        qapp.processEvents()


def _title_rect(grp):
    """Vung style de ra cho ten khung, theo toa do cua chinh grp."""
    opt = QStyleOptionGroupBox()
    opt.initFrom(grp)
    return grp.style().subControlRect(
        QStyle.ComplexControl.CC_GroupBox, opt,
        QStyle.SubControl.SC_GroupBoxLabel, grp)


def _first_child_top(grp):
    """Dinh cua con truc tiep dau tien ben trong khung (toa do cua grp)."""
    kids = [c for c in grp.children() if isinstance(c, QWidget) and c.isVisible()]
    return min(k.y() for k in kids) if kids else None


def _font_sizes(css):
    """Moi gia tri `font-size: Npx` trong CSS, theo dung thu tu xuat hien."""
    return [int(v) for v in re.findall(r"font-size\s*:\s*(\d+)px", css)]


# ------------------------------------------------------------- TC7-171

def test_tc7_171_scale_css_font_sizes_chi_doan_font_px():
    """Ham phong px: ti le 1.0 khong doi mot chu nao; chi so font-size bi thay,
    cac px khac (margin-top/padding-top/min-height) giu nguyen - khoang le cho
    ten khung do that theo vung style chu khong doan theo ti le (TC7-177)."""
    css = ("QDialog { font-size: 12px }\n"
           "QGroupBox { margin-top: 7px; padding-top: 7px; font-size: 11px }\n"
           "QComboBox { min-height: 26px }")
    assert scale_css_font_sizes(css, 1.0) == css
    assert scale_css_font_sizes(css, UI_FONT_SIZE_MAX / DEFAULT_UI_FONT_SIZE) == (
        "QDialog { font-size: 21px }\n"
        "QGroupBox { margin-top: 7px; padding-top: 7px; font-size: 20px }\n"
        "QComboBox { min-height: 26px }")
    assert scale_css_font_sizes("", 2.0) == ""


# ------------------------------------------------------------- TC7-172

def test_tc7_172_ui_font_scale_theo_cai_dat(store):
    """Ti le phong = co chu dang chon / co chu mac dinh -> 1.0 khi de mac dinh,
    nen ban hang o 9pt khong co bat ky thay doi hinh dang nao."""
    assert ui_font_scale() == pytest.approx(1.0)
    store.set_ui_font_size(UI_FONT_SIZE_MAX)
    assert ui_font_scale() == pytest.approx(UI_FONT_SIZE_MAX / DEFAULT_UI_FONT_SIZE)


# ------------------------------------------------------------- TC7-173

def test_tc7_173_qss_file_duoc_nap_phong_theo_co_chu(store):
    """QSS nap qua resource_manager (mo duoc cho MOI hop thoai trong app) phai
    theo co chu: 9pt giu nguyen tung ki tu, 16pt moi muc font-size deu to hon."""
    mac_dinh = _font_sizes(load_stylesheet(FILE_DIALOG_QSS))
    assert mac_dinh, "QSS hop thoai phai co dinh nghia font-size px"
    store.set_ui_font_size(UI_FONT_SIZE_MAX)
    lon = _font_sizes(load_stylesheet(FILE_DIALOG_QSS))
    assert len(lon) == len(mac_dinh)
    assert all(a < b for a, b in zip(mac_dinh, lon))


# ------------------------------------------------------------- TC7-174

def test_tc7_174_button_font_khong_con_bam_px(store, qapp, qtbot):
    """Lou thu hai cua cung mot nguyen nhan: o 16pt nut van dung 11px vi QSS.
    Sau khi nap lai QSS da phong thi font that cua nut va sizeHint cung to."""
    def _mo_va_do(size):
        _dat_font(qapp, store, size)
        dlg = QDialog()
        qtbot.addWidget(dlg)
        btn = QPushButton("Browse...", dlg)
        dlg.show()
        _flush(qapp)
        return btn.fontInfo().pixelSize(), btn.sizeHint().height()

    px_nho, cao_nho = _mo_va_do(DEFAULT_UI_FONT_SIZE)
    px_lon, cao_lon = _mo_va_do(UI_FONT_SIZE_MAX)
    assert px_lon > px_nho
    assert cao_lon > cao_nho


# ------------------------------------------------------------- TC7-175

def test_tc7_175_qss_gan_lien_cung_theo_co_chu(store, qapp, qtbot):
    """Nhan toa do cua CursorCoordOverlay dat stylesheet ngay trong code (khong
    nam trong file .qss) -> cung phai phong, khong vin 11px mai mai."""
    from gui.widget.cursor_coord_overlay import CursorCoordOverlay

    def _px(size):
        _dat_font(qapp, store, size)
        ov = CursorCoordOverlay()
        qtbot.addWidget(ov)
        ov.show()
        _flush(qapp)
        return ov._lbl.fontInfo().pixelSize()

    assert _px(UI_FONT_SIZE_MAX) > _px(DEFAULT_UI_FONT_SIZE)


# ------------------------------------------------------------- TC7-176

def test_tc7_176_khong_bo_loc_thi_ten_de_len_noi_o_16pt(store, qapp, qtbot):
    """Kiem chung nguoc cho dung cai nguoi dung bao: 16pt, KHONG bat bo loc le
    thi ten it nhat mot khung de chat/phang len noi ben trong."""
    from gui.dlg.settings_dialog import SettingsDialog

    _dat_font(qapp, store, UI_FONT_SIZE_MAX)
    dlg = SettingsDialog()
    qtbot.addWidget(dlg)
    dlg.show()
    _flush(qapp)

    bi_de = [g.title() for g in dlg.findChildren(QGroupBox)
             if _first_child_top(g) is not None
             and _first_child_top(g) <= _title_rect(g).bottom()]
    assert bi_de, "16pt ma khong con choang thi bo loc le khong con ly do ton tai"


# ------------------------------------------------------------- TC7-177

def test_tc7_177_bo_loc_le_xoa_het_choang_o_16pt(store, qapp, qtbot, clearance):
    """Voi bo loc le: ten moi khung phai nam CAO hon noi dung dau tien."""
    from gui.dlg.settings_dialog import SettingsDialog

    _dat_font(qapp, store, UI_FONT_SIZE_MAX)
    dlg = SettingsDialog()
    qtbot.addWidget(dlg)
    dlg.show()
    _flush(qapp)

    nhom = dlg.findChildren(QGroupBox)
    assert nhom, "hop Cai dat phai co khung nhom"
    for grp in nhom:
        assert _first_child_top(grp) > _title_rect(grp).bottom(), grp.title()


# ------------------------------------------------------------- TC7-178

def test_tc7_178_hop_thoai_cao_ra_dung_bang_le_them(store, qapp, qtbot, clearance):
    """Le them bao nhieu thi cua so phai cao ra bay nhieu: khong con hang nao
    bi ep be hon sizeHint (dau hieu nut/checkbox bi cat doc nhu trong anh)."""
    from gui.dlg.settings_dialog import SettingsDialog

    _dat_font(qapp, store, UI_FONT_SIZE_MAX)
    dlg = SettingsDialog()
    qtbot.addWidget(dlg)
    dlg.show()
    _flush(qapp)

    for w in (dlg.btn_browse, dlg.btn_ok, dlg.btn_cancel,
              dlg.chk_print_dialog, dlg.chk_remember_window):
        assert w.height() >= w.sizeHint().height(), w.text()


# ------------------------------------------------------------- TC7-179

def test_tc7_179_o_mac_dinh_hinh_dang_gan_nhur_nguyen(store, qapp, qtbot):
    """Bo loc khong duoc pha hinh dang luc giao dien dung 9pt: le cua tung khung
    chi them toi da 2 px va ca hop thoai cao len khong qua 2 px moi khung."""
    from gui.dlg.settings_dialog import SettingsDialog

    _dat_font(qapp, store, DEFAULT_UI_FONT_SIZE)

    cu = SettingsDialog()
    qtbot.addWidget(cu)
    cu.show()
    _flush(qapp)
    le_cu = [g.layout().contentsMargins().top() for g in cu.findChildren(QGroupBox)]

    filt = install_group_title_clearance(qapp)
    try:
        moi = SettingsDialog()
        qtbot.addWidget(moi)
        moi.show()
        _flush(qapp)
        le_moi = [g.layout().contentsMargins().top() for g in moi.findChildren(QGroupBox)]
    finally:
        qapp.removeEventFilter(filt)

    assert le_cu == [LE_THEO_THIET_KE] * len(le_cu)   # thiet ke cu khong bi dong
    assert all(0 <= new - old <= 2 for new, old in zip(le_moi, le_cu))
    assert 0 <= moi.height() - cu.height() <= 2 * len(le_cu)


# ------------------------------------------------------------- TC7-180

def test_tc7_180_khong_bao_gio_thu_le_thiet_ke(store, qapp, qtbot, clearance):
    """Dialog da tu le rong hon cho de ten thi giu nguyen le cu (bo loc chi
    LON len), nen khong pha vo thiet ke cua nhung noi dung co tinh nang le."""
    _dat_font(qapp, store, UI_FONT_SIZE_MAX)
    dlg = QDialog()
    qtbot.addWidget(dlg)
    grp = QGroupBox("Khung da le rong", dlg)
    inner = QVBoxLayout(grp)
    inner.setContentsMargins(8, 30, 8, 6)     # le rong hon moi can cua 16pt
    inner.addWidget(QLabel("Noi dung", grp))
    dlg.show()
    _flush(qapp)

    assert 0 < group_title_clearance(grp) < 30
    assert apply_group_title_clearance(grp) == 0
    assert grp.layout().contentsMargins().top() == 30


# ------------------------------------------------------------- TC7-181

def test_tc7_181_khong_ep_le_cua_so_chinh(store, qapp, qtbot):
    """Bo loc chi keo cao QDialog. Cua so chinh (QWidget, co QGroupBox trong
    panel) khong duoc tu tay to ra, du le van duoc tinh du cho ten."""
    _dat_font(qapp, store, UI_FONT_SIZE_MAX)
    filt = install_group_title_clearance(qapp)
    try:
        win = QWidget()
        qtbot.addWidget(win)
        lay = QVBoxLayout(win)
        grp = QGroupBox("Khung trong panel", win)
        inner = QVBoxLayout(grp)
        inner.setContentsMargins(8, LE_THEO_THIET_KE, 8, 6)
        inner.addWidget(QPushButton("Nut", grp))
        lay.addWidget(grp)
        win.resize(300, 400)
        win.show()
        _flush(qapp)

        assert grp.layout().contentsMargins().top() > LE_THEO_THIET_KE
        assert win.height() == 400, "window khong phai QDialog bi tu do to"
    finally:
        qapp.removeEventFilter(filt)


# ------------------------------------------------------------- TC7-182

def test_tc7_182_nut_zoom_version_khong_bi_cat_chu(qapp, qtbot):
    """Mot cho bi cat khong lien quan den co chu he thong: nut A- / A+ tung ep
    setFixedWidth(34) < sizeHint (~52px vi QSS cho QPushButton padding rong)
    -> ngay o 9pt da mat chu. Nay doi thanh minimumWidth nen no no ra du."""
    from gui.dlg.version_dialog import VersionHistoryDialog

    apply_app_stylesheet(qapp)
    dlg = VersionHistoryDialog()
    qtbot.addWidget(dlg)
    dlg.show()
    _flush(qapp)

    for btn in (dlg.btn_zoom_out, dlg.btn_zoom_in):
        assert btn.minimumWidth() == 34              # san nho van giu
        assert btn.width() >= btn.sizeHint().width(), btn.text()


# ------------------------------------------------------------- TC7-183

def test_tc7_183_fit_fixed_width_khong_bao_gio_duoi_san_khong_cat(store, qapp, qtbot):
    """fit_fixed_width = max(px thiet ke, san khong-cat minimumSizeHint): moi
    co chu, be rong dat duoc deu khong duoi san -> chu khong bi cat ngang, va
    van la fixed (min == max) nhu thiet ke cu."""
    for size in (DEFAULT_UI_FONT_SIZE, UI_FONT_SIZE_MAX):
        _dat_font(qapp, store, size)
        spin = QSpinBox()
        qtbot.addWidget(spin)
        spin.setRange(0, 200)
        fit_fixed_width(spin, 64)
        san = spin.minimumSizeHint().width()
        assert spin.minimumWidth() == max(64, san)
        assert spin.maximumWidth() == spin.minimumWidth()


# ------------------------------------------------------------- TC7-184

def test_tc7_184_spin_font_khong_bi_cat_ngang_o_16pt(store, qapp, qtbot):
    """Ap dung that trong hop Cai dat: o chon co chu (spin_font_size) tung ep
    setFixedWidth(64) -> 16pt bi cut so. Sau fit_fixed_width be rong >= san."""
    from gui.dlg.settings_dialog import SettingsDialog

    _dat_font(qapp, store, UI_FONT_SIZE_MAX)
    dlg = SettingsDialog()
    qtbot.addWidget(dlg)
    dlg.show()
    _flush(qapp)

    sp = dlg.spin_font_size
    assert sp.minimumWidth() >= sp.minimumSizeHint().width()


# ------------------------------------------------------------- TC7-185

def test_tc7_185_apply_input_height_fit_nong_o_16pt_giu_o_9pt(store, qapp, qtbot):
    """Combo bi sheet ep setMinimumHeight(26)/setMaximumHeight(28): 9pt khong
    dong (sizeHint <= san), 16pt nong san len bang chu can va bo chan max."""
    def _combo(size):
        _dat_font(qapp, store, size)
        dlg = QDialog()
        qtbot.addWidget(dlg)
        cb = QComboBox(dlg)
        cb.addItems(["Screen coordinates", "Very long label text"])
        cb.setMinimumHeight(26)
        cb.setMaximumHeight(28)
        dlg.show()
        _flush(qapp)
        _combo.giu.append(dlg)          # giu dlg song de cb khong bi GC theo
        return cb
    _combo.giu = []

    cb9 = _combo(DEFAULT_UI_FONT_SIZE)
    if cb9.sizeHint().height() <= 26:                 # 9pt: khong can nong
        cb9.setMinimumHeight(26)
        cb9.setMaximumHeight(28)
        apply_input_height_fit(cb9)
        assert (cb9.minimumHeight(), cb9.maximumHeight()) == (26, 28)

    cb16 = _combo(UI_FONT_SIZE_MAX)
    apply_input_height_fit(cb16)
    need = cb16.sizeHint().height()
    assert cb16.minimumHeight() >= need
    assert cb16.maximumHeight() >= need


# ------------------------------------------------------------- TC7-186

def test_tc7_186_bo_loc_nong_combo_trong_hop_thoai(store, qapp, qtbot):
    """Bo loc cap ung dung tu nong combo trong QDialog khi polish, khong can goi
    tay: 16pt san cu 26px khong du cho chu nen minimumHeight phai bang sizeHint."""
    _dat_font(qapp, store, UI_FONT_SIZE_MAX)
    filt = install_input_height_fit(qapp)
    try:
        dlg = QDialog()
        qtbot.addWidget(dlg)
        cb = QComboBox(dlg)
        cb.addItems(["Screen coordinates"])
        cb.setMinimumHeight(26)
        cb.setMaximumHeight(28)
        dlg.show()
        _flush(qapp)

        need = cb.sizeHint().height()
        assert need > 26, "16pt that su can cao hon san cu (bang chung lou)"
        assert cb.minimumHeight() >= need
    finally:
        qapp.removeEventFilter(filt)


# ------------------------------------------------------------- TC7-187

def test_tc7_187_bo_loc_khong_cham_dieu_khien_ngoai_hop_thoai(store, qapp, qtbot):
    """Thanh Zoom nam tren QWidget chu khong phai QDialog -> bo loc PHAI bo qua
    de gi do ep gon co y (o % van vua chu ma khong bi do phinh theo combo)."""
    _dat_font(qapp, store, UI_FONT_SIZE_MAX)
    filt = install_input_height_fit(qapp)
    try:
        win = QWidget()
        qtbot.addWidget(win)
        cb = QComboBox(win)
        cb.addItems(["Screen coordinates"])
        cb.setMinimumHeight(26)
        cb.setMaximumHeight(28)
        win.resize(300, 200)
        win.show()
        _flush(qapp)

        assert cb.minimumHeight() == 26              # khong bi nong
        assert cb.maximumHeight() == 28
    finally:
        qapp.removeEventFilter(filt)


# ------------------------------------------------------------- TC7-188

def test_tc7_188_fit_minimum_height_dung_cong_thuc(store, qapp, qtbot):
    """fit_minimum_height = max(px thiet ke, chieu cao chu can) - dung cho nut
    'Open' cua multi_image_sheet tung bi ep 24px cat chu DOC ngay o 9pt."""
    _dat_font(qapp, store, DEFAULT_UI_FONT_SIZE)
    btn = QPushButton("Open")
    qtbot.addWidget(btn)
    fit_minimum_height(btn, 24)
    assert btn.minimumHeight() == max(24, btn.sizeHint().height())


# ------------------------------------------------------------- TC7-189

def test_tc7_189_o_phan_tram_zoom_khong_bi_cat_o_16pt(store, qapp, qtbot):
    """Loi nguoi dung bao: o '100%' cua thanh Zoom bi cut dau '%' khi chu to.
    Thanh Zoom dung setMinimumWidth (khong phai setFixedWidth) nen o no ra du
    cho '100%'. Mo phong dung kieu do: maximumWidth bo ngat va van >= noi dung."""
    from util.constants import ZOOM_BAR_EDIT_MIN_WIDTH

    _dat_font(qapp, store, UI_FONT_SIZE_MAX)
    host = QWidget()
    qtbot.addWidget(host)
    ed = QSpinBox(host)
    ed.setSuffix("%")
    ed.setRange(0, 800)
    ed.setMinimumWidth(ZOOM_BAR_EDIT_MIN_WIDTH)
    host.show()
    ed.adjustSize()
    _flush(qapp)

    assert ed.maximumWidth() > ed.minimumWidth()     # khong con bi ep co dinh
    assert ed.width() >= ed.sizeHint().width()       # du cho '800%' -> khong cut %
