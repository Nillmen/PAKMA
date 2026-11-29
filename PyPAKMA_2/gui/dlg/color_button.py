"""
Widget nút chọn màu chuẩn giao diện (ColorButton) cho các hộp thoại PyPAKMA_2.
Hiển thị ô màu mẫu (swatch) dạng icon sắc nét và mở hộp thoại QColorDialog khi click.
Tuân thủ 100% định dạng giao diện của dialog.qss mà không sử dụng inline setStyleSheet.
"""
from PyQt6.QtWidgets import QPushButton, QColorDialog
from PyQt6.QtGui import QColor, QPixmap, QPainter, QIcon, QPen
from PyQt6.QtCore import pyqtSignal

from util.constants import COLOR_HANDLE_BORDER


class ColorButton(QPushButton):
    """
    Nút bấm chọn màu chuẩn giao diện.
    Tự động hiển thị ô swatch màu bên cạnh nhãn text và mở QColorDialog khi click.
    """
    colorChanged = pyqtSignal(str)

    def __init__(self, color_hex: str, label: str = "", dialog_title: str = "Select Color", parent=None):
        super().__init__(label, parent)
        self.color_hex = color_hex
        self.dialog_title = dialog_title
        self._update_swatch_icon()
        self.clicked.connect(self._on_clicked)

    def get_color(self) -> str:
        return self.color_hex

    def set_color(self, color_hex: str):
        self.color_hex = color_hex
        self._update_swatch_icon()

    def _update_swatch_icon(self):
        """Vẽ biểu tượng ô màu 18x18 có viền sắc nét."""
        pix = QPixmap(18, 18)
        pix.fill(QColor(self.color_hex))
        p = QPainter(pix)
        p.setPen(QPen(QColor(COLOR_HANDLE_BORDER), 1))
        p.drawRect(0, 0, 17, 17)
        p.end()
        self.setIcon(QIcon(pix))

    def _on_clicked(self):
        col = QColorDialog.getColor(
            QColor(self.color_hex), self, self.dialog_title,
            QColorDialog.ColorDialogOption.DontUseNativeDialog,
        )
        if col.isValid():
            self.set_color(col.name())
            self.colorChanged.emit(self.color_hex)
