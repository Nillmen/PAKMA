"""
Ánh xạ từ ScrollBarDialogSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Dải giá trị (Min, Max, Increment), Định dạng số (Number format / rangeformat)
và các Nhãn hiển thị cho ScrollbarWidget.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit, QCheckBox, QComboBox
)
from gui.dlg import format_pane
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.number_line_edit import (
    NumberLineEdit, check_min_lt_max, check_positive, parse_number
)
from model.widget_model import WidgetModel
from util.constants import (
    TAB_SCROLLBAR_RANGE,
    ATTR_SB_MIN, ATTR_SB_MAX, ATTR_SB_INC,
    ATTR_SB_MIN_LABEL, ATTR_SB_MAX_LABEL, ATTR_SB_VALUE_LABEL,
    ATTR_SB_MIN_LABEL_PRE, ATTR_SB_MIN_LABEL_POST,
    ATTR_SB_MAX_LABEL_PRE, ATTR_SB_MAX_LABEL_POST,
    ATTR_SB_VALUE_LABEL_PRE, ATTR_SB_VALUE_LABEL_POST,
    ATTR_SB_RANGE_FORMAT, ATTR_VALUE, ATTR_TARGET_VAR,
)
from util.i18n import tr
from util.math_util import format_number


class ScrollBarDialogSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Thanh trượt Scrollbar (Ánh xạ 1:1 từ ScrollBarDialogSheet.java).
    Quản lý Minimum, Maximum, Increment, Định dạng số (Number format) và 3 nhóm nhãn tiền tố/hậu tố.
    """
    # TextFormatPane.java:formats (2 muc dau "default"/"custom" dich rieng)
    FORMAT_PRESETS = format_pane.FORMAT_PRESETS

    def __init__(self, owner=None, title: str = TAB_SCROLLBAR_RANGE, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # 1. Khung Dải giá trị (Range: Min, Max, Inc, Number Format)
        box_range = self.create_sub_panel(tr('dialog.sb_grp_range', "Value Range"))
        grid_range = QGridLayout(box_range)
        grid_range.setContentsMargins(12, 16, 12, 12)
        grid_range.setHorizontalSpacing(10)
        grid_range.setVerticalSpacing(8)

        lbl_min = QLabel(tr('dialog.sb_min', "Minimum:"), box_range)
        self.edit_min = NumberLineEdit(box_range, "", kind="float", allow_empty=True)
        self.edit_min.setPlaceholderText("0.0")
        grid_range.addWidget(lbl_min, 0, 0)
        grid_range.addWidget(self.edit_min, 0, 1)

        lbl_max = QLabel(tr('dialog.sb_max', "Maximum:"), box_range)
        self.edit_max = NumberLineEdit(box_range, "", kind="float", allow_empty=True)
        self.edit_max.setPlaceholderText("100.0")
        grid_range.addWidget(lbl_max, 1, 0)
        grid_range.addWidget(self.edit_max, 1, 1)

        lbl_inc = QLabel(tr('dialog.sb_inc', "Increment:"), box_range)
        self.edit_inc = NumberLineEdit(box_range, "", kind="float", allow_empty=True)
        self.edit_inc.setPlaceholderText("1.0")
        grid_range.addWidget(lbl_inc, 2, 0)
        grid_range.addWidget(self.edit_inc, 2, 1)

        lbl_fmt = QLabel(tr('dialog.sb_range_format', "Number format:"), box_range)
        h_fmt = QHBoxLayout()
        h_fmt.setSpacing(8)
        self.combo_fmt = QComboBox(box_range)
        self.combo_fmt.addItem(tr('dialog.format_default', "default"))
        self.combo_fmt.addItem(tr('dialog.format_custom', "custom"))
        self.combo_fmt.addItems(list(self.FORMAT_PRESETS))
        self.edit_fmt = QLineEdit(box_range)
        self.edit_fmt.setPlaceholderText(tr('dialog.sb_ph_pattern', "Pattern (e.g. 0.##)"))
        self.edit_fmt.setEnabled(False)
        self.combo_fmt.currentIndexChanged.connect(self._on_format_changed)
        h_fmt.addWidget(self.combo_fmt)
        h_fmt.addWidget(self.edit_fmt)
        grid_range.addWidget(lbl_fmt, 3, 0)
        grid_range.addLayout(h_fmt, 3, 1)

        lbl_init_val = QLabel(tr('sheets.sb_initial_value', "Initial value:"), box_range)
        self.edit_value = NumberLineEdit(box_range, "", kind="float", allow_empty=True)
        self.edit_value.setPlaceholderText("0.0")
        grid_range.addWidget(lbl_init_val, 4, 0)
        grid_range.addWidget(self.edit_value, 4, 1)

        lbl_target = QLabel(tr('sheets.sb_target_var', "Target variable:"), box_range)
        self.edit_target = QLineEdit(box_range)
        self.edit_target.setPlaceholderText(tr('sheets.sb_ph_target_var', "Optional variable name"))
        grid_range.addWidget(lbl_target, 5, 0)
        grid_range.addWidget(self.edit_target, 5, 1)

        layout.addWidget(box_range)

        # 2. Khung Nhãn hiển thị (Labels: Minimum, Maximum, Value)
        box_labels = self.create_sub_panel(tr('dialog.sb_grp_labels', "Display Labels"))
        grid_lbl = QGridLayout(box_labels)
        grid_lbl.setContentsMargins(12, 16, 12, 12)
        grid_lbl.setHorizontalSpacing(8)
        grid_lbl.setVerticalSpacing(8)

        # Dòng 0: Minimum
        self.chk_min = QCheckBox(tr('dialog.sb_chk_min', "Minimum"), box_labels)
        grid_lbl.addWidget(self.chk_min, 0, 0)
        grid_lbl.addWidget(QLabel(tr('dialog.sb_prefix', "Prefix:"), box_labels), 0, 1)
        self.edit_min_pre = QLineEdit(box_labels)
        grid_lbl.addWidget(self.edit_min_pre, 0, 2)
        grid_lbl.addWidget(QLabel(tr('dialog.sb_suffix', "Suffix:"), box_labels), 0, 3)
        self.edit_min_post = QLineEdit(box_labels)
        grid_lbl.addWidget(self.edit_min_post, 0, 4)

        # Dòng 1: Maximum
        self.chk_max = QCheckBox(tr('dialog.sb_chk_max', "Maximum"), box_labels)
        grid_lbl.addWidget(self.chk_max, 1, 0)
        grid_lbl.addWidget(QLabel(tr('dialog.sb_prefix', "Prefix:"), box_labels), 1, 1)
        self.edit_max_pre = QLineEdit(box_labels)
        grid_lbl.addWidget(self.edit_max_pre, 1, 2)
        grid_lbl.addWidget(QLabel(tr('dialog.sb_suffix', "Suffix:"), box_labels), 1, 3)
        self.edit_max_post = QLineEdit(box_labels)
        grid_lbl.addWidget(self.edit_max_post, 1, 4)

        # Dòng 2: Value
        self.chk_val = QCheckBox(tr('dialog.sb_chk_value', "Value"), box_labels)
        grid_lbl.addWidget(self.chk_val, 2, 0)
        grid_lbl.addWidget(QLabel(tr('dialog.sb_prefix', "Prefix:"), box_labels), 2, 1)
        self.edit_val_pre = QLineEdit(box_labels)
        grid_lbl.addWidget(self.edit_val_pre, 2, 2)
        grid_lbl.addWidget(QLabel(tr('dialog.sb_suffix', "Suffix:"), box_labels), 2, 3)
        self.edit_val_post = QLineEdit(box_labels)
        grid_lbl.addWidget(self.edit_val_post, 2, 4)

        layout.addWidget(box_labels)
        layout.addStretch()

        # Đăng ký 4 ô số vào Save Guard (không bật IA - đây là ô số thuần).
        self.register_validation_target(self.edit_min)
        self.register_validation_target(self.edit_max)
        self.register_validation_target(self.edit_inc)
        self.register_validation_target(self.edit_value)

    def _on_format_changed(self, index: int):
        if index == 0:
            self.edit_fmt.setText("")
            self.edit_fmt.setEnabled(False)
        elif index == 1:
            self.edit_fmt.setEnabled(True)
        else:
            self.edit_fmt.setText(self.combo_fmt.currentText())
            self.edit_fmt.setEnabled(False)

    def load_properties(self, model: WidgetModel):
        self.edit_min.setText(str(model.get_double(ATTR_SB_MIN, 0.0)))
        self.edit_max.setText(str(model.get_double(ATTR_SB_MAX, 100.0)))
        self.edit_inc.setText(str(model.get_double(ATTR_SB_INC, 1.0)))
        self.edit_value.setText(format_number(model.get_double(ATTR_VALUE, model.get_double(ATTR_SB_MIN, 0.0))))
        self.edit_target.setText(model.get_string(ATTR_TARGET_VAR, ""))

        fmt = model.get_string(ATTR_SB_RANGE_FORMAT, "")
        if not fmt:
            self.combo_fmt.setCurrentIndex(0)
            self.edit_fmt.setText("")
            self.edit_fmt.setEnabled(False)
        else:
            idx = self.combo_fmt.findText(fmt)
            if idx > 1:
                self.combo_fmt.setCurrentIndex(idx)
                self.edit_fmt.setText(fmt)
                self.edit_fmt.setEnabled(False)
            else:
                self.combo_fmt.setCurrentIndex(1)
                self.edit_fmt.setText(fmt)
                self.edit_fmt.setEnabled(True)

        self.chk_min.setChecked(model.get_bool(ATTR_SB_MIN_LABEL, False))
        self.chk_max.setChecked(model.get_bool(ATTR_SB_MAX_LABEL, False))
        self.chk_val.setChecked(model.get_bool(ATTR_SB_VALUE_LABEL, False))

        self.edit_min_pre.setText(model.get_string(ATTR_SB_MIN_LABEL_PRE, ""))
        self.edit_min_post.setText(model.get_string(ATTR_SB_MIN_LABEL_POST, ""))
        self.edit_max_pre.setText(model.get_string(ATTR_SB_MAX_LABEL_PRE, ""))
        self.edit_max_post.setText(model.get_string(ATTR_SB_MAX_LABEL_POST, ""))
        self.edit_val_pre.setText(model.get_string(ATTR_SB_VALUE_LABEL_PRE, ""))
        self.edit_val_post.setText(model.get_string(ATTR_SB_VALUE_LABEL_POST, ""))

    def save_properties(self, model: WidgetModel):
        val_min = parse_number(self.edit_min.text(), 0.0)
        val_max = parse_number(self.edit_max.text(), 100.0)
        val_inc = parse_number(self.edit_inc.text(), 1.0)

        # Chuẩn hóa min < max và inc > 0 theo ScrollBarDialogSheet.java
        if val_min == val_max:
            val_max = val_min + 10.0
        elif val_min > val_max:
            val_min, val_max = val_max, val_min

        val_inc = abs(val_inc)
        if val_inc == 0.0 or val_inc > (val_max - val_min):
            val_inc = (val_max - val_min) / 10.0

        model.put(ATTR_SB_MIN, val_min)
        model.put(ATTR_SB_MAX, val_max)
        model.put(ATTR_SB_INC, val_inc)

        raw_val = parse_number(self.edit_value.text(), None)
        if raw_val is not None:
            clamped = max(val_min, min(val_max, raw_val))
            if val_inc > 0:
                steps = round((clamped - val_min) / val_inc)
                clamped = max(val_min, min(val_max, val_min + steps * val_inc))
            model.put(ATTR_VALUE, clamped)

        target_var = self.edit_target.text().strip()
        if target_var:
            model.put(ATTR_TARGET_VAR, target_var)
        else:
            model.remove(ATTR_TARGET_VAR)

        fmt_text = self.edit_fmt.text().strip()
        if self.combo_fmt.currentIndex() == 0 or not fmt_text:
            model.remove(ATTR_SB_RANGE_FORMAT)
        else:
            model.put(ATTR_SB_RANGE_FORMAT, fmt_text)

        model.put(ATTR_SB_MIN_LABEL, self.chk_min.isChecked())
        model.put(ATTR_SB_MAX_LABEL, self.chk_max.isChecked())
        model.put(ATTR_SB_VALUE_LABEL, self.chk_val.isChecked())

        model.put(ATTR_SB_MIN_LABEL_PRE, self.edit_min_pre.text())
        model.put(ATTR_SB_MIN_LABEL_POST, self.edit_min_post.text())
        model.put(ATTR_SB_MAX_LABEL_PRE, self.edit_max_pre.text())
        model.put(ATTR_SB_MAX_LABEL_POST, self.edit_max_post.text())
        model.put(ATTR_SB_VALUE_LABEL_PRE, self.edit_val_pre.text())
        model.put(ATTR_SB_VALUE_LABEL_POST, self.edit_val_post.text())

    def validate_all_inputs(self):
        """Save Guard + kiêm tra chĩo (min < max, inc > 0)."""
        ok, wid, msg = super().validate_all_inputs()
        if not ok:
            return ok, wid, msg
        problems = []
        first_wid = None
        ok_c, msg_c = check_min_lt_max(self.edit_min, self.edit_max)
        if not ok_c:
            problems.append(msg_c)
            first_wid = self.edit_min
        ok_c, msg_c = check_positive(self.edit_inc)
        if not ok_c:
            problems.append(msg_c)
            first_wid = first_wid or self.edit_inc
        if problems:
            return False, first_wid, "\n".join(problems)
        return True, None, ""
