"""
Ánh xạ từ ScaledGaugeDialogSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình cho các đồng hồ có thang đo (AnalogGaugeWidget, ThermometerWidget, LinearGaugeWidget).
Cho phép gán biến đo lường (valueterm), thang chia min/max, bước chia vạch (tick spacing)
và khoảng cách giữa hai vạch có số (tick ratio).
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QGridLayout, QLabel, QLineEdit, QGroupBox
)
from gui.input.formula_line_edit import FormulaLineEdit
from gui.input.number_line_edit import (
    NumberLineEdit, check_min_lt_max, check_positive, parse_number
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_TERM_VALUE, ATTR_VALUE,
    ATTR_MIN, ATTR_MAX, ATTR_TICKSTEP, ATTR_TICKRATIO, ATTR_GAUGE_TEXT,
    ANALOG_DEFAULT_MAJOR_TICKS,
)
from util.i18n import tr
from util.math_util import format_number
from util.scale_ticks import nice_step


class ScaledGaugeDialogSheet(PropertyDialogSheet):
    """
    Tab cấu hình thang đo đồng hồ (Ánh xạ 1:1 từ ScaledGaugeDialogSheet.java).
    """
    def __init__(self, owner=None, title: str = "Scale", parent=None):
        super().__init__(owner=owner, title=title, parent=parent)
        # Giá trị "Spacing" nạp từ model (xem _current_ratio) - để chỉ ghi lại
        # khi người dùng thật sự đổi.
        self._ratio_hien_tai = ANALOG_DEFAULT_MAJOR_TICKS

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

        # JPAKMA tách làm hai ô: "Graduation" = bước vạch nhỏ (tickstep),
        # "Spacing" = số vạch nhỏ giữa hai vạch có số (tickratio, Beschriftungsabstand).
        lbl_spacing = QLabel(tr('dialog.gauge_lbl_spacing', "Spacing (ticks):"), box_scale)
        self.edit_spacing = NumberLineEdit(box_scale, str(ANALOG_DEFAULT_MAJOR_TICKS),
                                           kind="int", min_value=1)
        self.edit_spacing.setPlaceholderText(tr('dialog.gauge_ph_spacing',
                                                "Small ticks between two labels"))
        grid_scale.addWidget(lbl_spacing, 3, 0)
        grid_scale.addWidget(self.edit_spacing, 3, 1)

        layout.addWidget(box_scale)
        layout.addStretch()

        # Đăng ký 4 ô số vào Save Guard (không bật Input Assistant - đây là ô số thuần).
        self.register_validation_target(self.edit_min)
        self.register_validation_target(self.edit_max)
        self.register_validation_target(self.edit_step)
        self.register_validation_target(self.edit_spacing)

    def _current_ratio(self, model: WidgetModel) -> int:
        """Giá trị "Spacing" đang có hiệu lực với đồng hồ này.

        Thứ tự ưu tiên giống AbstractGauge.sync: `tickratio` (tên của JPAKMA) ->
        `majorTicks` (PyPAKMA cũ ghi cho Linear gauge) -> mặc định của chính
        widget. Nhờ hộp thoại chỉ ghi khoá mới khi người dùng thực sự đổi, tệp
        .pap cũ giữ nguyên số vạch có số.
        """
        for key in (ATTR_TICKRATIO, "majorTicks"):
            if model.contains(key):
                try:
                    value = int(float(model.get(key)))
                except (TypeError, ValueError):
                    break
                if value > 0:
                    return value
        widget = getattr(self.owner, "widget", None)
        return int(getattr(widget, "major_ticks", ANALOG_DEFAULT_MAJOR_TICKS))

    def load_properties(self, model: WidgetModel):
        self.edit_val.set_allowed_variables(
            self.get_exported_variables(),
            model_variables=self.get_all_model_variables()
        )
        widget = getattr(self.owner, "widget", None) if self.owner else None
        def_min = getattr(widget, "min_val", -100.0) if widget is not None else -100.0
        def_max = getattr(widget, "max_val", 100.0) if widget is not None else 100.0
        def_step = getattr(widget, "tick_spacing", 10.0) if widget is not None else 10.0
        def_val = getattr(widget, "value", 0.0) if widget is not None else 0.0

        self.edit_min.setText(str(model.get(ATTR_MIN, def_min)))
        self.edit_max.setText(str(model.get(ATTR_MAX, def_max)))
        self.edit_step.setText(str(model.get(ATTR_TICKSTEP, def_step)))
        self._step_hien_tai = parse_number(self.edit_step.text(), def_step)
        self._ratio_hien_tai = self._current_ratio(model)
        self.edit_spacing.setText(str(self._ratio_hien_tai))

        raw_txt = str(model.get(ATTR_GAUGE_TEXT, "") or "")
        has_unit_key = "unit" in getattr(model, "data", {})
        raw_unit = str(model.get("unit", "") or "") if has_unit_key else ""
        self._loaded_unit_only = (not raw_txt) and has_unit_key
        self.edit_txt.setText(raw_txt if raw_txt else raw_unit)

        val_term = model.get_string(ATTR_TERM_VALUE, "")
        if not val_term:
            if any(k.lower() == ATTR_VALUE for k in getattr(model, "data", ())):
                val_term = str(model.get(ATTR_VALUE, def_val))
            else:
                val_term = str(def_val)
        self.edit_val.setText(val_term)

    def save_properties(self, model: WidgetModel):
        v_min = parse_number(self.edit_min.text(), None)
        if v_min is not None:
            model.put(ATTR_MIN, v_min)

        v_max = parse_number(self.edit_max.text(), None)
        if v_max is not None:
            model.put(ATTR_MAX, v_max)

        v_step = parse_number(self.edit_step.text(), None)
        if v_step is not None:
            # Nếu người dùng thu hẹp dải min..max mà không tự sửa ô Graduation và
            # bước vạch cũ lớn hơn toàn bộ dải mới, tự co về bước đẹp vừa khung.
            old_step = getattr(self, "_step_hien_tai", None)
            step_unchanged = (old_step is not None and abs(v_step - old_step) <= 1e-12)
            if (step_unchanged and v_min is not None and v_max is not None
                    and v_max > v_min and v_step > (v_max - v_min) * (1.0 + 1e-9)):
                v_step = nice_step((v_max - v_min) / 10.0)
                self.edit_step.setText(format_number(v_step))
            model.put(ATTR_TICKSTEP, v_step)
            self._step_hien_tai = v_step

        # Chỉ ghi khi người dùng đổi so với giá trị đang có hiệu lực: tệp cũ
        # không bị thêm khoá tickratio, ảnh của đồng hồ vì vậy không đổi.
        v_ratio = parse_number(self.edit_spacing.text(), None)
        if (v_ratio is not None and int(v_ratio) > 0
                and v_ratio != getattr(self, "_ratio_hien_tai", v_ratio)):
            model.put(ATTR_TICKRATIO, int(v_ratio))

        txt = self.edit_txt.text().strip()
        if getattr(self, "_loaded_unit_only", False):
            model.put("unit", txt)
            model.remove(ATTR_GAUGE_TEXT)
        else:
            model.put(ATTR_GAUGE_TEXT, txt)

        val_str = self.edit_val.text().strip()
        if val_str:
            model.put(ATTR_TERM_VALUE, val_str)
            num_val = parse_number(val_str, None)
            if num_val is not None:
                model.put(ATTR_VALUE, num_val)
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
