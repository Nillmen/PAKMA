"""
Ánh xạ từ SVGRenderer.java.
Trình kết xuất và xuất sơ đồ Canvas thành định dạng ảnh vector chuẩn SVG (Scalable Vector Graphics).
Sử dụng QSvgGenerator của PyQt6.
"""
from PyQt6.QtWidgets import QGraphicsScene
from PyQt6.QtSvg import QSvgGenerator


class SVGRenderer:
    """
    Bộ xuất khẩu đồ họa vector SVG (Ánh xạ từ SVGRenderer.java).
    """
    @staticmethod
    def export_scene_to_svg(scene: QGraphicsScene, file_path: str) -> bool:
        """Xuất toàn bộ Scene hiện tại ra tệp .svg vector độ nét vô cực."""
        try:
            generator = QSvgGenerator()
            generator.setFileName(file_path)
            generator.setSize(scene.sceneRect().size().toSize())
            generator.setViewBox(scene.sceneRect())
            
            from PyQt6.QtGui import QPainter
            painter = QPainter(generator)
            scene.render(painter)
            painter.end()
            return True
        except Exception as e:
            print(f"[SVGRenderer] Export error: {e}")
            return False
