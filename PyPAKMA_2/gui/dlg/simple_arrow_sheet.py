"""
Ánh xạ từ SimpleArrowSheet.java, ArrowSheet.java và DashedVectorSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình hình dáng mũi tên, vector: Đầu (Head), Đuôi (Foot), Thân (Shaft), Bề rộng (Breadth),
Độ dày nét (Line width) và Nét đứt (Dashes).
"""
from PyQt6.QtWidgets import (
    QGridLayout, QLabel, QComboBox, QCheckBox
)
from PyQt6.QtGui import QIcon
from gui.dlg.fusspunkt_sheet import FusspunktSheet
from gui.input.number_line_edit import NumberLineEdit, parse_number
from model.widget_model import WidgetModel
from util.resource_manager import get_icon
from util.i18n import tr
from util.math_util import format_number
from util.constants import (
    Icons,
    TAB_VECTOR_TAIL,
    ATTR_BREADTH, ATTR_DESIGN_HEAD, ATTR_DESIGN_FOOT, ATTR_DESIGN_SHAFT,
    ATTR_LINE_WIDTH, ATTR_LINE_DASHES, ATTR_ALL_DASHED,
    ATTR_HEAD_POS, ATTR_TAIL_POS,
    ARROW_DESIGN_NONE, ARROW_DESIGN_ANGLE, ARROW_DESIGN_BACKANGLE,
    ARROW_DESIGN_FLAT, ARROW_DESIGN_RING, ARROW_DESIGN_LHOOK,
    ARROW_DESIGN_RHOOK, ARROW_DESIGN_HEUER,
    ARROW_DESIGN_SIMPLE_SHAFT, ARROW_DESIGN_DOUBLE_SHAFT,
    DESIGN_HEAD_DEFAULT, DESIGN_HEAD_HAT
)


# (gia_tri, khoa_i18n, mac_dinh_en, icon): chuoi duoc tr() giai khi doi thoai hien ra,
# nen ngon ngu thay doi se duoc ap dung lan ke tiep mo bang thuoc tinh.
VECTOR_DESIGN_ITEMS = [
    (ARROW_DESIGN_NONE, "sheets.head_none", "None", Icons.ARROW_DESIGN_NONE),
    (ARROW_DESIGN_ANGLE, "sheets.head_angle", "Arrowhead", Icons.ARROW_DESIGN_ANGLE),
    (ARROW_DESIGN_BACKANGLE, "sheets.head_backangle", "Arrowtail", Icons.ARROW_DESIGN_BACKANGLE),
    (ARROW_DESIGN_FLAT, "sheets.head_flat", "Flat", Icons.ARROW_DESIGN_FLAT),
    (ARROW_DESIGN_RING, "sheets.head_ring", "Ring", Icons.ARROW_DESIGN_RING),
    (ARROW_DESIGN_LHOOK, "sheets.head_lhook", "Left Hook", Icons.ARROW_DESIGN_LHOOK),
    (ARROW_DESIGN_RHOOK, "sheets.head_rhook", "Right Hook", Icons.ARROW_DESIGN_RHOOK),
]

DASH_PRESETS = [
    ("", "sheets.dash_solid", "Solid"),
    ("5 5", "sheets.dash_5_5", "Dashed 5 5"),
    ("10 5", "sheets.dash_long", "Long Dash 10 5"),
    ("10 3 3 3", "sheets.dash_dot", "Dash Dot 10 3 3 3"),
    ("2 4", "sheets.dash_dotted", "Dotted 2 4"),
]


class SimpleArrowSheet(FusspunktSheet):
    """
    Tab cấu hình hình dáng chi tiết cho VectorWidget / SimpleArrowWidget.
    (Ánh xạ 1:1 từ SimpleArrowSheet.java & DashedVectorSheet.java).
    """
    def __init__(self, owner=None, title: str = "Vector Properties", parent=None):
        super().__init__(owner=owner, title=title, parent=parent,
                         show_breadth=False, start_point_enabled=False)
        # Tracking gia tri goc cua model de khong them key khi user khong sua.
        self._loaded_foot = None
        self._loaded_head = None
        self._loaded_shaft = None
        self._loaded_breadth = None
        self._loaded_linewidth = None
        self._loaded_all_dashed = None
        self._loaded_head_pos = None
        self._loaded_tail_pos = None

        box_design = self.create_sub_panel(tr("sheets.vector_design", "Vector Design"))
        grid = QGridLayout(box_design)
        grid.setContentsMargins(12, 14, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        # 1. Đuôi vector (Vector Tail / Foot)
        lbl_foot = QLabel(tr("sheets.vector_tail", "Vector Tail"), box_design)
        self.combo_foot = QComboBox(box_design)
        self.combo_foot.setMinimumHeight(26)
        for val, key, default, icon_name in VECTOR_DESIGN_ITEMS:
            self.combo_foot.addItem(get_icon(icon_name), tr(key, default), val)
        grid.addWidget(lbl_foot, 0, 0)
        grid.addWidget(self.combo_foot, 0, 1)

        # 2. Đầu vector (Vector Tip / Head)
        lbl_head = QLabel(tr("sheets.vector_tip", "Vector Tip"), box_design)
        self.combo_head = QComboBox(box_design)
        self.combo_head.setMinimumHeight(26)
        for val, key, default, icon_name in VECTOR_DESIGN_ITEMS:
            self.combo_head.addItem(get_icon(icon_name), tr(key, default), val)
        grid.addWidget(lbl_head, 1, 0)
        grid.addWidget(self.combo_head, 1, 1)

        # 3. Thân vector (Shaft Design: đơn / kép)
        lbl_shaft = QLabel(tr("sheets.shaft_style", "Shaft Style"), box_design)
        self.combo_shaft = QComboBox(box_design)
        self.combo_shaft.setMinimumHeight(26)
        self.combo_shaft.addItem(tr("sheets.shaft_single", "Single Line"), ARROW_DESIGN_SIMPLE_SHAFT)
        self.combo_shaft.addItem(tr("sheets.shaft_double", "Double Line"), ARROW_DESIGN_DOUBLE_SHAFT)
        grid.addWidget(lbl_shaft, 2, 0)
        grid.addWidget(self.combo_shaft, 2, 1)

        # 4. Kích thước đầu mũi tên (Breadth)
        lbl_breadth = QLabel(tr("sheets.head_size", "Head Size"), box_design)
        self.edit_breadth = NumberLineEdit(box_design, kind="float", allow_empty=True, min_value=0.0)
        self.edit_breadth.setPlaceholderText(tr("sheets.ph_head_size", "Head size (e.g. 20)"))
        self.register_validation_target(self.edit_breadth)
        grid.addWidget(lbl_breadth, 3, 0)
        grid.addWidget(self.edit_breadth, 3, 1)

        # 5. Độ dày nét vẽ (Line width)
        lbl_width = QLabel(tr("sheets.line_width", "Line Width"), box_design)
        self.edit_linewidth = NumberLineEdit(box_design, kind="float", allow_empty=True, min_value=0.1)
        self.edit_linewidth.setPlaceholderText(tr("sheets.ph_line_width", "Line width (e.g. 2.5)"))
        self.register_validation_target(self.edit_linewidth)
        grid.addWidget(lbl_width, 4, 0)
        grid.addWidget(self.edit_linewidth, 4, 1)

        # 6. Kiểu nét đứt (Dashes)
        lbl_dashes = QLabel(tr("sheets.dash_style", "Dash Style"), box_design)
        self.combo_dashes = QComboBox(box_design)
        self.combo_dashes.setMinimumHeight(26)
        for pat, key, default in DASH_PRESETS:
            self.combo_dashes.addItem(tr(key, default), pat)
        grid.addWidget(lbl_dashes, 5, 0)
        grid.addWidget(self.combo_dashes, 5, 1)

        # 7. Áp dụng nét đứt cho cả đầu và đuôi
        self.check_all_dashed = QCheckBox(tr("sheets.all_dashed", "Dashed Head & Foot"), box_design)
        grid.addWidget(self.check_all_dashed, 6, 0, 1, 2)

        # 8. Vị trí đầu / đuôi dọc theo thân vector (0..1)
        lbl_tail_pos = QLabel(tr("sheets.tail_pos", "Tail Position (0-1)"), box_design)
        self.edit_tail_pos = NumberLineEdit(box_design, kind="float", allow_empty=True, min_value=0.0, max_value=1.0)
        self.edit_tail_pos.setPlaceholderText("0")
        self.register_validation_target(self.edit_tail_pos)
        grid.addWidget(lbl_tail_pos, 7, 0)
        grid.addWidget(self.edit_tail_pos, 7, 1)

        lbl_head_pos = QLabel(tr("sheets.head_pos", "Head Position (0-1)"), box_design)
        self.edit_head_pos = NumberLineEdit(box_design, kind="float", allow_empty=True, min_value=0.0, max_value=1.0)
        self.edit_head_pos.setPlaceholderText("1")
        self.register_validation_target(self.edit_head_pos)
        grid.addWidget(lbl_head_pos, 8, 0)
        grid.addWidget(self.edit_head_pos, 8, 1)

        # Chèn box_design vào trước khoảng kéo dãn (stretch) của layout
        self.main_layout.insertWidget(self.main_layout.count() - 1, box_design)

    def load_properties(self, model: WidgetModel):
        super().load_properties(model)
        # Ghi nhan cac gia tri goc (None = model chua co key)
        self._loaded_foot = model.get(ATTR_DESIGN_FOOT, None)
        self._loaded_head = model.get(ATTR_DESIGN_HEAD, None)
        self._loaded_shaft = model.get(ATTR_DESIGN_SHAFT, None)
        self._loaded_breadth = model.get(ATTR_BREADTH, None)
        self._loaded_linewidth = model.get(ATTR_LINE_WIDTH, None)
        self._loaded_all_dashed = model.get(ATTR_ALL_DASHED, None)
        self._loaded_head_pos = model.get(ATTR_HEAD_POS, None)
        self._loaded_tail_pos = model.get(ATTR_TAIL_POS, None)
        # Đuôi vector (map giá trị legacy Heuer = 7 về mũi nhọn chuẩn)
        f_val = model.get_int(ATTR_DESIGN_FOOT, ARROW_DESIGN_FLAT)
        if f_val == ARROW_DESIGN_HEUER:
            f_val = ARROW_DESIGN_ANGLE
        idx_foot = self.combo_foot.findData(f_val)
        if idx_foot >= 0:
            self.combo_foot.setCurrentIndex(idx_foot)

        # Đầu vector (map giá trị legacy Heuer = 7 về mũi nhọn chuẩn)
        h_val = model.get_int(ATTR_DESIGN_HEAD, ARROW_DESIGN_ANGLE)
        if h_val == ARROW_DESIGN_HEUER:
            h_val = ARROW_DESIGN_ANGLE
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
        self.edit_breadth.setText(format_number(b_val))

        # Độ dày nét
        w_val = model.get_double(ATTR_LINE_WIDTH, 2.4)
        self.edit_linewidth.setText(format_number(w_val))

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

        # Vị trí đầu / đuôi (0..1)
        tp_val = max(0.0, min(1.0, model.get_double(ATTR_TAIL_POS, 0.0)))
        hp_val = max(0.0, min(1.0, model.get_double(ATTR_HEAD_POS, 1.0)))
        self.edit_tail_pos.setText(format_number(tp_val))
        self.edit_head_pos.setText(format_number(hp_val))

    def save_properties(self, model: WidgetModel):
        super().save_properties(model)
        # Chi ghi neu model DA CO key hoac user THAY DOI gia tri - tranh them
        # key model['headdesign']=1 / model['footdesign']=3 khi mo Properties ROI.
        foot_val = self.combo_foot.currentData()
        if foot_val is not None and (
            self._loaded_foot is not None or int(foot_val) != ARROW_DESIGN_FLAT
        ):
            model.put(ATTR_DESIGN_FOOT, int(foot_val))

        head_val = self.combo_head.currentData()
        if head_val is not None and (
            self._loaded_head is not None or int(head_val) != ARROW_DESIGN_ANGLE
        ):
            model.put(ATTR_DESIGN_HEAD, int(head_val))

        shaft_val = self.combo_shaft.currentData()
        if shaft_val is not None and (
            self._loaded_shaft is not None or int(shaft_val) != ARROW_DESIGN_SIMPLE_SHAFT
        ):
            model.put(ATTR_DESIGN_SHAFT, int(shaft_val))

        b = parse_number(self.edit_breadth.text(), None)
        if b is not None and (self._loaded_breadth is not None or b != 20.0):
            model.put(ATTR_BREADTH, b)

        w = parse_number(self.edit_linewidth.text(), None)
        if w is not None and (self._loaded_linewidth is not None or w != 2.4):
            model.put(ATTR_LINE_WIDTH, w)

        dash_val = self.combo_dashes.currentData()
        if dash_val:
            model.put(ATTR_LINE_DASHES, str(dash_val))
        else:
            model.remove(ATTR_LINE_DASHES)

        all_dashed_val = 1 if self.check_all_dashed.isChecked() else 0
        if self._loaded_all_dashed is not None or all_dashed_val != 0:
            model.put(ATTR_ALL_DASHED, all_dashed_val)

        tp = parse_number(self.edit_tail_pos.text(), None)
        if tp is not None:
            tp = max(0.0, min(1.0, tp))
            if self._loaded_tail_pos is not None or abs(tp - 0.0) > 1e-9:
                model.put(ATTR_TAIL_POS, tp)

        hp = parse_number(self.edit_head_pos.text(), None)
        if hp is not None:
            hp = max(0.0, min(1.0, hp))
            if self._loaded_head_pos is not None or abs(hp - 1.0) > 1e-9:
                model.put(ATTR_HEAD_POS, hp)


class ArrowSheet(FusspunktSheet):
    """
    Tab cấu hình hình dáng cho ArrowWidget (mũi tên khối bản to).
    Ánh xạ 1:1 từ ArrowSheet.java trong JPAKMA.
    """
    def __init__(self, owner=None, title: str = None, parent=None, term: str = "Arrow"):
        # term="Bar": bar là hình chữ NHẬT khong dau mui ten -> an 'Head Style'
        # va doi ngu 'Arrow' -> 'Bar' (ArrowWidget ke thura dung lai sheet nay).
        self._is_bar = term == "Bar"
        if title is None:
            title = (tr("sheets.bar_properties", "Bar Properties") if self._is_bar
                     else tr("sheets.arrow_properties", "Arrow Properties"))
        super().__init__(owner=owner, title=title, parent=parent,
                         show_breadth=False, start_point_enabled=False)
        # Tracking gia tri goc cua model (xem SimpleArrowSheet)
        self._loaded_head = None
        self._loaded_breadth = None

        box_design = self.create_sub_panel(
            tr("sheets.bar_design", "Bar") if self._is_bar
            else tr("sheets.arrow_design", "Arrow Design"))
        grid = QGridLayout(box_design)
        grid.setContentsMargins(12, 14, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        # 1. Kiểu đầu mũi tên
        lbl_head = QLabel(tr("sheets.head_style", "Head Style"), box_design)
        self.combo_head = QComboBox(box_design)
        self.combo_head.setMinimumHeight(26)
        self.combo_head.addItem(tr("sheets.block_standard", "Standard Block Arrow"), DESIGN_HEAD_DEFAULT)
        self.combo_head.addItem(tr("sheets.block_hat", "Retro Hat Arrow"), DESIGN_HEAD_HAT)
        if self._is_bar:
            lbl_head.setVisible(False)
            self.combo_head.setVisible(False)
        grid.addWidget(lbl_head, 0, 0)
        grid.addWidget(self.combo_head, 0, 1)

        # 2. Bề rộng mũi tên / thanh (Breadth)
        lbl_breadth = QLabel(
            tr("sheets.bar_width", "Bar Width") if self._is_bar
            else tr("sheets.arrow_width", "Arrow Width"), box_design)
        self.edit_breadth = NumberLineEdit(box_design, kind="float", allow_empty=True, min_value=0.0)
        self.edit_breadth.setPlaceholderText(
            tr("sheets.ph_bar_width", "Bar width (e.g. 36)") if self._is_bar
            else tr("sheets.ph_arrow_width", "Arrow width (e.g. 36)"))
        self.register_validation_target(self.edit_breadth)
        grid.addWidget(lbl_breadth, 1, 0)
        grid.addWidget(self.edit_breadth, 1, 1)

        self.main_layout.insertWidget(self.main_layout.count() - 1, box_design)

    def load_properties(self, model: WidgetModel):
        super().load_properties(model)
        self._loaded_head = model.get(ATTR_DESIGN_HEAD, None)
        self._loaded_breadth = model.get(ATTR_BREADTH, None)
        h_val = model.get_int(ATTR_DESIGN_HEAD, DESIGN_HEAD_DEFAULT)
        idx_head = self.combo_head.findData(h_val)
        if idx_head >= 0:
            self.combo_head.setCurrentIndex(idx_head)

        b_val = model.get_double(ATTR_BREADTH, 36.0)
        self.edit_breadth.setText(format_number(b_val))

    def save_properties(self, model: WidgetModel):
        super().save_properties(model)
        h_val = self.combo_head.currentData()
        if h_val is not None and (
            self._loaded_head is not None or int(h_val) != DESIGN_HEAD_DEFAULT
        ):
            model.put(ATTR_DESIGN_HEAD, int(h_val))

        b = parse_number(self.edit_breadth.text(), None)
        if b is not None and (self._loaded_breadth is not None or b != 36.0):
            model.put(ATTR_BREADTH, b)
