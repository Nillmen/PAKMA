import pyqtgraph as pg
from PyQt6.QtWidgets import QGraphicsProxyWidget
from PyQt6.QtGui import QColor
from gui.node_item import BaseNodeItem

class GraphNodeItem(BaseNodeItem):
    """
    Giao diện cho khối Đồ Thị (Graph).
    Dùng PyQtGraph nhúng vào Canvas để vẽ siêu tốc (Hàng chục FPS).
    """
    def __init__(self, key="Graph", parent=None):
        super().__init__(key, node_type="GraphNode", parent=parent)
        self.model_ref = None
        
        # 2. Cập nhật vị trí của 2 cổng Input/Output cho đúng giữa thẻ to
        port_y = (self.height + self.title_height) / 2
        self.input_port.setPos(0, port_y)
        self.output_port.setPos(self.width, port_y)
        
        # 3. Khởi tạo PyQtGraph PlotWidget
        self.proxy = QGraphicsProxyWidget(self)
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setFixedSize(self.width - 20, self.height - self.title_height - 20)
        
        # Trang trí đồ thị
        self.plot_widget.hideAxis('bottom') # Ẩn số trục X cho đỡ rối
        self.plot_widget.showGrid(x=True, y=True, alpha=0.3)
        self.plot_widget.setBackground('transparent') # Trùng màu thẻ
        
        # Tạo đường Curve màu vàng neon
        self.curve = self.plot_widget.plot(pen=pg.mkPen('#00ff00', width=2))
        
        # Nhúng đồ thị vào thẻ đồ họa
        self.proxy.setWidget(self.plot_widget)
        self.proxy.setPos(10, self.title_height + 10)
        
    def on_model_update(self, sender, topic, data):
        # Dữ liệu từ GraphModel (tuple: [x_data], [y_data])
        if isinstance(data, tuple) and len(data) == 2:
            x_data, y_data = data
            self.curve.setData(x_data, y_data)
            
    def bind_graph_model(self, model):
        self.model_ref = model
        self.bind_model(model.key)
