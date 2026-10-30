"""
Tab thuộc tính bổ sung cho linh kiện PAKMA Borland Delphi 5.0:
  pakconst.pas: zWiderstandskette (id 4) / Rechteckkette -> TResistorChain
Cấu hình bề rộng ô và số ô mắc nối tiếp (dùng chung khuôn SpringSheet).
"""
from PyQt6.QtWidgets import QGridLayout, QLabel

from gui.dlg.fusspunkt_sheet import FusspunktSheet
from gui.input.number_line_edit import NumberLineEdit, parse_number
from model.widget_model import WidgetModel
from util.constants import (
    LBL_MORE_PROPERTIES, LBL_SEGMENTS, ATTR_BREADTH, ATTR_COUNT,
    RESISTOR_CHAIN_BREADTH, RESISTOR_CHAIN_COUNT,
    RESISTOR_CHAIN_MIN_COUNT, RESISTOR_CHAIN_MAX_COUNT,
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
        super().__init__(owner=owner, title=title, parent=parent)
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

        lbl_b = QLabel(tr("sheets.chain_box_height", "Box height"), box_more)
        self.edit_breadth = NumberLineEdit(box_more, kind="float", allow_empty=True)
        self.edit_breadth.setPlaceholderText(tr("sheets.ph_chain_box_height", "Height (e.g. 34)"))
        self.register_validation_target(self.edit_breadth)
        grid.addWidget(lbl_b, 0, 0)
        grid.addWidget(self.edit_breadth, 0, 1)

        lbl_c = QLabel(tr("sheets.chain_count", LBL_SEGMENTS), box_more)
        self.edit_count = NumberLineEdit(box_more, kind="int", allow_empty=True)
        self.edit_count.setPlaceholderText(tr("sheets.ph_chain_count", "Number of boxes (e.g. 4)"))
        self.register_validation_target(self.edit_count)
        grid.addWidget(lbl_c, 1, 0)
        grid.addWidget(self.edit_count, 1, 1)

        self.main_layout.insertWidget(self.main_layout.count() - 1, box_more)

    def load_properties(self, model: WidgetModel):
        super().load_properties(model)
        b = model.get_double(ATTR_BREADTH, RESISTOR_CHAIN_BREADTH)
        self.edit_breadth.setText(format_number(b))
        c = model.get_int(ATTR_COUNT, RESISTOR_CHAIN_COUNT)
        self.edit_count.setText(str(c))

    def save_properties(self, model: WidgetModel):
        super().save_properties(model)
        b = parse_number(self.edit_breadth.text(), None)
        if b is not None and b > 0:
            model.put(ATTR_BREADTH, b)

        c = parse_number(self.edit_count.text(), None)
        if c is not None:
            model.put(ATTR_COUNT, max(RESISTOR_CHAIN_MIN_COUNT,
                                      min(RESISTOR_CHAIN_MAX_COUNT, int(c))))
