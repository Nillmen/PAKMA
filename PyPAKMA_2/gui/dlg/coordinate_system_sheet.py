"""
Anh xa tu CoordinateSystemSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab chon he toa do (CoordinateWidget / GraphWidget scale) de gan widget dang so.
Mac dinh "Screen coordinates" = khong gan he toa do nao (he man hinh).
"""
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QVBoxLayout, QComboBox, QLabel
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    TAB_COORDINATE_SYSTEM, LBL_SCREEN_COORDS, GRP_ATTACHED_COORDSYS,
    ATTR_COORDSYS, ATTR_COORDSYS_IDX, ATTR_NUM_SCALES,
)
from util.i18n import tr


_SCALE_SEP = ":Scale"


class CoordinateSystemSheet(PropertyDialogSheet):
    """
    Tab he toa do (anh xa 1:1 tu CoordinateSystemSheet.java).
    Liet ke "Screen coordinates" + ten moi CoordinateWidget trong scene
    + ten GraphWidget:Scale{i} (moi scale cua do thi).
    """

    coordsys_changed = pyqtSignal(str, int)

    def __init__(self, owner=None, title: str = TAB_COORDINATE_SYSTEM, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)
        self._missing_entry = None
        self._missing_index = -1

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        box = self.create_sub_panel(tr('dialog.grp_attached_coordsys', GRP_ATTACHED_COORDSYS))
        v = QVBoxLayout(box)
        v.setContentsMargins(12, 16, 12, 12)
        v.setSpacing(6)

        self.cb_coord = QComboBox(box)
        self.cb_coord.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.cb_coord.setMinimumContentsLength(12)
        self.cb_coord.setMaximumHeight(28)
        self.cb_coord.currentIndexChanged.connect(self._on_combo_changed)
        v.addWidget(QLabel(tr('dialog.coordsys_hint', "Coordinate system used to interpret this widget's position:"), box))
        v.addWidget(self.cb_coord)

        self._lbl_missing = QLabel("", box)
        self._lbl_missing.setObjectName("coordsysMissingHint")
        self._lbl_missing.setWordWrap(True)
        self._lbl_missing.setVisible(False)
        v.addWidget(self._lbl_missing)

        lbl_keep = QLabel(
            tr(
                'dialog.coordsys_hint_keep_pos',
                "Switching keeps the widget in place on screen; static numbers convert automatically and formulas evaluate in the selected system.",
            ),
            box,
        )
        lbl_keep.setObjectName("pointPolyDesc")
        lbl_keep.setWordWrap(True)
        v.addWidget(lbl_keep)

        layout.addWidget(box)
        layout.addStretch()

        self._populate_items()

    # ------------------------------------------------------------------
    # Populate & Selection
    # ------------------------------------------------------------------
    @staticmethod
    def _num_scales(wm) -> int:
        """So thang do cua mot GraphWidget theo model (0 neu khong phai do thi)."""
        try:
            return max(0, int(wm.get(ATTR_NUM_SCALES, 0) or 0))
        except (TypeError, ValueError):
            return 0

    def selected_coordsys(self) -> tuple[str, int]:
        """Tra ve (cs_name, scale_idx) dang chon; ('', -1) la Screen coordinates."""
        data = self.cb_coord.currentData()
        if isinstance(data, tuple) and len(data) == 2:
            return (str(data[0] or ""), int(data[1]))
        return ("", -1)

    def _on_combo_changed(self, index: int):
        is_missing = (self._missing_index >= 0 and index == self._missing_index)
        self._lbl_missing.setVisible(is_missing)
        cs, idx = self.selected_coordsys()
        self.coordsys_changed.emit(cs, idx)

    def _collect_coordinate_systems(self):
        """Tra ve [(ten, is_graph, so_scale)] cua moi he toa do dang co.

        Khi Scene co san: CHI lay tu scene.items() (khong tron widget da xoa
        con nam trong doc.animation_elements) va loai tru chinh owner.widget.
        Khi khong co Scene (mo tu file / test doc lap): doc tu doc.
        """
        found = {}
        owner = self.get_owner()
        owner_widget = getattr(owner, "widget", None) if owner is not None else None
        owner_name = ""
        if owner_widget is not None:
            owner_name = str(
                getattr(owner_widget, "name", "")
                or getattr(getattr(owner_widget, "model", None), "name", "")
                or ""
            ).strip().lower()

        def add(name, is_graph: bool, num_scales: int):
            key = str(name or "").strip()
            if not key or key.lower() in found:
                return
            if is_graph:
                found[key.lower()] = (key, True, max(1, int(num_scales or 0)))
            else:
                found[key.lower()] = (key, False, 0)

        scene = getattr(owner, "scene", None) if owner is not None else None
        if scene is None and owner_widget is not None and hasattr(owner_widget, "scene"):
            try:
                scene = owner_widget.scene()
            except (RuntimeError, AttributeError):
                scene = None

        if scene is not None:
            try:
                items = scene.items()
            except (RuntimeError, AttributeError):
                items = []
            for it in items:
                if owner_widget is not None and it is owner_widget:
                    continue
                wm = getattr(it, "model", None)
                if wm is None:
                    continue
                cls_name = type(it).__name__
                if "CoordinateWidget" in cls_name:
                    add(getattr(it, "name", "") or getattr(wm, "name", ""), False, 0)
                elif "GraphWidget" in cls_name:
                    scales = getattr(it, "scales", None)
                    count = len(scales) if scales is not None else self._num_scales(wm)
                    add(getattr(it, "name", "") or getattr(wm, "name", ""), True, count)
            return sorted(found.values(), key=lambda item: item[0].lower())

        doc = self.get_document()
        if doc is not None:
            elements = getattr(doc, "animation_elements", None) or []
            for elem in elements:
                if not isinstance(elem, dict):
                    continue
                cls_name = str(elem.get("__CLASS__") or elem.get("className") or "")
                name = str(elem.get("name") or elem.get("__NAME__") or "").strip()
                if owner_name and name.lower() == owner_name:
                    continue
                if "CoordinateWidget" in cls_name:
                    add(name, False, 0)
                elif "GraphWidget" in cls_name:
                    try:
                        count = int(elem.get(ATTR_NUM_SCALES, 0) or 0)
                    except (TypeError, ValueError):
                        count = 0
                    add(name, True, count)
            model = getattr(doc, "model", None)
            for name, wm in (getattr(model, "widgets", None) or {}).items():
                if wm is None:
                    continue
                if owner_name and str(name or "").strip().lower() == owner_name:
                    continue
                cls_name = str(getattr(wm, "widget_type", "") or wm.get("__CLASS__", "") or "")
                if "CoordinateWidget" in cls_name:
                    add(name, False, 0)
                elif "GraphWidget" in cls_name:
                    add(name, True, self._num_scales(wm))

        return sorted(found.values(), key=lambda item: item[0].lower())

    def _find_data_index(self, cs_name: str, scale_idx: int) -> int:
        low = str(cs_name or "").strip().lower()
        for i in range(self.cb_coord.count()):
            data = self.cb_coord.itemData(i)
            if isinstance(data, tuple) and len(data) == 2:
                if str(data[0] or "").strip().lower() == low and int(data[1]) == int(scale_idx):
                    return i
        return -1

    def _populate_items(self):
        """Rebuild danh sach combo: Screen coordinates + ten moi truc (Axes) + moi
        thang do cua do thi (GraphWidget) dang co trong file."""
        prev_data = self.cb_coord.currentData()
        was_missing = (self._missing_index >= 0 and self.cb_coord.currentIndex() == self._missing_index)
        saved_missing = self._missing_entry if was_missing else None

        self.cb_coord.blockSignals(True)
        self.cb_coord.clear()
        self._missing_index = -1
        self.cb_coord.addItem(tr("dialog.screen_coords", LBL_SCREEN_COORDS), ("", -1))

        for name, is_graph, num_scales in self._collect_coordinate_systems():
            if not is_graph:
                self.cb_coord.addItem(name, (name, -1))
            else:
                for i in range(num_scales):
                    self.cb_coord.addItem(f"{name}{_SCALE_SEP}{i}", (name, i))

        restored = -1
        if isinstance(prev_data, tuple) and len(prev_data) == 2:
            restored = self._find_data_index(prev_data[0], prev_data[1])
            if restored < 0 and saved_missing is not None:
                disp, mdata = saved_missing
                self.cb_coord.addItem(disp, mdata)
                self._missing_index = self.cb_coord.count() - 1
                self._missing_entry = saved_missing
                restored = self._missing_index
        self.cb_coord.setCurrentIndex(restored if restored >= 0 else 0)
        self.cb_coord.blockSignals(False)
        self._lbl_missing.setVisible(self._missing_index >= 0 and self.cb_coord.currentIndex() == self._missing_index)

    def sheet_enter(self) -> bool:
        """Lam tuoi khi mo tab: widget co the bi them/xoa tu lan nap truoc do."""
        self._populate_items()
        return True

    # ------------------------------------------------------------------
    # Load / Save
    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        self._missing_entry = None
        self._missing_index = -1
        self._populate_items()
        cs = (model.get_string(ATTR_COORDSYS, "") or model.get_string("coordSys", "") or "").strip()
        raw_idx = model.get(ATTR_COORDSYS_IDX, None)
        try:
            idx = int(raw_idx) if raw_idx is not None else -1
        except (TypeError, ValueError):
            idx = -1

        self.cb_coord.blockSignals(True)
        if not cs:
            self.cb_coord.setCurrentIndex(0)
            self._lbl_missing.setText("")
            self._lbl_missing.setVisible(False)
        else:
            match = self._find_data_index(cs, idx)
            if match < 0 and idx < 0:
                # GraphWidget thieu coordsysidx (vd transe5.pap) -> tu chon Scale0
                match = self._find_data_index(cs, 0)
            if match < 0 and idx >= 0:
                match = self._find_data_index(cs, -1)
            if match >= 0:
                self.cb_coord.setCurrentIndex(match)
                self._lbl_missing.setText("")
                self._lbl_missing.setVisible(False)
            else:
                base_lbl = f"{cs}{_SCALE_SEP}{idx}" if idx >= 0 else cs
                disp = tr("dialog.coordsys_missing", "{name} (missing)", name=base_lbl)
                self.cb_coord.addItem(disp, (cs, idx))
                self._missing_index = self.cb_coord.count() - 1
                self._missing_entry = (disp, (cs, idx))
                self.cb_coord.setCurrentIndex(self._missing_index)
                self._lbl_missing.setText(disp)
                self._lbl_missing.setVisible(True)
        self.cb_coord.blockSignals(False)

    def save_properties(self, model: WidgetModel):
        cs, idx = self.selected_coordsys()
        if model.contains("coordSys"):
            model.remove("coordSys")
        if not cs:
            model.remove(ATTR_COORDSYS)
            model.remove(ATTR_COORDSYS_IDX)
            return
        if idx >= 0:
            model.put(ATTR_COORDSYS_IDX, idx)
        else:
            model.remove(ATTR_COORDSYS_IDX)
        model.put(ATTR_COORDSYS, cs)
