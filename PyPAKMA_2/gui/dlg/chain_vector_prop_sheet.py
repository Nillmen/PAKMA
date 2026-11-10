"""
Anh xa tu ChainVectorPropSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab General cho ChainVectorWidget: Position, Options, Vectors setup.
Moi o so dung FormulaLineEdit(scope="animation"): chap nhan SO hoac CONG THUC
(khop saveInt/saveDouble cua JPAKMA), va bao loi cu phap qua Save Guard.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QGridLayout, QHBoxLayout, QLabel, QCheckBox
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.dlg.multi_vector_prop_sheet import _apply_formula, _load_formula
from gui.input.formula_line_edit import FormulaLineEdit, install_angle_wrap
from model.widget_model import WidgetModel
from util.constants import (
    TAB_GENERAL, GRP_CV_POSITION, GRP_CV_OPTIONS, GRP_CV_VECTORS_SETUP,
    LBL_COUNT, LBL_VEC_LENGTH, LBL_ANGLE_SHORT, LBL_WEIGHT,
    LBL_RELATIVE_ANGLES, LBL_SUM_VECTOR, LBL_POINTED_ARROWS,
    ATTR_POS_X, ATTR_POS_Y, ATTR_COUNT, ATTR_WEIGHT,
    PREFIX_LENGTH, PREFIX_ANGLE,
    ATTR_RELATIVE, ATTR_REL_ANGLES,
    ATTR_SUM_VECTOR, ATTR_STYLE,
    MULTI_VECTOR_STYLE_ARROW, MULTI_VECTOR_STYLE_PLAIN,
)
from util.i18n import tr


class ChainVectorPropSheet(PropertyDialogSheet):
    """Tab General cho ChainVectorWidget (anh xa ChainVectorPropSheet.java)."""

    def __init__(self, owner=None, title: str = TAB_GENERAL, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        # 1. Position
        box_pos = self.create_sub_panel(tr('dialog.grp_cv_position', GRP_CV_POSITION))
        grid_pos = QGridLayout(box_pos)
        grid_pos.setContentsMargins(12, 16, 12, 12)
        grid_pos.setHorizontalSpacing(10)
        grid_pos.setVerticalSpacing(6)
        self.tf_pos_x = FormulaLineEdit(box_pos, scope="animation"); self.tf_pos_x.setMinimumHeight(24)
        self.tf_pos_y = FormulaLineEdit(box_pos, scope="animation"); self.tf_pos_y.setMinimumHeight(24)
        grid_pos.addWidget(QLabel("x:"), 0, 0); grid_pos.addWidget(self.tf_pos_x, 0, 1)
        grid_pos.addWidget(QLabel("y:"), 0, 2); grid_pos.addWidget(self.tf_pos_y, 0, 3)
        layout.addWidget(box_pos)

        # 2. Options (checkbox ben trai) + Vectors setup (numbers ben phai)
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
        layout.addStretch()

        for tf in (self.tf_pos_x, self.tf_pos_y, self.tf_count,
                   self.tf_length, self.tf_angle, self.tf_weight):
            self.register_input_target(tf)

        # 0.8.7: goc vector la RADIAN (khong co radio don vi) -> goi [0, 2pi).
        install_angle_wrap(self.tf_angle, lambda: False)

    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        self.bind_formula_contexts()
        _load_formula(self.tf_pos_x, model, ATTR_POS_X, 0.0)
        _load_formula(self.tf_pos_y, model, ATTR_POS_Y, 0.0)
        _load_formula(self.tf_count, model, ATTR_COUNT, 3, as_int=True)
        _load_formula(self.tf_length, model, PREFIX_LENGTH, 40.0)
        _load_formula(self.tf_angle, model, PREFIX_ANGLE, 0.0)
        _load_formula(self.tf_weight, model, ATTR_WEIGHT, 2, as_int=True)
        rel = model.get_bool(ATTR_RELATIVE, model.get_bool(ATTR_REL_ANGLES, True))
        self.cb_relative.setChecked(rel)
        self.cb_sum.setChecked(model.get_bool(ATTR_SUM_VECTOR, True))
        self.cb_pointed.setChecked(model.get_int(ATTR_STYLE, MULTI_VECTOR_STYLE_ARROW) != MULTI_VECTOR_STYLE_PLAIN)

    def save_properties(self, model: WidgetModel):
        _apply_formula(model, ATTR_POS_X, self.tf_pos_x.text(), 0.0)
        _apply_formula(model, ATTR_POS_Y, self.tf_pos_y.text(), 0.0)
        _apply_formula(model, ATTR_COUNT, self.tf_count.text(), 3, as_int=True, min_v=0)
        _apply_formula(model, PREFIX_LENGTH, self.tf_length.text(), 40.0)
        _apply_formula(model, PREFIX_ANGLE, self.tf_angle.text(), 0.0)
        _apply_formula(model, ATTR_WEIGHT, self.tf_weight.text(), 2, as_int=True, min_v=1)
        model.put(ATTR_RELATIVE, 1 if self.cb_relative.isChecked() else 0)
        model.put(ATTR_SUM_VECTOR, 1 if self.cb_sum.isChecked() else 0)
        model.put(ATTR_STYLE,
                  MULTI_VECTOR_STYLE_ARROW if self.cb_pointed.isChecked()
                  else MULTI_VECTOR_STYLE_PLAIN)
