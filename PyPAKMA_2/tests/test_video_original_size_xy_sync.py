# -*- coding: utf-8 -*-
"""TC9-36: VideoWidget — _apply_original_size đồng bộ x/y (góc trên-trái) theo
pos() -> không "nhảy" vị trí khi mở/đóng Properties hoặc lưu/nạp lại .pap.
"""
import math

from PyQt6.QtCore import QPointF

from gui.widget.video_widget import VideoWidget
from util.constants import (
    ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT, ATTR_VIDEO_ORIGINAL_SIZE,
)

from conftest import put_on_scene


def test_apply_original_size_keeps_center_and_syncs_model_xy(qtbot):
    """Bật Original size -> width/height = độ gốc, GIỮ tâm pos(), và x/y model
    phải khớp góc trên-trái hộp MỚI (tâm suy ra từ model == pos)."""
    video = VideoWidget(name="video2")
    put_on_scene(video)
    video.setPos(300.0, 200.0)                 # ghi luôn x/y vào model
    video.native_size = lambda: (160, 90)
    video.model.put(ATTR_VIDEO_ORIGINAL_SIZE, 1)

    video.update_from_model()

    assert float(video.model.get(ATTR_WIDTH)) == 160
    assert float(video.model.get(ATTR_HEIGHT)) == 90
    # Tâm trên canvas KHÔNG đổi
    assert video.pos() == QPointF(300.0, 200.0)

    r = video.rect()
    mx = float(video.model.get(ATTR_X))
    my = float(video.model.get(ATTR_Y))
    assert math.isclose(mx, video.pos().x() + r.left(), abs_tol=1e-6)
    assert math.isclose(my, video.pos().y() + r.top(), abs_tol=1e-6)
    # Tâm suy ra từ model (x + w/2) trùng pos -> OrtSheet hiển thị đúng
    assert math.isclose(mx + r.width() / 2.0, video.pos().x(), abs_tol=1e-6)
    assert math.isclose(my + r.height() / 2.0, video.pos().y(), abs_tol=1e-6)


def test_apply_original_size_second_update_does_not_move(qtbot):
    """Nạp/đóng mở lần thứ hai (đường Cancel/OK của Properties) KHÔNG được nhảy."""
    video = VideoWidget(name="video3")
    put_on_scene(video)
    video.setPos(300.0, 200.0)
    video.native_size = lambda: (160, 90)
    video.model.put(ATTR_VIDEO_ORIGINAL_SIZE, 1)

    video.update_from_model()
    pos_after_first = QPointF(video.pos())

    # update_from_model lần nữa mô phỏng vòng OK/Cancel của hộp thoại.
    video.update_from_model()

    assert video.pos() == pos_after_first
    r = video.rect()
    assert math.isclose(float(video.model.get(ATTR_X)) + r.width() / 2.0,
                        video.pos().x(), abs_tol=1e-6)


def test_original_size_off_keeps_user_geometry(qtbot):
    """Không bật Original size -> kích thước người dùng đặt được giữ nguyên."""
    video = VideoWidget(name="video4")
    put_on_scene(video)
    video.setPos(120.0, 80.0)
    video.native_size = lambda: (160, 90)
    video.model.put(ATTR_WIDTH, 70)
    video.model.put(ATTR_HEIGHT, 50)

    video.update_from_model()

    assert float(video.model.get(ATTR_WIDTH)) == 70
    assert float(video.model.get(ATTR_HEIGHT)) == 50