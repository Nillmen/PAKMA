"""
Ánh xạ từ WidgetDesignControl.java trong de.uniwuerzburg.physik.pakma.gui.control.
Chiến lược điều khiển tương tác di chuyển, chọn và mở hộp thoại thuộc tính cho Widget trên Canvas.
"""
from typing import Dict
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
            # ket qua cong thuc DETERMINED cua MOI widget bi dich voi vi tri moi.
            # Neu khac -> 1 hop thoai gop liet ke moi vat bi anh huong.
            #   Cancel  -> khoi phuc toan bo ve vi tri cu (term nguyen ven).
            #   Accept  -> chay lenh dich + xoa term cua toan bo vat bi anh huong.
            affected = []
            for widget in moves:
                terms = self._determined_move_terms(widget)
                if terms:
                    affected.append((widget, terms))

            if affected and not self._ask_formula_overwrite_multi(affected):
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

            # Accept: xoa CHI cac term DETERMINED bi anh huong (giu gia tri moi).
            for widget, terms in affected:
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

    def _determined_move_terms(self, widget: Widget):
        """Danh sach (attr, term) cua cac term DINH VI bi anh huong boi thao tac
        DI CHUYEN ma dang la cong thuc DETERMINED (giai ra so huu han luc thiet ke)."""
        model = getattr(widget, "model", None)
        if not model:
            return []
        if hasattr(widget, "p_from") and hasattr(widget, "p_to"):
            attrs = [ATTR_START_X_TERM, ATTR_START_Y_TERM,
                     ATTR_END_X_TERM, ATTR_END_Y_TERM]
        else:
            attrs = [ATTR_TERM_X, ATTR_TERM_Y]
        doc = getattr(model, "doc", None)
        from gui.input.formula_state_classifier import (
            classify_formula, FormulaState,
        )
        out = []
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
            if st == FormulaState.DETERMINED:
                out.append((attr, term))
        return out

    def _ask_formula_overwrite_multi(self, affected) -> bool:
        """1 hop thoai gop cho moi doi tuong bi anh huong trong lan keo.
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
        box.setWindowTitle(
            tr("widget.formula_overwrite_title", "Formula will be removed"))
        box.setText(tr(
            "widget.formula_overwrite_multi_text",
            "Your operation may destroy the determined formula of the selected "
            "objects. Their position is defined by a formula that resolves to a "
            "fixed value; moving them will delete those formulas and keep the "
            "current value on the workspace:\n{objects}\n\n"
            "Are you sure you want to complete this operation?",
            objects=objects,
        ))
        box.setIcon(QMessageBox.Icon.Warning)
        keep = box.addButton(
            tr("widget.formula_keep_change", "Clear formula & keep change"),
            QMessageBox.ButtonRole.AcceptRole)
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
