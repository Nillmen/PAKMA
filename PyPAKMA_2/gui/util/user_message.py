"""
Hộp thoại thông báo thân thiện với người dùng cuối.

Tách hai lớp thông tin:
  - ``message``: câu thường, chỉ nói việc gì xảy ra và người dùng nên làm gì;
  - ``detail``: traceback / đường dẫn / mã lỗi, ẩn sau nút "Show Details" của
    QMessageBox để người vận hành vẫn gỡ lỗi được khi cần.

Nhờ vậy người dùng không phải đọc Python traceback trên màn hình, còn lập
trình viên vẫn có đủ dữ liệu kỹ thuật khi họ bấm xem chi tiết.
"""
from typing import Optional

from PyQt6.QtWidgets import QMessageBox, QWidget


def technical_detail(file_path: str, exc: Optional[BaseException] = None) -> str:
    """Chi tiết cho nút "Show Details": đường dẫn + traceback của `exc`.

    Dùng `format_exception` với chính `exc` (không phải `format_exc`) nên vẫn
    đúng traceback kể cả khi ngoại lệ được bắt ở nơi khác.
    """
    import traceback

    parts = [file_path]
    if exc is not None:
        trace = "".join(
            traceback.format_exception(type(exc), exc, exc.__traceback__)).strip()
        parts.append(trace or f"{type(exc).__name__}: {exc}")
    return "\n\n".join(part for part in parts if part)


def build_error_box(parent: Optional[QWidget], title: str, message: str,
                    detail: str = "") -> QMessageBox:
    """Tạo (chưa hiện) hộp lỗi: nội dung chính + chi tiết kỹ thuật thu gọn."""
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Critical)
    box.setWindowTitle(title)
    box.setText(message)
    if detail:
        box.setDetailedText(detail.strip())
    return box


def show_error(parent: Optional[QWidget], title: str, message: str,
               detail: str = "") -> None:
    """Hiện hộp lỗi thân thiện; ``detail`` chỉ mở ra khi người dùng yêu cầu."""
    build_error_box(parent, title, message, detail).exec()
