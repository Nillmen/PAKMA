"""
Ánh xạ từ EditWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Ô nhập liệu số học / chuỗi văn bản tương tác trực tiếp trên Canvas hoạt họa.
"""
from typing import Optional
from PyQt6.QtWidgets import (
    QStyleOptionGraphicsItem, QWidget, QLineEdit, QGraphicsProxyWidget
)
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE,
    INPUT_PREFIX_EDIT, EDIT_DEFAULT_WIDTH, EDIT_DEFAULT_HEIGHT,
    EDIT_COLOR_BG, EDIT_COLOR_BORDER, EDIT_COLOR_TEXT
)


class EditWidget(Widget):
    """
    Ô nhập liệu chuỗi / số học trực tiếp trên Canvas hoạt họa (Ánh xạ từ EditWidget.java / editfield.gif).
    """
    PREFIX = INPUT_PREFIX_EDIT

    def __init__(self, name: str = f"{INPUT_PREFIX_EDIT}1", parent=None,
                 width: float = EDIT_DEFAULT_WIDTH, height: float = EDIT_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._proxy: Optional[QGraphicsProxyWidget] = None
        self._line_edit: Optional[QLineEdit] = None
        self._init_handles()

        if not self.model.contains("value"):
            self.model.put("value", "0.0")

        self._init_embedded_editor()

    def _init_embedded_editor(self):
        """Khởi tạo QLineEdit nhúng bên trong QGraphicsItem thông qua QGraphicsProxyWidget."""
        self._line_edit = QLineEdit()
        self._line_edit.setText(str(self.model.get("value", "0.0")))
        self._line_edit.setStyleSheet(
            "QLineEdit {"
            "  border: 1px solid #94A3B8;"
            "  border-radius: 3px;"
            "  background-color: #FFFFFF;"
            "  color: #0F172A;"
            "  padding: 1px 4px;"
            "  font-family: 'Segoe UI';"
            "  font-size: 11px;"
            "}"
            "QLineEdit:focus {"
            "  border: 1px solid #2563EB;"
            "}"
        )
        self._line_edit.editingFinished.connect(self._on_text_changed)

        self._proxy = QGraphicsProxyWidget(self)
        self._proxy.setWidget(self._line_edit)
        self._update_editor_geometry()

    def _on_text_changed(self):
        """Cập nhật giá trị vào model khi người dùng gõ phím Enter hoặc rời khỏi ô nhập."""
        if self._line_edit:
            new_text = self._line_edit.text()
            self.model.put("value", new_text)

    def _update_editor_geometry(self):
        """Cập nhật vị trí và kích thước của ô QLineEdit khớp với khung Widget."""
        if self._proxy:
            r = self.rect().adjusted(4.0, 4.0, -4.0, -4.0)
            self._proxy.setPos(r.topLeft())
            self._proxy.resize(r.size())

    def setRect(self, r: QRectF):
        super().setRect(r)
        self._update_editor_geometry()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # Nền bao ngoài
        painter.setBrush(QBrush(QColor(EDIT_COLOR_BG)))
        painter.setPen(QPen(QColor(EDIT_COLOR_BORDER), 1.5))
        painter.drawRoundedRect(r, 4.0, 4.0)

        # Viền chọn khi đối tượng đang được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 4.0, 4.0)

        painter.restore()
