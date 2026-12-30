"""
Anh xa tu MeasleControlCenter.java (vong dieu khien thiet bi do luong).
Hop thoai "Measle Setup": chon backend (Synthetic / LabPro / Generic Serial
+ cong noi tiep), bat/tat kenh va chon dang song (synthetic) hoac mode
(LabPro), nhung Oscilloscope xem song truc tiep, nut Start/Stop phien do.

Toan bo chay duoc KHONG can phan cung: backend LabPro that bai thi
MeasleManager tu fallback Synthetic (dat trung P30). Cau hinh duoc luu vao
doc.settings (measle*) de round-trip .pap o muc toi thieu (P32.5).
"""
import threading
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QFormLayout,
    QLabel, QLineEdit, QComboBox, QCheckBox, QPushButton, QSpinBox,
    QGroupBox, QDialogButtonBox, QMessageBox, QProgressDialog, QSizePolicy,
    QFrame,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal

from util.i18n import tr
from util.resource_manager import load_stylesheet
from util.constants import FILE_DIALOG_QSS
from gui.dlg.dialog_scroll_fit import dialog_available_bounds, make_vscroll_container
from measle.measle_manager import (
    get_shared_measle_manager, BACKEND_SYNTHETIC, BACKEND_LABPRO, BACKEND_SERIAL,
)
from measle.dev.device_base import CHANNEL_OFF
from measle.dev.synthetic_dev import (
    WAVE_SINE, WAVE_RAMP, WAVE_STEP, WAVE_NOISE, WAVE_CONST, TIME_CHANNEL as SYN_TIME,
)
from measle.dev.labpro_dev import (
    MODE_OFF, MODE_VOLTAGE, MODE_CURRENT, TIME_CHANNEL as LAB_TIME,
)
from measle.dev.serial_text_dev import TIME_CHANNEL as SERIAL_TIME
from measle.util.oscilloscope import Oscilloscope

# Cac khoa luu trong doc.settings (round-trip .pap toi thieu).
SET_BACKEND = "measleBackend"
SET_PORT = "measlePort"
SET_BAUD = "measleBaudrate"
SET_INTERVAL = "measleIntervalMs"
SET_CHANNELS = "measleChannels"
SET_WAVEFORMS = "measleWaveforms"

_BAUDRATES = ["9600", "19200", "38400", "57600", "115200"]


class _BackendConnectWorker(QThread):
    """Luong nen ket noi thiet bi serial LabPro co ho tro huy som (BUG-03)."""
    finished_connect = pyqtSignal(str, bool)  # (backend_used, was_canceled)

    def __init__(self, manager, backend: str, port: str, baudrate: int,
                 cancel_event: threading.Event, parent=None):
        super().__init__(parent)
        self._manager = manager
        self._backend = backend
        self._port = port
        self._baudrate = baudrate
        self._cancel_event = cancel_event

    def run(self):
        used = self._manager.set_backend(
            self._backend,
            port=self._port,
            baudrate=self._baudrate,
            cancel_event=self._cancel_event,
        )
        self.finished_connect.emit(used, self._cancel_event.is_set())


class MeasleSetupDialog(QDialog):
    """Trung tam dieu khien thiet bi do (anh xa MeasleControlCenter.java)."""

    def __init__(self, manager=None, doc=None, parent=None):
        super().__init__(parent)
        self.manager = manager or get_shared_measle_manager()
        self.doc = doc
        self._rows = []  # list[(checkbox, combo, channel_name)]
        self._connect_worker = None
        self._connect_cancel = None
        self._connect_progress = None
        self._requested_backend = None
        self._requested_port = ""

        self.setObjectName("measleSetupDialog")
        self.setWindowTitle(tr("measle.setup_title", "Measle Setup"))
        from gui.util.window_chrome import configure_dialog_window, WINDOW_MODE_EXPANDABLE
        configure_dialog_window(self, mode=WINDOW_MODE_EXPANDABLE, modal=True)

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        # Boc thanh huong dan + 3 nhom vao QScrollArea cuon doc de:
        # - tren man hinh thuong (ke ca laptop 150% DPI): hien tron ven 100% khong can cuon;
        # - khi keo hep cua so hoac tang co chu lon: cuon muot thay vi ep nat Oscilloscope.
        body = QWidget(self)
        body_lay = QVBoxLayout(body)
        body_lay.setContentsMargins(0, 0, 0, 0)
        body_lay.setSpacing(6)
        body_lay.addWidget(self._build_guide_banner())
        body_lay.addWidget(self._build_backend_group())
        body_lay.addWidget(self._build_channels_group())
        body_lay.addWidget(self._build_scope_group(), 1)

        self._scroll = make_vscroll_container(body, self, horizontal_off=True)
        self._scroll.setObjectName("measleScrollArea")
        root.addWidget(self._scroll, 1)

        footer = QHBoxLayout()
        footer.setContentsMargins(2, 0, 0, 0)
        footer.setSpacing(8)
        self.lbl_status = QLabel("")
        self.lbl_status.setObjectName("measleStatusLabel")
        self.lbl_status.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.lbl_status.setFixedHeight(max(18, self.lbl_status.fontMetrics().height() + 2))
        footer.addWidget(self.lbl_status, 1)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.close)
        buttons.accepted.connect(self.close)
        self._buttons = buttons
        footer.addWidget(buttons, 0)
        root.addLayout(footer)

        self._initial_size_fitted = False
        self._load_from_settings()
        self._sync_backend_controls()
        self._rebuild_channel_rows()
        self._set_initial_status()
        self._fit_initial_size()

    def _fit_initial_size(self) -> None:
        """Dat kich thuoc ban dau vua khop tron ven 3 nhom + Oscilloscope, kep trong man hinh."""
        self.ensurePolished()
        body = self._scroll.widget()
        if body is None:
            return
        body.ensurePolished()
        for child in body.findChildren(QWidget):
            child.ensurePolished()
        if body.layout() is not None:
            body.layout().activate()
        avail = dialog_available_bounds(self)
        content_h = max(body.sizeHint().height(), body.minimumSizeHint().height())
        content_w = max(body.sizeHint().width(), body.minimumSizeHint().width())
        btn_h = max(self._buttons.sizeHint().height(), 28)
        m = self.layout().contentsMargins()
        sp = self.layout().spacing()
        target_w = min(max(620, content_w + m.left() + m.right() + 16), int(avail.width() * 0.90))
        target_h = min(content_h + btn_h + m.top() + m.bottom() + sp + 8, int(avail.height() * 0.90))
        self.setMinimumSize(min(540, target_w), min(460, target_h))
        self.resize(target_w, target_h)

    def showEvent(self, event):
        super().showEvent(event)
        if not self._initial_size_fitted:
            self._initial_size_fitted = True
            self._fit_initial_size()

    # ------------------------------------------------------------------
    # Cac nhom (group) giao dien
    # ------------------------------------------------------------------
    def _build_guide_banner(self) -> QFrame:
        banner = QFrame(self)
        banner.setObjectName("measleGuideBanner")
        lay = QHBoxLayout(banner)
        lay.setContentsMargins(8, 4, 8, 4)
        lay.setSpacing(8)
        self.lbl_guide = QLabel(
            tr(
                "measle.guide_hint",
                "Synthetic generates test waveforms without hardware; LabPro and Generic Serial read live sensors via a COM port. Enable channels and click Start to preview on the Oscilloscope.",
            ),
            banner,
        )
        self.lbl_guide.setWordWrap(True)
        lay.addWidget(self.lbl_guide, 1)

        self.btn_help = QPushButton(tr("measle.btn_help", "? Guide"), banner)
        self.btn_help.setObjectName("guideHelpBtn")
        self.btn_help.setAutoDefault(False)
        self.btn_help.setDefault(False)
        self.btn_help.setToolTip(tr("measle.tip_help", "Open the Measle Setup guide in Documentation"))
        self.btn_help.clicked.connect(self._open_help_topic)
        lay.addWidget(self.btn_help, 0)
        return banner

    def _open_help_topic(self) -> None:
        from gui.dlg.help_viewer import DocumentViewerDialog
        DocumentViewerDialog.open_documentation(self, initial_topic="dialog_measle_setup")

    def _set_status(self, text: str, state: str = "info") -> None:
        self.lbl_status.setText(text)
        if self.lbl_status.property("statusState") != state:
            self.lbl_status.setProperty("statusState", state)
            st = self.lbl_status.style()
            if st is not None:
                st.unpolish(self.lbl_status)
                st.polish(self.lbl_status)

    def _set_initial_status(self) -> None:
        active = self.manager.backend_name()
        if active == BACKEND_LABPRO:
            self._set_status(tr("measle.status_labpro", "LabPro connected."), "ok")
        elif active == BACKEND_SERIAL:
            self._set_status(tr("measle.status_serial", "Serial device connected."), "ok")
        else:
            self._set_status(
                tr("measle.status_synthetic", "Running on synthetic signals (no hardware needed)."),
                "info",
            )

    def _build_backend_group(self) -> QGroupBox:
        box = QGroupBox(tr("measle.backend_group", "Measurement device"))
        form = QFormLayout(box)
        form.setContentsMargins(10, 8, 10, 8)
        form.setSpacing(6)

        self.combo_backend = QComboBox()
        self.combo_backend.addItem(tr("measle.backend_synthetic", "Synthetic (no hardware)"), BACKEND_SYNTHETIC)
        self.combo_backend.addItem(tr("measle.backend_labpro", "Vernier LabPro (serial)"), BACKEND_LABPRO)
        self.combo_backend.addItem(
            tr("measle.backend_serial", "Generic Serial (Arduino/ESP32/USB-TTL/Bluetooth)"),
            BACKEND_SERIAL,
        )
        self.combo_backend.setToolTip(tr("measle.tip_backend", "Choose between simulated waveforms (Synthetic) or a real serial measurement device"))
        self.combo_backend.currentIndexChanged.connect(self._on_backend_changed)
        form.addRow(tr("measle.lbl_backend", "Device:"), self.combo_backend)

        self.edit_port = QLineEdit("COM1")
        self.edit_port.setToolTip(tr("measle.tip_port", "Serial port name (for example COM3 on Windows or /dev/ttyUSB0 on Linux)"))
        self.edit_port.setEnabled(False)
        row = QHBoxLayout()
        row.addWidget(self.edit_port)
        self.combo_baud = QComboBox()
        self.combo_baud.addItems(_BAUDRATES)
        self.combo_baud.setToolTip(tr("measle.tip_baud", "Serial baud rate matching your hardware device"))
        self.combo_baud.setEnabled(False)
        row.addWidget(self.combo_baud)
        self.btn_connect = QPushButton(tr("measle.btn_connect", "Connect"))
        self.btn_connect.setToolTip(tr("measle.tip_connect", "Attempt to connect to the selected serial device on the specified COM port"))
        self.btn_connect.setAutoDefault(False)
        self.btn_connect.setDefault(False)
        self.btn_connect.setEnabled(False)
        self.btn_connect.clicked.connect(self._apply_backend)
        row.addWidget(self.btn_connect)
        form.addRow(tr("measle.lbl_port", "Port / Baud:"), row)
        return box

    def _build_channels_group(self) -> QGroupBox:
        box = QGroupBox(tr("measle.channels_group", "Channels"))
        vbox = QVBoxLayout(box)
        vbox.setContentsMargins(10, 6, 10, 8)
        vbox.setSpacing(6)
        self.channels_grid = QGridLayout()
        self.channels_grid.setHorizontalSpacing(8)
        self.channels_grid.setVerticalSpacing(4)
        self.channels_grid.setColumnMinimumWidth(2, 14)
        self.channels_grid.setColumnStretch(1, 1)
        self.channels_grid.setColumnStretch(4, 1)
        vbox.addLayout(self.channels_grid)

        ctl = QHBoxLayout()
        ctl.addWidget(QLabel(tr("measle.lbl_interval", "Sample interval (ms):")))
        self.spin_interval = QSpinBox()
        self.spin_interval.setRange(10, 5000)
        self.spin_interval.setSingleStep(10)
        self.spin_interval.setValue(100)
        ctl.addWidget(self.spin_interval)
        ctl.addStretch()
        self.btn_start = QPushButton(tr("measle.btn_start", "Start"))
        self.btn_start.setAutoDefault(False)
        self.btn_start.setDefault(False)
        self.btn_start.clicked.connect(self._toggle_measurement)
        ctl.addWidget(self.btn_start)
        vbox.addLayout(ctl)
        return box

    def _build_scope_group(self) -> QGroupBox:
        box = QGroupBox(tr("measle.scope_group", "Oscilloscope"))
        vbox = QVBoxLayout(box)
        vbox.setContentsMargins(10, 8, 10, 8)
        vbox.setSpacing(6)

        # Tao Oscilloscope TRUOC de cac dieu o ben duoi ket noi duoc slot.
        self.oscilloscope = Oscilloscope(time_span=10.0)

        top = QHBoxLayout()
        top.addWidget(QLabel(tr("measle.lbl_display_channel", "Display channel:")))
        self.combo_display = QComboBox()
        top.addWidget(self.combo_display, 1)
        top.addWidget(QLabel(tr("measle.lbl_time_span", "Time span (s):")))
        self.spin_span = QSpinBox()
        self.spin_span.setRange(1, 300)
        self.spin_span.setValue(10)
        self.spin_span.valueChanged.connect(self.oscilloscope.set_time_span)
        top.addWidget(self.spin_span)
        vbox.addLayout(top)

        vbox.addWidget(self.oscilloscope, 1)
        return box

    # ------------------------------------------------------------------
    # Hanh vi
    # ------------------------------------------------------------------
    def _backend_key(self) -> str:
        return self.combo_backend.currentData() or BACKEND_SYNTHETIC

    def _sync_backend_controls(self):
        needs_port = self._backend_key() in (BACKEND_LABPRO, BACKEND_SERIAL)
        self.edit_port.setEnabled(needs_port)
        self.combo_baud.setEnabled(needs_port)
        self.btn_connect.setEnabled(needs_port)

    def _on_backend_changed(self):
        self._sync_backend_controls()
        backend = self._backend_key()
        if backend == BACKEND_SYNTHETIC:
            if self.manager.backend_name() != BACKEND_SYNTHETIC:
                self.manager.set_backend(BACKEND_SYNTHETIC)
            self._set_status(
                tr("measle.status_synthetic", "Running on synthetic signals (no hardware needed)."),
                "info",
            )
        else:
            self._set_status(
                tr(
                    "measle.status_ready_connect",
                    "Not connected yet — check Port / Baud and click Connect.",
                ),
                "info",
            )
        self._rebuild_channel_rows()

    def _apply_backend(self):
        """Chon backend; bao trang thai dang ket noi / thanh cong / that bai ro rang."""
        backend = self._backend_key()
        port = self.edit_port.text().strip() or "COM1"
        baudrate = int(self.combo_baud.currentText())
        self._requested_backend = backend
        self._requested_port = port

        if backend != BACKEND_LABPRO:
            if backend == BACKEND_SERIAL:
                self._set_status(
                    tr("measle.status_connecting", "Connecting to {port}...").format(port=port),
                    "connecting",
                )
            used = self.manager.set_backend(backend, port=port, baudrate=baudrate)
            self._on_backend_connect_done(used, False)
            return

        # Huy worker cu neu dang chay
        self._cancel_pending_connect()

        cancel_ev = threading.Event()
        self._connect_cancel = cancel_ev
        self.btn_connect.setEnabled(False)
        self._set_status(
            tr("measle.status_connecting", "Connecting to {port}...").format(port=port),
            "connecting",
        )

        prog = QProgressDialog(
            tr("measle.connecting_msg", "Connecting to Vernier LabPro on {port}...").format(port=port),
            tr("common.cancel", "Cancel"),
            0, 0, self
        )
        prog.setWindowTitle(tr("measle.setup_title", "Measle Setup"))
        prog.setWindowModality(Qt.WindowModality.WindowModal)
        prog.setMinimumDuration(0)
        prog.setAutoClose(False)
        prog.setAutoReset(False)
        prog.canceled.connect(self._cancel_pending_connect)
        self._connect_progress = prog

        app = QApplication_instance()
        if app is not None:
            app.setOverrideCursor(Qt.CursorShape.WaitCursor)
        prog.show()

        worker = _BackendConnectWorker(self.manager, backend, port, baudrate, cancel_ev, self)
        worker.finished_connect.connect(self._on_backend_connect_done)
        self._connect_worker = worker
        worker.start()

    def _cancel_pending_connect(self):
        if self._connect_cancel is not None:
            self._connect_cancel.set()

    def _cleanup_connect_ui(self):
        if self._connect_progress is not None:
            try:
                self._connect_progress.canceled.disconnect(self._cancel_pending_connect)
            except Exception:
                pass
            self._connect_progress.close()
            self._connect_progress.deleteLater()
            self._connect_progress = None
            app = QApplication_instance()
            if app is not None:
                app.restoreOverrideCursor()
        self.btn_connect.setEnabled(self._backend_key() in (BACKEND_LABPRO, BACKEND_SERIAL))

    def _on_backend_connect_done(self, used: str, canceled: bool):
        self._cleanup_connect_ui()
        if self._connect_worker is not None:
            self._connect_worker.wait(500)
            self._connect_worker.deleteLater()
            self._connect_worker = None
        self._connect_cancel = None

        req_backend = self._requested_backend
        req_port = self._requested_port or (self.edit_port.text().strip() or "COM1")
        self._requested_backend = None

        if canceled:
            self._set_status(
                tr("measle.status_canceled", "Connection canceled (using synthetic signals)."),
                "info",
            )
        elif used == BACKEND_LABPRO:
            self._set_status(
                tr("measle.status_labpro_port", "Connected to Vernier LabPro on {port}.").format(port=req_port),
                "ok",
            )
        elif used == BACKEND_SERIAL:
            self._set_status(
                tr("measle.status_serial_port", "Connected to Serial device on {port}.").format(port=req_port),
                "ok",
            )
        elif req_backend in (BACKEND_LABPRO, BACKEND_SERIAL):
            self._set_status(
                tr(
                    "measle.status_connect_failed",
                    "Connection to {port} failed — switched to Synthetic signals. Check COM port, cable, and baud rate.",
                ).format(port=req_port),
                "error",
            )
        else:
            self._set_status(
                tr("measle.status_synthetic", "Running on synthetic signals (no hardware needed)."),
                "info",
            )
        self._rebuild_channel_rows()

    def _device_channels(self) -> list:
        """Ten kenh thuc (bo <off> va kenh time)."""
        skip = {CHANNEL_OFF, SYN_TIME, LAB_TIME, SERIAL_TIME}
        return [c for c in self.manager.device.get_all_channel_names() if c not in skip]

    def _rebuild_channel_rows(self):
        """Ve lai bang kenh theo thiet bi hien tai (dang song/mode)."""
        # Tat do khi dang chay vi cau truc kenh doi.
        self.oscilloscope.stop()
        for row, (cb, combo, _name) in enumerate(self._rows):
            self.channels_grid.removeWidget(cb)
            self.channels_grid.removeWidget(combo)
            cb.deleteLater()
            combo.deleteLater()
        self._rows = []

        backend = self.manager.backend_name()
        is_synthetic = backend == BACKEND_SYNTHETIC
        is_labpro = backend == BACKEND_LABPRO
        channels = self._device_channels()
        for i, name in enumerate(channels):
            cb = QCheckBox(name)
            cb.setChecked(True)
            combo = QComboBox()
            if is_synthetic:
                for kind, label in (
                    (WAVE_SINE, tr("measle.wave_sine", "Sine")),
                    (WAVE_RAMP, tr("measle.wave_ramp", "Ramp")),
                    (WAVE_STEP, tr("measle.wave_step", "Step")),
                    (WAVE_NOISE, tr("measle.wave_noise", "Noise")),
                    (WAVE_CONST, tr("measle.wave_const", "Constant")),
                ):
                    combo.addItem(label, kind)
                spec = self.manager.device.get_spec(name) if hasattr(self.manager.device, "get_spec") else None
                if spec is not None:
                    idx = combo.findData(spec.kind)
                    if idx >= 0:
                        combo.setCurrentIndex(idx)
                    cb.setChecked(spec.enabled)
            elif is_labpro:
                for mode, label in (
                    (MODE_VOLTAGE, tr("measle.mode_voltage", "Voltage")),
                    (MODE_CURRENT, tr("measle.mode_current", "Current")),
                ):
                    combo.addItem(label, mode)
            else:
                combo.addItem(tr("measle.mode_serial_value", "Value"), "value")
                combo.setEnabled(False)
            r = i // 2
            c_base = (i % 2) * 3
            self.channels_grid.addWidget(cb, r, c_base)
            self.channels_grid.addWidget(combo, r, c_base + 1)
            self._rows.append((cb, combo, name))

        # Combo hien thi Oscilloscope cung cap theo kenh thiet bi.
        prev = self.combo_display.currentText()
        self.combo_display.clear()
        self.combo_display.addItems(channels)
        if prev in channels:
            self.combo_display.setCurrentText(prev)

    def _apply_channels(self) -> list:
        """Day cau hinh kenh/xuoi song xuống thiet bi; tra danh sach kenh bat."""
        enabled = []
        backend = self.manager.backend_name()
        is_synthetic = backend == BACKEND_SYNTHETIC
        is_labpro = backend == BACKEND_LABPRO
        for cb, combo, name in self._rows:
            if is_synthetic:
                self.manager.device.set_waveform(name, combo.currentData(),
                                                 enabled=cb.isChecked())
            elif is_labpro:
                idx = _labpro_channel_index(name)
                if idx >= 0:
                    self.manager.activate_channel_on_device(idx + 1,
                        combo.currentData() if cb.isChecked() else MODE_OFF)
            if cb.isChecked():
                enabled.append(name)
        if enabled:
            self.manager.define_measurement(enabled)
        return enabled

    def _toggle_measurement(self):
        if self.oscilloscope.is_running():
            self._stop_measurement()
        else:
            self._start_measurement()

    def _start_measurement(self):
        enabled = self._apply_channels()
        if not enabled:
            QMessageBox.information(self, tr("measle.setup_title", "Measle Setup"),
                                    tr("measle.warn_no_channel",
                                       "Enable at least one channel first."))
            return
        dt_ms = float(self.spin_interval.value())
        if not self.manager.start_measurement(dt_ms):
            QMessageBox.warning(self, tr("measle.setup_title", "Measle Setup"),
                                tr("measle.err_start",
                                   "Could not start measurement on this device."))
            return
        self.oscilloscope.attach(self.manager, self.combo_display.currentText())
        self.oscilloscope.start(dt_ms)
        self.btn_start.setText(tr("measle.btn_stop", "Stop"))
        self._persist_settings(enabled)

    def _stop_measurement(self):
        self.oscilloscope.stop()
        self.manager.stop_measurement()
        self.btn_start.setText(tr("measle.btn_start", "Start"))

    # ------------------------------------------------------------------
    # Luoi / nap cau hinh vao doc.settings (round-trip .pap toi thieu)
    # ------------------------------------------------------------------
    def _persist_settings(self, enabled_channels):
        if self.doc is None or not getattr(self.doc, "settings", None):
            return
        s = self.doc.settings
        s.put(SET_BACKEND, self.manager.backend_name())
        s.put(SET_PORT, self.edit_port.text().strip())
        s.put(SET_BAUD, int(self.combo_baud.currentText()))
        s.put(SET_INTERVAL, int(self.spin_interval.value()))
        s.put(SET_CHANNELS, ",".join(enabled_channels))
        waves = []
        if self.manager.backend_name() == BACKEND_SYNTHETIC:
            for cb, combo, name in self._rows:
                if cb.isChecked():
                    waves.append(f"{name}={combo.currentData()}")
        s.put(SET_WAVEFORMS, ",".join(waves))
        if hasattr(self.doc, "mark_dirty"):
            self.doc.mark_dirty()

    def _load_from_settings(self):
        s = getattr(self.doc, "settings", None) if self.doc else None
        if s is None:
            return
        backend = str(s.get(SET_BACKEND, "") or "")
        if backend:
            if backend == BACKEND_LABPRO:
                key = BACKEND_LABPRO
            elif backend == BACKEND_SERIAL:
                key = BACKEND_SERIAL
            else:
                key = BACKEND_SYNTHETIC
            idx = self.combo_backend.findData(key)
            if idx >= 0:
                self.combo_backend.setCurrentIndex(idx)
        port = str(s.get(SET_PORT, "") or "")
        if port:
            self.edit_port.setText(port)
        baud = str(s.get(SET_BAUD, "") or "")
        if baud in _BAUDRATES:
            self.combo_baud.setCurrentText(baud)
        interval = s.get_int(SET_INTERVAL, 0)
        if 10 <= interval <= 5000:
            self.spin_interval.setValue(interval)
        # Kenh + dang song da luu (ung dung khi mo lai file .pap).
        saved_channels = [c for c in str(s.get(SET_CHANNELS, "") or "").split(",") if c]
        saved_waves = {}
        for pair in str(s.get(SET_WAVEFORMS, "") or "").split(","):
            if "=" in pair:
                name, kind = pair.split("=", 1)
                saved_waves[name.strip()] = kind.strip()
        if saved_channels and self.manager.backend_name() != BACKEND_LABPRO:
            dev = self.manager.device
            for cb, combo, name in self._rows:
                on = name in saved_channels
                cb.setChecked(on)
                kind = saved_waves.get(name)
                if kind:
                    idx = combo.findData(kind)
                    if idx >= 0:
                        combo.setCurrentIndex(idx)
                if hasattr(dev, "set_waveform"):
                    dev.set_waveform(name, combo.currentData(), enabled=on)

    def closeEvent(self, event):
        """Dong cua so: dung dong ho quet va huy ket noi dang chay (neu co)."""
        self._cancel_pending_connect()
        if self._connect_worker is not None:
            try:
                self._connect_worker.finished_connect.disconnect(self._on_backend_connect_done)
            except Exception:
                pass
            self._connect_worker.wait(1000)
            self._connect_worker = None
        self._cleanup_connect_ui()
        self.oscilloscope.stop()
        super().closeEvent(event)


def _labpro_channel_index(name: str) -> int:
    """'LabPro:Channel#3' -> 2 (0-based), khong hop le -> -1."""
    from measle.dev.labpro_dev import channel_index_from_name
    return channel_index_from_name(name)


def QApplication_instance():
    from PyQt6.QtWidgets import QApplication
    return QApplication.instance()
