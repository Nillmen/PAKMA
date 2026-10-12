"""
Ánh xạ 1:1 từ FusspunktSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Điểm đuôi/gốc (Vector tail / from) cho Vector, Arrow, Lò xo.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit, QGroupBox, QComboBox,
    QRadioButton, QButtonGroup
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.formula_line_edit import FormulaLineEdit
from gui.input.number_line_edit import is_pure_number
from model.widget_model import WidgetModel
from util.i18n import tr
from util.constants import (
    TAB_VECTOR_TAIL, TAB_VECTOR_TIP,
    LBL_COORD_X, LBL_COORD_Y,
    ATTR_START_X_TERM, ATTR_START_Y_TERM,
    ATTR_END_X_TERM, ATTR_END_Y_TERM,
    ATTR_FROM, ATTR_TO, ATTR_BREADTH,
    ATTR_ATTACH_MODE_START, ATTACH_MODE_ELASTIC, ATTACH_MODE_TETHER,
    ATTR_ATTACH_TARGET_START, ATTR_ATTACH_ANCHOR_START
)


class FusspunktSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Điểm đuôi / Gốc vector (Ánh xạ 1:1 từ FusspunktSheet.java).
    Hỗ trợ Dropdown gắn trực tiếp vào vật thể (Attach to Object) và nhập tọa độ thủ công.
    """
    def __init__(self, owner=None, title: str = TAB_VECTOR_TAIL, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(8, 8, 8, 8)
        self.main_layout.setSpacing(12)

        # 1. Khung Gắn vào đối tượng (Attach to Object) - Trực quan không cần gõ code
        box_attach = self.create_sub_panel(tr("sheets.attach_box", "Attach to Object"))
        grid_attach = QGridLayout(box_attach)
        grid_attach.setContentsMargins(12, 14, 12, 10)
        grid_attach.setHorizontalSpacing(10)
        grid_attach.setVerticalSpacing(8)

        lbl_target = QLabel(tr("sheets.target_object", "Target Object"), box_attach)
        self.combo_target = QComboBox(box_attach)
        self.combo_target.setMinimumHeight(26)
        grid_attach.addWidget(lbl_target, 0, 0)
        grid_attach.addWidget(self.combo_target, 0, 1)

        lbl_anchor = QLabel(tr("sheets.anchor_point", "Anchor Point"), box_attach)
        self.combo_anchor = QComboBox(box_attach)
        self.combo_anchor.setMinimumHeight(26)
        # Phan tach hien thi (tr()) va gia tri (data) de logic doc neo khong phu thuoc chuoi dich.
        for anchor_val, anchor_key, anchor_default in [
            ("center", "sheets.anchor_center", "Center"),
            ("top", "sheets.anchor_top", "Top"),
            ("bottom", "sheets.anchor_bottom", "Bottom"),
            ("left", "sheets.anchor_left", "Left"),
            ("right", "sheets.anchor_right", "Right"),
        ]:
            self.combo_anchor.addItem(tr(anchor_key, anchor_default), anchor_val)
        grid_attach.addWidget(lbl_anchor, 1, 0)
        grid_attach.addWidget(self.combo_anchor, 1, 1)

        lbl_mode = QLabel(tr("sheets.attach_mode", "Attach Mode"), box_attach)
        h_attach_mode = QHBoxLayout()
        h_attach_mode.setSpacing(12)
        self.rb_mode_elastic = QRadioButton("🔗 " + tr("sheets.rb_dynamic_stretch", "Dynamic Stretch"), box_attach)
        self.rb_mode_elastic.setToolTip(tr("sheets.rb_elastic_tip", "Tip stretches and stays attached to the object's anchor as it moves"))
        self.rb_mode_elastic.setChecked(True)

        self.rb_mode_tether = QRadioButton("📍 " + tr("sheets.rb_dashed_tether", "Dashed Tether"), box_attach)
        self.rb_mode_tether.setToolTip(tr("sheets.rb_tether_tip", "Keeps an independent position and shows a dashed tether line to the object"))

        self.attach_mode_group = QButtonGroup(self)
        self.attach_mode_group.addButton(self.rb_mode_elastic, 0)
        self.attach_mode_group.addButton(self.rb_mode_tether, 1)

        h_attach_mode.addWidget(self.rb_mode_elastic)
        h_attach_mode.addWidget(self.rb_mode_tether)
        h_attach_mode.addStretch()

        grid_attach.addWidget(lbl_mode, 2, 0)
        grid_attach.addLayout(h_attach_mode, 2, 1)

        self.lbl_attach_status = QLabel(tr("sheets.status_manual", "Enter coordinates manually below"), box_attach)
        self.lbl_attach_status.setObjectName("attachStatusLabel")
        grid_attach.addWidget(self.lbl_attach_status, 3, 0, 1, 2)

        self.combo_target.currentIndexChanged.connect(self._on_target_changed)
        self.combo_anchor.currentIndexChanged.connect(self._on_anchor_changed)

        self.main_layout.addWidget(box_attach)

        # 2. Khung Tọa độ chi tiết (Coordinates / Terms)
        box_start = self.create_sub_panel(tr('dialog.vector_tail', TAB_VECTOR_TAIL))
        grid = QGridLayout(box_start)
        grid.setContentsMargins(12, 14, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        lbl_x = QLabel(tr('dialog.coord_x', LBL_COORD_X), box_start)
        self.edit_x = FormulaLineEdit(box_start, scope="animation")
        self.edit_x.setPlaceholderText(tr("formula.placeholder_num_or_formula", "Number or formula (e.g. {example})", example="50, x0(t)..."))
        grid.addWidget(lbl_x, 0, 0)
        grid.addWidget(self.edit_x, 0, 1)

        lbl_y = QLabel(tr('dialog.coord_y', LBL_COORD_Y), box_start)
        self.edit_y = FormulaLineEdit(box_start, scope="animation")
        self.edit_y.setPlaceholderText(tr("formula.placeholder_num_or_formula", "Number or formula (e.g. {example})", example="100, y0(t)..."))
        grid.addWidget(lbl_y, 1, 0)
        grid.addWidget(self.edit_y, 1, 1)

        self.lbl_breadth = QLabel(tr("sheets.width", "Width"), box_start)
        self.edit_breadth_tail = FormulaLineEdit(box_start, scope="animation")
        self.edit_breadth_tail.setPlaceholderText(tr("sheets.ph_width_tail", "Arrow width (e.g. 23)"))
        self.edit_breadth = self.edit_breadth_tail
        grid.addWidget(self.lbl_breadth, 2, 0)
        grid.addWidget(self.edit_breadth_tail, 2, 1)

        self.main_layout.addWidget(box_start)
        self.main_layout.addStretch()

        # Đăng ký ô nhập để bật Input Assistant (khớp PropertyDialogSheetIA.java)
        self.register_input_target(self.edit_x)
        self.register_input_target(self.edit_y)
        self.register_input_target(self.edit_breadth_tail)

    def _populate_target_combo(self):
        """Liệt kê danh sách các Widget khác trên Canvas Scene để người dùng chọn gắn vào."""
        self.combo_target.blockSignals(True)
        self.combo_target.clear()
        self.combo_target.addItem(tr("sheets.target_none", "-- None (Manual Coordinates) --"), None)

        scene = None
        owner = getattr(self, "owner", None)
        if owner:
            scene = getattr(owner, "scene", None)
            if callable(scene):
                scene = scene()
            if not scene and hasattr(owner, "widget") and owner.widget:
                scene = getattr(owner.widget, "scene", lambda: None)
                if callable(scene):
                    scene = scene()
            if not scene and hasattr(owner, "parent") and owner.parent():
                p = owner.parent()
                if hasattr(p, "scene") and callable(p.scene):
                    scene = p.scene()
                elif hasattr(p, "canvas_scene"):
                    scene = p.canvas_scene

        curr_widget = getattr(owner, "widget", None) if owner else None
        if curr_widget is None and owner and hasattr(owner, "model"):
            curr_widget = getattr(owner, "parent", None)

        if scene:
            from gui.widget.widget import Widget
            for it in scene.items():
                if isinstance(it, Widget) and it != curr_widget:
                    if getattr(it, "_is_handle", False) or getattr(it, "_is_modifier", False):
                        continue
                    if it.__class__.__name__ in ("ResizeHandle", "RotateModifier", "ArrowWidgetModifier"):
                        continue
                    w_name = getattr(it, "name", "")
                    c_name = it.__class__.__name__.replace("Widget", "")
                    label_text = f"🎯 {w_name} ({c_name})" if w_name else f"🎯 {c_name}"
                    self.combo_target.addItem(label_text, w_name)

        self.combo_target.blockSignals(False)

    def _on_target_changed(self, index: int):
        target_name = self.combo_target.currentData()
        if not target_name:
            self.lbl_attach_status.setText(tr("sheets.status_manual", "Enter coordinates manually below"))
            self.lbl_attach_status.setProperty("status", "neutral")
            self.lbl_attach_status.style().polish(self.lbl_attach_status)
            return

        self._apply_anchor_to_edits(target_name)

    def _on_anchor_changed(self, index: int):
        target_name = self.combo_target.currentData()
        if target_name:
            self._apply_anchor_to_edits(target_name)

    def _apply_anchor_to_edits(self, target_name: str):
        anchor = self.combo_anchor.currentData()
        prefix = f"<{target_name}>" if (" " in target_name or not target_name.isidentifier()) else target_name
        if anchor == "center":
            method_x = "x"
            method_y = "y"
        elif anchor == "top":
            method_x = "x"
            method_y = "top"
        elif anchor == "bottom":
            method_x = "x"
            method_y = "bottom"
        elif anchor == "left":
            method_x = "left"
            method_y = "y"
        elif anchor == "right":
            method_x = "right"
            method_y = "y"
        else:
            method_x = "x"
            method_y = "y"

        self.edit_x.setText(f"{prefix}.{method_x}")
        self.edit_y.setText(f"{prefix}.{method_y}")
        self.lbl_attach_status.setText(tr("sheets.status_connected", "✓ Attached to {target} ({anchor})", target=target_name, anchor=self.combo_anchor.currentText()))
        self.lbl_attach_status.setProperty("status", "connected")
        self.lbl_attach_status.style().polish(self.lbl_attach_status)

    def load_properties(self, model: WidgetModel):
        # Pha lại danh sách biến gợi ý theo scope animation (exported + model vars).
        exported_vars = self.get_exported_variables()
        all_vars = self.get_all_model_variables()
        for _edit in (self.edit_x, self.edit_y, self.edit_breadth_tail):
            _edit.set_allowed_variables(exported_vars, model_variables=all_vars)
        self._populate_target_combo()

        # Điểm FROM luôn được kéo thả trên canvas đồng bộ (set_endpoints/itemChange):
        # term chỉ là số literal (legacy .pap) KHÔNG được tin bằng điểm hiện hành,
        # ưu tiên điểm để tránh tọa độ giật ngược khi OK. Term công thức thật giữ nguyên.
        pt_from = model.get_point(ATTR_FROM, (0.0, 0.0))
        xterm = model.get_string(ATTR_START_X_TERM, "")
        if xterm and not is_pure_number(xterm):
            self.edit_x.setText(xterm)
        else:
            self.edit_x.setText(str(pt_from[0]))

        yterm = model.get_string(ATTR_START_Y_TERM, "")
        if yterm and not is_pure_number(yterm):
            self.edit_y.setText(yterm)
        else:
            self.edit_y.setText(str(pt_from[1]))

        # Nạp chế độ gắn mút (Attach Mode)
        attach_mode = model.get_string(ATTR_ATTACH_MODE_START, ATTACH_MODE_ELASTIC)
        if attach_mode == ATTACH_MODE_TETHER:
            self.rb_mode_tether.setChecked(True)
        else:
            self.rb_mode_elastic.setChecked(True)

        # Tự động chọn đối tượng trong dropdown nếu xterm/yterm có chứa <target> hoặc target.x
        matched = False
        import re
        term_to_check = f"{xterm} {yterm}"
        m = re.search(r"<([\w\s]+)>", term_to_check)
        if not m:
            m = re.search(r"\b([a-zA-Z_]\w*)\.(get[a-zA-Z0-9_]*|[xywh]|width|height|pos|center|top|bottom|left|right)\b", term_to_check)
        if m:
            target_name = m.group(1).strip()
            for idx in range(1, self.combo_target.count()):
                item_data = str(self.combo_target.itemData(idx) or "")
                if item_data.lower() == target_name.lower():
                    self.combo_target.blockSignals(True)
                    self.combo_target.setCurrentIndex(idx)
                    self.combo_target.blockSignals(False)
                    self.lbl_attach_status.setText(tr("sheets.status_connected_simple", "✓ Attached to {target}", target=target_name))
                    self.lbl_attach_status.setProperty("status", "connected")
                    self.lbl_attach_status.style().polish(self.lbl_attach_status)
                    matched = True
                    break

            lower_term = term_to_check.lower()
            if ".top" in lower_term:
                self.combo_anchor.blockSignals(True)
                self.combo_anchor.setCurrentIndex(1)
                self.combo_anchor.blockSignals(False)
            elif ".bottom" in lower_term:
                self.combo_anchor.blockSignals(True)
                self.combo_anchor.setCurrentIndex(2)
                self.combo_anchor.blockSignals(False)
            elif ".left" in lower_term:
                self.combo_anchor.blockSignals(True)
                self.combo_anchor.setCurrentIndex(3)
                self.combo_anchor.blockSignals(False)
            elif ".right" in lower_term:
                self.combo_anchor.blockSignals(True)
                self.combo_anchor.setCurrentIndex(4)
                self.combo_anchor.blockSignals(False)

        # Kiểm tra xem điểm mút này có đang được liên kết cơ học bởi PinWidget nào không
        pin_linker = None
        owner = getattr(self, "owner", None)
        scene = getattr(owner, "scene", None) if owner else None
        if callable(scene):
            scene = scene()
        if not scene and owner and hasattr(owner, "widget") and owner.widget:
            scene = getattr(owner.widget, "scene", lambda: None)()
        if callable(scene):
            scene = scene()
        if scene:
            for it in scene.items():
                if it.__class__.__name__ == "PinWidget" and hasattr(it, "model") and it.model:
                    cnt = int(it.model.get("targetCount", 0))
                    for i in range(cnt):
                        tn = str(it.model.get(f"targetName{i}", ""))
                        tk = str(it.model.get(f"targetKey{i}", ""))
                        if tn == model.name and tk in ("from", ATTR_FROM):
                            pin_linker = getattr(it, "name", "PinWidget")
                            break
                    if pin_linker:
                        break
        if not pin_linker and owner:
            doc = getattr(owner, "doc", None)
            if not doc and hasattr(owner, "widget") and hasattr(owner.widget, "scene"):
                sc = owner.widget.scene()
                if hasattr(sc, "doc"):
                    doc = sc.doc
            if doc and hasattr(doc, "animation_elements"):
                for elem in doc.animation_elements:
                    if "PinWidget" in elem.get("__CLASS__", ""):
                        cnt = int(elem.get("targetCount", 0))
                        for i in range(cnt):
                            tn = str(elem.get(f"targetName{i}", ""))
                            tk = str(elem.get(f"targetKey{i}", ""))
                            if tn == model.name and tk in ("from", ATTR_FROM):
                                pin_linker = elem.get("name", "PinWidget")
                                break
                        if pin_linker:
                            break

        if pin_linker:
            self.lbl_attach_status.setText(tr("sheets.status_pinned", "📌 Mechanically linked by: {pin}", pin=pin_linker))
            self.lbl_attach_status.setProperty("status", "pinned")
            self.lbl_attach_status.style().polish(self.lbl_attach_status)
        elif not matched:
            self.combo_target.setCurrentIndex(0)
            self.lbl_attach_status.setText(tr("sheets.status_manual", "Enter coordinates manually below"))
            self.lbl_attach_status.setProperty("status", "neutral")
            self.lbl_attach_status.style().polish(self.lbl_attach_status)

        # Nạp thuộc tính bề rộng (breadth) nếu đối tượng hỗ trợ (Arrow, SimpleArrow).
        # Sheet con định nghĩa ô breadth riêng (rebind self.edit_breadth sang
        # Arrow Width / Coil width / Head Size) thì KHÔNG hiện-điền ô Width của
        # Vector tail, tránh trùng lặp hai ô cùng ánh xạ ATTR_BREADTH.
        has_own_breadth = getattr(self, "edit_breadth", None) is not getattr(self, "edit_breadth_tail", None)
        if has_own_breadth:
            if hasattr(self, "lbl_breadth"):
                self.lbl_breadth.setVisible(False)
            if hasattr(self, "edit_breadth_tail"):
                self.edit_breadth_tail.setVisible(False)
        else:
            b_val = model.get(ATTR_BREADTH, None)
            if b_val is not None:
                self.edit_breadth.setText(str(b_val))
                self.lbl_breadth.setVisible(True)
                self.edit_breadth_tail.setVisible(True)
            else:
                self.lbl_breadth.setVisible(False)
                self.edit_breadth_tail.setVisible(False)

    def save_properties(self, model: WidgetModel):
        tx = self.edit_x.text().strip()
        ty = self.edit_y.text().strip()

        # Tự động suy luận thông minh nếu người dùng nhập <ball>.getX hoặc ball.x và ô kia chỉ ghi "Y" hoặc "getY"
        import re
        pattern_target = r"<([\w\s]+)>|\b([a-zA-Z_]\w*)\.(?:get[a-zA-Z0-9_]*|[xywh]|width|height|pos|center|top|bottom|left|right)"
        mx = re.search(pattern_target, tx)
        my = re.search(pattern_target, ty)
        if mx and not my and ty.lower() in ("y", "gety", "gety()"):
            t_name = (mx.group(1) or mx.group(2)).strip()
            prefix = f"<{t_name}>" if (" " in t_name or not t_name.isidentifier()) else t_name
            ty = f"{prefix}.y"
            self.edit_y.setText(ty)
        elif my and not mx and tx.lower() in ("x", "getx", "getx()"):
            t_name = (my.group(1) or my.group(2)).strip()
            prefix = f"<{t_name}>" if (" " in t_name or not t_name.isidentifier()) else t_name
            tx = f"{prefix}.x"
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
        target_name = self.combo_target.currentData()
        is_tether = self.rb_mode_tether.isChecked()

        if target_name:
            mode = ATTACH_MODE_TETHER if is_tether else ATTACH_MODE_ELASTIC
            model.put(ATTR_ATTACH_MODE_START, mode)
            model.put(ATTR_ATTACH_TARGET_START, target_name)
            anchor = self.combo_anchor.currentData()
            model.put(ATTR_ATTACH_ANCHOR_START, anchor)
        else:
            model.remove(ATTR_ATTACH_MODE_START)
            model.remove(ATTR_ATTACH_TARGET_START)
            model.remove(ATTR_ATTACH_ANCHOR_START)

        if target_name and is_tether:
            resolved_x = val_x if is_num_x else old_from[0]
            resolved_y = val_y if is_num_y else old_from[1]
        else:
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

        # Lưu bề rộng (breadth)
        if hasattr(self, "edit_breadth") and self.edit_breadth.isVisible():
            tb = self.edit_breadth.text().strip()
            if tb:
                try:
                    b_num = float(tb)
                    model.put(ATTR_BREADTH, b_num)
                    model.put("width", int(b_num))
                except ValueError:
                    pass

    def _resolve_coord(self, term: str, is_x: bool, model: WidgetModel, fallback: float, companion: str = "") -> float:
        """Giải mã tọa độ thiết kế từ biểu thức tham chiếu đối tượng (vd: <ball>.getX(), ball.x, ball.top...)."""
        if not term:
            return fallback
        try:
            return float(term)
        except ValueError:
            pass

        import re
        m = re.search(r"<([\w\s]+)>", term)
        prop = ""
        if m:
            target_name = m.group(1).strip()
            pm = re.search(r"<[\w\s]+>\.([a-zA-Z0-9_]+)", term)
            if pm:
                prop = pm.group(1).lower()
        else:
            m = re.search(r"\b([a-zA-Z_]\w*)\.(get[a-zA-Z0-9_]*|[xywh]|width|height|pos|center|top|bottom|left|right)\b", term)
            if m:
                target_name = m.group(1).strip()
                prop = m.group(2).lower()
            else:
                target_name = None

        if not target_name and companion:
            cm = re.search(r"<([\w\s]+)>", companion)
            if not cm:
                cm = re.search(r"\b([a-zA-Z_]\w*)\.(get[a-zA-Z0-9_]*|[xywh]|width|height|pos|center|top|bottom|left|right)\b", companion)
            if cm:
                target_name = cm.group(1).strip()

        if not target_name:
            return fallback

        def _calc_coord(it):
            if hasattr(it, "rect") and hasattr(it, "mapToScene"):
                pt = it.mapToScene(it.rect().center())
                w = float(it.rect().width())
                h = float(it.rect().height())
            else:
                pt = it.scenePos()
                w = 0.0
                h = 0.0

            p = (prop or "").lower()
            if is_x or "x" in p or p in ("left", "right"):
                if p == "left":
                    return float(pt.x() - w / 2.0)
                elif p == "right":
                    return float(pt.x() + w / 2.0)
                return float(pt.x())
            else:
                if p == "top":
                    return float(pt.y() - h / 2.0)
                elif p == "bottom":
                    return float(pt.y() + h / 2.0)
                return float(pt.y())

        # 1. Tra cứu trực tiếp trên Canvas Scene
        scene = None
        if hasattr(self, "owner") and self.owner:
            scene = getattr(self.owner, "scene", None)
            if callable(scene):
                scene = scene()
            if not scene and hasattr(self.owner, "widget") and self.owner.widget:
                scene = getattr(self.owner.widget, "scene", lambda: None)
                if callable(scene):
                    scene = scene()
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
                    return _calc_coord(it)

            # 1b. Dự phòng thông minh: nếu tìm "ball", "bong", "oval"... tự động liên kết với OvalWidget trên Scene
            if target_name.lower() in ("ball", "circle", "oval", "sphere", "bong", "quabong", "qua_bong", "qua_cau"):
                for it in scene.items():
                    cname = it.__class__.__name__
                    it_name = getattr(it, "name", "").strip().lower()
                    if cname == "OvalWidget" or it_name.startswith("oval"):
                        return _calc_coord(it)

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
                return _calc_coord(other_widgets[0])

        # 2. Tra cứu trên doc.animation_elements và doc.get(target_name)
        doc = getattr(model, "doc", None)
        if not doc and hasattr(self, "owner") and self.owner:
            doc = getattr(self.owner, "doc", None)
            if not doc and hasattr(self.owner, "widget") and self.owner.widget:
                doc = getattr(self.owner.widget, "doc", None)

        if doc:
            p = (prop or "").lower()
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
                    cx = x + w / 2.0
                    cy = y + h / 2.0
                    if is_x or "x" in p or p in ("left", "right"):
                        if p == "left":
                            return cx - w / 2.0
                        elif p == "right":
                            return cx + w / 2.0
                        return cx
                    else:
                        if p == "top":
                            return cy - h / 2.0
                        elif p == "bottom":
                            return cy + h / 2.0
                        return cy

            twm = doc.get(target_name)
            if twm:
                tx = twm.get("x", None)
                ty = twm.get("y", None)
                tw = float(twm.get("width", 0.0) or 0.0)
                th = float(twm.get("height", 0.0) or 0.0)
                if tx is not None and ty is not None:
                    cx = float(tx) + tw / 2.0
                    cy = float(ty) + th / 2.0
                    if is_x or "x" in p or p in ("left", "right"):
                        if p == "left":
                            return cx - tw / 2.0
                        elif p == "right":
                            return cx + tw / 2.0
                        return cx
                    else:
                        if p == "top":
                            return cy - th / 2.0
                        elif p == "bottom":
                            return cy + th / 2.0
                        return cy
                pt_from = twm.get_point(ATTR_FROM, None)
                if pt_from:
                    return float(pt_from[0] if is_x else pt_from[1])

        return fallback
