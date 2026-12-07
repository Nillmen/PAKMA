"""Hồi quy lỗi UI đồ thị (graph) khi phóng to - 0.7.27.

Bệnh cũ: cỡ chữ giãn theo chiều cao widget nhưng khung chứa chữ (legend 140x14,
tên trục 40x14) và lề vùng vẽ (cố định) thì không -> kéo to là chữ "curve1" và
tên trục x/y bị cắt mất, số trục tràn lề đè lên nhau gần gốc 0.

Cách sửa: mọi khung chữ vẽ theo baseline (không khung chặn), khoảng cách legend
theo bề rộng đo thật, và lề vùng vẽ mở theo đúng metrics của nhãn số.
"""
import pytest
from PyQt6.QtGui import QImage, QPainter, QColor

from gui.widget.graphwidget.graph_widget import GraphWidget
from gui.widget.graphwidget.graph_scale import GraphScale
from util.constants import SCHRIFT_X_TOP, SCHRIFT_Y_RIGHT, SCHRIFT_Y_LEFT


def _render_dark(widget, extra=8):
    """Đếm điểm ảnh sẫm màu khi vẽ widget (so bì các chế độ hiển thị)."""
    r = widget.rect()
    width, height = int(r.width()) + extra, int(r.height()) + extra
    img = QImage(width, height, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    painter = QPainter(img)
    painter.translate(-r.left(), -r.top())
    widget.paint(painter, None)
    painter.end()
    return sum(1 for y in range(0, height, 3) for x in range(0, width, 3)
               if img.pixelColor(x, y).lightness() < 200)


# ----------------------------------------------------------------------------
# TC7-142 — metrics nhãn số cố định 8pt chuẩn JPAKMA (không phóng to dị dạng khi kéo khung)
# ----------------------------------------------------------------------------
def test_axis_text_metrics_fixed_font_like_jpakma():
    g = GraphWidget("g1")
    fs0, w0, h0 = g._axis_text_metrics()          # chiều cao mặc định
    assert fs0 == 8
    g.height = 600.0
    fs1, w1, h1 = g._axis_text_metrics()
    assert fs1 == 8
    assert w1 == w0 and h1 == h0


# ----------------------------------------------------------------------------
# TC7-143 — lề vùng vẽ dành đủ chỗ cho nhãn số (không cắt số khi phóng to)
# ----------------------------------------------------------------------------
def test_plot_rect_padding_reserves_tick_label_width():
    g = GraphWidget("g1")
    g.scales[0].schrift_y = SCHRIFT_Y_LEFT       # số trục Y bên trái (mặc định)
    g.height = 600.0
    _, num_w, _ = g._axis_text_metrics()
    r = g.rect()
    pr = g.get_plot_rect()
    left_pad = pr.left() - r.left()
    assert left_pad >= 36.0                       # không nhỏ hơn lề cũ
    assert left_pad >= num_w - 0.001              # đủ chỗ cho chữ to


# ----------------------------------------------------------------------------
# TC7-144 — axis_padding mở theo phía đặt số, giữ nguyên khi không truyền số
# ----------------------------------------------------------------------------
def test_axis_padding_expands_with_label_size():
    s = GraphScale("scale1")
    # Không truyền -> đúng lề mặc định cũ (tương thích hồi quy 0.7.21)
    assert s.axis_padding() == (36.0, 16.0, 16.0, 26.0)

    left, top, right, bottom = s.axis_padding(90.0, 50.0)   # số dưới + trái
    assert (left, bottom) == (90.0, 50.0) and (top, right) == (16.0, 16.0)

    s.schrift_x = SCHRIFT_X_TOP
    s.schrift_y = SCHRIFT_Y_RIGHT
    left, top, right, bottom = s.axis_padding(90.0, 50.0)   # số trên + phải
    assert (right, top) == (90.0, 50.0) and (left, bottom) == (14.0, 16.0)


# ----------------------------------------------------------------------------
# TC7-145 — phóng to vẫn hiện đủ chữ (legend + tên trục) và không lỗi
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("pos", ["origin", "edge"])
def test_paint_at_large_size_keeps_labels_visible(qtbot, pos):
    g = GraphWidget("g1")
    scale = g.scales[0]
    if pos == "edge":
        scale.pos_x_axis, scale.pos_y_axis = 0, 0   # trục vào mép ngoài
    g.add_point(0, 3.0, 4.0)

    dark_default = _render_dark(g)
    g.width = 880.0
    g.height = 600.0
    dark_large = _render_dark(g)

    assert dark_default > 0 and dark_large > 0
    # Chữ vẽ theo baseline nên phóng to chỉ to thêm, không bị cắt biến mất.
    assert dark_large >= dark_default


# ----------------------------------------------------------------------------
# TC7-146 — Chống đè chữ & cắt mép trên mọi kịch bản đồ thị thực tế (0.12.0)
# ----------------------------------------------------------------------------
def _assert_no_overlap_and_inside_bounds(graph: GraphWidget):
    r = graph.rect()
    img = QImage(int(r.width()) + 16, int(r.height()) + 16, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    p = QPainter(img)
    p.translate(8 - r.left(), 8 - r.top())
    graph.paint(p, None)
    p.end()

    rects = getattr(graph, "_last_label_rects", [])
    assert len(rects) >= 4
    bounds = r.adjusted(-0.5, -0.5, 0.5, 0.5)
    for idx, rc in enumerate(rects):
        assert bounds.contains(rc), f"Label #{idx} {rc} spills outside graph rect {r}"
        for jdx in range(idx + 1, len(rects)):
            assert not rc.intersects(rects[jdx]), (
                f"Labels #{idx} ({rc}) and #{jdx} ({rects[jdx]}) overlap!"
            )


def test_graph_labels_never_overlap_or_clip_across_layouts(qtbot):
    from util.constants import (
        POS_X_AXIS_TOP, POS_X_AXIS_ORIGIN,
        POS_Y_AXIS_RIGHT, POS_Y_AXIS_ORIGIN,
        SCHRIFT_X_TOP, SCHRIFT_Y_RIGHT,
    )

    # 1. Đa đường cong + nhãn trục (kịch bản bóng nảy h/v/E)
    g1 = GraphWidget("g_multi", width=260, height=180)
    s1 = g1.scales[0]
    s1.x_min, s1.x_max, s1.y_min, s1.y_max = 0.0, 15.0, 0.0, 11.0
    s1.label_x, s1.label_y = "t (s)", "h (m)"
    g1.curves[0].name = "Height"
    g1.curves[0].term_y_func = "h"
    c2 = g1.add_curve("Velocity", attached_scale=0)
    c2.term_y_func = "v"
    c3 = g1.add_curve("Energy", attached_scale=0)
    c3.term_y_func = "E"
    _assert_no_overlap_and_inside_bounds(g1)
    # Dải Legend phải nằm phía trên plot_rect; label_y ở đầu trên trục Y & label_x ở đầu phải trục X
    pr1 = g1.get_plot_rect()
    legend_rects = g1._last_label_rects[:3]
    assert all(lr.bottom() <= pr1.top() + 0.5 for lr in legend_rects)
    label_y_rect = g1._last_label_rects[-2]
    label_x_rect = g1._last_label_rects[-1]
    assert label_y_rect.bottom() <= pr1.top() + 0.5
    assert label_x_rect.left() >= pr1.right() - 0.5

    # 2. Vạch chia dày -1000..1000 trên đồ thị nhỏ 200x150
    g2 = GraphWidget("g_dense", width=200, height=150)
    s2 = g2.scales[0]
    s2.x_min, s2.x_max, s2.y_min, s2.y_max = -1000.0, 1000.0, -1000.0, 1000.0
    s2.x_step, s2.y_step = 200.0, 200.0
    s2.label_x, s2.label_y = "Time t [s]", "Height h [m]"
    s2.show_margins = True
    g2.curves[0].term_y_func = "sin(t)*exp(-0.1*t)"
    _assert_no_overlap_and_inside_bounds(g2)

    # 3. Trục X ở trên + Trục Y ở phải (trước đây y_pos đè thẳng lên x_pos)
    g3 = GraphWidget("g_tr", width=240, height=170)
    s3 = g3.scales[0]
    s3.x_min, s3.x_max, s3.y_min, s3.y_max = -5.0, 15.0, -5.0, 12.0
    s3.pos_x_axis, s3.pos_y_axis = POS_X_AXIS_TOP, POS_Y_AXIS_RIGHT
    s3.schrift_x, s3.schrift_y = SCHRIFT_X_TOP, SCHRIFT_Y_RIGHT
    s3.label_x, s3.label_y = "x_pos", "y_pos"
    _assert_no_overlap_and_inside_bounds(g3)

    # 4. Hai thang đo (thang Y phụ 0..500 bên phải) trên kích thước gọn 180x140
    g4 = GraphWidget("g_2sc", width=180, height=140)
    s4 = g4.scales[0]
    s4.pos_x_axis, s4.pos_y_axis = POS_X_AXIS_ORIGIN, POS_Y_AXIS_ORIGIN
    g4.add_scale("scale2")
    g4.scales[1].y_min, g4.scales[1].y_max = 0.0, 500.0
    g4.scales[1].label_y = "E (J)"
    _assert_no_overlap_and_inside_bounds(g4)


def test_skalen_dialog_layout_and_plotter_sheet_preserves_runtime_points(qtbot):
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QGroupBox
    from gui.dlg.skalen_properties import SkalenProperties
    from util.resource_manager import load_all_stylesheets

    # 1. SkalenProperties: không dính lỗi mnemonic 'Options _Colors', bật/tắt Show grid đồng bộ điều khiển con
    s = GraphScale("scale1")
    dlg = SkalenProperties(s)
    dlg.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    dlg.setStyleSheet(load_all_stylesheets())
    qtbot.addWidget(dlg)
    dlg.show()
    qtbot.wait(30)

    opt_boxes = [gb for gb in dlg.findChildren(QGroupBox) if "Colors" in gb.title() or "&" in gb.title()]
    assert any("&&" in gb.title() for gb in opt_boxes), "GroupBox '&' must be escaped as '&&'"

    dlg.chk_grid.setChecked(False)
    assert dlg.chk_gentle.isEnabled() is False
    assert dlg.txt_grid_width.isEnabled() is False
    assert dlg.txt_grid_height.isEnabled() is False
    assert dlg.btn_col_grid.isEnabled() is False
    dlg.chk_grid.setChecked(True)
    assert dlg.chk_gentle.isEnabled() is True

    # 2. GraphenPlotterSheet.save_properties giữ nguyên điểm runtime đã vẽ trên GraphWidget
    g = GraphWidget("g_keep")
    g.add_point(0, 1.0, 2.0)
    g.add_point(0, 2.0, 4.0)
    pd = g.create_property_dialog()
    qtbot.addWidget(pd)
    pd.sheets[0].save_properties(g.model)
    assert len(g.curves[0].points) == 2

