"""
Ánh xạ từ PMConsistencyDialog.java.
Hộp thoại cảnh báo lỗi kiểm tra tính nhất quán của mô hình vật lý (Consistency Test Failed):
- Vòng lặp đại số kín (Circular statements - iCS)
- Không nhất quán thời gian (Time inconsistencies - iTI)
- Lỗi cú pháp công thức (Syntax errors - iSE)
- Lỗi gán giá trị Adopt (Value adoption errors - iTL)
Toàn bộ kiểu dáng giao diện được quản lý qua resources/style/dialog.qss.
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QLineEdit, QPushButton, QFrame, QMessageBox, QApplication
)
from PyQt6.QtCore import Qt

from util.constants import (
    TITLE_CONSISTENCY_FAILED, TITLE_CONSISTENCY_HELP,
    LBL_CONSISTENCY_CIRCULAR, LBL_CONSISTENCY_TIME,
    LBL_CONSISTENCY_SYNTAX, LBL_CONSISTENCY_ADOPT,
    BTN_OK, BTN_HELP, MSG_CONSISTENCY_HELP, FILE_DIALOG_QSS
)
from util.resource_manager import load_stylesheet
from util.i18n import tr


class PMConsistencyDialog(QDialog):
    """
    Hộp thoại báo cáo vi phạm tính nhất quán của mô hình (Ánh xạ 1:1 từ PMConsistencyDialog.java).
    Được gọi tự động trước khi biên dịch/mô phỏng nếu phát hiện lỗi phân tích Topo.
    """
    def __init__(self, iCS: int = 0, iTI: int = 0, iSE: int = 0, iTL: int = 0, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr('dialog.title_consistency_failed', TITLE_CONSISTENCY_FAILED))
        self.setModal(True)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)

        # Nạp stylesheet chuyên biệt từ file QSS bên ngoài nếu ứng dụng chưa nạp
        app = QApplication.instance()
        if app and not app.styleSheet():
            dlg_css = load_stylesheet(FILE_DIALOG_QSS)
            if dlg_css:
                self.setStyleSheet(dlg_css)

        # Cấu trúc giao diện chuẩn Java PMConsistencyDialog
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(16)

        # Panel bên trái: Danh sách các trường lỗi
        errors_frame = QFrame(self)
        errors_frame.setObjectName("errorsFrame")
        grid = QGridLayout(errors_frame)
        grid.setContentsMargins(10, 10, 10, 10)
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(10)

        # 4 trường báo cáo lỗi (sử dụng hằng số chuẩn)
        lbl_cs = QLabel(tr('dialog.lbl_consistency_circular', LBL_CONSISTENCY_CIRCULAR))
        self.txt_cs = QLineEdit(str(iCS))
        self._style_field(self.txt_cs, iCS > 0)
        grid.addWidget(lbl_cs, 0, 0, Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self.txt_cs, 0, 1)

        lbl_ti = QLabel(tr('dialog.lbl_consistency_time', LBL_CONSISTENCY_TIME))
        self.txt_ti = QLineEdit(str(iTI))
        self._style_field(self.txt_ti, iTI > 0)
        grid.addWidget(lbl_ti, 1, 0, Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self.txt_ti, 1, 1)

        lbl_se = QLabel(tr('dialog.lbl_consistency_syntax', LBL_CONSISTENCY_SYNTAX))
        self.txt_se = QLineEdit(str(iSE))
        self._style_field(self.txt_se, iSE > 0)
        grid.addWidget(lbl_se, 2, 0, Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self.txt_se, 2, 1)

        lbl_tl = QLabel(tr('dialog.lbl_consistency_adopt', LBL_CONSISTENCY_ADOPT))
        self.txt_tl = QLineEdit(str(iTL))
        self._style_field(self.txt_tl, iTL > 0)
        grid.addWidget(lbl_tl, 3, 0, Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self.txt_tl, 3, 1)

        main_layout.addWidget(errors_frame)

        # Panel bên phải: Các nút chuẩn OK & Help (GridLayout(2, 1) chuẩn Java)
        buttons_layout = QVBoxLayout()
        buttons_layout.setSpacing(8)

        self.btn_ok = QPushButton(tr('dialog.btn_ok', BTN_OK))
        self.btn_ok.setObjectName("btnOk")
        self.btn_ok.setDefault(True)
        self.btn_ok.setFixedWidth(85)
        self.btn_ok.clicked.connect(self.accept)
        buttons_layout.addWidget(self.btn_ok)

        self.btn_help = QPushButton(tr('ui.help', BTN_HELP))
        self.btn_help.setObjectName("btnHelp")
        self.btn_help.setFixedWidth(85)
        self.btn_help.clicked.connect(self._on_help)
        buttons_layout.addWidget(self.btn_help)

        buttons_layout.addStretch()
        main_layout.addLayout(buttons_layout)

        # Căn giữa và khóa kích thước (setResizable = false)
        self.adjustSize()
        self.setFixedSize(self.sizeHint())

    def _style_field(self, edit: QLineEdit, has_error: bool):
        """
        Thiết lập định dạng ô hiển thị số lượng lỗi qua QSS ObjectName.
        Tuyệt đối không dùng inline CSS để thuận tiện cho việc tùy biến giao diện.
        """
        edit.setReadOnly(True)
        edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        edit.setFixedWidth(60)
        edit.setObjectName("errorFieldActive" if has_error else "errorFieldInactive")
        if edit.style():
            edit.style().unpolish(edit)
            edit.style().polish(edit)

    def initialize_fields(self, iCS: int, iTI: int, iSE: int, iTL: int):
        """Khởi tạo hoặc cập nhật lại giá trị các trường lỗi."""
        self.txt_cs.setText(str(iCS))
        self._style_field(self.txt_cs, iCS > 0)
        self.txt_ti.setText(str(iTI))
        self._style_field(self.txt_ti, iTI > 0)
        self.txt_se.setText(str(iSE))
        self._style_field(self.txt_se, iSE > 0)
        self.txt_tl.setText(str(iTL))
        self._style_field(self.txt_tl, iTL > 0)

    def _on_help(self):
        """Hiển thị trợ giúp về các lỗi tính nhất quán mô hình."""
        QMessageBox.information(self, tr('dialog.consistency_help_title', TITLE_CONSISTENCY_HELP), tr('dialog.consistency_help_body', MSG_CONSISTENCY_HELP))
