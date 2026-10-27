"""Pane "Number format" dung chung (ánh xạ TextFormatPane.java của JPAKMA).

Ba nơi trong JPAKMA dùng cùng một pane này: TextAreaSheet ("format" của widget),
ProjectOptionsDialog ("format" toàn cục của dự án) và ScrollBarDialogSheet
("rangeformat"). Gộp về đây để không phải chép lại logic StockAction /
load / save ở từng hộp thoại.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QLineEdit
)
from util.i18n import tr

# TextFormatPane.java:formats — 6 mẫu dựng sẵn; 2 mục đầu (default/custom)
# được dịch riêng nên không nằm trong danh sách này.
FORMAT_PRESETS = ("0.##", "0.###E0", "##0.#####E0", "00%", "0.00 s", "0.00 m/s")


class NumberFormatPane(QWidget):
    """Combo (default / custom / 6 mẫu) + ô Pattern (chỉ bật khi chọn custom)."""

    def __init__(self, parent=None, title: str = ""):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        if title:
            layout.addWidget(QLabel(title, self))

        row_stock = QHBoxLayout()
        row_stock.setContentsMargins(0, 0, 0, 0)
        row_stock.setSpacing(8)
        row_stock.addWidget(QLabel(tr('dialog.format_stock', "Format:"), self))
        self.combo = QComboBox(self)
        self.combo.addItem(tr('dialog.format_default', "default"))
        self.combo.addItem(tr('dialog.format_custom', "custom"))
        self.combo.addItems(list(FORMAT_PRESETS))
        row_stock.addWidget(self.combo, 1)
        layout.addLayout(row_stock)

        row_pattern = QHBoxLayout()
        row_pattern.setContentsMargins(0, 0, 0, 0)
        row_pattern.setSpacing(8)
        row_pattern.addWidget(QLabel(tr('dialog.format_pattern', "Pattern:"), self))
        self.edit = QLineEdit(self)
        self.edit.setPlaceholderText(tr('dialog.sb_ph_pattern', "Pattern (e.g. 0.##)"))
        self.edit.setEnabled(False)          # mẫu dựng sẵn -> chỉ đọc
        row_pattern.addWidget(self.edit, 1)
        layout.addLayout(row_pattern)

        self.combo.currentIndexChanged.connect(self._on_index_changed)

    # --- TextFormatPane.StockAction -------------------------------------
    def _on_index_changed(self, index: int):
        """Chọn mẫu có sẵn -> chép vào ô Pattern rồi khoá ô lại."""
        if index == 0:
            self.edit.setText("")
        elif index > 1:
            self.edit.setText(FORMAT_PRESETS[index - 2])
        self.edit.setEnabled(index == 1)

    # --- TextFormatPane.loadProperties / saveProperties ------------------
    def pattern(self) -> str:
        """Mẫu đang chọn; chuỗi rỗng = mục "default" (bên gọi tự xoá key)."""
        if self.combo.currentIndex() == 0:
            return ""
        return self.edit.text().strip()

    def set_pattern(self, pattern: str):
        fmt = (pattern or "").strip()
        if not fmt:
            index = 0
        elif fmt in FORMAT_PRESETS:
            index = FORMAT_PRESETS.index(fmt) + 2
        else:
            index = 1
        self.combo.setCurrentIndex(index)     # phát _on_index_changed
        self.edit.setText("" if index == 0 else fmt)
        self.edit.setEnabled(index == 1)
