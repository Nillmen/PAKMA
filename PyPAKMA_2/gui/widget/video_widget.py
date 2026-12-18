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
from typing import Optional, Tuple

from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget, QGraphicsItem
from PyQt6.QtCore import Qt, QRectF, QUrl
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QImage
from PyQt6.QtMultimedia import (
    QMediaPlayer, QAudioOutput, QVideoSink, QVideoFrame, QMediaMetaData,
)

from gui.widget.widget import Widget
from util.i18n import tr
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    GAUGE_PREFIX_VIDEO, VIDEO_DEFAULT_WIDTH, VIDEO_DEFAULT_HEIGHT,
    ATTR_VIDEO_URL, ATTR_VIDEO_LOOP, ATTR_VIDEO_AUTOPLAY, ATTR_VIDEO_MUTE,
    ATTR_VIDEO_START_FRAME, ATTR_VIDEO_ORIGINAL_SIZE,
    VIDEO_FPS_FALLBACK, VIDEO_MAX_START_FRAME,
    ATTR_WIDTH, ATTR_HEIGHT,
    IMAGE_COLOR_DUMMY_BG,
    COLOR_MEDIA_PLACEHOLDER_BORDER, COLOR_MEDIA_PLACEHOLDER_TEXT,
)


class _LazyAudioPlaceholder:
    """Stub nhe thay QAudioOutput() cho den khi nap tep video that (BUG-02).

    QAudioOutput() ton 1-2.1s lan dau tren Windows/FFmpeg -> dung placeholder
    thuan Python (< 0.01 ms) giu trang thai muted va tuong thich 100% API cu.
    """
    __slots__ = ("_muted",)

    def __init__(self):
        self._muted = False

    def setMuted(self, muted: bool):
        self._muted = bool(muted)

    def isMuted(self) -> bool:
        return self._muted


class _LazyPlayerPlaceholder:
    """Stub nhe thay QMediaPlayer() cho den khi nap tep video that (BUG-02)."""
    __slots__ = ("_source", "_rate")

    def __init__(self):
        self._source = QUrl()
        self._rate = 1.0

    def isPlaying(self) -> bool:
        return False

    def play(self):
        pass

    def pause(self):
        pass

    def setSource(self, url: QUrl):
        self._source = QUrl(url) if isinstance(url, QUrl) else QUrl()

    def source(self) -> QUrl:
        return self._source

    def setLoops(self, _loops):
        pass

    def setPosition(self, _pos: int):
        pass

    def duration(self) -> int:
        return 0

    def position(self) -> int:
        return 0

    def setPlaybackRate(self, rate: float):
        self._rate = float(rate)

    def playbackRate(self) -> float:
        return self._rate

    def metaData(self):
        return None


class VideoWidget(Widget):
    """Khung phat video tren Canvas (QMediaPlayer + QVideoSink, tu ve khung hinh)."""

    PREFIX = GAUGE_PREFIX_VIDEO
    DEFAULT_WIDTH = VIDEO_DEFAULT_WIDTH
    DEFAULT_HEIGHT = VIDEO_DEFAULT_HEIGHT
    # P1-only (PAKMA 2002: ed_Video): chỉ đặt vị trí, giữ kích thước khung video.
    supports_point_binding = True
    point_geometry_kind = "single"
    point_names = ("P1",)

    def __init__(self, name: str = f"{GAUGE_PREFIX_VIDEO}1", parent=None,
                 width: float = VIDEO_DEFAULT_WIDTH, height: float = VIDEO_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.is_rotatable = True
        self.supports_shear = False
        self.fill_color = QColor(IMAGE_COLOR_DUMMY_BG)
        self.border_color = QColor(COLOR_MEDIA_PLACEHOLDER_BORDER)

        # Lazy-init media backend (BUG-02): QAudioOutput() ton 1-2.1s lan dau tren
        # Windows/FFmpeg -> dung placeholder nhe cho den khi nap tep video hop le,
        # giup dat khung VideoWidget trong ra workspace tuc thi (< 2 ms).
        self._media_ready = False
        self._audio = _LazyAudioPlaceholder()
        self._player = _LazyPlayerPlaceholder()
        self._sink = None

        self._frame_image: Optional[QImage] = None
        self._invalid = False
        self._autoplay = False
        self._loop = False
        self._mute = False
        self._resolved_path: Optional[str] = None
        # Original size chua ap dung duoc (kich thuoc goc chi biet sau khi giai
        # ma khung hinh dau tien) -> cho khung hinh roi ep mot lan duy nhat.
        self._original_size_pending = False
        # Trang thai dong bo voi vong doi mo phong (Run/Pause/Stop/Replay)
        self._sim_playing = False
        self._sim_playback_rate = 1.0
        self._last_seek_ms = None
        self._was_playing_before_remove = False

        # Seed mac dinh theo TUNG KHOA cho widget MOI: chi ghi khoa nao con thieu.
        # (Truoc day gate bang "thieu ATTR_VIDEO_SCALE" nen file .pap cu co loop/
        #  autoplay nhung thieu scale bi ghi de -> reset tuy chon nguoi dung.)
        if hasattr(self, "model") and self.model:
            data = getattr(self.model, "data", {})
            if ATTR_VIDEO_LOOP not in data:
                self.model.put(ATTR_VIDEO_LOOP, 0)
            if ATTR_VIDEO_AUTOPLAY not in data:
                self.model.put(ATTR_VIDEO_AUTOPLAY, 1)
            if ATTR_VIDEO_MUTE not in data:
                self.model.put(ATTR_VIDEO_MUTE, 0)

        self._load_from_model()
        self._init_handles()

    def _ensure_media_backend(self):
        """Khoi tao QAudioOutput + QMediaPlayer + QVideoSink khi thuc su can phat video."""
        if self._media_ready:
            return
        from util.task_progress import wait_cursor
        prev_muted = bool(self._audio.isMuted()) if self._audio is not None else False
        with wait_cursor():
            self._audio = QAudioOutput()
            self._audio.setMuted(prev_muted)
            self._player = QMediaPlayer()
            self._player.setAudioOutput(self._audio)
            self._sink = QVideoSink()
            self._sink.videoFrameChanged.connect(self._on_frame)
            self._player.setVideoSink(self._sink)
            self._player.mediaStatusChanged.connect(self._on_media_status)
            self._media_ready = True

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
            # DAT CO truoc khi go nguon: neu setSource(QUrl()) phat LoadedMedia/
            # NoMedia trong khi _autoplay con True thi _on_media_status se goi
            # _player.play() tren nguon rong -> player ket PlayingState "ao"
            # (is_playing()==True nhung khong con nguon).
            self._resolved_path = None
            self._invalid = True
            self._autoplay = False
            self._loop = False
            self._frame_image = None
            self._original_size_pending = False
            if hasattr(self, "_audio") and self._audio:
                self._audio.setMuted(True)
            if hasattr(self, "_player") and self._player is not None:
                self._player.pause()
                self._player.setSource(QUrl())
            self.update()
            return

        self._ensure_media_backend()
        self._invalid = False
        self._autoplay = bool(int(self.model.get(ATTR_VIDEO_AUTOPLAY, 1)))
        self._loop = bool(int(self.model.get(ATTR_VIDEO_LOOP, 0)))
        self._mute = bool(int(self.model.get(ATTR_VIDEO_MUTE, 0)))
        if hasattr(self, "_audio") and self._audio:
            self._audio.setMuted(self._mute)

        if path != self._resolved_path:
            # File MOI / doi file -> nap lai; play/loop ap dung khi LoadedMedia.
            if self._resolved_path is not None and self._player.isPlaying():
                self._player.pause()
            self._resolved_path = path
            self._frame_image = None
            self._original_size_pending = self._original_size_requested()
            self._player.setSource(QUrl.fromLocalFile(path))
        else:
            # Cung file, chi doi loop/autoplay/mute/start_frame -> ap dung NGAY, KHONG reload.
            # (Reload cung source khong bao gio phat lai LoadedMedia dung luc,
            #  khien play() khong chay va khung hinh bi mat -> dau X.)
            self._player.setLoops(
                QMediaPlayer.Loops.Infinite if self._loop else QMediaPlayer.Loops.Once)
            if self._sim_playing and self._autoplay:
                self._apply_playback_rate(self._sim_playback_rate)
                if hasattr(self, "_audio") and self._audio:
                    self._audio.setMuted(self._mute)
                self._player.play()
            else:
                # Trong che do Thiet ke (hoac khi mo phong dang dung): KHONG tu phat
                # video gay on; dat dung khung hinh Start frame lam poster (pause SAU setPosition).
                start = self.start_frame()
                self._player.setPosition(self.frame_to_ms(start))
                self._player.pause()
        self.update()

    def _on_media_status(self, status):
        if self._resolved_path is None:
            return  # khong con nguon -> bo qua tin hieu LoadedMedia/NoMedia cu
        name = getattr(status, "name", str(status))
        if name == "InvalidMedia":
            self._invalid = True
            self.update()
        elif name == "LoadedMedia":
            self._invalid = False
            self._player.setLoops(
                QMediaPlayer.Loops.Infinite if self._loop else QMediaPlayer.Loops.Once)
            # PAKMA (feigen.pas bVideoStartFrameUebernehmenClick + erstelleVideo):
            # video bat dau o StartFrame chu khong phai frame 0.
            start = self.start_frame()
            self._player.setPosition(self.frame_to_ms(start))
            if self._sim_playing and self._autoplay:
                self._apply_playback_rate(self._sim_playback_rate)
                if hasattr(self, "_audio") and self._audio:
                    self._audio.setMuted(self._mute)
                self._player.play()
            else:
                # Chi hien thi poster tai Start frame, cho nut Run (F9) moi phat.
                self._player.pause()
            self.update()

    # ------------------------------------------------------------------
    # Dieu khien phat & Quan ly vong doi tai nguyen
    # ------------------------------------------------------------------
    def is_playing(self) -> bool:
        """Kiểm tra video có đang thực sự phát hay không."""
        if not (hasattr(self, "_player") and self._player):
            return False
        return bool(self._player.isPlaying())

    def play(self):
        """Bắt đầu hoặc tiếp tục phát video."""
        self._last_seek_ms = None
        if hasattr(self, "_audio") and self._audio:
            self._audio.setMuted(self._mute)
        if hasattr(self, "_player") and self._player and self._resolved_path and not self._invalid:
            if not self._player.isPlaying():
                self._player.play()

    def pause(self):
        """Tạm dừng phát video."""
        if hasattr(self, "_player") and self._player:
            if self._player.isPlaying():
                self._player.pause()

    def _apply_playback_rate(self, rate: float):
        """Đặt tốc độ phát cho QMediaPlayer (an toàn với player stub trong test)."""
        if not (hasattr(self, "_player") and self._player):
            return
        setter = getattr(self._player, "setPlaybackRate", None)
        if callable(setter):
            try:
                setter(max(0.05, min(float(rate), 16.0)))
            except Exception:
                pass

    def stop(self):
        """Dừng hẳn phát video, ngắt âm thanh ngay lập tức và đưa về khung hình bắt đầu.

        Lưu ý: dùng pause() + setMuted(True) thay vì QMediaPlayer.stop() vì trên
        Qt 6.11 (FFmpeg backend), gọi QMediaPlayer.stop() lặp lại hoặc đồng bộ
        trong khi luồng giải mã đang chạy sẽ gây deadlock treo cứng giao diện.
        Phải gọi pause() SAU setPosition() vì setPosition() sau pause() trên Qt 6.11
        sẽ làm trạng thái quay lại PlayingState.
        """
        self._sim_playing = False
        self._sim_playback_rate = 1.0
        self._last_seek_ms = None
        if hasattr(self, "_audio") and self._audio:
            self._audio.setMuted(True)
        if hasattr(self, "_player") and self._player:
            self._apply_playback_rate(1.0)
            if self._resolved_path:
                self._player.setPosition(self.frame_to_ms(self.start_frame()))
            self._player.pause()

    # ------------------------------------------------------------------
    # Đồng bộ vòng đời mô phỏng (Run / Pause / Resume / Stop / Replay / Step)
    # ------------------------------------------------------------------
    def on_simulation_start(self, playback_rate: float = 1.0):
        """Bắt đầu mô phỏng (F9): phát từ Start frame theo đúng tốc độ Time speed-up."""
        self._sim_playing = True
        self._last_seek_ms = None
        try:
            rate = max(0.05, min(float(playback_rate), 16.0))
        except (TypeError, ValueError):
            rate = 1.0
        self._sim_playback_rate = rate
        if not (self._resolved_path and not self._invalid and self._player):
            return
        self._player.setLoops(
            QMediaPlayer.Loops.Infinite if self._loop else QMediaPlayer.Loops.Once)
        self._apply_playback_rate(rate)
        self._player.setPosition(self.frame_to_ms(self.start_frame()))
        if self._autoplay:
            if hasattr(self, "_audio") and self._audio:
                self._audio.setMuted(self._mute)
            self._player.play()
        else:
            self._player.pause()

    def on_simulation_pause(self):
        """Tạm dừng mô phỏng (Space): tạm dừng video tại khung hình hiện tại."""
        self.pause()

    def on_simulation_resume(self):
        """Tiếp tục mô phỏng sau khi tạm dừng."""
        self._sim_playing = True
        self._last_seek_ms = None
        if self._autoplay and self._resolved_path and not self._invalid:
            self._apply_playback_rate(self._sim_playback_rate)
            self.play()

    def on_simulation_stop(self):
        """Dừng / Reset / Kết thúc mô phỏng: ngắt tiếng, tua về Start frame và đứng yên."""
        self.stop()

    def seek_simulation_time(self, t: float, t0: float = 0.0):
        """Tua video khớp mốc thời gian mô phỏng t (dùng cho Replay F10 và Single Step F11)."""
        if not (self._autoplay and self._resolved_path and not self._invalid and self._player):
            return
        dt_s = max(0.0, float(t) - float(t0))
        target_ms = self.frame_to_ms(self.start_frame()) + int(round(dt_s * 1000.0))
        dur = self.duration_ms()
        if dur > 0:
            if self._loop:
                target_ms = target_ms % dur
            else:
                target_ms = min(target_ms, dur)
        target_ms = max(0, int(target_ms))
        last_ms = getattr(self, "_last_seek_ms", None)
        if last_ms is not None and abs(target_ms - last_ms) < 8 and not self._player.isPlaying():
            return
        self._last_seek_ms = target_ms
        self._player.setPosition(target_ms)
        self._player.pause()

    def mousePressEvent(self, event):
        """Ở Presentation Mode khi mô phỏng đang dừng: nhấp vào video để tự bật/tạm dừng."""
        if (not self.is_design_mode and not self._sim_playing
                and event.button() == Qt.MouseButton.LeftButton
                and self._resolved_path and not self._invalid):
            if self.is_playing():
                self.pause()
            else:
                self.play()
            event.accept()
            return
        super().mousePressEvent(event)

    def cleanup(self):
        """Giải phóng hoàn toàn tài nguyên media player, audio và sink khi huỷ đối tượng."""
        if hasattr(self, "_audio") and self._audio:
            try:
                self._audio.setMuted(True)
            except Exception:
                pass
        if hasattr(self, "_player") and self._player is not None:
            try:
                if self._player.isPlaying():
                    self._player.pause()
                if self._resolved_path is not None:
                    self._player.setSource(QUrl())
            except Exception:
                pass
        if hasattr(self, "_sink") and self._sink is not None:
            try:
                self._sink.videoFrameChanged.disconnect(self._on_frame)
            except Exception:
                pass
        self._resolved_path = None
        self._frame_image = None
        self._last_seek_ms = None

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemSceneChange:
            if value is None:
                # Đối tượng bị gỡ khỏi scene (xoá khỏi canvas) -> dừng phát và ngắt âm thanh lập tức
                self._was_playing_before_remove = self.is_playing()
                self.stop()
            elif self._resolved_path:
                # Khôi phục vào scene (ví dụ Undo): chỉ tiếp tục phát nếu trước đó đang chạy;
                # còn ở chế độ Thiết kế thì chỉ khôi phục trạng thái âm thanh cấu hình.
                if self._was_playing_before_remove:
                    self._was_playing_before_remove = False
                    self.play()
                elif hasattr(self, "_audio") and self._audio:
                    self._audio.setMuted(self._mute)
        return super().itemChange(change, value)

    # ------------------------------------------------------------------
    # Do luong video (fps / so khung hinh / khung hinh dang dung /
    # kich thuoc goc) - 0.7.25 (C7): nguon du lieu cho tab Video.
    # ------------------------------------------------------------------
    def _meta_value(self, key):
        """Doc mot khoa metadata cua nguon video, loi/khong co -> None."""
        if self._player is None:
            return None
        try:
            md = self._player.metaData()
            return md.value(key) if md is not None else None
        except Exception:
            return None

    def start_frame(self) -> int:
        """So khung hinh bat dau (0 = mac dinh, khong ghi vao model)."""
        if not (hasattr(self, "model") and self.model):
            return 0
        try:
            sf = int(self.model.get(ATTR_VIDEO_START_FRAME, 0))
        except (TypeError, ValueError):
            return 0
        return max(0, min(sf, VIDEO_MAX_START_FRAME))

    def video_fps(self) -> float:
        """Frames pro Sec. (PAKMA lFPS): metadata, thieu -> gia dinh 25."""
        if not self._resolved_path:
            return 0.0
        try:
            fps = float(self._meta_value(QMediaMetaData.Key.VideoFrameRate))
        except (TypeError, ValueError):
            fps = 0.0
        return fps if fps > 0.0 else VIDEO_FPS_FALLBACK

    def duration_ms(self) -> int:
        """Do dai dong video (ms); duration() chua le -> doc metadata Duration."""
        if not self._resolved_path or self._player is None:
            return 0
        try:
            dur = int(self._player.duration())
        except (TypeError, ValueError):
            dur = 0
        if dur <= 0:
            try:
                dur = int(self._meta_value(QMediaMetaData.Key.Duration))
            except (TypeError, ValueError):
                dur = 0
        return max(dur, 0)

    def total_frames(self) -> int:
        """x Frames (PAKMA lFrames): tong so khung hinh cua ca dong video."""
        fps = self.video_fps()
        if fps <= 0.0:
            return 0
        return int(round(self.duration_ms() / 1000.0 * fps))

    def current_frame(self) -> int:
        """Frame x (PAKMA lFrame / VideoCounter): khung hinh dang hien thi."""
        fps = self.video_fps()
        if fps <= 0.0 or self._player is None:
            return 0
        try:
            pos = int(self._player.position())
        except (TypeError, ValueError):
            pos = 0
        return max(0, int(round(pos / 1000.0 * fps)))

    def frame_to_ms(self, frame: int) -> int:
        """Quy khung hinh -> vi tri ms, chan trong [0, duration]."""
        fps = self.video_fps()
        if fps <= 0.0:
            return 0
        ms = int(round(frame * 1000.0 / fps))
        dur = self.duration_ms()
        if dur > 0:
            ms = min(ms, dur)
        return max(ms, 0)

    def native_size(self) -> Tuple[int, int]:
        """Kich thuoc goc cua dong video (0,0 = chua giai ma duoc khung nao).

        Thu khung hinh da giai ma truoc (chac chan dung bieu hinh), khong co
        thi metadata Resolution - PAKMA lay cVideo.Width/Height sau ErstelleVideo.
        """
        img = self._frame_image
        if img is not None and not img.isNull() and img.width() > 0 and img.height() > 0:
            return int(img.width()), int(img.height())
        size = self._meta_value(QMediaMetaData.Key.Resolution)
        try:
            w, h = int(size.width()), int(size.height())
        except (AttributeError, TypeError, ValueError):
            return 0, 0
        return (w, h) if w > 0 and h > 0 else (0, 0)

    def _original_size_requested(self) -> bool:
        """Co nguyen vong ep kich thuoc goc trong model khong (mac dinh: khong)."""
        if not (hasattr(self, "model") and self.model):
            return False
        try:
            return int(self.model.get(ATTR_VIDEO_ORIGINAL_SIZE, 0) or 0) == 1
        except (TypeError, ValueError):
            return False

    def _apply_original_size(self):
        """PAKMA cVideoOriginalgroesseClick: khi bat Original size, khung bao
        cua item duoc ep bang kich thuoc goc cua dong video (Width/Height o tab
        Geometry bi ghi de). Tat thi giu nguyen kich thuoc nguoi dung dat.

        Chi goi mot lan luc thiet ke (update_from_model / khung hinh dau tien),
        KHONG goi moi frame: neu video dang chay va do lon bi dieu khien bang
        bieu thuc thi ep lai lien tuc se ghi de hoat hoa.
        """
        if not self._original_size_requested():
            return
        w, h = self.native_size()
        if w <= 0 or h <= 0:
            return
        cur_w = float(self.model.get(ATTR_WIDTH, self._rect.width()))
        cur_h = float(self.model.get(ATTR_HEIGHT, self._rect.height()))
        if abs(cur_w - w) < 0.5 and abs(cur_h - h) < 0.5:
            return
        self.model.put(ATTR_WIDTH, w)
        self.model.put(ATTR_HEIGHT, h)
        try:
            self.setRect(QRectF(-w / 2.0, -h / 2.0, w, h), update_pivot=False)
            self._layout_handles()
        except (TypeError, ValueError):
            pass
        # setRect() chi ghi width/height, KHONG dung x/y; ma model luu x/y = goc
        # tren-trai (Widget.model_xy_from_pos). Neu khong dong bo lai, tam suy ra
        # tu model (x + w/2) lech khoi pos() -> mo/dong Properties hoac luu/nap
        # .pap lam video "nhay" vi tri.
        self.sync_model_position_from_geometry()
        self.update()

    def _on_frame(self, frame: QVideoFrame):
        """Chuyen khung hinh giai ma thanh QImage (ban sao) va ve lai."""
        if self._resolved_path is None:
            return  # da go nguon -> khong nhan khung cu
        if self.scene() is None:
            return
        try:
            if not frame.isValid():
                return
            # PyQt6 6.11: QVideoFrame.toImage() tu map + doi mau sang QImage.
            img = frame.toImage()
            if img is not None and not img.isNull():
                self._frame_image = img
                if self._original_size_pending:
                    # Da co duoc kich thuoc goc -> ep MOT lan roi tom lai.
                    self._original_size_pending = False
                    self._apply_original_size()
                self.update()
        except Exception:
            pass

    def update_from_model(self):
        """Dong bo hinh hoc (super) + nguon video sau khi nap file / luu dialog."""
        super().update_from_model()
        self._load_from_model()
        # Sau khi Geometry luu xong moi ep kich thuoc goc -> Original size co
        # quyet dinh cuoi cung, khong bi Width/Height o tab Geometry ghi de.
        self._apply_original_size()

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
            painter.setPen(QPen(QColor(COLOR_MEDIA_PLACEHOLDER_BORDER), 1.0, Qt.PenStyle.DashLine))
            painter.drawRect(r)
            font = painter.font()
            font.setPointSizeF(max(6.0, min(r.width(), r.height()) * 0.08))
            painter.setFont(font)
            painter.setPen(QPen(QColor(COLOR_MEDIA_PLACEHOLDER_TEXT)))
            painter.drawText(r, Qt.AlignmentFlag.AlignCenter,
                             tr("ui.video_placeholder", "No video to display"))

        # Vẽ viền khung nếu người dùng cấu hình ở tab Display
        if hasattr(self, "model") and self.model:
            from gui.util.color_codec import get_color
            from util.constants import ATTR_BORDER_COLOR, ATTR_DASHES
            from util.dash_utils import parse_dash_pattern
            from util.shape_style import border_width
            bw = border_width(self.model, 0.0)
            if bw > 0:
                bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                      or get_color(self.model, "bordercolor", None)
                      or QColor(COLOR_MEDIA_PLACEHOLDER_BORDER))
                pen = QPen(bc, bw)
                ds = self.model.get_string(ATTR_DASHES, "") or ""
                if ds:
                    dp = parse_dash_pattern(ds)
                    if dp:
                        pen.setDashPattern(dp)
                painter.setPen(pen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawRect(r)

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
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
        from gui.dlg.video_dialog_sheet import VideoDialogSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd, supports_fill_color=False, supports_color_formula=False))
        pd.add_sheet(CoordinateSystemSheet(pd))
        pd.add_sheet(VideoDialogSheet(pd), PropertyDialog.FRONT)
        return pd
