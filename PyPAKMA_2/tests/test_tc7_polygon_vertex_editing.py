# -*- coding: utf-8 -*-
"""TC7-67..TC7-76: Sửa đường viền polygon giống JPAKMA.

Phủ 3 việc của bản 0.7.16:
  1. Kéo riêng từng đỉnh (EditPathModifier / EditPathWidgetControl).
  2. Bấm vào cạnh để chèn đỉnh (InsertVertexCommand).
  3. Đổi số đỉnh mà không phá hình (tăng = chia cạnh, giảm = chỉ bỏ đỉnh
     thẳng hàng), thay cho kiểu dựng lại trên ellipse của bản cũ.
"""
import pytest
from PyQt6.QtCore import QPointF

from gui.command.polygon_edit_cmd import PolygonEditCommand
from gui.widget.polygon_widget import PolygonWidget
from model.widget_model import WidgetModel
from util import polygon_geometry as pg
from util.constants import (
    ATTR_HEIGHT, ATTR_IS_CLOSED, ATTR_POINTS_COUNT, ATTR_WIDTH,
    POLYGON_COLLINEAR_TOL,
)


# ----------------------------------------------------------------------
# util/polygon_geometry (thuần Python)
# ----------------------------------------------------------------------
def test_khoang_cach_toi_doan_thang():
    # Hình chiếu rơi giữa đoạn
    dist, cx, cy = pg.distance_to_segment(0.0, 5.0, -10.0, 0.0, 10.0, 0.0)
    assert dist == pytest.approx(5.0)
    assert (cx, cy) == pytest.approx((0.0, 0.0))
    # Hình chiếu vượt quá đầu mút -> kẹp về đầu mút
    dist, cx, cy = pg.distance_to_segment(20.0, 0.0, 0.0, 0.0, 10.0, 0.0)
    assert dist == pytest.approx(10.0)
    assert (cx, cy) == pytest.approx((10.0, 0.0))


def test_tim_canh_gan_nhat_gom_canh_khep_kin():
    pts = [(-10.0, -10.0), (10.0, -10.0), (10.0, 10.0), (-10.0, 10.0)]
    # Điểm sát cạnh nối đỉnh cuối (index 3) về đỉnh đầu (index 0)
    hit = pg.find_closest_edge(pts, -10.0, 0.0, closed=True, max_distance=3.0)
    assert hit is not None
    assert hit[0] == 3
    # Đường hở thì cạnh khép kín không tồn tại
    assert pg.find_closest_edge(pts, -10.0, 0.0, closed=False, max_distance=3.0) is None


def test_chen_dinh_dung_vi_tri_canh():
    pts = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0)]
    new_pts = pg.insert_vertex(pts, 0, (5.0, 0.0))
    assert new_pts == [(0.0, 0.0), (5.0, 0.0), (10.0, 0.0), (10.0, 10.0)]


def test_tang_so_dinh_khong_doi_dien_tich():
    pts = [(0.0, 0.0), (100.0, 0.0), (100.0, 60.0), (0.0, 60.0)]
    area = pg.polygon_area(pts)
    grown = pg.add_vertices_to_count(pts, 7, closed=True)
    assert len(grown) == 7
    assert pg.polygon_area(grown) == pytest.approx(area)
    for p in pts:
        assert p in grown


def test_giam_so_dinh_chi_bo_dinh_thang_hang():
    # 5 đỉnh nhưng một đỉnh nằm giữa cạnh trên -> bỏ được, diện tích không đổi
    pts = [(0.0, 0.0), (50.0, 0.0), (100.0, 0.0), (100.0, 60.0), (0.0, 60.0)]
    area = pg.polygon_area(pts)
    reduced, ok = pg.reduce_to_count(pts, 4, closed=True, tolerance=POLYGON_COLLINEAR_TOL)
    assert ok is True
    assert len(reduced) == 4
    assert pg.polygon_area(reduced) == pytest.approx(area)


def test_giam_so_dinh_tu_choi_khi_phai_pha_hinh():
    square = [(0.0, 0.0), (100.0, 0.0), (100.0, 60.0), (0.0, 60.0)]
    reduced, ok = pg.reduce_to_count(square, 3, closed=True, tolerance=POLYGON_COLLINEAR_TOL)
    assert ok is False
    assert reduced == square


# ----------------------------------------------------------------------
# Widget: kéo đỉnh / chèn đỉnh / đổi số đỉnh
# ----------------------------------------------------------------------
def make_polygon(qtbot) -> PolygonWidget:
    """Đa giác mặc định: tam giác p00(0,-40), p01(50,40), p02(-50,40)."""
    w = PolygonWidget(name="poly1", width=100.0, height=80.0)
    qtbot.addWidget  # giữ fixture để QApplication tồn tại trong suốt test
    return w


def _scene_points(w: PolygonWidget):
    return [w.mapToScene(p) for p in w._raw_points()]


def test_bat_trung_dinh_va_canh(qtbot):
    w = make_polygon(qtbot)
    assert w._vertex_at(QPointF(0.0, -40.0)) == 0
    assert w._vertex_at(QPointF(0.0, 0.0)) == -1
    hit = w._edge_at(QPointF(25.0, 0.0))
    assert hit is not None and hit[0] == 0


def test_che_do_sua_duong_vien_an_diem_neo(qtbot):
    w = make_polygon(qtbot)
    w.setSelected(True)
    w.begin_vertex_edit()
    assert w.is_vertex_editing()
    assert all(not h.isVisible() for h in w.handles)
    w.end_vertex_edit()
    assert all(h.isVisible() for h in w.handles)


def test_keo_mot_dinh_chi_dinh_do_di_chuyen(qtbot):
    w = make_polygon(qtbot)
    w.begin_vertex_edit()
    before = _scene_points(w)
    target_scene = w.mapToScene(QPointF(30.0, 30.0))

    w._start_vertex_drag(1)
    w._move_vertex_to(1, QPointF(30.0, 30.0))
    w._finish_vertex_drag()

    after = _scene_points(w)
    # Hai đỉnh không kéo vẫn đứng yên trên Scene
    assert after[0].x() == pytest.approx(before[0].x(), abs=1e-6)
    assert after[0].y() == pytest.approx(before[0].y(), abs=1e-6)
    assert after[2].x() == pytest.approx(before[2].x(), abs=1e-6)
    assert after[2].y() == pytest.approx(before[2].y(), abs=1e-6)
    # Đỉnh kéo tới đúng chỗ con trỏ
    assert after[1].x() == pytest.approx(target_scene.x(), abs=1e-6)
    assert after[1].y() == pytest.approx(target_scene.y(), abs=1e-6)
    # Khung model = bao ngoài các đỉnh (như ReplaceVertexCommand.java)
    pts = w._point_tuples()
    bounds = pg.points_bounds(pts)
    assert float(w.model.get(ATTR_WIDTH)) == pytest.approx(max(bounds[2] - bounds[0], 1e-6), abs=1e-6)
    assert float(w.model.get(ATTR_HEIGHT)) == pytest.approx(max(bounds[3] - bounds[1], 1e-6), abs=1e-6)


def test_chen_dinh_tren_canh_giu_dien_tich(qtbot):
    w = make_polygon(qtbot)
    area = pg.polygon_area(w._point_tuples())
    hit = w._edge_at(QPointF(25.0, 0.0))
    assert hit is not None
    index = w._insert_vertex_at_edge(hit[0], hit[1])
    assert index == 1
    assert w._point_count() == 4
    assert pg.polygon_area(w._point_tuples()) == pytest.approx(area)


def test_get_points_khong_ghi_model(qtbot):
    w = make_polygon(qtbot)
    before = {k: w.model.get(k) for k in ("p00", "p01", "p02", ATTR_POINTS_COUNT)}
    w.get_points()
    w.get_points()
    after = {k: w.model.get(k) for k in ("p00", "p01", "p02", ATTR_POINTS_COUNT)}
    assert before == after


def test_shape_bam_theo_da_giac_khong_theo_khung(qtbot):
    w = make_polygon(qtbot)
    # Góc trên-trái của khung nằm ngoài tam giác -> không bấm trúng
    assert not w.shape().contains(QPointF(-49.0, -39.0))
    # Điểm giữa tam giác -> bấm trúng
    assert w.shape().contains(QPointF(0.0, 0.0))


def test_tang_so_dinh_giu_nguyen_hinh(qtbot):
    w = make_polygon(qtbot)
    area = pg.polygon_area(w._point_tuples())
    assert w.set_vertex_count(6) is True
    assert w._point_count() == 6
    assert pg.polygon_area(w._point_tuples()) == pytest.approx(area)


def test_giam_so_dinh_bao_ve_hinh(qtbot):
    w = make_polygon(qtbot)
    # Thêm đỉnh thẳng hàng trên cạnh trên của hình vuông rồi giảm lại
    w._write_points([
        QPointF(-50.0, -40.0), QPointF(0.0, -40.0), QPointF(50.0, -40.0),
        QPointF(50.0, 40.0), QPointF(-50.0, 40.0),
    ])
    w.model.put(ATTR_IS_CLOSED, 1)
    area = pg.polygon_area(w._point_tuples())
    assert w.set_vertex_count(4) is True
    assert w._point_count() == 4
    assert pg.polygon_area(w._point_tuples()) == pytest.approx(area)

    # Hình vuông thật thì không thể giảm xuống 3 mà không phá hình
    assert w.set_vertex_count(3) is False
    assert w._point_count() == 4


def test_lenh_undo_khoi_phuc_hinh_hoc(qtbot):
    w = make_polygon(qtbot)
    old = w.get_edit_state()
    w.begin_vertex_edit()
    w._start_vertex_drag(1)
    w._move_vertex_to(1, QPointF(30.0, 30.0))
    w._finish_vertex_drag()
    new = w.get_edit_state()
    assert new["points"] != old["points"]

    cmd = PolygonEditCommand(w, old, new)
    cmd.execute(None)
    assert w.get_edit_state()["points"] == new["points"]
    cmd.undo(None)
    assert w.get_edit_state()["points"] == old["points"]


def test_nap_file_jpakma_toa_do_tuyet_doi(qtbot):
    """File JPAKMA lưu p00.. theo toạ độ panel; PyPAKMA phải quy về khung cục bộ."""
    model = WidgetModel(name="poly1")
    model.put("x", 300)
    model.put("y", 200)
    model.put("width", 200)
    model.put("height", 100)
    model.put(ATTR_POINTS_COUNT, 4)
    model.put(ATTR_IS_CLOSED, 1)
    for i, (x, y) in enumerate([(300, 200), (500, 200), (500, 300), (300, 300)]):
        model.put(f"p{i:02d}", (x, y))

    w = PolygonWidget(model)
    w.update_from_model()

    r = w.rect()
    assert r.width() == pytest.approx(200.0)
    assert r.height() == pytest.approx(100.0)
    for p in w._raw_points():
        assert r.left() - 1.0 <= p.x() <= r.right() + 1.0
        assert r.top() - 1.0 <= p.y() <= r.bottom() + 1.0
    assert w._point_count() == 4
