"""
VideoDialogSheet - tab Properties cho VideoWidget (chon file video, loop/autoplay/mute).

Anh xa y tuong tab "Video" cua PAKMA goc (feigen.dfm tsVideo + feigen.pas):
  * File name + nut "Assign"      -> ed_path + btn_load/btn_remove
  * "x Frames pro Sec." / "x Frames; ys" / "Frame x; ys" (lFPS/lFrames/lFrame)
                                     -> lbl_info (doc tu QMediaPlayer metadata)
  * "&Start frame:" + "&Take over" (eVideoStartFrame / bVideoStartFrameUebernehmen)
                                     -> sp_start + btn_take_over
  * "&Original size" (cVideoOriginalgroesse) -> cb_original
  * "&Width:" / "&Height:" (eVideoBreite/eVideoHoehe) -> DA CO o tab Geometry
    (OrtSheet, con nhap duoc bieu thuc), nen tab nay KHONG lap lai hai o nua;
    chi ghi kich thuoc goc len width/height khi Original size duoc bat.
Mo rong PyPAKMA, khong ton tai trong JPAKMA.
"""
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QCheckBox, QLineEdit,
    QSpinBox,
)

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.util import file_dialog
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_VIDEO_URL, ATTR_VIDEO_LOOP, ATTR_VIDEO_AUTOPLAY, ATTR_VIDEO_MUTE,
    ATTR_VIDEO_START_FRAME, ATTR_VIDEO_ORIGINAL_SIZE, VIDEO_MAX_START_FRAME,
    ATTR_WIDTH, ATTR_HEIGHT, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
)
from util.i18n import tr

VIDEO_FILE_FILTER = "Video Files (*.mp4 *.avi *.mov *.mkv *.wmv *.webm);;All Files (*)"


class VideoDialogSheet(PropertyDialogSheet):
    """Tab cau hinh Video: chon file, lap (loop), tu chay (autoplay), tat tieng (mute)."""

    def __init__(self, owner=None, title: str = "Video", parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        row = QHBoxLayout()
        self.ed_path = QLineEdit(self)
        self.ed_path.setReadOnly(True)
        row.addWidget(self.ed_path, 1)
        self.btn_load = QPushButton(tr("dialog.load_video", "Load video..."), self)
        self.btn_load.clicked.connect(self._on_load)
        row.addWidget(self.btn_load)
        self.btn_remove = QPushButton(tr("dialog.remove_video", "Remove"), self)
        self.btn_remove.clicked.connect(self._on_remove)
        row.addWidget(self.btn_remove)
        layout.addLayout(row)

        self.cb_autoplay = QCheckBox(tr("dialog.video_autoplay", "Play with animation"), self)
        self.cb_autoplay.setToolTip(tr(
            "dialog.video_autoplay_tip",
            "Starts, pauses, and resets the video automatically with simulation Run / Pause / Stop.",
        ))
        layout.addWidget(self.cb_autoplay)
        self.cb_loop = QCheckBox(tr("dialog.video_loop", "Loop"), self)
        layout.addWidget(self.cb_loop)
        # Cong tac tat tieng nguon (tranh tu phat ra tieng khi autoplay).
        self.cb_mute = QCheckBox(tr("dialog.video_mute", "Mute"), self)
        layout.addWidget(self.cb_mute)

        # --- Start frame + Take over (PAKMA eVideoStartFrame / bVideoStartFrame-
        # Uebernehmen): mo dau phat tu khung hinh nay thay vi frame 0; "Take over"
        # chep khung hinh dang hien thi tren Canvas vao o nay. ---
        sf_row = QHBoxLayout()
        sf_row.setSpacing(6)
        sf_row.addWidget(QLabel(tr("dialog.video_start_frame", "Start frame:"), self))
        self.sp_start = QSpinBox(self)
        self.sp_start.setRange(0, VIDEO_MAX_START_FRAME)
        # PAKMA: eVideoStartFrame Enabled=False cho den khi co file -> gate o _update_gating.
        self.sp_start.setEnabled(False)
        sf_row.addWidget(self.sp_start)
        self.btn_take_over = QPushButton(tr("dialog.video_take_over", "Take over"), self)
        self.btn_take_over.setEnabled(False)
        self.btn_take_over.clicked.connect(self._on_take_over)
        sf_row.addWidget(self.btn_take_over)
        self.btn_preview = QPushButton(tr("dialog.video_preview_play", "Preview"), self)
        self.btn_preview.setEnabled(False)
        self.btn_preview.clicked.connect(self._on_toggle_preview)
        sf_row.addWidget(self.btn_preview)
        sf_row.addStretch(1)
        layout.addLayout(sf_row)

        # --- Original size (PAKMA cVideoOriginalgroesse): ep khung bao cua item
        # bang do phan giai goc cua dong video khi bam OK. ---
        self.cb_original = QCheckBox(tr("dialog.video_original_size", "Original size"), self)
        self.cb_original.setToolTip(tr(
            "dialog.video_original_size_tip",
            "Sets the object's Width/Height (Geometry tab) to the video's "
            "native resolution when saved."))
        layout.addWidget(self.cb_original)

        # Bo dem khung hinh (PAKMA lFPS + lFrames + lFrame): cap nhat luc mo tab.
        self.lbl_info = QLabel("", self)
        self.lbl_info.setObjectName("lblVideoInfo")
        self.lbl_info.setWordWrap(True)
        layout.addWidget(self.lbl_info)

        # Hut toan bo khoang trong xuong duoi de noi dung dong lai tren dau (gon).
        layout.addStretch(1)

        self._selected_path: str = ""
        self._orig_url: str = ""
        # Nut Remove phai xoa that: truoc 0.7.25 save() lay `selected or orig_url`
        # nen xoa xong bam OK van giu file cu -> co ghi nhan nguyen vong.
        self._removed: bool = False
        self._previewing: bool = False
        self._preview_timer = QTimer(self)
        self._preview_timer.setInterval(200)
        self._preview_timer.timeout.connect(self._refresh_info)

    # ------------------------------------------------------------------
    # Tiep can VideoWidget chu so (duck-type: FakeOwner trong test khong co cac
    # ham do -> thi hanh nhu "chua co video", sheet van chay thuong).
    # ------------------------------------------------------------------
    def _video_widget(self):
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        return widget if hasattr(widget, "video_fps") else None

    def _current_path(self) -> str:
        """Duong dan se luu vao model sau khi bam OK (rong = xoa video)."""
        if self._removed:
            return ""
        return self._selected_path or self._orig_url

    def _has_video(self) -> bool:
        return bool(self._current_path())

    def _update_gating(self):
        """Chi mo o Start frame + Take over + Preview khi da co duong dan video (nhu PAKMA)."""
        ok = self._has_video()
        self.sp_start.setEnabled(ok)
        self.btn_take_over.setEnabled(ok)
        widget = self._video_widget()
        can_preview = bool(
            ok and widget is not None
            and hasattr(widget, "play") and hasattr(widget, "pause")
            and getattr(widget, "_resolved_path", None)
        )
        self.btn_preview.setEnabled(can_preview)
        if not can_preview and self._previewing:
            self._stop_preview()
        # Remove chi co nghia khi dang co video (chua co -> lam mo nut).
        self.btn_remove.setEnabled(ok)

    def _stop_preview(self):
        """Dừng chế độ xem trước khi rời tab hoặc đóng hộp thoại."""
        self._preview_timer.stop()
        if self._previewing:
            self._previewing = False
            widget = self._video_widget()
            if widget is not None and hasattr(widget, "pause"):
                widget.pause()
        self.btn_preview.setText(tr("dialog.video_preview_play", "Preview"))

    def _on_toggle_preview(self):
        """Bật/tạm dừng xem trước video ngay trong tab Properties để chọn Start frame."""
        widget = self._video_widget()
        if widget is None or not hasattr(widget, "play"):
            return
        if self._previewing or (hasattr(widget, "is_playing") and widget.is_playing()):
            self._stop_preview()
            self._refresh_info()
        else:
            self._previewing = True
            widget.play()
            self._preview_timer.start()
            self.btn_preview.setText(tr("dialog.video_preview_pause", "Pause"))
            self._refresh_info()

    def _refresh_info(self):
        """Hang chu "x fps - x frames - frame x" tu QMediaPlayer metadata.

        Khong co VideoWidget that (FakeOwner trong test) hoac chua chon file ->
        de trong, khong bao loi.
        """
        widget = self._video_widget()
        if widget is None or not self._has_video():
            self.lbl_info.setText("")
            return
        fps = widget.video_fps()
        total = widget.total_frames()
        cur = widget.current_frame()
        if fps <= 0.0 and total <= 0:
            self.lbl_info.setText("")
            return
        parts = [tr("dialog.video_fps_unit", "{fps} frames/sec", fps=f"{fps:g}")]
        if total > 0:
            parts.append(tr("dialog.video_total_frames", "{count} frames", count=total))
        parts.append(tr("dialog.video_current_frame", "frame {index}", index=cur))
        if self.cb_original.isChecked():
            w, h = widget.native_size()
            if w > 0 and h > 0:
                parts.append(tr("dialog.video_native_size", "original {w} x {h} px",
                                w=w, h=h))
        self.lbl_info.setText(" · ".join(parts))

    def sheet_enter(self):
        """Chuyen sang tab Video -> doc lai bo dem khung hinh (PAKMA tsVideoShow)."""
        self._refresh_info()
        return True

    def sheet_leave(self):
        """Roi tab Video -> dung xem truoc de video khong chay ngam."""
        self._stop_preview()
        return True

    def hideEvent(self, event):
        self._stop_preview()
        super().hideEvent(event)

    def _on_take_over(self):
        """PAKMA bVideoStartFrameUebernehmenClick: StartFrame := Round(VideoCounter)."""
        widget = self._video_widget()
        if widget is None:
            return
        self.sp_start.setValue(int(widget.current_frame()))
        self._refresh_info()

    def _on_load(self):
        path, _ = file_dialog.get_open_file_name(
            self, tr("dialog.choose_video", "Choose video file"), VIDEO_FILE_FILTER,
            hint=self._current_path())
        if path:
            self._selected_path = path
            self._removed = False
            self.ed_path.setText(path)
            self._update_gating()
            self._refresh_info()

    def _on_remove(self):
        self._selected_path = ""
        self._removed = True
        self.ed_path.setText("")
        self._update_gating()
        self._refresh_info()

    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        self._orig_url = model.get_string(ATTR_VIDEO_URL, "")
        self._selected_path = ""
        self._removed = False
        self.ed_path.setText(self._orig_url)
        self.cb_autoplay.setChecked(bool(int(model.get(ATTR_VIDEO_AUTOPLAY, 1))))
        self.cb_loop.setChecked(bool(int(model.get(ATTR_VIDEO_LOOP, 0))))
        self.cb_mute.setChecked(bool(int(model.get(ATTR_VIDEO_MUTE, 0))))
        try:
            start = int(model.get(ATTR_VIDEO_START_FRAME, 0) or 0)
        except (TypeError, ValueError):
            start = 0
        self.sp_start.setValue(max(0, min(start, VIDEO_MAX_START_FRAME)))
        self.cb_original.setChecked(int(model.get(ATTR_VIDEO_ORIGINAL_SIZE, 0) or 0) == 1)
        self._update_gating()
        self._refresh_info()

    def save_properties(self, model: WidgetModel):
        self._stop_preview()
        path = self._current_path()
        if path:
            model.put(ATTR_VIDEO_URL, path)
        else:
            model.remove(ATTR_VIDEO_URL)
        model.put(ATTR_VIDEO_AUTOPLAY, 1 if self.cb_autoplay.isChecked() else 0)
        model.put(ATTR_VIDEO_LOOP, 1 if self.cb_loop.isChecked() else 0)
        model.put(ATTR_VIDEO_MUTE, 1 if self.cb_mute.isChecked() else 0)
        # Hai khoa moi chi ghi khi khac mac dinh -> .pap cu khong bi them thuoc
        # tinh thua va hinh gui cua file cu giu nguyen.
        start = int(self.sp_start.value())
        if start > 0:
            model.put(ATTR_VIDEO_START_FRAME, start)
        else:
            model.remove(ATTR_VIDEO_START_FRAME)
        if self.cb_original.isChecked():
            model.put(ATTR_VIDEO_ORIGINAL_SIZE, 1)
            # Ep kich thuoc goc lien khi biet (VideoWidget con lap lai luc
            # update_from_model, sau tab Geometry - xem _apply_original_size).
            widget = self._video_widget()
            if widget is not None:
                w, h = widget.native_size()
                if w > 0 and h > 0:
                    model.put(ATTR_WIDTH, w)
                    model.put(ATTR_HEIGHT, h)
                    # Cong thuc do lon o Geometry (neu co) khong con dung nua.
                    model.remove(ATTR_TERM_WIDTH)
                    model.remove(ATTR_TERM_HEIGHT)
        else:
            model.remove(ATTR_VIDEO_ORIGINAL_SIZE)
