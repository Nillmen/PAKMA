"""
Anh xa tu MultiVectorPropSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab General cho MultiVectorWidget: Base line (x1,y1,x2,y2), Options, Vectors setup.
Moi o so dung FormulaLineEdit(scope="animation"): chap nhan SO hoac CONG THUC
(khop saveInt/saveDouble cua JPAKMA - gia tri khong phai so duoc luu dang
key+"-script"), dong thoi tu dong bao loi cu phap qua Save Guard.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QGridLayout, QHBoxLayout, QLabel, QCheckBox
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.formula_line_edit import FormulaLineEdit, install_angle_wrap
from model.widget_model import WidgetModel
from util.constants import (
    TAB_GENERAL, GRP_MV_BASE_LINE, GRP_CV_OPTIONS, GRP_CV_VECTORS_SETUP,
    LBL_BASE_X1, LBL_BASE_Y1, LBL_BASE_X2, LBL_BASE_Y2,
    LBL_COUNT, LBL_VEC_LENGTH, LBL_ANGLE_SHORT, LBL_WEIGHT,
    LBL_RELATIVE_ANGLES, LBL_FOOTLINE, LBL_HEADLINE,
    LBL_CENTERED_VECTORS, LBL_POINTED_ARROWS,
    ATTR_FROM_X, ATTR_FROM_Y, ATTR_TO_X, ATTR_TO_Y,
    ATTR_COUNT, ATTR_WEIGHT, PREFIX_LENGTH, PREFIX_ANGLE,
    ATTR_RELATIVE, ATTR_REL_ANGLES,
    ATTR_FOOT_LINE, ATTR_HEAD_LINE, ATTR_ALIGNMENT, ATTR_STYLE,
    ATTR_SCRIPT_SUFFIX,
    MULTI_VECTOR_STYLE_ARROW, MULTI_VECTOR_STYLE_PLAIN,
)
from util.i18n import tr


class MultiVectorPropSheet(PropertyDialogSheet):
    """Tab General cho MultiVectorWidget (anh xa MultiVectorPropSheet.java)."""

    def __init__(self, owner=None, title: str = TAB_GENERAL, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        # 1. Base line (x1/y1, x2/y2)
        box_pos = self.create_sub_panel(tr('dialog.grp_mv_base_line', GRP_MV_BASE_LINE))
        grid_pos = QGridLayout(box_pos)
        grid_pos.setContentsMargins(12, 16, 12, 12)
        grid_pos.setHorizontalSpacing(10)
        grid_pos.setVerticalSpacing(6)
        self.tf_from_x = FormulaLineEdit(box_pos, scope="animation"); self.tf_from_x.setMinimumHeight(24)
        self.tf_from_y = FormulaLineEdit(box_pos, scope="animation"); self.tf_from_y.setMinimumHeight(24)
        self.tf_to_x = FormulaLineEdit(box_pos, scope="animation"); self.tf_to_x.setMinimumHeight(24)
        self.tf_to_y = FormulaLineEdit(box_pos, scope="animation"); self.tf_to_y.setMinimumHeight(24)
        grid_pos.addWidget(QLabel(tr('dialog.lbl_base_x1', LBL_BASE_X1) + ":"), 0, 0)
        grid_pos.addWidget(self.tf_from_x, 0, 1)
        grid_pos.addWidget(QLabel(tr('dialog.lbl_base_y1', LBL_BASE_Y1) + ":"), 0, 2)
        grid_pos.addWidget(self.tf_from_y, 0, 3)
        grid_pos.addWidget(QLabel(tr('dialog.lbl_base_x2', LBL_BASE_X2) + ":"), 1, 0)
        grid_pos.addWidget(self.tf_to_x, 1, 1)
        grid_pos.addWidget(QLabel(tr('dialog.lbl_base_y2', LBL_BASE_Y2) + ":"), 1, 2)
        grid_pos.addWidget(self.tf_to_y, 1, 3)
        layout.addWidget(box_pos)

        # 2. Options (ben trai) + Vectors setup (ben phai)
        row = QHBoxLayout()
        row.setSpacing(10)

        box_opt = self.create_sub_panel(tr('dialog.grp_mv_options', GRP_CV_OPTIONS))
        v_opt = QVBoxLayout(box_opt)
        v_opt.setContentsMargins(12, 16, 12, 12)
        v_opt.setSpacing(6)
        self.cb_relative = QCheckBox(tr('dialog.lbl_relative', LBL_RELATIVE_ANGLES), box_opt)
        self.cb_footline = QCheckBox(tr('dialog.lbl_footline', LBL_FOOTLINE), box_opt)
        self.cb_headline = QCheckBox(tr('dialog.lbl_headline', LBL_HEADLINE), box_opt)
        self.cb_centered = QCheckBox(tr('dialog.lbl_centered', LBL_CENTERED_VECTORS), box_opt)
        self.cb_pointed = QCheckBox(tr('dialog.lbl_pointed_arrows', LBL_POINTED_ARROWS), box_opt)
        for cb in (self.cb_relative, self.cb_footline, self.cb_headline,
                   self.cb_centered, self.cb_pointed):
            v_opt.addWidget(cb)
        row.addWidget(box_opt)

        box_setup = self.create_sub_panel(tr('dialog.grp_mv_setup', GRP_CV_VECTORS_SETUP))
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

        for tf in (self.tf_from_x, self.tf_from_y, self.tf_to_x, self.tf_to_y,
                   self.tf_count, self.tf_length, self.tf_angle, self.tf_weight):
            self.register_input_target(tf)

        # 0.8.7: goc vector la RADIAN (khong co radio don vi) -> goi [0, 2pi).
        install_angle_wrap(self.tf_angle, lambda: False)

    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        self.bind_formula_contexts()
        _load_formula(self.tf_from_x, model, ATTR_FROM_X, 0.0)
        _load_formula(self.tf_from_y, model, ATTR_FROM_Y, 0.0)
        _load_formula(self.tf_to_x, model, ATTR_TO_X, 100.0)
        _load_formula(self.tf_to_y, model, ATTR_TO_Y, 0.0)
        _load_formula(self.tf_count, model, ATTR_COUNT, 5, as_int=True)
        _load_formula(self.tf_length, model, PREFIX_LENGTH, 50.0)
        _load_formula(self.tf_angle, model, PREFIX_ANGLE, 0.0)
        _load_formula(self.tf_weight, model, ATTR_WEIGHT, 1, as_int=True)
        rel = model.get_bool(ATTR_RELATIVE, model.get_bool(ATTR_REL_ANGLES, True))
        self.cb_relative.setChecked(rel)
        self.cb_footline.setChecked(model.get_bool(ATTR_FOOT_LINE, True))
        self.cb_headline.setChecked(model.get_bool(ATTR_HEAD_LINE, False))
        self.cb_centered.setChecked(model.get_bool(ATTR_ALIGNMENT, False))
        self.cb_pointed.setChecked(model.get_int(ATTR_STYLE, MULTI_VECTOR_STYLE_ARROW) != MULTI_VECTOR_STYLE_PLAIN)

    def save_properties(self, model: WidgetModel):
        _apply_formula(model, ATTR_FROM_X, self.tf_from_x.text(), 0.0)
        _apply_formula(model, ATTR_FROM_Y, self.tf_from_y.text(), 0.0)
        _apply_formula(model, ATTR_TO_X, self.tf_to_x.text(), 100.0)
        _apply_formula(model, ATTR_TO_Y, self.tf_to_y.text(), 0.0)
        _apply_formula(model, ATTR_COUNT, self.tf_count.text(), 5, as_int=True, min_v=0)
        _apply_formula(model, PREFIX_LENGTH, self.tf_length.text(), 50.0)
        _apply_formula(model, PREFIX_ANGLE, self.tf_angle.text(), 0.0)
        _apply_formula(model, ATTR_WEIGHT, self.tf_weight.text(), 1, as_int=True, min_v=1)
        model.put(ATTR_RELATIVE, 1 if self.cb_relative.isChecked() else 0)
        model.put(ATTR_FOOT_LINE, 1 if self.cb_footline.isChecked() else 0)
        model.put(ATTR_HEAD_LINE, 1 if self.cb_headline.isChecked() else 0)
        model.put(ATTR_ALIGNMENT, 1 if self.cb_centered.isChecked() else 0)
        model.put(ATTR_STYLE,
                  MULTI_VECTOR_STYLE_ARROW if self.cb_pointed.isChecked()
                  else MULTI_VECTOR_STYLE_PLAIN)


def _load_formula(field, model: WidgetModel, key: str, default, as_int: bool = False):
    """Uu tien hien bieu thuc script (key+"-script") neu co, nguoc lai hien so.
    Khop loadDouble/loadInt cua JPAKMA."""
    term = model.get_string(key + ATTR_SCRIPT_SUFFIX, "")
    if term:
        field.setText(term)
        return
    val = model.get_int(key, int(default)) if as_int else model.get_double(key, float(default))
    field.setText(str(val))


def _apply_formula(model: WidgetModel, key: str, text: str, default, as_int: bool = False, min_v=None):
    """So -> luu vao key va xoa script; cong thuc -> luu vao key+"-script".
    Khop saveDouble/saveInt cua JPAKMA (khong im lang nuot gia tri sai nua)."""
    script_key = key + ATTR_SCRIPT_SUFFIX
    s = str(text).strip().replace(",", ".")
    if s == "":
        model.remove(key)
        model.remove(script_key)
        return
    try:
        if as_int:
            v = int(float(s))
            if min_v is not None:
                v = max(min_v, v)
            model.put(key, v)
        else:
            model.put(key, float(s))
        model.remove(script_key)
    except (TypeError, ValueError):
        # Khong phai so -> giu nhu bieu thuc song (formula term), dung nhu JPAKMA.
        model.put(script_key, str(text).strip())
