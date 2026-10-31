"""
Tab "Clock" cho ClockWidget (ánh xạ tab P2/Clock của PAKMA 2002: tsUhr).

PAKMA 2002 (feigen.dfm) chỉ có 2 ô trong tab này:
  - "&Linked to:"         -> cboUhrGekoppeltAn (chọn biến từ danh sách)
  - "&Full circle equals: -> eUhrVollkreis    (mặc định 60.000)
Kim đồng hồ lệch một vòng khi biến đạt "full circle".

PyPAKMA dùng lại cơ chế `valueterm` của các đồng hồ đo: ô "Linked to" ghi vào
ATTR_TERM_VALUE, mỗi bước mô phỏng Widget.evaluate() gọi set_value() và kim
quay theo giá trị biến. Để trống ô này thì đồng hồ chạy theo thời gian thực
(hoặc theo giờ cố định trong nhóm "Fixed time").
"""
from PyQt6.QtWidgets import (
    QGridLayout, QLabel, QCheckBox
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.formula_line_edit import FormulaLineEdit
from gui.input.number_line_edit import NumberLineEdit, parse_number
from model.widget_model import WidgetModel
from util.constants import (
    TAB_CLOCK,
    ATTR_TERM_VALUE, ATTR_SHOW_SECONDS, ATTR_CLOCK_HOUR, ATTR_CLOCK_MINUTE,
    ATTR_CLOCK_FULL_CIRCLE, CLOCK_FULL_CIRCLE,
)
from util.i18n import tr
from util.math_util import format_number


class ClockSheet(PropertyDialogSheet):
    """
    Tab thuộc tính đồng hồ kim (PAKMA 2002: tsUhr - "P2/Clock").
    """
    def __init__(self, owner=None, title: str = TAB_CLOCK, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QGridLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setHorizontalSpacing(10)
        layout.setVerticalSpacing(8)

        box_link = self.create_sub_panel(tr("sheets.clock_link_group", "Clock"))
        grid_link = QGridLayout(box_link)
        grid_link.setContentsMargins(12, 16, 12, 12)
        grid_link.setHorizontalSpacing(10)
        grid_link.setVerticalSpacing(8)

        lbl_link = QLabel(tr("sheets.clock_linked_to", "Linked to:"), box_link)
        self.edit_link = FormulaLineEdit(box_link, scope="animation")
        self.edit_link.setPlaceholderText(
            tr("sheets.ph_clock_linked_to", "Variable or expression (empty = system time)"))
        self.register_input_target(self.edit_link)
        grid_link.addWidget(lbl_link, 0, 0)
        grid_link.addWidget(self.edit_link, 0, 1)

        lbl_full = QLabel(tr("sheets.clock_full_circle", "Full circle equals:"), box_link)
        self.edit_full = NumberLineEdit(
            box_link, text=format_number(CLOCK_FULL_CIRCLE), kind="float", min_value=1e-9)
        self.edit_full.setToolTip(
            tr("sheets.tip_clock_full_circle",
               "Value that turns the hand one full round (default 60)"))
        self.register_validation_target(self.edit_full)
        grid_link.addWidget(lbl_full, 1, 0)
        grid_link.addWidget(self.edit_full, 1, 1)

        self.chk_seconds = QCheckBox(
            tr("sheets.clock_show_seconds", "Show second hand"), box_link)
        grid_link.addWidget(self.chk_seconds, 2, 0, 1, 2)

        layout.addWidget(box_link, 0, 0)

        box_time = self.create_sub_panel(tr("sheets.clock_fixed_time", "Fixed time"))
        grid_time = QGridLayout(box_time)
        grid_time.setContentsMargins(12, 16, 12, 12)
        grid_time.setHorizontalSpacing(10)
        grid_time.setVerticalSpacing(8)

        lbl_hour = QLabel(tr("sheets.clock_hour", "Hour:"), box_time)
        self.edit_hour = NumberLineEdit(
            box_time, kind="int", allow_empty=True, min_value=0, max_value=23)
        self.edit_hour.setPlaceholderText(tr("sheets.ph_clock_time", "Empty = system time"))
        self.register_validation_target(self.edit_hour)
        grid_time.addWidget(lbl_hour, 0, 0)
        grid_time.addWidget(self.edit_hour, 0, 1)

        lbl_minute = QLabel(tr("sheets.clock_minute", "Minute:"), box_time)
        self.edit_minute = NumberLineEdit(
            box_time, kind="int", allow_empty=True, min_value=0, max_value=59)
        self.edit_minute.setPlaceholderText(tr("sheets.ph_clock_time", "Empty = system time"))
        self.register_validation_target(self.edit_minute)
        grid_time.addWidget(lbl_minute, 1, 0)
        grid_time.addWidget(self.edit_minute, 1, 1)

        layout.addWidget(box_time, 1, 0)
        layout.setRowStretch(2, 1)

    # ------------------------------------------------------------------
    # Nạp / lưu
    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        self.edit_link.set_allowed_variables(
            self.get_exported_variables(),
            model_variables=self.get_all_model_variables()
        )
        self.edit_link.setText(model.get_string(ATTR_TERM_VALUE, ""))
        self.edit_full.setText(
            format_number(model.get_double(ATTR_CLOCK_FULL_CIRCLE, CLOCK_FULL_CIRCLE)))
        self.chk_seconds.setChecked(bool(model.get_int(ATTR_SHOW_SECONDS, 1)))

        hour = model.get(ATTR_CLOCK_HOUR, None)
        minute = model.get(ATTR_CLOCK_MINUTE, None)
        self.edit_hour.setText("" if hour in (None, "") else str(int(float(hour))))
        self.edit_minute.setText("" if minute in (None, "") else str(int(float(minute))))

    def save_properties(self, model: WidgetModel):
        link = self.edit_link.text().strip()
        if link:
            model.put(ATTR_TERM_VALUE, link)
        else:
            model.remove(ATTR_TERM_VALUE)

        full = parse_number(self.edit_full.text(), None)
        if full is not None and full > 0:
            model.put(ATTR_CLOCK_FULL_CIRCLE, full)

        model.put(ATTR_SHOW_SECONDS, 1 if self.chk_seconds.isChecked() else 0)

        hour = parse_number(self.edit_hour.text(), None)
        if hour is None:
            model.remove(ATTR_CLOCK_HOUR)
        else:
            model.put(ATTR_CLOCK_HOUR, int(hour) % 24)

        minute = parse_number(self.edit_minute.text(), None)
        if minute is None:
            model.remove(ATTR_CLOCK_MINUTE)
        else:
            model.put(ATTR_CLOCK_MINUTE, int(minute) % 60)
