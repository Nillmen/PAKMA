import os
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QPushButton, QToolButton, 
                             QScrollArea, QFrame, QHBoxLayout, QButtonGroup)
from PyQt6.QtGui import QIcon, QDrag, QPixmap
from PyQt6.QtCore import Qt, QMimeData, QByteArray, QSize

class DraggableButton(QToolButton):
    """Nút công cụ hỗ trợ Drag & Drop (thay vì QListWidgetItem)."""
    def __init__(self, name, icon_path, widget_class, parent=None):
        super().__init__(parent)
        self.widget_class = widget_class
        self.setToolTip(name)
        self.setIconSize(QSize(24, 24))
        self.setFixedSize(32, 32)
        if os.path.exists(icon_path):
            self.setIcon(QIcon(icon_path))
            self.icon_pixmap = QPixmap(icon_path)
        else:
            self.icon_pixmap = QPixmap()

    def mouseMoveEvent(self, event):
        if event.buttons() != Qt.MouseButton.LeftButton:
            return
            
        drag = QDrag(self)
        mime_data = QMimeData()
        mime_data.setData("application/x-animation-widget", QByteArray(self.widget_class.encode('utf-8')))
        
        if not self.icon_pixmap.isNull():
            drag.setPixmap(self.icon_pixmap.scaled(32, 32, Qt.AspectRatioMode.KeepAspectRatio))
            
        drag.setMimeData(mime_data)
        drag.exec(Qt.DropAction.CopyAction)
        super().mouseMoveEvent(event)

class CollapsibleGroup(QWidget):
    """Một nhóm công cụ có nút bấm tam giác để thu gọn/mở rộng giống JPAKMA gốc."""
    def __init__(self, img_dir, is_expanded=True, parent=None):
        super().__init__(parent)
        self.img_dir = img_dir
        self.is_expanded = is_expanded
        
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)
        
        # Nút thu gọn / mở rộng (dùng icon collapse1.gif / collapse0.gif)
        self.toggle_btn = QPushButton()
        self.toggle_btn.setFixedSize(32, 16)
        self.toggle_btn.setFlat(True)
        self.toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_btn.clicked.connect(self.toggle)
        self.layout.addWidget(self.toggle_btn, 0, Qt.AlignmentFlag.AlignHCenter)
        
        # Khung chứa các nút công cụ
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(0, 2, 0, 2)
        self.content_layout.setSpacing(2)
        self.content_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.layout.addWidget(self.content_widget)
        
        self.update_icon()
        self.content_widget.setVisible(self.is_expanded)
        
    def add_tool(self, tool_btn):
        self.content_layout.addWidget(tool_btn)
        
    def toggle(self):
        self.is_expanded = not self.is_expanded
        self.content_widget.setVisible(self.is_expanded)
        self.update_icon()
        
    def update_icon(self):
        icon_name = "collapse1.gif" if self.is_expanded else "collapse0.gif"
        icon_path = os.path.join(self.img_dir, icon_name)
        if os.path.exists(icon_path):
            self.toggle_btn.setIcon(QIcon(icon_path))

class AnimationPaletteWidget(QScrollArea):
    """Bảng công cụ Animation mô phỏng chính xác giao diện gốc JPAKMA."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.img_dir = os.path.join(self.base_dir, "resources", "images")
        
        self.setWidgetResizable(True)
        self.setMinimumWidth(45)
        self.setMaximumWidth(65)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self.main_widget = QWidget()
        self.main_layout = QVBoxLayout(self.main_widget)
        self.main_layout.setContentsMargins(4, 2, 2, 2)
        self.main_layout.setSpacing(2)
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        
        self.populate_tools()
        
        self.setWidget(self.main_widget)
        
    def populate_tools(self):
        # Nút Pointer nằm riêng biệt trên cùng
        ptr_path = os.path.join(self.img_dir, "pointer.gif")
        ptr_btn = DraggableButton("Pointer", ptr_path, "Pointer")
        self.main_layout.addWidget(ptr_btn)
        
        # --- Nhóm 1: UI Controls (Mặc định thu gọn) ---
        ui_tools = [
            ("ButtonWidget", "Button", "button.gif"),
            ("ChoiceWidget", "Radiobuttons", "choice.gif"),
            ("OptionWidget", "Checkboxes", "option.gif"),
            ("ScrollbarWidget", "Scrollbar", "scrollbar.gif"),
            ("TouchpadWidget", "2D Input", "touchpad.gif"),
            ("EditWidget", "Input field", "editfield.gif")
        ]
        ui_group = CollapsibleGroup(self.img_dir, is_expanded=False)
        self._add_tools_to_group(ui_tools, ui_group)
        self.main_layout.addWidget(ui_group)
        
        # --- Nhóm 2: Shapes & Drawing (Mặc định mở rộng) ---
        shape_tools = [
            ("RectWidget", "Rectangle", "rect.gif"),
            ("OvalWidget", "Oval", "oval.gif"),
            ("LabeledWidget", "Rectangle with labels", "labelrect.gif"),
            ("BarWidget", "Bar", "bar.gif"),
            ("SpringWidget", "Spring", "spring.gif"),
            ("ArrowWidget", "Arrow", "fatarrow.gif"),
            ("VectorWidget", "Vector", "simplearrow.gif"),
            ("ChainVectorWidget", "Chain vector", "chainarrow.gif"),
            ("MultiVectorWidget", "Multi vector", "multiarrow.gif"),
            ("PolygonWidget", "Polygon", "poly.gif"),
            ("TextWidget", "Text", "text.gif"),
            ("TextAreaWidget", "Formatted text", "textarea.gif")
        ]
        shape_group = CollapsibleGroup(self.img_dir, is_expanded=True)
        self._add_tools_to_group(shape_tools, shape_group)
        self.main_layout.addWidget(shape_group)
        
        # --- Nhóm 3: Meters & Advanced (Mặc định mở rộng) ---
        meter_tools = [
            ("PinWidget", "Pin widget", "pinpoint.gif"),
            ("GraphWidget", "Graph", "graph.gif"),
            ("AnalogGaugeWidget", "Analog gauge", "anagauge.gif"),
            ("LinearGaugeWidget", "Linear gauge", "lingauge.gif"),
            ("DigitGaugeWidget", "Digital gauge", "diggauge.gif"),
            ("ThermometerWidget", "Thermometer", "thermgauge.gif"),
            ("MouseMeasureWidget", "Mouse measurement", "mouse.gif"),
            ("CoordinateWidget", "Coordinates", "coordinate.gif"),
            ("Plotter3DWidget", "3D Graph", "plotter3d.gif"),
            ("MultiImageWidget", "Image matrix", "imagematrix.gif")
        ]
        meter_group = CollapsibleGroup(self.img_dir, is_expanded=True)
        self._add_tools_to_group(meter_tools, meter_group)
        self.main_layout.addWidget(meter_group)
        
    def _add_tools_to_group(self, tools_data, group_widget):
        for widget_class, name, icon_file in tools_data:
            icon_path = os.path.join(self.img_dir, icon_file)
            btn = DraggableButton(name, icon_path, widget_class)
            group_widget.add_tool(btn)
