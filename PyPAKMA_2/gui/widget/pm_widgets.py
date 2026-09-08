"""
Ánh xạ từ PMWidget.java và các lớp con PM*Widget.java trong JPAKMA.
Định nghĩa toàn bộ các khối Node mô hình vật lý trên Tab Model.
Mỗi Widget là một khối linh kiện sơ đồ (Diagram Block) đồ họa vector sắc nét chuẩn 1:1 với Java:
  - PMConstantWidget: Khối tròn vector nền trắng, viền xanh, tên hằng số ở giữa.
  - PMFunctionWidget: Khối chữ nhật vector có vạch ngăn khoang 80% (xSegmentLine).
  - PMCumulateWidget: Khối tích phân vector với xilanh/ống bơm (spritze polygon) và ký hiệu ∫.
  - PMVariationWidget: Khối biến thiên với 2 khoang hội tụ.
  - PMMeasureWidget, PMAdoptWidget, PMSteerWidget, PMTriggerWidget: Các khối chức năng đặc thù.
Hỗ trợ cổng kết nối (Terminals) và thuật toán tính giao điểm viền biên (Boundary Clipping).
"""
import math
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont, QPolygonF
)

from gui.widget.widget import Widget
from gui.dlg import (
    PMConstantDialog, PMFunctionDialog, PMCumulateDialog,
    PMVariationDialog, PMMeasureDialog, PMAdoptDialog,
    PMSteerDialog, PMTriggerDialog
)
from util.constants import (
    Icons,
    COLOR_SELECTION_BORDER,
    PM_COLOR_FILL, PM_COLOR_BORDER, PM_BORDER_WIDTH,
    PM_TERMINAL_COLOR_IN, PM_TERMINAL_COLOR_OUT, PM_TERMINAL_RADIUS,
    PM_CONSTANT_SIZE, PM_FUNCTION_WIDTH, PM_FUNCTION_HEIGHT,
    PM_CUMULATE_WIDTH, PM_CUMULATE_HEIGHT,
    PM_VARIATION_WIDTH, PM_VARIATION_HEIGHT, PM_GENERIC_SIZE,
    PM_PREFIX_CONSTANT, PM_PREFIX_FUNCTION, PM_PREFIX_ACCUMULATE,
    PM_PREFIX_VARIATION, PM_PREFIX_MEASURE, PM_PREFIX_ADOPT,
    PM_PREFIX_STEER, PM_PREFIX_TRIGGER,
    DEFAULT_CONSTANT_VALUE, DEFAULT_FUNCTION_FORMULA, DEFAULT_ACCUMULATE_INITIAL
)


class PMWidget(Widget):
    """
    Lớp cơ sở cho các Widget mô hình vật lý (Tab Model).
    Ánh xạ từ PMWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
    """
    def __init__(self, name: str, icon_id: str, width: float = PM_GENERIC_SIZE, height: float = PM_GENERIC_SIZE, parent=None):
        self._width = width
        self._height = height
        super().__init__(name=name, icon_id=icon_id, parent=parent, width=width, height=height)
        self.is_resizable = False  # Các khối PM trong Java có kích thước cố định
        self.formula = "0"
        self.value = 0.0
        self.unit = ""
        self.description = ""

        # Màu sắc và kiểu dáng đồ họa vector chuẩn JPAKMA
        self.fill_color = QColor(PM_COLOR_FILL)
        self.border_color = QColor(PM_COLOR_BORDER)
        self.border_width = PM_BORDER_WIDTH

    def rect(self) -> QRectF:
        """Khu vực hình học của khối linh kiện căn giữa tại (0, 0)."""
        return QRectF(-self._width / 2, -self._height / 2, self._width, self._height)

    def boundingRect(self) -> QRectF:
        """Vùng bao quanh mở rộng đủ chỗ cho viền, điểm chọn và cổng kết nối."""
        margin = 10.0
        return self.rect().adjusted(-margin, -margin, margin, margin)

    def get_input_terminal_pos(self) -> QPointF:
        """Vị trí cổng vào (In) ở mép trái khối theo tọa độ cục bộ."""
        return QPointF(-self._width / 2, 0)

    def get_output_terminal_pos(self) -> QPointF:
        """Vị trí cổng ra (Out) ở mép phải khối theo tọa độ cục bộ."""
        return QPointF(self._width / 2, 0)

    def get_boundary_point(self, target_scene_pos: QPointF) -> QPointF:
        """
        Tính toán giao điểm chính xác giữa tia nối (từ tâm Node tới target_scene_pos)
        với đường biên hình học bên ngoài của Node (theo tọa độ cục bộ).
        Giúp mũi tên Effect Arrow chạm đúng mép khối và không bao giờ đè lên nội dung.
        """
        delta = target_scene_pos - self.scenePos()
        dx = delta.x()
        dy = delta.y()
        hw = self._width / 2
        hh = self._height / 2

        if abs(dx) < 1e-6 and abs(dy) < 1e-6:
            return QPointF(hw, 0)

        # Tính giao điểm với 4 cạnh của hình chữ nhật bao quanh
        if abs(dx * hh) >= abs(dy * hw):
            sign_x = 1.0 if dx > 0 else -1.0
            return QPointF(sign_x * hw, dy * (sign_x * hw / dx))
        else:
            sign_y = 1.0 if dy > 0 else -1.0
            return QPointF(dx * (sign_y * hh / dy), sign_y * hh)

    def draw_terminals(self, painter: QPainter, has_input: bool = True, has_output: bool = True):
        """Vẽ các cổng kết nối (Terminals) tròn nhỏ ở mép khối chuẩn JPAKMA."""
        r = PM_TERMINAL_RADIUS
        painter.setPen(QPen(self.border_color, 1.2))

        # Cổng vào bên trái (Input Terminal - Đỏ)
        if has_input:
            p_in = self.get_input_terminal_pos()
            painter.setBrush(QBrush(QColor("#FFFFFF")))
            painter.drawEllipse(p_in, r, r)
            painter.setBrush(QBrush(QColor(PM_TERMINAL_COLOR_IN)))
            painter.drawEllipse(p_in, r * 0.5, r * 0.5)

        # Cổng ra bên phải (Output Terminal - Xanh lá)
        if has_output:
            p_out = self.get_output_terminal_pos()
            painter.setBrush(QBrush(QColor("#FFFFFF")))
            painter.drawEllipse(p_out, r, r)
            painter.setBrush(QBrush(QColor(PM_TERMINAL_COLOR_OUT)))
            painter.drawEllipse(p_out, r * 0.5, r * 0.5)

    def draw_selection(self, painter: QPainter):
        """Vẽ viền chọn thanh lịch (viền nét đứt tinh tế, không phủ màu mờ đục)."""
        if self.isSelected():
            sel_rect = self.rect().adjusted(-3, -3, 3, 3)
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.5, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(sel_rect, 3, 3)

            # 4 điểm góc nhỏ màu xanh đậm chuẩn PMWidgetModifier
            dot_size = 4.0
            painter.setBrush(QBrush(QColor(COLOR_SELECTION_BORDER)))
            painter.setPen(Qt.PenStyle.NoPen)
            for pt in [sel_rect.topLeft(), sel_rect.topRight(), sel_rect.bottomLeft(), sel_rect.bottomRight()]:
                painter.drawRect(QRectF(pt.x() - dot_size / 2, pt.y() - dot_size / 2, dot_size, dot_size))


class PMConstantWidget(PMWidget):
    """
    Thẻ Hằng số - Ánh xạ từ PMConstantWidget.java.
    Đồ họa: Khối tròn vector nền trắng, viền xanh đậm 2px, tên hằng số in giữa.
    """
    PREFIX = PM_PREFIX_CONSTANT
    DIALOG_CLASS = PMConstantDialog

    def __init__(self, name: str = f"{PM_PREFIX_CONSTANT}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_CONSTANT,
                         width=PM_CONSTANT_SIZE, height=PM_CONSTANT_SIZE, parent=parent)
        self.value = DEFAULT_CONSTANT_VALUE

    def get_boundary_point(self, target_scene_pos: QPointF) -> QPointF:
        """Giao điểm chính xác với đường tròn bán kính r."""
        delta = target_scene_pos - self.scenePos()
        angle = math.atan2(delta.y(), delta.x())
        radius = self._width / 2
        return QPointF(radius * math.cos(angle), radius * math.sin(angle))

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()
        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawEllipse(r)

        # In tên hằng số ở chính giữa vòng tròn
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.setPen(QPen(QColor("#0F172A")))
        painter.drawText(r, Qt.AlignmentFlag.AlignCenter, self.name)

        # Cổng ra bên phải (Hằng số chỉ có Output)
        self.draw_terminals(painter, has_input=False, has_output=True)
        self.draw_selection(painter)
        painter.restore()


class PMFunctionWidget(PMWidget):
    """
    Thẻ Hàm số toán học - Ánh xạ từ PMFunctionWidget.java.
    Đồ họa: Khối chữ nhật nền trắng viền xanh, vạch ngăn khoang 80% (xSegmentLine).
    """
    PREFIX = PM_PREFIX_FUNCTION
    DIALOG_CLASS = PMFunctionDialog

    def __init__(self, name: str = f"{PM_PREFIX_FUNCTION}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_FUNCTION,
                         width=PM_FUNCTION_WIDTH, height=PM_FUNCTION_HEIGHT, parent=parent)
        self.formula = DEFAULT_FUNCTION_FORMULA

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()
        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawRect(r)

        # Vạch ngăn đứng tại 80% chiều rộng chuẩn JPAKMA
        x_seg = r.left() + r.width() * 0.8
        painter.drawLine(QPointF(x_seg, r.top()), QPointF(x_seg, r.bottom()))

        # In tên hàm trong khoang bên trái
        text_area = QRectF(r.left() + 2, r.top() + 2, r.width() * 0.76, r.height() - 4)
        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.DemiBold))
        painter.setPen(QPen(QColor("#0F172A")))
        painter.drawText(text_area, Qt.AlignmentFlag.AlignCenter, self.name)

        # Cổng vào bên trái, Cổng ra bên phải
        self.draw_terminals(painter, has_input=True, has_output=True)
        self.draw_selection(painter)
        painter.restore()


class PMCumulateWidget(PMWidget):
    """
    Thẻ Tích phân / Tích lũy - Ánh xạ từ PMCumulateWidget.java.
    Đồ họa: Khối hình xilanh tích phân gồm hộp lồng nhau và ống bơm (spritze polygon) cùng ký hiệu ∫.
    """
    PREFIX = PM_PREFIX_ACCUMULATE
    DIALOG_CLASS = PMCumulateDialog

    def __init__(self, name: str = f"{PM_PREFIX_ACCUMULATE}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_ACCUMULATE,
                         width=PM_CUMULATE_WIDTH, height=PM_CUMULATE_HEIGHT, parent=parent)
        self.initial_value = DEFAULT_ACCUMULATE_INITIAL

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()
        w = r.width()
        h = r.height()

        # Thuật toán tính kích thước xilanh chuẩn 1:1 từ PMCumulateWidget.java
        box_size = h - self.border_width - 1
        x_outer = r.right() - box_size - 1
        y_outer = r.top() + 1
        y_inner = y_outer + h / 6
        inner_size = h - 2 * (h / 6)
        x_inner = x_outer + (box_size - inner_size) / 2
        mid_y = r.center().y()

        spritze = QPolygonF([
            QPointF(r.left() + 2, mid_y - 0.22 * h),
            QPointF(x_outer + 0.05 * w, mid_y - 0.22 * h),
            QPointF(x_inner + 0.10 * w, mid_y),
            QPointF(x_outer + 0.05 * w, mid_y + 0.22 * h),
            QPointF(r.left() + 2, mid_y + 0.22 * h),
        ])

        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))

        # Vẽ 2 khối hộp bên phải
        painter.drawRect(QRectF(x_outer, y_outer, box_size, box_size))
        painter.drawRect(QRectF(x_inner, y_inner, inner_size, inner_size))

        # Vẽ hình ống tiêm / xilanh tích phân bên trái
        painter.drawPolygon(spritze)

        # In ký hiệu tích phân ∫ trong khoang nhỏ
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.setPen(QPen(QColor("#0F172A")))
        painter.drawText(QRectF(x_inner, y_inner, inner_size, inner_size), Qt.AlignmentFlag.AlignCenter, "∫")

        # In tên biến trong khoang xilanh bên trái
        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        painter.drawText(QRectF(r.left() + 4, mid_y - 8, x_outer - r.left() - 4, 16), Qt.AlignmentFlag.AlignCenter, self.name)

        self.draw_terminals(painter, has_input=True, has_output=True)
        self.draw_selection(painter)
        painter.restore()


class PMVariationWidget(PMWidget):
    """
    Thẻ Biến thiên - Ánh xạ từ PMVariationWidget.java.
    Đồ họa: Khối hàm bên trái nối 2 đường hội tụ sang khối biến thiên bên phải.
    """
    PREFIX = PM_PREFIX_VARIATION
    DIALOG_CLASS = PMVariationDialog

    def __init__(self, name: str = f"{PM_PREFIX_VARIATION}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_VARIATION,
                         width=PM_VARIATION_WIDTH, height=PM_VARIATION_HEIGHT, parent=parent)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()
        w = r.width()
        h = r.height()

        # Thuật toán chuẩn từ PMVariationWidget.java
        w_fg = 4.0 * w / 7
        x_fg = r.left() + self.border_width / 2
        y_fg = r.top() + self.border_width / 2
        width_fg = w_fg - self.border_width - 1
        height_fg = h - self.border_width - 1
        x_seg = x_fg + width_fg * 0.8

        height_dg = 2.0 * h / 3 - self.border_width - 1
        width_dg = height_dg
        x_dg = r.right() - width_dg - self.border_width
        y_dg = r.top() + (h - height_dg) / 2

        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))

        # Hộp chức năng bên trái
        painter.drawRect(QRectF(x_fg, y_fg, width_fg, height_fg))
        painter.drawLine(QPointF(x_seg, y_fg), QPointF(x_seg, y_fg + height_fg))

        # 2 đường thẳng hội tụ
        painter.drawLine(QPointF(x_fg + width_fg, y_dg), QPointF(x_dg, r.center().y()))
        painter.drawLine(QPointF(x_fg + width_fg, r.bottom() - (y_dg - r.top())), QPointF(x_dg, r.center().y()))

        # Hộp biến thiên bên phải
        painter.drawRect(QRectF(x_dg, y_dg, width_dg, height_dg))

        # Tên biến trong hộp trái
        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.DemiBold))
        painter.setPen(QPen(QColor("#0F172A")))
        painter.drawText(QRectF(x_fg + 2, y_fg + 2, width_fg * 0.76, height_fg - 4), Qt.AlignmentFlag.AlignCenter, self.name)

        self.draw_terminals(painter, has_input=True, has_output=True)
        self.draw_selection(painter)
        painter.restore()


class PMMeasureWidget(PMWidget):
    """
    Thẻ Đo lường cảm biến - Ánh xạ từ PMMeasureWidget.java.
    Đồ họa: Khối vuông viền xanh, thước đo và đồng hồ kim mini bên trong.
    """
    PREFIX = PM_PREFIX_MEASURE
    DIALOG_CLASS = PMMeasureDialog

    def __init__(self, name: str = f"{PM_PREFIX_MEASURE}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_MEASURE,
                         width=PM_GENERIC_SIZE, height=PM_GENERIC_SIZE, parent=parent)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()
        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawRect(r)

        # Vẽ thước đo và vòng đồng hồ đo lường mini (từ PMMeasureWidget.java)
        rw = r.width()
        painter.drawLine(QPointF(r.left() + 0.25 * rw, r.top() + 0.25 * rw),
                         QPointF(r.left() + 0.70 * rw, r.top() + 0.25 * rw))
        painter.drawEllipse(QRectF(r.left() + 0.35 * rw, r.top() + 0.35 * rw, 0.3 * rw, 0.3 * rw))

        painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        painter.setPen(QPen(QColor("#0F172A")))
        painter.drawText(QRectF(r.left() + 2, r.bottom() - 12, rw - 4, 10), Qt.AlignmentFlag.AlignCenter, self.name)

        self.draw_terminals(painter, has_input=False, has_output=True)
        self.draw_selection(painter)
        painter.restore()


class PMAdoptWidget(PMWidget):
    """
    Thẻ Kế thừa giá trị - Ánh xạ từ PMAdoptWidget.java.
    Đồ họa: Khối vuông vector với công tắc chuyển mạch bên trong.
    """
    PREFIX = PM_PREFIX_ADOPT
    DIALOG_CLASS = PMAdoptDialog

    def __init__(self, name: str = f"{PM_PREFIX_ADOPT}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_ADOPT,
                         width=PM_GENERIC_SIZE, height=PM_GENERIC_SIZE, parent=parent)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()
        rw = r.width()
        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawRect(r)

        # Ký hiệu công tắc chuyển tiếp (từ PMAdoptWidget.java)
        cy = r.center().y()
        painter.drawLine(QPointF(r.left() + 0.20 * rw, cy), QPointF(r.left() + 0.40 * rw, cy))
        painter.drawLine(QPointF(r.left() + 0.40 * rw, cy), QPointF(r.left() + 0.55 * rw, r.top() + 0.25 * rw))
        painter.drawLine(QPointF(r.left() + 0.65 * rw, cy), QPointF(r.left() + 0.80 * rw, cy))
        painter.setBrush(QBrush(self.border_color))
        painter.drawEllipse(QPointF(r.left() + 0.70 * rw, cy), 2, 2)

        painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        painter.setPen(QPen(QColor("#0F172A")))
        painter.drawText(QRectF(r.left() + 2, r.bottom() - 12, rw - 4, 10), Qt.AlignmentFlag.AlignCenter, self.name)

        self.draw_terminals(painter, has_input=True, has_output=True)
        self.draw_selection(painter)
        painter.restore()


class PMSteerWidget(PMWidget):
    """
    Thẻ Điều khiển - Ánh xạ từ PMSteerWidget.java.
    Đồ họa: Khối vuông vector với cần gạt joystick bên trong.
    """
    PREFIX = PM_PREFIX_STEER
    DIALOG_CLASS = PMSteerDialog

    def __init__(self, name: str = f"{PM_PREFIX_STEER}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_STEER,
                         width=PM_GENERIC_SIZE, height=PM_GENERIC_SIZE, parent=parent)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()
        rw = r.width()
        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawRect(r)

        # Cần gạt joystick (từ PMSteerWidget.java)
        poly = QPolygonF([
            QPointF(r.left() + 0.25 * rw, r.top() + 0.75 * rw),
            QPointF(r.left() + 0.75 * rw, r.top() + 0.75 * rw),
            QPointF(r.left() + 0.65 * rw, r.top() + 0.55 * rw),
            QPointF(r.left() + 0.35 * rw, r.top() + 0.55 * rw)
        ])
        painter.drawPolygon(poly)
        painter.drawLine(QPointF(r.center().x(), r.top() + 0.55 * rw),
                         QPointF(r.center().x(), r.top() + 0.28 * rw))
        painter.setBrush(QBrush(self.border_color))
        painter.drawEllipse(QPointF(r.center().x(), r.top() + 0.28 * rw), 2.5, 2.5)

        painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        painter.setPen(QPen(QColor("#0F172A")))
        painter.drawText(QRectF(r.left() + 2, r.bottom() - 12, rw - 4, 10), Qt.AlignmentFlag.AlignCenter, self.name)

        self.draw_terminals(painter, has_input=True, has_output=False)
        self.draw_selection(painter)
        painter.restore()


class PMTriggerWidget(PMWidget):
    """
    Thẻ Kích hoạt - Ánh xạ từ PMTriggerWidget.java.
    Đồ họa: Khối vuông vector với cờ kích hoạt bên trong.
    """
    PREFIX = PM_PREFIX_TRIGGER
    DIALOG_CLASS = PMTriggerDialog

    def __init__(self, name: str = f"{PM_PREFIX_TRIGGER}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_TRIGGER,
                         width=PM_GENERIC_SIZE, height=PM_GENERIC_SIZE, parent=parent)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        r = self.rect()
        rw = r.width()
        painter.setBrush(QBrush(self.fill_color))
        painter.setPen(QPen(self.border_color, self.border_width))
        painter.drawRect(r)

        # Thanh cờ kích hoạt (từ PMTriggerWidget.java)
        painter.fillRect(QRectF(r.left() + 0.30 * rw, r.top() + 0.22 * rw, 0.40 * rw, 0.56 * rw),
                         QBrush(self.border_color))

        painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        painter.setPen(QPen(QColor("#FFFFFF")))
        painter.drawText(QRectF(r.left() + 0.30 * rw, r.top() + 0.22 * rw, 0.40 * rw, 0.56 * rw),
                         Qt.AlignmentFlag.AlignCenter, self.name)

        self.draw_terminals(painter, has_input=True, has_output=True)
        self.draw_selection(painter)
        painter.restore()


# Bảng ánh xạ từ mã công cụ trên Palette sang lớp Widget tương ứng
PM_WIDGET_MAP = {
    Icons.PM_CONSTANT: PMConstantWidget,
    Icons.PM_FUNCTION: PMFunctionWidget,
    Icons.PM_ACCUMULATE: PMCumulateWidget,
    Icons.PM_VARIATION: PMVariationWidget,
    Icons.PM_MEASURE: PMMeasureWidget,
    Icons.PM_ADOPT: PMAdoptWidget,
    Icons.PM_STEER: PMSteerWidget,
    Icons.PM_TRIGGER: PMTriggerWidget,
}
