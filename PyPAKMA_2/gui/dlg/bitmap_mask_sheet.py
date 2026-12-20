"""
Tab "Mask" cho cac doi tuong Vector / Arrow / Bar / Line / Spring / Rect / Oval /
Circle / Polygon / Triangle.

Cho phep dung mot ImageWidget / MultiImageWidget co san tren Canvas (che do Lien ket,
ho tro ca sprite dong MultiImageWidget) hoac anh nhung truc tiep (Embedded, tuong thich
nguoc 100% voi file .pap cu nhu esks.pap, kanone.pap, mondlandung.pap) lam lop hien thi
thay the (Replace), cat theo hinh (Clip to shape) hoac phu len (Overlay).
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, Optional, Tuple

from PyQt6 import sip
from PyQt6.QtCore import QBuffer, QIODevice, Qt, pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from gui.dlg.image_dialog_sheet import (
    EXPORT_CONVERTIBLE,
    EXPORT_FILTERS,
    ImageDialogSheet,
    _ImagePreview,
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.util import file_dialog
from gui.util.bitmap_mask import (
    MaskSpec,
    count_mask_dependents,
    find_mask_source_widget,
    load_embedded_pixmap,
    prepare_mask_pixmap,
    read_mask_spec,
    widget_color_and_opacity,
)
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_HIDDEN,
    ATTR_IMAGE_DATA,
    ATTR_IMAGE_FLIP_H,
    ATTR_IMAGE_FLIP_V,
    ATTR_IMAGE_URL,
    ATTR_MASK_ANGLE,
    ATTR_MASK_FIT,
    ATTR_MASK_MODE,
    ATTR_MASK_SOURCE,
    ATTR_MASK_THICKNESS,
    ATTR_MASK_TINT,
    ATTR_MASK_UPRIGHT,
    MASK_FIT_PROPORTIONAL,
    MASK_FIT_STRETCH,
    MASK_FIT_TILE,
    MASK_MODE_CLIP,
    MASK_MODE_OVERLAY,
    MASK_MODE_REPLACE,
    TAB_MASK,
)
from util.i18n import tr

_IMAGE_FILTER = "Image Files (*.png *.jpg *.jpeg *.gif *.bmp *.svg *.webp);;All Files (*)"
_ANGLES = (0, 90, 180, 270)


class BitmapMaskSheet(PropertyDialogSheet):
    """Tab Mask gon nhe: lien ket Image/MultiImage hoac anh nhung + tuy chon bam hinh."""

    # (is_active, mode, tint) -> PropertyDialog chuyen tiep sang FarbSheet (Display)
    mask_state_changed = pyqtSignal(bool, str, bool)

    def is_applicable(self) -> bool:
        widget = self._owner_widget()
        if widget is None:
            return True
        return bool(getattr(widget, "supports_image_mask", False))

    def __init__(
        self,
        owner=None,
        title: Optional[str] = None,
        parent=None,
        supports_segment: Optional[bool] = None,
        supports_clip: Optional[bool] = None,
    ):
        resolved_title = title if title is not None else tr("dialog.tab_mask", TAB_MASK)
        super().__init__(owner=owner, title=resolved_title, parent=parent)

        w = self._owner_widget()
        if supports_segment is None:
            supports_segment = getattr(w, "mask_kind", "shape") == "segment"
        if supports_clip is None:
            supports_clip = bool(getattr(w, "mask_supports_clip", False))
        self._supports_segment = bool(supports_segment)
        self._supports_clip = bool(supports_clip)

        self._loading = False
        self._embedded_hex: str = ""
        self._embedded_url: str = ""
        self._embedded_dirty: bool = False
        self._missing_name: str = ""
        # Theo doi trang thai `hidden` goc cua cac source ImageWidget da an/hien trong luc chinh
        # de Cancel khoi phuc dung trang thai cu: {widget: (initial_hidden_int, initial_visible_bool)}.
        self._initial_source_hidden: Dict[object, Tuple[Optional[object], bool]] = {}
        self._auto_hidden_sources: set = set()
        self._prev_linked_name: str = ""

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(8)

        # --- 1. Nguon anh ---
        src_box = self.create_sub_panel(tr("dialog.mask_grp_source", "Image source"))
        src_lay = QVBoxLayout(src_box)
        src_lay.setContentsMargins(12, 14, 12, 10)
        src_lay.setSpacing(6)

        row_src = QHBoxLayout()
        row_src.setSpacing(8)
        row_src.addWidget(QLabel(tr("dialog.mask_lbl_source", "Source:"), src_box))
        self.cb_source = QComboBox(src_box)
        self.cb_source.setMinimumHeight(26)
        self.cb_source.currentIndexChanged.connect(self._on_source_changed)
        row_src.addWidget(self.cb_source, 1)
        src_lay.addLayout(row_src)

        self._lbl_missing = QLabel("", src_box)
        self._lbl_missing.setObjectName("coordsysMissingHint")
        self._lbl_missing.setWordWrap(True)
        self._lbl_missing.setVisible(False)
        src_lay.addWidget(self._lbl_missing)

        # Thanh dieu khien khi chon nguon lien ket (ImageWidget / MultiImageWidget)
        self._linked_bar = QWidget(src_box)
        l_lay = QVBoxLayout(self._linked_bar)
        l_lay.setContentsMargins(0, 2, 0, 0)
        l_lay.setSpacing(6)
        l_btns = QHBoxLayout()
        l_btns.setSpacing(6)
        self.btn_edit_source = QPushButton(tr("dialog.mask_edit_source", "Edit source..."), self._linked_bar)
        self.btn_edit_source.clicked.connect(self._on_edit_source)
        self.btn_embed_copy = QPushButton(tr("dialog.mask_embed_copy", "Embed copy"), self._linked_bar)
        self.btn_embed_copy.setToolTip(
            tr("dialog.mask_tip_embed_copy", "Copy the current image directly into this widget and unlink the source.")
        )
        self.btn_embed_copy.clicked.connect(self._on_embed_copy)
        l_btns.addWidget(self.btn_edit_source)
        l_btns.addWidget(self.btn_embed_copy)
        l_btns.addStretch(1)
        l_lay.addLayout(l_btns)

        self.cb_hide_source = QCheckBox(
            tr("dialog.mask_hide_source", "Hide source image on canvas"),
            self._linked_bar,
        )
        self.cb_hide_source.toggled.connect(self._on_hide_source_toggled)
        l_lay.addWidget(self.cb_hide_source)
        src_lay.addWidget(self._linked_bar)

        # Thanh dieu khien khi dung anh nhung (Embedded)
        self._embedded_bar = QWidget(src_box)
        e_lay = QHBoxLayout(self._embedded_bar)
        e_lay.setContentsMargins(0, 2, 0, 0)
        e_lay.setSpacing(6)
        self.btn_load = QPushButton(tr("dialog.load_image", "Load image..."), self._embedded_bar)
        self.btn_load.clicked.connect(self._on_load_embedded)
        self.btn_export = QPushButton(tr("dialog.export_image", "Export image..."), self._embedded_bar)
        self.btn_export.clicked.connect(self._on_export_embedded)
        self.btn_export.setEnabled(False)
        self.btn_clear = QPushButton(tr("dialog.remove_image", "Remove image"), self._embedded_bar)
        self.btn_clear.clicked.connect(self._on_clear_embedded)
        e_lay.addWidget(self.btn_load)
        e_lay.addWidget(self.btn_export)
        e_lay.addWidget(self.btn_clear)
        e_lay.addStretch(1)
        src_lay.addWidget(self._embedded_bar)

        self.lbl_status = QLabel("", src_box)
        self.lbl_status.setObjectName("lblImageStatus")
        self.lbl_status.setWordWrap(True)
        self.lbl_status.setVisible(False)
        src_lay.addWidget(self.lbl_status)

        root.addWidget(src_box)

        # --- 2. Tuy chon hien thi & bam hinh ---
        self._opts_box = self.create_sub_panel(tr("dialog.mask_grp_options", "Display / Mapping"))
        grid = QGridLayout(self._opts_box)
        grid.setContentsMargins(12, 14, 12, 10)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(6)

        row = 0
        grid.addWidget(QLabel(tr("dialog.mask_lbl_mode", "Mode:"), self._opts_box), row, 0)
        self.cb_mode = QComboBox(self._opts_box)
        self.cb_mode.setMinimumHeight(26)
        self.cb_mode.addItem(tr("dialog.mask_mode_replace", "Replace shape"), MASK_MODE_REPLACE)
        if self._supports_clip:
            self.cb_mode.addItem(tr("dialog.mask_mode_clip", "Clip to shape"), MASK_MODE_CLIP)
        self.cb_mode.addItem(tr("dialog.mask_mode_overlay", "Overlay on shape"), MASK_MODE_OVERLAY)
        self.cb_mode.currentIndexChanged.connect(self._on_option_changed)
        grid.addWidget(self.cb_mode, row, 1, 1, 3)
        row += 1

        self.cb_fit = None
        self.spin_thickness = None
        self.cb_angle = None
        self.cb_upright = None

        if self._supports_segment:
            grid.addWidget(QLabel(tr("dialog.mask_lbl_fit", "Scale mode:"), self._opts_box), row, 0)
            self.cb_fit = QComboBox(self._opts_box)
            self.cb_fit.setMinimumHeight(26)
            self.cb_fit.addItem(tr("dialog.mask_fit_stretch", "Stretch along P1–P2"), MASK_FIT_STRETCH)
            self.cb_fit.addItem(tr("dialog.mask_fit_proportional", "Proportional to length"), MASK_FIT_PROPORTIONAL)
            self.cb_fit.addItem(tr("dialog.mask_fit_tile", "Tile (Repeat)"), MASK_FIT_TILE)
            self.cb_fit.currentIndexChanged.connect(self._on_option_changed)
            grid.addWidget(self.cb_fit, row, 1, 1, 3)
            row += 1

            grid.addWidget(QLabel(tr("dialog.mask_lbl_thickness", "Thickness:"), self._opts_box), row, 0)
            self.spin_thickness = QSpinBox(self._opts_box)
            self.spin_thickness.setRange(0, 500)
            self.spin_thickness.setSuffix(" px")
            self.spin_thickness.setSpecialValueText(tr("dialog.mask_thickness_auto", "Auto"))
            self.spin_thickness.setMinimumHeight(26)
            self.spin_thickness.valueChanged.connect(self._on_option_changed)
            grid.addWidget(self.spin_thickness, row, 1)

            grid.addWidget(QLabel(tr("dialog.mask_lbl_angle", "Base direction:"), self._opts_box), row, 2)
            self.cb_angle = QComboBox(self._opts_box)
            self.cb_angle.setMinimumHeight(26)
            self.cb_angle.addItem(tr("dialog.mask_angle_0", "0° (→)"), 0)
            self.cb_angle.addItem(tr("dialog.mask_angle_90", "90° (↓)"), 90)
            self.cb_angle.addItem(tr("dialog.mask_angle_180", "180° (←)"), 180)
            self.cb_angle.addItem(tr("dialog.mask_angle_270", "270° (↑)"), 270)
            self.cb_angle.currentIndexChanged.connect(self._on_option_changed)
            grid.addWidget(self.cb_angle, row, 3)
            row += 1

            self.cb_upright = QCheckBox(
                tr("dialog.mask_keep_upright", "Keep upright when pointing left"),
                self._opts_box,
            )
            self.cb_upright.toggled.connect(self._on_option_changed)
            grid.addWidget(self.cb_upright, row, 0, 1, 4)
            row += 1

        self.cb_flip_h = QCheckBox(tr("dialog.flip_horizontal", "Flip horizontal"), self._opts_box)
        self.cb_flip_h.toggled.connect(self._on_option_changed)
        self.cb_flip_v = QCheckBox(tr("dialog.flip_vertical", "Flip vertical"), self._opts_box)
        self.cb_flip_v.toggled.connect(self._on_option_changed)
        grid.addWidget(self.cb_flip_h, row, 0, 1, 2)
        grid.addWidget(self.cb_flip_v, row, 2, 1, 2)
        row += 1

        self.cb_tint = QCheckBox(
            tr("dialog.mask_tint_display", "Tint with Display color"),
            self._opts_box,
        )
        self.cb_tint.setToolTip(
            tr("dialog.mask_tip_tint", "Colorize a monochrome image using Display Fill/Line color (including R/G/B formulas).")
        )
        self.cb_tint.toggled.connect(self._on_option_changed)
        grid.addWidget(self.cb_tint, row, 0, 1, 4)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(3, 1)
        root.addWidget(self._opts_box)

        # --- 3. Xem truoc ---
        self._preview_box = self.create_sub_panel(tr("dialog.grp_preview", "Preview"))
        p_lay = QVBoxLayout(self._preview_box)
        p_lay.setContentsMargins(12, 14, 12, 10)
        self.preview = _ImagePreview(self._preview_box)
        self.preview.setMinimumHeight(90)
        self.preview.setMaximumHeight(140)
        p_lay.addWidget(self.preview)
        root.addWidget(self._preview_box)

        root.addStretch(1)

        self._populate_sources()
        self._sync_ui_visibility()

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _owner_widget(self):
        return getattr(self.owner, "widget", None) if self.owner is not None else None

    def _scene(self):
        owner = self.owner
        sc = getattr(owner, "scene", None) if owner is not None else None
        w = self._owner_widget()
        if sc is None and w is not None and hasattr(w, "scene"):
            try:
                sc = w.scene()
            except RuntimeError:
                sc = None
        return sc if (sc is not None and not sip.isdeleted(sc)) else None

    def _collect_image_widgets(self):
        """List all ImageWidget / MultiImageWidget items on the scene sorted by name."""
        sc = self._scene()
        w = self._owner_widget()
        found = {}
        if sc is not None:
            try:
                items = sc.items()
            except RuntimeError:
                items = []
            for it in items:
                if it is w or sip.isdeleted(it):
                    continue
                if not hasattr(it, "current_mask_pixmap"):
                    continue
                name = str(getattr(it, "name", "") or "").strip()
                if name and name.lower() not in found:
                    found[name.lower()] = (name, it)
        return [found[k] for k in sorted(found.keys())]

    def _populate_sources(self, preserve_data=None):
        prev = preserve_data if preserve_data is not None else self.cb_source.currentData()
        self.cb_source.blockSignals(True)
        self.cb_source.clear()
        self.cb_source.addItem(tr("dialog.mask_source_none", "(None)"), ("none", ""))
        self.cb_source.addItem(tr("dialog.mask_source_embedded", "Embedded image"), ("embedded", ""))
        for name, _it in self._collect_image_widgets():
            self.cb_source.addItem(name, ("widget", name))
        idx = self._find_source_index(prev)
        if idx < 0 and isinstance(prev, tuple) and prev[0] in ("widget", "missing") and prev[1]:
            disp = tr("dialog.coordsys_missing", "{name} (missing)", name=prev[1])
            self.cb_source.addItem(disp, ("missing", prev[1]))
            idx = self.cb_source.count() - 1
        self.cb_source.setCurrentIndex(idx if idx >= 0 else 0)
        self.cb_source.blockSignals(False)

    def _find_source_index(self, target) -> int:
        if not isinstance(target, tuple) or len(target) != 2:
            return -1
        kind, name = target[0], str(target[1] or "").strip().lower()
        for i in range(self.cb_source.count()):
            data = self.cb_source.itemData(i)
            if isinstance(data, tuple) and len(data) == 2:
                if data[0] == kind and str(data[1] or "").strip().lower() == name:
                    return i
                if kind == "missing" and data[0] == "widget" and str(data[1] or "").strip().lower() == name:
                    return i
        return -1

    def selected_source(self) -> Tuple[str, str]:
        data = self.cb_source.currentData()
        if isinstance(data, tuple) and len(data) == 2:
            return (str(data[0]), str(data[1]))
        return ("none", "")

    def current_mask_state(self) -> Tuple[bool, str, bool]:
        """Return (is_active, mode, tint) for FarbSheet synchronization."""
        kind, _name = self.selected_source()
        active = False
        if kind == "widget":
            active = True
        elif kind == "embedded":
            active = bool(self._embedded_hex or self._embedded_url)
        mode = str(self.cb_mode.currentData() or MASK_MODE_REPLACE)
        tint = bool(self.cb_tint.isChecked())
        return active, mode, tint

    def _record_source_initial_hidden(self, src_w):
        if src_w is None or sip.isdeleted(src_w) or src_w in self._initial_source_hidden:
            return
        init_val = src_w.model.get(ATTR_HIDDEN, None) if getattr(src_w, "model", None) else None
        init_vis = bool(src_w.isVisible()) if hasattr(src_w, "isVisible") else True
        self._initial_source_hidden[src_w] = (init_val, init_vis)

    def _set_source_hidden(self, src_w, hide: bool):
        if src_w is None or sip.isdeleted(src_w):
            return
        self._record_source_initial_hidden(src_w)
        if getattr(src_w, "model", None) is not None:
            if hide:
                src_w.model.put(ATTR_HIDDEN, 1)
            else:
                src_w.model.put(ATTR_HIDDEN, 0)
        if hasattr(src_w, "setVisible"):
            src_w.setVisible(not hide)
        if hide and hasattr(src_w, "setSelected"):
            src_w.setSelected(False)
        sc = self._scene()
        if sc is not None:
            sc.update()

    def _is_source_hidden(self, src_w) -> bool:
        if src_w is None or sip.isdeleted(src_w):
            return False
        if getattr(src_w, "model", None) is not None and src_w.model.contains(ATTR_HIDDEN):
            return bool(src_w.model.get_int(ATTR_HIDDEN, 0))
        return not bool(src_w.isVisible())

    def _maybe_restore_prev_auto_hidden(self, old_name: str):
        if not old_name:
            return
        w = self._owner_widget()
        src_w = find_mask_source_widget(w, old_name)
        if src_w is None or src_w not in self._auto_hidden_sources:
            return
        sc = self._scene()
        if count_mask_dependents(sc, old_name, exclude_widget=w) == 0:
            self._set_source_hidden(src_w, False)
            self._auto_hidden_sources.discard(src_w)

    def _current_raw_pixmap(self) -> Optional[QPixmap]:
        kind, name = self.selected_source()
        w = self._owner_widget()
        if kind == "widget" and name:
            src_w = find_mask_source_widget(w, name)
            return src_w.current_mask_pixmap() if src_w is not None else None
        if kind == "embedded":
            if self._embedded_hex:
                from gui.widget.image_widget import decode_embedded_image
                return decode_embedded_image(self._embedded_hex)
            if self._embedded_url:
                tmp = WidgetModel("_preview")
                tmp.put(ATTR_IMAGE_URL, self._embedded_url)
                return load_embedded_pixmap(tmp)
        return None

    def _build_spec_from_ui(self) -> MaskSpec:
        kind, name = self.selected_source()
        return MaskSpec(
            source=name if kind in ("widget", "missing") else "",
            has_embedded=(kind == "embedded" and bool(self._embedded_hex or self._embedded_url)),
            mode=str(self.cb_mode.currentData() or MASK_MODE_REPLACE),
            fit=str(self.cb_fit.currentData() or MASK_FIT_STRETCH) if self.cb_fit else MASK_FIT_STRETCH,
            thickness=float(self.spin_thickness.value()) if self.spin_thickness else 0.0,
            angle=int(self.cb_angle.currentData() or 0) if self.cb_angle else 0,
            upright=bool(self.cb_upright.isChecked()) if self.cb_upright else False,
            flip_h=bool(self.cb_flip_h.isChecked()),
            flip_v=bool(self.cb_flip_v.isChecked()),
            tint=bool(self.cb_tint.isChecked()),
        )

    def _sync_ui_visibility(self):
        kind, name = self.selected_source()
        is_linked = kind == "widget"
        is_missing = kind == "missing"
        is_embedded = kind == "embedded"
        has_any = is_linked or is_embedded or is_missing

        self._linked_bar.setVisible(is_linked)
        self._embedded_bar.setVisible(is_embedded)
        self._lbl_missing.setVisible(is_missing)
        if is_missing:
            self._lbl_missing.setText(
                tr("dialog.mask_source_missing_hint", "Source image '{name}' was deleted or renamed; drawing default shape.", name=name)
            )
        self._opts_box.setVisible(has_any)
        self._preview_box.setVisible(has_any)

        if self.cb_fit is not None and self.spin_thickness is not None:
            is_prop = str(self.cb_fit.currentData() or MASK_FIT_STRETCH) == MASK_FIT_PROPORTIONAL
            self.spin_thickness.setEnabled(not is_prop)

        if is_linked:
            src_w = find_mask_source_widget(self._owner_widget(), name)
            self.btn_edit_source.setEnabled(src_w is not None)
            has_pm = src_w is not None and src_w.current_mask_pixmap() is not None
            self.btn_embed_copy.setEnabled(has_pm)
            self.cb_hide_source.blockSignals(True)
            self.cb_hide_source.setChecked(self._is_source_hidden(src_w))
            self.cb_hide_source.blockSignals(False)
        elif is_embedded:
            has_emb = bool(self._embedded_hex or self._embedded_url)
            self.btn_export.setEnabled(has_emb)
            self.btn_clear.setEnabled(has_emb)

        self._refresh_preview()

    def _refresh_preview(self):
        pm = self._current_raw_pixmap()
        if pm is None or pm.isNull():
            self.preview.preview(None)
            return
        spec = self._build_spec_from_ui()
        w = self._owner_widget()
        col, _op = widget_color_and_opacity(w) if w is not None else (None, 1.0)
        prepared = prepare_mask_pixmap(w if w is not None else self, pm, spec, tint_color=col if spec.tint else None)
        self.preview.preview(prepared)

    def _emit_and_live_preview(self):
        active, mode, tint = self.current_mask_state()
        self.mask_state_changed.emit(active, mode, tint)
        if self._loading:
            return
        w = self._owner_widget()
        model = getattr(w, "model", None) if w is not None else None
        if w is None or model is None:
            return
        self.save_properties(model)
        w._mask_embed_cache = None
        w._mask_prepared_cache = None
        if hasattr(w, "prepareGeometryChange"):
            w.prepareGeometryChange()
        if hasattr(w, "_load_image_from_model"):
            w._load_image_from_model()
        w.update()
        sc = self._scene()
        if sc is not None:
            sc.update()

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------
    def _on_source_changed(self, _index: int):
        if self._loading:
            return
        kind, name = self.selected_source()
        old_name = self._prev_linked_name
        if old_name and (kind != "widget" or name.lower() != old_name.lower()):
            self._maybe_restore_prev_auto_hidden(old_name)

        if kind == "widget" and name:
            src_w = find_mask_source_widget(self._owner_widget(), name)
            if src_w is not None and not self._is_source_hidden(src_w):
                self._set_source_hidden(src_w, True)
                self._auto_hidden_sources.add(src_w)
            self._prev_linked_name = name
        else:
            self._prev_linked_name = ""

        self.lbl_status.setVisible(False)
        self._sync_ui_visibility()
        self._emit_and_live_preview()

    def _on_hide_source_toggled(self, checked: bool):
        if self._loading:
            return
        kind, name = self.selected_source()
        if kind != "widget" or not name:
            return
        src_w = find_mask_source_widget(self._owner_widget(), name)
        if src_w is None:
            return
        self._set_source_hidden(src_w, checked)
        if not checked:
            self._auto_hidden_sources.discard(src_w)

    def _on_edit_source(self):
        kind, name = self.selected_source()
        if kind != "widget" or not name:
            return
        src_w = find_mask_source_widget(self._owner_widget(), name)
        if src_w is None or not hasattr(src_w, "create_property_dialog"):
            return
        dlg = src_w.create_property_dialog(parent=self.window())
        if dlg is not None:
            dlg.exec()
            self._sync_ui_visibility()
            self._emit_and_live_preview()

    def _on_embed_copy(self):
        kind, name = self.selected_source()
        if kind != "widget" or not name:
            return
        src_w = find_mask_source_widget(self._owner_widget(), name)
        pm = src_w.current_mask_pixmap() if src_w is not None else None
        if pm is None or pm.isNull():
            return
        buf = QBuffer()
        buf.open(QIODevice.OpenModeFlag.WriteOnly)
        ok = pm.save(buf, "PNG")
        raw = bytes(buf.data()) if ok else b""
        buf.close()
        if not raw:
            return
        self._embedded_hex = raw.hex()
        self._embedded_url = ""
        self._embedded_dirty = True
        self._maybe_restore_prev_auto_hidden(name)
        self._prev_linked_name = ""
        idx = self._find_source_index(("embedded", ""))
        if idx >= 0:
            self.cb_source.blockSignals(True)
            self.cb_source.setCurrentIndex(idx)
            self.cb_source.blockSignals(False)
        self.lbl_status.setText(tr("dialog.mask_embedded_copied", "Embedded a local copy of '{name}'.", name=name))
        self.lbl_status.setVisible(True)
        self._sync_ui_visibility()
        self._emit_and_live_preview()

    def _on_load_embedded(self):
        path, _ = file_dialog.get_open_file_name(
            self,
            tr("dialog.choose_image_file", "Choose image file"),
            _IMAGE_FILTER,
            hint=self._embedded_url,
        )
        if not path or not os.path.exists(path):
            return
        try:
            raw = Path(path).read_bytes()
        except OSError:
            return
        pm = QPixmap()
        if not pm.loadFromData(raw) or pm.isNull():
            return
        self._embedded_hex = raw.hex()
        self._embedded_url = path
        self._embedded_dirty = True
        self.lbl_status.setVisible(False)
        self._sync_ui_visibility()
        self._emit_and_live_preview()

    def _on_export_embedded(self):
        raw = None
        if self._embedded_hex:
            from gui.widget.image_widget import decode_embedded_image_bytes
            raw = decode_embedded_image_bytes(self._embedded_hex)
        elif self._embedded_url and os.path.exists(self._embedded_url):
            try:
                raw = Path(self._embedded_url).read_bytes()
            except OSError:
                raw = None
        if not raw:
            self.lbl_status.setText(tr("dialog.export_no_image", "No image to export"))
            self.lbl_status.setVisible(True)
            return
        ext = ImageDialogSheet.sniff_image_format(raw) or "png"
        target, _ = file_dialog.get_save_file_name(
            self,
            tr("dialog.export_image_title", "Export bitmap"),
            EXPORT_FILTERS,
            hint=f"mask.{ext}",
        )
        if not target:
            return
        if not os.path.splitext(target)[1]:
            target = f"{target}.{ext}"
        dest_ext = os.path.splitext(target)[1].lstrip(".").lower()
        try:
            if dest_ext in EXPORT_CONVERTIBLE and dest_ext != ext:
                pm = QPixmap()
                pm.loadFromData(raw)
                ok = pm.save(target, EXPORT_CONVERTIBLE[dest_ext].upper())
            else:
                Path(target).write_bytes(raw)
                ok = True
        except OSError:
            ok = False
        self.lbl_status.setText(
            tr("dialog.export_done", "Exported") if ok else tr("dialog.export_failed", "Export failed")
        )
        self.lbl_status.setVisible(True)

    def _on_clear_embedded(self):
        self._embedded_hex = ""
        self._embedded_url = ""
        self._embedded_dirty = True
        self.lbl_status.setVisible(False)
        self.cb_source.blockSignals(True)
        self.cb_source.setCurrentIndex(0)
        self.cb_source.blockSignals(False)
        self._sync_ui_visibility()
        self._emit_and_live_preview()

    def _on_option_changed(self, *_args):
        if self._loading:
            return
        self._sync_ui_visibility()
        self._emit_and_live_preview()

    # ------------------------------------------------------------------
    # Lifecycle: sheet_enter / load / save / cancel rollback
    # ------------------------------------------------------------------
    def sheet_enter(self) -> bool:
        self._populate_sources(preserve_data=self.selected_source())
        self._sync_ui_visibility()
        return True

    def showEvent(self, event):
        super().showEvent(event)
        self._refresh_preview()

    def on_dialog_rejected(self):
        """Restore visibility of any ImageWidget that was hidden/shown during live preview."""
        for src_w, (init_hidden, init_vis) in list(self._initial_source_hidden.items()):
            if src_w is None or sip.isdeleted(src_w):
                continue
            wm = getattr(src_w, "model", None)
            if wm is not None:
                if init_hidden is None:
                    wm.remove(ATTR_HIDDEN)
                else:
                    wm.put(ATTR_HIDDEN, init_hidden)
            if hasattr(src_w, "setVisible"):
                src_w.setVisible(init_vis)
        self._initial_source_hidden.clear()
        self._auto_hidden_sources.clear()

    def load_properties(self, model: WidgetModel):
        self._loading = True
        try:
            self._embedded_hex = str(model.get_string(ATTR_IMAGE_DATA, "") or "").strip()
            self._embedded_url = str(model.get_string(ATTR_IMAGE_URL, "") or "").strip()
            self._embedded_dirty = False
            spec = read_mask_spec(model)

            if spec.source:
                target = ("widget", spec.source)
            elif spec.has_embedded:
                target = ("embedded", "")
            else:
                target = ("none", "")
            self._populate_sources(preserve_data=target)
            kind, name = self.selected_source()
            self._prev_linked_name = name if kind == "widget" else ""

            # Mode
            m_idx = self.cb_mode.findData(spec.mode)
            self.cb_mode.setCurrentIndex(m_idx if m_idx >= 0 else 0)

            if self.cb_fit is not None:
                f_idx = self.cb_fit.findData(spec.fit)
                self.cb_fit.setCurrentIndex(f_idx if f_idx >= 0 else 0)
            if self.spin_thickness is not None:
                self.spin_thickness.setValue(int(round(spec.thickness)))
            if self.cb_angle is not None:
                a_idx = self.cb_angle.findData(spec.angle)
                self.cb_angle.setCurrentIndex(a_idx if a_idx >= 0 else 0)
            if self.cb_upright is not None:
                self.cb_upright.setChecked(spec.upright)

            self.cb_flip_h.setChecked(spec.flip_h)
            self.cb_flip_v.setChecked(spec.flip_v)
            self.cb_tint.setChecked(spec.tint)

            self._sync_ui_visibility()
        finally:
            self._loading = False

        active, mode, tint = self.current_mask_state()
        self.mask_state_changed.emit(active, mode, tint)

    def save_properties(self, model: WidgetModel):
        kind, name = self.selected_source()

        if kind == "none":
            for k in (
                ATTR_MASK_SOURCE,
                ATTR_MASK_MODE,
                ATTR_MASK_FIT,
                ATTR_MASK_THICKNESS,
                ATTR_MASK_ANGLE,
                ATTR_MASK_UPRIGHT,
                ATTR_MASK_TINT,
                ATTR_IMAGE_DATA,
                ATTR_IMAGE_URL,
                ATTR_IMAGE_FLIP_H,
                ATTR_IMAGE_FLIP_V,
            ):
                if model.contains(k):
                    model.remove(k)
            return

        if kind in ("widget", "missing") and name:
            model.put(ATTR_MASK_SOURCE, name)
            model.remove(ATTR_IMAGE_DATA)
            model.remove(ATTR_IMAGE_URL)
        elif kind == "embedded":
            model.remove(ATTR_MASK_SOURCE)
            if self._embedded_dirty:
                if self._embedded_hex:
                    model.put(ATTR_IMAGE_DATA, self._embedded_hex)
                else:
                    model.remove(ATTR_IMAGE_DATA)
                if self._embedded_url:
                    model.put(ATTR_IMAGE_URL, self._embedded_url)
                else:
                    model.remove(ATTR_IMAGE_URL)

        mode = str(self.cb_mode.currentData() or MASK_MODE_REPLACE)
        if mode != MASK_MODE_REPLACE:
            model.put(ATTR_MASK_MODE, mode)
        elif model.contains(ATTR_MASK_MODE):
            model.remove(ATTR_MASK_MODE)

        if self._supports_segment:
            fit = str(self.cb_fit.currentData() or MASK_FIT_STRETCH)
            if fit != MASK_FIT_STRETCH:
                model.put(ATTR_MASK_FIT, fit)
            elif model.contains(ATTR_MASK_FIT):
                model.remove(ATTR_MASK_FIT)

            thick = float(self.spin_thickness.value())
            if thick > 0.0:
                model.put(ATTR_MASK_THICKNESS, thick)
            elif model.contains(ATTR_MASK_THICKNESS):
                model.remove(ATTR_MASK_THICKNESS)

            ang = int(self.cb_angle.currentData() or 0)
            if ang != 0:
                model.put(ATTR_MASK_ANGLE, ang)
            elif model.contains(ATTR_MASK_ANGLE):
                model.remove(ATTR_MASK_ANGLE)

            if self.cb_upright.isChecked():
                model.put(ATTR_MASK_UPRIGHT, 1)
            elif model.contains(ATTR_MASK_UPRIGHT):
                model.remove(ATTR_MASK_UPRIGHT)

        if self.cb_flip_h.isChecked():
            model.put(ATTR_IMAGE_FLIP_H, 1)
        elif model.contains(ATTR_IMAGE_FLIP_H):
            model.remove(ATTR_IMAGE_FLIP_H)

        if self.cb_flip_v.isChecked():
            model.put(ATTR_IMAGE_FLIP_V, 1)
        elif model.contains(ATTR_IMAGE_FLIP_V):
            model.remove(ATTR_IMAGE_FLIP_V)

        if self.cb_tint.isChecked():
            model.put(ATTR_MASK_TINT, 1)
        elif model.contains(ATTR_MASK_TINT):
            model.remove(ATTR_MASK_TINT)
