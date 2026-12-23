"""
Ánh xạ từ DigitGaugeDialogSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình hiển thị cho đồng hồ đo điện tử DigitGaugeWidget.
Cho phép gán biến đo lường (valueterm) và số chữ số hiển thị trước/sau dấu phẩy.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QGridLayout, QLabel, QLineEdit, QGroupBox, QCheckBox
)
from gui.input.formula_line_edit import FormulaLineEdit
from gui.input.number_line_edit import NumberLineEdit, parse_number
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_TERM_VALUE, ATTR_VALUE, ATTR_DOTPOS, ATTR_DIGIT, TAB_DIGITS,
    ATTR_DIGIT_SHOW_PREFIX, ATTR_DIGIT_PREFIX,
)
from util.i18n import tr


class DigitGaugeDialogSheet(PropertyDialogSheet):
    """
    Tab cấu hình hiển thị số điện tử (Ánh xạ 1:1 từ DigitGaugeDialogSheet.java).
    Tiêu đề "Digits" (không dùng "Display") để không trùng tab Display màu.
    """
    def __init__(self, owner=None, title: str = TAB_DIGITS, parent=None):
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

        lbl_unit = QLabel(tr('dialog.lbl_unit', "Unit:"), box_val)
        self.edit_unit = QLineEdit(box_val)
        self.edit_unit.setPlaceholderText(tr('dialog.gauge_ph_unit', "e.g. m, cm, s, m/s (or leave empty)..."))
        grid_val.addWidget(lbl_unit, 1, 0)
        grid_val.addWidget(self.edit_unit, 1, 1)

        lbl_text = QLabel(tr('dialog.gauge_lbl_label_title', "Label / Title:"), box_val)
        self.edit_text = QLineEdit(box_val)
        self.edit_text.setPlaceholderText(tr('dialog.gauge_ph_label', "e.g. x, v, Time (or leave empty)..."))
        grid_val.addWidget(lbl_text, 2, 0)
        grid_val.addWidget(self.edit_text, 2, 1)

        self.chk_show_prefix = QCheckBox(
            tr('dialog.gauge_show_prefix', "Show prefix (e.g. x = ...)"), box_val
        )
        grid_val.addWidget(self.chk_show_prefix, 3, 0, 1, 2)

        lbl_prefix = QLabel(tr('dialog.gauge_lbl_prefix', "Prefix:"), box_val)
        self.edit_prefix = QLineEdit(box_val)
        self.edit_prefix.setPlaceholderText(tr('dialog.gauge_ph_prefix', "e.g. x = , v = , T = "))
        self.edit_prefix.setEnabled(False)
        grid_val.addWidget(lbl_prefix, 4, 0)
        grid_val.addWidget(self.edit_prefix, 4, 1)

        self._loaded_show_prefix = None
        self._loaded_prefix = None
        self.chk_show_prefix.toggled.connect(self._on_show_prefix_toggled)

        layout.addWidget(box_val)

        # Đăng ký input target
        self.register_input_target(self.edit_val)

        # 2. Khung Số chữ số hiển thị
        box_fmt = self.create_sub_panel(tr('dialog.gauge_grp_format', "Digit Format"))
        grid_fmt = QGridLayout(box_fmt)
        grid_fmt.setContentsMargins(12, 16, 12, 12)
        grid_fmt.setHorizontalSpacing(10)
        grid_fmt.setVerticalSpacing(8)

        lbl_pre = QLabel(tr('dialog.gauge_pre_decimal', "Pre-decimal places:"), box_fmt)
        self.edit_pre = NumberLineEdit(box_fmt, "3", kind="int", min_value=0, max_value=15, allow_negative=False)
        grid_fmt.addWidget(lbl_pre, 0, 0)
        grid_fmt.addWidget(self.edit_pre, 0, 1)

        lbl_post = QLabel(tr('dialog.gauge_post_decimal', "Post-decimal places:"), box_fmt)
        self.edit_post = NumberLineEdit(box_fmt, "2", kind="int", min_value=0, max_value=15, allow_negative=False)
        grid_fmt.addWidget(lbl_post, 1, 0)
        grid_fmt.addWidget(self.edit_post, 1, 1)

        layout.addWidget(box_fmt)
        layout.addStretch()

        # Đăng ký 2 ô decimal-place (int 0..15) vào Save Guard.
        self.register_validation_target(self.edit_pre)
        self.register_validation_target(self.edit_post)

    def load_properties(self, model: WidgetModel):
        self.edit_val.set_allowed_variables(
            self.get_exported_variables(),
            model_variables=self.get_all_model_variables()
        )
        dotpos = model.get_int(ATTR_DOTPOS, 3)
        digits = model.get_int(ATTR_DIGIT, 5)
        self.edit_pre.setText(str(dotpos))
        self.edit_post.setText(str(max(0, digits - dotpos)))

        val_term = model.get_string(ATTR_TERM_VALUE, "")
        if not val_term:
            widget = getattr(self.owner, "widget", None) if self.owner else None
            def_val = getattr(widget, "value", 0.0) if widget is not None else 0.0
            if any(k.lower() == ATTR_VALUE for k in getattr(model, "data", ())):
                val_term = str(model.get(ATTR_VALUE, def_val))
            else:
                val_term = str(def_val)
        self.edit_val.setText(val_term)

        self.edit_unit.setText(model.get_string("unit", ""))
        self.edit_text.setText(model.get_string("text", ""))

        self._loaded_show_prefix = model.get(ATTR_DIGIT_SHOW_PREFIX, None)
        self._loaded_prefix = model.get(ATTR_DIGIT_PREFIX, None)
        show_prefix = bool(model.get_bool(ATTR_DIGIT_SHOW_PREFIX, False))
        prefix_str = model.get_string(ATTR_DIGIT_PREFIX, "")
        self.chk_show_prefix.blockSignals(True)
        try:
            self.chk_show_prefix.setChecked(show_prefix)
        finally:
            self.chk_show_prefix.blockSignals(False)
        self.edit_prefix.setText(prefix_str)
        self.edit_prefix.setEnabled(show_prefix)

    def _on_show_prefix_toggled(self, checked: bool):
        self.edit_prefix.setEnabled(bool(checked))
        if checked and not self.edit_prefix.text():
            term = self.edit_val.text().strip()
            if term and parse_number(term, None) is None:
                self.edit_prefix.setText(f"{term} = ")
            else:
                self.edit_prefix.setText("x = ")

    def save_properties(self, model: WidgetModel):
        vorkomma = int(parse_number(self.edit_pre.text(), 3))
        vorkomma = max(1, vorkomma)
        nachkomma = int(parse_number(self.edit_post.text(), 2))
        nachkomma = max(0, nachkomma)

        model.put(ATTR_DOTPOS, vorkomma)
        model.put(ATTR_DIGIT, vorkomma + nachkomma)

        val_str = self.edit_val.text().strip()
        if val_str:
            model.put(ATTR_TERM_VALUE, val_str)
            num_val = parse_number(val_str, None)
            if num_val is not None:
                model.put(ATTR_VALUE, num_val)
        else:
            model.remove(ATTR_TERM_VALUE)

        unit_str = self.edit_unit.text().strip()
        model.put("unit", unit_str)

        text_str = self.edit_text.text().strip()
        model.put("text", text_str)

        show_prefix = bool(self.chk_show_prefix.isChecked())
        # Giữ nguyên khoảng trắng cuối (vd "x = ") để người dùng tuỳ chỉnh khoảng cách trước số.
        prefix_str = self.edit_prefix.text()
        if self._loaded_show_prefix is not None or show_prefix:
            model.put(ATTR_DIGIT_SHOW_PREFIX, 1 if show_prefix else 0)
        if self._loaded_prefix is not None or prefix_str:
            model.put(ATTR_DIGIT_PREFIX, prefix_str)

        target_widget = getattr(self.owner, "widget", None) if self.owner else None
        if target_widget:
            target_widget.unit = unit_str
            target_widget.show_prefix = show_prefix
            target_widget.prefix = prefix_str
            target_widget.update()
