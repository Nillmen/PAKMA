"""
Thông số hình học, phông chữ và kích thước các phần tử giao diện người dùng chính (Main Frame, ToolBar, Palette, Script, WCC, Group).
"""

# --- Cửa sổ chính (Main Frame) ---
APP_TITLE = "PyPAKMA 2"
DEFAULT_WINDOW_WIDTH = 1024
DEFAULT_WINDOW_HEIGHT = 768
MIN_WINDOW_WIDTH = 640
MIN_WINDOW_HEIGHT = 480

# --- Kieu giao dien (style) & font mac dinh toan cuc ---
# Ep kieu 'Fusion' (style thuan Qt, doc lap OS/theme/Windows accent) de giao
# dien render giong nhau tung pixel tren moi may (Windows 10/11, dark/light,
# khac PyQt6 version) - dung tinh than JPAKMA/Swing (cung render moi OS).
APP_QT_STYLE = "Fusion"
# Font mac dinh cho widget chua duoc QSS dinh danh rieng (vd nut trong dialog).
APP_FONT_FAMILY = "Segoe UI"
APP_FONT_SIZE = 9

# --- Bang mau palette SANG co dinh (bat chu dark/light-mode cua OS) ---
# Dung thay cho style().standardPalette() vi tren Windows dark-mode, Fusion co
# the tra ve palette TOI -> toolbar/menu 'toi thui'. Hard-code mau sang giup
# giao dien dong nhat tuyet doi moi may.
PALETTE_WINDOW = "#f1f5f9"          # Nen cua so / toolbar / vung sau tab
PALETTE_WINDOW_TEXT = "#0f172a"
PALETTE_BASE = "#ffffff"            # Nen o nhap / danh sach
PALETTE_ALTERNATE_BASE = "#f8fafc"  # Nen dong chan le (QTableWidget alternating)
PALETTE_TEXT = "#0f172a"
PALETTE_BUTTON = "#f1f5f9"          # Nen nut / tieu de
PALETTE_BUTTON_TEXT = "#0f172a"
PALETTE_HIGHLIGHT = "#2563eb"       # Mau chong lang (chon)
PALETTE_HIGHLIGHTED_TEXT = "#ffffff"
PALETTE_TOOLTIP_BASE = "#fffbeb"
PALETTE_TOOLTIP_TEXT = "#0f172a"
PALETTE_TOOLTIP_BORDER = "#cbd5e1"   # 0.8.9: viền hint — cùng nguồn với palette
PALETTE_PLACEHOLDER_TEXT = "#64748b"
PALETTE_DISABLED_TEXT = "#94a3b8"
PALETTE_DISABLED_HIGHLIGHT = "#cbd5e1"
PALETTE_LIGHT = "#ffffff"            # Vien sang 3D
PALETTE_MIDLIGHT = "#e2e8f0"         # Vien trung sang
PALETTE_MID = "#cbd5e1"              # Vien trung binh (splitter, separator)
PALETTE_DARK = "#94a3b8"             # Vien dam
PALETTE_SHADOW = "#64748b"           # Bong nhe (tranh den tuyen OS dark mode)
PALETTE_LINK = "#2563eb"             # Lien ket
PALETTE_LINK_VISITED = "#7c3aed"     # Lien ket da bam
PALETTE_BRIGHT_TEXT = "#ffffff"      # Chu sang tren nen nhan

# --- Nạp dự án (.pap/.xml): ngưỡng phản hồi tiến độ ---
# Số đối tượng (anim widgets + PM nodes + connections) vượt mức này mới hiện
# hộp thoại tiến độ có nút Cancel; dưới mức này chỉ dùng con trỏ chờ để tránh
# hộp thoại "nháy" khó chịu với các tệp nhỏ vốn parse chỉ mất vài ms.
LOAD_PROGRESS_THRESHOLD = 150
LOAD_PROGRESS_LABEL = "Loading project..."
LOAD_PROGRESS_CANCEL_TEXT = "Cancel"
LOAD_PROGRESS_TITLE = "Loading"

# --- Xuất dự án (.pap/.xml): ngưỡng phản hồi tiến độ ---
SAVE_PROGRESS_THRESHOLD = 100
SAVE_PROGRESS_LABEL = "Saving project..."
SAVE_PROGRESS_CANCEL_TEXT = "Cancel"
SAVE_PROGRESS_TITLE = "Saving"

# --- Kích thước icon & nút toolbar ---
MAIN_TOOLBAR_ICON_SIZE = 24       # Kích thước icon thanh công cụ chính trên cùng
BUTTONBAR_ICON_SIZE = 20          # Kích thước icon thanh nút ngang (btnbar) trong Animation & Model

# --- Kích thước thanh công cụ dọc (Palette) ---
PALETTE_ICON_SIZE = 24            # Icon bên trong các nút palette
PALETTE_BTN_SIZE = 30             # Nút bấm hình vuông bao quanh icon
PALETTE_WIDTH = 36                # Chiều rộng cố định của dải palette bên trái
PALETTE_SCROLL_WIDTH = 38         # Chiều rộng khung cuộn Palette trong Animation
PALETTE_SCROLL_MAX_WIDTH = 42     # Chiều rộng tối đa của khung cuộn Palette trong Model
COLLAPSE_BTN_HEIGHT = 14          # Chiều cao của nút mũi tên thu gọn/mở rộng nhóm
COLLAPSE_ICON_WIDTH = 32          # Chiều rộng icon mũi tên thu gọn
COLLAPSE_ICON_HEIGHT = 8          # Chiều cao icon mũi tên thu gọn

# --- Cấu hình soạn thảo và Console (Script Tab) ---
SCRIPT_FONT_FAMILY = "Consolas"
SCRIPT_FONT_SIZE = 12
CONSOLE_FONT_FAMILY = "Consolas"
CONSOLE_FONT_SIZE = 10
# Splitter doc tab Script co 3 widget: [soan, thanh Tim kiem (an = 0),
# Console]. Tu 0.8.12 them thanh Tim kiem vao giua ma khong cap nhat danh
# sach nay nen Console bi chia size 0 (an den khi keo). 85% soan / 15% Console.
SCRIPT_SPLITTER_SIZES = [850, 0, 150]

# --- WidgetControlFrame (Object Control Center) ---
WCC_FRAME_TITLE = "Object Control Center"
WCC_DEFAULT_WIDTH = 460
WCC_DEFAULT_HEIGHT = 320
WCC_COLUMNS = ["Object", "Class", "Visible", "Locked", "Z-Order"]
WCC_COL_WIDTH_VIS = 60
WCC_COL_WIDTH_LOCK = 60
WCC_COL_WIDTH_Z = 60
WCC_COLOR_CLASS_TEXT = "#64748B"
WCC_BTN_BRING_FRONT = "▲ Bring Front"
WCC_BTN_SEND_BACK = "▼ Send Back"
WCC_BTN_TOGGLE_VIS = "Visible"
WCC_BTN_TOGGLE_LOCK = "Lock"
WCC_BTN_PROPS = "Props"
WCC_TIP_BRING_FRONT = "Bring the selected object to the front"
WCC_TIP_SEND_BACK = "Send the selected object to the back"
WCC_TIP_TOGGLE_VIS = "Toggle visibility of the selected object"
WCC_TIP_TOGGLE_LOCK = "Lock / unlock moving the selected object"
WCC_TIP_PROPS = "Open the property dialog of the selected object"

# --- GroupFrame (Group List) ---
GROUP_FRAME_TITLE = "Group List"
GROUP_DEFAULT_WIDTH = 420
GROUP_DEFAULT_HEIGHT = 300
GROUP_COLUMNS = ["Group Name", "Items", "Visible", "Locked"]
GROUP_COL_WIDTH_VIS = 60
GROUP_COL_WIDTH_LOCK = 60
GROUP_DEFAULT_PREFIX = "Group "
GROUP_BTN_ADD = "+ Add Group"
GROUP_BTN_REMOVE = "- Ungroup"
GROUP_BTN_SELECT_MEMBERS = "Select Members"
GROUP_TIP_ADD = "Create a new group from the selected objects on the Canvas"
GROUP_TIP_REMOVE = "Delete the selected group (without deleting objects)"
GROUP_TIP_SELECT_MEMBERS = "Select all objects in this group on the Canvas"

# --- PASCL syntax highlighter colors (PasclHighlighter) ---
COLOR_PASCL_COMMENT = "#7f8c8d"
COLOR_PASCL_STRING = "#27ae60"
COLOR_PASCL_NUMBER = "#e67e22"
COLOR_PASCL_WIDGET = "#e74c3c"
COLOR_PASCL_KEYWORD = "#2980b9"
COLOR_PASCL_FUNCTION = "#8e44ad"
