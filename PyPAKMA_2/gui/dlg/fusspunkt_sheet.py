"""
Ánh xạ 1:1 từ FusspunktSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Điểm đuôi/gốc (Vector tail / from) cho Vector, Arrow, Lò xo.
"""
import math
from typing import Optional
from PyQt6.QtWidgets import (
    QVBoxLayout, QGridLayout, QLabel
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.formula_line_edit import FormulaLineEdit
from gui.input.number_line_edit import is_pure_number
from model.widget_model import WidgetModel
from util.coord_convention import CoordFrame
from util.i18n import tr
from util.math_util import format_number
from util.constants import (
    TAB_VECTOR_TAIL,
    LBL_COORD_X, LBL_COORD_Y,
    ATTR_START_X_TERM, ATTR_START_Y_TERM,
    ATTR_FROM, ATTR_TO, ATTR_BREADTH
)


class FusspunktSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Điểm đuôi / Gốc vector (Ánh xạ 1:1 từ FusspunktSheet.java).
    Hỗ trợ @o object-reference autocomplete để gắn điểm mút vào tọa độ đối tượng khác.
    """
    def __init__(self, owner=None, title: str = TAB_VECTOR_TAIL, parent=None,
                 panel_title: Optional[str] = None, show_breadth: bool = True,
                 start_point_enabled: bool = True):
        super().__init__(owner=owner, title=title, parent=parent)
        self.show_breadth = show_breadth
        # Khi False: KHÔNG hiển thị/không lưu điểm đầu (from) — điểm đầu do tab
        # P1/P2 (PointBindingSheet) đảm nhiệm. Vẫn giữ breadth cho shape sheet.
        self.start_point_enabled = start_point_enabled

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(8, 8, 8, 8)
        self.main_layout.setSpacing(12)

        # 1. Khung Tọa độ chi tiết (Coordinates / Terms).
        box_p_title = panel_title or tr('dialog.vector_tail', TAB_VECTOR_TAIL)
        box_start = self.create_sub_panel(box_p_title)
        grid = QGridLayout(box_start)
        grid.setContentsMargins(12, 14, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        lbl_x = QLabel(tr('dialog.coord_x', LBL_COORD_X), box_start)
        self.edit_x = FormulaLineEdit(box_start, scope="animation")
        self.edit_x.setPlaceholderText(tr("formula.placeholder_at_object", "Number, formula, or @o (e.g. {example})", example="<Ball>.centerx + 30"))
        self.res_x = QLabel("", box_start)
        self.res_x.setObjectName("formulaResultLabel")
        grid.addWidget(lbl_x, 0, 0)
        grid.addWidget(self.edit_x, 0, 1)
        grid.addWidget(self.res_x, 0, 2)

        lbl_y = QLabel(tr('dialog.coord_y', LBL_COORD_Y), box_start)
        self.edit_y = FormulaLineEdit(box_start, scope="animation")
        self.edit_y.setPlaceholderText(tr("formula.placeholder_at_object", "Number, formula, or @o (e.g. {example})", example="<Ball>.top"))
        self.res_y = QLabel("", box_start)
        self.res_y.setObjectName("formulaResultLabel")
        grid.addWidget(lbl_y, 1, 0)
        grid.addWidget(self.edit_y, 1, 1)
        grid.addWidget(self.res_y, 1, 2)

        # Điểm đầu do P1/P2 lo -> ẩn 2 hàng toạ độ start (vẫn giữ breadth).
        if not self.start_point_enabled:
            for _w in (lbl_x, self.edit_x, self.res_x,
                       lbl_y, self.edit_y, self.res_y):
                _w.setVisible(False)

        self.lbl_breadth = QLabel(tr("sheets.width", "Width"), box_start)
        self.edit_breadth_tail = FormulaLineEdit(box_start, scope="animation")
        self.edit_breadth_tail.setPlaceholderText(tr("sheets.ph_width_tail", "Arrow width (e.g. 23)"))
        self.res_breadth = QLabel(box_start)
        self.res_breadth.setObjectName("formulaResultLabel")
        self.edit_breadth = self.edit_breadth_tail
        grid.addWidget(self.lbl_breadth, 2, 0)
        grid.addWidget(self.edit_breadth_tail, 2, 1)
        grid.addWidget(self.res_breadth, 2, 2)

        if not self.show_breadth:
            self.lbl_breadth.setVisible(False)
            self.edit_breadth_tail.setVisible(False)
            self.edit_breadth_tail.setEnabled(False)
            self.res_breadth.setVisible(False)

        self.main_layout.addWidget(box_start)
        # Điểm đầu do P1/P2 lo -> ẩn HẲN groupbox "Vector tail" (tránh còn tiêu
        # đề/số thừa). Các shape sheet chèn panel riêng của chúng vào layout này.
        if not self.start_point_enabled:
            box_start.setVisible(False)
        self.main_layout.addStretch()

        # Đăng ký ô nhập để bật Input Assistant (khớp PropertyDialogSheetIA.java)
        if self.start_point_enabled:
            self.register_input_target(self.edit_x)
            self.register_input_target(self.edit_y)
        if self.show_breadth:
            self.register_input_target(self.edit_breadth_tail)

        # Xem trước SỐNG: khi ô tọa độ đuôi/gốc được validate hợp lệ, dời ngay
        # điểm 'from' của widget trên Canvas theo biểu thức (không cần bấm OK).
        self.edit_x.validation_changed.connect(self._live_preview_start)
        self.edit_y.validation_changed.connect(self._live_preview_start)

        # Nhan ket qua 3 trang thai (Part D) ben canh o cong thuc toa do diem muc.
        self.edit_x.set_result_label(self.res_x)
        self.edit_y.set_result_label(self.res_y)
        self.edit_breadth_tail.set_result_label(self.res_breadth)

    def _live_preview_start(self, *args):
        """Goi preview dời điểm 'from' trên widget chủ từ văn bản đang gõ (chưa lưu)."""
        if not self.start_point_enabled:
            return
        if (self.edit_x.text().strip() == getattr(self, "_loaded_x_text", None)
                and self.edit_y.text().strip() == getattr(self, "_loaded_y_text", None)):
            return
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        if widget is None or not hasattr(widget, "preview_endpoint_point_from_text"):
            return
        widget.preview_endpoint_point_from_text(
            "from", self.edit_x.text(), self.edit_y.text(),
            coord_frame=self.active_coord_frame(),
        )

    def _get_scene_from_owner(self):
        """Resolve QGraphicsScene tu owner (dong nhat voi _populate_target_combo cu)."""
        owner = getattr(self, "owner", None)
        if not owner:
            return None
        scene = getattr(owner, "scene", None)
        if callable(scene):
            scene = scene()
        if not scene and hasattr(owner, "widget") and getattr(owner, "widget", None):
            scene = getattr(owner.widget, "scene", None)
            if callable(scene):
                scene = scene()
        if not scene and hasattr(owner, "parent") and owner.parent():
            p = owner.parent()
            if hasattr(p, "scene") and callable(p.scene):
                scene = p.scene()
            elif hasattr(p, "canvas_scene"):
                scene = p.canvas_scene
        return scene

    def load_properties(self, model: WidgetModel):
        # Pha lại danh sách biến gợi ý theo scope animation (exported + model vars).
        exported_vars = self.get_exported_variables()
        all_vars = self.get_all_model_variables()
        for _edit in (self.edit_x, self.edit_y, self.edit_breadth_tail):
            _edit.set_allowed_variables(exported_vars, model_variables=all_vars)
        # Truyen scene reference cho @o autocomplete (Section 4)
        _scene = self._get_scene_from_owner()
        _owner_widget = getattr(getattr(self, "owner", None), "widget", None)
        _doc = self.get_document()
        if _scene is not None:
            for _edit in (self.edit_x, self.edit_y, self.edit_breadth_tail):
                try:
                    _edit.set_scene(_scene)
                    if _owner_widget is not None:
                        _edit.set_excluded_widget(_owner_widget)
                except AttributeError:
                    pass
        # Bo doc + widget chu cho bo phan loai 3 trang thai (Part D).
        for _edit in (self.edit_x, self.edit_y, self.edit_breadth_tail):
            _edit.set_formula_context(doc=_doc, widget=_owner_widget)

        # Điểm FROM luôn được kéo thả trên canvas đồng bộ (set_endpoints/itemChange):
        # term chỉ là số literal (legacy .pap) KHÔNG được tin bằng điểm hiện hành,
        # ưu tiên điểm để tránh tọa độ giật ngược khi OK. Term công thức thật giữ nguyên.
        pt_from = model.get_point(ATTR_FROM, (0.0, 0.0))
        self._loaded_pt_from = (float(pt_from[0]), float(pt_from[1]))
        frame = self.active_coord_frame()
        ufx, ufy = frame.from_scene(self._loaded_pt_from[0], self._loaded_pt_from[1])
        # Gia tri HIEN TAI tren workspace cua diem 'from' (kha dung khi term
        # UNDETERMINED - vd tham chieu vat da bi xoa).
        self.edit_x.set_current_value(ufx)
        self.edit_y.set_current_value(ufy)
        xterm = model.get_string(ATTR_START_X_TERM, "")
        if xterm and not is_pure_number(xterm):
            self.edit_x.setText(xterm)
        else:
            self.edit_x.setText(format_number(ufx))

        yterm = model.get_string(ATTR_START_Y_TERM, "")
        if yterm and not is_pure_number(yterm):
            self.edit_y.setText(yterm)
        else:
            self.edit_y.setText(format_number(ufy))

        # Ep moi tham chieu <chinh-no>.<token> (symbolic vong tron, vd
        # <spring1>.length trong diem start cua chinh no) ve HANG SO hien tai
        # de khong sup doi tuong luc preview/sim. Doi tuong khac giu symbolic.
        self.edit_x.normalize_self_refs()
        self.edit_y.normalize_self_refs()
        self._loaded_x_text = self.edit_x.text().strip()
        self._loaded_y_text = self.edit_y.text().strip()

        # Nạp thuộc tính bề rộng (breadth) nếu đối tượng hỗ trợ (Arrow, SimpleArrow).
        # Sheet con định nghĩa ô breadth riêng (rebind self.edit_breadth sang
        # Arrow Width / Coil width / Head Size) thì KHÔNG hiện-điền ô Width của
        # Vector tail, tránh trùng lặp hai ô cùng ánh xạ ATTR_BREADTH.
        if not getattr(self, "show_breadth", True):
            if hasattr(self, "lbl_breadth"):
                self.lbl_breadth.setVisible(False)
            if hasattr(self, "edit_breadth_tail"):
                self.edit_breadth_tail.setVisible(False)
            if hasattr(self, "res_breadth"):
                self.res_breadth.setVisible(False)
        else:
            has_own_breadth = getattr(self, "edit_breadth", None) is not getattr(self, "edit_breadth_tail", None)
            if has_own_breadth:
                if hasattr(self, "lbl_breadth"):
                    self.lbl_breadth.setVisible(False)
                if hasattr(self, "edit_breadth_tail"):
                    self.edit_breadth_tail.setVisible(False)
                if hasattr(self, "res_breadth"):
                    self.res_breadth.setVisible(False)
            else:
                b_val = model.get(ATTR_BREADTH, None)
                if b_val is not None:
                    try:
                        self.edit_breadth_tail.set_current_value(float(b_val))
                    except (TypeError, ValueError):
                        pass
                    self.edit_breadth.setText(format_number(b_val))
                    self.lbl_breadth.setVisible(True)
                    self.edit_breadth_tail.setVisible(True)
                    if hasattr(self, "res_breadth"):
                        self.res_breadth.setVisible(FormulaLineEdit.SHOW_RESULT_LABELS)
                else:
                    self.lbl_breadth.setVisible(False)
                    self.edit_breadth_tail.setVisible(False)
                    if hasattr(self, "res_breadth"):
                        self.res_breadth.setVisible(False)

    def on_coordsys_changed(self, old_frame: CoordFrame, new_frame: CoordFrame):
        """Quy đổi tọa độ số tĩnh của điểm gốc từ old_frame -> scene -> new_frame; giữ công thức."""
        if not self.start_point_enabled:
            return
        loaded_from = getattr(self, "_loaded_pt_from", (0.0, 0.0))
        raw_x, raw_y = float(loaded_from[0]), float(loaded_from[1])
        has_formula = False
        tx = self.edit_x.text().strip()
        try:
            vx = float(tx.replace(",", "."))
            sx = raw_x if tx == getattr(self, "_loaded_x_text", None) else old_frame.to_scene(vx, 0.0)[0]
            ntx = format_number(new_frame.from_scene(sx, 0.0)[0])
            self.edit_x.blockSignals(True)
            self.edit_x.setText(ntx)
            self.edit_x.blockSignals(False)
            self.edit_x.set_current_value(new_frame.from_scene(sx, 0.0)[0])
            self._loaded_x_text = ntx
            raw_x = sx
        except ValueError:
            if tx:
                has_formula = True
        ty = self.edit_y.text().strip()
        try:
            vy = float(ty.replace(",", "."))
            sy = raw_y if ty == getattr(self, "_loaded_y_text", None) else old_frame.to_scene(0.0, vy)[1]
            nty = format_number(new_frame.from_scene(0.0, sy)[1])
            self.edit_y.blockSignals(True)
            self.edit_y.setText(nty)
            self.edit_y.blockSignals(False)
            self.edit_y.set_current_value(new_frame.from_scene(0.0, sy)[1])
            self._loaded_y_text = nty
            raw_y = sy
        except ValueError:
            if ty:
                has_formula = True
        self._loaded_pt_from = (raw_x, raw_y)
        if has_formula:
            owner = self.get_owner()
            widget = getattr(owner, "widget", None) if owner else None
            if widget is not None and hasattr(widget, "preview_endpoint_point_from_text"):
                widget.preview_endpoint_point_from_text(
                    "from", self.edit_x.text(), self.edit_y.text(), coord_frame=new_frame
                )

    def save_properties(self, model: WidgetModel):
        if not self.start_point_enabled:
            # Điểm đầu do P1/P2 lo -> chỉ lưu breadth (nếu sheet này phụ trách).
            self._save_breadth(model)
            return
        # Chan term TU-THAM-CHIEU symbolic ('<spring1>.length' trong Start point
        # cua spring1) truoc khi luu: tu tham chieu la vong tron luc runtime
        # (length lai tinh tu chinh diem dang dinh nghia) -> term khong giai
        # duoc gay xep hinh khi keo/preview. Convert ve HANG SO tại thời điểm OK.
        for _edit in (self.edit_x, self.edit_y):
            _edit.normalize_self_refs()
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

        frame = self.active_coord_frame()
        try:
            val_x = frame.to_scene(float(tx.replace(",", ".")), 0.0)[0]
            is_num_x = True
        except ValueError:
            is_num_x = False

        try:
            val_y = frame.to_scene(0.0, float(ty.replace(",", ".")))[1]
            is_num_y = True
        except ValueError:
            is_num_y = False

        # Cong thuc la nguon duy nhat: luon giai diem goc theo term
        # (khong con che do attach tether/elastic).
        old_from = model.get_point(ATTR_FROM, (0.0, 0.0))
        loaded_from = getattr(self, "_loaded_pt_from", old_from)
        if is_num_x and tx == getattr(self, "_loaded_x_text", None):
            val_x = float(loaded_from[0])
        if is_num_y and ty == getattr(self, "_loaded_y_text", None):
            val_y = float(loaded_from[1])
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

        self._save_breadth(model)

    def _save_breadth(self, model: WidgetModel):
        """Lưu bề rộng (breadth) nếu sheet này phụ trách ô đó."""
        if hasattr(self, "edit_breadth") and self.edit_breadth.isVisible():
            tb = self.edit_breadth.text().strip()
            if tb:
                try:
                    b_num = float(tb)
                    model.put(ATTR_BREADTH, b_num)
                except ValueError:
                    pass

    def _resolve_coord(self, term: str, is_x: bool, model: WidgetModel, fallback: float, companion: str = "") -> float:
        """Giải mã tọa độ thiết kế từ biểu thức tham chiếu đối tượng (vd: <ball>.getX(), ball.x, ball.top...)."""
        # UU TIEN resolver runtime (_eval_bound_term) — nguon that duy nhat ma
        # live-preview va simulation dang dung: hieu day du 10 token neo TACH
        # (rightx/righty/leftx/...), offset va phep toan. Phia duoi chi bat
        # duoc token gop legacy (left/right/top/bottom) nen 'rightx' roi nhanh
        # ve TAM doi tuong (bug: bam OK keo mút ve center du preview dung).
        widget = getattr(getattr(self, "owner", None), "widget", None)
        frame = self.active_coord_frame()
        if widget is not None and hasattr(widget, "_eval_bound_term"):
            try:
                v = widget._eval_bound_term(term, {}, is_x=is_x)
                if v is not None:
                    fv = float(v)
                    if math.isfinite(fv):
                        return frame.to_scene(fv, 0.0)[0] if is_x else frame.to_scene(0.0, fv)[1]
            except (TypeError, ValueError):
                pass
        if not term:
            return fallback
        try:
            fv = float(term.replace(",", "."))
            return frame.to_scene(fv, 0.0)[0] if is_x else frame.to_scene(0.0, fv)[1]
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
