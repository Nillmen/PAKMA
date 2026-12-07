"""
Ánh xạ từ ImageDialogSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Ảnh (Image) cho Animation Widget: chọn file, thư viện HÌNH MẪU
dựng sẵn (bitmap của PAKMA Delphi — xem util/figure_library.py), Nhúng
(Embed), Co giãn (Scale to fit), Lật ngang/dọc (PAKMA: gespiegelt), XUẤT ảnh
(PAKMA 2002: bBenutzerBitmapExportieren) và xem trước.
"""
import os
from pathlib import Path
from typing import Tuple
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QCheckBox, QGraphicsView, QGraphicsScene,
    QGroupBox, QScrollArea, QGridLayout, QToolButton, QFrame, QWidget
)
from PyQt6.QtCore import Qt, QRectF, QSize
from PyQt6.QtGui import QPixmap, QPainter, QIcon

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.util import file_dialog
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

# Bộ lọc hộp thoại "Export bitmap" của PAKMA 2002 (sdBenutzerBitmapExportieren:
# 'Alle Dateien (*.*)|*.*|Bitmaps (*.bmp)|*.bmp'), mở thêm các định dạng Qt ghi được.
EXPORT_FILTERS = ("Bitmaps (*.bmp);;PNG image (*.png);;JPEG image (*.jpg);"
                  "All Files (*)")
# Định dạng Qt có thể CHUYỂN ĐỔI khi người dùng chọn đuôi khác ảnh gốc.
EXPORT_CONVERTIBLE = {"bmp": "bmp", "png": "png", "jpg": "jpg", "jpeg": "jpg"}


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
    # Cache 31 QIcon hinh mau o muc lop (BUG-04): tranh doc lai 31 PNG tu dia
    # moi lan mo Properties cua Image/MultiImage.
    _FIGURE_ICON_CACHE = {}

    @classmethod
    def _cached_figure_icon(cls, path: str) -> QIcon:
        icon = cls._FIGURE_ICON_CACHE.get(path)
        if icon is None:
            icon = QIcon(path)
            cls._FIGURE_ICON_CACHE[path] = icon
        return icon

    def is_applicable(self) -> bool:
        """Chỉ hiện tab Image cho đối tượng ảnh chuyên biệt (`supports_image = True`).

        Các đối tượng hình học / đồ thị / chốt ghim (Rect/Oval/Pin/Graph/...)
        không mang tab Image để tránh trùng lặp với ImageWidget/MultiImageWidget.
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

        # PAKMA 2002 (tsBenutzerBitmap + tsBitmap) có nút '&Export' bên cạnh
        # 'Assign'; JPAKMA không có -> PyPAKMA theo bản PAKMA. Chỉ bật khi
        # thật sự có ảnh để xuất (ảnh nhúng, URL, hoặc ảnh vừa chọn).
        self.btn_export = QPushButton(tr('dialog.export_image', "Export image..."), self)
        self.btn_export.clicked.connect(self._on_export_image)
        self.btn_export.setEnabled(False)
        btn_row.addWidget(self.btn_export)
        layout.addLayout(btn_row)

        # Dòng trạng thái ngắn gọn thay cho hộp thoại chặn (dùng được cả headless).
        self.lbl_status = QLabel("", self)
        self.lbl_status.setObjectName("lblImageStatus")
        layout.addWidget(self.lbl_status)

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
        # Lazy-build lưới 31 nút hình mẫu: chỉ dựng khi mở tab Image (sheet_enter/showEvent)
        # hoặc khi truy cập thuộc tính `figure_buttons`, tránh tạo 31 QToolButton khi tab ẩn.
        self._figures_built: bool = False
        self._figure_buttons: list = []
        self._pending_highlight_path: str = ""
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
        self._removed: bool = False

    @property
    def figure_buttons(self):
        """Danh sách (Figure, QToolButton); tự động dựng lưới khi truy cập lần đầu."""
        self._ensure_figures_built()
        return self._figure_buttons

    def _ensure_figures_built(self):
        if self._figures_built:
            return
        self._figures_built = True
        holder = QWidget(self.figure_scroll)
        grid = QGridLayout(holder)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(2)
        for index, figure in enumerate(FIGURES):
            btn = QToolButton(holder)
            btn.setAutoRaise(True)
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.setIcon(self._cached_figure_icon(figure_path(figure)))
            btn.setIconSize(QSize(FIGURE_ICON_SIDE, FIGURE_ICON_SIDE))
            btn.setToolTip(tr(f"figures.{figure.key}", figure.label))
            btn.clicked.connect(
                lambda _checked=False, f=figure: self._choose_figure(f))
            grid.addWidget(btn, index // FIGURE_COLUMNS, index % FIGURE_COLUMNS)
            self._figure_buttons.append((figure, btn))
        self.figure_scroll.setWidget(holder)
        if self._pending_highlight_path:
            self._highlight_figure(self._pending_highlight_path)

    def sheet_enter(self) -> bool:
        self._ensure_figures_built()
        return super().sheet_enter()

    def showEvent(self, event):
        self._ensure_figures_built()
        super().showEvent(event)

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------
    def _on_load_image(self):
        file_path, _ = file_dialog.get_open_file_name(
            self,
            tr('dialog.choose_image_file', "Choose image file"),
            tr('dialog.image_filter', "Image Files (*.png *.jpg *.jpeg *.gif *.bmp *.svg);;All Files (*)"),
            hint=self._selected_path or self._orig_url
        )
        if file_path:
            from util.task_progress import wait_cursor
            with wait_cursor():
                self._removed = False
                self._selected_path = file_path
                self._highlight_figure(file_path)
                pm = QPixmap(file_path)
                self.preview.preview(pm if not pm.isNull() else None)
                self.btn_export.setEnabled(True)

    def _choose_figure(self, figure):
        """Chọn hình mẫu: nạp PNG đi kèm và bật Embed để tệp .pap tự chứa.

        Hình mẫu nằm trong resources/figures nên nếu không nhúng, tệp .pap
        mở trên máy khác sẽ mất ảnh (đường dẫn tuyệt đối của máy này).
        """
        path = figure_path(figure)
        self._removed = False
        self._selected_path = path
        self.cb_embed.setChecked(True)
        pm = QPixmap(path)
        self.preview.preview(pm if not pm.isNull() else None)
        self.btn_export.setEnabled(True)

    def _highlight_figure(self, path: str):
        """Đánh dấu nút ứng với ảnh đang dùng (nếu đúng là hình mẫu).

        Nút dùng autoExclusive nên setChecked(False) trên nút đang chọn là
        no-op; phải tạm tắt cờ loại trừ để xoá hết dấu cũ rồi bật lại.
        """
        self._pending_highlight_path = path or ""
        if not self._figures_built:
            return
        target = os.path.normcase(os.path.abspath(path)) if path else ""
        for _figure, btn in self._figure_buttons:
            btn.setAutoExclusive(False)
            btn.setChecked(False)
        for figure, btn in self._figure_buttons:
            btn.setAutoExclusive(True)
            if target and target == os.path.normcase(os.path.abspath(figure_path(figure))):
                btn.setChecked(True)

    def _on_remove_image(self):
        self._removed = True
        self._selected_path = ""
        self._highlight_figure("")
        self.preview.preview(None)
        self.btn_export.setEnabled(False)

    # ------------------------------------------------------------------
    # Xuất ảnh (PAKMA 2002: bBenutzerBitmapExportierenClick)
    # ------------------------------------------------------------------
    @staticmethod
    def sniff_image_format(raw: bytes) -> str:
        """Nhận dạng định dạng ảnh qua chữ ký đầu file ('' = không rõ, vd SVG)."""
        if not raw:
            return ""
        if raw[:8] == b"\x89PNG\r\n\x1a\n":
            return "png"
        if raw[:2] == b"BM":
            return "bmp"
        if raw[:3] == b"\xff\xd8\xff":
            return "jpg"
        if raw[:6] in (b"GIF87a", b"GIF89a"):
            return "gif"
        return ""

    def _current_model(self) -> WidgetModel:
        """Model đang sửa: PropertyDialog (that) hoặc owner giả trong test."""
        return getattr(self.owner, "model", None)

    def export_payload(self) -> Tuple[bytes, str]:
        """(nội dung ảnh gốc, tên gợi ý) của ảnh đang gắn trên đối tượng.

        Thứ tự ưu tiên: ảnh vừa chọn trong hộp thoại → ảnh nhúng (hex) trong
        model → file URL. Giống PAKMA, xuất NGUYÊN ảnh gốc, không áp lật
        ngang/dọc (bản Delphi ghi thẳng file bmp tạm của ảnh, chưa xử lý gì).
        Trả `(b"", "")` khi không có ảnh.
        """
        if self._removed:
            return b"", ""

        path = self._selected_path
        if path and os.path.isfile(path):
            try:
                return Path(path).read_bytes(), os.path.basename(path)
            except OSError:
                pass

        model = self._current_model()
        if model is None:
            return b"", ""

        url = model.get_string(ATTR_IMAGE_URL, "")
        hex_data = model.get_string(ATTR_IMAGE_DATA, "")
        if hex_data:
            from gui.widget.image_widget import decode_embedded_image_bytes
            raw = decode_embedded_image_bytes(hex_data) or b""
            if raw:
                # Giữ tên + đuôi của ảnh gốc; ảnh nhúng không kèm tên nên
                # lấy basename URL, rồi đến tên đối tượng làm mặc định.
                name = os.path.basename(url) if url else ""
                if not name:
                    base = getattr(model, "name", "") or "image"
                    ext = self.sniff_image_format(raw)
                    name = f"{base}.{ext}" if ext else f"{base}.png"
                return raw, name

        if url and os.path.isfile(url):
            try:
                return Path(url).read_bytes(), os.path.basename(url)
            except OSError:
                pass
        return b"", ""

    def _on_export_image(self):
        """Lưu ảnh của đối tượng ra file do người dùng chọn (không sửa model)."""
        raw, suggested = self.export_payload()
        if not raw:
            self.lbl_status.setText(
                tr('dialog.export_no_image', "No image to export"))
            return

        target, _sel = file_dialog.get_save_file_name(
            self,
            tr('dialog.export_image_title', "Export bitmap"),
            EXPORT_FILTERS, hint=suggested)
        if not target:
            return

        from util.task_progress import wait_cursor
        # PAKMA tự nối '.bmp' khi tên không có phần mở -> làm tương tự theo
        # định dạng thật của ảnh.
        if not os.path.splitext(target)[1]:
            target += "." + (self.sniff_image_format(raw) or "png")

        ext = os.path.splitext(target)[1].lstrip(".").lower()
        actual = self.sniff_image_format(raw)
        want = EXPORT_CONVERTIBLE.get(ext, "")
        with wait_cursor():
            # Đuôi khác định dạng ảnh gốc -> chuyển mã bằng Qt thay vì ghi sai đuôi.
            if want and actual and want != actual:
                pm = QPixmap()
                if pm.loadFromData(raw) and pm.save(target, want.upper()):
                    self.lbl_status.setText(
                        tr('dialog.export_done', "Exported") + f": {target}")
                    return

            try:
                Path(target).write_bytes(raw)
            except OSError as exc:
                self.lbl_status.setText(
                    tr('dialog.export_failed', "Export failed") + f": {exc}")
                return
            self.lbl_status.setText(
                tr('dialog.export_done', "Exported") + f": {target}")

    # ------------------------------------------------------------------
    # PropertyDialogSheet interface
    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        """Nạp trạng thái hiện tại từ model vào dialog."""
        self._removed = False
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

        # Nút Export chỉ bật khi có ảnh thật (ảnh nhúng hoặc file đọc được —
        # URL của máy khác thì không xuất được). Đặt TRƯỚC phần preview vì
        # nhánh ảnh nhúng có `return` sớm.
        has_image = bool(self._orig_embed) or (
            bool(self._orig_url) and os.path.isfile(self._orig_url))
        self.btn_export.setEnabled(has_image)
        self.lbl_status.setText("")

        # Hiện preview: ưu tiên embedded (Hex hoặc Base64); nếu không → URL
        if self._orig_embed:
            from gui.widget.image_widget import decode_embedded_image
            pm = decode_embedded_image(model.get_string(ATTR_IMAGE_DATA, ""))
            if pm is not None and not pm.isNull():
                self.preview.preview(pm)
                return

        if self._orig_url:
            pm = QPixmap(self._orig_url)
            if not pm.isNull():
                self.preview.preview(pm)

    def save_properties(self, model: WidgetModel):
        """Lưu trạng thái dialog vào model (mirror ImageWidgetCommand.java)."""
        embed = self.cb_embed.isChecked()
        path = self._selected_path

        if self._removed and not path:
            model.remove(ATTR_IMAGE_URL)
            model.remove(ATTR_IMAGE_DATA)
        else:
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
                    from util.task_progress import wait_cursor
                    try:
                        with wait_cursor():
                            raw = Path(effective_path).read_bytes()
                            # UPPERCASE hex → tương thích SimpleBinDecoder.java của JPAKMA
                            model.put(ATTR_IMAGE_DATA, raw.hex().upper())
                    except (OSError, IOError):
                        # File không đọc được → bỏ embed, giữ URL
                        model.remove(ATTR_IMAGE_DATA)
                elif not embed:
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
