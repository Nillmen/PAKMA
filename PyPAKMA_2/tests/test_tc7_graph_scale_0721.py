# -*- coding: utf-8 -*-
"""TC7-109..TC7-115: hoàn thiện thuộc tính thang đo của Graph (0.7.21).

  TC7-109  Hộp thoại "Properties of scale" có đủ các ô của SkalenProperties.java.
  TC7-110  Nạp/lưu đủ bộ thuộc tính mới (gridwidth/height, showmarginson,
           scinoton, schrift*achse, pos*achse) - round-trip không mất dữ liệu.
  TC7-111  Tệp .pap cũ (PyPAKMA < 0.7.21) vẫn vẽ trục tại gốc như trước.
  TC7-112  Vị trí trục + lề theo chỗ đặt nhãn (axis_padding/x_axis_screen_y/
           y_axis_screen_x), kẹp về mép khi 0 nằm ngoài dải.
  TC7-113  Bước ghi số tự động 0.5/1/2 x 10^n theo GraphScale.getXSchrittweite,
           bội số của bước đếm từ 0, ô lưới và nhãn kiểu khoa học.
  TC7-114  Vẽ thử mọi tổ hợp vị trí trục/nhãn + "Show marginal values" thêm nhãn
           ở hai đầu mút trục.
  TC7-115  Bước chia để trống (0 = tự động) được chấp nhận khi bấm OK.
"""
import pytest

from PyQt6.QtCore import QRectF
from PyQt6.QtGui import QColor, QImage, QPainter
from PyQt6.QtWidgets import QDialog, QLineEdit

from gui.dlg.skalen_properties import SkalenProperties
from gui.input.number_line_edit import check_step_allow_zero
from gui.widget.graphwidget.graph_scale import GraphScale
from gui.widget.graphwidget.graph_widget import GraphWidget
from util.constants import (
    ATTR_SCALE_GRID_X, ATTR_SCALE_GRID_WIDTH, ATTR_SCALE_GRID_HEIGHT,
    ATTR_SCALE_POS_X_AXIS, ATTR_SCALE_POS_Y_AXIS,
    ATTR_SCALE_SCHRIFT_X, ATTR_SCALE_SCHRIFT_Y,
    ATTR_SCALE_SHOW_MARGINS, ATTR_SCALE_SCI_NOT,
    POS_X_AXIS_TOP, POS_X_AXIS_BOTTOM, POS_X_AXIS_ORIGIN,
    POS_Y_AXIS_LEFT, POS_Y_AXIS_RIGHT, POS_Y_AXIS_ORIGIN,
    SCHRIFT_X_TOP, SCHRIFT_X_BOTTOM, SCHRIFT_Y_LEFT, SCHRIFT_Y_RIGHT,
)


def _render(widget, extra=8):
    """Vẽ widget ra ảnh và đếm điểm ảnh sẫm màu (để so bì các chế độ hiển thị).

    boundingRect của widget có gốc âm nên phải dịch hệ toạ độ để toàn bộ đồ thị
    nằm trong ảnh, không bị cắt mất một phần tư.
    """
    r = widget.rect()
    width, height = int(r.width()) + extra, int(r.height()) + extra
    img = QImage(width, height, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    painter = QPainter(img)
    painter.translate(-r.left(), -r.top())
    widget.paint(painter, None)
    painter.end()
    dark = sum(1 for y in range(0, height, 3) for x in range(0, width, 3)
               if img.pixelColor(x, y).lightness() < 200)
    return dark


# ----------------------------------------------------------------------------
# TC7-109 — đủ ô nhập như SkalenProperties.java
# ----------------------------------------------------------------------------
def test_tc7_109_dialog_has_all_jpakma_fields(qtbot):
    scale = GraphScale("scale1")
    dlg = SkalenProperties(scale)
    qtbot.addWidget(dlg)

    # Vị trí trục X (oben/unten/Nullpunkt) và chỗ đặt số (oben/unten)
    assert dlg.cmb_pos_x.count() == 3
    assert [dlg.cmb_pos_x.itemData(i) for i in range(3)] == \
        [POS_X_AXIS_TOP, POS_X_AXIS_BOTTOM, POS_X_AXIS_ORIGIN]
    assert dlg.cmb_schrift_x.count() == 2
    assert dlg.cmb_schrift_x.itemData(0) == SCHRIFT_X_TOP
    # Vị trí trục Y (links/rechts/Nullpunkt) và chỗ đặt số (links/rechts)
    assert dlg.cmb_pos_y.count() == 3
    assert [dlg.cmb_pos_y.itemData(i) for i in range(3)] == \
        [POS_Y_AXIS_LEFT, POS_Y_AXIS_RIGHT, POS_Y_AXIS_ORIGIN]
    assert dlg.cmb_schrift_y.count() == 2
    assert dlg.cmb_schrift_y.itemData(1) == SCHRIFT_Y_RIGHT
    # Bề rộng/bề cao một ô lưới + hai tuỳ chọn còn thiếu
    assert dlg.txt_grid_width is not None and dlg.txt_grid_height is not None
    assert dlg.chk_margins is not None and dlg.chk_sci is not None
    # Các ô cũ vẫn còn nguyên
    for attr in ("txt_x_min", "txt_x_max", "txt_x_step", "txt_label_x",
                 "txt_y_min", "txt_y_max", "txt_y_step", "txt_label_y",
                 "chk_grid", "chk_gentle", "chk_auto",
                 "btn_col_axes", "btn_col_grid", "btn_col_text"):
        assert getattr(dlg, attr) is not None, attr


# ----------------------------------------------------------------------------
# TC7-110 — round-trip nạp/lưu
# ----------------------------------------------------------------------------
def test_tc7_110_scale_round_trip(qtbot):
    scale = GraphScale("scale1")
    dlg = SkalenProperties(scale)
    qtbot.addWidget(dlg)

    dlg.cmb_pos_x.setCurrentIndex(dlg.cmb_pos_x.findData(POS_X_AXIS_TOP))
    dlg.cmb_pos_y.setCurrentIndex(dlg.cmb_pos_y.findData(POS_Y_AXIS_RIGHT))
    dlg.cmb_schrift_x.setCurrentIndex(dlg.cmb_schrift_x.findData(SCHRIFT_X_TOP))
    dlg.cmb_schrift_y.setCurrentIndex(dlg.cmb_schrift_y.findData(SCHRIFT_Y_RIGHT))
    dlg.txt_grid_width.setText("2.5")
    dlg.txt_grid_height.setText("4")
    dlg.chk_margins.setChecked(True)
    dlg.chk_sci.setChecked(True)
    dlg._on_ok()

    assert scale.pos_x_axis == POS_X_AXIS_TOP
    assert scale.pos_y_axis == POS_Y_AXIS_RIGHT
    assert scale.schrift_x == SCHRIFT_X_TOP
    assert scale.schrift_y == SCHRIFT_Y_RIGHT
    assert (scale.grid_x, scale.grid_y) == (2.5, 4.0)
    assert scale.show_margins and scale.sci_not

    model = GraphWidget("g1").model
    scale.save_to_model(model, "scale0")
    again = GraphScale("khac")
    again.load_from_model(model, "scale0")

    # Không được mất khoá nào khi lưu (chrift*achse từng bị bỏ sót)
    for key in (f"scale0_{ATTR_SCALE_GRID_WIDTH}", f"scale0_{ATTR_SCALE_GRID_HEIGHT}",
                f"scale0_{ATTR_SCALE_SHOW_MARGINS}", f"scale0_{ATTR_SCALE_SCI_NOT}",
                f"scale0_{ATTR_SCALE_SCHRIFT_X}", f"scale0_{ATTR_SCALE_SCHRIFT_Y}",
                f"scale0_{ATTR_SCALE_POS_X_AXIS}", f"scale0_{ATTR_SCALE_POS_Y_AXIS}"):
        assert key in model.data, key
    assert again.pos_x_axis == POS_X_AXIS_TOP
    assert again.pos_y_axis == POS_Y_AXIS_RIGHT
    assert again.schrift_x == SCHRIFT_X_TOP
    assert again.schrift_y == SCHRIFT_Y_RIGHT
    assert (again.grid_x, again.grid_y) == (2.5, 4.0)
    assert again.show_margins and again.sci_not


# ----------------------------------------------------------------------------
# TC7-111 — tệp cũ giữ nguyên cách vẽ
# ----------------------------------------------------------------------------
def test_tc7_111_legacy_file_keeps_origin_axes():
    from model.widget_model import WidgetModel

    # PyPAKMA < 0.7.21 ghi gridx/gridy nhưng chưa bao giờ dùng pos*achse để vẽ
    legacy = WidgetModel("g1")
    legacy.put("scale0_gridx", 2.0)
    legacy.put("scale0_posxachse", POS_X_AXIS_TOP)
    legacy.put("scale0_posyachse", POS_Y_AXIS_RIGHT)
    s = GraphScale("scale1")
    s.load_from_model(legacy, "scale0")
    assert s.pos_x_axis == POS_X_AXIS_ORIGIN
    assert s.pos_y_axis == POS_Y_AXIS_ORIGIN
    assert s.grid_x == 2.0                     # gridx cũ vẫn được đọc
    assert s.schrift_x == SCHRIFT_X_BOTTOM     # tệp cũ không có schrift* -> như trước
    assert s.schrift_y == SCHRIFT_Y_LEFT

    # Tệp JPAKMA/0.7.21+ có gridwidth -> tôn trọng đúng vị trí đã lưu
    modern = WidgetModel("g1")
    modern.put("scale0_gridwidth", 2.0)
    modern.put("scale0_posxachse", POS_X_AXIS_TOP)
    modern.put("scale0_posyachse", POS_Y_AXIS_RIGHT)
    m = GraphScale("scale1")
    m.load_from_model(modern, "scale0")
    assert m.pos_x_axis == POS_X_AXIS_TOP
    assert m.pos_y_axis == POS_Y_AXIS_RIGHT
    assert m.grid_x == 2.0


# ----------------------------------------------------------------------------
# TC7-112 — hình học trục và lề
# ----------------------------------------------------------------------------
def test_tc7_112_axis_positions_and_padding():
    scale = GraphScale("scale1")
    rect = QRectF(0.0, 0.0, 200.0, 100.0)

    assert scale.axis_padding() == (36.0, 16.0, 16.0, 26.0)   # nhãn dưới + trái
    scale.schrift_x = SCHRIFT_X_TOP
    scale.schrift_y = SCHRIFT_Y_RIGHT
    left, top, right, bottom = scale.axis_padding()
    assert top > 16.0 and right > 16.0 and bottom < 26.0 and left < 36.0

    scale.schrift_x = SCHRIFT_X_BOTTOM
    scale.schrift_y = SCHRIFT_Y_LEFT
    # Trục X: trên / dưới / tại gốc (dải -10..10 -> gốc nằm giữa)
    scale.pos_x_axis = POS_X_AXIS_TOP
    assert scale.x_axis_screen_y(rect) == pytest.approx(rect.top())
    scale.pos_x_axis = POS_X_AXIS_BOTTOM
    assert scale.x_axis_screen_y(rect) == pytest.approx(rect.bottom())
    scale.pos_x_axis = POS_X_AXIS_ORIGIN
    assert scale.x_axis_screen_y(rect) == pytest.approx(50.0)

    # Trục Y: trái / phải / tại gốc
    scale.pos_y_axis = POS_Y_AXIS_LEFT
    assert scale.y_axis_screen_x(rect) == pytest.approx(rect.left())
    scale.pos_y_axis = POS_Y_AXIS_RIGHT
    assert scale.y_axis_screen_x(rect) == pytest.approx(rect.right())
    scale.pos_y_axis = POS_Y_AXIS_ORIGIN
    assert scale.y_axis_screen_x(rect) == pytest.approx(100.0)

    # 0 nằm ngoài dải -> kẹp về mép gần nhất (getYPosXAchse của JPAKMA)
    scale.y_min, scale.y_max = 4.0, 20.0
    assert scale.x_axis_screen_y(rect) == pytest.approx(rect.bottom())
    scale.y_min, scale.y_max = -20.0, -4.0
    assert scale.x_axis_screen_y(rect) == pytest.approx(rect.top())
    scale.x_min, scale.x_max = 3.0, 9.0
    assert scale.y_axis_screen_x(rect) == pytest.approx(rect.left())


# ----------------------------------------------------------------------------
# TC7-113 — bước ghi số, ô lưới, nhãn khoa học
# ----------------------------------------------------------------------------
def test_tc7_113_label_step_grid_and_sci_notation():
    scale = GraphScale("scale1")       # mặc định -10..10
    assert scale.label_step_x() == pytest.approx(5.0)
    assert scale.label_values_x() == [-10.0, -5.0, 0.0, 5.0, 10.0]

    # Dải 0..1 -> bước 0.5; dải 30 đơn vị bậc 10 -> bước 10 (như JPAKMA)
    scale.x_min, scale.x_max = 0.0, 1.0
    assert scale.label_step_x() == pytest.approx(0.5)
    assert scale.label_values_x() == [0.0, 0.5, 1.0]
    scale.x_min, scale.x_max = -13.0, 17.0
    assert scale.label_step_x() == pytest.approx(10.0)
    assert scale.label_values_x() == [-10.0, 0.0, 10.0]

    # Nhập bước tường minh thì vẽ đúng bội số của bước, kể cả dải lệch gốc
    scale.x_step = 5.0
    scale.x_min, scale.x_max = -3.7, 12.4
    assert scale.label_step_x() == pytest.approx(5.0)
    assert scale.label_values_x() == [0.0, 5.0, 10.0]

    # Bước quá nhỏ so với dải: không vẽ hàng nghìn vạch -> chia đều 4 khoảng
    scale.x_min, scale.x_max = 10.0, 20.0
    scale.x_step = 0.001
    assert len(scale.label_values_x()) == 5

    # Ô lưới: để trống (0) thì lấy theo bước số, nhập thì dùng đúng giá trị
    scale.grid_x = 0.0
    assert scale.grid_step_x() == 0.0
    scale.grid_x = 2.5
    assert scale.grid_step_x() == pytest.approx(2.5)
    assert scale.grid_step_y() == 0.0

    # Nhãn kiểu khoa học 1.5E3 / thập phân thường
    scale.sci_not = True
    assert scale.format_value(1500.0) == "1.5E3"
    assert scale.format_value(-0.002) == "-2.0E-3"
    assert scale.format_value(0.0) == "0"
    scale.sci_not = False
    assert scale.format_value(0.05, 0.05) == "0.05"


# ----------------------------------------------------------------------------
# TC7-114 — vẽ được mọi tổ hợp, marginal values thêm nhãn ở đầu mút
# ----------------------------------------------------------------------------
def test_tc7_114_paint_all_positions_and_margins(qtbot):
    graph = GraphWidget("g1")
    scale = graph.scales[0]

    for pos_x in (POS_X_AXIS_TOP, POS_X_AXIS_BOTTOM, POS_X_AXIS_ORIGIN):
        for pos_y in (POS_Y_AXIS_LEFT, POS_Y_AXIS_RIGHT, POS_Y_AXIS_ORIGIN):
            for schrift_x in (SCHRIFT_X_TOP, SCHRIFT_X_BOTTOM):
                for schrift_y in (SCHRIFT_Y_LEFT, SCHRIFT_Y_RIGHT):
                    scale.pos_x_axis, scale.pos_y_axis = pos_x, pos_y
                    scale.schrift_x, scale.schrift_y = schrift_x, schrift_y
                    assert _render(graph) > 0

    # Dải mà hai đầu mút không trùng vạch chia: bật marginal -> có thêm chữ
    scale.pos_x_axis, scale.pos_y_axis = POS_X_AXIS_ORIGIN, POS_Y_AXIS_ORIGIN
    scale.schrift_x, scale.schrift_y = SCHRIFT_X_BOTTOM, SCHRIFT_Y_LEFT
    scale.x_min, scale.x_max = -13.0, 17.0
    scale.y_min, scale.y_max = -13.0, 17.0
    scale.show_margins = False
    khong_marginal = _render(graph)
    scale.show_margins = True
    co_marginal = _render(graph)
    assert co_marginal > khong_marginal

    # Lưới mịn 'gentle' và ô lưới tuỳ ý vẫn vẽ bình thường
    scale.grid_x = scale.grid_y = 0.2
    scale.gentle_grid = True
    assert _render(graph) > 0
    scale.show_grid = False
    assert _render(graph) > 0


# ----------------------------------------------------------------------------
# TC7-115 — bước chia 0 = tự động, hộp thoại không bị chặn OK
# ----------------------------------------------------------------------------
def test_tc7_115_zero_step_is_accepted(qtbot):
    field = QLineEdit("-1")
    ok, msg = check_step_allow_zero(field)
    assert not ok and msg

    field.setText("0")
    assert check_step_allow_zero(field) == (True, "")
    field.setText("2.5")
    assert check_step_allow_zero(field) == (True, "")

    # Mặc định của GraphScale là bước 0 (tự động) -> OK phải chấp nhận,
    # nếu không hộp thoại không bao giờ lưu được khi người dùng không sửa gì.
    scale = GraphScale("scale1")
    dlg = SkalenProperties(scale)
    qtbot.addWidget(dlg)
    assert scale.x_step == 0.0
    dlg._on_ok()
    assert dlg.result() == QDialog.DialogCode.Accepted
    assert scale.x_step == 0.0
