"""
InputAssistanceDialog: Calculator + Model Inputs (Trợ lý nhập liệu toán học).
Ánh xạ và hiện đại hóa từ InputAssistance.java & InputAssistancePanel.java của JPAKMA.
Cung cấp:
  1. Calculator: màn hình biểu thức, bàn phím số/toán tử và phím "=" tính ngay,
     sau đó chèn KẾT QUẢ hoặc cả BIỂU THỨC vào ô công thức đang sửa.
  2. Model Inputs: các biến đầu vào theo ngữ cảnh (Model vs Animation).
  3. Functions: danh sách hàm/hằng số toán học.
  4. Objects (Animation scope only): đối tượng trên Scene để chèn <Name>.property.
"""
from typing import List, Optional
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QGroupBox, QPushButton, QListWidget, QListWidgetItem, QLineEdit,
    QLabel, QAbstractItemView
)
from PyQt6.QtCore import Qt, pyqtSignal
from util.i18n import tr
from util.math_util import eval_math_term, format_number


class IAButton(QPushButton):
    """Nút bấm bàn phím ảo không chiếm focus của ô văn bản mục tiêu."""
    def __init__(self, text: str, parent: Optional[QWidget] = None):
        super().__init__(text, parent)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setMinimumSize(36, 30)
        font = self.font()
        font.setBold(True)
        self.setFont(font)


class InputAssistanceDialog(QDialog):
    """
    Cửa sổ Trợ lý nhập liệu toán học (Calculator + Model Inputs).
    Tính toán trên màn hình riêng rồi chèn số/biểu thức vào ô QLineEdit /
    FormulaLineEdit đang active.
    """
    text_inserted = pyqtSignal(str)

    # Tên hàm/khớp đúng với bộ giải SAFE_MATH_FUNCTIONS của util.math_util.
    DEFAULT_FUNCTIONS = [
        ("sin", "sin("),
        ("cos", "cos("),
        ("tan", "tan("),
        ("asin", "asin("),
        ("acos", "acos("),
        ("atan", "atan("),
        ("sinh", "sinh("),
        ("cosh", "cosh("),
        ("tanh", "tanh("),
        ("exp", "exp("),
        ("log", "log("),
        ("log10", "log10("),
        ("sqrt", "sqrt("),
        ("abs", "abs("),
        ("min", "min("),
        ("max", "max("),
        ("round", "round("),
        ("pi", "pi"),
        ("e", "e"),
    ]

    # Ký hiệu hiển thị trên bàn phím -> ký hiệu dùng khi tính toán.
    CALC_TEXT_MAP = (
        ("√", "sqrt"),
        ("π", "pi"),
        ("·", "*"),
        ("×", "*"),
        ("÷", "/"),
        ("−", "-"),
    )

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setWindowTitle(tr("dialog.input_assistant_title"))
        self.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.WindowCloseButtonHint)
        self.setModal(False)
        self.target_line_edit: Optional[QWidget] = None
        self.current_variables: List[str] = []
        self._last_result: Optional[float] = None

        self.init_ui()

    # =====================================================================
    # GIAO DIỆN
    # =====================================================================
    def init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        main_layout.addWidget(self._build_calculator())
        main_layout.addLayout(self._build_inputs_column())
        main_layout.addWidget(self._build_objects_box())

        self.setMinimumSize(820, 390)

    def _build_calculator(self) -> QGroupBox:
        """Khối Calculator: màn hình biểu thức, kết quả, bàn phím và nút chèn."""
        box = QGroupBox(tr("dialog.calculator", "Calculator"), self)
        box.setObjectName("iaCalcBox")
        layout = QVBoxLayout(box)
        layout.setContentsMargins(8, 12, 8, 8)
        layout.setSpacing(6)

        self.edit_calc = QLineEdit(box)
        self.edit_calc.setPlaceholderText(tr("dialog.calc_placeholder", "Nhập biểu thức, ví dụ 2*pi*3"))
        self.edit_calc.setClearButtonEnabled(True)
        self.edit_calc.returnPressed.connect(self._on_calc_equals)
        layout.addWidget(self.edit_calc)

        self.lbl_calc_result = QLabel("= ", box)
        self.lbl_calc_result.setObjectName("iaCalcResult")
        self.lbl_calc_result.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.lbl_calc_result.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.lbl_calc_result)

        grid = QGridLayout()
        grid.setSpacing(4)
        keys = [
            ("7", 0, 0), ("8", 0, 1), ("9", 0, 2), ("/", 0, 3),
            ("4", 1, 0), ("5", 1, 1), ("6", 1, 2), ("*", 1, 3),
            ("1", 2, 0), ("2", 2, 1), ("3", 2, 2), ("-", 2, 3),
            ("0", 3, 0), (".", 3, 1), ("(", 3, 2), (")", 3, 3),
            ("C", 4, 0), ("⌫", 4, 1), ("^", 4, 2), ("√", 4, 3),
        ]
        for text, row, col in keys:
            btn = IAButton(text, box)
            btn.clicked.connect(lambda checked=False, t=text: self._on_calc_key(t))
            grid.addWidget(btn, row, col)

        btn_equals = IAButton("=", box)
        btn_equals.setStyleSheet("font-weight: bold;")
        btn_equals.clicked.connect(self._on_calc_equals)
        grid.addWidget(btn_equals, 5, 0, 1, 4)
        layout.addLayout(grid)

        row_btns = QHBoxLayout()
        row_btns.setSpacing(6)
        btn_insert_val = QPushButton(tr("dialog.btn_insert_result", "Chèn kết quả"), box)
        btn_insert_val.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_insert_val.clicked.connect(self._on_insert_result)
        row_btns.addWidget(btn_insert_val)

        btn_insert_expr = QPushButton(tr("dialog.btn_insert_expr", "Chèn biểu thức"), box)
        btn_insert_expr.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_insert_expr.clicked.connect(self._on_insert_expression)
        row_btns.addWidget(btn_insert_expr)
        layout.addLayout(row_btns)
        return box

    def _build_inputs_column(self) -> QVBoxLayout:
        """Cột giữa: Model Inputs (biến) ở trên, Functions ở dưới."""
        column = QVBoxLayout()
        column.setSpacing(10)

        # 1. Biến đầu vào của mô hình / ngữ cảnh hiện tại
        self.box_inputs = QGroupBox(tr("dialog.tab_connected_inputs"), self)
        layout_inputs = QVBoxLayout(self.box_inputs)
        layout_inputs.setContentsMargins(8, 12, 8, 8)
        layout_inputs.setSpacing(6)

        self.list_inputs = QListWidget(self.box_inputs)
        self.list_inputs.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.list_inputs.itemDoubleClicked.connect(self._on_input_double_clicked)
        layout_inputs.addWidget(self.list_inputs)

        btn_insert_input = QPushButton(tr("dialog.btn_insert"), self.box_inputs)
        btn_insert_input.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_insert_input.clicked.connect(self._on_input_insert_clicked)
        layout_inputs.addWidget(btn_insert_input)
        column.addWidget(self.box_inputs, 1)

        # 2. Hàm / hằng số toán học
        box_func = QGroupBox(tr("dialog.tab_functions"), self)
        layout_func = QVBoxLayout(box_func)
        layout_func.setContentsMargins(8, 12, 8, 8)
        layout_func.setSpacing(6)

        self.list_func = QListWidget(box_func)
        self.list_func.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        for label, val in self.DEFAULT_FUNCTIONS:
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, val)
            self.list_func.addItem(item)
        self.list_func.itemDoubleClicked.connect(self._on_func_double_clicked)
        layout_func.addWidget(self.list_func)

        btn_insert_func = QPushButton(tr("dialog.btn_insert"), box_func)
        btn_insert_func.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_insert_func.clicked.connect(self._on_func_insert_clicked)
        layout_func.addWidget(btn_insert_func)
        column.addWidget(box_func, 1)
        return column

    def _build_objects_box(self) -> QGroupBox:
        """Khối đối tượng Scene (chỉ hiện khi set_scene_objects có dữ liệu)."""
        self.box_objects = QGroupBox(tr("dialog.tab_objects", "Objects"), self)
        self.box_objects.setObjectName("iaObjectsBox")
        layout_objects = QVBoxLayout(self.box_objects)
        layout_objects.setContentsMargins(8, 12, 8, 8)
        layout_objects.setSpacing(6)

        self.list_objects = QListWidget(self.box_objects)
        self.list_objects.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.list_objects.itemDoubleClicked.connect(self._on_object_double_clicked)
        layout_objects.addWidget(self.list_objects)

        btn_insert_obj = QPushButton(tr("dialog.btn_insert"), self.box_objects)
        btn_insert_obj.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_insert_obj.clicked.connect(self._on_object_insert_clicked)
        layout_objects.addWidget(btn_insert_obj)

        self.box_objects.setVisible(False)
        return self.box_objects

    # =====================================================================
    # CẤU HÌNH NGỮ CẢNH
    # =====================================================================
    def set_target(self, line_edit: Optional[QWidget]):
        """Gán ô nhập văn bản mục tiêu hiện tại."""
        self.target_line_edit = line_edit

    def set_variables(self, variables: List[str], group_title: str = "Inputs"):
        """Cập nhật danh sách biến đầu vào theo ngữ cảnh hiện tại."""
        self.current_variables = list(variables)
        self.box_inputs.setTitle(group_title)
        self.list_inputs.clear()
        for var_name in sorted(self.current_variables):
            item = QListWidgetItem(var_name)
            item.setData(Qt.ItemDataRole.UserRole, var_name)
            self.list_inputs.addItem(item)

    def set_scene_objects(self, objects):
        """Section 7.1: Populate danh sách đối tượng scene (name, class_short_name).
        An box khi danh sach rong (Model scope)."""
        self.list_objects.clear()
        if not objects:
            self.box_objects.setVisible(False)
            return
        for name, cls_short in objects:
            label = f"{name} ({cls_short})" if cls_short else name
            item = QListWidgetItem(label)
            # User role luu <Name> de insert
            item.setData(Qt.ItemDataRole.UserRole, f"<{name}>.")
            self.list_objects.addItem(item)
        self.box_objects.setVisible(True)

    # =====================================================================
    # CALCULATOR
    # =====================================================================
    def _on_calc_key(self, key: str):
        """Xử lý phím bấm của Calculator."""
        if key == "C":
            self.edit_calc.clear()
            self._set_calc_result(None, "")
            self.edit_calc.setFocus()
            return
        if key == "⌫":
            text = self.edit_calc.text()
            pos = self.edit_calc.cursorPosition()
            if pos > 0:
                self.edit_calc.setText(text[:pos - 1] + text[pos:])
                self.edit_calc.setCursorPosition(pos - 1)
            self.edit_calc.setFocus()
            return
        if key == "√":
            self._calc_insert("√(")
            return
        self._calc_insert(key)

    def _calc_insert(self, text: str):
        """Chèn ký tự vào màn hình Calculator tại vị trí con trỏ."""
        current = self.edit_calc.text()
        pos = self.edit_calc.cursorPosition()
        if self.edit_calc.hasSelectedText():
            start = self.edit_calc.selectionStart()
            current = current[:start] + current[start + len(self.edit_calc.selectedText()):]
            pos = start
        insert_val = text
        closing = 0
        if text.endswith("(") and not current[pos:].startswith(")"):
            insert_val = text + ")"
            closing = 1
        self.edit_calc.setText(current[:pos] + insert_val + current[pos:])
        self.edit_calc.setCursorPosition(pos + len(insert_val) - closing)
        self.edit_calc.setFocus()

    def _normalized_calc_expression(self) -> str:
        """Chuỗi biểu thức sẵn sàng cho bộ giải (√ -> sqrt, π -> pi, · -> *,...)."""
        expr = self.edit_calc.text()
        for pretty, plain in self.CALC_TEXT_MAP:
            expr = expr.replace(pretty, plain)
        return expr.replace("^", "**")

    def _on_calc_equals(self):
        """Tính giá trị biểu thức đang hiện trên màn hình Calculator."""
        expr = self._normalized_calc_expression().strip()
        if not expr:
            self._set_calc_result(None, "")
            return
        value = eval_math_term(expr, {})
        if value is None or not isinstance(value, (int, float)):
            self._set_calc_result(None, tr("dialog.calc_invalid", "Biểu thức không hợp lệ"))
            return
        self._set_calc_result(float(value), "")

    def _set_calc_result(self, value: Optional[float], error: str):
        """Cập nhật nhãn kết quả (số hoặc thông báo lỗi)."""
        self._last_result = value
        if error:
            self.lbl_calc_result.setText(error)
            self.lbl_calc_result.setProperty("calcState", "invalid")
        elif value is None:
            self.lbl_calc_result.setText("= ")
            self.lbl_calc_result.setProperty("calcState", "neutral")
        else:
            self.lbl_calc_result.setText(f"= {format_number(value)}")
            self.lbl_calc_result.setProperty("calcState", "valid")
        self.lbl_calc_result.style().unpolish(self.lbl_calc_result)
        self.lbl_calc_result.style().polish(self.lbl_calc_result)

    def _on_insert_result(self):
        """Chèn KẾT QUẢ đã tính vào ô công thức mục tiêu."""
        if self._last_result is None:
            self._on_calc_equals()
        if self._last_result is None:
            return
        self.insert_text(format_number(self._last_result))

    def _on_insert_expression(self):
        """Chèn BIỂU THỨC đang hiện trên màn hình vào ô công thức mục tiêu."""
        expr = self.edit_calc.text().strip()
        if expr:
            self.insert_text(expr)

    # =====================================================================
    # CHÈN VÀO Ô MỤC TIÊU
    # =====================================================================
    # Ô số / ô công thức mặc định hiển thị "0" (hoặc "0.0"). Khi người dùng
    # bấm chèn một số / biểu thức từ trợ lý nhập liệu, phải XOÁ số 0 mặc định
    # trước, nếu không "0" + "52" thành "052" (lỗi người dùng báo).
    _ZERO_PLACEHOLDERS = frozenset({"0", "0.0", "0,0", "00", "-0", "+0"})
    # Chỉ thay thế khi chuỗi chèn BẮT ĐẦU bằng ký tự của một giá trị (số, tên
    # hàm / biến, tham chiếu <đối tượng>). Các toán tử như "+", ".", ")" vẫn
    # được nối sau số 0 đang có.
    _VALUE_START_CHARS = frozenset(
        "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_<@"
    )

    @classmethod
    def _should_clear_default_zero(cls, current_text: str, insert_text: str) -> bool:
        """True nếu ô đang chỉ chứa số 0 mặc định và chuỗi chèn là một giá trị."""
        if (current_text or "").strip() not in cls._ZERO_PLACEHOLDERS:
            return False
        if not insert_text:
            return False
        return insert_text[0] in cls._VALUE_START_CHARS

    def insert_text(self, text: str):
        """Chèn chuỗi ký tự vào ô văn bản đang active tại vị trí con trỏ.

        Hỗ trợ cả QLineEdit (thông thường) lẫn QPlainTextEdit (ô script
        nhiều dòng - khớp TextAreaSheet.java trong JPAKMA gốc).
        """
        if not self.target_line_edit or not (
                hasattr(self.target_line_edit, "text")
                or hasattr(self.target_line_edit, "toPlainText")
        ):
            self.text_inserted.emit(text)
            return

        le = self.target_line_edit

        # Nhanh riêng cho QPlainTextEdit (khong co cursorPosition/setText)
        if not hasattr(le, "cursorPosition"):
            cursor = le.textCursor()
            cursor.removeSelectedText()
            current_text = le.toPlainText()
            pos = cursor.position()
            closing_offset = 0
            insert_val = text
            if text.endswith("(") and not current_text[pos:].startswith(")"):
                insert_val = text + ")"
                closing_offset = 1
            cursor.insertText(insert_val)
            if closing_offset:
                c2 = le.textCursor()
                c2.setPosition(pos + len(text))
                le.setTextCursor(c2)
            le.setFocus()
            self.text_inserted.emit(text)
            return

        current_text = le.text()
        sel_start = le.selectionStart() if le.hasSelectedText() else le.cursorPosition()
        sel_len = len(le.selectedText()) if le.hasSelectedText() else 0

        # Ô đang chỉ có số 0 mặc định (chưa bôi đen gì) -> chèn giá trị sẽ
        # THAY THẾ toàn bộ nội dung, tránh "0" + "52" = "052".
        if sel_len == 0 and self._should_clear_default_zero(current_text, text):
            sel_start, sel_len = 0, len(current_text)

        prefix = current_text[:sel_start]
        postfix = current_text[sel_start + sel_len:]

        # Nếu chèn hàm mở ngoặc như "sin(", ta tự động đóng ngoặc "sin()" nếu phù hợp
        closing_offset = 0
        insert_val = text
        if text.endswith("(") and not postfix.startswith(")"):
            insert_val = text + ")"
            closing_offset = 1  # Đặt con trỏ vào giữa dấu ngoặc

        new_text = prefix + insert_val + postfix
        new_cursor_pos = len(prefix + insert_val) - closing_offset

        le.setText(new_text)
        le.setCursorPosition(new_cursor_pos)
        le.setFocus()
        self.text_inserted.emit(text)

    # =====================================================================
    # DANH SÁCH HÀM / BIẾN / ĐỐI TƯỢNG
    # =====================================================================
    def _on_func_double_clicked(self, item: QListWidgetItem):
        self._insert_selected_to_calc(item)

    def _on_func_insert_clicked(self):
        self._insert_selected_to_calc(self.list_func.currentItem())

    def _on_input_double_clicked(self, item: QListWidgetItem):
        self._insert_selected_to_calc(item)

    def _on_input_insert_clicked(self):
        self._insert_selected_to_calc(self.list_inputs.currentItem())

    def _insert_selected_to_calc(self, item: Optional[QListWidgetItem]):
        """Đưa hàm/biến đang chọn vào màn hình Calculator (để tính toán)."""
        if item is None:
            return
        val = item.data(Qt.ItemDataRole.UserRole) or item.text()
        self._calc_insert(str(val))

    def _on_object_double_clicked(self, item: QListWidgetItem):
        val = item.data(Qt.ItemDataRole.UserRole) or item.text()
        self.insert_text(val)

    def _on_object_insert_clicked(self):
        item = self.list_objects.currentItem()
        if item:
            val = item.data(Qt.ItemDataRole.UserRole) or item.text()
            self.insert_text(val)
