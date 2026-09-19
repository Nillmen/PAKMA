"""
Hằng số token định dạng (Colors, Fonts, DiffColors) tập trung cho PyPAKMA_2.
Chứa các giá trị màu sắc (Hex/RGB), phông chữ và bảng màu Diff Viewer.
Không chứa mã QSS/CSS (mã QSS nằm tập trung trong resources/style/).
"""


class Colors:
    """Bảng màu chủ đạo của ứng dụng (Palette Tokens)."""
    PRIMARY = "#0969da"
    PRIMARY_HOVER = "#0860ca"
    SUCCESS = "#2ea44f"
    SUCCESS_HOVER = "#2c974b"
    DANGER = "#cf222e"
    DANGER_HOVER = "#a40e26"
    WARNING = "#d97706"
    BORDER = "#d0d7de"
    BORDER_MUTED = "#e1e4e8"
    BG_LIGHT = "#f6f8fa"
    BG_CONTAINER = "#f0f2f5"
    BG_WHITE = "#ffffff"
    TEXT_MAIN = "#24292f"
    TEXT_MUTED = "#57606a"
    TEXT_WHITE = "#ffffff"
    SELECTED_BLUE = "#e8f0fe"
    SELECTED_BLUE_TEXT = "#1a73e8"


class Fonts:
    """Phông chữ hệ thống tiêu chuẩn."""
    CODE_FAMILY = "Consolas"
    UI_FAMILY = "Segoe UI"
    DEFAULT_UI_SIZE = 9
    CODE_SIZE = 12
    CONSOLE_SIZE = 10
    TITLE_SIZE = 12
    SUBTITLE_SIZE = 11


class DiffColors:
    """Màu sắc đánh dấu sai khác (Diff Viewer) theo chuẩn GitHub."""
    ADD_BG = "#e6ffec"
    ADD_TEXT = "#1a7f37"
    DEL_BG = "#ffebe9"
    DEL_TEXT = "#cf222e"
    HUNK_TEXT = "#8250df"
    NORMAL_TEXT = "#24292f"
