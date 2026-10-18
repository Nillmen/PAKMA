"""
Ánh xạ từ SpringSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Lò xo: Điểm gốc (Vector tail), Bề rộng lò xo (Coil width) và Số vòng cuộn (Segments).
"""
from PyQt6.QtWidgets import (
    QGridLayout, QLabel
)
from gui.dlg.fusspunkt_sheet import FusspunktSheet
from gui.input.number_line_edit import NumberLineEdit
from model.widget_model import WidgetModel
from util.constants import (
    TAB_SPRING, LBL_MORE_PROPERTIES, LBL_COIL_WIDTH, LBL_SEGMENTS,
    ATTR_BREADTH, ATTR_SEGMENTS, SPRING_DEFAULT_COILS
)
from util.i18n import tr
from util.math_util import format_number


class SpringSheet(FusspunktSheet):
    """
    Tab thuộc tính Lò xo (Ánh xạ 1:1 từ SpringSheet.java, kế thừa FusspunktSheet).
    """
    def __init__(self, owner=None, title: str = TAB_SPRING, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)
        if hasattr(self, "lbl_breadth"):
            self.lbl_breadth.setVisible(False)
        if hasattr(self, "edit_breadth_tail"):
            self.edit_breadth_tail.setVisible(False)

        box_more = self.create_sub_panel(tr('dialog.lbl_more_properties', LBL_MORE_PROPERTIES))
        grid = QGridLayout(box_more)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        lbl_b = QLabel(tr('dialog.lbl_coil_width', LBL_COIL_WIDTH), box_more)
        self.edit_breadth = NumberLineEdit(box_more, kind="float", allow_empty=True)
        self.edit_breadth.setPlaceholderText(tr('dialog.ph_coil_width', "Coil width (e.g. 20)"))
        self.register_validation_target(self.edit_breadth)
        grid.addWidget(lbl_b, 0, 0)
        grid.addWidget(self.edit_breadth, 0, 1)

        lbl_s = QLabel(tr('dialog.lbl_segments', LBL_SEGMENTS), box_more)
        self.edit_segments = NumberLineEdit(box_more, kind="int", allow_empty=True)
        self.edit_segments.setPlaceholderText(tr('dialog.ph_segments', "Number of coils (e.g. 12)"))
        self.register_validation_target(self.edit_segments)
        grid.addWidget(lbl_s, 1, 0)
        grid.addWidget(self.edit_segments, 1, 1)

        # Chèn box_more vào trước stretch
        self.main_layout.insertWidget(self.main_layout.count() - 1, box_more)

    def load_properties(self, model: WidgetModel):
        super().load_properties(model)
        b = model.get_double(ATTR_BREADTH, 20.0)
        self.edit_breadth.setText(format_number(b))

        s = model.get_int(ATTR_SEGMENTS, SPRING_DEFAULT_COILS)
        self.edit_segments.setText(str(s))

    def save_properties(self, model: WidgetModel):
        super().save_properties(model)
        try:
            b = float(self.edit_breadth.text().strip())
            model.put(ATTR_BREADTH, b)
        except ValueError:
            pass

        try:
            s = int(self.edit_segments.text().strip())
            model.put(ATTR_SEGMENTS, s)
        except ValueError:
            pass
