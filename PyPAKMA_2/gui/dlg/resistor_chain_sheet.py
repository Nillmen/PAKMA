"""
Tab thuộc tính bổ sung cho linh kiện PAKMA Borland Delphi 5.0:
  pakconst.pas: zWiderstandskette (id 4) / Rechteckkette -> TResistorChain
Cấu hình bề rộng ô và số ô mắc nối tiếp (dùng chung khuôn SpringSheet).
"""
from PyQt6.QtWidgets import QGridLayout, QLabel

from gui.dlg.fusspunkt_sheet import FusspunktSheet
from gui.input.number_line_edit import NumberLineEdit, parse_number
from gui.input.formula_line_edit import FormulaLineEdit
from model.widget_model import WidgetModel
from util.constants import (
    LBL_MORE_PROPERTIES, LBL_SEGMENTS, ATTR_BREADTH, ATTR_COUNT,
    RESISTOR_CHAIN_BREADTH, RESISTOR_CHAIN_COUNT,
    RESISTOR_CHAIN_MIN_COUNT, RESISTOR_CHAIN_MAX_COUNT,
    ATTR_CHAIN_FACTOR_LENGTH, RESISTOR_CHAIN_FACTOR_LENGTH,
    RESISTOR_CHAIN_FACTOR_MIN, RESISTOR_CHAIN_FACTOR_MAX,
    ATTR_BORDER, RESISTOR_CHAIN_BORDER_WIDTH, ATTR_TERM_VALUE,
)
from util.i18n import tr
from util.math_util import format_number


class ResistorChainSheet(FusspunktSheet):
    """
    Tab thuộc tính dây điện trở (N ô vuông nối tiếp).
    Kế thừa FusspunktSheet để có sẵn điểm gốc / điểm ngọn của đối tượng 2 đầu.
    """
    def __init__(self, owner=None, title: str = None, parent=None):
        if title is None:
            title = tr("sheets.resistor_chain", "Resistor chain")
        super().__init__(owner=owner, title=title, parent=parent,
                         start_point_enabled=False)
        # Ẩn ô 'bề rộng đuôi' của FusspunktSheet - không có nghĩa với kết cấu này.
        if hasattr(self, "lbl_breadth"):
            self.lbl_breadth.setVisible(False)
        if hasattr(self, "edit_breadth_tail"):
            self.edit_breadth_tail.setVisible(False)

        box_more = self.create_sub_panel(tr("dialog.lbl_more_properties", LBL_MORE_PROPERTIES))
        grid = QGridLayout(box_more)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        lbl_b = QLabel(tr("sheets.chain_rect_width", "Rectangle width"), box_more)
        self.edit_breadth = NumberLineEdit(box_more, kind="float", allow_empty=True, min_value=0.0)
        self.edit_breadth.setPlaceholderText(tr("sheets.ph_chain_rect_width", "Width (0 = auto)"))
        self.register_validation_target(self.edit_breadth)
        grid.addWidget(lbl_b, 0, 0)
        grid.addWidget(self.edit_breadth, 0, 1)

        lbl_c = QLabel(tr("sheets.chain_count", LBL_SEGMENTS), box_more)
        # 0.9.0: cho phép hằng số HOẶC tên biến/công thức (PAKMA w_anzahlbez).
        # FormulaLineEdit scope="animation" cho go @ de goi y bien va kiem tra
        # bieu thuc; so duoc tinh lai moi buoc mo phong qua valueterm/set_value.
        self.edit_count = FormulaLineEdit(box_more, scope="animation")
        self.edit_count.setPlaceholderText(
            tr("sheets.ph_chain_count", "Number of boxes (e.g. 4) or a variable"))
        self.register_input_target(self.edit_count)
        grid.addWidget(lbl_c, 1, 0)
        grid.addWidget(self.edit_count, 1, 1)

        # PAKMA tsrechteckkette: 2 ô còn lại của tab "Rectangle"
        lbl_f = QLabel(tr("sheets.chain_factor_length", "Factor of rectangle length"), box_more)
        self.edit_factor = NumberLineEdit(box_more, kind="float", allow_empty=True,
                                          min_value=RESISTOR_CHAIN_FACTOR_MIN,
                                          max_value=RESISTOR_CHAIN_FACTOR_MAX)
        self.edit_factor.setPlaceholderText(tr("sheets.ph_chain_factor_length", "0 … 1.5 (e.g. 1)"))
        self.register_validation_target(self.edit_factor)
        grid.addWidget(lbl_f, 2, 0)
        grid.addWidget(self.edit_factor, 2, 1)

        lbl_lw = QLabel(tr("sheets.chain_line_width", "Line width"), box_more)
        self.edit_line_width = NumberLineEdit(box_more, kind="float", allow_empty=True, min_value=0.0)
        self.edit_line_width.setPlaceholderText(tr("sheets.ph_chain_line_width", "Width (0 = auto)"))
        self.register_validation_target(self.edit_line_width)
        grid.addWidget(lbl_lw, 3, 0)
        grid.addWidget(self.edit_line_width, 3, 1)

        self.main_layout.insertWidget(self.main_layout.count() - 1, box_more)

    def load_properties(self, model: WidgetModel):
        super().load_properties(model)
        b = model.get_double(ATTR_BREADTH, RESISTOR_CHAIN_BREADTH)
        self.edit_breadth.setText(format_number(b))
        # "Số ô": uu tien bieu thuc/bien gan qua valueterm; neu khong thi hien
        # hang so ATTR_COUNT.
        self.edit_count.set_allowed_variables(
            self.get_exported_variables(),
            model_variables=self.get_all_model_variables()
        )
        term = model.get_string(ATTR_TERM_VALUE, "")
        if term:
            self.edit_count.setText(term)
        else:
            c = model.get_int(ATTR_COUNT, RESISTOR_CHAIN_COUNT)
            self.edit_count.setText(str(c))
        f = model.get_double(ATTR_CHAIN_FACTOR_LENGTH, RESISTOR_CHAIN_FACTOR_LENGTH)
        self.edit_factor.setText(format_number(f))
        lw = model.get_double(ATTR_BORDER, RESISTOR_CHAIN_BORDER_WIDTH)
        self.edit_line_width.setText(format_number(lw))

    def save_properties(self, model: WidgetModel):
        super().save_properties(model)
        b = parse_number(self.edit_breadth.text(), None)
        if b is not None:
            # 0 = tự động (PAKMA W_auto) nên chỉ chặn số âm
            model.put(ATTR_BREADTH, max(0.0, b))

        c_txt = self.edit_count.text().strip()
        c_num = parse_number(c_txt, None)
        if c_num is not None:
            # Hang so: ghi ATTR_COUNT, xoa valueterm de khong bi coi la "chay bien".
            model.put(ATTR_COUNT, max(RESISTOR_CHAIN_MIN_COUNT,
                                      min(RESISTOR_CHAIN_MAX_COUNT, int(c_num))))
            model.remove(ATTR_TERM_VALUE)
        elif c_txt:
            # Ten bien / bieu thuc: de engine tinh lai moi buoc qua valueterm.
            model.put(ATTR_TERM_VALUE, c_txt)
        else:
            model.remove(ATTR_TERM_VALUE)

        f = parse_number(self.edit_factor.text(), None)
        if f is not None:
            model.put(ATTR_CHAIN_FACTOR_LENGTH,
                      max(RESISTOR_CHAIN_FACTOR_MIN, min(RESISTOR_CHAIN_FACTOR_MAX, f)))

        lw = parse_number(self.edit_line_width.text(), None)
        if lw is not None:
            model.put(ATTR_BORDER, max(0.0, lw))
