# -*- coding: utf-8 -*-
"""Chuẩn hóa khung cửa sổ (title bar, icon, phóng to/thu nhỏ, QSS) cho mọi hộp thoại & cửa sổ phụ.

Toàn bộ hộp thoại trong PyPAKMA 2 được quy về đúng 2 khuôn thống nhất:
  1. ``WINDOW_MODE_COMPACT`` ("compact"):
     - Dành cho hộp thoại cấu hình / thuộc tính dạng form gọn.
     - Thanh tiêu đề: ``[Icon PyPAKMA] Tiêu đề ... [X]`` — ẩn nút Thu nhỏ ``[-]``
       và Phóng to toàn màn hình ``[□]`` để không bị kéo loãng form, nhưng vẫn
       giữ viền kéo giãn vừa tay (trừ khi đặt ``fixed_size=True``).
  2. ``WINDOW_MODE_EXPANDABLE`` ("expandable"):
     - Dành cho cửa sổ làm việc nhiều nội dung (bảng dữ liệu, Bảng Sự Kiện,
       tài liệu, nhật ký, dao động ký, quản lý đối tượng/nhóm...).
     - Thanh tiêu đề: ``[Icon PyPAKMA] Tiêu đề ... [-] [□] [X]`` — cho phép
       thu nhỏ, phóng to toàn màn hình và kéo giãn tự do; bỏ hẳn kiểu ``Tool``
       (thanh tiêu đề hẹp mất icon và mất nút phóng to).
"""
from __future__ import annotations

import sys
from typing import Optional

from PyQt6.QtCore import QEvent, QObject, Qt
from PyQt6.QtWidgets import QApplication, QDialog, QWidget

from util.constants import FILE_DIALOG_QSS
from util.resource_manager import get_app_icon, load_stylesheet

WINDOW_MODE_COMPACT = "compact"
WINDOW_MODE_EXPANDABLE = "expandable"

_GWL_STYLE = -16
_WS_MAXIMIZEBOX = 0x00010000
_WS_MINIMIZEBOX = 0x00020000
_WS_THICKFRAME = 0x00040000
# SWP_NOSIZE | SWP_NOMOVE | SWP_NOZORDER | SWP_NOACTIVATE | SWP_FRAMECHANGED
_SWP_FRAME_ONLY = 0x0001 | 0x0002 | 0x0004 | 0x0010 | 0x0020


def _apply_win32_chrome(widget: QWidget, mode: str, fixed_size: bool = False) -> None:
    """Đồng bộ trực tiếp cờ Win32 GWL_STYLE trên Windows (khắc phục việc Qt6 tự bật
    WS_MAXIMIZEBOX/WS_MINIMIZEBOX cho mọi QDialog không đặt MSWindowsFixedSizeDialogHint)."""
    if sys.platform != "win32":
        return
    if QApplication.platformName().lower() != "windows":
        return
    try:
        hwnd = int(widget.winId())
        if not hwnd:
            return
        import ctypes
        user32 = ctypes.windll.user32
        style = user32.GetWindowLongW(hwnd, _GWL_STYLE)
        if mode == WINDOW_MODE_COMPACT:
            new_style = style & ~(_WS_MAXIMIZEBOX | _WS_MINIMIZEBOX)
            if fixed_size:
                new_style &= ~_WS_THICKFRAME
        else:
            new_style = style | _WS_MAXIMIZEBOX | _WS_MINIMIZEBOX | _WS_THICKFRAME
        if new_style != style:
            user32.SetWindowLongW(hwnd, _GWL_STYLE, new_style)
            user32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, _SWP_FRAME_ONLY)
    except Exception:
        pass


class _WindowChromeFilter(QObject):
    """Tự động đồng bộ lại khung Win32 mỗi khi cửa sổ được hiển thị hoặc đổi WinId."""

    def __init__(self, target: QWidget, mode: str, fixed_size: bool = False):
        super().__init__(target)
        self._target = target
        self._mode = mode
        self._fixed_size = fixed_size

    def eventFilter(self, obj, event):
        if obj is self._target and event.type() in (
            QEvent.Type.Show,
            QEvent.Type.WinIdChange,
        ):
            _apply_win32_chrome(self._target, self._mode, self._fixed_size)
        return False


def configure_dialog_window(
    widget: QWidget,
    *,
    mode: str = WINDOW_MODE_COMPACT,
    modal: Optional[bool] = None,
    fixed_size: bool = False,
    apply_qss_fallback: bool = True,
) -> None:
    """Áp dụng chuẩn khung cửa sổ thống nhất cho QDialog hoặc cửa sổ phụ QWidget.

    Tham số:
        mode: ``WINDOW_MODE_COMPACT`` (chỉ có [X], không phóng to toàn màn hình)
              hoặc ``WINDOW_MODE_EXPANDABLE`` (đầy đủ [-] [□] [X]).
        modal: Nếu truyền True/False và widget là QDialog thì gọi ``setModal(modal)``.
        fixed_size: True cho hộp thoại khóa cứng kích thước (như PMConsistencyDialog).
        apply_qss_fallback: Tự nạp ``dialog.qss`` khi app chưa nạp stylesheet tổng.
    """
    if mode not in (WINDOW_MODE_COMPACT, WINDOW_MODE_EXPANDABLE):
        raise ValueError(f"Unsupported dialog window mode: {mode!r}")

    is_dialog = isinstance(widget, QDialog)
    if mode == WINDOW_MODE_EXPANDABLE:
        base_type = Qt.WindowType.Dialog if is_dialog else Qt.WindowType.Window
        flags = (
            base_type
            | Qt.WindowType.WindowTitleHint
            | Qt.WindowType.WindowSystemMenuHint
            | Qt.WindowType.WindowMinimizeButtonHint
            | Qt.WindowType.WindowMaximizeButtonHint
            | Qt.WindowType.WindowCloseButtonHint
        )
    else:
        base_type = Qt.WindowType.Dialog if is_dialog else Qt.WindowType.Window
        flags = (
            base_type
            | Qt.WindowType.CustomizeWindowHint
            | Qt.WindowType.WindowTitleHint
            | Qt.WindowType.WindowSystemMenuHint
            | Qt.WindowType.WindowCloseButtonHint
        )
        if fixed_size:
            flags |= Qt.WindowType.MSWindowsFixedSizeDialogHint

    widget.setWindowFlags(flags)

    if modal is not None and is_dialog:
        widget.setModal(bool(modal))

    # Đảm bảo mọi hộp thoại/cửa sổ phụ luôn mang biểu tượng PyPAKMA
    if widget.windowIcon().isNull():
        app_icon = get_app_icon()
        if not app_icon.isNull():
            widget.setWindowIcon(app_icon)

    # Nạp QSS dự phòng khi hộp thoại được khởi tạo độc lập (hoặc trong unit test)
    if apply_qss_fallback and not widget.styleSheet():
        app = QApplication.instance()
        if app is not None and not app.styleSheet():
            css = load_stylesheet(FILE_DIALOG_QSS)
            if css:
                widget.setStyleSheet(css)

    widget.setProperty("_pakma_window_mode", mode)
    widget.setProperty("_pakma_window_fixed", bool(fixed_size))

    # Gắn bộ lọc sự kiện (idempotent) để đồng bộ chuẩn Win32 khi show()/WinIdChange
    old_flt = getattr(widget, "_pakma_chrome_filter", None)
    if old_flt is not None:
        try:
            widget.removeEventFilter(old_flt)
        except Exception:
            pass
    flt = _WindowChromeFilter(widget, mode, fixed_size)
    widget._pakma_chrome_filter = flt
    widget.installEventFilter(flt)
    if widget.testAttribute(Qt.WidgetAttribute.WA_WState_Created):
        _apply_win32_chrome(widget, mode, fixed_size)
