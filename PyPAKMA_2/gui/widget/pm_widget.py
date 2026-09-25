"""
Ánh xạ từ PMWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Lớp cơ sở cho toàn bộ các Widget mô hình vật lý (Tab Model).
Hỗ trợ:
  - Khởi tạo từ tên chuỗi hoặc từ WidgetModel.
  - Tích hợp Nhãn tên thông minh di động (PMLabelItem) và khôi phục nhãn từ XML (.pap / .pm).
  - Cổng kết nối tròn (Terminals) chuẩn JPAKMA (In = đỏ, Out = xanh lá).
  - Thuật toán tính giao điểm viền biên (get_boundary_point) để mũi tên không đè lên icon.
  - Viền chọn nét đứt kèm 4 góc neo chuẩn PMWidgetModifier.
"""
from typing import Any, Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush

from gui.widget.widget import Widget
from gui.widget.pm_label_item import PMLabelItem
from util.constants import (
    COLOR_SELECTION_BORDER,
    PM_COLOR_FILL, PM_COLOR_BORDER, PM_BORDER_WIDTH,
    PM_TERMINAL_RADIUS, PM_TERMINAL_COLOR_IN, PM_TERMINAL_COLOR_OUT,
    PM_GENERIC_SIZE
)


class PMWidget(Widget):
    """
    Lớp cơ sở cho các Widget mô hình vật lý (Tab Model).
    Ánh xạ từ PMWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
    """
    IS_PM_WIDGET = True

    def __init__(self, name: Any, icon_id: str, width: float = PM_GENERIC_SIZE, height: float = PM_GENERIC_SIZE, parent=None):
        self._model = None
        if hasattr(name, "name") and hasattr(name, "get"):
            # Đối tượng WidgetModel được truyền vào
            self._model = name
            actual_name = str(name.name)
        else:
            actual_name = str(name)

        self._width = width
        self._height = height
        self._name = actual_name
        super().__init__(name=self._model if self._model is not None else actual_name,
                         icon_id=icon_id, parent=parent, width=width, height=height, model=self._model)
        self.is_resizable = False  # Các khối PM trong Java có kích thước cố định
        self.formula = "0"
        self.value = 0.0
        self.unit = ""
        self.description = ""

        # Gán JAVA_CLASS chuẩn vào model để bảo toàn kiểu khối khi lưu file
        java_cls = getattr(self, "JAVA_CLASS", f"de.uniwuerzburg.physik.pakma.gui.widget.{self.__class__.__name__}")
        if self.model:
            if not getattr(self.model, "widget_type", ""):
                self.model.widget_type = java_cls
            self.model.put("__CLASS__", java_cls)
            self.model.put("__PID__", "PM")

        # Màu sắc và kiểu dáng đồ họa vector chuẩn JPAKMA
        self.fill_color = QColor(PM_COLOR_FILL)
        self.border_color = QColor(PM_COLOR_BORDER)
        self.border_width = PM_BORDER_WIDTH

        # Khởi tạo Smart Draggable Label (Nhãn tên thông minh di động)
        default_offset = self.get_default_label_offset()
        display_label = self._model.display_name if self._model else actual_name
        self.label_item = PMLabelItem(self, text=display_label, default_offset=default_offset)
        self.label_pos = default_offset

        if self._model:
            self.load_from_model(self._model)

    def load_from_model(self, wm):
        """Khôi phục vị trí nhãn, giá trị và biểu thức từ WidgetModel."""
        if not wm:
            return
        self.model = wm
        self._model = wm
        if hasattr(self, "label_item") and self.label_item:
            self.label_item.set_text(wm.display_name)
        if hasattr(wm, "x") and hasattr(wm, "y"):
            self.setPos(float(wm.x), float(wm.y))
        if hasattr(wm, "expression") and wm.expression:
            self.formula = wm.expression
        elif wm.get("formula"):
            self.formula = str(wm.get("formula"))
        if hasattr(wm, "start") and wm.start is not None:
            try:
                self.initial_value = float(wm.start)
            except (ValueError, TypeError):
                pass
        elif wm.get("start") is not None:
            try:
                self.initial_value = float(wm.get("start"))
            except (ValueError, TypeError):
                pass

        # Ưu tiên lấy giá trị từ model data: val, value, hoặc formula
        raw_val = wm.data.get("val") if hasattr(wm, "data") else None
        if raw_val is None and hasattr(wm, "data"):
            raw_val = wm.data.get("value")
        if raw_val is None and hasattr(wm, "data"):
            raw_val = wm.data.get("formula")

        if raw_val is not None:
            try:
                self.value = float(raw_val)
            except (ValueError, TypeError):
                pass

        # 1. Kiểm tra nếu có tọa độ di chuyển thông minh chính xác (label_pos)
        label_pos = wm.get("label_pos")
        if label_pos and isinstance(label_pos, (tuple, list)) and len(label_pos) >= 2:
            self.set_label_pos(QPointF(float(label_pos[0]), float(label_pos[1])))
        # 2. Hoặc nếu dự án cũ từ Java JPAKMA có toplabel / bottomlabel
        elif wm.get("toplabel"):
            self.set_label_pos(QPointF(0, -self._height / 2 - 10))
        elif wm.get("bottomlabel"):
            self.set_label_pos(QPointF(0, self._height / 2 + 10))

    def get_default_label_offset(self) -> QPointF:
        """Tọa độ mặc định của nhãn tên: bên dưới khối cho các khối có icon."""
        return QPointF(0, self._height / 2 + 10)

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, val: str):
        self._name = str(val)
        if hasattr(self, "model") and self.model:
            self.model.name = self._name

    @property
    def display_name(self) -> str:
        if hasattr(self, "model") and self.model:
            return self.model.display_name
        return getattr(self, "_display_name", self._name)

    def set_display_name(self, name: str):
        self._display_name = name
        if hasattr(self, "model") and self.model:
            self.model.put("__NAME__", name)
        if hasattr(self, "label_item") and self.label_item is not None:
            self.label_item.set_text(name)

    def set_label_pos(self, pos: QPointF):
        """Thiết lập tọa độ di chuyển nhãn."""
        if hasattr(self, "label_item") and self.label_item is not None:
            self.label_item.setPos(pos)
            self.label_pos = pos

    def get_label_pos(self) -> QPointF:
        """Lấy tọa độ di chuyển nhãn tương đối với khối cha."""
        if hasattr(self, "label_item") and self.label_item is not None:
            return self.label_item.pos()
        return self.get_default_label_offset()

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
            painter.setBrush(QBrush(QColor(PM_COLOR_FILL)))
            painter.drawEllipse(p_in, r, r)
            painter.setBrush(QBrush(QColor(PM_TERMINAL_COLOR_IN)))
            painter.drawEllipse(p_in, r * 0.5, r * 0.5)

        # Cổng ra bên phải (Output Terminal - Xanh lá)
        if has_output:
            p_out = self.get_output_terminal_pos()
            painter.setBrush(QBrush(QColor(PM_COLOR_FILL)))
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

    def create_property_dialog(self, parent=None):
        """Các khối PMWidget trong Tab Model sử dụng DIALOG_CLASS chuyên biệt (PMConstantDialog, PMFunctionDialog...)."""
        return None

