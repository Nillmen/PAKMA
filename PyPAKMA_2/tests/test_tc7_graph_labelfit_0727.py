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
