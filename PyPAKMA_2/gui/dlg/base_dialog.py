"""
Ánh xạ từ AbstractDialog.java và PMAbstractDialog.java.
Lớp cơ sở cho toàn bộ các Hộp thoại Thuộc tính (Properties Dialogs) của PyPAKMA_2.
Cung cấp bố cục Header, Form nhập liệu, danh sách liên kết Dependencies và hàng nút OK/Cancel.
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QDialogButtonBox,
    QGroupBox, QMessageBox, QWidget
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QPixmap

from util.constants import (
    DLG_DEFAULT_WIDTH, DLG_DEFAULT_HEIGHT, DLG_HEADER_ICON_SIZE,
    BTN_OK, BTN_CANCEL, LBL_OBJECT, LBL_TYPE, LBL_NAME, LBL_DESCRIPTION,
    GRP_GENERAL, GRP_PARAMETERS, FILE_DIALOG_QSS
)
from util.resource_manager import load_stylesheet
from gui.widget.widget import Widget


class BasePropertyDialog(QDialog):
    """
    Cửa sổ thuộc tính cơ sở cho mọi Widget trên Canvas.
    Hỗ trợ:
      - Hiển thị Icon, Loại đối tượng và Tên trên thanh tiêu đề Header.
      - Tự động phát hiện và liệt kê các Node nguồn đang cắm dây ConnectionWidget vào.
      - Kiểm tra tính hợp lệ và duy nhất của Tên đối tượng trước khi áp dụng.
      - Cập nhật dữ liệu tức thì lên Canvas khi nhấn OK.
    """

    def __init__(self, widget: Widget, parent=None):
        super().__init__(parent)
        self.widget = widget
        disp_title = getattr(self.widget, "display_name", getattr(self.widget, "name", "Widget"))
        self.setWindowTitle(f"Properties of {disp_title}")
        self.resize(DLG_DEFAULT_WIDTH, DLG_DEFAULT_HEIGHT)
        self.setModal(True)

        # Nạp stylesheet nếu app chưa nạp
        from PyQt6.QtWidgets import QApplication
        app = QApplication.instance()
        if app and not app.styleSheet():
            dlg_css = load_stylesheet(FILE_DIALOG_QSS)
            if dlg_css:
                self.setStyleSheet(dlg_css)

        self.edit_name = None
        self.edit_desc = None

        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(14, 14, 14, 14)
        main_layout.setSpacing(12)

        # ========== 1. HEADER AREA ==========
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        # Icon đại diện
        icon_lbl = QLabel()
        pm = self.widget.pixmap
        if pm and not pm.isNull():
            icon_lbl.setPixmap(pm.scaled(
                DLG_HEADER_ICON_SIZE, DLG_HEADER_ICON_SIZE,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
        icon_lbl.setFixedSize(DLG_HEADER_ICON_SIZE, DLG_HEADER_ICON_SIZE)
        header_layout.addWidget(icon_lbl)

        # Tiêu đề & Loại đối tượng
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        disp_title = getattr(self.widget, "display_name", self.widget.name)
        title_lbl = QLabel(f"{LBL_OBJECT} {disp_title}")
        title_lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        type_lbl = QLabel(f"{LBL_TYPE} {self.widget.__class__.__name__}")
        type_lbl.setObjectName("dialogTypeLabel")
        title_box.addWidget(title_lbl)
        title_box.addWidget(type_lbl)
        header_layout.addLayout(title_box)
        header_layout.addStretch()

        main_layout.addLayout(header_layout)

        # ========== 2. FORM THUỘC TÍNH CƠ BẢN ==========
        general_group = QGroupBox(GRP_GENERAL)
        general_layout = QFormLayout(general_group)
        general_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        general_layout.setContentsMargins(10, 10, 10, 10)
        general_layout.setSpacing(8)

        self.edit_name = QLineEdit(disp_title)
        general_layout.addRow(LBL_NAME, self.edit_name)

        desc_val = getattr(self.widget, "description", "")
        self.edit_desc = QLineEdit(desc_val)
        general_layout.addRow(LBL_DESCRIPTION, self.edit_desc)

        main_layout.addWidget(general_group)

        # ========== 3. FORM THUỘC TÍNH RIÊNG (Custom Fields) ==========
        self.custom_group = QGroupBox(GRP_PARAMETERS)
        self.custom_layout = QFormLayout(self.custom_group)
        self.custom_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        self.custom_layout.setContentsMargins(10, 10, 10, 10)
        self.custom_layout.setSpacing(8)

        # Cho phép các lớp con gắn các trường riêng
        self.init_custom_fields(self.custom_layout)
        main_layout.addWidget(self.custom_group)

        # ========== 4. NÚT ĐIỀU KHIỂN (OK / Cancel) ==========
        btn_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        btn_box.button(QDialogButtonBox.StandardButton.Ok).setText(BTN_OK)
        btn_box.button(QDialogButtonBox.StandardButton.Cancel).setText(BTN_CANCEL)
        btn_box.accepted.connect(self.on_accept)
        btn_box.rejected.connect(self.reject)

        main_layout.addWidget(btn_box)

    def get_input_sources(self):
        """Lấy danh sách các Widget đang nối mũi tên ConnectionWidget vào Widget này."""
        sources = []
        for arrow in getattr(self.widget, "connected_arrows", []):
            if arrow.dest == self.widget and arrow.source:
                sources.append(arrow.source)
        return sources

    def get_input_variables(self) -> list[str]:
        """
        Lấy danh sách tên các biến đầu vào từ các liên kết mũi tên cắm vào Widget này
        (Ánh xạ từ PMInputWidgetModelsVector.java trong JPAKMA).
        Ưu tiên display_name của các Node nguồn, đồng thời hỗ trợ cả name nội bộ để tương thích tối đa.
        """
        vars_list = []
        for src in self.get_input_sources():
            disp = getattr(src, "display_name", None) or getattr(src, "name", "")
            src_cls = src.__class__.__name__
            if disp:
                vars_list.append(disp)
                if "Variation" in src_cls or "Cumulate" in src_cls:
                    vars_list.append(f"d{disp}")
            internal_name = getattr(src, "name", "")
            if internal_name and internal_name != disp:
                vars_list.append(internal_name)
                if "Variation" in src_cls or "Cumulate" in src_cls:
                    vars_list.append(f"d{internal_name}")

        return list(dict.fromkeys(vars_list))

    def init_custom_fields(self, layout: QFormLayout):
        """Hook để các lớp con bổ sung các trường nhập liệu cụ thể."""
        pass

    def apply_custom_fields(self) -> bool:
        """Hook để các lớp con trích xuất và áp dụng dữ liệu. Trả về False nếu dữ liệu lỗi."""
        return True

    def on_accept(self):
        """Xử lý xác thực dữ liệu và áp dụng thay đổi vào Widget."""
        new_name = self.edit_name.text().strip()

        # 1. Kiểm tra tên không được rỗng
        if not new_name:
            QMessageBox.warning(self, "Invalid Name", "Object name cannot be empty.")
            self.edit_name.setFocus()
            return

        # 2. Kiểm tra tên không được trùng với Node khác trong cùng Scene
        curr_disp = getattr(self.widget, "display_name", getattr(self.widget, "name", ""))
        curr_id = getattr(self.widget, "name", "")
        if new_name not in (curr_disp, curr_id) and self.widget.scene():
            existing_names = set()
            for item in self.widget.scene().items():
                if isinstance(item, Widget) and item != self.widget:
                    if hasattr(item, "display_name") and item.display_name:
                        existing_names.add(item.display_name)
                    if hasattr(item, "name") and item.name:
                        existing_names.add(item.name)
            if new_name in existing_names:
                QMessageBox.warning(
                    self, "Duplicate Name",
                    f"An object named '{new_name}' already exists in this model.\nPlease choose a different name."
                )
                self.edit_name.setFocus()
                return

        # 3. Áp dụng thuộc tính riêng từ lớp con
        if not self.apply_custom_fields():
            return

        # 4. Lưu tên và mô tả chung
        if hasattr(self.widget, "set_display_name"):
            self.widget.set_display_name(new_name)
        else:
            self.widget.name = new_name
            if hasattr(self.widget, "model") and self.widget.model:
                self.widget.model.name = new_name
                self.widget.model.put("__NAME__", new_name)
        self.widget.description = self.edit_desc.text().strip()

        # 5. Cập nhật giao diện Widget trên Canvas
        self.widget.prepareGeometryChange()
        self.widget.update()
        if self.widget.scene():
            self.widget.scene().update()

        self.accept()
