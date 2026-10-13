"""
InputAssistanceDialog: Hộp thoại Trợ lý nhập liệu / Bàn phím ảo toán học.
Ánh xạ và hiện đại hóa từ InputAssistance.java & InputAssistancePanel.java của JPAKMA.
Cung cấp:
  1. Number Pad: Bàn phím số và toán tử cơ bản.
  2. Functions: Danh sách các hàm số và hằng số toán học.
  3. Inputs: Danh sách các biến đầu vào từ mô hình vật lý tương ứng với ngữ cảnh (Model vs Animation).
  4. Objects (Animation scope only): Danh sách đối tượng trên Scene để chèn <Name>.property.
"""
from typing import List, Optional, Set
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QGroupBox, QPushButton, QListWidget, QListWidgetItem,
    QLabel, QAbstractItemView
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QIcon
from util.i18n import tr
from util.constants import OBJECT_PROPERTIES


class IAButton(QPushButton):
    """Nút bấm bàn phím ảo không chiếm focus của ô văn bản mục tiêu."""
    def __init__(self, text: str, parent: Optional[QWidget] = None):
        super().__init__(text, parent)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setMinimumSize(36, 32)
        font = self.font()
        font.setBold(True)
        self.setFont(font)


class InputAssistanceDialog(QDialog):
    """
    Cửa sổ Trợ lý nhập liệu toán học (Input Assistant Dialog).
    Hỗ trợ chèn số, hàm và biến trực tiếp vào ô QLineEdit / FormulaLineEdit đang active.
    """
    text_inserted = pyqtSignal(str)

    DEFAULT_FUNCTIONS = [
        ("sin", "sin("),
        ("cos", "cos("),
        ("tan", "tan("),
        ("arcsin", "arcsin("),
        ("arccos", "arccos("),
        ("arctan", "arctan("),
        ("exp", "exp("),
        ("ln", "ln("),
        ("sqrt", "sqrt("),
        ("abs", "abs("),
        ("min", "min("),
        ("max", "max("),
        ("e", "E"),
        ("Pi", "PI"),
    ]

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setWindowTitle(tr("dialog.input_assistant_title"))
        self.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.WindowCloseButtonHint)
        self.setModal(False)
        self.target_line_edit: Optional[QWidget] = None
        self.current_variables: List[str] = []

        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # 1. KHỐI BÀN PHÍM SỐ (Number pad)
        box_numpad = QGroupBox(tr("dialog.tab_number_pad"), self)
        grid_num = QGridLayout(box_numpad)
        grid_num.setSpacing(5)
        grid_num.setContentsMargins(8, 12, 8, 8)

        num_keys = [
            ("7", 0, 0), ("8", 0, 1), ("9", 0, 2), ("+", 0, 3),
            ("4", 1, 0), ("5", 1, 1), ("6", 1, 2), ("-", 1, 3),
            ("1", 2, 0), ("2", 2, 1), ("3", 2, 2), ("*", 2, 3),
            ("(", 3, 0), ("0", 3, 1), (".", 3, 2), ("/", 3, 3),
            (")", 4, 0),
        ]

        for text, r, c in num_keys:
            btn = IAButton(text, box_numpad)
            btn.clicked.connect(lambda checked, t=text: self.insert_text(t))
            grid_num.addWidget(btn, r, c)

        main_layout.addWidget(box_numpad)

        # 2. KHỐI HÀM SỐ (Functions)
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

        main_layout.addWidget(box_func)

        # 3. KHỐI BIẾN ĐẦU VÀO (Inputs / Variables)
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

        main_layout.addWidget(self.box_inputs)

        # 4. KHỐI DOI TUONG SCENE (Objects) - chi hien khi Animation scope co doi tuong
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

        main_layout.addWidget(self.box_objects)
        # Mac dinh an, chi hien khi set_scene_objects([..]) duoc goi voi list khong rong
        self.box_objects.setVisible(False)

        self.setFixedSize(600, 260)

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

    def _on_object_double_clicked(self, item: QListWidgetItem):
        val = item.data(Qt.ItemDataRole.UserRole) or item.text()
        self.insert_text(val)

    def _on_object_insert_clicked(self):
        item = self.list_objects.currentItem()
        if item:
            val = item.data(Qt.ItemDataRole.UserRole) or item.text()
            self.insert_text(val)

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

    def _on_func_double_clicked(self, item: QListWidgetItem):
        val = item.data(Qt.ItemDataRole.UserRole) or item.text()
        self.insert_text(val)

    def _on_func_insert_clicked(self):
        item = self.list_func.currentItem()
        if item:
            val = item.data(Qt.ItemDataRole.UserRole) or item.text()
            self.insert_text(val)

    def _on_input_double_clicked(self, item: QListWidgetItem):
        val = item.data(Qt.ItemDataRole.UserRole) or item.text()
        self.insert_text(val)

    def _on_input_insert_clicked(self):
        item = self.list_inputs.currentItem()
        if item:
            val = item.data(Qt.ItemDataRole.UserRole) or item.text()
            self.insert_text(val)
