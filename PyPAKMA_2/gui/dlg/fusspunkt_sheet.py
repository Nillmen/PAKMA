"""
Ánh xạ từ FusspunktSheet.java và EndpunktSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Điểm đuôi/gốc (Vector tail / from) và Điểm ngọn (Vector tip / to) cho Vector, Arrow, Lò xo.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QGridLayout, QLabel, QLineEdit, QGroupBox
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    TAB_VECTOR_TAIL, TAB_VECTOR_TIP,
    LBL_COORD_X, LBL_COORD_Y,
    ATTR_START_X_TERM, ATTR_START_Y_TERM,
    ATTR_END_X_TERM, ATTR_END_Y_TERM,
    ATTR_FROM, ATTR_TO
)


class FusspunktSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Điểm đuôi / Gốc vector (Ánh xạ 1:1 từ FusspunktSheet.java).
    """
    def __init__(self, owner=None, title: str = TAB_VECTOR_TAIL, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(8, 8, 8, 8)
        self.main_layout.setSpacing(12)

        box_start = self.create_sub_panel(TAB_VECTOR_TAIL)
        grid = QGridLayout(box_start)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        lbl_x = QLabel(LBL_COORD_X, box_start)
        self.edit_x = QLineEdit(box_start)
        self.edit_x.setPlaceholderText("Số hoặc công thức (vd: 50, x0(t)...)")
        grid.addWidget(lbl_x, 0, 0)
        grid.addWidget(self.edit_x, 0, 1)

        lbl_y = QLabel(LBL_COORD_Y, box_start)
        self.edit_y = QLineEdit(box_start)
        self.edit_y.setPlaceholderText("Số hoặc công thức (vd: 100, y0(t)...)")
        grid.addWidget(lbl_y, 1, 0)
        grid.addWidget(self.edit_y, 1, 1)

        self.main_layout.addWidget(box_start)
        self.main_layout.addStretch()

    def load_properties(self, model: WidgetModel):
        xterm = model.get_string(ATTR_START_X_TERM, "")
        if xterm:
            self.edit_x.setText(xterm)
        else:
            pt_from = model.get_point(ATTR_FROM, (0.0, 0.0))
            self.edit_x.setText(str(pt_from[0]))

        yterm = model.get_string(ATTR_START_Y_TERM, "")
        if yterm:
            self.edit_y.setText(yterm)
        else:
            pt_from = model.get_point(ATTR_FROM, (0.0, 0.0))
            self.edit_y.setText(str(pt_from[1]))

    def save_properties(self, model: WidgetModel):
        tx = self.edit_x.text().strip()
        ty = self.edit_y.text().strip()

        # Tự động suy luận thông minh nếu người dùng nhập <ball>.getX và ô kia chỉ ghi "Y" hoặc "getY"
        import re
        mx = re.search(r"<([\w\s]+)>", tx)
        my = re.search(r"<([\w\s]+)>", ty)
        if mx and not my and ty.lower() in ("y", "gety", "gety()"):
            ty = f"<{mx.group(1).strip()}>.getY"
            self.edit_y.setText(ty)
        elif my and not mx and tx.lower() in ("x", "getx", "getx()"):
            tx = f"<{my.group(1).strip()}>.getX"
            self.edit_x.setText(tx)

        try:
            val_x = float(tx)
            is_num_x = True
        except ValueError:
            is_num_x = False

        try:
            val_y = float(ty)
            is_num_y = True
        except ValueError:
            is_num_y = False

        # Lưu số vào from point
        old_from = model.get_point(ATTR_FROM, (0.0, 0.0))
        resolved_x = val_x if is_num_x else self._resolve_coord(tx, True, model, old_from[0], companion=ty)
        resolved_y = val_y if is_num_y else self._resolve_coord(ty, False, model, old_from[1], companion=tx)
        model.set_point(ATTR_FROM, resolved_x, resolved_y)

        # Lưu công thức nếu có
        if not is_num_x and tx:
            model.put(ATTR_START_X_TERM, tx)
        else:
            model.remove(ATTR_START_X_TERM)

        if not is_num_y and ty:
            model.put(ATTR_START_Y_TERM, ty)
        else:
            model.remove(ATTR_START_Y_TERM)

    def _resolve_coord(self, term: str, is_x: bool, model: WidgetModel, fallback: float, companion: str = "") -> float:
        """Giải mã tọa độ thiết kế từ biểu thức tham chiếu đối tượng (vd: <ball>.getX())."""
        if not term:
            return fallback
        try:
            return float(term)
        except ValueError:
            pass

        import re
        m = re.search(r"<([\w\s]+)>", term)
        target_name = m.group(1).strip() if m else None
        if not target_name and companion:
            cm = re.search(r"<([\w\s]+)>", companion)
            if cm:
                target_name = cm.group(1).strip()

        if not target_name:
            return fallback

        # 1. Tra cứu trực tiếp trên Canvas Scene
        scene = None
        if hasattr(self, "owner") and self.owner:
            scene = getattr(self.owner, "scene", None)
            if not scene and hasattr(self.owner, "widget") and self.owner.widget:
                scene = getattr(self.owner.widget, "scene", lambda: None)()
            if not scene and hasattr(self.owner, "parent") and self.owner.parent():
                p = self.owner.parent()
                if hasattr(p, "scene") and callable(p.scene):
                    scene = p.scene()
                elif hasattr(p, "canvas_scene"):
                    scene = p.canvas_scene

        if scene:
            # 1a. Tra cứu chính xác theo tên trên Canvas Scene
            for it in scene.items():
                it_name = getattr(it, "name", "").strip().lower()
                model_name = getattr(it.model, "name", "").strip().lower() if hasattr(it, "model") and it.model else ""
                if it_name == target_name.lower() or model_name == target_name.lower():
                    if hasattr(it, "rect") and hasattr(it, "mapToScene"):
                        pt = it.mapToScene(it.rect().center())
                        return float(pt.x() if is_x else pt.y())
                    return float(it.scenePos().x() if is_x else it.scenePos().y())

            # 1b. Dự phòng thông minh: nếu tìm "ball", "bong", "oval"... tự động liên kết với OvalWidget trên Scene
            if target_name.lower() in ("ball", "circle", "oval", "sphere", "bong", "quabong", "qua_bong", "qua_cau"):
                for it in scene.items():
                    cname = it.__class__.__name__
                    it_name = getattr(it, "name", "").strip().lower()
                    if cname == "OvalWidget" or it_name.startswith("oval"):
                        if hasattr(it, "rect") and hasattr(it, "mapToScene"):
                            pt = it.mapToScene(it.rect().center())
                            return float(pt.x() if is_x else pt.y())
                        return float(it.scenePos().x() if is_x else it.scenePos().y())

            # 1c. Dự phòng nếu chỉ có duy nhất 1 đối tượng khác trên Scene
            from gui.widget.widget import Widget
            other_widgets = [
                it for it in scene.items()
                if isinstance(it, Widget)
                and it != getattr(self, "owner", None)
                and it != getattr(getattr(self, "owner", None), "widget", None)
                and not getattr(it, "_is_handle", False)
                and not getattr(it, "_is_modifier", False)
                and it.__class__.__name__ not in ("ResizeHandle", "RotateModifier", "ArrowWidgetModifier")
            ]
            if len(other_widgets) == 1:
                it = other_widgets[0]
                if hasattr(it, "rect") and hasattr(it, "mapToScene"):
                    pt = it.mapToScene(it.rect().center())
                    return float(pt.x() if is_x else pt.y())
                return float(it.scenePos().x() if is_x else it.scenePos().y())

        # 2. Tra cứu trên doc.animation_elements và doc.get(target_name)
        doc = getattr(model, "doc", None)
        if not doc and hasattr(self, "owner") and self.owner:
            doc = getattr(self.owner, "doc", None)
            if not doc and hasattr(self.owner, "widget") and self.owner.widget:
                doc = getattr(self.owner.widget, "doc", None)

        if doc:
            for elem in getattr(doc, "animation_elements", []):
                e_name = (elem.get("name") or elem.get("__NAME__", "")).strip().lower()
                c_name = elem.get("__CLASS__", "")
                is_match = (e_name == target_name.lower())
                if not is_match and target_name.lower() in ("ball", "circle", "oval", "sphere", "bong", "quabong"):
                    is_match = e_name.startswith("oval") or "oval" in c_name.lower()

                if is_match:
                    x = float(elem.get("x", 0.0) or 0.0)
                    y = float(elem.get("y", 0.0) or 0.0)
                    w = float(elem.get("width", 0.0) or 0.0)
                    h = float(elem.get("height", 0.0) or 0.0)
                    if is_x:
                        return x + w / 2.0
                    else:
                        return y + h / 2.0

            twm = doc.get(target_name)
            if twm:
                tx = twm.get("x", None)
                ty = twm.get("y", None)
                tw = float(twm.get("width", 0.0) or 0.0)
                th = float(twm.get("height", 0.0) or 0.0)
                if is_x and tx is not None:
                    return float(tx) + tw / 2.0
                elif not is_x and ty is not None:
                    return float(ty) + th / 2.0
                pt_from = twm.get_point(ATTR_FROM, None)
                if pt_from:
                    return float(pt_from[0] if is_x else pt_from[1])

        return fallback


from gui.dlg.endpunkt_sheet import EndpunktSheet

__all__ = ["FusspunktSheet", "EndpunktSheet"]
