"""
VideoDialogSheet - tab Properties cho VideoWidget (chon file video, loop/autoplay/scale).

Anh xa y tuong tab "Video" cua PAKMA goc (feigen.pas: tsVideo + nut "Video zuweisen"
chon *.avi, o Originalgrcsse). Mo rong PyPAKMA, khong ton tai trong JPAKMA.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QCheckBox, QFileDialog, QLineEdit,
)

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import ATTR_VIDEO_URL, ATTR_VIDEO_LOOP, ATTR_VIDEO_AUTOPLAY, ATTR_VIDEO_SCALE
from util.i18n import tr

VIDEO_FILE_FILTER = "Video Files (*.mp4 *.avi *.mov *.mkv *.wmv *.webm);;All Files (*)"


class VideoDialogSheet(PropertyDialogSheet):
    """Tab cau hinh Video: chon file, lap (loop), tu chay (autoplay), co gian (scale)."""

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

        self.cb_autoplay = QCheckBox(tr("dialog.video_autoplay", "Autoplay"), self)
        layout.addWidget(self.cb_autoplay)
        self.cb_loop = QCheckBox(tr("dialog.video_loop", "Loop"), self)
        layout.addWidget(self.cb_loop)
        self.cb_scale = QCheckBox(tr("dialog.video_scale_fit", "Scale to fit"), self)
        layout.addWidget(self.cb_scale)

        # Hut toan bo khoang trong xuong duoi de noi dung dong lai tren dau (gon).
        layout.addStretch(1)

        self._selected_path: str = ""
        self._orig_url: str = ""

    def _on_load(self):
        path, _ = QFileDialog.getOpenFileName(
            self, tr("dialog.choose_video", "Choose video file"), "", VIDEO_FILE_FILTER)
        if path:
            self._selected_path = path
            self.ed_path.setText(path)

    def _on_remove(self):
        self._selected_path = ""
        self.ed_path.setText("")

    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        self._orig_url = model.get_string(ATTR_VIDEO_URL, "")
        self._selected_path = ""
        self.ed_path.setText(self._orig_url)
        self.cb_autoplay.setChecked(bool(int(model.get(ATTR_VIDEO_AUTOPLAY, 1))))
        self.cb_loop.setChecked(bool(int(model.get(ATTR_VIDEO_LOOP, 0))))
        self.cb_scale.setChecked(model.get(ATTR_VIDEO_SCALE, 1) in (True, 1, "true", "1"))

    def save_properties(self, model: WidgetModel):
        path = self._selected_path if self._selected_path else self._orig_url
        if path:
            model.put(ATTR_VIDEO_URL, path)
        else:
            model.remove(ATTR_VIDEO_URL)
        model.put(ATTR_VIDEO_AUTOPLAY, 1 if self.cb_autoplay.isChecked() else 0)
        model.put(ATTR_VIDEO_LOOP, 1 if self.cb_loop.isChecked() else 0)
        model.put(ATTR_VIDEO_SCALE, 1 if self.cb_scale.isChecked() else 0)
