# -*- coding: utf-8 -*-
"""Cấu hình pytest cho PyPAKMA_2: chạy headless (offscreen) + đường dẫn import."""
import os
import sys
import pathlib

# Qt offscreen trước khi bất kỳ import PyQt6 nào xảy ra (môi trường CI/máy không
# có display vẫn chạy được test GUI).
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

# Máy có cả PySide6 lẫn PyQt6: pytest-qt mặc định ưu tiên PySide6 → ép về
# PyQt6 (binding thật của dự án) qua PYTEST_QT_API để isinstance(QWidget) khớp.
os.environ.setdefault("PYTEST_QT_API", "pyqt6")

# Font thật của Windows: offscreen không tự tìm thấy font hệ thống.
_WIN_FONTS = "C:/Windows/Fonts"
if os.path.isdir(_WIN_FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", _WIN_FONTS)

# Đảm bảo thư mục gốc dự án (chứa gui/, util/, model/) nằm trên sys.path
# để "import gui.dlg..." hoạt động khi pytest thu test từ tests/.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
