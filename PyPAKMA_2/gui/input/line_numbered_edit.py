"""
Trinh so co cot so dong ben trai (LineNumberedPlainTextEdit).

Ly do co: JPAKMA dinh kem LineNumberList vao cua so so script trong
ScriptView.java (dong 74-75) de nguoi dung doc loi "Line N, col M" la tim
thay dong ngay; QPlainTextEdit thuan cua Qt khong co san vung nay. Day la
mo hinh "Code Editor" chuan cua Qt: cua so viewport le mot ben trai, phan
le do LineNumberArea ve so dong theo documentLayout.

Nam o tang gui (gui/input) vi no la widget ho tro soan thao, dung duoc cho
moi QPlainTextEdit can so dong (hien tai: trinh so Script).
"""
from PyQt6.QtCore import QEvent, QRect, Qt
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import QPlainTextEdit, QWidget


class LineNumberArea(QWidget):
    """Dai so dong ben trai; viec ve delegate sang editor de dong mot cho
    logic (editor nam duoc document, viewport offset, font)."""

    def __init__(self, editor: "LineNumberedPlainTextEdit"):
        super().__init__(editor)
        self._editor = editor

    def sizeHint(self):
        return QRect(0, 0, self._editor.line_number_area_width(),
                     self._editor.height())

    def paintEvent(self, event):
        self._editor.line_number_area_paint_event(event)


class LineNumberedPlainTextEdit(QPlainTextEdit):
    """QPlainTextEdit co cot so dong; gi nguyen 100% API cua lop cha."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._line_number_area = LineNumberArea(self)
        self.blockCountChanged.connect(self._update_line_number_area_width)
        self.updateRequest.connect(self._update_line_number_area)
        self._update_line_number_area_width(0)

    def line_number_area_width(self) -> int:
        """Rong vung so = chu so 9 x so chu so cua so dong cuoi + le 2 ben."""
        digits = max(2, len(str(self.blockCount())))
        return 14 + self.fontMetrics().horizontalAdvance("9") * digits

    def _sync_gutter_geometry(self):
        cr = self.contentsRect()
        w = self.line_number_area_width()
        self.setViewportMargins(w + 4, 0, 0, 0)
        self._line_number_area.setGeometry(QRect(cr.left(), cr.top(), w, cr.height()))

    def _update_line_number_area_width(self, _new_count: int):
        self._sync_gutter_geometry()

    def setFont(self, font):
        super().setFont(font)
        if hasattr(self, "_line_number_area"):
            self._sync_gutter_geometry()

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() in (QEvent.Type.FontChange, QEvent.Type.StyleChange):
            if hasattr(self, "_line_number_area"):
                self._sync_gutter_geometry()

    def _update_line_number_area(self, rect, dy: int):
        if rect:
            self._line_number_area.update(
                0, rect.y(), self._line_number_area.width(), rect.height())
        else:
            self._line_number_area.update(
                0, 0, self._line_number_area.width(),
                self.viewport().height())
        if dy:
            self._line_number_area.scroll(0, dy)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._sync_gutter_geometry()

    def line_number_area_paint_event(self, event):
        """Ve so dong cho cac block dang nhin thay trong viewport."""
        painter = QPainter(self._line_number_area)
        try:
            painter.fillRect(event.rect(), QColor(245, 245, 245))
            width = self._line_number_area.width()
            # Đường kẻ mảnh phân tách cột số dòng với vùng chữ/con trỏ
            painter.setPen(QColor(226, 232, 240))
            painter.drawLine(width - 1, event.rect().top(), width - 1, event.rect().bottom())
            painter.setPen(QColor(130, 130, 130))
            painter.setFont(self.font())

            block = self.firstVisibleBlock()
            block_number = block.blockNumber()
            top = round(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
            bottom = top + round(self.blockBoundingRect(block).height())
            line_height = self.fontMetrics().height()

            while block.isValid() and top <= event.rect().bottom():
                if block.isVisible() and bottom >= event.rect().top():
                    painter.drawText(QRect(0, top, width - 6, line_height),
                                     Qt.AlignmentFlag.AlignRight,
                                     str(block_number + 1))
                block = block.next()
                top = bottom
                bottom = top + round(self.blockBoundingRect(block).height())
                block_number += 1
        finally:
            painter.end()
