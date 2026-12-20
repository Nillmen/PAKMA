"""
Ánh xạ từ ImageWidget.java & MultiImageWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Hiển thị hình ảnh tĩnh, ảnh nhúng và ma trận hoạt ảnh sprite đa khung hình (Image Matrix).
"""
import base64
import os
import re
import zipfile
from typing import List, Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF, QByteArray
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPixmap, QImage

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.dash_utils import parse_dash_pattern
from util.i18n import tr
from util.image_fit import fit_keep_aspect
from util.shape_style import border_width as _border_width, is_filled
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    GAUGE_PREFIX_IMAGE, IMAGE_DEFAULT_WIDTH, IMAGE_DEFAULT_HEIGHT,
    IMAGE_COLOR_DUMMY_BG,
    COLOR_MEDIA_PLACEHOLDER_BORDER, COLOR_MEDIA_PLACEHOLDER_TEXT,
    ATTR_COLOR, ATTR_BORDER_COLOR, ATTR_DASHES,
    ATTR_IMAGE_URL, ATTR_IMAGE_DATA, ATTR_ZIP_URL, ATTR_IMAGE_SIG_INDEX,
    ATTR_IMAGE_FLIP_H, ATTR_IMAGE_FLIP_V, ATTR_TERM_VALUE, ATTR_SCRIPT_SUFFIX
)

_IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".svg", ".webp")


def _natural_sort_key(name: str):
    return [int(tok) if tok.isdigit() else tok.lower() for tok in re.split(r"(\d+)", name)]


def decode_embedded_image_bytes(data_str: str) -> Optional[bytes]:
    """Giải mã dữ liệu ảnh nhúng hỗ trợ cả chuẩn Hex (JPAKMA/ImageDialogSheet) lẫn Base64."""
    if not data_str:
        return None
    s = str(data_str).strip()
    if not s:
        return None
    # 1. Thử Hex trước (chuẩn JPAKMA SimpleBinDecoder & ImageDialogSheet)
    try:
        raw = bytes.fromhex(s)
        if raw:
            img = QImage.fromData(raw)
            if not img.isNull():
                return raw
    except ValueError:
        pass
    # 2. Dự phòng Base64 (tương thích ngược các file/API cũ)
    try:
        raw = base64.b64decode(s, validate=False)
        if raw:
            img = QImage.fromData(raw)
            if not img.isNull():
                return raw
    except Exception:
        pass
    return None


def decode_embedded_image(data_str: str) -> Optional[QPixmap]:
    """Giải mã chuỗi ảnh nhúng (Hex hoặc Base64) thành QPixmap hợp lệ."""
    raw = decode_embedded_image_bytes(data_str)
    if not raw:
        return None
    pm = QPixmap()
    if pm.loadFromData(raw) and not pm.isNull():
        return pm
    return None


class ImageWidget(Widget):
    """
    Khung hiển thị hình ảnh trên Canvas (Ánh xạ từ ImageWidget.java).
    """
    PREFIX = GAUGE_PREFIX_IMAGE
    # Capability 0.7.6: có tab Image trong Properties (xem ImageDialogSheet).
    supports_image = True
    # Ảnh giữ tỉ lệ khi "Scale to fit" bật: hình mẫu (người, xe, tên lửa...)
    # không bị kéo méo trong khung vuông. MultiImage tắt cờ này để sprite
    # ma trận vẫn lấp đầy khung như cũ.
    preserve_image_aspect = True
    # Có tab Image hỗ trợ lật ngang/dọc (PAKMA: Tbitmapx horizontal_/
    # vertikal_gespiegelt). Rect/Oval/Pin cũng nhận ảnh nhưng chỉ tô kín
    # khung nên không bật cờ này -> hộp thoại ẩn hàng lật cho chúng.
    supports_image_flip = True
    # P1-only (PAKMA 2002: ed_bitmap / ed_benutzer_bitmap): chỉ đặt vị trí, giữ kích thước.
    supports_point_binding = True
    point_geometry_kind = "single"
    point_names = ("P1",)

    def __init__(self, name: str = f"{GAUGE_PREFIX_IMAGE}1", parent=None,
                 width: float = IMAGE_DEFAULT_WIDTH, height: float = IMAGE_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self.supports_shear = True
        self.fill_color = QColor(IMAGE_COLOR_DUMMY_BG)
        self.border_color = QColor(COLOR_MEDIA_PLACEHOLDER_BORDER)
        self._pixmap: Optional[QPixmap] = None
        self._init_handles()

    def set_image_file(self, file_path: str):
        """Nạp ảnh từ đường dẫn tệp trên đĩa."""
        if os.path.exists(file_path):
            self._pixmap = QPixmap(file_path)
            self._mask_flip_cache = None
            self.model.put(ATTR_IMAGE_URL, file_path)
            self.update()
            from gui.util.bitmap_mask import notify_mask_dependents
            notify_mask_dependents(self, geometry_changed=True)

    def set_embedded_image(self, data_str: str):
        """Nạp ảnh từ dữ liệu chuỗi nhúng (hỗ trợ cả Hex lẫn Base64)."""
        pm = decode_embedded_image(data_str)
        if pm is not None and not pm.isNull():
            self._pixmap = pm
            self._mask_flip_cache = None
            self.model.put(ATTR_IMAGE_DATA, data_str)
            self.update()
            from gui.util.bitmap_mask import notify_mask_dependents
            notify_mask_dependents(self, geometry_changed=True)

    def current_mask_pixmap(self) -> Optional[QPixmap]:
        """Trả về QPixmap hiện hành (đã áp lật H/V của chính ImageWidget) để widget khác dùng làm Bitmap Mask."""
        if self._pixmap is None or self._pixmap.isNull():
            loaded = self._load_pixmap_from_model()
            if loaded is not None and not loaded.isNull():
                self._pixmap = loaded
        if self._pixmap is None or self._pixmap.isNull():
            return None
        flip_h, flip_v = self.flip_flags()
        if not (flip_h or flip_v):
            return self._pixmap
        key = (self._pixmap.cacheKey(), flip_h, flip_v)
        cached = getattr(self, "_mask_flip_cache", None)
        if cached is not None and cached[0] == key:
            return cached[1]
        from PyQt6.QtGui import QTransform
        tf = QTransform()
        tf.scale(-1.0 if flip_h else 1.0, -1.0 if flip_v else 1.0)
        pm = self._pixmap.transformed(tf, Qt.TransformationMode.SmoothTransformation)
        self._mask_flip_cache = (key, pm)
        return pm

    def _load_pixmap_from_model(self) -> Optional[QPixmap]:
        """Nạp QPixmap hiện hành từ model: ưu tiên ảnh nhúng (Hex/Base64) rồi tới URL."""
        if not hasattr(self, "model") or not self.model:
            return None
        embedded = self.model.get_string(ATTR_IMAGE_DATA, "")
        if embedded:
            pm = decode_embedded_image(embedded)
            if pm is not None and not pm.isNull():
                return pm
        img_url = self.model.get_string(ATTR_IMAGE_URL, "")
        if img_url:
            path = str(img_url)
            if not os.path.exists(path):
                from util.resource_manager import get_image_path
                alt = get_image_path(os.path.basename(path))
                path = alt if os.path.exists(alt) else ""
            if path:
                pm = QPixmap(path)
                if not pm.isNull():
                    return pm
        return None

    def update_from_model(self):
        """Đồng bộ kích thước, vị trí, Display và nạp lại/xoá ảnh từ WidgetModel."""
        super().update_from_model()
        self._pixmap = self._load_pixmap_from_model()
        self._mask_flip_cache = None
        self.update()
        from gui.util.bitmap_mask import notify_mask_dependents
        notify_mask_dependents(self, geometry_changed=True)

    def clear_image(self):
        """Gỡ ảnh khỏi widget (Trả về dummy pattern). Ánh xa ImageWidgetCommand(m, null)."""
        self._pixmap = None
        self._mask_flip_cache = None
        for key in (ATTR_IMAGE_URL, ATTR_IMAGE_DATA):
            if self.model.contains(key):
                self.model.remove(key)
        self.update()
        from gui.util.bitmap_mask import notify_mask_dependents
        notify_mask_dependents(self, geometry_changed=True)
        if self.scene():
            self.scene().update()

    def _draw_dummy_pattern(self, painter: QPainter, r: QRectF):
        """Khung net duc + dong chu bao khi chua co anh (giong VideoWidget, bo dau X do)."""
        painter.setBrush(QBrush(QColor(IMAGE_COLOR_DUMMY_BG)))
        painter.setPen(QPen(QColor(COLOR_MEDIA_PLACEHOLDER_BORDER), 1.0, Qt.PenStyle.DashLine))
        painter.drawRect(r)
        font = painter.font()
        font.setPointSizeF(max(6.0, min(r.width(), r.height()) * 0.08))
        painter.setFont(font)
        painter.setPen(QPen(QColor(COLOR_MEDIA_PLACEHOLDER_TEXT)))
        painter.drawText(r, Qt.AlignmentFlag.AlignCenter,
                         tr("ui.image_placeholder", "No image to display"))

    def _scale_to_fit(self) -> bool:
        """Đọc cờ "Scale to fit" từ model (mặc định bật)."""
        return self.model.get("scale", True) in (True, 1, "1", "true", "True")

    def _bool_attr(self, key: str) -> bool:
        """Đọc một cờ boolean trong model (chấp nhận True/1/"1"/"true")."""
        return self.model.get(key, False) in (True, 1, "1", "true", "True")

    def flip_flags(self) -> tuple[bool, bool]:
        """Cờ (lật ngang, lật dọc) — PAKMA: horizontal_/vertikal_gespiegelt."""
        return (self._bool_attr(ATTR_IMAGE_FLIP_H),
                self._bool_attr(ATTR_IMAGE_FLIP_V))

    def _draw_image(self, painter: QPainter):
        """Vẽ pixmap trong khung đích, lật quanh tâm nếu bật lật ngang/dọc.

        PyQt6 không có overload drawPixmap(QRectF, QPixmap) nên phải đưa cả
        khung nguồn (toàn bộ ảnh) — xem common pitfall PyQt6 QPainter.
        """
        target = self._image_target_rect()
        source = QRectF(self._pixmap.rect())
        flip_h, flip_v = self.flip_flags()
        if not (flip_h or flip_v):
            painter.drawPixmap(target, self._pixmap, source)
            return
        painter.save()
        painter.translate(target.center())
        painter.scale(-1.0 if flip_h else 1.0, -1.0 if flip_v else 1.0)
        painter.translate(-target.center())
        painter.drawPixmap(target, self._pixmap, source)
        painter.restore()

    def _image_target_rect(self) -> QRectF:
        """Khung đặt ảnh trong widget (xem preserve_image_aspect)."""
        r = self.rect()
        if not self._pixmap or self._pixmap.isNull():
            return r
        if not self._scale_to_fit():
            # JPAKMA: scaleToFit=false -> vẽ đúng kích thước gốc, góc trên trái.
            return QRectF(r.left(), r.top(), float(self._pixmap.width()),
                          float(self._pixmap.height()))
        if self.preserve_image_aspect:
            return fit_keep_aspect(r, self._pixmap.width(), self._pixmap.height())
        return r

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 0. Nền Display nếu người dùng chọn màu tô (hoặc màu động)
        has_bg = (
            getattr(self, "_anim_color", None) is not None
            or (hasattr(self, "model") and self.model and self.model.contains(ATTR_COLOR))
        )
        if has_bg and is_filled(self.model):
            bg = self.color
            if bg is not None and bg.isValid():
                painter.setBrush(QBrush(bg))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawRect(r)

        # 1. Nếu có pixmap đã nạp -> Vẽ ảnh theo khung giữ tỉ lệ
        if self._pixmap is None or self._pixmap.isNull():
            loaded = self._load_pixmap_from_model()
            if loaded is not None and not loaded.isNull():
                self._pixmap = loaded

        if self._pixmap and not self._pixmap.isNull():
            self._draw_image(painter)
        else:
            self._draw_dummy_pattern(painter, r)

        # 1b. Viền Display (nếu người dùng bật border > 0)
        if hasattr(self, "model") and self.model:
            b_w = _border_width(self.model, 0.0)
            if b_w > 0:
                b_col = (
                    get_color(self.model, ATTR_BORDER_COLOR, None)
                    or get_color(self.model, "bordercolor", None)
                    or QColor(COLOR_MEDIA_PLACEHOLDER_BORDER)
                )
                pen = QPen(b_col, b_w)
                dashes = self.model.get_string(ATTR_DASHES, "") or ""
                if dashes:
                    pat = parse_dash_pattern(dashes)
                    if pat:
                        pen.setDashPattern(pat)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(pen)
                painter.drawRect(r)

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
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
        from gui.dlg.image_dialog_sheet import ImageDialogSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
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
        from gui.action.image_actions import IMAGE_FILE_FILTER
        from gui.util import file_dialog
        from util.constants import ACTION_CHANGE_IMAGE
        from util.i18n import tr
        parent = None
        scene = self.scene()
        if scene and scene.views():
            parent = scene.views()[0]
        current = str(self.model.get(ATTR_IMAGE_URL, "") or "")
        path, _ = file_dialog.get_open_file_name(
            parent, tr("action.change_image", ACTION_CHANGE_IMAGE),
            IMAGE_FILE_FILTER, hint=current)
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
    # Sprite ma trận phải lấp đầy khung như JPAKMA -> không ép giữ tỉ lệ.
    preserve_image_aspect = False

    def __init__(self, name: str = f"{GAUGE_PREFIX_IMAGE}1", parent=None,
                 width: float = IMAGE_DEFAULT_WIDTH, height: float = IMAGE_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self._frames: List[QPixmap] = []
        self._loaded_zip_url: str = ""
        self._frame_index: int = 0

        if not self.model.contains(ATTR_IMAGE_SIG_INDEX):
            self.model.put(ATTR_IMAGE_SIG_INDEX, 0)
        self._sync_archive_frames()

    def frame_count(self) -> int:
        """Số lượng khung hình đã nạp từ kho ảnh `.zip`/`.ibe`."""
        return len(self._frames)

    def _load_zip_frames(self, zip_path: str) -> Optional[List[QPixmap]]:
        """Đọc danh sách ảnh (sắp xếp tự nhiên) từ tệp `.zip`/`.ibe`.

        Dùng TaskProgress (hiện hộp tiến trình + nút Cancel nếu > 40 khung hoặc
        chạy quá 400ms). Trả về None nếu người dùng bấm Cancel để giữ trạng thái cũ.
        """
        frames: List[QPixmap] = []
        if not zip_path or not os.path.isfile(zip_path):
            return frames
        from util.task_progress import TaskProgress
        from util.i18n import tr

        parent_win = None
        try:
            sc = self.scene()
            if sc is not None and hasattr(sc, "views") and sc.views():
                parent_win = sc.views()[0].window()
        except Exception:
            parent_win = None

        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                names = [
                    n for n in zf.namelist()
                    if not n.endswith("/")
                    and "__MACOSX" not in n
                    and os.path.splitext(n)[1].lower() in _IMAGE_EXTS
                ]
                names.sort(key=_natural_sort_key)
                if not names:
                    return frames
                with TaskProgress(
                    parent=parent_win,
                    label=tr("ui.loading_frames", "Loading image frames..."),
                    total=len(names),
                    threshold=40,
                    cancel_text=tr("common.cancel", "Cancel"),
                    title=tr("ui.loading_title", "Loading"),
                ) as progress:
                    for n in names:
                        if progress.tick():
                            return None
                        try:
                            raw = zf.read(n)
                            pm = QPixmap()
                            if raw and pm.loadFromData(raw) and not pm.isNull():
                                frames.append(pm)
                        except Exception:
                            continue
        except (zipfile.BadZipFile, OSError):
            return []
        return frames

    def _sync_archive_frames(self):
        """Đồng bộ danh sách khung hình từ `ziparchive` và chọn khung theo `index`."""
        if not hasattr(self, "model") or not self.model:
            return
        zip_url = (self.model.get_string(ATTR_ZIP_URL, "") or "").strip()
        if zip_url != self._loaded_zip_url:
            prev_url = self._loaded_zip_url
            loaded = self._load_zip_frames(zip_url) if zip_url else []
            if loaded is None:
                # Người dùng đã bấm Cancel -> giữ nguyên bộ khung hình trước đó
                self._loaded_zip_url = prev_url
                return
            self._loaded_zip_url = zip_url
            self._frames = loaded
        idx = self.model.get_int(ATTR_IMAGE_SIG_INDEX, 0)
        self._frame_index = idx
        if self._frames:
            clamped = max(0, min(len(self._frames) - 1, int(idx)))
            self._pixmap = self._frames[clamped]

    def set_frame_index(self, idx: int):
        """Chọn khung hình thứ `idx` trong chuỗi sprite (kẹp vào [0, N-1])."""
        self._frame_index = int(idx)
        if self._frames:
            clamped = max(0, min(len(self._frames) - 1, self._frame_index))
            if self._pixmap is not self._frames[clamped]:
                self._pixmap = self._frames[clamped]
                self._mask_flip_cache = None
                self.update()
                from gui.util.bitmap_mask import notify_mask_dependents
                notify_mask_dependents(self)

    def set_value(self, val: float):
        """Cho phép điều khiển khung sprite qua `valueterm` hoặc PASCL `setValue()`."""
        try:
            self.set_frame_index(int(round(float(val))))
        except (TypeError, ValueError):
            pass

    def update_from_model(self):
        """Nạp lại ảnh đơn hoặc kho ảnh `.zip`/`.ibe` và chỉ số khung từ model."""
        super().update_from_model()
        self._loaded_zip_url = ""  # buộc đọc lại nếu tệp trên đĩa vừa đổi
        self._sync_archive_frames()
        self._mask_flip_cache = None
        self.update()
        from gui.util.bitmap_mask import notify_mask_dependents
        notify_mask_dependents(self, geometry_changed=True)

    def apply_simulation_step(self, t: float, variables: Optional[dict] = None,
                              *, skip_graph: bool = False):
        super().apply_simulation_step(t, variables, skip_graph=skip_graph)
        if not (hasattr(self, "model") and self.model and self._frames):
            return
        idx_expr = (
            self.model.get_string(ATTR_IMAGE_SIG_INDEX + ATTR_SCRIPT_SUFFIX, "")
            or self.model.get_string("indexterm", "")
        ).strip()
        if idx_expr:
            ctx = dict(variables) if variables else {}
            ctx["t"] = t
            val = self._eval_bound_term(idx_expr, ctx, is_x=True)
            if val is not None:
                try:
                    self.set_frame_index(int(round(float(val))))
                except (TypeError, ValueError):
                    pass

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính cho MultiImageWidget.
        Anh xa JPAKMA MultiImageWidget.java: MultiImageSheet (FRONT) + Ort + Winkel
        + Farb + Coordinate system (thua ke ImageWidget -> AnimWidgetBase).
        MultiImageSheet ke thua ImageDialogSheet va bo sung them ZIP archive URL."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
        from gui.dlg.multi_image_sheet import MultiImageSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        pd.add_sheet(MultiImageSheet(pd), PropertyDialog.FRONT)
        return pd
