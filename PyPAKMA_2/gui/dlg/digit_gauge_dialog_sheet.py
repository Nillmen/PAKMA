"""
Ánh xạ từ DigitGaugeDialogSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình hiển thị cho đồng hồ đo điện tử DigitGaugeWidget.
Cho phép gán biến đo lường (valueterm) và số chữ số hiển thị trước/sau dấu phẩy.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QGridLayout, QLabel, QLineEdit, QGroupBox
)
from gui.dlg.formula_line_edit import FormulaLineEdit
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_TERM_VALUE, ATTR_VALUE
)

ATTR_DOTPOS = "dotpos"
ATTR_DIGIT = "digits"


class DigitGaugeDialogSheet(PropertyDialogSheet):
    """
    Tab cấu hình hiển thị số điện tử (Ánh xạ 1:1 từ DigitGaugeDialogSheet.java).
    """
    def __init__(self, owner=None, title: str = "Display", parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # 1. Khung Biến đo lường / Công thức
        box_val = self.create_sub_panel("Measurement (Giá trị đo)")
        grid_val = QGridLayout(box_val)
        grid_val.setContentsMargins(12, 16, 12, 12)
        grid_val.setHorizontalSpacing(10)
        grid_val.setVerticalSpacing(8)

        lbl_val = QLabel("Measurement / Term:", box_val)
        self.edit_val = FormulaLineEdit(box_val, scope="animation")
        self.edit_val.setPlaceholderText("Tên biến hoặc biểu thức (vd: x, v, a*2...)")
        grid_val.addWidget(lbl_val, 0, 0)
        grid_val.addWidget(self.edit_val, 0, 1)

        lbl_unit = QLabel("Unit (Đơn vị):", box_val)
        self.edit_unit = QLineEdit(box_val)
        self.edit_unit.setPlaceholderText("vd: m, cm, s, m/s (hoặc để trống)...")
        grid_val.addWidget(lbl_unit, 1, 0)
        grid_val.addWidget(self.edit_unit, 1, 1)

        lbl_text = QLabel("Label / Title (Nhãn):", box_val)
        self.edit_text = QLineEdit(box_val)
        self.edit_text.setPlaceholderText("vd: x, v, Time (hoặc để trống)...")
        grid_val.addWidget(lbl_text, 2, 0)
        grid_val.addWidget(self.edit_text, 2, 1)

        layout.addWidget(box_val)

        # Đăng ký input target
        self.register_input_target(self.edit_val)

        # 2. Khung Số chữ số hiển thị
        box_fmt = self.create_sub_panel("Format (Định dạng chữ số)")
        grid_fmt = QGridLayout(box_fmt)
        grid_fmt.setContentsMargins(12, 16, 12, 12)
        grid_fmt.setHorizontalSpacing(10)
        grid_fmt.setVerticalSpacing(8)

        lbl_pre = QLabel("Pre-decimal places:", box_fmt)
        self.edit_pre = QLineEdit("3", box_fmt)
        grid_fmt.addWidget(lbl_pre, 0, 0)
        grid_fmt.addWidget(self.edit_pre, 0, 1)

        lbl_post = QLabel("Post-decimal places:", box_fmt)
        self.edit_post = QLineEdit("2", box_fmt)
        grid_fmt.addWidget(lbl_post, 1, 0)
        grid_fmt.addWidget(self.edit_post, 1, 1)

        layout.addWidget(box_fmt)
        layout.addStretch()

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
            val_term = str(model.get(ATTR_VALUE, "0.0"))
        self.edit_val.setText(val_term)

        self.edit_unit.setText(model.get_string("unit", ""))
        self.edit_text.setText(model.get_string("text", ""))

    def save_properties(self, model: WidgetModel):
        try:
            vorkomma = max(1, int(self.edit_pre.text().strip()))
        except ValueError:
            vorkomma = 3

        try:
            nachkomma = max(0, int(self.edit_post.text().strip()))
        except ValueError:
            nachkomma = 2

        model.put(ATTR_DOTPOS, vorkomma)
        model.put(ATTR_DIGIT, vorkomma + nachkomma)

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

        unit_str = self.edit_unit.text().strip()
        model.put("unit", unit_str)

        text_str = self.edit_text.text().strip()
        model.put("text", text_str)

        target_widget = getattr(self.owner, "widget", None) if self.owner else None
        if target_widget:
            target_widget.unit = unit_str
            target_widget.update()
