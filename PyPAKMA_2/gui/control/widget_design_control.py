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
)
from util.i18n import tr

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
            clicked_widget = self._find_widget_at(scene_pos)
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
        self.start_positions = {}
        if self.panel:
            for item in self.panel.selectedItems():
                if isinstance(item, Widget):
                    self.start_positions[item] = item.scenePos()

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

        self.is_dragging = True
        return False  # Để Qt tiếp tục xử lý kéo thả mặc định của QGraphicsItem

    def mouse_move(self, event: QGraphicsSceneMouseEvent) -> bool:
        if not self.is_dragging:
            return False

        # Khi đang kéo rê chuột, đồng bộ vị trí các mũi tên liên kết và bộ điều khiển xoay theo thời gian thực
        if self.panel:
            for item in self.panel.selectedItems():
                if isinstance(item, Widget):
                    for arrow in getattr(item, "connected_arrows", []):
                        if hasattr(arrow, "update_position"):
                            arrow.update_position()
                        elif hasattr(arrow, "update_path"):
                            arrow.update_path()
                    if getattr(item, "_rotate_modifier", None):
                        item._rotate_modifier.update_from_widget()
                    ArrowWidget.sync_attached_endpoints(item)
                    # Widget khoi (Rect/Oval/...) dinh vi bang xterm/yterm tro den
                    # vat vua keo -> cung phan boi song trong luc keo (truoc day chi
                    # cap nhat khi mo Properties).
                    Widget.refresh_formula_dependents(item)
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
            # ket qua cong thuc cua MOI widget bi dich. Co HAI loai bao ve, hien
            # LAN LUOT (uu tien DETERMINED truoc vi no pha huy cong thuc that,
            # nang hon chuyen dong nhat animation):
            #   1) DETERMINED   -> "Formula will be removed" (mat lien ket).
            #   2) UNDETERMINED -> canh bao dong nhat TRANG THAI DAU animation.
            # Cancel BAT KY hop thoai nao -> khoi phuc TOAN BO ve vi tri cu (mot
            # lan keo ghi de dong thoi moi term vi tri nen khong the chap nhan
            # bo phan). Accept ca hai -> chay lenh dich + xoa moi term anh huong.
            affected_det = []
            affected_undet = []
            for widget in moves:
                det, undet = self._move_affected_terms(widget, moves)
                if det:
                    affected_det.append((widget, det))
                if undet:
                    affected_undet.append((widget, undet))

            proceed = True
            if affected_det and not self._ask_formula_overwrite_multi(
                    affected_det, kind="determined"):
                proceed = False
            if proceed and affected_undet and not self._ask_formula_overwrite_multi(
                    affected_undet, kind="undetermined"):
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

            # Accept: chi XOA cac term DETERMINED (dong vang lien ket). Term
            # UNDETERMINED duoc GIU LAI: phep keo chi la tam thoi, cong thuc van
            # con -> luc chay animation vat nhay ve gia tri cong thuc (chi anh
            # huong trai nghiem, nen chi can bao, KHONG pha cong thuc).
            for widget, terms in affected_det:
                model = getattr(widget, "model", None)
                if not model:
                    continue
                for attr, _term in terms:
                    try:
                        model.remove(attr)
                    except Exception:
                        pass

            # Dinh vi cuoi cung: dam bao widget khoi phu thuoc cung nam dung o
            # vi tri moi (phong khi khong co mouse_move lien tuc).
            for widget in list(moves.keys()):
                Widget.refresh_formula_dependents(widget)

        self._end_drag_cleanup()
        return False

    def _end_drag_cleanup(self):
        """Xoa baseline keo than cua cac ArrowWidget va reset trang thai keo."""
        for widget in list(self.start_positions.keys()):
            if isinstance(widget, ArrowWidget):
                widget._pin_from_drag_baseline = None
                widget._body_drag_suspend_pin = False
        self._move_model_snapshots.clear()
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
            ArrowWidget.sync_attached_endpoints(widget)
            Widget.refresh_formula_dependents(widget)
            if scene is None:
                scene = widget.scene()
        if scene is not None:
            scene.update()

    def _determined_move_terms(self, widget: Widget, moves: Dict[Widget, tuple]):
        """(Tu khoa cho test/legacy) Chi tra ve danh sach term DETERMINED."""
        return self._move_affected_terms(widget, moves)[0]

    def _move_affected_terms(self, widget: Widget, moves: Dict[Widget, tuple]):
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
            # KEO NHOM RIGID: neu MOI doi tuong term tro den cung nam trong lan
            # keo va dich CUNG mot delta, thi vi tri tuong doi khong doi -> term
            # (du DETERMINED hay UNDETERMINED) giai lai dung sau khi tha (mut van
            # bam dinh vat duoc tro, chi doi vi tri) -> KHONG mat gi -> bo qua.
            if self._term_preserved_by_rigid_group(term, widget, moves):
                continue
            if st == FormulaState.DETERMINED:
                determined.append((attr, term))
            else:
                undetermined.append((attr, term))
        return determined, undetermined

    def _term_preserved_by_rigid_group(self, term: str, widget: Widget,
                                       moves: Dict[Widget, tuple]) -> bool:
        """True neu term chi tham chieu nhung doi tuong cung dich CUNG delta voi
        widget (bao toan hinh hoc tuong doi). Term khong tro doi tuong scene nao
        (khong <...>) tra ve False (khong thuoc truong hop rigid-group)."""
        refs = _ANCHOR_REF_RE.findall(term or "")
        if not refs:
            return False
        own = moves.get(widget)
        if own is None:
            return False
        own_dx = own[1].x() - own[0].x()
        own_dy = own[1].y() - own[0].y()
        widget_name = (getattr(widget, "name", "") or "").strip().lower()
        # Bang ten -> delta cua cac vat thuc su dich trong lan keo nay.
        moved_by_name = {}
        for w, (op, np) in moves.items():
            nm = (getattr(w, "name", "") or "").strip().lower()
            if nm:
                moved_by_name[nm] = (np.x() - op.x(), np.y() - op.y())
        for ref in refs:
            rn = ref.strip().lower()
            if rn == widget_name:
                continue  # tu tham chieu -> luon bam theo chinh no -> bao toan
            delta = moved_by_name.get(rn)
            if delta is None:
                return False  # vat duoc tro den KHONG dich -> term mat neo
            if abs(delta[0] - own_dx) > 1.5 or abs(delta[1] - own_dy) > 1.5:
                return False  # dich khong cung delta -> co gian/doi hinh
        return True

    def _ask_formula_overwrite_multi(self, affected, kind: str = "determined") -> bool:
        """1 hop thoai gop cho moi doi tuong bi anh huong trong lan keo.
        kind='determined'   -> bao 'Formula will be removed' (mat lien ket).
        kind='undetermined' -> bao dong nhat TRANG THAI DAU animation.
        Tra ve True = dong y xoa cong thuc & giu thay doi; False = Cancel."""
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
        if kind == "undetermined":
            box.setWindowTitle(tr(
                "formula.undetermined_title",
                "The animation may look different"))
            box.setText(tr(
                "formula.undetermined_multi_text",
                "The objects below are positioned by formulas that only resolve "
                "while the animation runs. You can move them now, but the "
                "formulas stay — so when the animation runs, they'll jump back "
                "to the positions the formulas set:\n{objects}\n\n"
                "Continue anyway?",
                objects=objects,
            ))
        else:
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
        if kind == "undetermined":
            accept_label = tr("formula.undetermined_continue", "Continue")
        else:
            accept_label = tr("formula.keep_change", "Replace the formula")
        keep = box.addButton(accept_label, QMessageBox.ButtonRole.AcceptRole)
        cancel = box.addButton(
            tr("common.cancel", "Cancel"), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(cancel)
        box.exec()
        return box.clickedButton() is keep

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
