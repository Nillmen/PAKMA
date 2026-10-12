"""
Ánh xạ từ ScaledGaugeDialogSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình cho các đồng hồ có thang đo (AnalogGaugeWidget, ThermometerWidget, LinearGaugeWidget).
Cho phép gán biến đo lường (valueterm), thang chia min/max, bước chia vạch (tick spacing).
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QGridLayout, QLabel, QLineEdit, QGroupBox
)
from gui.input.formula_line_edit import FormulaLineEdit
from gui.input.number_line_edit import NumberLineEdit, check_min_lt_max, check_positive
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_TERM_VALUE, ATTR_VALUE
)
from util.i18n import tr

ATTR_MIN = "min"
ATTR_MAX = "max"

ATTR_TICKSTEP = "tickstep"
ATTR_TICKRATIO = "tickratio"
ATTR_GAUGE_TEXT = "text"


class ScaledGaugeDialogSheet(PropertyDialogSheet):
    """
    Tab cấu hình thang đo đồng hồ (Ánh xạ 1:1 từ ScaledGaugeDialogSheet.java).
    """
    def __init__(self, owner=None, title: str = "Scale", parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # 1. Khung Biến đo lường / Công thức
        box_val = self.create_sub_panel(tr('dialog.gauge_grp_measurement', "Measurement"))
        grid_val = QGridLayout(box_val)
        grid_val.setContentsMargins(12, 16, 12, 12)
        grid_val.setHorizontalSpacing(10)
        grid_val.setVerticalSpacing(8)

        lbl_val = QLabel(tr('dialog.gauge_lbl_measurement_term', "Measurement / Term:"), box_val)
        self.edit_val = FormulaLineEdit(box_val, scope="animation")
        self.edit_val.setPlaceholderText(tr('dialog.gauge_ph_var', "Variable or expression (e.g. x, v, a...)"))
        grid_val.addWidget(lbl_val, 0, 0)
        grid_val.addWidget(self.edit_val, 0, 1)

        lbl_txt = QLabel(tr('dialog.gauge_lbl_label_unit', "Label / Unit:"), box_val)
        self.edit_txt = QLineEdit(box_val)
        self.edit_txt.setPlaceholderText(tr('dialog.gauge_ph_label_unit', "Label or unit (e.g. cm, m/s...)"))
        grid_val.addWidget(lbl_txt, 1, 0)
        grid_val.addWidget(self.edit_txt, 1, 1)

        layout.addWidget(box_val)

        # Đăng ký input target
        self.register_input_target(self.edit_val)

        # 2. Khung Thang đo Min/Max và Vạch chia
        box_scale = self.create_sub_panel(tr('dialog.gauge_grp_scale_limits', "Scale Limits"))
        grid_scale = QGridLayout(box_scale)
        grid_scale.setContentsMargins(12, 16, 12, 12)
        grid_scale.setHorizontalSpacing(10)
        grid_scale.setVerticalSpacing(8)

        lbl_min = QLabel(tr('dialog.sb_min', "Minimum:"), box_scale)
        self.edit_min = NumberLineEdit(box_scale, "-100.0", kind="float")
        grid_scale.addWidget(lbl_min, 0, 0)
        grid_scale.addWidget(self.edit_min, 0, 1)

        lbl_max = QLabel(tr('dialog.sb_max', "Maximum:"), box_scale)
        self.edit_max = NumberLineEdit(box_scale, "100.0", kind="float")
        grid_scale.addWidget(lbl_max, 1, 0)
        grid_scale.addWidget(self.edit_max, 1, 1)

        lbl_step = QLabel(tr('dialog.gauge_lbl_step', "Graduation / Step:"), box_scale)
        self.edit_step = NumberLineEdit(box_scale, "10.0", kind="float")
        grid_scale.addWidget(lbl_step, 2, 0)
        grid_scale.addWidget(self.edit_step, 2, 1)

        layout.addWidget(box_scale)
        layout.addStretch()

        # Đăng ký 3 ô số vào Save Guard (không bật Input Assistant - đây là ô số thuần).
        self.register_validation_target(self.edit_min)
        self.register_validation_target(self.edit_max)
        self.register_validation_target(self.edit_step)

    def load_properties(self, model: WidgetModel):
        self.edit_val.set_allowed_variables(
            self.get_exported_variables(),
            model_variables=self.get_all_model_variables()
        )
        self.edit_min.setText(str(model.get(ATTR_MIN, "-100.0")))
        self.edit_max.setText(str(model.get(ATTR_MAX, "100.0")))
        self.edit_step.setText(str(model.get(ATTR_TICKSTEP, "10.0")))
        self.edit_txt.setText(str(model.get(ATTR_GAUGE_TEXT, "")))

        val_term = model.get_string(ATTR_TERM_VALUE, "")
        if not val_term:
            val_term = str(model.get(ATTR_VALUE, "0.0"))
        self.edit_val.setText(val_term)

    def save_properties(self, model: WidgetModel):
        try:
            model.put(ATTR_MIN, float(self.edit_min.text().strip()))
        except ValueError:
            pass

        try:
            model.put(ATTR_MAX, float(self.edit_max.text().strip()))
        except ValueError:
            pass

        try:
            model.put(ATTR_TICKSTEP, float(self.edit_step.text().strip()))
        except ValueError:
            pass

        model.put(ATTR_GAUGE_TEXT, self.edit_txt.text().strip())

        val_str = self.edit_val.text().strip()
        if val_str:
            model.put(ATTR_TERM_VALUE, val_str)
            try:
                num_val = float(val_str)
                model.put(ATTR_VALUE, num_val)
            except ValueError:
                pass
        else:
            model.remove(ATTR_TERM_VALUE)

    def validate_all_inputs(self):
        """Save Guard + kiêm tra chĩo (min < max, step > 0).
        Trả về (is_valid, invalid_widget, error_message) theo contract.
        """
        ok, wid, msg = super().validate_all_inputs()
        if not ok:
            return ok, wid, msg
        problems = []
        first_wid = None
        ok_c, msg_c = check_min_lt_max(self.edit_min, self.edit_max)
        if not ok_c:
            problems.append(msg_c)
            first_wid = self.edit_min
        ok_c, msg_c = check_positive(self.edit_step)
        if not ok_c:
            problems.append(msg_c)
            first_wid = first_wid or self.edit_step
        if problems:
            return False, first_wid, "\n".join(problems)
        return True, None, ""
