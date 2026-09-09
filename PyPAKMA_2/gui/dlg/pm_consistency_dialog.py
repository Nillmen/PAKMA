"""
Ánh xạ từ PMConsistencyDialog.java.
Hộp thoại cảnh báo lỗi kiểm tra tính nhất quán của mô hình vật lý (Consistency Test Failed):
- Vòng lặp đại số kín (Circular statements - iCS)
- Không nhất quán thời gian (Time inconsistencies - iTI)
- Lỗi cú pháp công thức (Syntax errors - iSE)
- Lỗi gán giá trị Adopt (Value adoption errors - iTL)
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QLineEdit, QPushButton, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt


class PMConsistencyDialog(QDialog):
    """
    Hộp thoại báo cáo vi phạm tính nhất quán của mô hình (Ánh xạ 1:1 từ PMConsistencyDialog.java).
    Được gọi tự động trước khi biên dịch/mô phỏng nếu phát hiện lỗi phân tích Topo.
    """
    def __init__(self, iCS: int = 0, iTI: int = 0, iSE: int = 0, iTL: int = 0, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Consistency test failed")
        self.setModal(True)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)

        # Cấu trúc giao diện chuẩn Java PMConsistencyDialog
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(16)

        # Panel bên trái: Danh sách các trường lỗi
        errors_frame = QFrame(self)
        errors_frame.setObjectName("errorsFrame")
        grid = QGridLayout(errors_frame)
        grid.setContentsMargins(8, 8, 8, 8)
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(10)

        # 4 trường báo cáo lỗi
        lbl_cs = QLabel("Circular statements:")
        self.txt_cs = QLineEdit(str(iCS))
        self._style_field(self.txt_cs, iCS > 0)
        grid.addWidget(lbl_cs, 0, 0, Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self.txt_cs, 0, 1)

        lbl_ti = QLabel("Time inconsistencies:")
        self.txt_ti = QLineEdit(str(iTI))
        self._style_field(self.txt_ti, iTI > 0)
        grid.addWidget(lbl_ti, 1, 0, Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self.txt_ti, 1, 1)

        lbl_se = QLabel("Syntax errors:")
        self.txt_se = QLineEdit(str(iSE))
        self._style_field(self.txt_se, iSE > 0)
        grid.addWidget(lbl_se, 2, 0, Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self.txt_se, 2, 1)

        lbl_tl = QLabel("Value adoption error:")
        self.txt_tl = QLineEdit(str(iTL))
        self._style_field(self.txt_tl, iTL > 0)
        grid.addWidget(lbl_tl, 3, 0, Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self.txt_tl, 3, 1)

        main_layout.addWidget(errors_frame)

        # Panel bên phải: Các nút chuẩn OK & Help (GridLayout(2, 1) chuẩn Java)
        buttons_layout = QVBoxLayout()
        buttons_layout.setSpacing(8)

        self.btn_ok = QPushButton("OK")
        self.btn_ok.setDefault(True)
        self.btn_ok.setFixedWidth(85)
        self.btn_ok.clicked.connect(self.accept)
        buttons_layout.addWidget(self.btn_ok)

        self.btn_help = QPushButton("Help")
        self.btn_help.setFixedWidth(85)
        self.btn_help.clicked.connect(self._on_help)
        buttons_layout.addWidget(self.btn_help)

        buttons_layout.addStretch()
        main_layout.addLayout(buttons_layout)

        # Căn giữa và khóa kích thước (setResizable = false)
        self.adjustSize()
        self.setFixedSize(self.sizeHint())

    def _style_field(self, edit: QLineEdit, has_error: bool):
        """Định dạng ô hiển thị số lượng lỗi."""
        edit.setReadOnly(True)
        edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        edit.setFixedWidth(60)
        if has_error:
            edit.setStyleSheet("QLineEdit { background-color: #fee2e2; color: #b91c1c; font-weight: bold; border: 1px solid #ef4444; border-radius: 4px; padding: 2px; }")
        else:
            edit.setStyleSheet("QLineEdit { background-color: #f1f5f9; color: #334155; border: 1px solid #cbd5e1; border-radius: 4px; padding: 2px; }")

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
        msg = (
            "<b>Consistency Test Details:</b><br><br>"
            "• <b>Circular statements</b>: Algebraic feedback loops between functions without an accumulator/integrator.<br>"
            "• <b>Time inconsistencies</b>: Inconsistent time indexes across connected differential variables.<br>"
            "• <b>Syntax errors</b>: Formula parse errors in functions or accumulator rates.<br>"
            "• <b>Value adoption error</b>: Mismatched source/target data connections in Adopt widgets."
        )
        QMessageBox.information(self, "Consistency Test Help", msg)
