from PyQt6.QtWidgets import QGraphicsPathItem
from PyQt6.QtGui import QPainterPath, QColor, QPen
from PyQt6.QtWidgets import QGraphicsPathItem, QGraphicsItem
from PyQt6.QtGui import QPainterPath, QColor, QPen, QPainter
from PyQt6.QtCore import Qt, QPointF

class EdgeItem(QGraphicsPathItem):
    def __init__(self, source_port=None, dest_port=None, parent=None):
        super().__init__(parent)
        self.source_port = source_port
        self.dest_port = dest_port
        self.pos_source = QPointF(0, 0)
        self.pos_dest = QPointF(0, 0)
        
        # Bật cờ cho phép chọn và thao tác phím (để bấm phím Delete)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsFocusable)
        
        # Vẽ dây nằm dưới cùng (Z-value âm)
        self.setZValue(-1)
        
    def paint(self, painter, option, widget=None):
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Màu vàng nếu được chọn (click chuột vào), xám nếu bình thường
        if self.isSelected():
            pen = QPen(QColor(255, 200, 0), 4)
        else:
            pen = QPen(QColor(150, 150, 150), 3)
            
        painter.setPen(pen)
        painter.drawPath(self.path())
        
    def set_source_pos(self, pos: QPointF):
        self.pos_source = pos
        self.update_path()
        
    def set_dest_pos(self, pos: QPointF):
        self.pos_dest = pos
        self.update_path()
        
    def update_path(self):
        s = self.pos_source
        d = self.pos_dest
        
        # Tính toán độ cong Bezier
        dist = abs(d.x() - s.x()) * 0.5
        
        # Điều chỉnh độ cong mượt mà (Cubic Bezier)
        c1x = s.x() + dist
        c1y = s.y()
        c2x = d.x() - dist
        c2y = d.y()
        
        path = QPainterPath(s)
        path.cubicTo(c1x, c1y, c2x, c2y, d.x(), d.y())
        
        self.setPath(path)
        
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Delete:
            # Ngắt kết nối logic trước khi hủy dây
            if self.source_port and self.dest_port:
                from model.notification_center import NotificationCenter
                source_node = self.source_port.parentItem()
                dest_node = self.dest_port.parentItem()
                if hasattr(source_node, 'bound_key') and hasattr(dest_node, 'bound_key'):
                    NotificationCenter.shared_center().publish("UI", "WiringDisconnected", (source_node.bound_key, dest_node.bound_key))
                
                # Gỡ khỏi danh sách của 2 port
                if self in self.source_port.edges:
                    self.source_port.edges.remove(self)
                if self in self.dest_port.edges:
                    self.dest_port.edges.remove(self)
                    
            # Tự xóa mình khỏi Canvas
            if self.scene():
                self.scene().removeItem(self)
        else:
            super().keyPressEvent(event)
        
    def update_positions(self):
        # Được gọi khi một trong hai đầu dây (Node) di chuyển
        if self.source_port:
            self.pos_source = self.source_port.get_global_pos()
        if self.dest_port:
            self.pos_dest = self.dest_port.get_global_pos()
        self.update_path()
