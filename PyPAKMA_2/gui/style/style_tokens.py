"""
Các token định kiểu giao diện (Design Tokens, Colors, Fonts, ButtonStyles, FrameStyles, DiffColors) tập trung cho PyPAKMA_2.
Loại bỏ magic string CSS và mã màu cứng trong các widget và dialog.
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


class ButtonStyles:
    """Định dạng stylesheet chuẩn cho các loại nút bấm."""
    PRIMARY_GREEN = """
        QPushButton {
            background-color: #2ea44f;
            color: white;
            font-weight: bold;
            padding: 3px 10px;
            border-radius: 3px;
            border: 1px solid #2c974b;
        }
        QPushButton:hover {
            background-color: #2c974b;
        }
    """

    OUTLINE_DEFAULT = """
        QPushButton {
            padding: 3px 10px;
            border: 1px solid #d0d7de;
            border-radius: 3px;
            background-color: #ffffff;
            color: #24292f;
        }
        QPushButton:hover {
            background-color: #f3f4f6;
        }
    """

    CLEAR_DEFAULT = """
        QPushButton {
            padding: 3px 8px;
            border: 1px solid #d0d7de;
            border-radius: 3px;
            background-color: #ffffff;
            color: #24292f;
        }
        QPushButton:hover {
            background-color: #f3f4f6;
        }
    """


class FrameStyles:
    """Định dạng stylesheet cho các khung chứa và thanh điều khiển."""
    CONSOLE_BAR = "background-color: #f0f2f5; border-top: 1px solid #d0d7de; border-bottom: 1px solid #d0d7de;"
    HEADER_FRAME = "background-color: #f6f8fa; border-radius: 6px; padding: 6px;"
    CONSOLE_OUTPUT = "border: none; background-color: #ffffff; padding: 4px;"

    TIMELINE_LIST = """
        QListWidget {
            border: 1px solid #d0d7de;
            border-radius: 4px;
            background-color: #ffffff;
            font-family: 'Segoe UI';
            font-size: 11px;
        }
        QListWidget::item {
            padding: 6px 8px;
            border-bottom: 1px solid #f0f2f5;
        }
        QListWidget::item:selected {
            background-color: #e8f0fe;
            color: #1a73e8;
            font-weight: bold;
        }
    """


class DiffColors:
    """Màu sắc đánh dấu sai khác (Diff Viewer) theo chuẩn GitHub."""
    ADD_BG = "#e6ffec"
    ADD_TEXT = "#1a7f37"
    DEL_BG = "#ffebe9"
    DEL_TEXT = "#cf222e"
    HUNK_TEXT = "#8250df"
    NORMAL_TEXT = "#24292f"
