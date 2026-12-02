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

from gui.input.number_line_edit import make_number_validator
from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width
from util.i18n import tr
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE,
    INPUT_PREFIX_EDIT, EDIT_DEFAULT_WIDTH, EDIT_DEFAULT_HEIGHT,
    EDIT_COLOR_BG, EDIT_COLOR_BORDER, EDIT_COLOR_TEXT,
    MENU_PROPERTIES, MENU_DELETE,
    ATTR_CLASS, ATTR_VALUE, ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_DASHES,
    ERR_NUMERIC_NOT_NUMBER
)


def _to_number(text: str) -> Optional[float]:
    """Parse gia tri so hoc cho o nhap canvas (chap nhan dau phay kieu VI).
    Tra ve None neu phi so/rong -> caller chan commit."""
    t = (text or "").strip().replace(",", ".")
    if not t:
        return None
    try:
        return float(t)
    except ValueError:
        return None


class InlineEditor(QLineEdit):
    """Ô nhập văn bản trực tiếp nổi trên Viewport của Canvas khi người dùng chỉnh sửa.
    Edit field la bien SO cua animation -> chan nhap lieu phi so tu goc
    (validator regex, KHONG phu thuoc locale) + Enter bi block se bao do, giu mo
    cho user sua."""
    def __init__(self, target_widget: "EditWidget", parent=None):
        super().__init__(parent)
        self.target_widget = target_widget
        self._committed = False
        # Regex validator: QDoubleValidator theo locale he thong se nuot dau "."
        self.setValidator(make_number_validator(self, "float"))
        self.textChanged.connect(self._clear_invalid_mark)

    def _clear_invalid_mark(self):
        if self.property("editorState") == "invalid":
            self.setProperty("editorState", "")
            self.style().unpolish(self)
            self.style().polish(self)
            self.setToolTip("")

    def _mark_invalid(self):
        self.setProperty("editorState", "invalid")
        self.style().unpolish(self)
        self.style().polish(self)
        self.setToolTip("\u26a0 " + tr("numeric.err_not_number", ERR_NUMERIC_NOT_NUMBER))

    def focusOutEvent(self, event):
        if not self._committed:
            self._committed = True
            if _to_number(self.text()) is not None:
                self.target_widget.commit_inline_editing(self.text())
            else:
                # Phi so khi mat focus: revert (KHONG luu rac vao model/engine)
                self.target_widget.cancel_inline_editing()
        super().focusOutEvent(event)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self._committed = True
            self.target_widget.cancel_inline_editing()
            event.accept()
            return
        elif event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if _to_number(self.text()) is not None:
                if not self._committed:
                    self._committed = True
                    self.target_widget.commit_inline_editing(self.text())
            else:
                self._mark_invalid()  # chan OK, o van mo de user sua tiep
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

        # Màu/viền khởi tạo khớp 100% với Preview ở tab Display (FarbSheet)
        self.fill_color = QColor(EDIT_COLOR_BG)
        self.border_color = QColor(EDIT_COLOR_BORDER)
        self.border_width = 1.0
        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            if not self.model.contains(ATTR_COLOR):
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if not self.model.contains(ATTR_BORDER_COLOR):
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            if not self.model.contains(ATTR_BORDER):
                self.model.put(ATTR_BORDER, 1)

        self._init_handles()

        if not self.model.contains(ATTR_VALUE):
            self.model.put(ATTR_VALUE, "0.0")

    def update_from_model(self):
        super().update_from_model()
        if hasattr(self, "model") and self.model:
            c = get_color(self.model, ATTR_COLOR, None)
            if c:
                self.fill_color = QColor(c)
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                self.border_color = QColor(bc)
            self.border_width = border_width(self.model, 1.5)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ nền và viền (tôn trọng màu nền / viền / nét đứt từ tab Display)
        bg_col = QColor(EDIT_COLOR_BG)
        b_col = QColor(EDIT_COLOR_BORDER)
        b_w = 1.5
        dash_pattern = []
        anim = getattr(self, "_anim_color", None)
        if isinstance(anim, QColor) and anim.isValid():
            bg_col = QColor(anim)
        elif hasattr(self, "model") and self.model:
            mc = get_color(self.model, ATTR_COLOR, None)
            if mc:
                bg_col = QColor(mc)
        if hasattr(self, "model") and self.model:
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                b_col = QColor(bc)
            b_w = border_width(self.model, 1.5)
            ds = self.model.get_string(ATTR_DASHES, "") or ""
            if ds:
                dash_pattern = parse_dash_pattern(ds)
        painter.setBrush(QBrush(bg_col))
        if b_w > 0:
            pen = QPen(b_col, b_w)
            if dash_pattern:
                pen.setDashPattern(dash_pattern)
            painter.setPen(pen)
        else:
            painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(r, 4.0, 4.0)

        # 2. Khung viền đứt đoạn khi được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 4.0, 4.0)

        # 3. Vẽ văn bản giá trị nếu không có editor đang mở đè lên (tự tương phản nền tối/sáng)
        if not self._active_editor:
            luma = 0.299 * bg_col.red() + 0.587 * bg_col.green() + 0.114 * bg_col.blue()
            text_col = QColor("#F8FAFC") if luma < 128.0 else QColor(EDIT_COLOR_TEXT)
            painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE, QFont.Weight.Normal))
            painter.setPen(QPen(text_col))
            val_str = str(self.model.get(ATTR_VALUE, "0.0"))
            text_rect = r.adjusted(6.0, 2.0, -6.0, -2.0)
            painter.drawText(text_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, val_str)

        self._paint_border_labels(painter)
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
        """Lưu giá trị số từ inline editor vào model + engine; phi so -> revert.
        Khong bao gio ghi chuoi rac vao ATTR_VALUE hay solver.state."""
        if self._active_editor:
            if text is None:
                text = self._active_editor.text()
            num = _to_number(text)
            ed = self._active_editor
            self._active_editor = None
            ed.hide()
            ed.deleteLater()
            if num is None:
                self.update()
                return False
            self.model.put(ATTR_VALUE, repr(num))
            self.update()
            try:
                from pme.pme_engine import PMEEngine
                engine = PMEEngine.get_instance()
                if engine:
                    engine.update_variable(self.name, num)
            except Exception:
                pass
            return True
        return False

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

    def setRect(self, r: QRectF, update_pivot: bool = False):
        # Phan so thieu update_pivot o day lam keo resize o nhap lieu bi loi
        # (Widget.continue_resizing goi setRect(..., update_pivot=True) ->
        # TypeError -> o khong phong/thu duoc). Chuyen tiep tham so xuong lop co.
        super().setRect(r, update_pivot)
        # Nếu đang mở inline editor mà resize thì tự động lưu để tránh lệch vị trí
        if self._active_editor:
            self.commit_inline_editing()

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value):
        if change in (QGraphicsItem.GraphicsItemChange.ItemPositionChange,
                      QGraphicsItem.GraphicsItemChange.ItemSceneChange):
            if self._active_editor:
                self.commit_inline_editing()
        return super().itemChange(change, value)

    def mousePressEvent(self, event):
        """Ở chế độ Run: nhấp 1 lần vào ô nhập liệu mở ngay bộ gõ số trực tiếp."""
        if event.button() == Qt.MouseButton.LeftButton and not self._is_design_mode_active():
            self.start_inline_editing()
            event.accept()
            return
        try:
            super().mousePressEvent(event)
        except TypeError:
            pass

    def mouseDoubleClickEvent(self, event):
        """Ở chế độ thiết kế: mở hộp thoại Properties (giống mọi widget khác);
        khi đang chạy mô phỏng: kích hoạt chỉnh sửa trực tiếp (In-Place Edit)."""
        if self._is_design_mode_active():
            super().mouseDoubleClickEvent(event)
            return
        self.start_inline_editing()
        event.accept()

    def get_context_menu(self):
        """Menu ngữ cảnh với mục Edit Value... bổ sung vào menu chuẩn (Ánh xạ EditWidget.java)."""
        from PyQt6.QtGui import QAction
        menu = super().get_context_menu()
        first_action = menu.actions()[0] if menu.actions() else None
        act_edit = QAction(tr("ui.edit_value", "Edit Value..."), menu)
        act_edit.triggered.connect(self.start_inline_editing)
        if first_action:
            menu.insertAction(first_action, act_edit)
            menu.insertSeparator(first_action)
        else:
            menu.addAction(act_edit)
        return menu


    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho EditWidget (EditDialogSheet, OrtSheet, FarbSheet, OnChangeScriptSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.edit_dialog_sheet import EditDialogSheet
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.on_change_script_sheet import OnChangeScriptSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(EditDialogSheet(pd), PropertyDialog.FRONT)
        # JPAKMA InteractiveWidgetBase: tab Event script luon them cuoi (BACK).
        pd.add_sheet(OnChangeScriptSheet(pd))
        return pd
