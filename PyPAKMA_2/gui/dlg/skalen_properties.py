"""
Ánh xạ từ SkalenProperties.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Hộp thoại cấu hình chi tiết cho một Thang đo tọa độ (GraphScale): Giới hạn min/max, vạch chia, màu sắc, lưới.
Tuân thủ 100% việc quản lý hằng số trong constants.py và định kiểu trong dialog.qss.
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QGroupBox,
    QLabel, QLineEdit, QCheckBox, QPushButton, QApplication,
    QDialogButtonBox, QWidget
)
from PyQt6.QtCore import Qt

from gui.widget.graphwidget.graph_scale import GraphScale
from gui.dlg.color_button import ColorButton
from gui.input.number_line_edit import (
    NumberLineEdit, run_save_guard, check_min_lt_max, check_positive,
)
from gui.input.name_line_edit import NameLineEdit
from util.constants import (
    TITLE_SCALE_PROPERTIES, LBL_NAME_SCALE,
    GRP_X_AXIS, GRP_Y_AXIS, GRP_OPTIONS_COLORS,
    LBL_X_MIN, LBL_X_MAX, LBL_X_STEP, LBL_LABEL_X,
    LBL_Y_MIN, LBL_Y_MAX, LBL_Y_STEP, LBL_LABEL_Y,
    LBL_SHOW_GRID, LBL_GENTLE_GRID, LBL_AUTOSCALING,
    LBL_AXES_COLOR, LBL_GRID_COLOR, LBL_TEXT_COLOR,
    DLG_CHOOSE_AXES_COLOR, DLG_CHOOSE_GRID_COLOR, DLG_CHOOSE_TEXT_COLOR,
    BTN_OK, BTN_CANCEL, FILE_DIALOG_QSS, DLG_DEFAULT_HEIGHT
)
from util.resource_manager import load_stylesheet
from gui.dlg.dialog_scroll_fit import (
    DialogWidthAutoFitMixin, make_vscroll_container)
from util.i18n import tr


class SkalenProperties(DialogWidthAutoFitMixin, QDialog):
    """
    Hộp thoại cấu hình thuộc tính Thang đo (GraphScale).
    """

    def __init__(self, scale: GraphScale, parent=None):
        super().__init__(parent)
        self.scale = scale
        self.setWindowTitle(tr('dialog.title_scale_properties', TITLE_SCALE_PROPERTIES))
        self.setMinimumWidth(380)
        self.setModal(True)

        app = QApplication.instance()
        if app and not app.styleSheet():
            dlg_css = load_stylesheet(FILE_DIALOG_QSS)
            if dlg_css:
                self.setStyleSheet(dlg_css)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        # Vung noi dung cuoc duoc (giu hang nut OK/Cancel co dinh duoi): khi
        # nhieu group box vuot chieu cao man hinh thi chi vung nay cuoc doc.
        body = QWidget()
        body.setObjectName("pmFormContainer")
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(10)

        # 1. Tên thang đo
        form_top = QFormLayout()
        self.txt_name = NameLineEdit(
            self, self.scale.name,
            kind="label",
            allow_empty=True,   # giong behavior cu: rong → giu ten cu
            current_value=self.scale.name,
        )
        form_top.addRow(tr('dialog.lbl_name_scale', LBL_NAME_SCALE) + ":", self.txt_name)
        body_layout.addLayout(form_top)

        # 2. Nhóm giới hạn Trục X
        grp_x = QGroupBox(tr('dialog.grp_x_axis', GRP_X_AXIS), self)
        layout_x = QFormLayout(grp_x)
        self.txt_x_min = NumberLineEdit(self, str(self.scale.x_min), kind="float")
        self.txt_x_max = NumberLineEdit(self, str(self.scale.x_max), kind="float")
        self.txt_x_step = NumberLineEdit(self, str(self.scale.x_step), kind="float")
        self.txt_label_x = QLineEdit(self.scale.label_x, self)

        layout_x.addRow(tr('dialog.lbl_x_min', LBL_X_MIN) + ":", self.txt_x_min)
        layout_x.addRow(tr('dialog.lbl_x_max', LBL_X_MAX) + ":", self.txt_x_max)
        layout_x.addRow(tr('dialog.lbl_x_step', LBL_X_STEP) + ":", self.txt_x_step)
        layout_x.addRow(tr('dialog.lbl_label_x', LBL_LABEL_X), self.txt_label_x)
        body_layout.addWidget(grp_x)

        # 3. Nhóm giới hạn Trục Y
        grp_y = QGroupBox(tr('dialog.grp_y_axis', GRP_Y_AXIS), self)
        layout_y = QFormLayout(grp_y)
        self.txt_y_min = NumberLineEdit(self, str(self.scale.y_min), kind="float")
        self.txt_y_max = NumberLineEdit(self, str(self.scale.y_max), kind="float")
        self.txt_y_step = NumberLineEdit(self, str(self.scale.y_step), kind="float")
        self.txt_label_y = QLineEdit(self.scale.label_y, self)

        layout_y.addRow(tr('dialog.lbl_y_min', LBL_Y_MIN) + ":", self.txt_y_min)
        layout_y.addRow(tr('dialog.lbl_y_max', LBL_Y_MAX) + ":", self.txt_y_max)
        layout_y.addRow(tr('dialog.lbl_y_step', LBL_Y_STEP) + ":", self.txt_y_step)
        layout_y.addRow(tr('dialog.lbl_label_y', LBL_LABEL_Y), self.txt_label_y)
        body_layout.addWidget(grp_y)

        # 4. Tùy chọn hiển thị & Màu sắc
        grp_opt = QGroupBox(tr('dialog.grp_options_colors', GRP_OPTIONS_COLORS), self)
        layout_opt = QVBoxLayout(grp_opt)

        self.chk_grid = QCheckBox(tr('dialog.lbl_show_grid', LBL_SHOW_GRID), self)
        self.chk_grid.setChecked(self.scale.show_grid)
        self.chk_gentle = QCheckBox(tr('dialog.lbl_gentle_grid', LBL_GENTLE_GRID), self)
        self.chk_gentle.setChecked(self.scale.gentle_grid)
        self.chk_auto = QCheckBox(tr('dialog.lbl_autoscaling', LBL_AUTOSCALING), self)
        self.chk_auto.setChecked(self.scale.auto_scale)

        layout_opt.addWidget(self.chk_grid)
        layout_opt.addWidget(self.chk_gentle)
        layout_opt.addWidget(self.chk_auto)

        colors_row = QHBoxLayout()
        self.btn_col_axes = ColorButton(self.scale.axes_color, tr('dialog.lbl_axes_color', LBL_AXES_COLOR), tr('dialog.dlg_choose_axes_color', DLG_CHOOSE_AXES_COLOR), self)
        self.btn_col_grid = ColorButton(self.scale.grid_color, tr('dialog.lbl_grid_color', LBL_GRID_COLOR), tr('dialog.dlg_choose_grid_color', DLG_CHOOSE_GRID_COLOR), self)
        self.btn_col_text = ColorButton(self.scale.text_color, tr('dialog.lbl_text_color', LBL_TEXT_COLOR), tr('dialog.dlg_choose_text_color', DLG_CHOOSE_TEXT_COLOR), self)

        colors_row.addWidget(self.btn_col_axes)
        colors_row.addWidget(self.btn_col_grid)
        colors_row.addWidget(self.btn_col_text)
        layout_opt.addLayout(colors_row)
        body_layout.addWidget(grp_opt)

        body_layout.addStretch()

        # Gắn vung noi dung cuoc vao layout chinh (chiem phan lan)
        layout.addWidget(make_vscroll_container(body, self), 1)

        # 5. Hàng nút Ok / Cancel (QDialogButtonBox -> Escape/Enter + nut dich)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel, self)
        self.btn_ok = buttons.button(QDialogButtonBox.StandardButton.Ok)
        self.btn_ok.setText(tr('dialog.btn_ok', BTN_OK))
        self.btn_ok.setDefault(True)
        self.btn_cancel = buttons.button(QDialogButtonBox.StandardButton.Cancel)
        self.btn_cancel.setText(tr('dialog.btn_cancel', BTN_CANCEL))
        buttons.accepted.connect(self._on_ok)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        # Tu nong chieu ngang dialog vua khop noi dung (parity AbstractDialog).
        self._register_autofit_containers([body], min_width=380)
        # Tu nong chieu CAO nua: QScrollArea khong lan chieu cao noi dung, neu
        # khong dialog se xep con vai dong (loi hop thoai "Properties of scale").
        self._enable_content_height_fit(min_height=DLG_DEFAULT_HEIGHT, extra=48)

    def showEvent(self, event):
        """Lan dau hien thi: gan nhan status duoi moi o validate (idempotent)."""
        super().showEvent(event)
        from gui.input.status_feedback import install_validation_feedback
        install_validation_feedback(self)

    def _on_ok(self):
        """Lưu các giá trị vào scale."""
        from PyQt6.QtWidgets import QMessageBox
        # Save Guard duck-type + cross-field (min < max, step > 0) cho 2 trục.
        if not run_save_guard(self):
            return
        problems = []
        first_wid = None
        for _a, _b, _axis in ((self.txt_x_min, self.txt_x_max, "X"),
                              (self.txt_y_min, self.txt_y_max, "Y")):
            ok, msg = check_min_lt_max(_a, _b)
            if not ok:
                problems.append(f"[{_axis}] {msg}")
                first_wid = first_wid or _a
        for _s, _axis in ((self.txt_x_step, "X"), (self.txt_y_step, "Y")):
            ok, msg = check_positive(_s)
            if not ok:
                problems.append(f"[{_axis}] {msg}")
                first_wid = first_wid or _s
        if problems:
            QMessageBox.warning(
                self, tr("dialog.save_guard_title"),
                "\n".join(problems)
            )
            if first_wid:
                first_wid.setFocus()
            return

        self.scale.name = self.txt_name.text().strip() or self.scale.name
        try:
            self.scale.x_min = float(self.txt_x_min.text().replace(",", "."))
            self.scale.x_max = float(self.txt_x_max.text().replace(",", "."))
            self.scale.x_step = abs(float(self.txt_x_step.text().replace(",", ".")))
            self.scale.y_min = float(self.txt_y_min.text().replace(",", "."))
            self.scale.y_max = float(self.txt_y_max.text().replace(",", "."))
            self.scale.y_step = abs(float(self.txt_y_step.text().replace(",", ".")))
        except ValueError:
            pass

        if self.scale.x_min >= self.scale.x_max:
            self.scale.x_max = self.scale.x_min + 1.0
        if self.scale.y_min >= self.scale.y_max:
            self.scale.y_max = self.scale.y_min + 1.0

        self.scale.label_x = self.txt_label_x.text().strip()
        self.scale.label_y = self.txt_label_y.text().strip()
        self.scale.show_grid = self.chk_grid.isChecked()
        self.scale.gentle_grid = self.chk_gentle.isChecked()
        self.scale.auto_scale = self.chk_auto.isChecked()

        self.scale.axes_color = self.btn_col_axes.get_color()
        self.scale.grid_color = self.btn_col_grid.get_color()
        self.scale.text_color = self.btn_col_text.get_color()

        self.accept()
