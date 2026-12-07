"""
Tab "Image" cho ChainVectorWidget — bitmap gắn trên NGON mỗi vector trong chuỗi.

Ánh xạ tính năng "Bitmap" của PAKMA 2002 (feigen.pas, nhóm điều khiển bRV...):
  bRVBitmapZuweisen          -> Nút "Assign"   (chọn file, nhúng vào .pap)
  bRVBitmapLoeschen          -> Nút "Delete"   (gỡ ảnh)
  bRVHorizontalGespiegelt    -> Checkbox "Flip horizontal"
  bRVVertikalGespiegelt      -> Checkbox "Flip vertical"
  bRVBitmapExportieren       -> Nút "Export"   (lưu ảnh gốc ra file)
  eRVBitmapXUrsprung / Y     -> hai ô "x-origin" / "y-origin" (dịch tâm ảnh)

JPAKMA không có tab này (ChainVectorPropSheet.java chỉ có Position/Options/setup),
đây là bổ sung theo bản PAKMA gốc, cùng khuôn với tab Image của widget ảnh
(ImageDialogSheet 0.7.24): reuse đúng các khoá ATTR_IMAGE_* + thêm hai khoá gốc.
"""
import os
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton, QCheckBox,
    QSpinBox,
)
from PyQt6.QtGui import QPixmap, QTransform

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.util import file_dialog
from gui.dlg.image_dialog_sheet import (
    ImageDialogSheet, EXPORT_FILTERS, EXPORT_CONVERTIBLE, _ImagePreview,
)
from model.widget_model import WidgetModel
from util.constants import (
    TAB_IMAGE, ATTR_IMAGE_URL, ATTR_IMAGE_DATA,
    ATTR_IMAGE_FLIP_H, ATTR_IMAGE_FLIP_V,
    ATTR_BITMAP_ORIGIN_X, ATTR_BITMAP_ORIGIN_Y,
)
from util.i18n import tr

# Origin Delphi dùng TSpinEdit (số nguyên); biên rộng đủ cho ảnh to trên canvas.
BITMAP_ORIGIN_RANGE = 2000

_IMAGE_FILTER = ("Image Files (*.png *.jpg *.jpeg *.gif *.bmp *.svg);;All Files (*)")


class ChainVectorBitmapSheet(PropertyDialogSheet):
    """Tab Image cho chuỗi vector: gán / xoá / lật / xuất ảnh + gốc X/Y."""

    def __init__(self, owner=None, title: str = TAB_IMAGE, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # --- Ba nút: Assign / Delete / Export (đúng nhóm bRVBitmap* của PAKMA) ---
        btn_row = QHBoxLayout()
        self.btn_load = QPushButton(tr("dialog.load_image", "Load image..."), self)
        self.btn_load.clicked.connect(self._on_assign)
        btn_row.addWidget(self.btn_load)
        self.btn_remove = QPushButton(tr("dialog.remove_image", "Remove image"), self)
        self.btn_remove.clicked.connect(self._on_delete)
        btn_row.addWidget(self.btn_remove)
        self.btn_export = QPushButton(tr("dialog.export_image", "Export image..."), self)
        self.btn_export.clicked.connect(self._on_export)
        self.btn_export.setEnabled(False)
        btn_row.addWidget(self.btn_export)
        layout.addLayout(btn_row)

        self.lbl_status = QLabel("", self)
        self.lbl_status.setObjectName("lblChainBitmapStatus")
        layout.addWidget(self.lbl_status)

        # --- Lật ngang/dọc + hai ô gốc X/Y (cùng hàng cho gọn) ---
        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(6)
        self.cb_flip_h = QCheckBox(tr("dialog.flip_horizontal", "Flip horizontal"), self)
        self.cb_flip_v = QCheckBox(tr("dialog.flip_vertical", "Flip vertical"), self)
        grid.addWidget(self.cb_flip_h, 0, 0, 1, 2)
        grid.addWidget(self.cb_flip_v, 0, 2, 1, 2)

        grid.addWidget(QLabel(tr("dialog.bitmap_x_origin", "x-origin:"), self), 1, 0)
        self.spin_x = QSpinBox(self)
        self.spin_x.setRange(-BITMAP_ORIGIN_RANGE, BITMAP_ORIGIN_RANGE)
        self.spin_x.valueChanged.connect(self._refresh_preview)
        grid.addWidget(self.spin_x, 1, 1)
        grid.addWidget(QLabel(tr("dialog.bitmap_y_origin", "y-origin:"), self), 1, 2)
        self.spin_y = QSpinBox(self)
        self.spin_y.setRange(-BITMAP_ORIGIN_RANGE, BITMAP_ORIGIN_RANGE)
        self.spin_y.valueChanged.connect(self._refresh_preview)
        grid.addWidget(self.spin_y, 1, 3)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(3, 1)
        layout.addLayout(grid)

        self.preview = _ImagePreview(self)
        layout.addWidget(self.preview, 1)

        # State: đường dẫn vừa chọn (rỗng = không đổi ảnh đang có).
        self._selected_path: str = ""
        self._removed = False

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------
    def _owner_widget(self):
        return getattr(self.owner, "widget", None) if self.owner else None

    def _on_assign(self):
        path, _ = file_dialog.get_open_file_name(
            self, tr("dialog.choose_image_file", "Choose image file"),
            _IMAGE_FILTER, hint=self._selected_path)
        if not path:
            return
        from util.task_progress import wait_cursor
        self._selected_path = path
        self._removed = False
        with wait_cursor():
            pm = QPixmap(path)
            self.preview.preview(pm if not pm.isNull() else None)
            self.btn_export.setEnabled(not pm.isNull())
            self.lbl_status.setText("")
            self._push_live()

    def _on_delete(self):
        self._selected_path = ""
        self._removed = True
        self.preview.preview(None)
        self.btn_export.setEnabled(False)
        self.lbl_status.setText("")
        self._push_live()

    def _on_export(self):
        """Lưu ảnh GỐC (không lật) ra file — theo bRVBitmapExportierenClick."""
        raw = self._current_bytes()
        if not raw:
            self.lbl_status.setText(
                tr("dialog.export_no_image", "No image to export"))
            return
        target, _ = file_dialog.get_save_file_name(
            self, tr("dialog.export_image_title", "Export bitmap"),
            EXPORT_FILTERS, hint=self._selected_path)
        if not target:
            return
        from util.task_progress import wait_cursor
        if not os.path.splitext(target)[1]:
            target += "." + (ImageDialogSheet.sniff_image_format(raw) or "png")
        ext = os.path.splitext(target)[1].lstrip(".").lower()
        actual = ImageDialogSheet.sniff_image_format(raw)
        want = EXPORT_CONVERTIBLE.get(ext, "")
        with wait_cursor():
            if want and actual and want != actual:
                pm = QPixmap()
                if pm.loadFromData(raw) and pm.save(target, want.upper()):
                    self.lbl_status.setText(
                        tr("dialog.export_done", "Exported") + f": {target}")
                    return
            try:
                Path(target).write_bytes(raw)
                self.lbl_status.setText(
                    tr("dialog.export_done", "Exported") + f": {target}")
            except OSError as exc:
                self.lbl_status.setText(
                    tr("dialog.export_failed", "Export failed") + f": {exc}")

    # ------------------------------------------------------------------
    # Đọc nội dung ảnh (chọn > nhúng hex > URL), giữ nguyên như tab Image
    # ------------------------------------------------------------------
    def _current_bytes(self) -> bytes:
        if self._selected_path and os.path.isfile(self._selected_path):
            try:
                return Path(self._selected_path).read_bytes()
            except OSError:
                return b""
        model = getattr(self.owner, "model", None)
        if model is None:
            return b""
        hex_data = model.get_string(ATTR_IMAGE_DATA, "")
        if hex_data:
            try:
                return bytes.fromhex(hex_data)
            except ValueError:
                return b""
        url = model.get_string(ATTR_IMAGE_URL, "")
        if url and os.path.isfile(url):
            try:
                return Path(url).read_bytes()
            except OSError:
                return b""
        return b""

    def _refresh_preview(self, *args):
        """Xem lại ảnh khi đổi lật/gốc (chỉ preview, không sửa model)."""
        if self._removed:
            return
        raw = self._current_bytes()
        if not raw:
            return
        pm = QPixmap()
        if pm.loadFromData(raw):
            self.preview.preview(self._apply_flip(pm))

    def _apply_flip(self, pm: QPixmap) -> QPixmap:
        flip_h = self.cb_flip_h.isChecked()
        flip_v = self.cb_flip_v.isChecked()
        if not (flip_h or flip_v):
            return pm
        transform = QTransform()
        transform.scale(-1 if flip_h else 1, -1 if flip_v else 1)
        return pm.transformed(transform, Qt.TransformationMode.SmoothTransformation)

    def _push_live(self):
        """Xem SỐNG trên canvas: bảo widget vẽ lại theo ảnh/flip/gốc đang chọn."""
        widget = self._owner_widget()
        if widget is not None and hasattr(widget, "preview_bitmap"):
            widget.preview_bitmap(
                path_or_hex=self._selected_path, removed=self._removed,
                flip_h=self.cb_flip_h.isChecked(),
                flip_v=self.cb_flip_v.isChecked(),
                origin_x=self.spin_x.value(), origin_y=self.spin_y.value())

    # ------------------------------------------------------------------
    # PropertyDialogSheet interface
    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        self._selected_path = ""
        self._removed = False
        embed = bool(model.get_string(ATTR_IMAGE_DATA, ""))
        url = model.get_string(ATTR_IMAGE_URL, "")

        self.cb_flip_h.setChecked(
            model.get(ATTR_IMAGE_FLIP_H, False) in (True, 1, "1", "true", "True"))
        self.cb_flip_v.setChecked(
            model.get(ATTR_IMAGE_FLIP_V, False) in (True, 1, "1", "true", "True"))
        self.spin_x.setValue(int(model.get(ATTR_BITMAP_ORIGIN_X, 0) or 0))
        self.spin_y.setValue(int(model.get(ATTR_BITMAP_ORIGIN_Y, 0) or 0))

        pm = None
        if embed:
            raw = self._current_bytes()
            if raw:
                cand = QPixmap()
                if cand.loadFromData(raw):
                    pm = cand
        elif url and os.path.isfile(url):
            cand = QPixmap(url)
            if not cand.isNull():
                pm = cand
        self.btn_export.setEnabled(pm is not None)
        if pm is not None:
            self.preview.preview(self._apply_flip(pm))

    def save_properties(self, model: WidgetModel):
        # Gỡ toàn bộ ảnh -> xoá cả ba khoá (URL/nhúng/gốc), trả chuỗi vector sạch.
        if self._removed:
            for key in (ATTR_IMAGE_URL, ATTR_IMAGE_DATA,
                        ATTR_BITMAP_ORIGIN_X, ATTR_BITMAP_ORIGIN_Y):
                if model.contains(key):
                    model.remove(key)
        elif self._selected_path:
            path = self._selected_path
            model.put(ATTR_IMAGE_URL, path)
            try:
                raw = Path(path).read_bytes()
                # UPPERCASE hex để khớp SimpleBinDecoder.java như tab Image.
                model.put(ATTR_IMAGE_DATA, raw.hex().upper())
            except OSError:
                model.remove(ATTR_IMAGE_DATA)

        # Cờ lật: chỉ ghi khi bật, mặc định (không) thì xoá cho .pap gọn.
        for key, box in ((ATTR_IMAGE_FLIP_H, self.cb_flip_h),
                         (ATTR_IMAGE_FLIP_V, self.cb_flip_v)):
            if box.isChecked():
                model.put(key, 1)
            elif model.contains(key):
                model.remove(key)

        # Gốc X/Y: chỉ ghi khi khác 0 (mặc định).
        for key, spin in ((ATTR_BITMAP_ORIGIN_X, self.spin_x),
                          (ATTR_BITMAP_ORIGIN_Y, self.spin_y)):
            if spin.value():
                model.put(key, spin.value())
            elif model.contains(key):
                model.remove(key)
