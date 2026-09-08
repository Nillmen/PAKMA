import math
from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene
from PyQt6.QtGui import QPainter, QColor, QPen, QDragEnterEvent, QDropEvent
from PyQt6.QtCore import Qt, QRectF

class WorkspaceScene(QGraphicsScene):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSceneRect(-5000, -5000, 10000, 10000)
        
        # Grid settings
        self.grid_size = 20
        self.grid_color_light = QColor(220, 220, 220)
        self.grid_color_dark = QColor(180, 180, 180)
        self.setBackgroundBrush(QColor(240, 240, 240))
        
    def drawBackground(self, painter, rect):
        super().drawBackground(painter, rect)
        
        # Draw grid
        left = int(math.floor(rect.left()))
        right = int(math.ceil(rect.right()))
        top = int(math.floor(rect.top()))
        bottom = int(math.ceil(rect.bottom()))
        
        first_left = left - (left % self.grid_size)
        first_top = top - (top % self.grid_size)
        
        lines_light = []
        lines_dark = []
        
        for x in range(first_left, right, self.grid_size):
            if x % (self.grid_size * 5) == 0:
                lines_dark.append((x, top, x, bottom))
            else:
                lines_light.append((x, top, x, bottom))
                
        for y in range(first_top, bottom, self.grid_size):
            if y % (self.grid_size * 5) == 0:
                lines_dark.append((left, y, right, y))
            else:
                lines_light.append((left, y, right, y))
                
        pen_light = QPen(self.grid_color_light, 1)
        pen_dark = QPen(self.grid_color_dark, 1)
        
        painter.setPen(pen_light)
        for line in lines_light:
            painter.drawLine(*line)
            
        painter.setPen(pen_dark)
        for line in lines_dark:
            painter.drawLine(*line)


class WorkspaceView(QGraphicsView):
    def __init__(self, scene, parent=None):
        super().__init__(scene, parent)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        
        # Bật tính năng nhận diện thả chuột
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasFormat('application/x-qabstractitemmodeldatalist'):
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)
            
    def dragMoveEvent(self, event):
        if event.mimeData().hasFormat('application/x-qabstractitemmodeldatalist'):
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)
            
    def dropEvent(self, event: QDropEvent):
        if event.mimeData().hasFormat('application/x-qabstractitemmodeldatalist'):
            source_widget = event.source()
            if source_widget:
                item = source_widget.currentItem()
                if item:
                    model_class_name = item.data(Qt.ItemDataRole.UserRole)
                    item_name = item.text()
                    scene_pos = self.mapToScene(event.position().toPoint())
                    
                    # Gọi callback lên MainWindow (nơi quản lý Document)
                    main_window = self.window()
                    if hasattr(main_window, 'on_node_dropped'):
                        main_window.on_node_dropped(model_class_name, item_name, scene_pos.x(), scene_pos.y())
            event.acceptProposedAction()
        else:
            super().dropEvent(event)
