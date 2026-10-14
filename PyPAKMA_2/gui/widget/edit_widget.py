"""
Ánh xạ từ EditWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (editfield.gif).
Ô nhập liệu số học / chuỗi văn bản tương tác trực tiếp trên Canvas hoạt họa.

Đã tối ưu hóa theo Giải pháp 1:
- Vẽ trực tiếp bằng QPainter siêu nhẹ (khởi tạo và hiển thị tức thì ~0.3 ms, không bị khựng TSF/IME).
- Hỗ trợ chỉnh sửa trực quan in-place khi nhấp đúp chuột (Double Click) hoặc từ menu chuột phải.
"""
from typing import Optional
from PyQt6.QtWidgets import (
    QStyleOptionGraphicsItem, QWidget, QLineEdit, QMenu, QGraphicsItem
)
from PyQt6.QtCore import Qt, QRectF, QRect
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE,
    INPUT_PREFIX_EDIT, EDIT_DEFAULT_WIDTH, EDIT_DEFAULT_HEIGHT,
    EDIT_COLOR_BG, EDIT_COLOR_BORDER, EDIT_COLOR_TEXT,
    MENU_PROPERTIES, MENU_DELETE,
    ATTR_VALUE
)


class InlineEditor(QLineEdit):
    """Ô nhập văn bản trực tiếp nổi trên Viewport của Canvas khi người dùng chỉnh sửa."""
    def __init__(self, target_widget: "EditWidget", parent=None):
        super().__init__(parent)
        self.target_widget = target_widget
        self._committed = False

    def focusOutEvent(self, event):
        if not self._committed:
            self._committed = True
            self.target_widget.commit_inline_editing(self.text())
        super().focusOutEvent(event)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self._committed = True
            self.target_widget.cancel_inline_editing()
            event.accept()
            return
        elif event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if not self._committed:
                self._committed = True
                self.target_widget.commit_inline_editing(self.text())
            event.accept()
            return
        super().keyPressEvent(event)


class EditWidget(Widget):
    """
    Ô nhập liệu chuỗi / số học trực tiếp trên Canvas hoạt họa (Ánh xạ từ EditWidget.java / editfield.gif).
    Vẽ trực tiếp bằng QPainter siêu tốc, kích hoạt Inline Editor khi nhấp đúp.
    """
    PREFIX = INPUT_PREFIX_EDIT

    def __init__(self, name: str = f"{INPUT_PREFIX_EDIT}1", parent=None,
                 width: float = EDIT_DEFAULT_WIDTH, height: float = EDIT_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.has_labels = True
        self._active_editor: Optional[InlineEditor] = None
        self._init_handles()

        if not self.model.contains(ATTR_VALUE):
            self.model.put(ATTR_VALUE, "0.0")

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ nền trắng bo góc nhẹ và viền xám
        painter.setBrush(QBrush(QColor(EDIT_COLOR_BG)))
        painter.setPen(QPen(QColor(EDIT_COLOR_BORDER), 1.5))
        painter.drawRoundedRect(r, 4.0, 4.0)

        # 2. Khung viền đứt đoạn khi được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 4.0, 4.0)

        # 3. Vẽ văn bản giá trị nếu không có editor đang mở đè lên
        if not self._active_editor:
            painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE, QFont.Weight.Normal))
            painter.setPen(QPen(QColor(EDIT_COLOR_TEXT)))
            val_str = str(self.model.get(ATTR_VALUE, "0.0"))
            text_rect = r.adjusted(6.0, 2.0, -6.0, -2.0)
            painter.drawText(text_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, val_str)

        painter.restore()

    def start_inline_editing(self):
        """Bật ô nhập liệu trực quan in-place trên Viewport."""
        if not self.scene() or not self.scene().views():
            return
        view = self.scene().views()[0]
        viewport = view.viewport()

        # Đóng editor cũ nếu còn
        self.commit_inline_editing()

        # Tính tọa độ khung trên Viewport
        inner_r = self.rect().adjusted(2.0, 2.0, -2.0, -2.0)
        p_top_left = view.mapFromScene(self.mapToScene(inner_r.topLeft()))
        p_bottom_right = view.mapFromScene(self.mapToScene(inner_r.bottomRight()))
        vp_rect = QRect(p_top_left, p_bottom_right)

        editor = InlineEditor(self, viewport)
        editor.setObjectName("canvasInlineEditor")
        editor.setGeometry(vp_rect)
        editor.setText(str(self.model.get(ATTR_VALUE, "0.0")))
        editor.selectAll()
        editor.show()
        editor.setFocus()

        self._active_editor = editor
        self.update()

    def commit_inline_editing(self, text: Optional[str] = None):
        """Lưu giá trị từ inline editor vào model và đóng editor."""
        if self._active_editor:
            if text is None:
                text = self._active_editor.text()
            self.model.put(ATTR_VALUE, text)
            ed = self._active_editor
            self._active_editor = None
            ed.hide()
            ed.deleteLater()
            self.update()
            try:
                from pme.pme_engine import PMEEngine
                engine = PMEEngine.get_instance()
                if engine:
                    try:
                        num_val = float(text)
                        engine.update_variable(self.name, num_val)
                    except ValueError:
                        engine.update_variable(self.name, text)
            except Exception:
                pass

    def cancel_inline_editing(self):
        """Hủy chỉnh sửa mà không lưu giá trị."""
        if self._active_editor:
            ed = self._active_editor
            self._active_editor = None
            ed.hide()
            ed.deleteLater()
            self.update()

    def set_value(self, val):
        """Thiết lập giá trị chuỗi/số học (hỗ trợ mô phỏng động)."""
        self.model.put(ATTR_VALUE, str(val))
        self.update()

    def get_value(self) -> str:
        """Lấy giá trị hiện tại của ô nhập."""
        return str(self.model.get(ATTR_VALUE, "0.0"))

    def setRect(self, r: QRectF):
        super().setRect(r)
        # Nếu đang mở inline editor mà resize thì tự động lưu để tránh lệch vị trí
        if self._active_editor:
            self.commit_inline_editing()

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value):
        if change in (QGraphicsItem.GraphicsItemChange.ItemPositionChange,
                      QGraphicsItem.GraphicsItemChange.ItemSceneChange):
            if self._active_editor:
                self.commit_inline_editing()
        return super().itemChange(change, value)

    def mouseDoubleClickEvent(self, event):
        """Nhấp đúp chuột để kích hoạt chỉnh sửa trực tiếp (In-Place Edit)."""
        self.start_inline_editing()
        event.accept()

    def get_context_menu(self):
        """Menu ngữ cảnh với mục Edit Value... bổ sung vào menu chuẩn (Ánh xạ EditWidget.java)."""
        from PyQt6.QtGui import QAction
        menu = super().get_context_menu()
        first_action = menu.actions()[0] if menu.actions() else None
        act_edit = QAction("Edit Value...", menu)
        act_edit.triggered.connect(self.start_inline_editing)
        if first_action:
            menu.insertAction(first_action, act_edit)
            menu.insertSeparator(first_action)
        else:
            menu.addAction(act_edit)
        return menu


    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho EditWidget (OrtSheet, FarbSheet, OnChangeScriptSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.on_change_script_sheet import OnChangeScriptSheet

        pd = PropertyDialog(self.model, parent=parent)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        # JPAKMA InteractiveWidgetBase: tab Event script luon them cuoi (BACK).
        pd.add_sheet(OnChangeScriptSheet(pd))
        return pd
