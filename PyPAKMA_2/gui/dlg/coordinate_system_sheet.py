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
        self.cb_coord.setMaximumHeight(28)
        v.addWidget(QLabel(tr('dialog.coordsys_hint', "Coordinate system used to interpret this widget's position:"), box))
        v.addWidget(self.cb_coord)

        layout.addWidget(box)
        layout.addStretch()

        self._populate_items()

    # ------------------------------------------------------------------
    # Populate
    # ------------------------------------------------------------------
    def _populate_items(self):
        """Rebuild danh sach combo: Screen coordinates + CoordinateWidget names + GraphWidget:ScaleN."""
        prev = self.cb_coord.currentText()
        self.cb_coord.blockSignals(True)
        self.cb_coord.clear()
        self.cb_coord.addItem(LBL_SCREEN_COORDS)

        doc = self.get_document()
        if doc and hasattr(doc, "model") and doc.model:
            for name, wm in doc.model.widgets.items():
                cls_name = str(getattr(wm, "widget_type", "") or wm.get("__CLASS__", "") or "")
                display_name = getattr(wm, "display_name", "") or wm.get("__NAME__") or name
                if "CoordinateWidget" in cls_name:
                    self.cb_coord.addItem(str(display_name))
                elif "GraphWidget" in cls_name:
                    try:
                        num_scales = int(wm.get(ATTR_NUM_SCALES, 0) or 0)
                    except (TypeError, ValueError):
                        num_scales = 0
                    for i in range(num_scales):
                        self.cb_coord.addItem(f"{display_name}{_SCALE_SEP}{i}")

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
