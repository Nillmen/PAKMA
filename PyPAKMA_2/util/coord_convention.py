"""
Quy ước trục Y thống nhất toàn hệ thống (Y hướng LÊN, số dương = đi lên).

Toàn bộ lớp giao tiếp với người dùng — bao gồm:
  - Ô nhập tọa độ (OrtSheet, FusspunktSheet, EndpunktSheet, PinDialogSheet)
  - Dòng tọa độ bám chuột trên thanh trạng thái
  - Biểu thức công thức trục Y (yterm, ystartterm, yendterm)
  - Token tham chiếu đối tượng trên trục Y (<vat>.centery, .topy, .bottomy, .starty, .endy, .y...)
  - Kịch bản PASCL (moveTo, moveCenterTo, moveStart, moveEnd, moveVector, getY, getCenterY...)
đều dùng thống nhất hệ tọa độ Đề-các vật lý: trục Y hướng LÊN (Y_UP = True).

Riêng hệ tọa độ nội bộ của QGraphicsScene và các thuộc tính hình học tĩnh lưu
trong model / file .pap (x, y, from, to, xbase, ybase) giữ quy ước màn hình Qt/Java
(Y hướng xuống). Mọi phép chuyển đổi giữa Scene (Y xuống) và User/Formula/Script
(Y lên) đều đi qua hai hàm `y_scene_to_user` và `y_user_to_scene` tại module này.
"""

from dataclasses import dataclass
import math
from typing import Tuple

# Bật/tắt quy ước Y-hướng-lên ở lớp hiển thị (đặt False = quay về Y-xuống
# giống hệt JPAKMA tại mọi ô nhập).
Y_UP = True

_EPS = 1e-12


def y_scene_to_user(value: float) -> float:
    """Tọa độ scene/model (Y xuống) -> số người dùng thấy (Y lên)."""
    return -value if Y_UP else value


def y_user_to_scene(value: float) -> float:
    """Số người dùng nhập (Y lên) -> tọa độ scene/model (Y xuống)."""
    return -value if Y_UP else value


def is_legacy_jpakma_creator(creator) -> bool:
    """True khi tệp .pap được tạo bởi JPAKMA gốc (không phải PyPAKMA)."""
    return str(creator or "").strip().lower().startswith("jpakma")


def format_coordsys_label(name: str, scale_idx: int = -1, is_graph: bool = False) -> str:
    """Định dạng nhãn hiển thị của hệ quy chiếu (vd 'CoordinateWidget1', 'GraphWidget1:Scale0')."""
    clean = str(name or "").strip()
    if not clean:
        return ""
    if is_graph or scale_idx >= 0:
        idx = scale_idx if scale_idx >= 0 else 0
        return f"{clean}:Scale{idx}"
    return clean


@dataclass(frozen=True)
class CoordFrame:
    """Phép biến đổi affine tách trục bất biến giữa hệ tọa độ người dùng và Scene (Y xuống).

    Quy ước: ``to_scene(ux, uy) = (ox + ux * sx, oy + uy * sy)``.
    Thuần Python, không phụ thuộc Qt, an toàn để đọc từ luồng script (ScriptThread).
    """

    ox: float = 0.0
    oy: float = 0.0
    sx: float = 1.0
    sy: float = -1.0
    label: str = ""
    is_screen: bool = False

    @classmethod
    def screen(cls, label: str = "") -> "CoordFrame":
        """Hệ tọa độ màn hình mặc định (Y hướng lên khi Y_UP=True)."""
        return cls(ox=0.0, oy=0.0, sx=1.0, sy=(-1.0 if Y_UP else 1.0), label=label, is_screen=True)

    @classmethod
    def screen_y_down(cls, label: str = "") -> "CoordFrame":
        """Hệ tọa độ màn hình Y hướng xuống (tương thích kịch bản JPAKMA cũ không có coordsys)."""
        return cls(ox=0.0, oy=0.0, sx=1.0, sy=1.0, label=label, is_screen=True)

    @classmethod
    def from_axes(
        cls,
        cx: float,
        cy: float,
        half_w: float,
        half_h: float,
        xrange: float,
        yrange: float,
        xdir: int,
        ydir: int,
        label: str = "",
    ) -> "CoordFrame":
        """Tạo CoordFrame từ hình học của CoordinateWidget (tâm, nửa chiều dài vạch, dải, hướng trục).

        Quy ước JPAKMA: ``xdir``: 0=LEFT, 1=RIGHT; ``ydir``: 0=UP, 1=DOWN.
        Nếu ``xrange == 0`` (hoặc ``yrange == 0``) thì hệ số trục đó là ``0.0``.
        """
        xr = float(xrange)
        yr = float(yrange)
        if int(xdir) == 0:
            xr = -xr
        if int(ydir) == 0:
            yr = -yr
        sx = (float(half_w) / xr) if abs(xr) > _EPS else 0.0
        sy = (float(half_h) / yr) if abs(yr) > _EPS else 0.0
        return cls(ox=float(cx), oy=float(cy), sx=sx, sy=sy, label=label, is_screen=False)

    def to_scene(self, ux: float, uy: float) -> Tuple[float, float]:
        """Điểm trong hệ người dùng -> Scene (Y xuống)."""
        return (self.ox + float(ux) * self.sx, self.oy + float(uy) * self.sy)

    def from_scene(self, sx: float, sy: float) -> Tuple[float, float]:
        """Điểm trong Scene (Y xuống) -> hệ người dùng."""
        ux = (float(sx) - self.ox) / self.sx if abs(self.sx) > _EPS else 0.0
        uy = (float(sy) - self.oy) / self.sy if abs(self.sy) > _EPS else 0.0
        return (ux, uy)

    def delta_to_scene(self, dx: float, dy: float) -> Tuple[float, float]:
        """Vector độ dời có dấu: hệ người dùng -> Scene."""
        return (float(dx) * self.sx, float(dy) * self.sy)

    def delta_from_scene(self, dsx: float, dsy: float) -> Tuple[float, float]:
        """Vector độ dời có dấu: Scene -> hệ người dùng."""
        dx = float(dsx) / self.sx if abs(self.sx) > _EPS else 0.0
        dy = float(dsy) / self.sy if abs(self.sy) > _EPS else 0.0
        return (dx, dy)

    def size_to_scene(self, w: float, h: float) -> Tuple[float, float]:
        """Kích thước (luôn không âm): hệ người dùng -> Scene."""
        return (abs(float(w)) * abs(self.sx), abs(float(h)) * abs(self.sy))

    def size_from_scene(self, sw: float, sh: float) -> Tuple[float, float]:
        """Kích thước (luôn không âm): Scene -> hệ người dùng."""
        w = abs(float(sw)) / abs(self.sx) if abs(self.sx) > _EPS else 0.0
        h = abs(float(sh)) / abs(self.sy) if abs(self.sy) > _EPS else 0.0
        return (w, h)

    def polar_to_scene(self, r: float, phi: float) -> Tuple[float, float]:
        """Vector cực (r, phi rad) trong hệ người dùng -> vector độ dời Scene."""
        fr = float(r)
        fp = float(phi)
        return self.delta_to_scene(fr * math.cos(fp), fr * math.sin(fp))

    def polar_from_scene(self, dsx: float, dsy: float) -> Tuple[float, float]:
        """Vector độ dời Scene -> (r, phi rad) trong hệ người dùng."""
        dx, dy = self.delta_from_scene(dsx, dsy)
        return (math.hypot(dx, dy), math.atan2(dy, dx))

    def length_from_scene(self, dsx: float, dsy: float) -> float:
        """Độ dài đoạn thẳng Scene quy đổi về hệ người dùng (hỗ trợ hệ bất đẳng hướng)."""
        dx, dy = self.delta_from_scene(dsx, dsy)
        return math.hypot(dx, dy)
