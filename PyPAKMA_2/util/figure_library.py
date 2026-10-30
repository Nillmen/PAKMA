"""Thư viện hình mẫu dựng sẵn — 31 bitmap của PAKMA (Delphi 5.0).

Nguồn: `PAKMA_BorlandDelphi5.0/Sources/pakbmp.res`, nạp bằng
`loadfromresourcename(Hinstance, PBitmaps[i])` trong `feigen.pas:1108`; danh
sách tên nằm ở `msutils.pas:180-187`. JPAKMA bỏ thư viện này khi chuyển sang
URL/Embed nên bản Python phải dựng lại.

Ảnh ở `resources/figures/` đã chuyển từ BMP (nền trắng) sang PNG nền trong
suốt và cắt sát nội dung — tương đương bbox mà PAKMA tính lúc nạp (mảng
`Bitmapbreite` / `Bitmaphoehe`). Thứ tự giữ đúng chỉ số `bildnr` 1..30 của
PAKMA; ba ảnh phụ (DREIECK, STIFT_ALT, TRASH) nằm cuối. Hai mục rỗng
(BITMAP6, BITMAP15) không đưa vào.
"""
import os
from typing import NamedTuple, Optional

from util.constants.paths import DIR_FIGURES, DIR_RESOURCES


class Figure(NamedTuple):
    """Một hình mẫu: khoá i18n, nhãn mặc định, tệp PNG và kích thước gốc."""

    key: str        # khoá dịch: figures.<key>
    label: str      # nhãn tiếng Anh dùng khi thiếu bản dịch
    file: str       # tên tệp trong resources/figures
    legacy: str     # tên resource trong pakbmp.res (đối chiếu .pap cũ)
    width: int      # bề rộng gốc (pixel) của nội dung
    height: int


FIGURES: tuple[Figure, ...] = (
    Figure("fahrrad", "Bicycle", "fahrrad.png", "FAHRRAD", 53, 27),
    Figure("fahrrad_klein", "Bicycle (small)", "fahrrad_klein.png", "FAHRRAD_KLEIN", 30, 16),
    Figure("auto1", "Car (green)", "auto1.png", "AUTO1", 69, 20),
    Figure("auto2", "Car (red)", "auto2.png", "AUTO2", 69, 17),
    Figure("laster", "Truck", "laster.png", "LASTER", 70, 38),
    Figure("gewicht", "Weight", "gewicht.png", "GEWICHT", 31, 45),
    Figure("wagen", "Wagon", "wagen.png", "WAGEN", 42, 20),
    Figure("kreis", "Circle", "kreis.png", "KREIS", 22, 20),
    Figure("kreis_gruen", "Circle (green)", "kreis_gruen.png", "KREIS_GRUEN", 22, 20),
    Figure("autobus", "Bus", "autobus.png", "AUTOBUS", 72, 39),
    Figure("jogger", "Runner", "jogger.png", "JOGGER", 16, 49),
    Figure("jogger_g", "Runner (grey)", "jogger_g.png", "JOGGER_G", 16, 49),
    Figure("fahrrad_2", "Cyclist", "fahrrad_2.png", "FAHRRAD_2", 53, 44),
    Figure("auto_g", "Car (grey)", "auto_g.png", "AUTO_G", 69, 17),
    Figure("autobus_g", "Bus (grey)", "autobus_g.png", "AUTOBUS_G", 72, 39),
    Figure("flugzeug", "Airplane", "flugzeug.png", "FLUGZEUG", 51, 24),
    Figure("stift", "Pen", "stift.png", "STIFT", 68, 30),
    Figure("kreis_fr", "Circle (outline)", "kreis_fr.png", "KREIS_FR", 43, 43),
    Figure("jogger_lauf", "Runner (running)", "jogger_lauf.png", "JOGGER_LAUF", 26, 50),
    Figure("rahmen", "Frame", "rahmen.png", "RAHMEN", 59, 28),
    Figure("rakete", "Rocket", "rakete.png", "Rakete", 33, 72),
    Figure("rakete2", "Rocket 2", "rakete2.png", "Rakete2", 21, 51),
    Figure("laster2", "Truck 2", "laster2.png", "Laster2", 70, 38),
    Figure("lkw_klein", "Truck (small)", "lkw_klein.png", "lkw_klein", 20, 14),
    Figure("auto_klein", "Car (small)", "auto_klein.png", "auto_klein", 19, 9),
    Figure("bus_klein", "Bus (small)", "bus_klein.png", "Bus_klein", 20, 14),
    Figure("auto_pol", "Police car", "auto_pol.png", "Auto_pol", 23, 15),
    Figure("rakete2k", "Rocket (small)", "rakete2k.png", "Rakete2k", 42, 35),
    Figure("stift_alt", "Pen (old)", "stift_alt.png", "STIFT_ALT", 137, 62),
    Figure("trash", "Trash bin", "trash.png", "TRASH", 66, 51),
    Figure("dreieck", "Triangle", "dreieck.png", "DREIECK", 67, 49),
)

# Tên resource gốc -> Figure, để nhận ra ảnh trong tệp .pap của PAKMA cũ.
FIGURES_BY_LEGACY = {f.legacy.upper(): f for f in FIGURES}


def figures_dir() -> str:
    """Đường dẫn tuyệt đối tới resources/figures."""
    util_dir = os.path.dirname(os.path.abspath(__file__))
    app_dir = os.path.dirname(util_dir)
    return os.path.join(app_dir, DIR_RESOURCES, DIR_FIGURES)


def figure_path(figure: Figure) -> str:
    """Đường dẫn tệp PNG của một hình mẫu."""
    return os.path.join(figures_dir(), figure.file)


def figure_by_legacy(name: str) -> Optional[Figure]:
    """Tra hình mẫu theo tên resource PAKMA (không phân biệt hoa thường)."""
    return FIGURES_BY_LEGACY.get(str(name or "").strip().upper())
