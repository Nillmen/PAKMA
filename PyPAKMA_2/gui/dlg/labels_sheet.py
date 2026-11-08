"""
Tab Labels cấu hình 4 nhãn biên (Top, Bottom, Left, Right) cho LabeledWidget (lrect).
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QGridLayout, QLabel, QLineEdit
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    TAB_LABELS, ATTR_TOP_LABEL, ATTR_BOTTOM_LABEL, ATTR_LEFT_LABEL, ATTR_RIGHT_LABEL
)
from util.i18n import tr


class LabelsSheet(PropertyDialogSheet):
    """Tab cấu hình 4 nhãn văn bản ở 4 phía biên của widget (trên, dưới, trái, phải)."""

    def __init__(self, owner=None, title: str = TAB_LABELS, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        box = self.create_sub_panel(tr("sheets.border_labels", "Border labels"))
        grid = QGridLayout(box)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(10)

        # Top label
        lbl_top = QLabel(tr("menu.top_label_title", "Top label:"), box)
        self.edit_top = QLineEdit(box)
        self.edit_top.setPlaceholderText(tr("sheets.top_label_hint", "Label above the rectangle..."))
        grid.addWidget(lbl_top, 0, 0)
        grid.addWidget(self.edit_top, 0, 1)

        # Bottom label
        lbl_bot = QLabel(tr("menu.bottom_label_title", "Bottom label:"), box)
        self.edit_bottom = QLineEdit(box)
        self.edit_bottom.setPlaceholderText(tr("sheets.bottom_label_hint", "Label below the rectangle..."))
        grid.addWidget(lbl_bot, 1, 0)
        grid.addWidget(self.edit_bottom, 1, 1)

        # Left label
        lbl_left = QLabel(tr("menu.left_label_title", "Left label:"), box)
        self.edit_left = QLineEdit(box)
        self.edit_left.setPlaceholderText(tr("sheets.left_label_hint", "Label to the left..."))
        grid.addWidget(lbl_left, 2, 0)
        grid.addWidget(self.edit_left, 2, 1)

        # Right label
        lbl_right = QLabel(tr("menu.right_label_title", "Right label:"), box)
        self.edit_right = QLineEdit(box)
        self.edit_right.setPlaceholderText(tr("sheets.right_label_hint", "Label to the right..."))
        grid.addWidget(lbl_right, 3, 0)
        grid.addWidget(self.edit_right, 3, 1)

        layout.addWidget(box)
        layout.addStretch()

        self.register_input_target(self.edit_top)
        self.register_input_target(self.edit_bottom)
        self.register_input_target(self.edit_left)
        self.register_input_target(self.edit_right)

    def load_properties(self, model: WidgetModel):
        self.edit_top.setText(str(model.get(ATTR_TOP_LABEL, "") or ""))
        self.edit_bottom.setText(str(model.get(ATTR_BOTTOM_LABEL, "") or ""))
        self.edit_left.setText(str(model.get(ATTR_LEFT_LABEL, "") or ""))
        self.edit_right.setText(str(model.get(ATTR_RIGHT_LABEL, "") or ""))

    def save_properties(self, model: WidgetModel):
        model.put(ATTR_TOP_LABEL, self.edit_top.text())
        model.put(ATTR_BOTTOM_LABEL, self.edit_bottom.text())
        model.put(ATTR_LEFT_LABEL, self.edit_left.text())
        model.put(ATTR_RIGHT_LABEL, self.edit_right.text())

