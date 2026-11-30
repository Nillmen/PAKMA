"""
Ánh xạ từ MouseMeasureWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Dụng cụ đo lường tọa độ chuột (Mouse Measure Tool) phục vụ các bài thí nghiệm vật lý tương tác.
"""
import os
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPixmap

from gui.widget.widget import Widget
from util.resource_manager import get_image_path
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    GAUGE_PREFIX_MOUSE, MOUSE_MEASURE_DEFAULT_SIZE,
    MOUSE_MEASURE_COLOR_BG, MOUSE_MEASURE_COLOR_BORDER,
    TEXT_COLOR_TEXT,
    Icons
)


class MouseMeasureWidget(Widget):
    """
    Dụng cụ đo tọa độ chuột trên Canvas (Ánh xạ từ MouseMeasureWidget.java / mouse.gif).
    """
    PREFIX = GAUGE_PREFIX_MOUSE

    def __init__(self, name: str = f"{GAUGE_PREFIX_MOUSE}1", parent=None,
                 width: float = MOUSE_MEASURE_DEFAULT_SIZE, height: float = MOUSE_MEASURE_DEFAULT_SIZE):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = False  # Kích thước cố định của icon đo chuột
        self.has_labels = True

        # Cấu hình thuộc tính đo chuột mặc định
        if not self.model.contains("active"):
            self.model.put("active", True)
            self.model.put("delay", 50)
            self.model.put("mouseX", 0.0)
            self.model.put("mouseY", 0.0)

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính cho MouseMeasureWidget (OrtSheet, FarbSheet, OnChangeScriptSheet).

        JPAKMA MouseMeasureWidget.java ke thừa InteractiveWidgetBase, mà
        InteractiveWidgetBase.createPropertyDialog() LUON them tab "Event script"
        o cuoi danh sach -> dung cu do chuot cung co the phat script khi gia tri
        (so do toa dong / delay) thay doi.
        """
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.on_change_script_sheet import OnChangeScriptSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        # JPAKMA InteractiveWidgetBase: tab Event script luon them cuoi (BACK).
        pd.add_sheet(OnChangeScriptSheet(pd))
        return pd

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Thử vẽ icon chuột từ resources/images/mouse.gif
        img_path = get_image_path(Icons.GAUGE_MOUSE)
        pix = QPixmap(img_path) if os.path.exists(img_path) else None

        if pix and not pix.isNull():
            # Căn giữa pixmap trong khung
            px = r.x() + (r.width() - pix.width()) / 2.0
            py = r.y() + (r.height() - pix.height()) / 2.0
            painter.drawPixmap(int(px), int(py), pix)
        else:
            # Fallback: Vẽ hình vector chuột máy tính thanh lịch
            body_r = r.adjusted(4.0, 3.0, -4.0, -3.0)
            painter.setBrush(QBrush(QColor(MOUSE_MEASURE_COLOR_BG)))
            painter.setPen(QPen(QColor(MOUSE_MEASURE_COLOR_BORDER), 1.5))
            painter.drawRoundedRect(body_r, 8.0, 8.0)

            # Rãnh phân cách 2 phím chuột
            mid_x = body_r.center().x()
            split_y = body_r.top() + body_r.height() * 0.4
            painter.drawLine(QPointF(mid_x, body_r.top()), QPointF(mid_x, split_y))
            painter.drawLine(QPointF(body_r.left(), split_y), QPointF(body_r.right(), split_y))

            # Con lăn chuột (Scroll Wheel)
            wheel_r = QRectF(mid_x - 1.5, body_r.top() + 3.0, 3.0, 6.0)
            painter.setBrush(QBrush(QColor(TEXT_COLOR_TEXT)))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(wheel_r, 1.0, 1.0)

        # Viền chọn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r.adjusted(1, 1, -1, -1))

        self._paint_border_labels(painter)
        painter.restore()
