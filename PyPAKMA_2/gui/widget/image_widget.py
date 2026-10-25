"""
Ánh xạ từ ImageWidget.java & MultiImageWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Hiển thị hình ảnh tĩnh, ảnh nhúng và ma trận hoạt ảnh sprite đa khung hình (Image Matrix).
"""
import os
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF, QByteArray
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPixmap, QImage

from gui.widget.widget import Widget
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    GAUGE_PREFIX_IMAGE, IMAGE_DEFAULT_WIDTH, IMAGE_DEFAULT_HEIGHT,
    IMAGE_COLOR_DUMMY_CROSS, IMAGE_COLOR_DUMMY_BG, IMAGE_COLOR_DUMMY_BORDER,
    ATTR_IMAGE_URL, ATTR_IMAGE_DATA, ATTR_ZIP_URL, ATTR_IMAGE_SIG_INDEX
)


class ImageWidget(Widget):
    """
    Khung hiển thị hình ảnh trên Canvas (Ánh xạ từ ImageWidget.java).
    """
    PREFIX = GAUGE_PREFIX_IMAGE

    def __init__(self, name: str = f"{GAUGE_PREFIX_IMAGE}1", parent=None,
                 width: float = IMAGE_DEFAULT_WIDTH, height: float = IMAGE_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self.supports_shear = True
        self._pixmap: Optional[QPixmap] = None
        self._init_handles()

    def set_image_file(self, file_path: str):
        """Nạp ảnh từ đường dẫn tệp trên đĩa."""
        if os.path.exists(file_path):
            self._pixmap = QPixmap(file_path)
            self.model.put(ATTR_IMAGE_URL, file_path)
            self.update()

    def set_embedded_image(self, base64_data: str):
        """Nạp ảnh từ dữ liệu chuỗi base64 nhúng."""
        qbyte = QByteArray.fromBase64(base64_data.encode("utf-8"))
        img = QImage.fromData(qbyte)
        if not img.isNull():
            self._pixmap = QPixmap.fromImage(img)
            self.model.put(ATTR_IMAGE_DATA, base64_data)
            self.update()

    def clear_image(self):
        """Gỡ ảnh khỏi widget (Trả về dummy pattern). Ánh xa ImageWidgetCommand(m, null)."""
        self._pixmap = None
        for key in (ATTR_IMAGE_URL, ATTR_IMAGE_DATA):
            if self.model.contains(key):
                self.model.remove(key)
        self.update()
        if self.scene():
            self.scene().update()

    def _draw_dummy_pattern(self, painter: QPainter, r: QRectF):
        """Vẽ mẫu kiểm tra mặc định (Khung viền đỏ và dấu gạch chéo X màu đỏ) chuẩn Java JPAKMA."""
        painter.setBrush(QBrush(QColor(IMAGE_COLOR_DUMMY_BG)))
        painter.setPen(QPen(QColor(IMAGE_COLOR_DUMMY_BORDER), 2.0))
        painter.drawRect(r)

        # Hai đường chéo đỏ nổi bật
        cross_pen = QPen(QColor(IMAGE_COLOR_DUMMY_CROSS), 3.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        painter.setPen(cross_pen)
        painter.drawLine(r.topLeft(), r.bottomRight())
        painter.drawLine(r.bottomLeft(), r.topRight())

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Nếu có pixmap đã nạp -> Vẽ ảnh co giãn vừa khung
        if self._pixmap and not self._pixmap.isNull():
            painter.drawPixmap(r.toRect(), self._pixmap)
        else:
            # Kiểm tra xem có đường dẫn URL trong model không
            img_url = self.model.get(ATTR_IMAGE_URL)
            if img_url and os.path.exists(str(img_url)):
                self._pixmap = QPixmap(str(img_url))
                painter.drawPixmap(r.toRect(), self._pixmap)
            else:
                self._draw_dummy_pattern(painter, r)

        # 2. Khung viền chọn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r.adjusted(1, 1, -1, -1))

        painter.restore()

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính cho ImageWidget (Image, Ort, Winkel, Farb, Coordinate system).
        Khop JPAKMA: ImageWidget ke thừa BorderWidget -> AnimWidgetBase nen co day
        du Image + Ort + Winkel + Farb + Coordinate system."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.winkel_sheet import WinkelSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
        from gui.dlg.image_dialog_sheet import ImageDialogSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(WinkelSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        # JPAKMA ImageWidget.java: addSheet(new ImageDialogSheet(pd, LT("Image")), FRONT)
        pd.add_sheet(ImageDialogSheet(pd), PropertyDialog.FRONT)
        return pd

    # ------------------------------------------------------------------
    # Menu ngus canh (Change/Remove image - anh xa Change/RemoveImageAction.java)
    # ------------------------------------------------------------------
    def run_image_command(self, path):
        """Ap/gio anh len chinh widget nay qua ImageWidgetCommand (Undo duoc)."""
        from gui.command.image_widget_cmd import ImageWidgetCommand
        cmd = ImageWidgetCommand(self, path)
        scene = self.scene()
        processor = getattr(scene, "command_processor", None) if scene else None
        if processor:
            processor.execute(cmd)
        else:
            cmd.execute(None)
        return cmd

    def change_image(self):
        """Chon file anh va ap len widget (guong ChangeImageAction.java)."""
        from PyQt6.QtWidgets import QFileDialog
        from gui.action.image_actions import IMAGE_FILE_FILTER
        from util.constants import ACTION_CHANGE_IMAGE
        from util.i18n import tr
        parent = None
        scene = self.scene()
        if scene and scene.views():
            parent = scene.views()[0]
        path, _ = QFileDialog.getOpenFileName(
            parent, tr("action.change_image", ACTION_CHANGE_IMAGE), "", IMAGE_FILE_FILTER)
        if path:
            self.run_image_command(path)

    def remove_image(self):
        """Go anh khoi widget (guong RemoveImageAction.java)."""
        self.run_image_command(None)

    def get_context_menu(self):
        """Menu ngus canh ImageWidget: them Change image... / Remove image."""
        from util.constants import MENU_CHANGE_IMAGE, MENU_REMOVE_IMAGE
        from util.i18n import tr
        menu = super().get_context_menu()
        menu.addSeparator()
        act_change = menu.addAction(tr("menu.change_image", MENU_CHANGE_IMAGE))
        act_change.triggered.connect(self.change_image)
        act_remove = menu.addAction(tr("menu.remove_image", MENU_REMOVE_IMAGE))
        act_remove.triggered.connect(self.remove_image)
        return menu


class MultiImageWidget(ImageWidget):
    """
    Ma trận ảnh và chuỗi sprite động nhiều khung hình (Ánh xạ từ MultiImageWidget.java / imagematrix.gif).
    """
    PREFIX = GAUGE_PREFIX_IMAGE

    def __init__(self, name: str = f"{GAUGE_PREFIX_IMAGE}1", parent=None,
                 width: float = IMAGE_DEFAULT_WIDTH, height: float = IMAGE_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)

        if not self.model.contains(ATTR_IMAGE_SIG_INDEX):
            self.model.put(ATTR_IMAGE_SIG_INDEX, 0)

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính cho MultiImageWidget.
        Anh xa JPAKMA MultiImageWidget.java: MultiImageSheet (FRONT) + Ort + Winkel
        + Farb + Coordinate system (thua ke ImageWidget -> AnimWidgetBase).
        MultiImageSheet ke thua ImageDialogSheet va bo sung them ZIP archive URL."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.winkel_sheet import WinkelSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
        from gui.dlg.multi_image_sheet import MultiImageSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(WinkelSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        pd.add_sheet(MultiImageSheet(pd), PropertyDialog.FRONT)
        return pd
