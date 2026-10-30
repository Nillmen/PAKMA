"""
Ánh xạ từ ImageDialogSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Ảnh (Image) cho Animation Widget: chọn file, thư viện HÌNH MẪU
dựng sẵn (bitmap của PAKMA Delphi — xem util/figure_library.py), Nhúng
(Embed), Co giãn (Scale to fit), Lật ngang/dọc (PAKMA: gespiegelt) và xem trước.
"""
import os
from pathlib import Path
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QCheckBox, QFileDialog, QGraphicsView, QGraphicsScene,
    QGroupBox, QScrollArea, QGridLayout, QToolButton, QFrame, QWidget
)
from PyQt6.QtCore import Qt, QRectF, QSize
from PyQt6.QtGui import QPixmap, QPainter, QIcon

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_IMAGE_DATA, ATTR_IMAGE_FLIP_H, ATTR_IMAGE_FLIP_V, ATTR_IMAGE_URL, TAB_IMAGE
)
from util.figure_library import FIGURES, figure_path
from util.i18n import tr

# Lưới hình mẫu dựng sẵn (PAKMA Delphi: pakbmp.res). 6 cột x 3 hàng nhìn thấy,
# phần còn lại cuộn — giữ hộp thoại gọn (xem quy ước bố cục hộp thoại).
FIGURE_COLUMNS = 6
FIGURE_ICON_SIDE = 34
FIGURE_VISIBLE_ROWS = 3


class _ImagePreview(QGraphicsView):
    """Vùng xem trước ảnh (preview) đơn giản, cuộn/phóng tự do."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._scene = QGraphicsScene(self)
        self.setScene(self._scene)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setMinimumSize(150, 100)
        self.setBackgroundBrush(Qt.GlobalColor.lightGray)

    def preview(self, path_or_pixmap):
        self._scene.clear()
        pm = None
        if isinstance(path_or_pixmap, QPixmap):
            pm = path_or_pixmap
        elif isinstance(path_or_pixmap, str) and path_or_pixmap:
            pm = QPixmap(path_or_pixmap)
        if pm and not pm.isNull():
            self._scene.addPixmap(pm)
            self.fitInView(self._scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)


class ImageDialogSheet(PropertyDialogSheet):
    """
    Tab Image (Ánh xạ 1:1 từ ImageDialogSheet.java).
    Cho phép chọn file ảnh, nhúng (embedded hex) hoặc tham chiếu URL,
    bật/tắt Scale to fit, và xem trước ảnh.
    """

    def is_applicable(self) -> bool:
        """Chỉ hiện tab Image khi widget chủ thật sự nhúng được ảnh (0.7.6).

        Widget khai báo capability `supports_image = True` (Rect/Oval/Image/
        MultiImage/Pin/Graph). Hiển thị tab ảnh cho tam giác/đa giác/text sẽ
        chỉ tạo tab rỗng gây nhiễu -> bỏ hẳn.
        """
        owner = self.owner
        widget = getattr(owner, "widget", None) if owner else None
        if widget is None:
            return True
        return bool(getattr(widget, "supports_image", False))

    def _owner_supports_flip(self) -> bool:
        """Hàng ô lật ngang/dọc chỉ hiện với widget vẽ được pixmap."""
        widget = getattr(self.owner, "widget", None) if self.owner else None
        if widget is None:
            return True
        return bool(getattr(widget, "supports_image_flip", False))

    def __init__(self, owner=None, title: str = TAB_IMAGE, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # --- Hàng nút bấm ---
        btn_row = QHBoxLayout()
        self.btn_load = QPushButton(tr('dialog.load_image', "Load image..."), self)
        self.btn_load.clicked.connect(self._on_load_image)
        btn_row.addWidget(self.btn_load)

        self.btn_remove = QPushButton(tr('dialog.remove_image', "Remove image"), self)
        self.btn_remove.clicked.connect(self._on_remove_image)
        btn_row.addWidget(self.btn_remove)
        layout.addLayout(btn_row)

        # --- Checkbox ---
        self.cb_scale = QCheckBox(tr('dialog.scale_to_fit', "Scale to fit"), self)
        self.cb_scale.setChecked(True)
        layout.addWidget(self.cb_scale)

        self.cb_embed = QCheckBox(tr('dialog.embed_image', "Embed image"), self)
        layout.addWidget(self.cb_embed)

        # --- Lật ảnh (PAKMA 2002: Horizontal/Vertikal gespiegelt) ---
        # Chỉ widget vẽ đúng pixmap mới lật được; Rect/Oval/Pin chỉ tô kín khung
        # bằng ảnh nên ẩn hàng này.
        self.flip_row = QWidget(self)
        flip_layout = QHBoxLayout(self.flip_row)
        flip_layout.setContentsMargins(0, 0, 0, 0)
        self.cb_flip_h = QCheckBox(tr('dialog.flip_horizontal', "Flip horizontal"),
                                   self.flip_row)
        flip_layout.addWidget(self.cb_flip_h)
        self.cb_flip_v = QCheckBox(tr('dialog.flip_vertical', "Flip vertical"),
                                   self.flip_row)
        flip_layout.addWidget(self.cb_flip_v)
        flip_layout.addStretch(1)
        layout.addWidget(self.flip_row)

        # --- Hình mẫu dựng sẵn (thư viện bitmap của PAKMA Delphi) ---
        self.grp_figures = QGroupBox(tr('figures.title', "Sample figures"), self)
        grp_layout = QVBoxLayout(self.grp_figures)
        grp_layout.setContentsMargins(6, 6, 6, 6)
        grp_layout.setSpacing(4)
        self.figure_scroll = QScrollArea(self.grp_figures)
        self.figure_scroll.setWidgetResizable(True)
        self.figure_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.figure_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.figure_scroll.setFixedHeight(FIGURE_VISIBLE_ROWS * (FIGURE_ICON_SIDE + 8))
        holder = QWidget(self.figure_scroll)
        grid = QGridLayout(holder)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(2)
        # (Figure, QToolButton) — giữ cả hai để đánh dấu lại khi mở hộp thoại.
        self.figure_buttons = []
        for index, figure in enumerate(FIGURES):
            btn = QToolButton(holder)
            btn.setAutoRaise(True)
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.setIcon(QIcon(figure_path(figure)))
            btn.setIconSize(QSize(FIGURE_ICON_SIDE, FIGURE_ICON_SIDE))
            btn.setToolTip(tr(f"figures.{figure.key}", figure.label))
            btn.clicked.connect(
                lambda _checked=False, f=figure: self._choose_figure(f))
            grid.addWidget(btn, index // FIGURE_COLUMNS, index % FIGURE_COLUMNS)
            self.figure_buttons.append((figure, btn))
        self.figure_scroll.setWidget(holder)
        grp_layout.addWidget(self.figure_scroll)
        layout.addWidget(self.grp_figures)

        # --- Vùng preview ---
        self.flip_row.setVisible(self._owner_supports_flip())
        self.preview = _ImagePreview(self)
        layout.addWidget(self.preview, 1)

        # State
        self._selected_path: str = ""
        self._orig_embed: bool = False
        self._orig_url: str = ""

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------
    def _on_load_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            tr('dialog.choose_image_file', "Choose image file"),
            "",
            tr('dialog.image_filter', "Image Files (*.png *.jpg *.jpeg *.gif *.bmp *.svg);;All Files (*)")
        )
        if file_path:
            self._selected_path = file_path
            self._highlight_figure(file_path)
            pm = QPixmap(file_path)
            self.preview.preview(pm if not pm.isNull() else None)

    def _choose_figure(self, figure):
        """Chọn hình mẫu: nạp PNG đi kèm và bật Embed để tệp .pap tự chứa.

        Hình mẫu nằm trong resources/figures nên nếu không nhúng, tệp .pap
        mở trên máy khác sẽ mất ảnh (đường dẫn tuyệt đối của máy này).
        """
        path = figure_path(figure)
        self._selected_path = path
        self.cb_embed.setChecked(True)
        pm = QPixmap(path)
        self.preview.preview(pm if not pm.isNull() else None)

    def _highlight_figure(self, path: str):
        """Đánh dấu nút ứng với ảnh đang dùng (nếu đúng là hình mẫu).

        Nút dùng autoExclusive nên setChecked(False) trên nút đang chọn là
        no-op; phải tạm tắt cờ loại trừ để xoá hết dấu cũ rồi bật lại.
        """
        target = os.path.normcase(os.path.abspath(path)) if path else ""
        for _figure, btn in self.figure_buttons:
            btn.setAutoExclusive(False)
            btn.setChecked(False)
        for figure, btn in self.figure_buttons:
            btn.setAutoExclusive(True)
            if target and target == os.path.normcase(os.path.abspath(figure_path(figure))):
                btn.setChecked(True)

    def _on_remove_image(self):
        self._selected_path = ""
        self._highlight_figure("")
        self.preview.preview(None)

    # ------------------------------------------------------------------
    # PropertyDialogSheet interface
    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        """Nạp trạng thái hiện tại từ model vào dialog."""
        self._orig_embed = bool(model.get_string(ATTR_IMAGE_DATA, ""))
        self._orig_url = model.get_string(ATTR_IMAGE_URL, "")
        self._selected_path = ""
        self._highlight_figure(self._orig_url)

        self.cb_scale.setChecked(model.get("scale", True) in (True, 1, "true", "1"))
        self.cb_embed.setChecked(self._orig_embed)
        self.cb_flip_h.setChecked(
            model.get(ATTR_IMAGE_FLIP_H, False) in (True, 1, "1", "true", "True"))
        self.cb_flip_v.setChecked(
            model.get(ATTR_IMAGE_FLIP_V, False) in (True, 1, "1", "true", "True"))

        # Hiện preview: ưu tiên embedded → decode hex; nếu không → URL
        if self._orig_embed:
            hex_data = model.get_string(ATTR_IMAGE_DATA, "")
            try:
                raw = bytes.fromhex(hex_data)
                pm = QPixmap()
                if pm.loadFromData(raw):
                    self.preview.preview(pm)
                    return
            except Exception:
                pass

        if self._orig_url:
            pm = QPixmap(self._orig_url)
            if not pm.isNull():
                self.preview.preview(pm)

    def save_properties(self, model: WidgetModel):
        """Lưu trạng thái dialog vào model (mirror ImageWidgetCommand.java)."""
        embed = self.cb_embed.isChecked()
        path = self._selected_path

        # Determine whether user changed image or embed status
        changed = (path and path != self._orig_url) or (embed != self._orig_embed)

        if changed or path:
            effective_path = path if path else self._orig_url

            # Always store URL reference
            if effective_path:
                model.put(ATTR_IMAGE_URL, effective_path)
            else:
                model.remove(ATTR_IMAGE_URL)

            # Embed or not
            if embed and effective_path:
                try:
                    raw = Path(effective_path).read_bytes()
                    # UPPERCASE hex → tương thích SimpleBinDecoder.java của JPAKMA
                    model.put(ATTR_IMAGE_DATA, raw.hex().upper())
                except (OSError, IOError):
                    # File không đọc được → bỏ embed, giữ URL
                    model.remove(ATTR_IMAGE_DATA)
            elif not embed:
                model.remove(ATTR_IMAGE_DATA)

        # If no image at all (removed)
        if self.btn_remove.clicked and not path and not self._orig_url and not embed:
            model.remove(ATTR_IMAGE_URL)
            model.remove(ATTR_IMAGE_DATA)

        # Scale flag
        model.put("scale", 1 if self.cb_scale.isChecked() else 0)

        # Lật ngang/dọc (PAKMA: horizontal_/vertikal_gespiegelt)
        for key, box in ((ATTR_IMAGE_FLIP_H, self.cb_flip_h),
                         (ATTR_IMAGE_FLIP_V, self.cb_flip_v)):
            if box.isChecked():
                model.put(key, 1)
            elif model.contains(key):
                model.remove(key)
