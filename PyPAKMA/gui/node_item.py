from PyQt6.QtWidgets import QGraphicsItem, QGraphicsEllipseItem
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPainterPath
from PyQt6.QtCore import Qt, QRectF
from gui.edge_item import EdgeItem
from model.notification_center import NotificationCenter
import json
import os

class StyleManager:
    _config = None
    
    @classmethod
    def get(cls, node_type, key):
        if cls._config is None:
            config_path = os.path.join(os.path.dirname(__file__), "resources", "style_config.json")
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    cls._config = json.load(f)
            except Exception:
                cls._config = {}
                
        node_cfg = cls._config.get(node_type, {})
        val = node_cfg.get(key)
        if val is None:
            val = cls._config.get("BaseNode", {}).get(key)
            
        if isinstance(val, list) and len(val) >= 3:
            return QColor(*val)
        return val

class NodePort(QGraphicsEllipseItem):
    def __init__(self, is_output=False, parent=None):
        # Hình tròn kích thước 12x12, tâm ở (0,0)
        super().__init__(-6, -6, 12, 12, parent)
        self.is_output = is_output
        self.edges = []
        
        self.setBrush(QBrush(QColor(100, 200, 100)))
        self.setPen(QPen(Qt.GlobalColor.black))
        
        # Bật khả năng nhận sự kiện hover và click
        self.setAcceptHoverEvents(True)
        self.setZValue(1) # Nằm đè lên trên Node
        
    def hoverEnterEvent(self, event):
        self.setBrush(QBrush(QColor(255, 100, 100))) # Đổi màu khi di chuột qua
        super().hoverEnterEvent(event)
        
    def hoverLeaveEvent(self, event):
        self.setBrush(QBrush(QColor(100, 200, 100)))
        super().hoverLeaveEvent(event)
        
    def get_global_pos(self):
        # Trả về tọa độ tuyệt đối của tâm Port trên Scene
        return self.mapToScene(0, 0)
        
    def add_edge(self, edge):
        self.edges.append(edge)
        
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            # Bắt đầu kéo dây từ port này
            self.drag_edge = EdgeItem(source_port=self)
            self.drag_edge.set_source_pos(self.get_global_pos())
            self.drag_edge.set_dest_pos(event.scenePos())
            self.scene().addItem(self.drag_edge)
            
    def mouseMoveEvent(self, event):
        if hasattr(self, 'drag_edge') and self.drag_edge:
            # Cập nhật đầu kia của dây theo chuột
            self.drag_edge.set_dest_pos(event.scenePos())
            
    def mouseReleaseEvent(self, event):
        if hasattr(self, 'drag_edge') and self.drag_edge:
            # Tìm xem thả chuột vào port nào
            item = self.scene().itemAt(event.scenePos(), self.scene().views()[0].transform())
            if isinstance(item, NodePort) and item is not self and item.is_output != self.is_output:
                # Nối hợp lệ (khác port, và input nối với output)
                self.drag_edge.dest_port = item
                self.add_edge(self.drag_edge)
                item.add_edge(self.drag_edge)
                self.drag_edge.update_positions()
                
                # Báo cáo việc nối dây lên hệ thống logic
                from model.notification_center import NotificationCenter
                source_node = self.parentItem() if self.is_output else item.parentItem()
                dest_node = item.parentItem() if self.is_output else self.parentItem()
                if hasattr(source_node, 'bound_key') and hasattr(dest_node, 'bound_key'):
                    NotificationCenter.shared_center().publish("UI", "WiringConnected", (source_node.bound_key, dest_node.bound_key))
            else:
                # Thả ra ngoài -> xóa dây
                self.scene().removeItem(self.drag_edge)
            self.drag_edge = None

class BaseNodeItem(QGraphicsItem):
    def __init__(self, key="ConstantWidget", node_type="BaseNode", parent=None):
        super().__init__(parent)
        self.title = key
        self.bound_key = None
        self.node_type = node_type
        
        # Mapping model type to icon (Hỗ trợ cả hậu tố Model và Node)
        icon_map = {
            "BaseNode": "pm_constant.gif", 
            "ConstantNode": "pm_constant.gif", "ConstantModel": "pm_constant.gif",
            "FunctionNode": "pm_function.gif", "FunctionModel": "pm_function.gif",
            "AccumulatorNode": "pm_accumulate.gif", "AccumulatorModel": "pm_accumulate.gif",
            "VariationNode": "pm_variation.gif", "VariationModel": "pm_variation.gif",
            "SensorNode": "pm_measure.gif", "SensorModel": "pm_measure.gif",
            "AdoptNode": "pm_adopt.gif", "AdoptModel": "pm_adopt.gif",
            "SteerNode": "pm_steer.gif", "SteerModel": "pm_steer.gif",
            "TriggerNode": "pm_trigger.gif", "TriggerModel": "pm_trigger.gif",
            "GraphNode": "pm_graphview.gif", "GraphModel": "pm_graphview.gif"
        }
        icon_file = icon_map.get(node_type, "pm_constant.gif")
        img_path = os.path.join(os.path.dirname(__file__), "resources", "images", icon_file)
        
        from PyQt6.QtGui import QPixmap
        self.pixmap = QPixmap(img_path)
        if not self.pixmap.isNull():
            # Scale lên một chút cho dễ nhìn (42x42)
            self.pixmap = self.pixmap.scaled(42, 42, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.width = self.pixmap.width()
            self.height = self.pixmap.height()
        else:
            self.width = 42
            self.height = 42
            
        # Bật cờ cho phép chọn, kéo thả và bắn sự kiện khi di chuyển
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        
        # Màu chữ và viền khi được chọn
        self.selected_color = StyleManager.get(node_type, "selected_color") or QColor(255, 165, 0)
        self.text_color = QColor(0, 0, 0) # Chữ màu đen cho dễ đọc trên nền lưới trắng
        
        # Khởi tạo 2 cổng 2 bên Icon
        port_y = self.height / 2
        
        self.input_port = NodePort(is_output=False, parent=self)
        self.input_port.setPos(0, port_y)
        
        self.output_port = NodePort(is_output=True, parent=self)
        self.output_port.setPos(self.width, port_y)
        
    def boundingRect(self):
        # Mở rộng bounding box xuống dưới để chứa cả vùng text tên thẻ
        return QRectF(-20, -5, self.width + 40, self.height + 30)
        
    def mouseDoubleClickEvent(self, event):
        """Mở cửa sổ Properties (Control Center) khi nhấp đúp vào thẻ."""
        if hasattr(self, 'bound_key') and self.bound_key:
            from gui.dialogs.node_property_dialog import NodePropertyDialog
            # Truy xuất document từ MainWindow
            main_window = self.scene().parent()
            if main_window and hasattr(main_window, 'document'):
                model = main_window.document.get(self.bound_key)
                if model:
                    dialog = NodePropertyDialog(model, main_window)
                    dialog.exec()
        super().mouseDoubleClickEvent(event)
        
    def paint(self, painter, option, widget):
        # 1. Vẽ Icon của đối tượng
        if hasattr(self, 'pixmap') and not self.pixmap.isNull():
            painter.drawPixmap(0, 0, self.pixmap)
        else:
            painter.setBrush(QBrush(Qt.GlobalColor.white))
            painter.drawRect(0, 0, self.width, self.height)
            
        # 2. Vẽ viền nét đứt khi được chọn (Bao quanh Icon)
        if self.isSelected():
            painter.setPen(QPen(self.selected_color, 2, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(-2, -2, self.width + 4, self.height + 4)
            
        # 3. Vẽ nhãn tên (Title) ngay phía dưới Icon
        painter.setPen(QPen(self.text_color))
        font = QFont("Arial", 9, QFont.Weight.Bold)
        painter.setFont(font)
        
        text_rect = QRectF(-20, self.height + 2, self.width + 40, 20)
        painter.drawText(
            text_rect,
            Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop,
            self.title
        )
        
    def itemChange(self, change, value):
        # Khi Node bị kéo đi chỗ khác, cập nhật lại đường dây
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            if hasattr(self, 'input_port'):
                for edge in self.input_port.edges:
                    edge.update_positions()
            if hasattr(self, 'output_port'):
                for edge in self.output_port.edges:
                    edge.update_positions()
        return super().itemChange(change, value)
        
    def bind_model(self, key):
        self.bound_key = key
        NotificationCenter.shared_center().subscribe(f"ModelUpdate_{key}", self.on_model_update)
        
    def on_model_update(self, sender, topic, data):
        # Cập nhật tiêu đề dựa trên dữ liệu mới (Hiển thị đầy đủ độ chính xác, không làm tròn)
        self.title = f"{self.bound_key}: {data}"
        # Yêu cầu Qt vẽ lại Item này trên Canvas
        self.update()
