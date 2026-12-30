"""
Ánh xạ từ SkalenProperties.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Hộp thoại cấu hình chi tiết cho một Thang đo tọa độ (GraphScale): Giới hạn min/max, vạch chia, màu sắc, lưới.
Tuân thủ 100% việc quản lý hằng số trong constants.py và định kiểu trong dialog.qss.
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QGridLayout, QGroupBox,
    QLabel, QLineEdit, QCheckBox, QComboBox, QPushButton, QApplication,
    QDialogButtonBox, QWidget
)
import re
from PyQt6.QtCore import Qt

from gui.widget.graphwidget.graph_scale import GraphScale
from gui.dlg.color_button import ColorButton
from gui.input.number_line_edit import (
    NumberLineEdit, run_save_guard, check_min_lt_max, check_step_allow_zero,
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
    POS_X_AXIS_TOP, POS_X_AXIS_BOTTOM, POS_X_AXIS_ORIGIN,
    POS_Y_AXIS_LEFT, POS_Y_AXIS_RIGHT, POS_Y_AXIS_ORIGIN,
    SCHRIFT_X_TOP, SCHRIFT_X_BOTTOM, SCHRIFT_Y_LEFT, SCHRIFT_Y_RIGHT,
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
        from gui.util.window_chrome import configure_dialog_window, WINDOW_MODE_COMPACT
        configure_dialog_window(self, mode=WINDOW_MODE_COMPACT, modal=True)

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

        # 2 & 3. X-Axis va Y-Axis dat song song hai cot de hop thoai gon, hien du Options & Colors khong bi khuat
        axes_row = QHBoxLayout()
        axes_row.setSpacing(10)

        grp_x = QGroupBox(tr('dialog.grp_x_axis', GRP_X_AXIS), self)
        layout_x = QFormLayout(grp_x)
        self.txt_x_min = NumberLineEdit(self, str(self.scale.x_min), kind="float")
        self.txt_x_max = NumberLineEdit(self, str(self.scale.x_max), kind="float")
        self.txt_x_step = NumberLineEdit(self, str(self.scale.x_step), kind="float")
        self.txt_x_step.setPlaceholderText(tr('dialog.grid_auto_hint', "0 = auto"))
        self.txt_label_x = QLineEdit(self.scale.label_x, self)

        layout_x.addRow(tr('dialog.lbl_x_min', LBL_X_MIN) + ":", self.txt_x_min)
        layout_x.addRow(tr('dialog.lbl_x_max', LBL_X_MAX) + ":", self.txt_x_max)
        layout_x.addRow(tr('dialog.lbl_x_step', LBL_X_STEP) + ":", self.txt_x_step)

        # Vị trí trục X + chỗ đặt số (GraphScale: posxachse / schriftxachse)
        self.cmb_pos_x = QComboBox(self)
        self.cmb_pos_x.addItem(tr('dialog.pos_top', "Top"), POS_X_AXIS_TOP)
        self.cmb_pos_x.addItem(tr('dialog.pos_bottom', "Bottom"), POS_X_AXIS_BOTTOM)
        self.cmb_pos_x.addItem(tr('dialog.pos_origin', "Origin"), POS_X_AXIS_ORIGIN)
        self.cmb_pos_x.setCurrentIndex(max(0, self.cmb_pos_x.findData(self.scale.pos_x_axis)))

        self.cmb_schrift_x = QComboBox(self)
        self.cmb_schrift_x.addItem(tr('dialog.pos_top', "Top"), SCHRIFT_X_TOP)
        self.cmb_schrift_x.addItem(tr('dialog.pos_bottom', "Bottom"), SCHRIFT_X_BOTTOM)
        self.cmb_schrift_x.setCurrentIndex(max(0, self.cmb_schrift_x.findData(self.scale.schrift_x)))

        layout_x.addRow(tr('dialog.lbl_pos_x_axis', "x-axis position") + ":", self.cmb_pos_x)
        layout_x.addRow(tr('dialog.lbl_schrift_x', "x-axis labeling") + ":", self.cmb_schrift_x)
        layout_x.addRow(tr('dialog.lbl_label_x', LBL_LABEL_X), self.txt_label_x)
        axes_row.addWidget(grp_x, 1)

        grp_y = QGroupBox(tr('dialog.grp_y_axis', GRP_Y_AXIS), self)
        layout_y = QFormLayout(grp_y)
        self.txt_y_min = NumberLineEdit(self, str(self.scale.y_min), kind="float")
        self.txt_y_max = NumberLineEdit(self, str(self.scale.y_max), kind="float")
        self.txt_y_step = NumberLineEdit(self, str(self.scale.y_step), kind="float")
        self.txt_y_step.setPlaceholderText(tr('dialog.grid_auto_hint', "0 = auto"))
        self.txt_label_y = QLineEdit(self.scale.label_y, self)

        layout_y.addRow(tr('dialog.lbl_y_min', LBL_Y_MIN) + ":", self.txt_y_min)
        layout_y.addRow(tr('dialog.lbl_y_max', LBL_Y_MAX) + ":", self.txt_y_max)
        layout_y.addRow(tr('dialog.lbl_y_step', LBL_Y_STEP) + ":", self.txt_y_step)

        # Vị trí trục Y + chỗ đặt số (GraphScale: posyachse / schriftyachse)
        self.cmb_pos_y = QComboBox(self)
        self.cmb_pos_y.addItem(tr('dialog.pos_left', "Left"), POS_Y_AXIS_LEFT)
        self.cmb_pos_y.addItem(tr('dialog.pos_right', "Right"), POS_Y_AXIS_RIGHT)
        self.cmb_pos_y.addItem(tr('dialog.pos_origin', "Origin"), POS_Y_AXIS_ORIGIN)
        self.cmb_pos_y.setCurrentIndex(max(0, self.cmb_pos_y.findData(self.scale.pos_y_axis)))

        self.cmb_schrift_y = QComboBox(self)
        self.cmb_schrift_y.addItem(tr('dialog.pos_left', "Left"), SCHRIFT_Y_LEFT)
        self.cmb_schrift_y.addItem(tr('dialog.pos_right', "Right"), SCHRIFT_Y_RIGHT)
        self.cmb_schrift_y.setCurrentIndex(max(0, self.cmb_schrift_y.findData(self.scale.schrift_y)))

        layout_y.addRow(tr('dialog.lbl_pos_y_axis', "y-axis position") + ":", self.cmb_pos_y)
        layout_y.addRow(tr('dialog.lbl_schrift_y', "y-axis labeling") + ":", self.cmb_schrift_y)
        layout_y.addRow(tr('dialog.lbl_label_y', LBL_LABEL_Y), self.txt_label_y)
        axes_row.addWidget(grp_y, 1)
        body_layout.addLayout(axes_row)

        # 4. Tùy chọn hiển thị & Màu sắc (escape '&' -> '&&' de Qt khong hieu nham phim tat thanh 'Options _Colors')
        opt_title = re.sub(r"(?<!&)&(?!&)", "&&", tr('dialog.grp_options_colors', GRP_OPTIONS_COLORS))
        grp_opt = QGroupBox(opt_title, self)
        layout_opt = QVBoxLayout(grp_opt)

        self.chk_grid = QCheckBox(tr('dialog.lbl_show_grid', LBL_SHOW_GRID), self)
        self.chk_grid.setChecked(self.scale.show_grid)
        self.chk_gentle = QCheckBox(tr('dialog.lbl_gentle_grid', LBL_GENTLE_GRID), self)
        self.chk_gentle.setChecked(self.scale.gentle_grid)
        self.chk_auto = QCheckBox(tr('dialog.lbl_autoscaling', LBL_AUTOSCALING), self)
        self.chk_auto.setChecked(self.scale.auto_scale)
        self.chk_auto.setToolTip(tr(
            'dialog.tip_autoscaling',
            "Automatically adjusts axis bounds to the plotted data during simulation (restores configured min/max on Reset).",
        ))
        self.chk_margins = QCheckBox(tr('dialog.lbl_show_margins', "Show marginal values"), self)
        self.chk_margins.setChecked(self.scale.show_margins)
        self.chk_sci = QCheckBox(tr('dialog.lbl_sci_not', "Scientific notation"), self)
        self.chk_sci.setChecked(self.scale.sci_not)

        chk_grid_lay = QGridLayout()
        chk_grid_lay.setContentsMargins(0, 0, 0, 0)
        chk_grid_lay.setHorizontalSpacing(14)
        chk_grid_lay.setVerticalSpacing(4)
        chk_grid_lay.addWidget(self.chk_grid, 0, 0)
        chk_grid_lay.addWidget(self.chk_gentle, 0, 1)
        chk_grid_lay.addWidget(self.chk_auto, 1, 0)
        chk_grid_lay.addWidget(self.chk_margins, 1, 1)
        chk_grid_lay.addWidget(self.chk_sci, 2, 0)
        layout_opt.addLayout(chk_grid_lay)

        # Bề rộng/bề cao một ô lưới (Grid width/height, đơn vị giá trị;
        # 0 = lưới chia đều theo bước số)
        self.txt_grid_width = NumberLineEdit(self, str(self.scale.grid_x), kind="float", min_value=0.0)
        self.txt_grid_width.setPlaceholderText(tr('dialog.grid_auto_hint', "0 = auto"))
        self.txt_grid_height = NumberLineEdit(self, str(self.scale.grid_y), kind="float", min_value=0.0)
        self.txt_grid_height.setPlaceholderText(tr('dialog.grid_auto_hint', "0 = auto"))
        grid_row = QHBoxLayout()
        grid_row.addWidget(QLabel(tr('dialog.lbl_grid_width', "Grid width") + ":", self))
        grid_row.addWidget(self.txt_grid_width)
        grid_row.addWidget(QLabel(tr('dialog.lbl_grid_height', "Grid height") + ":", self))
        grid_row.addWidget(self.txt_grid_height)
        layout_opt.addLayout(grid_row)

        colors_row = QHBoxLayout()
        self.btn_col_axes = ColorButton(self.scale.axes_color, tr('dialog.lbl_axes_color', LBL_AXES_COLOR), tr('dialog.dlg_choose_axes_color', DLG_CHOOSE_AXES_COLOR), self)
        self.btn_col_grid = ColorButton(self.scale.grid_color, tr('dialog.lbl_grid_color', LBL_GRID_COLOR), tr('dialog.dlg_choose_grid_color', DLG_CHOOSE_GRID_COLOR), self)
        self.btn_col_text = ColorButton(self.scale.text_color, tr('dialog.lbl_text_color', LBL_TEXT_COLOR), tr('dialog.dlg_choose_text_color', DLG_CHOOSE_TEXT_COLOR), self)

        colors_row.addWidget(self.btn_col_axes)
        colors_row.addWidget(self.btn_col_grid)
        colors_row.addWidget(self.btn_col_text)
        layout_opt.addLayout(colors_row)
        self.chk_grid.toggled.connect(self._on_grid_toggled)
        self._on_grid_toggled(self.scale.show_grid)
        body_layout.addWidget(grp_opt)

        body_layout.addStretch()

        # Gắn vung noi dung cuoc vao layout chinh (chiem phan lan)
        layout.addWidget(make_vscroll_container(body, self), 1)

        # 5. Hàng nút Ok / Cancel (QDialogButtonBox -> Escape/Enter + nut dich)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel, self)
        from gui.dlg.help_viewer import make_help_button
        self.btn_help = make_help_button(self, topic_id="dialog_skalen_properties")
        buttons.addButton(self.btn_help, QDialogButtonBox.ButtonRole.HelpRole)
        self.btn_ok = buttons.button(QDialogButtonBox.StandardButton.Ok)
        self.btn_ok.setText(tr('dialog.btn_ok', BTN_OK))
        self.btn_ok.setDefault(True)
        self.btn_cancel = buttons.button(QDialogButtonBox.StandardButton.Cancel)
        self.btn_cancel.setText(tr('dialog.btn_cancel', BTN_CANCEL))
        buttons.accepted.connect(self._on_ok)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        # Tu nong chieu ngang dialog vua khop noi dung (parity AbstractDialog).
        self._register_autofit_containers([body], min_width=560)
        # Tu nong chieu CAO nua: QScrollArea khong lan chieu cao noi dung, neu
        # khong dialog se xep con vai dong (loi hop thoai "Properties of scale").
        self._enable_content_height_fit(min_height=DLG_DEFAULT_HEIGHT, extra=48)

    def _on_grid_toggled(self, checked: bool):
        self.chk_gentle.setEnabled(checked)
        self.txt_grid_width.setEnabled(checked)
        self.txt_grid_height.setEnabled(checked)
        self.btn_col_grid.setEnabled(checked)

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
            # 0 = bước chia tự động (GraphScale.getXSchrittweite) nên chỉ cấm âm.
            ok, msg = check_step_allow_zero(_s)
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
        self.scale.show_margins = self.chk_margins.isChecked()
        self.scale.sci_not = self.chk_sci.isChecked()

        # Vị trí trục / chỗ đặt số
        self.scale.pos_x_axis = int(self.cmb_pos_x.currentData())
        self.scale.pos_y_axis = int(self.cmb_pos_y.currentData())
        self.scale.schrift_x = int(self.cmb_schrift_x.currentData())
        self.scale.schrift_y = int(self.cmb_schrift_y.currentData())

        # Bề rộng/bề cao ô lưới (0 = tự chia theo bước)
        try:
            self.scale.grid_x = max(0.0, float(self.txt_grid_width.text().replace(",", ".")))
        except ValueError:
            self.scale.grid_x = 0.0
        try:
            self.scale.grid_y = max(0.0, float(self.txt_grid_height.text().replace(",", ".")))
        except ValueError:
            self.scale.grid_y = 0.0

        self.scale.axes_color = self.btn_col_axes.get_color()
        self.scale.grid_color = self.btn_col_grid.get_color()
        self.scale.text_color = self.btn_col_text.get_color()

        self.accept()
