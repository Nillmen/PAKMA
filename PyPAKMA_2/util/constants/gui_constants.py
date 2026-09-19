"""
Thông số hình học, phông chữ và kích thước các phần tử giao diện người dùng chính (Main Frame, ToolBar, Palette, Script, WCC, Group).
"""

# --- Cửa sổ chính (Main Frame) ---
APP_TITLE = "PyPAKMA 2"
DEFAULT_WINDOW_WIDTH = 1024
DEFAULT_WINDOW_HEIGHT = 768
MIN_WINDOW_WIDTH = 640
MIN_WINDOW_HEIGHT = 480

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
SCRIPT_SPLITTER_SIZES = [850, 150]  # Tỉ lệ phân chia 85% Editor / 15% Console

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
WCC_TIP_BRING_FRONT = "Đưa đối tượng lên lớp trên cùng (Bring to Front)"
WCC_TIP_SEND_BACK = "Đưa đối tượng xuống lớp dưới cùng (Send to Back)"
WCC_TIP_TOGGLE_VIS = "Bật / tắt hiển thị đối tượng đang chọn"
WCC_TIP_TOGGLE_LOCK = "Khóa / mở khóa di chuyển đối tượng đang chọn"
WCC_TIP_PROPS = "Mở hộp thoại thuộc tính của đối tượng đang chọn"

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
GROUP_TIP_ADD = "Tạo nhóm mới từ các đối tượng đang được chọn trên Canvas"
GROUP_TIP_REMOVE = "Xóa nhóm đang chọn (không xóa đối tượng)"
GROUP_TIP_SELECT_MEMBERS = "Chọn đồng loạt tất cả đối tượng trong nhóm này trên Canvas"
