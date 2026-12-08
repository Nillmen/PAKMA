"""
Anh xa tu ChainVectorPropSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab General cho ChainVectorWidget: Position, Options, Vectors setup.
Moi o so dung FormulaLineEdit(scope="animation"): chap nhan SO hoac CONG THUC
(khop saveInt/saveDouble cua JPAKMA), va bao loi cu phap qua Save Guard.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QGridLayout, QHBoxLayout, QLabel, QCheckBox, QPushButton, QColorDialog
)
from PyQt6.QtGui import QColor
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.dlg.multi_vector_prop_sheet import _apply_formula, _load_formula, _make_swatch_icon
from gui.input.formula_line_edit import FormulaLineEdit, install_angle_wrap
from gui.util.color_codec import get_color
from model.widget_model import WidgetModel
from util.constants import (
    TAB_GENERAL, GRP_CV_OPTIONS, GRP_CV_VECTORS_SETUP,
    LBL_COUNT, LBL_VEC_LENGTH, LBL_ANGLE_SHORT, LBL_WEIGHT,
    LBL_RELATIVE_ANGLES, LBL_SUM_VECTOR, LBL_POINTED_ARROWS,
    ATTR_COUNT, ATTR_WEIGHT,
    PREFIX_LENGTH, PREFIX_ANGLE,
    ATTR_RELATIVE, ATTR_REL_ANGLES,
    ATTR_SUM_VECTOR, ATTR_STYLE,
    ATTR_COLOR, ATTR_SUM_COLOR, CHAIN_VECTOR_SUM_COLOR,
    MULTI_VECTOR_STYLE_ARROW, MULTI_VECTOR_STYLE_PLAIN,
)
from util.i18n import tr


class ChainVectorPropSheet(PropertyDialogSheet):
    """Tab General cho ChainVectorWidget (anh xa ChainVectorPropSheet.java).
    Gốc tọa độ P1 (`posx`/`posy`) do tab Geometry (OrtSheet points_only) quản lý duy nhất
    để tránh xung đột Y-xuống / Y-lên ghi đè nhau khi bấm OK."""

    def __init__(self, owner=None, title: str = TAB_GENERAL, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)
        self._vec_color = QColor(0, 0, 255)
        self._sum_color = QColor(CHAIN_VECTOR_SUM_COLOR)
        self._loaded_vec_color = None
        self._loaded_sum_color = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        # 1. Options (checkbox ben trai) + Vectors setup (numbers ben phai)
        row = QHBoxLayout()
        row.setSpacing(10)

        box_opt = self.create_sub_panel(tr('dialog.grp_cv_options', GRP_CV_OPTIONS))
        v_opt = QVBoxLayout(box_opt)
        v_opt.setContentsMargins(12, 16, 12, 12)
        v_opt.setSpacing(6)
        self.cb_relative = QCheckBox(tr('dialog.lbl_relative', LBL_RELATIVE_ANGLES), box_opt)
        self.cb_sum = QCheckBox(tr('dialog.lbl_sum_vector', LBL_SUM_VECTOR), box_opt)
        self.cb_pointed = QCheckBox(tr('dialog.lbl_pointed_arrows', LBL_POINTED_ARROWS), box_opt)
        v_opt.addWidget(self.cb_relative)
        v_opt.addWidget(self.cb_sum)
        v_opt.addWidget(self.cb_pointed)
        row.addWidget(box_opt)

        box_setup = self.create_sub_panel(tr('dialog.grp_cv_setup', GRP_CV_VECTORS_SETUP))
        grid_setup = QGridLayout(box_setup)
        grid_setup.setContentsMargins(12, 16, 12, 12)
        grid_setup.setHorizontalSpacing(10)
        grid_setup.setVerticalSpacing(6)
        self.tf_count = FormulaLineEdit(box_setup, scope="animation"); self.tf_count.setMinimumHeight(24); self.tf_count.setFixedWidth(70)
        self.tf_length = FormulaLineEdit(box_setup, scope="animation"); self.tf_length.setMinimumHeight(24); self.tf_length.setFixedWidth(70)
        self.tf_angle = FormulaLineEdit(box_setup, scope="animation"); self.tf_angle.setMinimumHeight(24); self.tf_angle.setFixedWidth(70)
        self.tf_weight = FormulaLineEdit(box_setup, scope="animation"); self.tf_weight.setMinimumHeight(24); self.tf_weight.setFixedWidth(70)
        grid_setup.addWidget(QLabel(tr('dialog.lbl_count', LBL_COUNT) + ":"), 0, 0)
        grid_setup.addWidget(self.tf_count, 0, 1)
        grid_setup.addWidget(QLabel(tr('dialog.lbl_length', LBL_VEC_LENGTH) + ":"), 1, 0)
        grid_setup.addWidget(self.tf_length, 1, 1)
        grid_setup.addWidget(QLabel(tr('dialog.lbl_angle', LBL_ANGLE_SHORT) + ":"), 2, 0)
        grid_setup.addWidget(self.tf_angle, 2, 1)
        grid_setup.addWidget(QLabel(tr('dialog.lbl_weight', LBL_WEIGHT) + ":"), 3, 0)
        grid_setup.addWidget(self.tf_weight, 3, 1)
        row.addWidget(box_setup)

        layout.addLayout(row)

        # 2. Colors (Vector / Sum vector — chuẩn JPAKMA ChainVectorPropSheet)
        box_colors = self.create_sub_panel(tr('sheets.mv_grp_colors', "Colors"))
        grid_col = QGridLayout(box_colors)
        grid_col.setContentsMargins(12, 16, 12, 12)
        grid_col.setHorizontalSpacing(10)
        grid_col.setVerticalSpacing(6)

        self.btn_vec_color = QPushButton(tr('sheets.mv_vec_color', "Vector color"), box_colors)
        self.btn_vec_color.setIcon(_make_swatch_icon(self._vec_color))
        self.btn_vec_color.clicked.connect(lambda: self._pick_color("vec"))

        self.btn_sum_color = QPushButton(tr('sheets.cv_sum_color', "Sum vector color"), box_colors)
        self.btn_sum_color.setIcon(_make_swatch_icon(self._sum_color))
        self.btn_sum_color.clicked.connect(lambda: self._pick_color("sum"))

        grid_col.addWidget(self.btn_vec_color, 0, 0)
        grid_col.addWidget(self.btn_sum_color, 0, 1)
        layout.addWidget(box_colors)

        layout.addStretch()

        for tf in (self.tf_count, self.tf_length, self.tf_angle, self.tf_weight):
            self.register_input_target(tf)

        # 0.8.7: goc vector la RADIAN (khong co radio don vi) -> goi [0, 2pi).
        install_angle_wrap(self.tf_angle, lambda: False)

    def _pick_color(self, which: str):
        cur = self._vec_color if which == "vec" else self._sum_color
        chosen = QColorDialog.getColor(
            cur, self, tr('sheets.mv_grp_colors', "Colors"),
            QColorDialog.ColorDialogOption.DontUseNativeDialog,
        )
        if not chosen.isValid():
            return
        if which == "vec":
            self._vec_color = chosen
            self.btn_vec_color.setIcon(_make_swatch_icon(chosen))
        else:
            self._sum_color = chosen
            self.btn_sum_color.setIcon(_make_swatch_icon(chosen))

    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        self.bind_formula_contexts()
        _load_formula(self.tf_count, model, ATTR_COUNT, 3, as_int=True)
        _load_formula(self.tf_length, model, PREFIX_LENGTH, 40.0)
        _load_formula(self.tf_angle, model, PREFIX_ANGLE, 0.0)
        _load_formula(self.tf_weight, model, ATTR_WEIGHT, 2, as_int=True)
        rel = model.get_bool(ATTR_RELATIVE, model.get_bool(ATTR_REL_ANGLES, True))
        self.cb_relative.setChecked(rel)
        self.cb_sum.setChecked(model.get_bool(ATTR_SUM_VECTOR, True))
        self.cb_pointed.setChecked(model.get_int(ATTR_STYLE, MULTI_VECTOR_STYLE_ARROW) != MULTI_VECTOR_STYLE_PLAIN)

        self._vec_color = get_color(model, ATTR_COLOR, QColor(0, 0, 255))
        self._sum_color = get_color(model, ATTR_SUM_COLOR, QColor(CHAIN_VECTOR_SUM_COLOR))
        self._loaded_vec_color = QColor(self._vec_color)
        self._loaded_sum_color = QColor(self._sum_color)
        self.btn_vec_color.setIcon(_make_swatch_icon(self._vec_color))
        self.btn_sum_color.setIcon(_make_swatch_icon(self._sum_color))

    def save_properties(self, model: WidgetModel):
        for _ed in (self.tf_count, self.tf_length, self.tf_angle, self.tf_weight):
            _ed.normalize_self_refs()
        _apply_formula(model, ATTR_COUNT, self.tf_count.text(), 3, as_int=True, min_v=0)
        _apply_formula(model, PREFIX_LENGTH, self.tf_length.text(), 40.0)
        _apply_formula(model, PREFIX_ANGLE, self.tf_angle.text(), 0.0)
        _apply_formula(model, ATTR_WEIGHT, self.tf_weight.text(), 2, as_int=True, min_v=1)
        model.put(ATTR_RELATIVE, 1 if self.cb_relative.isChecked() else 0)
        model.put(ATTR_SUM_VECTOR, 1 if self.cb_sum.isChecked() else 0)
        model.put(ATTR_STYLE,
                  MULTI_VECTOR_STYLE_ARROW if self.cb_pointed.isChecked()
                  else MULTI_VECTOR_STYLE_PLAIN)
        if self._loaded_vec_color != self._vec_color or model.contains(ATTR_COLOR):
            model.set_color(ATTR_COLOR, self._vec_color)
        if self._loaded_sum_color != self._sum_color or model.contains(ATTR_SUM_COLOR):
            model.set_color(ATTR_SUM_COLOR, self._sum_color)
