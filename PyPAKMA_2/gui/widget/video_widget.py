"""
VideoWidget - linh kien phat video THAT (MP4/AVI) tren canvas.

Day la MO RONG cua PyPAKMA, anh xa kha nang "Video/AVI" cua ban PAKMA goc
(PAKMA_BorlandDelphi5.0/Sources/AddOns/Video, element Tvideo kieu ed_Video).
JPAKMA khong co component nay, nen day la mot lop PyPAKMA-tu-c.

Ky thuat: QMediaPlayer + QVideoSink. Moi khung hinh giai ma duoc chuyen thanh
QImage va TU VE thang vao paint() cua item -> hinh nam BEN TRONG item, thua
huong toan bo bien do cua Widget (xoay / phong to / dich chon / co gian 8 neo).

Ly do khong dung QVideoWidget + QGraphicsProxyWidget: lop ghep proxy khong
kết xuất duoc surface video trong scene (khung trang den/xam), nen chuyen sang
ve khung hinh thu cong (on dinh hon va test duoc o che do an).

Chi luu DUONG DAN file video (khong nhúng byte vì file video rất lớn).
"""
import os
from typing import Optional

from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QUrl
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QImage
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput, QVideoSink, QVideoFrame

from gui.widget.widget import Widget
from util.i18n import tr
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    GAUGE_PREFIX_VIDEO, VIDEO_DEFAULT_WIDTH, VIDEO_DEFAULT_HEIGHT,
    ATTR_VIDEO_URL, ATTR_VIDEO_LOOP, ATTR_VIDEO_AUTOPLAY, ATTR_VIDEO_SCALE,
    IMAGE_COLOR_DUMMY_BG,
)


class VideoWidget(Widget):
    """Khung phat video tren Canvas (QMediaPlayer + QVideoSink, tu ve khung hinh)."""

    PREFIX = GAUGE_PREFIX_VIDEO
    DEFAULT_WIDTH = VIDEO_DEFAULT_WIDTH
    DEFAULT_HEIGHT = VIDEO_DEFAULT_HEIGHT

    def __init__(self, name: str = f"{GAUGE_PREFIX_VIDEO}1", parent=None,
                 width: float = VIDEO_DEFAULT_WIDTH, height: float = VIDEO_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self.supports_shear = False

        # Player + audio + sink. Sink phat videoFrameChanged cho MOI khung hinh
        # (khong can widget nhin thay duoc), ta doi sang QImage va ve trong paint().
        self._audio = QAudioOutput()
        self._player = QMediaPlayer()
        self._player.setAudioOutput(self._audio)
        self._sink = QVideoSink()
        self._sink.videoFrameChanged.connect(self._on_frame)
        self._player.setVideoSink(self._sink)
        self._player.mediaStatusChanged.connect(self._on_media_status)

        self._frame_image: Optional[QImage] = None
        self._invalid = False
        self._autoplay = False
        self._loop = False
        self._resolved_path: Optional[str] = None

        # Seed gia tri mac dinh CHU cho widget MOI (file cu/model da co thi giu nguyen).
        if hasattr(self, "model") and self.model and ATTR_VIDEO_SCALE not in getattr(self.model, "data", {}):
            self.model.put(ATTR_VIDEO_SCALE, 1)
            self.model.put(ATTR_VIDEO_LOOP, 0)
            self.model.put(ATTR_VIDEO_AUTOPLAY, 1)

        self._load_from_model()
        self._init_handles()

    # ------------------------------------------------------------------
    # Nap / doc nguon video tu model
    # ------------------------------------------------------------------
    def _resolve_path(self, url: str) -> Optional[str]:
        """Duong dan tuy doi hoac tuong doi theo thu muc tai nguyen."""
        if not url:
            return None
        if os.path.isabs(url) and os.path.exists(url):
            return url
        from util.resource_manager import get_image_path
        cand = get_image_path(os.path.basename(url))
        if os.path.exists(cand):
            return cand
        if os.path.exists(url):
            return url
        return None

    def _load_from_model(self):
        if not (hasattr(self, "model") and self.model):
            return
        url = ""
        if hasattr(self.model, "get_string"):
            url = self.model.get_string(ATTR_VIDEO_URL, "")
        else:
            url = str(self.model.get(ATTR_VIDEO_URL, "") or "")
        path = self._resolve_path(url)

        if not path:
            self._player.stop()
            self._player.setSource(QUrl())
            self._resolved_path = None
            self._frame_image = None
            self._invalid = True
            self._autoplay = False
            self._loop = False
            self.update()
            return

        self._invalid = False
        self._autoplay = bool(int(self.model.get(ATTR_VIDEO_AUTOPLAY, 1)))
        self._loop = bool(int(self.model.get(ATTR_VIDEO_LOOP, 0)))

        if path != self._resolved_path:
            # File MOI / doi file -> nap lai; play/loop ap dung khi LoadedMedia.
            self._resolved_path = path
            self._frame_image = None
            self._player.setSource(QUrl.fromLocalFile(path))
        else:
            # Cung file, chi doi loop/autoplay -> ap dung NGAY, KHONG reload.
            # (Reload cung source khong bao gio phat lai LoadedMedia dung luc,
            #  khien play() khong chay va khung hinh bi mat -> dau X.)
            self._player.setLoops(
                QMediaPlayer.Loops.Infinite if self._loop else QMediaPlayer.Loops.Once)
            if self._autoplay:
                self._player.play()
            else:
                self._player.pause()   # giu khung hinh cu, khong ve dau X
        self.update()

    def _on_media_status(self, status):
        name = getattr(status, "name", str(status))
        if name == "InvalidMedia":
            self._invalid = True
            self.update()
        elif name == "LoadedMedia":
            self._invalid = False
            self._player.setLoops(
                QMediaPlayer.Loops.Infinite if self._loop else QMediaPlayer.Loops.Once)
            if self._autoplay:
                self._player.play()
            else:
                self._player.setPosition(0)  # xin 1 khung hinh dau lam poster
            self.update()

    def _on_frame(self, frame: QVideoFrame):
        """Chuyen khung hinh giai ma thanh QImage (ban sao) va ve lai."""
        try:
            if not frame.isValid():
                return
            # PyQt6 6.11: QVideoFrame.toImage() tu map + doi mau sang QImage.
            img = frame.toImage()
            if img is not None and not img.isNull():
                self._frame_image = img
                self.update()
        except Exception:
            pass

    def update_from_model(self):
        """Dong bo hinh hoc (super) + nguon video sau khi nap file / luu dialog."""
        super().update_from_model()
        self._load_from_model()

    # ------------------------------------------------------------------
    # Ve: khung hinh video (neu co) hoac chu bao khi chua co video + vien chon
    # ------------------------------------------------------------------
    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = self.rect()

        if self._frame_image is not None and not self._frame_image.isNull():
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawImage(r, self._frame_image)
        else:
            painter.setBrush(QBrush(QColor(IMAGE_COLOR_DUMMY_BG)))
            painter.setPen(QPen(QColor("#94A3B8"), 1.0, Qt.PenStyle.DashLine))
            painter.drawRect(r)
            font = painter.font()
            font.setPointSizeF(max(6.0, min(r.width(), r.height()) * 0.08))
            painter.setFont(font)
            painter.setPen(QPen(QColor("#64748B")))
            painter.drawText(r, Qt.AlignmentFlag.AlignCenter,
                             tr("ui.video_placeholder", "No video to display"))

        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel = QColor(COLOR_SELECTION_FILL)
            sel.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel))
            painter.drawRect(r.adjusted(1, 1, -1, -1))

        painter.restore()

    # ------------------------------------------------------------------
    # Property dialog
    # ------------------------------------------------------------------
    def create_property_dialog(self, parent=None):
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.video_dialog_sheet import VideoDialogSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(VideoDialogSheet(pd), PropertyDialog.FRONT)
        return pd
