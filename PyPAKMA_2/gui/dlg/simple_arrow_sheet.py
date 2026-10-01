"""
Ánh xạ từ SimpleArrowSheet.java, ArrowSheet.java và DashedVectorSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình hình dáng mũi tên, vector: Đầu (Head), Đuôi (Foot), Thân (Shaft), Bề rộng (Breadth),
Độ dày nét (Line width) và Nét đứt (Dashes).
"""
from PyQt6.QtWidgets import (
    QGridLayout, QLabel, QLineEdit, QComboBox, QCheckBox
)
from PyQt6.QtGui import QIcon
from gui.dlg.fusspunkt_sheet import FusspunktSheet
from model.widget_model import WidgetModel
from util.resource_manager import get_icon
from util.constants import (
    Icons,
    TAB_VECTOR_TAIL,
    ATTR_BREADTH, ATTR_DESIGN_HEAD, ATTR_DESIGN_FOOT, ATTR_DESIGN_SHAFT,
    ATTR_LINE_WIDTH, ATTR_LINE_DASHES, ATTR_ALL_DASHED,
    ARROW_DESIGN_NONE, ARROW_DESIGN_ANGLE, ARROW_DESIGN_BACKANGLE,
    ARROW_DESIGN_FLAT, ARROW_DESIGN_RING, ARROW_DESIGN_LHOOK,
    ARROW_DESIGN_RHOOK, ARROW_DESIGN_HEUER,
    ARROW_DESIGN_SIMPLE_SHAFT, ARROW_DESIGN_DOUBLE_SHAFT,
    DESIGN_HEAD_DEFAULT, DESIGN_HEAD_HAT
)


VECTOR_DESIGN_ITEMS = [
    (ARROW_DESIGN_NONE, "None (Không có)", Icons.ARROW_DESIGN_NONE),
    (ARROW_DESIGN_ANGLE, "Arrowhead (Mũi nhọn chuẩn)", Icons.ARROW_DESIGN_ANGLE),
    (ARROW_DESIGN_BACKANGLE, "Arrowtail (Mũi vát ngạnh ngược)", Icons.ARROW_DESIGN_BACKANGLE),
    (ARROW_DESIGN_FLAT, "Flat (Vạch chắn phẳng)", Icons.ARROW_DESIGN_FLAT),
    (ARROW_DESIGN_RING, "Ring (Khuyên tròn rỗng)", Icons.ARROW_DESIGN_RING),
    (ARROW_DESIGN_LHOOK, "Left Hook (Móc câu trái)", Icons.ARROW_DESIGN_LHOOK),
    (ARROW_DESIGN_RHOOK, "Right Hook (Móc câu phải)", Icons.ARROW_DESIGN_RHOOK),
    (ARROW_DESIGN_HEUER, "Heuer (Kiểu Heuer)", Icons.ARROW_DESIGN_ANGLE),
]

DASH_PRESETS = [
    ("", "Solid (Nét liền)"),
    ("5 5", "Dashed (Nét đứt 5 5)"),
    ("10 5", "Long Dash (Nét đứt dài 10 5)"),
    ("10 3 3 3", "Dash Dot (Gạch chấm 10 3 3 3)"),
    ("2 4", "Dotted (Chấm bi 2 4)"),
]


class SimpleArrowSheet(FusspunktSheet):
    """
    Tab cấu hình hình dáng chi tiết cho VectorWidget / SimpleArrowWidget.
    (Ánh xạ 1:1 từ SimpleArrowSheet.java & DashedVectorSheet.java).
    """
    def __init__(self, owner=None, title: str = "Vector Properties", parent=None):
        super().__init__(owner=owner, title=title, parent=parent)
        if hasattr(self, "lbl_breadth"):
            self.lbl_breadth.setVisible(False)
        if hasattr(self, "edit_breadth_tail"):
            self.edit_breadth_tail.setVisible(False)

        box_design = self.create_sub_panel("Vector Design (Kiểu dáng & Nét vẽ Vector)")
        grid = QGridLayout(box_design)
        grid.setContentsMargins(12, 14, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        # 1. Đuôi vector (Vector Tail / Foot)
        lbl_foot = QLabel("Vector Tail (Đuôi vector):", box_design)
        self.combo_foot = QComboBox(box_design)
        self.combo_foot.setMinimumHeight(26)
        for val, text, icon_name in VECTOR_DESIGN_ITEMS:
            self.combo_foot.addItem(get_icon(icon_name), text, val)
        grid.addWidget(lbl_foot, 0, 0)
        grid.addWidget(self.combo_foot, 0, 1)

        # 2. Đầu vector (Vector Tip / Head)
        lbl_head = QLabel("Vector Tip (Đầu mũi tên):", box_design)
        self.combo_head = QComboBox(box_design)
        self.combo_head.setMinimumHeight(26)
        for val, text, icon_name in VECTOR_DESIGN_ITEMS:
            self.combo_head.addItem(get_icon(icon_name), text, val)
        grid.addWidget(lbl_head, 1, 0)
        grid.addWidget(self.combo_head, 1, 1)

        # 3. Thân vector (Shaft Design: đơn / kép)
        lbl_shaft = QLabel("Shaft Style (Thân vector):", box_design)
        self.combo_shaft = QComboBox(box_design)
        self.combo_shaft.setMinimumHeight(26)
        self.combo_shaft.addItem("Single Line (Thân đơn 1 nét)", ARROW_DESIGN_SIMPLE_SHAFT)
        self.combo_shaft.addItem("Double Line (Thân kép 2 nét song song)", ARROW_DESIGN_DOUBLE_SHAFT)
        grid.addWidget(lbl_shaft, 2, 0)
        grid.addWidget(self.combo_shaft, 2, 1)

        # 4. Kích thước đầu mũi tên (Breadth)
        lbl_breadth = QLabel("Head Size (Bề rộng đầu mũi):", box_design)
        self.edit_breadth = QLineEdit(box_design)
        self.edit_breadth.setPlaceholderText("Kích cỡ đầu mũi (vd: 20)")
        grid.addWidget(lbl_breadth, 3, 0)
        grid.addWidget(self.edit_breadth, 3, 1)

        # 5. Độ dày nét vẽ (Line width)
        lbl_width = QLabel("Line Width (Độ dày nét):", box_design)
        self.edit_linewidth = QLineEdit(box_design)
        self.edit_linewidth.setPlaceholderText("Độ dày đường vẽ (vd: 2.5)")
        grid.addWidget(lbl_width, 4, 0)
        grid.addWidget(self.edit_linewidth, 4, 1)

        # 6. Kiểu nét đứt (Dashes)
        lbl_dashes = QLabel("Dash Style (Kiểu nét vẽ):", box_design)
        self.combo_dashes = QComboBox(box_design)
        self.combo_dashes.setMinimumHeight(26)
        for pat, label in DASH_PRESETS:
            self.combo_dashes.addItem(label, pat)
        grid.addWidget(lbl_dashes, 5, 0)
        grid.addWidget(self.combo_dashes, 5, 1)

        # 7. Áp dụng nét đứt cho cả đầu và đuôi
        self.check_all_dashed = QCheckBox("Dashed Head & Foot (Áp dụng nét đứt cho cả đầu/đuôi)", box_design)
        grid.addWidget(self.check_all_dashed, 6, 0, 1, 2)

        # Chèn box_design vào trước khoảng kéo dãn (stretch) của layout
        self.main_layout.insertWidget(self.main_layout.count() - 1, box_design)

    def load_properties(self, model: WidgetModel):
        super().load_properties(model)
        # Đuôi vector
        f_val = model.get_int(ATTR_DESIGN_FOOT, ARROW_DESIGN_FLAT)
        idx_foot = self.combo_foot.findData(f_val)
        if idx_foot >= 0:
            self.combo_foot.setCurrentIndex(idx_foot)

        # Đầu vector
        h_val = model.get_int(ATTR_DESIGN_HEAD, ARROW_DESIGN_ANGLE)
        idx_head = self.combo_head.findData(h_val)
        if idx_head >= 0:
            self.combo_head.setCurrentIndex(idx_head)

        # Thân vector
        s_val = model.get_int(ATTR_DESIGN_SHAFT, ARROW_DESIGN_SIMPLE_SHAFT)
        idx_shaft = self.combo_shaft.findData(s_val)
        if idx_shaft >= 0:
            self.combo_shaft.setCurrentIndex(idx_shaft)

        # Kích thước đầu mũi tên
        b_val = model.get_double(ATTR_BREADTH, 20.0)
        self.edit_breadth.setText(str(b_val))

        # Độ dày nét
        w_val = model.get_double(ATTR_LINE_WIDTH, 2.4)
        self.edit_linewidth.setText(str(w_val))

        # Nét đứt
        dash_str = str(model.get(ATTR_LINE_DASHES, "") or "").strip()
        idx_dash = self.combo_dashes.findData(dash_str)
        if idx_dash >= 0:
            self.combo_dashes.setCurrentIndex(idx_dash)
        else:
            self.combo_dashes.setCurrentIndex(0)

        # Cờ nét đứt toàn bộ
        all_dashed = model.get_bool(ATTR_ALL_DASHED, False)
        self.check_all_dashed.setChecked(all_dashed)

    def save_properties(self, model: WidgetModel):
        super().save_properties(model)
        foot_val = self.combo_foot.currentData()
        if foot_val is not None:
            model.put(ATTR_DESIGN_FOOT, int(foot_val))

        head_val = self.combo_head.currentData()
        if head_val is not None:
            model.put(ATTR_DESIGN_HEAD, int(head_val))

        shaft_val = self.combo_shaft.currentData()
        if shaft_val is not None:
            model.put(ATTR_DESIGN_SHAFT, int(shaft_val))

        try:
            b = float(self.edit_breadth.text().strip())
            model.put(ATTR_BREADTH, b)
        except ValueError:
            pass

        try:
            w = float(self.edit_linewidth.text().strip())
            model.put(ATTR_LINE_WIDTH, w)
        except ValueError:
            pass

        dash_val = self.combo_dashes.currentData()
        if dash_val:
            model.put(ATTR_LINE_DASHES, str(dash_val))
        else:
            if ATTR_LINE_DASHES in model.data:
                del model.data[ATTR_LINE_DASHES]

        model.put(ATTR_ALL_DASHED, 1 if self.check_all_dashed.isChecked() else 0)


class ArrowSheet(FusspunktSheet):
    """
    Tab cấu hình hình dáng cho ArrowWidget (mũi tên khối bản to).
    Ánh xạ 1:1 từ ArrowSheet.java trong JPAKMA.
    """
    def __init__(self, owner=None, title: str = "Arrow Properties", parent=None):
        super().__init__(owner=owner, title=title, parent=parent)
        if hasattr(self, "lbl_breadth"):
            self.lbl_breadth.setVisible(False)
        if hasattr(self, "edit_breadth_tail"):
            self.edit_breadth_tail.setVisible(False)

        box_design = self.create_sub_panel("Arrow Design (Kiểu dáng Mũi tên khối)")
        grid = QGridLayout(box_design)
        grid.setContentsMargins(12, 14, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        # 1. Kiểu đầu mũi tên
        lbl_head = QLabel("Head Style (Kiểu đầu mũi):", box_design)
        self.combo_head = QComboBox(box_design)
        self.combo_head.setMinimumHeight(26)
        self.combo_head.addItem("Standard Block Arrow (Khối chuẩn)", DESIGN_HEAD_DEFAULT)
        self.combo_head.addItem("Retro Hat Arrow (Kiểu nón PAKMA cổ điển)", DESIGN_HEAD_HAT)
        grid.addWidget(lbl_head, 0, 0)
        grid.addWidget(self.combo_head, 0, 1)

        # 2. Bề rộng mũi tên (Breadth)
        lbl_breadth = QLabel("Arrow Width (Bề rộng mũi tên):", box_design)
        self.edit_breadth = QLineEdit(box_design)
        self.edit_breadth.setPlaceholderText("Bề rộng thân mũi tên (vd: 36)")
        grid.addWidget(lbl_breadth, 1, 0)
        grid.addWidget(self.edit_breadth, 1, 1)

        self.main_layout.insertWidget(self.main_layout.count() - 1, box_design)

    def load_properties(self, model: WidgetModel):
        super().load_properties(model)
        h_val = model.get_int(ATTR_DESIGN_HEAD, DESIGN_HEAD_DEFAULT)
        idx_head = self.combo_head.findData(h_val)
        if idx_head >= 0:
            self.combo_head.setCurrentIndex(idx_head)

        b_val = model.get_double(ATTR_BREADTH, 36.0)
        self.edit_breadth.setText(str(b_val))

    def save_properties(self, model: WidgetModel):
        super().save_properties(model)
        h_val = self.combo_head.currentData()
        if h_val is not None:
            model.put(ATTR_DESIGN_HEAD, int(h_val))

        try:
            b = float(self.edit_breadth.text().strip())
            model.put(ATTR_BREADTH, b)
        except ValueError:
            pass
