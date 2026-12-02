"""
Ánh xạ từ ChoiceWidget.java & ButtonGroupWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Nhóm nút chọn tròn (Radio Buttons) lựa chọn đơn độc quyền trên Canvas hoạt họa.
"""
from typing import Optional, List
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    COLOR_HANDLE_FILL, COLOR_CHECK_ACTIVE,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE,
    INPUT_PREFIX_CHOICE, CHOICE_DEFAULT_WIDTH, CHOICE_DEFAULT_HEIGHT,
    CHOICE_COLOR_BG, CHOICE_COLOR_BORDER, CHOICE_COLOR_TEXT,
    ATTR_BUTTON, ATTR_VALUE, ATTR_COLOR, ATTR_BORDER_COLOR, ATTR_DASHES,
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width


class ChoiceWidget(Widget):
    """
    Nhóm nút Radio Buttons chọn đơn độc quyền trên Canvas (Ánh xạ từ ChoiceWidget.java / choice.gif).
    """
    PREFIX = INPUT_PREFIX_CHOICE

    def __init__(self, name: str = f"{INPUT_PREFIX_CHOICE}1", parent=None,
                 width: float = CHOICE_DEFAULT_WIDTH, height: float = CHOICE_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.has_labels = True
        self._init_handles()

        # Khởi tạo mặc định 3 nút nếu model chưa có
        if not self.model.contains(f"{ATTR_BUTTON}0"):
            self.model.put(f"{ATTR_BUTTON}0", "Choice 1")
            self.model.put(f"{ATTR_BUTTON}1", "Choice 2")
            self.model.put(f"{ATTR_BUTTON}2", "Choice 3")
            self.model.put(ATTR_VALUE, 1)  # Chọn nút 1 mặc định (1-based index như Java JPAKMA)

    def get_options(self) -> List[str]:
        """Lấy danh sách nhãn các nút chọn từ model."""
        options = []
        i = 0
        while True:
            key = f"{ATTR_BUTTON}{i}"
            val = self.model.get(key)
            if val is not None:
                options.append(str(val))
                i += 1
            else:
                break
        if not options:
            options = ["Choice 1", "Choice 2", "Choice 3"]
        return options

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ khung nền (tôn trọng màu nền / viền / nét đứt từ tab Display)
        bg_col = QColor(CHOICE_COLOR_BG)
        b_col = QColor(CHOICE_COLOR_BORDER)
        b_w = 1.5
        dash_pattern = []
        anim = getattr(self, "_anim_color", None)
        if isinstance(anim, QColor) and anim.isValid():
            bg_col = QColor(anim)
        elif hasattr(self, "model") and self.model:
            mc = get_color(self.model, ATTR_COLOR, None)
            if mc:
                bg_col = QColor(mc)
        if hasattr(self, "model") and self.model:
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                b_col = QColor(bc)
            b_w = border_width(self.model, 1.5)
            ds = self.model.get_string(ATTR_DASHES, "") or ""
            if ds:
                dash_pattern = parse_dash_pattern(ds)
        painter.setBrush(QBrush(bg_col))
        if b_w > 0:
            pen = QPen(b_col, b_w)
            if dash_pattern:
                pen.setDashPattern(dash_pattern)
            painter.setPen(pen)
        else:
            painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(r, 6.0, 6.0)

        # Viền chọn khi đối tượng đang được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 6.0, 6.0)

        # 2. Vẽ các mục Radio Buttons
        options = self.get_options()
        count = len(options)
        if count == 0:
            painter.restore()
            return

        selected_val = int(self.model.get(ATTR_VALUE, 1))
        row_height = (r.height() - 16.0) / max(count, 1)
        radio_radius = 5.0
        start_x = r.x() + 14.0
        start_y = r.y() + 8.0

        font = QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE)
        painter.setFont(font)

        for i, opt_label in enumerate(options):
            cy = start_y + i * row_height + row_height / 2.0
            cx = start_x + radio_radius

            # Vòng tròn ngoài của radio
            painter.setBrush(QBrush(QColor(COLOR_HANDLE_FILL)))
            painter.setPen(QPen(QColor(CHOICE_COLOR_BORDER), 1.5))
            painter.drawEllipse(QPointF(cx, cy), radio_radius, radio_radius)

            # Chấm tròn bên trong nếu đang được chọn (1-based index)
            if (i + 1) == selected_val:
                painter.setBrush(QBrush(QColor(COLOR_CHECK_ACTIVE)))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawEllipse(QPointF(cx, cy), radio_radius - 2.2, radio_radius - 2.2)

            # Vẽ nhãn văn bản (hỗ trợ màu chữ từng mục color<i> chuẩn JPAKMA)
            item_col = get_color(self.model, f"color{i}", QColor(CHOICE_COLOR_TEXT)) if (hasattr(self, "model") and self.model) else QColor(CHOICE_COLOR_TEXT)
            painter.setPen(QPen(item_col))
            text_rect = QRectF(cx + radio_radius + 6.0, cy - row_height / 2.0,
                               r.width() - (cx + radio_radius + 12.0), row_height)
            painter.drawText(text_rect, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, opt_label)

        self._paint_border_labels(painter)
        painter.restore()

    def mousePressEvent(self, event):
        """Xử lý nhấp chuột chọn trực tiếp radio button tương ứng."""
        if event.button() == Qt.MouseButton.LeftButton and not getattr(self, "is_design_mode", False):
            options = self.get_options()
            count = len(options)
            if count > 0:
                r = self.rect()
                row_height = (r.height() - 16.0) / count
                rel_y = event.pos().y() - (r.y() + 8.0)
                idx = int(rel_y // row_height)
                if 0 <= idx < count:
                    new_val = idx + 1
                    self.model.put(ATTR_VALUE, new_val)
                    self.update()
                    try:
                        from pme.pme_engine import PMEEngine
                        engine = PMEEngine.get_instance()
                        if engine:
                            engine.update_variable(self.name, new_val)
                    except Exception:
                        pass
        super().mousePressEvent(event)

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính cho ChoiceWidget (ButtonGroupSheet, OnChangeScriptSheet, OrtSheet, FarbSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.button_group_sheet import ButtonGroupSheet
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.on_change_script_sheet import OnChangeScriptSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        # JPAKMA ChoiceWidget.java: ButtonGroup dialog gan FRONT.
        pd.add_sheet(ButtonGroupSheet(pd), PropertyDialog.FRONT)
        # JPAKMA InteractiveWidgetBase: tab Event script luon them cuoi (BACK).
        pd.add_sheet(OnChangeScriptSheet(pd))
        return pd

