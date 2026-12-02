"""
Ánh xạ từ WidgetDesignControl.java trong de.uniwuerzburg.physik.pakma.gui.control.
Chiến lược điều khiển tương tác di chuyển, chọn và mở hộp thoại thuộc tính cho Widget trên Canvas.
"""
from typing import Dict
import re
from PyQt6.QtWidgets import QGraphicsSceneMouseEvent, QMessageBox
from PyQt6.QtCore import Qt, QPointF
from gui.control.control_strategy import ControlStrategy
from gui.command.move_widget_cmd import MoveWidgetCommand
from gui.widget.widget import Widget
from gui.widget.arrow_widget import ArrowWidget
from util.constants import (
    ATTR_TERM_X, ATTR_TERM_Y,
    ATTR_START_X_TERM, ATTR_START_Y_TERM, ATTR_END_X_TERM, ATTR_END_Y_TERM,
    POS_SOURCE_LOCATION, POS_SOURCE_POINTS,
)
from util.i18n import tr
from util.point_binding import (
    find_broken_point_links,
    find_dangling_point_targets,
    detach_point_bindings_for_targets,
    update_point_binding_offsets,
    detach_point_bindings_to_fixed,
)

# Ten doi tuong scene duoc tham chieu trong term: <Ten>.prop ( cung dinh dang
# ma arrow_widget/formula_line_edit dung de trich ten vat duoc tro toi).
_ANCHOR_REF_RE = re.compile(r"<([\w\s]+)>")


class WidgetDesignControl(ControlStrategy):
    """
    Bộ điều khiển tương tác thiết kế Widget (Ánh xạ từ WidgetDesignControl.java).
    Theo dõi thao tác kéo chuột di chuyển (Drag Move) của một hoặc nhiều Widget,
    khi nhả chuột tự động đẩy MoveWidgetCommand vào CommandProcessor để hoàn tác Undo/Redo.
    """
    def __init__(self, panel=None):
        super().__init__(panel)
        self.origin: QPointF = None
        self.start_positions: Dict[Widget, QPointF] = {}
        # Snapshot TOAN BO model.data luc bam chuot: keo than widget 2 diem mut
        # goi itemChange -> ghi ATTR_FROM/TO/X/Y theo tung frame. Cancel chi
        # setPos(old) KHONG hoi duoc hinh dang (p_to/model van collapsed).
        self._move_model_snapshots: Dict[Widget, dict] = {}
        # Vi tri luc BAM chuot cua moi widget trong scene (ke ca vat khong duoc
        # chon) -> do delta THUC TE luc tha, xem _press_deltas.
        self._press_positions: Dict[Widget, QPointF] = {}
        self._press_point_positions: Dict[Widget, dict] = {}
        self.is_dragging = False

    def mouse_press(self, event: QGraphicsSceneMouseEvent) -> bool:
        if event.button() != Qt.MouseButton.LeftButton:
            return False

        scene_pos = event.scenePos()
        found_widgets = self._get_widgets_at(scene_pos)
        if not found_widgets:
            return False

        modifiers = event.modifiers()
        multi_select = bool(modifiers & (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier))
        is_alt = bool(modifiers & Qt.KeyboardModifier.AltModifier)

        # Dọn sạch cờ treo từ phiên kéo trước (nếu có) trước khi mở phiên kéo mới.
        self._end_drag_cleanup()

        if is_alt and len(found_widgets) > 1:
            # Nhấn giữ Alt + Click để duyệt xoay vòng (cycle) qua các widget chồng lên nhau
            selected_idx = -1
            for idx, w in enumerate(found_widgets):
                if w.isSelected():
                    selected_idx = idx
                    break
            next_idx = (selected_idx + 1) % len(found_widgets)
            clicked_widget = found_widgets[next_idx]
            if self.panel:
                self.panel.clearSelection()
            clicked_widget.setSelected(True)
        else:
            # Chọn đúng widget trên cùng theo Z-order (khớp QGraphicsScene.mousePressEvent):
            # tránh lệch giữa widget mà WidgetDesignControl gắn _body_drag_suspend_pin
            # với widget mà Qt thực sự kéo (vd circle nằm trên spring đang chọn).
            clicked_widget = found_widgets[0]
            if clicked_widget is None:
                return False

            # Nếu đối tượng chưa được chọn và không nhấn giữ Ctrl/Shift -> Chọn riêng nó
            if not clicked_widget.isSelected() and not multi_select:
                if self.panel:
                    self.panel.clearSelection()
                clicked_widget.setSelected(True)
            # Khi multi_select=True, Qt QGraphicsItem sẽ tự động đảo trạng thái vùng chọn chuẩn xác trên mouseReleaseEvent

        # Ghi nhận tọa độ ban đầu của toàn bộ các Widget đang được chọn
        self.origin = scene_pos
        self._capture_press_state()
        self.is_dragging = True
        return False  # Để Qt tiếp tục xử lý kéo thả mặc định của QGraphicsItem

    def _capture_press_state(self):
        """Chụp vị trí, điểm P1/P2 và snapshot model cho tập widget đang được chọn."""
        self.start_positions = {}
        if self.panel:
            for item in self.panel.selectedItems():
                if isinstance(item, Widget):
                    self.start_positions[item] = item.scenePos()

        # Snapshot vị trí của MỌI widget trong scene (không chỉ vật được chọn):
        # vật bị neo (vd rect1 neo vào v1) có thể KHÔNG nằm trong selection mà
        # vẫn bám theo vật được kéo qua refresh_formula_dependents -> lúc thả
        # phải biết nó có dịch CÙNG delta hay không (xem _press_deltas).
        self._press_positions = {}
        self._press_point_positions = {}
        if self.panel:
            for item in self.panel.items():
                if not isinstance(item, Widget):
                    continue
                if getattr(item, "_is_handle", False) or getattr(item, "_is_modifier", False):
                    continue
                self._press_positions[item] = QPointF(item.scenePos())
                if getattr(item, "supports_point_binding", False) and hasattr(item, "read_point_live"):
                    pts_snap = {}
                    for pt in getattr(item, "point_names", ("P1", "P2")):
                        try:
                            val = item.read_point_live(pt)
                        except Exception:
                            val = None
                        if val is not None:
                            pts_snap[pt.strip().lower()] = val
                    if pts_snap:
                        self._press_point_positions[item] = pts_snap

        # Chot baseline tinh do lech tuy doi cho ArrowWidget co dau goc (from)
        # bi neo elastic, de itemChange khong cong don delta gay bung no hinh hoc
        self._move_model_snapshots = {}
        for item_widget in self.start_positions:
            if isinstance(item_widget, ArrowWidget):
                item_widget._pin_from_drag_baseline = (
                    QPointF(item_widget.pos()), QPointF(item_widget.p_to))
                # Tam thoi ngat pin dinh vi theo TERM trong itemChange luc keo
                # than, de spring/vector cong thuc van gian/dich duoc va be le
                # hop thoai vang (Part E) khi tha chuot.
                item_widget._body_drag_suspend_pin = True
            model = getattr(item_widget, "model", None)
            if model is not None:
                try:
                    self._move_model_snapshots[item_widget] = dict(model.data)
                except Exception:
                    pass

    def cancel_drag(self):
        """Hủy trạng thái kéo thân hiện tại và nhả sạch cờ _body_drag_suspend_pin."""
        self.is_dragging = False
        self._end_drag_cleanup()

    def after_mouse_press(self, event: QGraphicsSceneMouseEvent):
        """Đồng bộ lại tập kéo với kết quả chọn/grab THỰC TẾ của QGraphicsScene.mousePressEvent."""
        if not self.is_dragging or not self.panel:
            return
        grabber = self.panel.mouseGrabberItem()
        if grabber is not None and not isinstance(grabber, Widget):
            # Qt vừa giao chuột cho tay nắm (ArrowHandle / ResizeHandle / RotateModifier)
            # -> hủy kéo thân để không giữ cờ _body_drag_suspend_pin trên ArrowWidget.
            self.cancel_drag()
            return
        actual_selected = {
            item for item in self.panel.selectedItems()
            if isinstance(item, Widget)
        }
        if actual_selected != set(self.start_positions.keys()):
            self._end_drag_cleanup()
            if not actual_selected:
                self.is_dragging = False
                return
            self._capture_press_state()

    def after_mouse_move(self, event: QGraphicsSceneMouseEvent):
        """Cập nhật tức thì các vật phụ thuộc NGAY SAU khi Qt vừa dời vị trí (0-frame lag)."""
        if not self.is_dragging or not self.panel:
            return
        self._sync_drag_dependents()

    def _sync_drag_dependents(self):
        for item in self.panel.selectedItems():
            if isinstance(item, Widget):
                for arrow in getattr(item, "connected_arrows", []):
                    if hasattr(arrow, "update_position"):
                        arrow.update_position()
                    elif hasattr(arrow, "update_path"):
                        arrow.update_path()
                if getattr(item, "_rotate_modifier", None):
                    item._rotate_modifier.update_from_widget()
                Widget.cascade_formula_updates(item)

    def mouse_move(self, event: QGraphicsSceneMouseEvent) -> bool:
        if not self.is_dragging:
            return False

        # Khi đang kéo rê chuột, đồng bộ vị trí các mũi tên liên kết và bộ điều khiển xoay theo thời gian thực
        if self.panel:
            self._sync_drag_dependents()
        return False

    def mouse_release(self, event: QGraphicsSceneMouseEvent) -> bool:
        if not self.is_dragging:
            return False

        self.is_dragging = False
        if not self.start_positions:
            return False

        # Phat hien nhung Widget thuc su bi dich chuyen vi tri
        moves = {}
        for widget, old_pos in self.start_positions.items():
            new_pos = widget.scenePos()
            dx = new_pos.x() - old_pos.x()
            dy = new_pos.y() - old_pos.y()
            if abs(dx) >= 1.0 or abs(dy) >= 1.0:
                moves[widget] = (old_pos, new_pos)

        if moves:
            # Part E (tap trung, gop ca selection nhieu doi tuong): doi chieu
            # ket qua cong thuc cua MOI widget bi dich (che do Formula) va
            # lien ket diem P1/P2 (che do Points).
            affected_det = []
            affected_pts = []
            # Delta THỰC TẾ của mọi vật trong scene (gồm cả vật neo bám theo chứ
            # không được chọn) -> rigid-group nhận đúng "cùng dịch 1 delta".
            deltas = self._press_deltas(moves)
            sample_scene = self.panel or next((w.scene() for w in moves if w.scene() is not None), None)
            alive_names = Widget.scene_widget_names(sample_scene)
            dangling_to_clean = []
            for widget in moves:
                eff_src = (
                    widget.effective_pos_source()
                    if hasattr(widget, "effective_pos_source")
                    else POS_SOURCE_LOCATION
                )
                if eff_src == POS_SOURCE_POINTS and getattr(widget, "supports_point_binding", False):
                    mdl = getattr(widget, "model", None)
                    if mdl is not None:
                        pts = getattr(widget, "point_names", ("P1", "P2"))
                        if alive_names is not None:
                            dangling = find_dangling_point_targets(mdl, pts, alive_names)
                            if dangling:
                                dangling_to_clean.append((widget, pts, dangling))
                        own = moves[widget]
                        own_delta = (own[1].x() - own[0].x(), own[1].y() - own[0].y())
                        broken = find_broken_point_links(
                            mdl,
                            points=pts,
                            moved_points=pts,
                            deltas=deltas,
                            self_name=getattr(widget, "name", ""),
                            own_delta=own_delta,
                            geometry=widget.point_adapter(),
                            existing_targets=alive_names,
                        )
                        if broken:
                            affected_pts.append((widget, broken))
                else:
                    det, _undet = self._move_affected_terms(widget, moves, deltas)
                    if det:
                        affected_det.append((widget, det))

            proceed = True
            if affected_det and not self._ask_formula_overwrite_multi(affected_det):
                proceed = False
            pt_action = None
            if proceed and affected_pts:
                pt_action = self._ask_point_link_change_multi(affected_pts)
                if pt_action == "cancel":
                    proceed = False
            if not proceed:
                self._restore_moves(moves)
                self._end_drag_cleanup()
                return False

            processor = self.get_command_processor()
            cmd = MoveWidgetCommand(moves)
            if processor:
                # Tra widget ve old_pos tam thoi de do_it() cua Command ap dung
                # dong bo len model
                for widget, (old_pos, _) in moves.items():
                    widget.setPos(old_pos)
                processor.execute(cmd)
            else:
                cmd.execute(None)

            # Accept (Formula): chi XOA cac term DETERMINED (dong vang lien ket).
            for widget, terms in affected_det:
                model = getattr(widget, "model", None)
                if not model:
                    continue
                for attr, _term in terms:
                    try:
                        model.remove(attr)
                    except Exception:
                        pass

            # Accept (Point Binding): cap nhat do lech (giu lien ket) hoac go sang Fixed.
            if pt_action == "update_offset":
                for widget, entries in affected_pts:
                    model = getattr(widget, "model", None)
                    if model is not None:
                        update_point_binding_offsets(model, entries, geometry=widget.point_adapter())
            elif pt_action == "detach":
                for widget, entries in affected_pts:
                    model = getattr(widget, "model", None)
                    if model is not None:
                        detach_point_bindings_to_fixed(model, entries, geometry=widget.point_adapter())

            # Dọn sạch các liên kết chết (vật đích không còn trên scene, vd mở file .pap cũ)
            for widget, pts, dangling in dangling_to_clean:
                model = getattr(widget, "model", None)
                if model is not None:
                    detach_point_bindings_for_targets(
                        model, pts, dangling, geometry=widget.point_adapter()
                    )

            # Dong bo cache P1/P2 tinh (Absolute hang so) cho moi widget vua dich chuyen.
            for widget in moves:
                if hasattr(widget, "sync_point_binding_cache_from_geometry"):
                    widget.sync_point_binding_cache_from_geometry()

            # Dinh vi cuoi cung: dam bao widget phu thuoc (moi tang trong chuoi neo,
            # gom ca widget 2 diem mut) deu nam dung o vi tri moi (phong khi khong
            # co mouse_move lien tuc).
            Widget.cascade_formula_updates(*list(moves.keys()))

        self._end_drag_cleanup()
        return False

    def _end_drag_cleanup(self):
        """Xoa baseline keo than cua cac ArrowWidget va reset trang thai keo."""
        for widget in list(self.start_positions.keys()):
            if isinstance(widget, ArrowWidget):
                widget._pin_from_drag_baseline = None
                widget._body_drag_suspend_pin = False
        self._move_model_snapshots.clear()
        self._press_positions.clear()
        self._press_point_positions.clear()
        self.start_positions.clear()
        self.origin = None

    def _restore_moves(self, moves: Dict[Widget, tuple]):
        """Cancel: tra toan bo widget ve vi tri + HINH DANG cu.
        setPos(old) khong du: keo than da ghi de from/to/p_to trong model tung
        frame (va term pin co the giai ve lai diem trung tam gay xep hinh).
        Do vay khoi phuc FULL model.data tu snapshot luc bam chuot roi
        update_from_model() de widget 2 diem mut lan widget khoi ve dung hinh
        dang ban dau."""
        scene = None
        for widget, (old_pos, _new_pos) in moves.items():
            widget.setPos(old_pos)
        for widget, snap in self._move_model_snapshots.items():
            model = getattr(widget, "model", None)
            if model is not None:
                try:
                    model.data.clear()
                    model.data.update(snap)
                    widget.update_from_model()
                except Exception:
                    pass
            Widget.cascade_formula_updates(widget)
            if scene is None:
                scene = widget.scene()
        if scene is not None:
            scene.update()

    def _moves_deltas(self, moves: Dict[Widget, tuple]) -> Dict[str, tuple]:
        """Delta theo tên lấy từ dict `moves` (đường lùi cho test gọi trực tiếp)."""
        deltas: Dict[str, tuple] = {}
        for widget, (old_pos, new_pos) in moves.items():
            nm = (getattr(widget, "name", "") or "").strip().lower()
            if nm:
                deltas[nm] = (new_pos.x() - old_pos.x(), new_pos.y() - old_pos.y())
        return deltas

    def _press_deltas(self, moves: Dict[Widget, tuple]) -> Dict[str, tuple]:
        """Delta THỰC TẾ theo tên của từng vật trong lần kéo này.

        Vì sao không chỉ nhìn `moves`: vật bị neo (vd rect1 neo vào v1) KHÔNG nằm
        trong selection nhưng vẫn bám theo vật được kéo (refresh_formula_
        dependents) -> nó dịch CÙNG một delta dù không có mặt trong `moves`. Nếu
        chỉ so với `moves`, guard tưởng vật neo đứng yên -> hiện hộp thoại vàng
        "Formula will be removed" SAI (chuỗi neo oval1 <- rect1 <- v1).
        """
        deltas: Dict[str, tuple] = {}
        for widget, old_pos in list(self._press_positions.items()):
            nm = (getattr(widget, "name", "") or "").strip().lower()
            if not nm:
                continue
            try:
                new_pos = widget.scenePos()
            except RuntimeError:  # vật đã bị xóa trong lúc kéo
                continue
            deltas[nm] = (new_pos.x() - old_pos.x(), new_pos.y() - old_pos.y())
        # Ghi nhận thêm delta từng điểm P1/P2 (phân biệt đầu đứng yên vs đầu giãn trên Spring/Arrow).
        for widget, pts_snap in list(getattr(self, "_press_point_positions", {}).items()):
            nm = (getattr(widget, "name", "") or "").strip().lower()
            if not nm:
                continue
            for pt_low, (ox, oy) in pts_snap.items():
                try:
                    cur = widget.read_point_live(pt_low.upper())
                except Exception:
                    cur = None
                if cur is not None:
                    deltas[f"{nm}.{pt_low}"] = (cur[0] - ox, cur[1] - oy)
        # Bổ sung vật không có trong snapshot (test gọi trực tiếp, không qua press).
        for nm, delta in self._moves_deltas(moves).items():
            deltas.setdefault(nm, delta)
        return deltas

    def _determined_move_terms(self, widget: Widget, moves: Dict[Widget, tuple]):
        """(Tu khoa cho test/legacy) Chi tra ve danh sach term DETERMINED."""
        return self._move_affected_terms(widget, moves)[0]

    def _move_affected_terms(self, widget: Widget, moves: Dict[Widget, tuple],
                             deltas: Dict[str, tuple] = None):
        """Tra ve (determined, undetermined): hai danh sach (attr, term) cua cac
        term DINH VI bi thao tac DI CHUYEN ghi de, chia theo trang thai phan loai
        luc thiet ke:
          - determined   : DETERMINED (giai ra so huu han) -> xoa mat lien ket.
          - undetermined : UNDETERMINED (can chay mo phong) -> anh huong trang
            thai dau animation.
        Bo qua term duoc BAO TOAN boi rigid-group (moi vat no tro den cung dich
        mot delta) vi hinh hoc tuong doi khong doi -> term van dung sau khi tha."""
        model = getattr(widget, "model", None)
        if not model:
            return [], []
        if hasattr(widget, "p_from") and hasattr(widget, "p_to"):
            attrs = [ATTR_START_X_TERM, ATTR_START_Y_TERM,
                     ATTR_END_X_TERM, ATTR_END_Y_TERM]
        else:
            attrs = [ATTR_TERM_X, ATTR_TERM_Y]
        doc = getattr(model, "doc", None)
        from gui.input.formula_state_classifier import (
            classify_formula, FormulaState,
        )
        if deltas is None:
            deltas = self._press_deltas(moves)
        determined = []
        undetermined = []
        for attr in attrs:
            try:
                term = model.get_string(attr, "")
            except Exception:
                term = ""
            if not term or not isinstance(term, str):
                continue
            try:
                st, _val = classify_formula(
                    term, doc=doc, scene=widget.scene(), widget=widget)
            except Exception:
                st = None
            if st not in (FormulaState.DETERMINED, FormulaState.UNDETERMINED):
                continue
            # KEO NHOM RIGID: neu MOI doi tuong term tro den cung dich CUNG mot
            # delta thi vi tri tuong doi khong doi -> term (du DETERMINED hay
            # UNDETERMINED) giai lai dung sau khi tha (mut van bam dinh vat duoc
            # tro, chi doi vi tri) -> KHONG mat gi -> bo qua.
            if self._term_preserved_by_rigid_group(term, widget, moves, deltas):
                continue
            if st == FormulaState.DETERMINED:
                determined.append((attr, term))
            else:
                undetermined.append((attr, term))
        return determined, undetermined

    def _term_preserved_by_rigid_group(self, term: str, widget: Widget,
                                       moves: Dict[Widget, tuple],
                                       deltas: Dict[str, tuple] = None) -> bool:
        """True neu term chi tham chieu nhung doi tuong cung dich CUNG delta voi
        widget (bao toan hinh hoc tuong doi). Term khong tro doi tuong scene nao
        (khong <...>) tra ve False (khong thuoc truong hop rigid-group).

        `deltas` la delta THUC TE theo ten (gồm cả vật neo bám theo dù không được
        chọn). Không truyền -> lấy từ `moves` như cũ."""
        refs = _ANCHOR_REF_RE.findall(term or "")
        if not refs:
            return False
        own = moves.get(widget)
        if own is None:
            return False
        widget_name = (getattr(widget, "name", "") or "").strip().lower()
        if deltas is None:
            deltas = self._press_deltas(moves)
        own_delta = deltas.get(widget_name)
        if own_delta is None:
            own_delta = (own[1].x() - own[0].x(), own[1].y() - own[0].y())
        own_dx, own_dy = own_delta
        for ref in refs:
            rn = ref.strip().lower()
            if rn == widget_name:
                continue  # tu tham chieu -> luon bam theo chinh no -> bao toan
            delta = deltas.get(rn)
            if delta is None:
                return False  # vat duoc tro den KHONG dich -> term mat neo
            if abs(delta[0] - own_dx) > 1.5 or abs(delta[1] - own_dy) > 1.5:
                return False  # dich khong cung delta -> co gian/doi hinh
        return True

    def _ask_formula_overwrite_multi(self, affected) -> bool:
        """1 hop thoai gop cho moi doi tuong bi anh huong (term DETERMINED) trong
        lan keo: bao 'Formula will be removed' (mat lien ket). Term UNDETERMINED
        khong can hoi (duoc GIU LAI). Tra ve True = dong y xoa & giu thay doi."""
        parent = None
        try:
            views = self.panel.views() if self.panel else None
            if views:
                parent = views[0]
        except Exception:
            parent = None
        lines = []
        for widget, terms in affected:
            name = getattr(widget, "name", "") or (
                widget.model.display_name
                if getattr(widget, "model", None) else "")
            term_names = ", ".join(t for (_a, t) in terms)
            lines.append(f"  \u2022 {name} ({term_names})")
        objects = "\n".join(lines)
        box = QMessageBox(parent)
        box.setWindowTitle(
            tr("formula.overwrite_title", "Formula will be removed"))
        box.setText(tr(
            "formula.overwrite_multi_text",
            "The objects below get their position from a formula. Moving them "
            "replaces those formulas with fixed values, so they'll stop "
            "following the objects they were linked to:\n{objects}\n\n"
            "Do you want to continue?",
            objects=objects,
        ))
        box.setIcon(QMessageBox.Icon.Warning)
        accept_label = tr("formula.keep_change", "Replace the formula")
        keep = box.addButton(accept_label, QMessageBox.ButtonRole.AcceptRole)
        cancel = box.addButton(
            tr("common.cancel", "Cancel"), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(cancel)
        box.exec()
        return box.clickedButton() is keep

    def _ask_point_link_change_multi(self, affected) -> str:
        """1 hộp thoại gộp cho các widget chế độ Points bị phá liên kết P1/P2 khi kéo."""
        parent = None
        try:
            views = self.panel.views() if self.panel else None
            if views:
                parent = views[0]
        except Exception:
            parent = None
        return Widget.ask_point_link_change(parent, affected)

    def mouse_double_click(self, event: QGraphicsSceneMouseEvent) -> bool:
        """Nhấp đúp chuột để mở hộp thoại thuộc tính hoặc bộ soạn thảo trực tiếp."""
        if event.button() != Qt.MouseButton.LeftButton:
            return False

        scene_pos = event.scenePos()
        clicked_widget = self._find_widget_at(scene_pos)
        if not clicked_widget:
            return False

        # 1. Nếu là EditWidget: kích hoạt inline editor
        if hasattr(clicked_widget, "show_inline_editor"):
            clicked_widget.show_inline_editor()
            return True

        # 2. Ưu tiên mở qua open_properties_dialog() (xử lý toàn diện PMWidget DIALOG_CLASS & Animation create_property_dialog)
        if hasattr(clicked_widget, "open_properties_dialog"):
            clicked_widget.open_properties_dialog()
            return True

        # 3. Fallback mở hộp thoại thuộc tính PropertyDialog
        parent_view = None
        if self.panel and self.panel.views():
            parent_view = self.panel.views()[0]

        if hasattr(clicked_widget, "create_property_dialog"):
            dlg = clicked_widget.create_property_dialog(parent=parent_view)
            if dlg:
                if dlg.exec():
                    clicked_widget.update_from_model()
                    if hasattr(clicked_widget, "model") and hasattr(clicked_widget.model, "name") and clicked_widget.model.name:
                        clicked_widget.name = clicked_widget.model.name
                    if self.panel:
                        self.panel.update()
                return True
        elif hasattr(clicked_widget, "show_property_dialog"):
            clicked_widget.show_property_dialog(parent_view)
            return True

        return False

    def _get_widgets_at(self, scene_pos: QPointF):
        """Lấy danh sách toàn bộ Widget chứa tọa độ scene_pos theo thứ tự Z-order từ trên xuống."""
        if not self.panel:
            return []
        found_widgets = []
        for item in self.panel.items(scene_pos):
            if hasattr(self.panel, "marquee_box") and item == getattr(self.panel, "marquee_box", None):
                continue
            curr = item
            while curr and not isinstance(curr, Widget):
                curr = curr.parentItem()
            if isinstance(curr, Widget) and curr not in found_widgets:
                found_widgets.append(curr)
        return found_widgets

    def _find_widget_at(self, scene_pos: QPointF) -> Widget:
        found_widgets = self._get_widgets_at(scene_pos)
        if not found_widgets:
            return None

        # Nếu có widget nào dưới chuột đang được chọn, ưu tiên tuyệt đối đối tượng đó.
        # Ngăn chặn trường hợp đối tượng B nằm đè lên A nhưng không chọn cướp click/double-click của A.
        for w in found_widgets:
            if w.isSelected():
                return w

        return found_widgets[0]
