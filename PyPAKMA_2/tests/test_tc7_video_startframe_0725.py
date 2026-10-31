# -*- coding: utf-8 -*-
"""TC7-128..TC7-135: tab Video co Start frame + Original size nhu PAKMA 2002 (0.7.25).

PAKMA 2002 (feigen.dfm tsVideo + feigen.pas 5094-5304, elemente.pas Tvideo):
  * `Label30 '&Start frame:'` + `eVideoStartFrame: TSpinEdit (MaxValue=99999,
    Enabled=False)` + `bVideoStartFrameUebernehmen '&Take over'`
    (handler: `StartFrame := Round(VideoCounter)` roi ap dung ngay).
  * `cVideoOriginalgroesse '&Original size'`: handler tat/bat Width/Height va
    `ErstelleVideo` roi doc lai `cVideo.Width/Height` -> khung bao = do goc.
  * `lFPS 'x Frames pro Sec.'`, `lFrames 'x Frames; ys'`, `lFrame 'Frame x; ys'`
    -> dong chuoc thong tin khi mo tab (tsVideoShow).
  * `eVideoBreite/eVideoHoehe` (Width/Height nhap tay) -> PyPAKMA DA CO san o
    tab Geometry (OrtSheet, nhap duoc ca bieu thuc), tab Video KHONG lap lai.
JPAKMA khong co component Video (bang so sanh A2.7, dong 35).

  TC7-128  O Start frame + nut Take over chi bat khi da co duong dan video.
  TC7-129  startframe/originalsize chi ghi khi khac mac dinh -> .pap cu khong
           them khoa thua; round-trip gia tri qua load/save.
  TC7-130  Original size ghi do phan giai goc vao width/height va xoa term.
  TC7-131  Take over chep khung dang hien thi; duong che + cap nhat khi sang tab.
  TC7-132  VideoWidget chua nap video: moi do luong = 0/(0,0), start_frame mac
           dinh 0 va bi chan trong [0, 99999].
  TC7-133  _apply_original_size: chi ep kich thuoc khi co cờ va co do goc;
           ep DUNG MOT lan ngay khung hinh dau tien sau khi nap file.
  TC7-134  LoadedMedia dat vi tri phat theo Start frame (frame -> ms).
  TC7-135  8 khoa i18n moi co du o vi/en/de.
"""
import pytest
from PyQt6.QtGui import QImage

from gui.dlg.property_dialog import PropertyDialog
from gui.dlg.video_dialog_sheet import VideoDialogSheet
from gui.widget.video_widget import VideoWidget
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_VIDEO_URL, ATTR_VIDEO_START_FRAME, ATTR_VIDEO_ORIGINAL_SIZE,
    ATTR_WIDTH, ATTR_HEIGHT, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
    VIDEO_MAX_START_FRAME, VIDEO_DEFAULT_WIDTH, VIDEO_DEFAULT_HEIGHT,
)

from conftest import put_on_scene


class StubVideoWidget:
    """VideoWidget gia: chi cung cap cac ham do luong ma tab Video doc."""

    def __init__(self, fps=25.0, total=100, cur=7, size=(320, 180)):
        self._fps, self._total, self._cur, self._size = fps, total, cur, size

    def video_fps(self):
        return self._fps

    def total_frames(self):
        return self._total

    def current_frame(self):
        return self._cur

    def native_size(self):
        return self._size


class StubPlayer:
    """QMediaPlayer gia de do duoc lenh dat vi tri phat (headless, khong co media)."""

    def __init__(self, duration=0, position=0):
        self.calls = []
        self._duration, self._position = duration, position

    def setLoops(self, value):
        self.calls.append(("loops", value))

    def setPosition(self, ms):
        self.calls.append(("pos", ms))
        self._position = ms

    def play(self):
        self.calls.append(("play",))

    def pause(self):
        self.calls.append(("pause",))

    def isPlaying(self):
        return False

    def duration(self):
        return self._duration

    def position(self):
        return self._position

    def metaData(self):
        return None


class _Status:
    """Gia sự kien QMediaPlayer.MediaStatus (chi ten duoc doc)."""

    def __init__(self, name):
        self.name = name


def make_sheet(qtbot, widget=None, model=None):
    """Sheet co owner that (PropertyDialog) de _video_widget() lay duoc widget chu."""
    if widget is None:
        widget = StubVideoWidget()
    if model is None:
        model = WidgetModel("video1")
    dlg = PropertyDialog(model, widget=widget)
    qtbot.addWidget(dlg)
    sheet = VideoDialogSheet(dlg)
    qtbot.addWidget(sheet)
    return sheet, model


# ----------------------------------------------------------------------------
# TC7-128 — Start frame + Take over chi bat khi co file video
# ----------------------------------------------------------------------------
def test_tc7_128_start_frame_controls_gated_by_video(qtbot):
    sheet, model = make_sheet(qtbot)
    # Moi mo tab cho doi tuong chua gan video (nhu PAKMA: Enabled=False).
    sheet.load_properties(model)
    assert sheet.sp_start.isEnabled() is False
    assert sheet.btn_take_over.isEnabled() is False
    assert sheet.lbl_info.text() == ""

    model.put(ATTR_VIDEO_URL, "clip.mp4")
    sheet.load_properties(model)
    assert sheet.sp_start.isEnabled() is True
    assert sheet.btn_take_over.isEnabled() is True

    # Nut Remove tat lai ngay (pending, chua luu vao model).
    sheet._on_remove()
    assert sheet.sp_start.isEnabled() is False
    assert sheet.btn_take_over.isEnabled() is False


def test_tc7_128b_remove_thao_that_xoa_duong_dan(qtbot):
    """Hoi quy 0.7.25: bam Remove roi OK thi khong con giu file cu."""
    sheet, model = make_sheet(qtbot)
    model.put(ATTR_VIDEO_URL, "clip.mp4")
    sheet.load_properties(model)
    sheet._on_remove()
    sheet.save_properties(model)
    assert ATTR_VIDEO_URL not in model.data

    # Chon file moi sau khi Remove -> van luu file moi (khong bi co nhan rong).
    model.put(ATTR_VIDEO_URL, "clip.mp4")
    sheet.load_properties(model)
    sheet._on_remove()
    sheet._selected_path = "moi.mp4"
    sheet._removed = False
    sheet.save_properties(model)
    assert model.get(ATTR_VIDEO_URL) == "moi.mp4"


# ----------------------------------------------------------------------------
# TC7-129 — mac dinh khong ghi khoa -> file .pap cu khong bi lan thuoc tinh
# ----------------------------------------------------------------------------
def test_tc7_129_default_keys_not_written(qtbot):
    sheet, model = make_sheet(qtbot)
    model.put(ATTR_VIDEO_URL, "clip.mp4")
    sheet.load_properties(model)
    assert sheet.sp_start.value() == 0
    assert sheet.cb_original.isChecked() is False

    sheet.save_properties(model)
    assert ATTR_VIDEO_START_FRAME not in model.data
    assert ATTR_VIDEO_ORIGINAL_SIZE not in model.data

    # Bat len -> ghi so nguyen; mo lai doc dung; tro ve 0 -> xoa khoa.
    sheet.sp_start.setValue(42)
    sheet.cb_original.setChecked(True)
    sheet.save_properties(model)
    assert model.get(ATTR_VIDEO_START_FRAME) == 42
    assert model.get(ATTR_VIDEO_ORIGINAL_SIZE) == 1

    other = VideoDialogSheet(PropertyDialog(model, widget=StubVideoWidget()))
    qtbot.addWidget(other)
    other.load_properties(model)
    assert other.sp_start.value() == 42
    assert other.cb_original.isChecked() is True

    other.sp_start.setValue(0)
    other.cb_original.setChecked(False)
    other.save_properties(model)
    assert ATTR_VIDEO_START_FRAME not in model.data
    assert ATTR_VIDEO_ORIGINAL_SIZE not in model.data


# ----------------------------------------------------------------------------
# TC7-130 — Original size ep kich thuoc goc (PAKMA cVideoOriginalgroesseClick)
# ----------------------------------------------------------------------------
def test_tc7_130_original_size_writes_native_geometry(qtbot):
    sheet, model = make_sheet(qtbot)
    model.put(ATTR_VIDEO_URL, "clip.mp4")
    model.put(ATTR_WIDTH, VIDEO_DEFAULT_WIDTH)
    model.put(ATTR_HEIGHT, VIDEO_DEFAULT_HEIGHT)
    # Bieu thuc do lon o Geometry khong con dung nua khi ep do goc.
    model.put(ATTR_TERM_WIDTH, "video1.width * 2")
    model.put(ATTR_TERM_HEIGHT, "video1.height * 2")
    sheet.load_properties(model)

    sheet.cb_original.setChecked(True)
    sheet.save_properties(model)
    assert model.get(ATTR_WIDTH) == 320
    assert model.get(ATTR_HEIGHT) == 180
    assert ATTR_TERM_WIDTH not in model.data
    assert ATTR_TERM_HEIGHT not in model.data

    # Tat -> khong dong kich thuoc (gia tri nguoi dung dat o Geometry duoc giu).
    model.put(ATTR_WIDTH, 100)
    model.put(ATTR_HEIGHT, 80)
    sheet.cb_original.setChecked(False)
    sheet.save_properties(model)
    assert model.get(ATTR_WIDTH) == 100
    assert model.get(ATTR_HEIGHT) == 80


def test_tc7_130b_no_widget_metrics_leaves_geometry_untouched(qtbot):
    """Owner gia (khong co ham do luong) -> van luu co, khong doi hinh hoc."""
    model = WidgetModel("video1")
    model.put(ATTR_VIDEO_URL, "clip.mp4")
    model.put(ATTR_WIDTH, 150)
    dlg = PropertyDialog(model, widget=object())
    qtbot.addWidget(dlg)
    sheet = VideoDialogSheet(dlg)
    qtbot.addWidget(sheet)
    sheet.load_properties(model)
    sheet.cb_original.setChecked(True)
    sheet.save_properties(model)
    assert model.get(ATTR_VIDEO_ORIGINAL_SIZE) == 1
    assert model.get(ATTR_WIDTH) == 150
    assert sheet.lbl_info.text() == ""


# ----------------------------------------------------------------------------
# TC7-131 — Take over + bo dem khung hinh
# ----------------------------------------------------------------------------
def test_tc7_131_take_over_and_counter_line(qtbot):
    widget = StubVideoWidget(fps=25.0, total=100, cur=7)
    sheet, model = make_sheet(qtbot, widget=widget)
    model.put(ATTR_VIDEO_URL, "clip.mp4")
    sheet.load_properties(model)

    assert "25" in sheet.lbl_info.text()
    assert "100" in sheet.lbl_info.text()
    assert "frame 7" in sheet.lbl_info.text()

    sheet.btn_take_over.click()
    assert sheet.sp_start.value() == 7

    # Video chay tiep tren Canvas -> mo lai tab thi bo dem doc lai (tsVideoShow).
    widget._cur = 33
    assert sheet.sheet_enter() is True
    assert "frame 33" in sheet.lbl_info.text()
    sheet.btn_take_over.click()
    assert sheet.sp_start.value() == 33

    # Bat Original size -> dong chuoc noi them do phan giai goc.
    sheet.cb_original.setChecked(True)
    sheet._refresh_info()
    assert "320" in sheet.lbl_info.text() and "180" in sheet.lbl_info.text()


# ----------------------------------------------------------------------------
# TC7-132 — VideoWidget chua co media: do luong an toan, start_frame duoc chan
# ----------------------------------------------------------------------------
def test_tc7_132_widget_metrics_without_media(qtbot):
    widget = VideoWidget(name="video1")
    put_on_scene(widget)
    assert widget.video_fps() == 0.0
    assert widget.duration_ms() == 0
    assert widget.total_frames() == 0
    assert widget.current_frame() == 0
    assert widget.native_size() == (0, 0)
    assert widget.frame_to_ms(10) == 0
    assert widget.start_frame() == 0

    widget.model.put(ATTR_VIDEO_START_FRAME, VIDEO_MAX_START_FRAME + 500)
    assert widget.start_frame() == VIDEO_MAX_START_FRAME
    widget.model.put(ATTR_VIDEO_START_FRAME, "khong phai so")
    assert widget.start_frame() == 0
    widget.model.put(ATTR_VIDEO_START_FRAME, -3)
    assert widget.start_frame() == 0


def test_tc7_132b_frame_math_with_unnamed_media(qtbot):
    """Nap ten file gia -> biet fps (phong 25) va quy duoc frame -> ms."""
    widget = VideoWidget(name="video2")
    put_on_scene(widget)
    widget._resolved_path = "clip.mp4"
    assert widget.video_fps() > 0.0
    fps = widget.video_fps()
    assert widget.frame_to_ms(0) == 0
    assert widget.frame_to_ms(int(fps)) == 1000


# ----------------------------------------------------------------------------
# TC7-133 — _apply_original_size tren widget that
# ----------------------------------------------------------------------------
class StubFrame:
    """Gia QVideoFrame: chi can isValid() + toImage() nhu _on_frame dung."""

    def __init__(self, image):
        self._image = image

    def isValid(self):
        return self._image is not None and not self._image.isNull()

    def toImage(self):
        return self._image


def test_tc7_133_apply_original_size_on_real_widget(qtbot):
    widget = VideoWidget(name="video3")
    put_on_scene(widget)
    # Do goc cua dong video (headless khong giai ma duoc file that).
    widget.native_size = lambda: (160, 90)

    # Chua bat co -> kich thuoc thiet ke giu nguyen.
    widget.update_from_model()
    assert widget.model.get(ATTR_WIDTH) == VIDEO_DEFAULT_WIDTH
    assert widget.model.get(ATTR_HEIGHT) == VIDEO_DEFAULT_HEIGHT

    # Bat co -> width/height trong model va khung bao deu bang do goc.
    widget.model.put(ATTR_VIDEO_ORIGINAL_SIZE, 1)
    widget.update_from_model()
    assert widget.model.get(ATTR_WIDTH) == 160
    assert widget.model.get(ATTR_HEIGHT) == 90
    assert abs(widget.rect().width() - 160) < 0.5
    assert abs(widget.rect().height() - 90) < 0.5

    # Khong do duoc kich thuoc goc (chua nap file) -> khong pha gia tri dang co.
    widget.native_size = lambda: (0, 0)
    widget.model.put(ATTR_WIDTH, 70)
    widget.model.put(ATTR_HEIGHT, 50)
    widget.update_from_model()
    assert widget.model.get(ATTR_WIDTH) == 70


def test_tc7_133b_original_size_applied_on_first_frame(qtbot, tmp_path):
    """Nap video -> do goc chi biet sau khung hinh dau -> ep DUNG MOT lan."""
    clip = tmp_path / "clip.mp4"
    clip.write_bytes(b"")
    other = tmp_path / "other.mp4"
    other.write_bytes(b"")

    widget = VideoWidget(name="video5")
    put_on_scene(widget)
    widget.model.put(ATTR_VIDEO_ORIGINAL_SIZE, 1)
    widget.model.put(ATTR_VIDEO_URL, str(clip))
    widget._load_from_model()          # nap file -> dat co cho khung hinh dau
    assert widget._original_size_pending is True

    frame = QImage(200, 100, QImage.Format.Format_ARGB32)
    frame.fill(0xFF00FF00)
    widget._on_frame(StubFrame(frame))
    assert widget.model.get(ATTR_WIDTH) == 200
    assert widget.model.get(ATTR_HEIGHT) == 100
    assert widget._original_size_pending is False

    # Khung hinh sau KHONG ep lai nua (de hoat hoa dieu khien do lon yen ven).
    widget.model.put(ATTR_WIDTH, 60)
    widget.model.put(ATTR_HEIGHT, 40)
    widget._on_frame(StubFrame(frame))
    assert widget.model.get(ATTR_WIDTH) == 60

    # Chua bat co -> nap file moi cung khong dat co.
    widget.model.remove(ATTR_VIDEO_ORIGINAL_SIZE)
    widget.model.put(ATTR_VIDEO_URL, str(other))
    widget._load_from_model()
    assert widget._original_size_pending is False


# ----------------------------------------------------------------------------
# TC7-134 — LoadedMedia dat vi tri phat theo Start frame
# ----------------------------------------------------------------------------
def test_tc7_134_loaded_media_seeks_to_start_frame(qtbot):
    widget = VideoWidget(name="video4")
    put_on_scene(widget)
    player = StubPlayer(duration=4000)
    widget._player = player
    widget._resolved_path = "clip.mp4"
    widget.model.put(ATTR_VIDEO_START_FRAME, 50)
    widget._autoplay = False

    widget._on_media_status(_Status("LoadedMedia"))
    # 50 khung / 25 fps = 2000 ms; khong autoplay nen KHONG goi play().
    assert ("pos", 2000) in player.calls
    assert ("play",) not in player.calls

    # Khong co Start frame -> lay frame 0 lam poster nhu cu.
    player2 = StubPlayer(duration=4000)
    widget._player = player2
    widget.model.remove(ATTR_VIDEO_START_FRAME)
    widget._on_media_status(_Status("LoadedMedia"))
    assert ("pos", 0) in player2.calls


# ----------------------------------------------------------------------------
# TC7-135 — du 8 khoa i18n cho ca ba ngon ngu
# ----------------------------------------------------------------------------
NEW_KEYS = [
    "video_start_frame", "video_take_over", "video_original_size",
    "video_original_size_tip", "video_fps_unit", "video_total_frames",
    "video_current_frame", "video_native_size",
]


@pytest.mark.parametrize("lang", ["vi", "en", "de"])
def test_tc7_135_video_keys_exist_in_all_languages(lang):
    import json
    import os

    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "resources", "i18n", f"{lang}.json")
    with open(path, encoding="utf-8") as handle:
        catalog = json.load(handle)["dialog"]
    for key in NEW_KEYS:
        assert key in catalog, f"thieu dialog.{key} trong {lang}.json"
        assert catalog[key].strip() != ""
