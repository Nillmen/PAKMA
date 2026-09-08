from PyQt6.QtWidgets import QGraphicsScene, QGraphicsView
from PyQt6.QtGui import QPen, QColor, QPainter
from PyQt6.QtCore import Qt

class AnimationScene(QGraphicsScene):
    """
    Sân khấu vật lý (GraphView) dành cho tab Animation.
    Nơi này KHÔNG CÓ lưới, KHÔNG CÓ dây cáp, chỉ chứa các khối đồ họa.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSceneRect(0, 0, 2000, 2000)
        self.setBackgroundBrush(QColor(250, 250, 250)) # Nền trắng nhạt, không có lưới
        
    def dragEnterEvent(self, event):
        if event.mimeData().hasFormat("application/x-animation-widget"):
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)
            
    def dragMoveEvent(self, event):
        if event.mimeData().hasFormat("application/x-animation-widget"):
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)
            
    def dropEvent(self, event):
        if event.mimeData().hasFormat("application/x-animation-widget"):
            widget_class_name = bytes(event.mimeData().data("application/x-animation-widget")).decode('utf-8')
            scene_pos = event.scenePos()
            
            # Gửi sự kiện cho MainWindow xử lý việc sinh đối tượng
            main_window = self.parent()
            if hasattr(main_window, 'on_animation_widget_dropped'):
                main_window.on_animation_widget_dropped(widget_class_name, scene_pos.x(), scene_pos.y())
                
            event.acceptProposedAction()
        else:
            super().dropEvent(event)

class AnimationView(QGraphicsView):
    """Viewport hiển thị AnimationScene."""
    def __init__(self, scene, parent=None):
        super().__init__(scene, parent)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        
    def wheelEvent(self, event):
        """Zoom in/out sân khấu vật lý."""
        zoom_in_factor = 1.1
        zoom_out_factor = 1 / zoom_in_factor
        if event.angleDelta().y() > 0:
            self.scale(zoom_in_factor, zoom_in_factor)
        else:
            self.scale(zoom_out_factor, zoom_out_factor)
