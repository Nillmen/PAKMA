"""Hoi quy 0.8.3 (TC7-193 -> TC7-195): uu tien keo resize khi dang cong cu ve.

Diem yeu UX ke thua JPAKMA/PAKMA: sau khi dat mot component, con tro van la cong
cu VE, nen keo diem neo resize -> thay vi phong to component, no lai THEM MOT
component trung lap; muon resize phai doi tay sang mui ten.

Cai tien (gui/widget/widget_view.py): khi cong cu dang la "ve component" ma con
tro nam ngay tren diem neo resize/mui ten cua doi tuong DANG duoc chon thi tra ve
POINTER va cho phep keo do kich thuoc chay ngay. Keo tren vung TRONG van tao moi
(giu tinh "dat lien nhieu doi tuong" cua JPAKMA).
"""
from PyQt6.QtCore import QPoint, QPointF, Qt, QEvent
from PyQt6.QtGui import QMouseEvent

from gui.widget.widget_panel import WidgetPanel
from gui.widget.widget_view import WidgetView
from gui.widget.rect_widget import RectWidget
from util.constants import Icons


def _mo_view(qtbot):
    """Scene + View that, dat 1 Rect duoc chon (8 diem neo hien) o tam canvas.

    view dang ky voi qtbot (giu song den het test, tranh crash PyQt luc Qt con
    pump 1 luong ve muon), tat luoi de drawBackground (duong dan nhieu QLineF)
    khong chay trong moi truong offscreen."""
    scene = WidgetPanel(width=600, height=600)
    scene.setSceneRect(0, 0, 600, 600)
    scene.show_grid = False
    view = WidgetView(scene)
    qtbot.addWidget(view)
    view.resize(500, 400)
    view.show()
    r = RectWidget(name="r1")
    r.setPos(QPointF(300, 300))
    scene.addItem(r)
    r.setSelected(True)
    scene._giu_view = view          # tranh scene/view bi GC theo lan nhau
    return scene, view, r


def _nhan_trai(view, viewport_pos):
    """Phat 1 QMouseEvent nhan chuot trai tai toa do viewport cua View."""
    ev = QMouseEvent(
        QEvent.Type.MouseButtonPress, QPointF(viewport_pos),
        Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier)
    view.mousePressEvent(ev)


# ------------------------------------------------------------- TC7-193

def test_tc7_193_chi_cong_cu_ve_component_moi_bi_ngoai_le(qapp, qtbot):
    """Pointer va noi day arrow KHONG phai "cong cu ve" -> khong bi chuyen sang
    resize; chi cac icon tao component (Rect...) moi tinh."""
    scene, view, r = _mo_view(qtbot)
    assert view._is_creation_tool(Icons.SHAPE_RECT) is True
    assert view._is_creation_tool(Icons.POINTER) is False
    assert view._is_creation_tool(Icons.PM_EFFECT_ARROW) is False


# ------------------------------------------------------------- TC7-194

def test_tc7_194_keo_diem_neo_luc_dang_ve_khong_them_component(qapp, qtbot):
    """Loi nguoi dung bao: dang cong cu ve, keo diem neo resize cua component vua
    dat -> no them component moi. Sau fix: khong them, ma tra ve POINTER de
    duoc phep keo do kich thuoc."""
    scene, view, r = _mo_view(qtbot)
    scene.set_tool(Icons.SHAPE_RECT)          # dang cong cu VE rect
    so_luong_truoc = len([i for i in scene.items() if isinstance(i, RectWidget)])

    handle = next(h for h in r.handles if h.isVisible())
    viewport_pos = view.mapFromScene(handle.mapToScene(QPointF(0, 0)))
    _nhan_trai(view, viewport_pos)

    assert scene.current_tool == Icons.POINTER          # tu dong ve mui ten
    so_luong_sau = len([i for i in scene.items() if isinstance(i, RectWidget)])
    assert so_luong_sau == so_luong_truoc              # khong them rect moi


# ------------------------------------------------------------- TC7-195

def test_tc7_195_keo_vung_trong_luc_dang_ve_van_tao_moi(qapp, qtbot):
    """Khong duoc pha hanh vi "dat lien tiep": an vung trong khi cong cu ve van
    sinh ra mot component moi."""
    scene, view, r = _mo_view(qtbot)
    scene.set_tool(Icons.SHAPE_RECT)
    so_luong_truoc = len([i for i in scene.items() if isinstance(i, RectWidget)])

    _nhan_trai(view, QPoint(40, 40))                    # goc tren-trai: vung trong

    so_luong_sau = len([i for i in scene.items() if isinstance(i, RectWidget)])
    assert so_luong_sau == so_luong_truoc + 1


# ------------------------------------------------------------- TC7-211

def test_tc7_211_widget_body_at_nhan_dung_than_widget(qapp, qtbot):
    """_widget_body_at tra ve Widget khi diem nam trong THAN, va None o vung
    trong (can cua View). Day la nen cua uu tien 'bam vao widget = di chuyen'."""
    scene, view, r = _mo_view(qtbot)
    center_viewport = view.mapFromScene(QPointF(300, 300))
    assert view._widget_body_at(center_viewport) is r
    assert view._widget_body_at(QPoint(40, 40)) is None


# ------------------------------------------------------------- TC7-212

def test_tc7_212_bam_than_widget_khi_dang_ve_uu_tien_di_chuyen(qapp, qtbot):
    """Dang cong cu ve, bam ngay LEN THAN mot widget da co (ke ca khi no CHUA
    duoc chon) -> khong tao moi de trung, ma tu dong ve POINTER de duoc keo di.
    Cai tien UX nua ben canh resize-priority: uu tien di chuyen hon tao moi."""
    scene, view, r = _mo_view(qtbot)
    r.setSelected(False)                        # widget chua chon van bi bat len
    scene.set_tool(Icons.SHAPE_RECT)
    so_luong_truoc = len([i for i in scene.items() if isinstance(i, RectWidget)])

    center_viewport = view.mapFromScene(QPointF(300, 300))
    _nhan_trai(view, center_viewport)

    assert scene.current_tool == Icons.POINTER           # tu dong ve mui ten
    so_luong_sau = len([i for i in scene.items() if isinstance(i, RectWidget)])
    assert so_luong_sau == so_luong_truoc               # khong them rect moi


def test_switching_tool_mid_polygon_does_not_block_widget_placement(qapp, qtbot):
    """Đang vẽ dở Polygon mà đổi sang công cụ khác (Rect) -> huỷ polygon dở và đặt được Rect bình thường."""
    scene, view, r = _mo_view(qtbot)
    scene.set_tool(Icons.SHAPE_POLYGON)
    _nhan_trai(view, QPoint(60, 60))
    assert scene.mouse_control.state == scene.mouse_control.STATE_POLYGON_DRAWING

    scene.set_tool(Icons.SHAPE_RECT)
    assert scene.mouse_control.state == scene.mouse_control.STATE_IDLE
    assert scene.mouse_control.polygon_strategy is None

    so_luong_truoc = len([i for i in scene.items() if isinstance(i, RectWidget)])
    _nhan_trai(view, QPoint(80, 80))
    so_luong_sau = len([i for i in scene.items() if isinstance(i, RectWidget)])
    assert so_luong_sau == so_luong_truoc + 1


def test_point_marker_margin_around_rect_does_not_block_placement(qapp, qtbot):
    """Nhấp ở mép ngoài 10px quanh Rect (nằm trong POINT_MARKER_MARGIN 26px nhưng ngoài thân rect)
    vẫn tạo được widget mới, không bị _widget_body_at hiểu nhầm là bấm lên thân."""
    scene, view, r = _mo_view(qtbot)
    r.setSelected(False)
    scene.set_tool(Icons.SHAPE_RECT)
    so_luong_truoc = len([i for i in scene.items() if isinstance(i, RectWidget)])

    # r ở (300,300), rect = 100x60 (x in 250..350) -> x=240 cách mép trái 10px (vẫn trong boundingRect 224..376)
    outside_margin_pt = view.mapFromScene(QPointF(240, 300))
    assert view._widget_body_at(outside_margin_pt) is None
    _nhan_trai(view, outside_margin_pt)
    so_luong_sau = len([i for i in scene.items() if isinstance(i, RectWidget)])
    assert so_luong_sau == so_luong_truoc + 1


def test_delete_all_and_design_mode_clear_polygon_drawing_state(qapp, qtbot):
    """delete_all() hoặc rời Design mode khi đang vẽ dở Polygon đều phải dọn sạch STATE_POLYGON_DRAWING."""
    scene, view, r = _mo_view(qtbot)
    scene.set_tool(Icons.SHAPE_POLYGON)
    _nhan_trai(view, QPoint(60, 60))
    assert scene.mouse_control.state == scene.mouse_control.STATE_POLYGON_DRAWING

    scene.set_design_mode(False)
    assert scene.mouse_control.state == scene.mouse_control.STATE_IDLE
    assert scene.mouse_control.polygon_strategy is None

    scene.set_design_mode(True)
    scene.set_tool(Icons.SHAPE_POLYGON)
    _nhan_trai(view, QPoint(60, 60))
    assert scene.mouse_control.state == scene.mouse_control.STATE_POLYGON_DRAWING

    scene.delete_all()
    assert scene.mouse_control.state == scene.mouse_control.STATE_IDLE
    assert scene.mouse_control.polygon_strategy is None


