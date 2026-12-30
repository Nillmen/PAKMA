"""
Ánh xạ từ GraphenProperties.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Hộp thoại cấu hình chi tiết cho một Đường cong đồ thị (GraphCurve): Thang đo gắn kèm, hàm số x/y, kiểu nét, kiểu điểm.
Tuân thủ 100% việc quản lý hằng số trong constants.py và định kiểu trong dialog.qss.
"""
from typing import List, Optional
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QGroupBox,
    QLabel, QLineEdit, QCheckBox, QComboBox, QPushButton, QApplication,
    QDialogButtonBox, QWidget
)
from PyQt6.QtCore import Qt

from gui.widget.graphwidget.graph_curve import GraphCurve
from gui.dlg.color_button import ColorButton
from gui.input.number_line_edit import NumberLineEdit
from gui.input.name_line_edit import NameLineEdit
from util.constants import (
    TITLE_GRAPH_PROPERTIES, LBL_NAME_GRAPH, LBL_ATTACHED_SCALE,
    GRP_FUNCTIONS_VARIABLES, LBL_FUNCTION_X, LBL_FUNCTION_Y,
    GRP_LINE_APPEARANCE, LBL_SHOW_LINES, LBL_LINE_WIDTH, LBL_COLOR_COLON,
    LBL_LINE_COLOR, DLG_CHOOSE_LINE_COLOR,
    GRP_DOT_APPEARANCE, LBL_DOT_SHAPE, LBL_DOT_SIZE,
    LBL_DOT_COLOR, DLG_CHOOSE_DOT_COLOR,
    DOT_SHAPE_NAMES, DEFAULT_SCALE_NAME,
    DASHES_DASH, DASHES_DOT,
    BTN_OK, BTN_CANCEL, FILE_DIALOG_QSS, DLG_DEFAULT_HEIGHT
)
from util.resource_manager import load_stylesheet
from gui.dlg.dialog_scroll_fit import (
    DialogWidthAutoFitMixin, make_vscroll_container)
from util.i18n import tr


class GraphenProperties(DialogWidthAutoFitMixin, QDialog):
    """
    Hộp thoại cấu hình thuộc tính Đường cong (GraphCurve).
    """

    def __init__(
        self,
        curve: GraphCurve,
        scale_names: List[str],
        parent=None,
        exported_vars: Optional[List[str]] = None,
        model_vars: Optional[List[str]] = None,
        scene=None,
        excluded_widget=None,
    ):
        super().__init__(parent)
        self.curve = curve
        self.scale_names = scale_names
        self.setWindowTitle(tr('dialog.title_graph_properties', TITLE_GRAPH_PROPERTIES))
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

        # 1. Tên và thang đo gắn kèm
        form_top = QFormLayout()
        self.txt_name = NameLineEdit(
            self, self.curve.name,
            kind="label",
            allow_empty=True,   # giong behavior cu: rong → giu ten cu (`.strip() or self.curve.name`)
            current_value=self.curve.name,
        )
        self.cmb_scale = QComboBox(self)
        if scale_names:
            self.cmb_scale.addItems(scale_names)
            if 0 <= self.curve.attached_scale < len(scale_names):
                self.cmb_scale.setCurrentIndex(self.curve.attached_scale)
        else:
            self.cmb_scale.addItem(tr('dialog.default_scale_name', DEFAULT_SCALE_NAME))

        form_top.addRow(tr('dialog.lbl_name_graph', LBL_NAME_GRAPH) + ":", self.txt_name)
        form_top.addRow(tr('dialog.lbl_attached_scale', LBL_ATTACHED_SCALE) + ":", self.cmb_scale)
        body_layout.addLayout(form_top)

        # 2. Nhóm hàm số động học (Functions)
        from gui.input.formula_line_edit import FormulaLineEdit
        grp_func = QGroupBox(tr('dialog.grp_functions_variables', GRP_FUNCTIONS_VARIABLES), self)
        layout_func = QFormLayout(grp_func)
        self.txt_term_x = FormulaLineEdit(self, scope="animation", object_ref_mode="static")
        self.txt_term_x.setText(self.curve.term_x_func)
        self.txt_term_y = FormulaLineEdit(self, scope="animation", object_ref_mode="static")
        self.txt_term_y.setText(self.curve.term_y_func)
        # Nạp bien model (phi1, phi2, ...) va bien exported (Output in Animation) de
        # animation-scope validator khong bao "not declared" cho cac bien da ton tai.
        if exported_vars or model_vars:
            for _edit in (self.txt_term_x, self.txt_term_y):
                _edit.set_allowed_variables(
                    list(exported_vars or []),
                    model_variables=list(model_vars or []),
                )
        # Truyen scene cho @o autocomplete + loai chinh widget dang sua
        if scene is not None:
            for _edit in (self.txt_term_x, self.txt_term_y):
                try:
                    _edit.set_scene(scene)
                    if excluded_widget is not None:
                        _edit.set_excluded_widget(excluded_widget)
                except AttributeError:
                    pass
        layout_func.addRow(tr('dialog.lbl_function_x', LBL_FUNCTION_X) + ":", self.txt_term_x)
        layout_func.addRow(tr('dialog.lbl_function_y', LBL_FUNCTION_Y) + ":", self.txt_term_y)
        body_layout.addWidget(grp_func)

        # 3. Nhóm định dạng Đường vẽ (Lines)
        grp_line = QGroupBox(tr('dialog.grp_line_appearance', GRP_LINE_APPEARANCE), self)
        layout_line = QFormLayout(grp_line)
        self.chk_lines = QCheckBox(tr('dialog.lbl_show_lines', LBL_SHOW_LINES), self)
        self.chk_lines.setChecked(self.curve.lines_on)
        self.txt_line_width = NumberLineEdit(self, str(self.curve.line_width), kind="float", min_value=0.0)

        self.btn_line_color = ColorButton(self.curve.line_color, tr('dialog.lbl_line_color', LBL_LINE_COLOR), tr('dialog.dlg_choose_line_color', DLG_CHOOSE_LINE_COLOR), self)

        self.cmb_dashes = QComboBox(self)
        self.cmb_dashes.addItem(tr('dialog.line_solid', "Solid"), "")
        self.cmb_dashes.addItem(tr('dialog.line_dashed', "Dashed"), DASHES_DASH)
        self.cmb_dashes.addItem(tr('dialog.line_dotted', "Dotted"), DASHES_DOT)
        self.cmb_dashes.addItem(tr('dialog.line_dashdot', "Dash-dot"), "8,3,2,3")
        cur_dash = str(getattr(self.curve, "dashes", "") or "").strip()
        dash_idx = self.cmb_dashes.findData(cur_dash)
        if dash_idx < 0 and cur_dash:
            self.cmb_dashes.addItem(cur_dash, cur_dash)
            dash_idx = self.cmb_dashes.count() - 1
        self.cmb_dashes.setCurrentIndex(max(0, dash_idx))

        line_col_row = QHBoxLayout()
        line_col_row.addWidget(self.btn_line_color)
        line_col_row.addStretch()

        layout_line.addRow("", self.chk_lines)
        layout_line.addRow(tr('dialog.lbl_line_width', LBL_LINE_WIDTH) + ":", self.txt_line_width)
        layout_line.addRow(tr('dialog.lbl_line_style', "Line style") + ":", self.cmb_dashes)
        layout_line.addRow(tr('dialog.lbl_color_colon', LBL_COLOR_COLON), line_col_row)
        self.chk_lines.toggled.connect(self._on_lines_toggled)
        self._on_lines_toggled(self.curve.lines_on)
        body_layout.addWidget(grp_line)

        # 4. Nhóm định dạng Điểm dữ liệu (Dots / Markers)
        grp_dot = QGroupBox(tr('dialog.grp_dot_appearance', GRP_DOT_APPEARANCE), self)
        layout_dot = QFormLayout(grp_dot)
        self.cmb_dot_shape = QComboBox(self)
        _dot_shape_labels = [
            tr('dialog.dshape_filled_circle', "Filled circle"),
            tr('dialog.dshape_circle', "Circle"),
            tr('dialog.dshape_filled_square', "Filled square"),
            tr('dialog.dshape_square', "Square"),
            tr('dialog.dshape_filled_triangle', "Filled triangle"),
            tr('dialog.dshape_triangle', "Triangle"),
            tr('dialog.dshape_x_cross', "X cross"),
            tr('dialog.dshape_plus_cross', "+ cross"),
            tr('dialog.dshape_filled_diamond', "Filled diamond"),
            tr('dialog.dshape_diamond', "Diamond"),
            tr('dialog.dshape_dot', "Dot"),
            tr('dialog.dshape_no_dot', "No dot"),
            tr('dialog.dshape_star', "Star"),
        ]
        self.cmb_dot_shape.addItems(_dot_shape_labels)
        if 0 <= self.curve.dot_shape < len(DOT_SHAPE_NAMES):
            self.cmb_dot_shape.setCurrentIndex(self.curve.dot_shape)

        self.txt_dot_size = NumberLineEdit(self, str(self.curve.dot_size), kind="float", min_value=0.0)
        self.btn_dot_color = ColorButton(self.curve.dot_color, tr('dialog.lbl_dot_color', LBL_DOT_COLOR), tr('dialog.dlg_choose_dot_color', DLG_CHOOSE_DOT_COLOR), self)

        dot_col_row = QHBoxLayout()
        dot_col_row.addWidget(self.btn_dot_color)
        dot_col_row.addStretch()

        layout_dot.addRow(tr('dialog.lbl_dot_shape', LBL_DOT_SHAPE) + ":", self.cmb_dot_shape)
        layout_dot.addRow(tr('dialog.lbl_dot_size', LBL_DOT_SIZE) + ":", self.txt_dot_size)
        layout_dot.addRow(tr('dialog.lbl_color_colon', LBL_COLOR_COLON), dot_col_row)
        body_layout.addWidget(grp_dot)

        # 5. Nút Ok / Cancel
        body_layout.addStretch()

        # Gắn vung noi dung cuoc vao layout chinh (chiem phan lan)
        layout.addWidget(make_vscroll_container(body, self), 1)

        # Hang nut Ok / Cancel (QDialogButtonBox -> Escape/Enter + nut dich)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel, self)
        from gui.dlg.help_viewer import make_help_button
        self.btn_help = make_help_button(self, topic_id="dialog_graphen_properties")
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
        self._register_autofit_containers([body], min_width=380)
        # Tu nong chieu CAO nua: QScrollArea khong lan chieu cao noi dung, neu
        # khong dialog se xep con vai dong.
        self._enable_content_height_fit(min_height=DLG_DEFAULT_HEIGHT, extra=48)

    def _on_lines_toggled(self, checked: bool):
        self.txt_line_width.setEnabled(checked)
        self.cmb_dashes.setEnabled(checked)
        self.btn_line_color.setEnabled(checked)

    def showEvent(self, event):
        """Lan dau hien thi: gan nhan status duoi moi o validate (idempotent)."""
        super().showEvent(event)
        from gui.input.status_feedback import install_validation_feedback
        install_validation_feedback(self)

    def _on_ok(self):
        """Lưu thuộc tính vào curve."""
        from PyQt6.QtWidgets import QMessageBox
        # Save Guard duck-type: kiem tra moi child co is_valid()
        # (txt_term_x/y FormulaLineEdit da o Phase 2, txt_line_width/
        # txt_dot_size NumberLineEdit moi o Phase 3).
        from gui.input.number_line_edit import run_save_guard
        if not run_save_guard(self):
            return

        self.curve.name = self.txt_name.text().strip() or self.curve.name
        self.curve.attached_scale = max(0, self.cmb_scale.currentIndex())
        self.curve.term_x_func = self.txt_term_x.text().strip()
        self.curve.term_y_func = self.txt_term_y.text().strip()
        self.curve.lines_on = self.chk_lines.isChecked()

        try:
            self.curve.line_width = max(0.5, float(self.txt_line_width.text().replace(",", ".")))
        except ValueError:
            pass

        self.curve.line_color = self.btn_line_color.get_color()
        self.curve.dashes = str(self.cmb_dashes.currentData() or "")
        self.curve.dot_shape = self.cmb_dot_shape.currentIndex()

        try:
            self.curve.dot_size = max(0.5, float(self.txt_dot_size.text().replace(",", ".")))
        except ValueError:
            pass

        self.curve.dot_color = self.btn_dot_color.get_color()
        self.accept()
