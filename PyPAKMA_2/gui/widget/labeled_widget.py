"""
Ánh xạ từ LabeledWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Hình chữ nhật đi kèm 4 nhãn văn bản ở 4 cạnh viền (trên, dưới, trái, phải).
"""
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE, SHAPE_FONT_SIZE_BOLD,
    SHAPE_PREFIX_LABEL_RECT, LABEL_RECT_DEFAULT_WIDTH, LABEL_RECT_DEFAULT_HEIGHT,
    RECT_COLOR_FILL, RECT_COLOR_BORDER, RECT_BORDER_WIDTH, RECT_CORNER_RADIUS,
    TEXT_COLOR_TEXT,
    ATTR_TOP_LABEL, ATTR_BOTTOM_LABEL, ATTR_LEFT_LABEL, ATTR_RIGHT_LABEL
)


class LabeledWidget(Widget):
    """
    Hình chữ nhật có nhãn văn bản ở 4 phía biên (Ánh xạ từ LabeledWidget.java / labelrect.gif).
    """
    PREFIX = SHAPE_PREFIX_LABEL_RECT

    def __init__(self, name: str = f"{SHAPE_PREFIX_LABEL_RECT}1", parent=None,
                 width: float = LABEL_RECT_DEFAULT_WIDTH, height: float = LABEL_RECT_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self._init_handles()

        # Khởi tạo 4 nhãn mặc định đều là rỗng (chuẩn 1:1 JPAKMA)
        if not self.model.contains(ATTR_TOP_LABEL):
            self.model.put(ATTR_TOP_LABEL, "")
        if not self.model.contains(ATTR_BOTTOM_LABEL):
            self.model.put(ATTR_BOTTOM_LABEL, "")
        if not self.model.contains(ATTR_LEFT_LABEL):
            self.model.put(ATTR_LEFT_LABEL, "")
        if not self.model.contains(ATTR_RIGHT_LABEL):
            self.model.put(ATTR_RIGHT_LABEL, "")

    def boundingRect(self) -> QRectF:
        """Mở rộng boundingRect để bao trọn 4 nhãn biên ngoài hình chữ nhật."""
        r = super().boundingRect()
        return r.adjusted(-45.0, -20.0, 45.0, 20.0)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ thân hình chữ nhật
        fill_color = self.color
        painter.setBrush(QBrush(fill_color if fill_color else QColor(RECT_COLOR_FILL)))
        border_col = self.model.get("bordercolor", RECT_COLOR_BORDER)
        painter.setPen(QPen(QColor(border_col), RECT_BORDER_WIDTH))
        painter.drawRoundedRect(r, RECT_CORNER_RADIUS, RECT_CORNER_RADIUS)

        # Viền chọn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), RECT_CORNER_RADIUS, RECT_CORNER_RADIUS)

        # 2. Vẽ 4 nhãn văn bản ở 4 biên
        font = QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD)
        painter.setFont(font)
        painter.setPen(QPen(QColor(TEXT_COLOR_TEXT)))

        top_txt = self.model.get(ATTR_TOP_LABEL, "")
        if top_txt:
            top_rect = QRectF(r.left(), r.top() - 16.0, r.width(), 14.0)
            painter.drawText(top_rect, Qt.AlignmentFlag.AlignCenter, str(top_txt))

        bot_txt = self.model.get(ATTR_BOTTOM_LABEL, "")
        if bot_txt:
            bot_rect = QRectF(r.left(), r.bottom() + 2.0, r.width(), 14.0)
            painter.drawText(bot_rect, Qt.AlignmentFlag.AlignCenter, str(bot_txt))

        left_txt = self.model.get(ATTR_LEFT_LABEL, "")
        if left_txt:
            left_rect = QRectF(r.left() - 40.0, r.top(), 36.0, r.height())
            painter.drawText(left_rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, str(left_txt))

        right_txt = self.model.get(ATTR_RIGHT_LABEL, "")
        if right_txt:
            right_rect = QRectF(r.right() + 4.0, r.top(), 36.0, r.height())
            painter.drawText(right_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, str(right_txt))

        painter.restore()

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho LabeledWidget (OrtSheet, WinkelSheet, FarbSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.winkel_sheet import WinkelSheet
        from gui.dlg.farb_sheet import FarbSheet

        pd = PropertyDialog(self.model, parent=parent)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(WinkelSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        return pd

    def contextMenuEvent(self, event):
        """Menu ngữ cảnh với menu con chỉnh sửa nhãn 4 phía (Ánh xạ getContextMenu() từ LabeledWidget.java)."""
        from PyQt6.QtWidgets import QMenu, QInputDialog
        from util.constants import MENU_PROPERTIES, MENU_ROTATE, MENU_DELETE

        menu = QMenu()
        act_props = menu.addAction(MENU_PROPERTIES)

        # Menu con quản lý nhãn (Labels... -> Top, Bottom, Left, Right)
        sub_labels = menu.addMenu("Labels...")
        act_top = sub_labels.addAction("Top label...")
        act_bot = sub_labels.addAction("Bottom label...")
        act_left = sub_labels.addAction("Left label...")
        act_right = sub_labels.addAction("Right label...")

        # Xoay
        act_rot = None
        if self._rotate_modifier is not None:
            act_rot = menu.addAction("Exit Rotate")
        else:
            act_rot = menu.addAction(MENU_ROTATE)

        menu.addSeparator()
        act_del = menu.addAction(MENU_DELETE)

        chosen = menu.exec(event.screenPos())
        if chosen == act_props:
            self.open_properties_dialog()
        elif chosen == act_top:
            self._edit_label_dialog(ATTR_TOP_LABEL, "Top label")
        elif chosen == act_bot:
            self._edit_label_dialog(ATTR_BOTTOM_LABEL, "Bottom label")
        elif chosen == act_left:
            self._edit_label_dialog(ATTR_LEFT_LABEL, "Left label")
        elif chosen == act_right:
            self._edit_label_dialog(ATTR_RIGHT_LABEL, "Right label")
        elif act_rot and chosen == act_rot:
            if self._rotate_modifier is not None:
                self.exit_rotate_mode()
            else:
                self.enter_rotate_mode()
        elif chosen == act_del:
            if self.scene() and hasattr(self.scene(), "delete_selected"):
                self.setSelected(True)
                self.scene().delete_selected()
        event.accept()

    def _edit_label_dialog(self, attr_name: str, label_title: str):
        """Hộp thoại nhập nội dung nhãn (Ánh xạ EditWidgetLabelAction.java)."""
        from PyQt6.QtWidgets import QInputDialog
        cur_val = str(self.model.get(attr_name, "") or "")
        parent_widget = self.scene().views()[0] if (self.scene() and self.scene().views()) else None
        text, ok = QInputDialog.getText(parent_widget, f"Edit {label_title}", "Please enter a label text:", text=cur_val)
        if ok:
            self.model.put(attr_name, text)
            self.prepareGeometryChange()
            self.update()
