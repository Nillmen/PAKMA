"""
Thanh Tìm kiếm / Thay thế (FindReplaceBar) cho trình so script PASCL.

Ly do co: ban JPAKMA (ScriptView.java) KHONG có search/replace - người dùng
phải tự tìm bằng mắt. Đây là tính năng NÂNG THÊM ngoài phạm vi parity, được
đưa vào vì trình so script là nơi mã hàng trăm dòng, thiếu Ctrl+F là bất tiện
lớn nhất khi làm việc với script.

Nam ở tầng gui/input (cùng chỗ với line_numbered_edit.py): nó là widget hỗ
trợ soạn thao tác dụng mọi trình so, không biết gì về PASCL hay ScriptView -
ScriptView chỉ nối signal/slot. Chia trách nhiệm sạch:
  - FindReplaceBar: KE GIAO DIEN (nút, ô nhập, phím tắt trong thanh).
  - ScriptView: DU LICH van ban (find/replace) tren pane dang
    focus - vì chỉ ScriptView biết pane nào đang hoạt động.
"""
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QLineEdit, QCheckBox, QPushButton, QLabel
)

from util.i18n import tr


class FindReplaceBar(QWidget):
    """Một dòng ngang chứa find/replace; ẩn cho tới khi Ctrl+F.

    Cac nut khong tu lam gi ca - phat signal ve ScriptView (xem ly do phan
    tach o dau file). Signal mang theo buoc (bool) de ScriptView khong can
    doc lai checkbox cua thanh.
    """

    find_next = pyqtSignal(bool)      # True = tiến, False = lùi
    replace_one = pyqtSignal(bool)    # bool: xóa highlight tìm được hay không
    replace_all = pyqtSignal()
    close_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("FindReplaceBar")
        # Bar thuộc ScriptView: khi ẩn (setVisible False) thì không chiếm chỗ
        # dọc; chỉ hiện khi ScriptView chủ động gọi show_bar().
        self.setVisible(False)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(8, 2, 8, 2)
        lay.setSpacing(6)

        # --- Tìm kiếm ---
        self.label_find = QLabel(tr("ui.find_label", "Find:"))
        lay.addWidget(self.label_find)
        self.edit_find = QLineEdit()
        self.edit_find.setObjectName("FindEdit")
        self.edit_find.setClearButtonEnabled(True)
        self.edit_find.setPlaceholderText(tr("ui.find_ph", "text to find"))
        # Enter trong ô find = bước tới kết quả tiếp theo (quen thuoc cua
        # tat ca editor, khong can nut bam).
        self.edit_find.returnPressed.connect(
            lambda: self.find_next.emit(True))
        lay.addWidget(self.edit_find, 1)

        self.check_case = QCheckBox(tr("ui.find_case", "Aa"))
        self.check_case.setToolTip(tr("ui.find_case_tip",
                                      "Match case / phân biệt hoa-thường"))
        lay.addWidget(self.check_case)

        self.check_word = QCheckBox(tr("ui.find_word", "Word"))
        self.check_word.setToolTip(tr("ui.find_word_tip",
                                      "Whole words only / chỉ từ nguyên vẹn"))
        lay.addWidget(self.check_word)

        # --- Điều hướng kết quả ---
        self.btn_prev = QPushButton(tr("ui.find_prev", "◀"))
        self.btn_prev.setObjectName("FindPrevButton")
        self.btn_prev.setToolTip(tr("ui.find_prev_tip", "Previous match [Shift+F3]"))
        self.btn_prev.clicked.connect(lambda: self.find_next.emit(False))
        lay.addWidget(self.btn_prev)

        self.btn_next = QPushButton(tr("ui.find_next", "▶"))
        self.btn_next.setObjectName("FindNextButton")
        self.btn_next.setToolTip(tr("ui.find_next_tip", "Next match [F3]"))
        self.btn_next.clicked.connect(lambda: self.find_next.emit(True))
        lay.addWidget(self.btn_next)

        # --- Thay thế ---
        self.label_replace = QLabel(tr("ui.replace_label", "Replace:"))
        lay.addWidget(self.label_replace)
        self.edit_replace = QLineEdit()
        self.edit_replace.setObjectName("ReplaceEdit")
        self.edit_replace.setPlaceholderText(tr("ui.replace_ph", "replacement"))
        # Enter ở ô replace = thay kết quả đang chọn rồi bước tiếp - nhanh hơn
        # click nut khi thay hang chuc lieu dong.
        self.edit_replace.returnPressed.connect(
            lambda: self.replace_one.emit(True))
        lay.addWidget(self.edit_replace, 1)

        self.btn_replace = QPushButton(tr("ui.btn_replace", "Replace"))
        self.btn_replace.setObjectName("ReplaceButton")
        self.btn_replace.setToolTip(tr("ui.btn_replace_tip",
                                       "Replace current match, find next"))
        self.btn_replace.clicked.connect(lambda: self.replace_one.emit(True))
        lay.addWidget(self.btn_replace)

        self.btn_replace_all = QPushButton(tr("ui.btn_replace_all", "Replace All"))
        self.btn_replace_all.setObjectName("ReplaceAllButton")
        self.btn_replace_all.setToolTip(tr("ui.btn_replace_all_tip",
                                           "Replace every match in this editor"))
        self.btn_replace_all.clicked.connect(self.replace_all)
        lay.addWidget(self.btn_replace_all)

        # --- Dong bar ---
        self.btn_close = QPushButton(tr("ui.btn_close_bar", "✕"))
        self.btn_close.setObjectName("FindCloseButton")
        self.btn_close.setToolTip(tr("ui.btn_close_tip", "Close [Esc]"))
        self.btn_close.clicked.connect(self.close_requested)
        lay.addWidget(self.btn_close)

        # Esc trong thanh (edit_find/edit_replace) = dong bar - khong can
        # ScriptView chuyen tam nhin; QShortcut context WidgetWithChildren
        # để nó chỉ tác động khi focus nằm trong thanh.
        sc = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        sc.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        sc.activated.connect(self.close_requested)

    def set_replace_enabled(self, enabled: bool) -> None:
        """Khóa / mở cụm Thay thế khi trình soạn Script đang ở chế độ chỉ đọc."""
        flag = bool(enabled)
        self.label_replace.setEnabled(flag)
        self.edit_replace.setEnabled(flag)
        self.btn_replace.setEnabled(flag)
        self.btn_replace_all.setEnabled(flag)

    # ------------------------------------------------------------- i18n hot-switch

    def retranslate_ui(self):
        """ScriptView gọi lại khi ngôn ngữ đổi (thanh này là con của
        ScriptView nên I18nManager không tự thấy - phải nối tay)."""
        self.label_find.setText(tr("ui.find_label", "Find:"))
        self.check_case.setText(tr("ui.find_case", "Aa"))
        self.check_case.setToolTip(tr("ui.find_case_tip",
                                      "Match case / phân biệt hoa-thường"))
        self.check_word.setText(tr("ui.find_word", "Word"))
        self.check_word.setToolTip(tr("ui.find_word_tip",
                                      "Whole words only / chỉ từ nguyên vẹn"))
        self.btn_prev.setText(tr("ui.find_prev", "◀"))
        self.btn_prev.setToolTip(tr("ui.find_prev_tip", "Previous match [Shift+F3]"))
        self.btn_next.setText(tr("ui.find_next", "▶"))
        self.btn_next.setToolTip(tr("ui.find_next_tip", "Next match [F3]"))
        self.label_replace.setText(tr("ui.replace_label", "Replace:"))
        self.btn_replace.setText(tr("ui.btn_replace", "Replace"))
        self.btn_replace.setToolTip(tr("ui.btn_replace_tip",
                                       "Replace current match, find next"))
        self.btn_replace_all.setText(tr("ui.btn_replace_all", "Replace All"))
        self.btn_replace_all.setToolTip(tr("ui.btn_replace_all_tip",
                                           "Replace every match in this editor"))
        self.btn_close.setText(tr("ui.btn_close_bar", "✕"))
        self.btn_close.setToolTip(tr("ui.btn_close_tip", "Close [Esc]"))
        self.edit_find.setPlaceholderText(tr("ui.find_ph", "text to find"))
        self.edit_replace.setPlaceholderText(tr("ui.replace_ph", "replacement"))
