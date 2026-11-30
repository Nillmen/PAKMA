"""
Ánh xạ từ ButtonWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (button.gif).
Nút bấm tương tác trên Canvas hoạt họa.
Được nâng cấp thẩm mỹ 3D Authentic (Metallic gradient, 3D Bevel highlight & Shadow, hiệu ứng lún nút khi click).
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QLinearGradient

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE,
    INPUT_PREFIX_BUTTON, BUTTON_DEFAULT_WIDTH, BUTTON_DEFAULT_HEIGHT,
    BUTTON_COLOR_BORDER, BUTTON_COLOR_TEXT,
    BUTTON_GRADIENT_TOP, BUTTON_GRADIENT_MID, BUTTON_GRADIENT_BOT,
    BUTTON_PRESSED_TOP, BUTTON_PRESSED_BOT,
    BUTTON_BEVEL_LIGHT, BUTTON_BEVEL_SHADOW, BUTTON_CORNER_RADIUS,
    ATTR_TEXT, ATTR_VALUE
)


class ButtonWidget(Widget):
    """
    Nút bấm tương tác trên Canvas (Ánh xạ từ ButtonWidget.java / button.gif).
    Hỗ trợ nổi khối 3D chân thực, phân biệt rõ ràng với hình chữ nhật thụ động RectWidget,
    kèm phản hồi xúc giác khi nhấp chuột (tactile click feedback).
    """
    PREFIX = INPUT_PREFIX_BUTTON

    def __init__(self, name: str = f"{INPUT_PREFIX_BUTTON}1", parent=None,
                 width: float = BUTTON_DEFAULT_WIDTH, height: float = BUTTON_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.has_labels = True
        self._is_pressed = False
        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ thân nút với dải chuyển sắc Gradient 3D
        grad = QLinearGradient(r.topLeft(), r.bottomLeft())
        if self._is_pressed:
            grad.setColorAt(0.0, QColor(BUTTON_PRESSED_TOP))
            grad.setColorAt(0.35, QColor(BUTTON_GRADIENT_MID))
            grad.setColorAt(1.0, QColor(BUTTON_PRESSED_BOT))
            border_col = QColor(BUTTON_COLOR_BORDER).darker(115)
        else:
            grad.setColorAt(0.0, QColor(BUTTON_GRADIENT_TOP))
            grad.setColorAt(0.45, QColor(BUTTON_GRADIENT_MID))
            grad.setColorAt(1.0, QColor(BUTTON_GRADIENT_BOT))
            border_col = QColor(BUTTON_COLOR_BORDER)

        painter.setBrush(QBrush(grad))
        painter.setPen(QPen(border_col, 1.2))
        painter.drawRoundedRect(r, BUTTON_CORNER_RADIUS, BUTTON_CORNER_RADIUS)

        # 2. Đường viền phản quang 3D (Bevel Highlight trên đỉnh / Shadow ở đáy)
        if not self._is_pressed and r.width() > 8 and r.height() > 8:
            # Viền sáng mép trên
            bevel_pen = QPen(QColor(BUTTON_BEVEL_LIGHT), 1.0)
            painter.setPen(bevel_pen)
            painter.drawLine(
                QPointF(r.left() + BUTTON_CORNER_RADIUS, r.top() + 1.2),
                QPointF(r.right() - BUTTON_CORNER_RADIUS, r.top() + 1.2)
            )
            # Viền bóng đổ nhẹ mép đáy
            shadow_pen = QPen(QColor(BUTTON_BEVEL_SHADOW), 0.9)
            painter.setPen(shadow_pen)
            painter.drawLine(
                QPointF(r.left() + BUTTON_CORNER_RADIUS, r.bottom() - 1.0),
                QPointF(r.right() - BUTTON_CORNER_RADIUS, r.bottom() - 1.0)
            )

        # 3. Khung viền đứt đoạn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), BUTTON_CORNER_RADIUS, BUTTON_CORNER_RADIUS)

        # 4. Nhãn văn bản (Hơi thụt xuống 1px khi nút bị nhấn chìm)
        text = self.model.get(ATTR_TEXT, "")
        if not text and getattr(self, "is_design_mode", False):
            text = self.name

        if text:
            text_rect = r.adjusted(1, 1, 1, 1) if self._is_pressed else r
            painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE, QFont.Weight.Bold))
            painter.setPen(QPen(QColor(BUTTON_COLOR_TEXT)))
            painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, str(text))

        self._paint_border_labels(painter)
        painter.restore()

    def mousePressEvent(self, event):
        """Xử lý lún nút khi nhấn chuột."""
        if event.button() == Qt.MouseButton.LeftButton:
            if not getattr(self, "is_design_mode", False):
                self._is_pressed = True
                self.update()
                event.accept()
                return
        super().mousePressEvent(event)

    def click(self):
        """Kích hoạt hành vi bấm nút theo chương trình hoặc kiểm thử."""
        self._is_pressed = True
        self.mouseReleaseEvent(None)

    def mouseReleaseEvent(self, event=None):
        """Xử lý nảy nút và tăng biến đếm giá trị khi nhả chuột (tương tự ButtonWidget.java)."""
        is_left = True if event is None else (event.button() == Qt.MouseButton.LeftButton)
        if is_left:
            if self._is_pressed:
                self._is_pressed = False
                val = int(self.model.get(ATTR_VALUE, 0)) + 1
                self.model.put(ATTR_VALUE, val)
                self.update()
                try:
                    from pme.pme_engine import PMEEngine
                    engine = PMEEngine.get_instance()
                    if engine:
                        engine.update_variable(self.name, val)
                except Exception:
                    pass
        if event is not None:
            try:
                super().mouseReleaseEvent(event)
            except Exception:
                pass

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính cho ButtonWidget (ButtonDialogSheet, OrtSheet, FarbSheet, OnChangeScriptSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.button_dialog_sheet import ButtonDialogSheet
        from gui.dlg.on_change_script_sheet import OnChangeScriptSheet
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(ButtonDialogSheet(pd))
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        # JPAKMA InteractiveWidgetBase: tab Event script luon them cuoi (BACK).
        pd.add_sheet(OnChangeScriptSheet(pd))
        return pd

