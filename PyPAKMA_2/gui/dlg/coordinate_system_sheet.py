"""
Anh xa tu CoordinateSystemSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab chon he toa do (CoordinateWidget / GraphWidget scale) de gan widget dang so.
Mac dinh "Screen coordinates" = khong gan he toa do nao (he man hinh).
"""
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

    def __init__(self, owner=None, title: str = TAB_COORDINATE_SYSTEM, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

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
        v.addWidget(QLabel(tr('dialog.coordsys_hint', "Coordinate system used to interpret this widget's position:"), box))
        v.addWidget(self.cb_coord)

        layout.addWidget(box)
        layout.addStretch()

        self._populate_items()

    # ------------------------------------------------------------------
    # Populate
    # ------------------------------------------------------------------
    @staticmethod
    def _num_scales(wm) -> int:
        """So thang do cua mot GraphWidget theo model (0 neu khong phai do thi)."""
        try:
            return max(0, int(wm.get(ATTR_NUM_SCALES, 0) or 0))
        except (TypeError, ValueError):
            return 0

    def _collect_coordinate_systems(self):
        """Tra ve [(ten, so_scale)] cua moi he toa do dang co trong file.

        Nguon UU TIEN la Scene: vat vua ve ma CHUA luu chi ton tai o do (ban
        Java doc thang Document duoc vi WidgetModel cua no luon nam trong
        Document; PyPAKMA lai tach vat Animation ra doc.animation_elements).
        Sau Scene moi den du lieu file: animation_elements + model.widgets.
        Ten lay theo dinh danh (name), KHONG phai nhan hien thi - dung ten nay
        duoc luu vao ATTR_COORDSYS va duoc toa do luc chay tra cuu.
        """
        found = {}

        def add(name, num_scales):
            key = str(name or "").strip()
            if not key or key.lower() in found:
                return
            found[key.lower()] = (key, int(num_scales or 0))

        scene = getattr(self.get_owner(), "scene", None)
        if scene is not None:
            try:
                items = scene.items()
            except (RuntimeError, AttributeError):
                items = []
            for it in items:
                wm = getattr(it, "model", None)
                if wm is None:
                    continue
                cls_name = type(it).__name__
                if "CoordinateWidget" in cls_name:
                    add(getattr(it, "name", "") or getattr(wm, "name", ""), 0)
                elif "GraphWidget" in cls_name:
                    scales = getattr(it, "scales", None)
                    count = len(scales) if scales is not None else self._num_scales(wm)
                    add(getattr(it, "name", "") or getattr(wm, "name", ""), count)

        doc = self.get_document()
        if doc is not None:
            elements = getattr(doc, "animation_elements", None) or []
            for elem in elements:
                if not isinstance(elem, dict):
                    continue
                cls_name = str(elem.get("__CLASS__") or elem.get("className") or "")
                name = elem.get("name") or elem.get("__NAME__") or ""
                if "CoordinateWidget" in cls_name:
                    add(name, 0)
                elif "GraphWidget" in cls_name:
                    try:
                        count = int(elem.get(ATTR_NUM_SCALES, 0) or 0)
                    except (TypeError, ValueError):
                        count = 0
                    add(name, count)
            model = getattr(doc, "model", None)
            for name, wm in (getattr(model, "widgets", None) or {}).items():
                if wm is None:
                    continue
                cls_name = str(getattr(wm, "widget_type", "") or wm.get("__CLASS__", "") or "")
                if "CoordinateWidget" in cls_name:
                    add(name, 0)
                elif "GraphWidget" in cls_name:
                    add(name, self._num_scales(wm))

        return sorted(found.values(), key=lambda item: item[0].lower())

    def _populate_items(self):
        """Rebuild danh sach combo: Screen coordinates + ten moi truc (Axes) + moi
        thang do cua do thi (GraphWidget) dang co trong file."""
        prev = self.cb_coord.currentText()
        self.cb_coord.blockSignals(True)
        self.cb_coord.clear()
        self.cb_coord.addItem(LBL_SCREEN_COORDS)

        for name, num_scales in self._collect_coordinate_systems():
            if num_scales <= 0:
                self.cb_coord.addItem(name)
            else:
                for i in range(num_scales):
                    self.cb_coord.addItem(f"{name}{_SCALE_SEP}{i}")

        if prev:
            idx = self.cb_coord.findText(prev)
            if idx >= 0:
                self.cb_coord.setCurrentIndex(idx)
        self.cb_coord.blockSignals(False)

    def sheet_enter(self) -> bool:
        """Lam tuong khi mo tab: widget co the bi them/xoa tu lan nap truoc do."""
        self._populate_items()
        return True

    # ------------------------------------------------------------------
    # Load / Save
    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        self._populate_items()
        cs = model.get_string(ATTR_COORDSYS, "") or ""
        try:
            idx = int(model.get(ATTR_COORDSYS_IDX, -1))
        except (TypeError, ValueError):
            idx = -1
        target = LBL_SCREEN_COORDS if not cs else (f"{cs}{_SCALE_SEP}{idx}" if idx >= 0 else cs)
        i = self.cb_coord.findText(target)
        if i < 0 and cs:
            i = self.cb_coord.findText(cs)
        self.cb_coord.setCurrentIndex(i if i >= 0 else 0)

    def save_properties(self, model: WidgetModel):
        sel = self.cb_coord.currentText()
        if not sel or sel == LBL_SCREEN_COORDS:
            model.remove(ATTR_COORDSYS)
            model.remove(ATTR_COORDSYS_IDX)
            return
        # Parse "name:ScaleN" -> (name, N)
        pos = sel.rfind(_SCALE_SEP)
        if pos > 0:
            tail = sel[pos + len(_SCALE_SEP):]
            try:
                scale_idx = int(tail)
                model.put(ATTR_COORDSYS_IDX, scale_idx)
                model.put(ATTR_COORDSYS, sel[:pos])
                return
            except ValueError:
                pass
        model.remove(ATTR_COORDSYS_IDX)
        model.put(ATTR_COORDSYS, sel)
