"""0.8.8 (TC7-107 -> TC7-109): nút Reset có icon "về đầu" riêng, không mượn ô vuông dừng.

Trước 0.8.8 ResetSimulationAction dùng stop.gif giống hệt nút Chạy/Dừng đang
chạy -> trên toolbar hai ô vuông cạnh nhau không phân biệt được. Nay dùng
reset.png (mũi tên vòng tròn) do người dùng cung cấp.
"""
import os

from PyQt6.QtGui import QImage

from gui.action.reset_simulation_action import ResetSimulationAction
from util.constants import Icons
from util.resource_manager import get_icon, get_image_path


def test_tc7_107_reset_asset_ton_tai_va_doc_duoc():
    """reset.png nằm trong resources/images và Qt giải mã được (không rỗng)."""
    path = get_image_path(Icons.RESET)
    assert os.path.isfile(path), f"thiếu asset {Icons.RESET}"
    img = QImage(path)
    assert not img.isNull(), "reset.png không đọc được"
    assert img.width() >= 24 and img.height() >= 24, "icon quá nhỏ so với toolbar 24px"


def test_tc7_108_reset_action_dung_icon_moi():
    """Action Reset tải icon thật (pixmap không rỗng) — không rơi về icon trống."""
    act = ResetSimulationAction(None)  # engine chỉ dùng lúc triggered, không gọi ở đây
    icon = act.icon()
    pm = icon.pixmap(24, 24)
    assert not pm.isNull(), "icon của nút Reset không load được"


def test_tc7_109_reset_khong_trung_hinh_vs_dung():
    """Hình nút Reset khác hẳn hình vuông stop.gif (đúng yêu cầu phân biệt)."""
    reset_img = get_icon(Icons.RESET).pixmap(24, 24).toImage()
    stop_img = get_icon(Icons.STOP).pixmap(24, 24).toImage()
    assert not reset_img.isNull() and not stop_img.isNull()
    assert reset_img != stop_img, "Reset vẫn trùng hình với nút Dừng"
