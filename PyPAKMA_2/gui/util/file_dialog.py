"""
Hộp thoại chọn tệp dùng chung: mở đúng thư mục và NHỚ thư mục vừa dùng.

Vì sao cần một chỗ duy nhất: trước đây 15 điểm gọi QFileDialog tự tính thư mục
ban đầu mỗi nơi một kiểu (đa số truyền rỗng nên lần nào cũng mở ra thư mục chạy
của tiến trình), và không lần nào ghi lại nơi người dùng vừa chọn. Kết quả là
muốn mở tiếp tệp ảnh kế bên vừa lưu phải bấm đường dẫn lại từ đầu.

Quy ước thư mục mở ra (do AppSettings.start_directory giải quyết, yếu nhất bị
bỏ nếu thư mục không còn tồn tại):
    1. thư mục của chính gợi ý truyền vào (hint) - đang mở a.png thì về chỗ đó;
    2. thư mục dùng lần trước của cùng loại (mở hay lưu) - nhớ vĩnh viễn;
    3. thư mục người dùng đặt tay trong hộp Cài đặt;
    4. thư mục demo-pap đi kèm ứng dụng.

Mở và lưu nhớ RIÊNG, giống FileAction.defaultInDir/defaultOutDir của JPAKMA và
lade_dir của PAKMA 2002, chỉ khác là ở đây dữ liệu sống qua lần khởi động.
"""
import os

from PyQt6.QtWidgets import QFileDialog

from util.app_settings import AppSettings, DIR_KIND_OPEN, DIR_KIND_SAVE

__all__ = [
    "DIR_KIND_OPEN", "DIR_KIND_SAVE",
    "demo_project_dir", "start_directory", "remember_directory",
    "get_open_file_name", "get_save_file_name",
]


def demo_project_dir() -> str:
    """Thư mục demo-pap: _MEIPASS/demo-pap khi đóng gói, ../demo-pap khi chạy nguồn."""
    from util.resource_manager import get_project_root

    root = get_project_root()
    for candidate in (os.path.join(root, "demo-pap"),
                      os.path.abspath(os.path.join(root, os.pardir, "demo-pap"))):
        if os.path.isdir(candidate):
            return candidate
    return ""


def _existing_dir(path: str) -> str:
    """Trả về đường dẫn thư mục nếu thật sự tồn tại, ngược lại rỗng."""
    text = str(path or "").strip()
    if not text:
        return ""
    if os.path.isdir(text):
        return text
    parent = os.path.dirname(text)
    return parent if parent and os.path.isdir(parent) else ""


def start_directory(kind: str = DIR_KIND_OPEN, hint: str = "") -> str:
    """Thư mục nên mở cho hộp thoại loại `kind`; `hint` = tệp/đường dẫn đang có."""
    hinted = _existing_dir(hint)
    if hinted:
        return hinted
    return AppSettings.get_instance().start_directory(demo_project_dir(), kind)


def remember_directory(chosen: str, kind: str = DIR_KIND_OPEN) -> None:
    """Ghi lại thư mục vừa chọn (bỏ qua khi người dùng huỷ hộp thoại)."""
    folder = _existing_dir(chosen)
    if folder:
        AppSettings.get_instance().set_last_dir(kind, folder)


def get_open_file_name(parent, title: str, name_filter: str = "",
                       hint: str = "", kind: str = DIR_KIND_OPEN):
    """(đường_dẫn, bộ_lọc_đã_chọn) - giống QFileDialog.getOpenFileName, có nhớ thư mục."""
    path, selected_filter = QFileDialog.getOpenFileName(
        parent, title, start_directory(kind, hint), name_filter)
    if path:
        remember_directory(path, kind)
    return path, selected_filter


def get_save_file_name(parent, title: str, name_filter: str = "",
                       hint: str = "", kind: str = DIR_KIND_SAVE):
    """(đường_dẫn, bộ_lọc_đã_chọn) - giống QFileDialog.getSaveFileName, có nhớ thư mục.

    `hint` nhận cả đường dẫn tuyệt đối (tệp đang mở -> giữ nguyên tên) lẫn một
    cái tên thuần ("untitled.pap") - tên được ghép vào thư mục vừa tính ở trên.
    """
    folder = start_directory(kind, hint)
    name = os.path.basename(hint) if (hint and os.path.splitext(hint)[1]) else ""
    initial = os.path.join(folder, name) if folder and name else (folder or name)

    path, selected_filter = QFileDialog.getSaveFileName(
        parent, title, initial, name_filter)
    if path:
        remember_directory(path, kind)
    return path, selected_filter
