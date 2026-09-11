"""
Ánh xạ từ ScrollbarWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (scrollbar.gif).
Thanh trượt điều khiển số liệu trên Canvas hoạt họa.
"""
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QLinearGradient, QPolygonF

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    INPUT_PREFIX_SCROLLBAR, SCROLLBAR_DEFAULT_WIDTH, SCROLLBAR_DEFAULT_HEIGHT,
    SCROLLBAR_COLOR_TRACK, SCROLLBAR_COLOR_THUMB_TOP, SCROLLBAR_COLOR_THUMB_MID,
    SCROLLBAR_COLOR_THUMB_BOT, SCROLLBAR_COLOR_THUMB_BORDER, SCROLLBAR_COLOR_GRIP,
    SCROLLBAR_COLOR_BORDER, SCROLLBAR_COLOR_ARROW
)


class ScrollbarWidget(Widget):
    """
    Thanh trượt điều khiển số liệu trên Canvas (Ánh xạ 1:1 từ ScrollbarWidget.java / scrollbar.gif).
    Hỗ trợ tự động chuyển đổi giữa thanh trượt Dọc (Vertical, mặc định) và Ngang (Horizontal) theo tỷ lệ w/h.
    """
    PREFIX = INPUT_PREFIX_SCROLLBAR

    def __init__(self, name: str = f"{INPUT_PREFIX_SCROLLBAR}1", parent=None,
                 width: float = SCROLLBAR_DEFAULT_WIDTH, height: float = SCROLLBAR_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self._init_handles()

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()
        is_vertical = r.height() >= r.width()

        # 1. Vẽ rãnh trượt nền ngoài (Track Background)
        painter.setBrush(QBrush(QColor(SCROLLBAR_COLOR_TRACK)))
        painter.setPen(QPen(QColor(SCROLLBAR_COLOR_BORDER), 1.0))
        painter.drawRect(r)

        if is_vertical:
            # === CHẾ ĐỘ THANH TRƯỢT DỌC (VERTICAL) ===
            btn_h = min(14.0, max(8.0, r.height() * 0.22))

            # Nút mũi tên trên (Top Button)
            top_btn_r = QRectF(r.left(), r.top(), r.width(), btn_h)
            painter.setPen(QPen(QColor(SCROLLBAR_COLOR_BORDER), 0.8))
            painter.drawLine(QPointF(r.left(), top_btn_r.bottom()), QPointF(r.right(), top_btn_r.bottom()))

            cx = r.center().x()
            top_cy = top_btn_r.center().y()
            arrow_w = min(7.0, r.width() * 0.4)
            arrow_h = min(4.5, btn_h * 0.5)
            up_arrow = QPolygonF([
                QPointF(cx, top_cy - arrow_h / 2.0),
                QPointF(cx - arrow_w / 2.0, top_cy + arrow_h / 2.0),
                QPointF(cx + arrow_w / 2.0, top_cy + arrow_h / 2.0)
            ])
            painter.setBrush(QBrush(QColor(SCROLLBAR_COLOR_ARROW)))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawPolygon(up_arrow)

            # Nút mũi tên dưới (Bottom Button)
            bot_btn_r = QRectF(r.left(), r.bottom() - btn_h, r.width(), btn_h)
            painter.setPen(QPen(QColor(SCROLLBAR_COLOR_BORDER), 0.8))
            painter.drawLine(QPointF(r.left(), bot_btn_r.top()), QPointF(r.right(), bot_btn_r.top()))

            bot_cy = bot_btn_r.center().y()
            down_arrow = QPolygonF([
                QPointF(cx, bot_cy + arrow_h / 2.0),
                QPointF(cx - arrow_w / 2.0, bot_cy - arrow_h / 2.0),
                QPointF(cx + arrow_w / 2.0, bot_cy - arrow_h / 2.0)
            ])
            painter.setBrush(QBrush(QColor(SCROLLBAR_COLOR_ARROW)))
            painter.drawPolygon(down_arrow)

            # Con trượt ở giữa (Thumb Elevator)
            avail_h = r.height() - 2 * btn_h
            if avail_h > 4.0:
                thumb_h = min(max(18.0, avail_h * 0.45), avail_h - 2.0)
                thumb_y = r.top() + btn_h + (avail_h - thumb_h) / 2.0
                thumb_r = QRectF(r.left() + 1.0, thumb_y, r.width() - 2.0, thumb_h)

                # Gradient màu xanh nhạt chuẩn giao diện Java Swing
                grad = QLinearGradient(thumb_r.topLeft(), thumb_r.bottomLeft())
                grad.setColorAt(0.0, QColor(SCROLLBAR_COLOR_THUMB_TOP))
                grad.setColorAt(0.5, QColor(SCROLLBAR_COLOR_THUMB_MID))
                grad.setColorAt(1.0, QColor(SCROLLBAR_COLOR_THUMB_BOT))
                painter.setBrush(QBrush(grad))
                painter.setPen(QPen(QColor(SCROLLBAR_COLOR_THUMB_BORDER), 1.0))
                painter.drawRect(thumb_r)

                # 3 rãnh gờ ngang đặc trưng trên thân con trượt (3 horizontal grip ridges)
                grip_cx = thumb_r.center().x()
                grip_cy = thumb_r.center().y()
                grip_w = min(18.0, thumb_r.width() * 0.65)
                painter.setPen(QPen(QColor(SCROLLBAR_COLOR_GRIP), 1.0))
                painter.drawLine(QPointF(grip_cx - grip_w / 2.0, grip_cy - 2.5),
                                 QPointF(grip_cx + grip_w / 2.0, grip_cy - 2.5))
                painter.drawLine(QPointF(grip_cx - grip_w / 2.0, grip_cy),
                                 QPointF(grip_cx + grip_w / 2.0, grip_cy))
                painter.drawLine(QPointF(grip_cx - grip_w / 2.0, grip_cy + 2.5),
                                 QPointF(grip_cx + grip_w / 2.0, grip_cy + 2.5))

        else:
            # === CHẾ ĐỘ THANH TRƯỢT NGANG (HORIZONTAL) ===
            btn_w = min(14.0, max(8.0, r.width() * 0.22))

            # Nút mũi tên trái (Left Button)
            left_btn_r = QRectF(r.left(), r.top(), btn_w, r.height())
            painter.setPen(QPen(QColor(SCROLLBAR_COLOR_BORDER), 0.8))
            painter.drawLine(QPointF(left_btn_r.right(), r.top()), QPointF(left_btn_r.right(), r.bottom()))

            cy = r.center().y()
            left_cx = left_btn_r.center().x()
            arrow_w = min(4.5, btn_w * 0.5)
            arrow_h = min(7.0, r.height() * 0.4)
            left_arrow = QPolygonF([
                QPointF(left_cx - arrow_w / 2.0, cy),
                QPointF(left_cx + arrow_w / 2.0, cy - arrow_h / 2.0),
                QPointF(left_cx + arrow_w / 2.0, cy + arrow_h / 2.0)
            ])
            painter.setBrush(QBrush(QColor(SCROLLBAR_COLOR_ARROW)))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawPolygon(left_arrow)

            # Nút mũi tên phải (Right Button)
            right_btn_r = QRectF(r.right() - btn_w, r.top(), btn_w, r.height())
            painter.setPen(QPen(QColor(SCROLLBAR_COLOR_BORDER), 0.8))
            painter.drawLine(QPointF(right_btn_r.left(), r.top()), QPointF(right_btn_r.left(), r.bottom()))

            right_cx = right_btn_r.center().x()
            right_arrow = QPolygonF([
                QPointF(right_cx + arrow_w / 2.0, cy),
                QPointF(right_cx - arrow_w / 2.0, cy - arrow_h / 2.0),
                QPointF(right_cx - arrow_w / 2.0, cy + arrow_h / 2.0)
            ])
            painter.setBrush(QBrush(QColor(SCROLLBAR_COLOR_ARROW)))
            painter.drawPolygon(right_arrow)

            # Con trượt ở giữa (Thumb Elevator)
            avail_w = r.width() - 2 * btn_w
            if avail_w > 4.0:
                thumb_w = min(max(18.0, avail_w * 0.45), avail_w - 2.0)
                thumb_x = r.left() + btn_w + (avail_w - thumb_w) / 2.0
                thumb_r = QRectF(thumb_x, r.top() + 1.0, thumb_w, r.height() - 2.0)

                grad = QLinearGradient(thumb_r.topLeft(), thumb_r.topRight())
                grad.setColorAt(0.0, QColor(SCROLLBAR_COLOR_THUMB_TOP))
                grad.setColorAt(0.5, QColor(SCROLLBAR_COLOR_THUMB_MID))
                grad.setColorAt(1.0, QColor(SCROLLBAR_COLOR_THUMB_BOT))
                painter.setBrush(QBrush(grad))
                painter.setPen(QPen(QColor(SCROLLBAR_COLOR_THUMB_BORDER), 1.0))
                painter.drawRect(thumb_r)

                # 3 rãnh gờ dọc đặc trưng trên thân con trượt
                grip_cx = thumb_r.center().x()
                grip_cy = thumb_r.center().y()
                grip_h = min(18.0, thumb_r.height() * 0.65)
                painter.setPen(QPen(QColor(SCROLLBAR_COLOR_GRIP), 1.0))
                painter.drawLine(QPointF(grip_cx - 2.5, grip_cy - grip_h / 2.0),
                                 QPointF(grip_cx - 2.5, grip_cy + grip_h / 2.0))
                painter.drawLine(QPointF(grip_cx, grip_cy - grip_h / 2.0),
                                 QPointF(grip_cx, grip_cy + grip_h / 2.0))
                painter.drawLine(QPointF(grip_cx + 2.5, grip_cy - grip_h / 2.0),
                                 QPointF(grip_cx + 2.5, grip_cy + grip_h / 2.0))

        # Viền chọn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r.adjusted(1, 1, -1, -1))

        painter.restore()

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính cho ScrollbarWidget (ScrollBarDialogSheet, OrtSheet, FarbSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.scrollbar_dialog_sheet import ScrollBarDialogSheet
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet

        pd = PropertyDialog(self.model, parent=parent)
        pd.add_sheet(ScrollBarDialogSheet(pd))
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        return pd

