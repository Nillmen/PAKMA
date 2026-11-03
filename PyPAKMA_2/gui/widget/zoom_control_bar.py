"""
Thanh dieu khien Zoom noi (floating) o goc duoi-phai cua Canvas.

Dung CHUNG cho ca Tab Animation va Tab Model vi no duoc WidgetView tao ra
(WidgetView la viewport ma ca 2 tab deu su dung). Gom:

    [-] [===== thanh truot % zoom =====] [nhap %] [+] [Vừa khung] [100%]

Ket noi 2 chieu:
  - keo thanh truot / nhap % / bam nut  -> WidgetView.set_zoom_level / fit_view
  - Wheel zoom (ben trong WidgetView) phat zoom_changed -> thanh truot & o % cap nhat

Nut "100%" chi tra VE DUNG phan tram 100%, KHONG can giua/fit tam nhin (muon
fit thi dung nut "Vừa khung" chuyen dung).
"""
from PyQt6.QtWidgets import (QFrame, QHBoxLayout, QSlider,
                             QPushButton, QSpinBox)
from PyQt6.QtCore import Qt

from util.i18n import bind_tip, bind_text
from util.constants import (ZOOM_STEP_FACTOR, ZOOM_DEFAULT, ZOOM_BAR_OBJECT_NAME,
                            ZOOM_BAR_SLIDER_WIDTH, ZOOM_BAR_BTN_SIZE,
                            ZOOM_BAR_EDIT_MIN_WIDTH,
                            ZOOM_BAR_PERCENT_MIN, ZOOM_BAR_PERCENT_MAX)


class ZoomControlBar(QFrame):
    """Bang dieu khien zoom noi: nut [-]/[+], thanh truot, o % nhap duoc, Fit va 100%."""

    def __init__(self, view, parent=None):
        super().__init__(parent)
        self._view = view
        self._syncing = False  # nguan vong lap slider/o-% <-> zoom_changed

        self.setObjectName(ZOOM_BAR_OBJECT_NAME)
        # QFrame can co tinh chat nay de QSS ve nen bo goc cho chinh no.
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(6, 3, 6, 3)
        lay.setSpacing(4)

        # Nut [-] / [+]: dung QPushButton de le tu duoc CAN GIUA 2 truc on dinh
        # hon QToolButton (dang bi lech trong o vuong).
        # ZOOM_BAR_BTN_SIZE chi la SAN: ep fixedSize thi o co chu lon (QSS dinh
        # font-size 14px cho nut nay, duoc phong theo co chu) chu bi cat doc.
        self.btn_out = QPushButton(self)
        self.btn_out.setObjectName("ZoomStepButton")
        self.btn_out.setText("−")
        self.btn_out.setMinimumSize(ZOOM_BAR_BTN_SIZE, ZOOM_BAR_BTN_SIZE)
        self.btn_out.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btn_out.setCursor(Qt.CursorShape.PointingHandCursor)
        bind_tip(self.btn_out, "ui.zoom_out", "Zoom out")

        self.slider = QSlider(Qt.Orientation.Horizontal, self)
        self.slider.setObjectName("ZoomSlider")
        self.slider.setRange(ZOOM_BAR_PERCENT_MIN, ZOOM_BAR_PERCENT_MAX)
        self.slider.setSingleStep(5)
        self.slider.setPageStep(25)
        self.slider.setFixedWidth(ZOOM_BAR_SLIDER_WIDTH)

        # O phan tram NHAP DUOC: QSpinBox ty ke tu chan ky tu va ep trong [MIN..MAX].
        # Bo button mui ten (NoButtons) de gon nhu mot o nhap %, van go duoc truc tiep.
        self.edit = QSpinBox(self)
        self.edit.setObjectName("ZoomPercentEdit")
        self.edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.edit.setButtonSymbols(QSpinBox.ButtonSymbols.NoButtons)
        self.edit.setRange(ZOOM_BAR_PERCENT_MIN, ZOOM_BAR_PERCENT_MAX)
        # 46px chi la SAN, khong ep fixed: QSS dinh `font-size: 11px` cho o nay
        # (va duoc phong theo co chu ung dung) nen o 16pt chu "500%" can rong
        # hon 46px -> ep 46px la "%" bi che. QSpinBox tu tru do dai gia tri lon
        # nhat cua range + suffix trong sizeHint, nen de no quyet chieu rong.
        self.edit.setMinimumWidth(ZOOM_BAR_EDIT_MIN_WIDTH)
        self.edit.setSuffix("%")
        bind_tip(self.edit, "ui.zoom_percent_edit_tip", "Type a zoom percentage and press Enter")

        # nut [+]: cung QPushButton nhu [-].
        self.btn_in = QPushButton(self)
        self.btn_in.setObjectName("ZoomStepButton")
        self.btn_in.setText("+")
        self.btn_in.setMinimumSize(ZOOM_BAR_BTN_SIZE, ZOOM_BAR_BTN_SIZE)
        self.btn_in.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btn_in.setCursor(Qt.CursorShape.PointingHandCursor)
        bind_tip(self.btn_in, "ui.zoom_in", "Zoom in")

        self.btn_fit = QPushButton(self)
        self.btn_fit.setObjectName("ZoomFitButton")
        self.btn_fit.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btn_fit.setCursor(Qt.CursorShape.PointingHandCursor)
        bind_text(self.btn_fit, "ui.zoom_fit", "Fit")
        bind_tip(self.btn_fit, "ui.zoom_fit_tip", "Fit the whole diagram into view")

        # Nut 100%: CHI dat ve 100%, khong fit / khong can giua.
        self.btn_reset = QPushButton(self)
        self.btn_reset.setObjectName("ZoomResetButton")
        self.btn_reset.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btn_reset.setCursor(Qt.CursorShape.PointingHandCursor)
        bind_text(self.btn_reset, "ui.zoom_reset", "100%")
        bind_tip(self.btn_reset, "ui.zoom_reset_tip", "Reset zoom to 100%")

        lay.addWidget(self.btn_out)
        lay.addWidget(self.slider)
        lay.addWidget(self.edit)
        lay.addWidget(self.btn_in)
        lay.addWidget(self.btn_fit)
        lay.addWidget(self.btn_reset)

        # Rang buoc su kien
        self.btn_out.clicked.connect(self._zoom_out)
        self.btn_in.clicked.connect(self._zoom_in)
        self.slider.valueChanged.connect(self._on_slider)
        self.edit.valueChanged.connect(self._on_percent_edited)
        self.btn_fit.clicked.connect(self._view.fit_view)
        self.btn_reset.clicked.connect(lambda: self._view.set_zoom_level(ZOOM_DEFAULT))
        self._view.zoom_changed.connect(self._on_zoom_changed)

        self._apply_zoom(self._view.zoom_level)

    # ------------------------------------------------------------------
    # Xu ly nguoi dung
    # ------------------------------------------------------------------
    def _zoom_out(self):
        self._view.set_zoom_level(self._view.zoom_level / ZOOM_STEP_FACTOR)

    def _zoom_in(self):
        self._view.set_zoom_level(self._view.zoom_level * ZOOM_STEP_FACTOR)

    def _on_slider(self, value: int):
        if self._syncing:
            return
        self._view.set_zoom_level(value / 100.0)

    def _on_percent_edited(self, pct: int):
        """Ap dung % user nhap (QSpinBox da clamp trong [MIN..MAX])."""
        if self._syncing:
            return
        self._view.set_zoom_level(pct / 100.0)

    def _on_zoom_changed(self, zoom: float):
        self._apply_zoom(zoom)

    # ------------------------------------------------------------------
    # Dong bo giao dien theo muc zoom cua view
    # ------------------------------------------------------------------
    def _apply_zoom(self, zoom: float):
        pct = int(round(zoom * 100))
        pct = max(ZOOM_BAR_PERCENT_MIN, min(ZOOM_BAR_PERCENT_MAX, pct))
        self._syncing = True
        self.slider.setValue(pct)
        self.edit.setValue(pct)
        self._syncing = False
