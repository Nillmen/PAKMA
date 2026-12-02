"""
Ánh xạ từ OptionWidget.java & ButtonGroupWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Nhóm ô đánh dấu (Checkboxes) lựa chọn nhiều tùy chọn độc lập (bitmask) trên Canvas hoạt họa.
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
    INPUT_PREFIX_OPTION, OPTION_DEFAULT_WIDTH, OPTION_DEFAULT_HEIGHT,
    OPTION_COLOR_BG, OPTION_COLOR_BORDER, OPTION_COLOR_TEXT,
    ATTR_CLASS, ATTR_BUTTON, ATTR_VALUE, ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_DASHES,
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width


class OptionWidget(Widget):
    """
    Nhóm ô kiểm Checkboxes trên Canvas hoạt họa (Ánh xạ từ OptionWidget.java / option.gif).
    """
    PREFIX = INPUT_PREFIX_OPTION

    def __init__(self, name: str = f"{INPUT_PREFIX_OPTION}1", parent=None,
                 width: float = OPTION_DEFAULT_WIDTH, height: float = OPTION_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.has_labels = True

        # Màu/viền khởi tạo khớp 100% với Preview ở tab Display (FarbSheet)
        self.fill_color = QColor(OPTION_COLOR_BG)
        self.border_color = QColor(OPTION_COLOR_BORDER)
        self.border_width = 1.0
        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            if not self.model.contains(ATTR_COLOR):
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if not self.model.contains(ATTR_BORDER_COLOR):
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            if not self.model.contains(ATTR_BORDER):
                self.model.put(ATTR_BORDER, 1)

        self._init_handles()

        # Khởi tạo mặc định 3 tùy chọn nếu model chưa có
        if not self.model.contains(f"{ATTR_BUTTON}0"):
            self.model.put(f"{ATTR_BUTTON}0", "Option 1")
            self.model.put(f"{ATTR_BUTTON}1", "Option 2")
            self.model.put(f"{ATTR_BUTTON}2", "Option 3")
            self.model.put(ATTR_VALUE, 1)  # Bit 0 bật mặc định (Option 1 bật)

    def update_from_model(self):
        super().update_from_model()
        if hasattr(self, "model") and self.model:
            c = get_color(self.model, ATTR_COLOR, None)
            if c:
                self.fill_color = QColor(c)
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                self.border_color = QColor(bc)
            self.border_width = border_width(self.model, 1.5)

    def get_value(self) -> int:
        """Lấy giá trị bitmask hiện tại của nhóm hộp kiểm."""
        return int(self.model.get_int(ATTR_VALUE, 0))

    def set_value(self, val):
        """Thiết lập giá trị bitmask cho nhóm hộp kiểm."""
        try:
            num = max(0, int(round(float(val))))
        except (TypeError, ValueError):
            return
        self.model.put(ATTR_VALUE, num)
        self.update()

    def get_options(self) -> List[str]:
        """Lấy danh sách nhãn các tùy chọn từ model."""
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
            options = ["Option 1", "Option 2", "Option 3"]
        return options

    def is_option_checked(self, index: int) -> bool:
        """Kiểm tra tùy chọn tại chỉ mục index (0-based) có được chọn theo bitmask không."""
        val = int(self.model.get(ATTR_VALUE, 0))
        return (val & (1 << index)) != 0

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ khung nền (tôn trọng màu nền / viền / nét đứt từ tab Display)
        bg_col = QColor(OPTION_COLOR_BG)
        b_col = QColor(OPTION_COLOR_BORDER)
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

        # 2. Vẽ các mục Checkbox
        options = self.get_options()
        count = len(options)
        if count == 0:
            painter.restore()
            return

        row_height = (r.height() - 16.0) / max(count, 1)
        box_size = 11.0
        start_x = r.x() + 14.0
        start_y = r.y() + 8.0

        font = QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE)
        painter.setFont(font)

        for i, opt_label in enumerate(options):
            cy = start_y + i * row_height + row_height / 2.0
            cx = start_x

            box_rect = QRectF(cx, cy - box_size / 2.0, box_size, box_size)

            # Ô vuông checkbox
            painter.setBrush(QBrush(QColor(COLOR_HANDLE_FILL)))
            painter.setPen(QPen(QColor(OPTION_COLOR_BORDER), 1.5))
            painter.drawRoundedRect(box_rect, 2.5, 2.5)

            # Dấu tích (Checkmark) nếu bit đang bật
            if self.is_option_checked(i):
                painter.setPen(QPen(QColor(COLOR_CHECK_ACTIVE), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
                # Điểm uốn của dấu tick: (cx+2, cy), (cx+4.5, cy+3), (cx+9, cy-3)
                painter.drawLine(QPointF(cx + 2.5, cy), QPointF(cx + 4.5, cy + 3.0))
                painter.drawLine(QPointF(cx + 4.5, cy + 3.0), QPointF(cx + 8.5, cy - 3.0))

            # Vẽ nhãn văn bản (ưu tiên màu chữ từng mục color<i>, tự thích ứng nền tối nếu chưa đặt màu riêng)
            luma = 0.299 * bg_col.red() + 0.587 * bg_col.green() + 0.114 * bg_col.blue()
            default_txt = QColor("#F8FAFC") if luma < 128.0 else QColor(OPTION_COLOR_TEXT)
            item_col = get_color(self.model, f"color{i}", default_txt) if (hasattr(self, "model") and self.model) else default_txt
            painter.setPen(QPen(item_col))
            text_rect = QRectF(cx + box_size + 8.0, cy - row_height / 2.0,
                               r.width() - (cx + box_size + 14.0), row_height)
            painter.drawText(text_rect, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, opt_label)

        self._paint_border_labels(painter)
        painter.restore()

    def mousePressEvent(self, event):
        """Xử lý nhấp chuột lật bit của tùy chọn tương ứng."""
        if event.button() == Qt.MouseButton.LeftButton and not self._is_design_mode_active():
            options = self.get_options()
            count = len(options)
            if count > 0:
                r = self.rect()
                row_height = (r.height() - 16.0) / count
                rel_y = event.pos().y() - (r.y() + 8.0)
                idx = int(rel_y // row_height)
                if 0 <= idx < count:
                    curr_val = int(self.model.get(ATTR_VALUE, 0))
                    # Đảo bit thứ idx
                    new_val = curr_val ^ (1 << idx)
                    self.model.put(ATTR_VALUE, new_val)
                    self.update()
                    try:
                        from pme.pme_engine import PMEEngine
                        engine = PMEEngine.get_instance()
                        if engine:
                            engine.update_variable(self.name, new_val)
                    except Exception:
                        pass
                    event.accept()
                    return
        try:
            super().mousePressEvent(event)
        except TypeError:
            pass

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính cho OptionWidget (ButtonGroupSheet, OnChangeScriptSheet, OrtSheet, FarbSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.button_group_sheet import ButtonGroupSheet
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.on_change_script_sheet import OnChangeScriptSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        # JPAKMA OptionWidget.java: ButtonGroup dialog gan FRONT.
        pd.add_sheet(ButtonGroupSheet(pd), PropertyDialog.FRONT)
        # JPAKMA InteractiveWidgetBase: tab Event script luon them cuoi (BACK).
        pd.add_sheet(OnChangeScriptSheet(pd))
        return pd

