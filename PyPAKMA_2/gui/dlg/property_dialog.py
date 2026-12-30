"""
Ánh xạ từ PropertyDialog.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Hộp thoại cấu hình thuộc tính đa tab cho các đối tượng Animation Widget trên Canvas.
"""
from typing import List, Optional
from PyQt6 import sip
from PyQt6.QtWidgets import (
    QApplication, QDialog, QVBoxLayout, QHBoxLayout, QTabWidget,
    QPushButton, QWidget, QLabel, QLineEdit, QMessageBox, QCheckBox
)
from PyQt6.QtCore import Qt, QEventLoop, QPointF, QTimer

from model.widget_model import WidgetModel
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.name_line_edit import NameLineEdit
from gui.dlg.dialog_scroll_fit import (
    DialogWidthAutoFitMixin,
    compute_bounded_dialog_size,
    dialog_available_bounds,
    install_stable_vscrollbar_gutter,
    position_dialog_beside_item,
)
from util.constants import (
    TITLE_PROPERTIES_OF, BTN_INPUT_ASSISTANCE, BTN_OK, BTN_CANCEL,
    PROPERTY_DIALOG_FRONT, PROPERTY_DIALOG_BACK,
)
from util.i18n import tr
from util.math_util import rewrite_object_reference


class PropertyDialog(DialogWidthAutoFitMixin, QDialog):
    """
    Hộp thoại thuộc tính đa tab (Ánh xạ 1:1 từ PropertyDialog.java).
    Chứa QTabWidget chứa các Sheet chuyên biệt: OrtSheet, FarbSheet, TextSheet...
    """
    FRONT = PROPERTY_DIALOG_FRONT
    BACK = PROPERTY_DIALOG_BACK

    def __init__(self, model: WidgetModel, parent=None, widget=None):
        super().__init__(parent)
        self.model = model
        self.widget = widget
        if self.widget is None and hasattr(parent, "model"):
            self.widget = parent
        self.scene = None
        if self.widget and hasattr(self.widget, "scene") and callable(self.widget.scene):
            self.scene = self.widget.scene()
        elif hasattr(parent, "scene") and callable(parent.scene):
            self.scene = parent.scene()
        elif hasattr(parent, "canvas_scene"):
            self.scene = parent.canvas_scene

        # Tự động tìm widget sở hữu model này trên Scene nếu widget chưa được truyền vào
        if self.widget is None and self.scene:
            for it in self.scene.items():
                if getattr(it, "model", None) == self.model:
                    self.widget = it
                    break

        self._initial_pos = QPointF(self.widget.pos()) if (self.widget and hasattr(self.widget, "pos") and callable(self.widget.pos)) else None
        self._initial_model_data = dict(self.model.data) if self.model is not None else None
        self._initial_model_props = (
            dict(self.model.properties)
            if (self.model is not None and isinstance(getattr(self.model, "properties", None), dict))
            else None
        )
        self._initial_rotation = float(self.widget.rotation()) if (self.widget and hasattr(self.widget, "rotation")) else 0.0
        self._initial_shear = float(getattr(self.widget, "_shear_deg", 0.0)) if self.widget else 0.0
        self.sheets: List[PropertyDialogSheet] = []
        self._last_coord_frame = None

        # 1. Cấu hình cửa sổ (giới hạn kích thước theo màn hình khả dụng)
        name = model.name if hasattr(model, "name") and model.name else "Widget"
        self.setWindowTitle(f"{tr('dialog.properties_of', TITLE_PROPERTIES_OF)}{name}")
        init_size, min_size = compute_bounded_dialog_size(dialog_available_bounds(self))
        self.setMinimumSize(min_size)
        self.resize(init_size)
        from gui.util.window_chrome import configure_dialog_window, WINDOW_MODE_COMPACT
        configure_dialog_window(self, mode=WINDOW_MODE_COMPACT, modal=True)
        self._positioned_once = False

        # 2. Bố cục chính
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(10)

        # 2b. Hàng nhập Tên đối tượng (Object Name)
        name_bar = QHBoxLayout()
        name_bar.setContentsMargins(2, 0, 2, 2)
        name_bar.setSpacing(8)
        lbl_name = QLabel(tr("dialog.lbl_name", "Name:"), self)
        lbl_name.setObjectName("lblObjectName")
        self.edit_name = NameLineEdit(
            self, name,
            kind="identifier",
            current_value=name,
            uniqueness_provider=self._doc_name_taken,
        )
        self.edit_name.setObjectName("editWidgetName")
        self.edit_name.setPlaceholderText(tr("dialog.ph_object_name", "Object name..."))
        name_bar.addWidget(lbl_name)
        name_bar.addWidget(self.edit_name)
        main_layout.addLayout(name_bar)

        # 3. Tab Widget
        self.tab_widget = QTabWidget(self)
        self.tab_widget.setObjectName("propertyTabWidget")
        self.tab_widget.currentChanged.connect(self._on_tab_changed)
        main_layout.addWidget(self.tab_widget)

        # 3b. Thanh hiển thị chung ở footer cho mọi đối tượng Animation:
        # "Show all element names" nằm gọn ở footer, dùng được ở mọi tab.
        self.cb_show_names = None
        if self.widget is not None:
            self.cb_show_names = QCheckBox(
                tr("dialog.point_show_names", "Show all element names"), self)
            self.cb_show_names.setToolTip(tr(
                "dialog.point_tip_show_names",
                "Temporarily show the name of every element on the canvas."))
            panel = self._canvas_panel()
            if panel is not None:
                self.cb_show_names.setChecked(bool(getattr(panel, "show_names", False)))
            self.cb_show_names.toggled.connect(self._on_show_names_toggled)

            disp_row = QHBoxLayout()
            disp_row.setContentsMargins(2, 0, 2, 0)
            disp_row.setSpacing(16)
            disp_row.addWidget(self.cb_show_names)
            disp_row.addStretch(1)
            main_layout.addLayout(disp_row)

        # 4. Hàng nút bấm phía dưới (Input Assistance, Cancel, Ok)
        btn_bar = QHBoxLayout()
        btn_bar.setSpacing(8)

        self.btn_input_ass = QPushButton(tr('dialog.input_assistance', BTN_INPUT_ASSISTANCE), self)
        self.btn_input_ass.setObjectName("btnInputAss")
        self.btn_input_ass.setEnabled(False)
        self.btn_input_ass.clicked.connect(self._on_input_assistance)
        btn_bar.addWidget(self.btn_input_ass)

        from gui.dlg.help_viewer import make_help_button
        self.btn_help = make_help_button(
            self,
            topic_id="dialog_properties",
            widget_resolver=lambda: self.widget if self.widget is not None else self.model,
        )
        btn_bar.addWidget(self.btn_help)

        btn_bar.addStretch()

        self.btn_cancel = QPushButton(tr('dialog.btn_cancel', BTN_CANCEL), self)
        self.btn_cancel.setObjectName("btnCancel")
        self.btn_cancel.clicked.connect(self.reject)
        btn_bar.addWidget(self.btn_cancel)

        self.btn_ok = QPushButton(tr('dialog.btn_ok', BTN_OK), self)
        self.btn_ok.setObjectName("btnOk")
        self.btn_ok.setDefault(True)
        self.btn_ok.clicked.connect(self._on_ok)
        btn_bar.addWidget(self.btn_ok)

        main_layout.addLayout(btn_bar)

        # Tu nong chieu ngang dialog theo sheet lon nhat khi can; KHONG thu hep lai
        # (allow_shrink=False) de chuyen tab / doi Points<->Formula / hien-an loi
        # khong lam cua so nhay co gian qua lai.
        self._register_autofit_containers([], min_width=0, allow_shrink=False)

    def get_model(self) -> WidgetModel:
        return self.model

    def _find_coordsys_sheet(self):
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
        for sheet in self.sheets:
            if isinstance(sheet, CoordinateSystemSheet):
                return sheet
        return None

    def active_coordsys_key(self) -> tuple[str, int]:
        """Khóa hệ tọa độ đang hoạt động (ưu tiên lựa chọn pending trên CoordinateSystemSheet)."""
        cs_sheet = self._find_coordsys_sheet()
        if cs_sheet is not None:
            return cs_sheet.selected_coordsys()
        if self.model is not None:
            from util.constants import ATTR_COORDSYS, ATTR_COORDSYS_IDX
            cs = str(self.model.get(ATTR_COORDSYS) or self.model.get("coordSys") or "").strip()
            if cs:
                raw_idx = self.model.get(ATTR_COORDSYS_IDX, None)
                try:
                    idx = int(raw_idx) if raw_idx is not None else -1
                except (TypeError, ValueError):
                    idx = -1
                return (cs, idx)
        return ("", -1)

    def _resolve_frame_for_key(self, cs_name: str, scale_idx: int):
        from util.coord_convention import CoordFrame
        clean = str(cs_name or "").strip()
        if not clean:
            return CoordFrame.screen()
        scene = self.scene
        if self.widget is not None and hasattr(self.widget, "scene"):
            try:
                scene = self.widget.scene() or scene
            except Exception:
                pass
        if scene is not None:
            from util import scene_index
            cw = scene_index.find_widget(scene, clean)
            if cw is not None and cw is not self.widget:
                idx = int(scale_idx) if int(scale_idx) >= 0 else 0
                if hasattr(cw, "coord_frame"):
                    return cw.coord_frame(idx)
                if self.widget is not None and hasattr(self.widget, "_coord_frame"):
                    return self.widget._coord_frame(cw, idx)
        return CoordFrame.screen()

    def active_coord_frame(self):
        """CoordFrame đang hoạt động trong hộp thoại (ưu tiên pending từ CoordinateSystemSheet)."""
        cs, idx = self.active_coordsys_key()
        return self._resolve_frame_for_key(cs, idx)

    def _on_coordsys_changed(self, cs_name: str, scale_idx: int):
        from util.coord_convention import CoordFrame
        old_frame = self._last_coord_frame if self._last_coord_frame is not None else CoordFrame.screen()
        new_frame = self._resolve_frame_for_key(cs_name, scale_idx)
        self._last_coord_frame = new_frame
        for sheet in self.sheets:
            if hasattr(sheet, "on_coordsys_changed") and callable(sheet.on_coordsys_changed):
                sheet.on_coordsys_changed(old_frame, new_frame)

    def _on_mask_state_changed(self, active: bool, mode: str, tint: bool):
        for sheet in self.sheets:
            if hasattr(sheet, "set_mask_override") and callable(sheet.set_mask_override):
                sheet.set_mask_override(active, mode, tint)

    def all_point_sheets(self, built_only: bool = False) -> list:
        """Trả về tất cả PointBindingSheet thuộc hộp thoại này (kể cả khi nhúng trong OrtSheet).

        ``built_only=True`` chỉ lấy các sheet đã dựng sẵn (không kích hoạt lazy-build P2/P3).
        """
        from gui.dlg.point_binding_sheet import PointBindingSheet
        found = []
        for sheet in self.sheets:
            if isinstance(sheet, PointBindingSheet):
                found.append(sheet)
            elif built_only and hasattr(sheet, "_built_point_sheets") and callable(sheet._built_point_sheets):
                for ps in sheet._built_point_sheets():
                    if isinstance(ps, PointBindingSheet) and ps not in found:
                        found.append(ps)
            elif hasattr(sheet, "point_sheets") and getattr(sheet, "point_sheets", None):
                for ps in sheet.point_sheets.values():
                    if isinstance(ps, PointBindingSheet) and ps not in found:
                        found.append(ps)
        return found

    def find_point_sheet(self, point_name: str):
        """Tìm PointBindingSheet theo tên điểm ('P1', 'P2', 'P3') kể cả khi nhúng trong Geometry."""
        target = (point_name or "P1").strip().upper()
        for ps in self.all_point_sheets():
            if (getattr(ps, "point_name", "") or "").strip().upper() == target:
                return ps
        return None

    def find_polygon_points_sheet(self):
        """Tìm PolygonPointsSheet (trực tiếp hoặc nhúng bên trong Geometry)."""
        from gui.dlg.polygon_points_sheet import PolygonPointsSheet
        for sheet in self.sheets:
            if isinstance(sheet, PolygonPointsSheet):
                return sheet
            embedded = getattr(sheet, "polygon_points_sheet", None)
            if isinstance(embedded, PolygonPointsSheet):
                return embedded
        return None

    def _canvas_panel(self):
        """WidgetPanel (scene) chứa widget đang sửa để bật/tắt nhãn tên phần tử."""
        scene = self.scene
        if self.widget is not None and hasattr(self.widget, "scene"):
            try:
                scene = self.widget.scene() or scene
            except Exception:
                pass
        if scene is None:
            return None
        if hasattr(scene, "show_names"):
            return scene
        views = scene.views() if hasattr(scene, "views") else []
        return views[0] if views else None

    def _on_show_names_toggled(self, checked: bool):
        panel = self._canvas_panel()
        if panel is not None and hasattr(panel, "show_names"):
            # Hiện tên TẤT CẢ phần tử trên canvas (như PAKMA 'Display element names')
            # để dễ nhìn tên vật đích khi gõ công thức hay chọn Relative / Null point.
            panel.name_owner = None
            panel.show_names = bool(checked)
            panel.update()

    def _doc_name_taken(self, name: str) -> bool:
        """NameLineEdit uniqueness_provider: tra True neu `name` da ton tai
        trong doc.model (bo qua chinh model dang sua)."""
        doc = getattr(self.model, "doc", None)
        if not (doc and hasattr(doc, "model") and doc.model):
            return False
        existing = doc.model.get_widget(name)
        return existing is not None and existing != self.model

    def add_sheet(self, sheet: PropertyDialogSheet, location: int = BACK):
        """Thêm một Tab thuộc tính vào hộp thoại với khung cuộn tự động chống đè/tràn layout."""
        if sheet in self.sheets:
            return

        # 0.7.6: sheet tự khai báo có áp dụng cho component này không. Không áp
        # dụng (vd tab Image cho tam giác) -> bỏ hẳn tab thay vì hiện tab rỗng.
        is_applicable = getattr(sheet, "is_applicable", None)
        if callable(is_applicable):
            try:
                applicable = bool(is_applicable())
            except Exception:
                applicable = True  # lỗi kiểm tra -> giu tab (an toan)
            if not applicable:
                sheet.setParent(None)
                sheet.deleteLater()
                return

        from PyQt6.QtWidgets import QScrollArea, QFrame

        scroll = QScrollArea(self.tab_widget)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sheet.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        sheet._scroll_wrapper = scroll

        icon = sheet.get_icon()
        title = sheet.get_title()
        is_active_tab = (location == self.FRONT or self.tab_widget.count() == 0)

        # Chỉ gắn ngay vào QScrollArea cho tab đang hiện; các tab ẩn giữ
        # pending để tránh Qt polish hàng trăm widget ẩn ngay lúc mở dialog.
        if is_active_tab:
            scroll.setWidget(sheet)
            install_stable_vscrollbar_gutter(scroll)
        else:
            sheet.hide()
            if sheet.parent() is None:
                sheet.setParent(self)
            scroll._pending_sheet = sheet

        if location == self.FRONT:
            self.sheets.insert(0, sheet)
            if icon:
                self.tab_widget.insertTab(0, scroll, icon, title)
            else:
                self.tab_widget.insertTab(0, scroll, title)
            # Qt giu vung sang theo WIDGET khi chen tab o vi tri 0, khong theo
            # chi so: neu khong ep ve 0 thi hop thoai mo ra se dung o tab thu 2
            # (tab cu), trai y "tab dau tien = tab hien khi mo".
            self.tab_widget.setCurrentIndex(0)
        else:
            self.sheets.append(sheet)
            if icon:
                self.tab_widget.addTab(scroll, icon, title)
            else:
                self.tab_widget.addTab(scroll, title)

        # Nạp thuộc tính vào Sheet
        sheet.load_properties(self.model)
        if hasattr(sheet, "bind_formula_contexts"):
            sheet.bind_formula_contexts()
        if hasattr(sheet, "coordsys_changed"):
            self._last_coord_frame = self.active_coord_frame()
            sheet.coordsys_changed.connect(self._on_coordsys_changed)
        if hasattr(sheet, "mask_state_changed"):
            sheet.mask_state_changed.connect(self._on_mask_state_changed)
            if hasattr(sheet, "current_mask_state"):
                self._on_mask_state_changed(*sheet.current_mask_state())
        elif hasattr(sheet, "set_mask_override"):
            for existing in self.sheets:
                if existing is not sheet and hasattr(existing, "current_mask_state"):
                    sheet.set_mask_override(*existing.current_mask_state())
                    break

        # Do chieu ngang dialog theo noi dung sheet moi chen: QScrollArea khong
        # lan chieu rong widget con, nen tu do va dang ky LayoutRequest cua no.
        self._autofit_containers.append(sheet)
        sheet.installEventFilter(self)
        if self.isVisible():
            self._update_input_assistance_state()
            self._autofit_width_to_content()

    def _ensure_tab_attached(self, index: int):
        """Gắn sheet vào QScrollArea khi người dùng lần đầu chuyển sang tab này."""
        if index < 0 or index >= self.tab_widget.count():
            return
        scroll = self.tab_widget.widget(index)
        pending = getattr(scroll, "_pending_sheet", None)
        if pending is not None:
            scroll._pending_sheet = None
            scroll.setWidget(pending)
            pending.show()
            install_stable_vscrollbar_gutter(scroll)
            if self.isVisible():
                from gui.input.status_feedback import (
                    install_validation_feedback,
                    sync_validation_feedback_layout,
                )
                install_validation_feedback(pending)
                sync_validation_feedback_layout(pending)

    def select_tab_by_title(self, title: str) -> bool:
        """Chọn tab theo tiêu đề (không phân biệt hoa thường)."""
        if not title:
            return False
        for i in range(self.tab_widget.count()):
            tab_txt = self.tab_widget.tabText(i)
            if title.lower() in tab_txt.lower():
                self.tab_widget.setCurrentIndex(i)
                return True
        return False

    def _on_tab_changed(self, index: int):
        self._ensure_tab_attached(index)
        prev_sheet = getattr(self, "_active_sheet", None)
        cur_sheet = self._get_current_sheet()
        if prev_sheet is not None and prev_sheet is not cur_sheet:
            if hasattr(prev_sheet, "sheet_leave"):
                prev_sheet.sheet_leave()
        self._active_sheet = cur_sheet
        if cur_sheet is not None and hasattr(cur_sheet, "sheet_enter"):
            cur_sheet.sheet_enter()
        if self.isVisible():
            self._update_input_assistance_state()

    def _get_current_sheet(self) -> Optional[PropertyDialogSheet]:
        current = self.tab_widget.currentWidget()
        pending = getattr(current, "_pending_sheet", None)
        if isinstance(pending, PropertyDialogSheet):
            return pending
        if hasattr(current, "widget") and callable(current.widget):
            current = current.widget()
        if isinstance(current, PropertyDialogSheet):
            return current
        return None

    def _update_input_assistance_state(self):
        current = self._get_current_sheet()
        if current is None:
            has_ia = False
        elif hasattr(current, "has_input_assistance") and callable(current.has_input_assistance):
            has_ia = bool(current.has_input_assistance())
        else:
            has_ia = current.get_input_assistance() is not None
        self.btn_input_ass.setEnabled(has_ia)
        # Giải thích khi nút bị mờ (tab hiện tại không hỗ trợ trợ lý nhập liệu).
        self.btn_input_ass.setToolTip(
            "" if has_ia else tr(
                "dialog.input_assistance_unavailable",
                "Input assistance is not available for this tab."))

    def _on_input_assistance(self):
        current = self._get_current_sheet()
        if current:
            ia = current.get_input_assistance()
            if ia:
                ia.show()
                ia.raise_()
                ia.activateWindow()

    def showEvent(self, event):
        """Lan dau hien thi: polish QSS va gan nhan status TRUOC super().showEvent de layout dung ngay khung dau."""
        self._ensure_tab_attached(self.tab_widget.currentIndex())
        self.ensurePolished()
        from gui.input.status_feedback import (
            install_validation_feedback,
            sync_validation_feedback_layout,
        )
        install_validation_feedback(self)
        super().showEvent(event)
        self._update_input_assistance_state()
        if not getattr(self, "_positioned_once", False):
            self._positioned_once = True
            self._begin_initial_autofit_settle()
            for _s in self.sheets:
                _s.ensurePolished()
            cur = self._get_current_sheet()
            sync_validation_feedback_layout(cur if cur is not None else self)
            self._autofit_width_to_content()
            position_dialog_beside_item(self, self.widget)
            # Sau khi Windows gắn khung tiêu đề & layout hoàn tất, căn lại 1 lần
            # nữa theo kích thước khung thực để đảm bảo không tràn mép màn hình.
            QTimer.singleShot(0, self._reposition_initial_beside_item)

    def _reposition_initial_beside_item(self):
        try:
            if (
                self.isVisible()
                and not getattr(self, "_user_resized", False)
                and not getattr(self, "_user_moved", False)
            ):
                cur = self._get_current_sheet()
                if cur is not None:
                    from gui.input.status_feedback import sync_validation_feedback_layout
                    sync_validation_feedback_layout(cur)
                self._autofit_width_to_content()
                position_dialog_beside_item(self, self.widget)
        finally:
            self._end_initial_autofit_settle()

    def _on_ok(self):
        """Lưu tên đối tượng và toàn bộ thuộc tính trên các Tab vào WidgetModel.

        Name (trong/trim/trùng) va field khac deu tu bao qua hop dong
        `is_valid()` → chi can Save Guard duoi day la du che chan."""
        # 0. Chot chan Save Guard: GOM TAT CA loi block cua MOI sheet (kem ten
        # tab) + o ten cap dialog, hien mot hop thoai danh sach danh so.
        from gui.input.status_feedback import (
            arm_validation_errors, collect_validation_errors, field_display_label)
        # 0.7.6: bam OK = luc DUYET TOAN BO — bat hien loi o moi o roi moi gom,
        # nho vay o sai se to vien do + hien thong bao ngay tai truong.
        arm_validation_errors(self)
        all_errors = []  # (widget, label, message, tab_name)
        first_bad_idx = None
        for idx, sheet in enumerate(self.sheets):
            if not hasattr(sheet, "validate_all_inputs"):
                continue
            tab_name = sheet.get_title() if hasattr(sheet, "get_title") else f"Tab {idx+1}"
            errs = collect_validation_errors(sheet)
            if not errs:
                # Van can goi check cross-field cua sheet (min<max, step>0...)
                valid, wid, msg = sheet.validate_all_inputs()
                if not valid and wid is not None:
                    errs = [(wid, field_display_label(wid), msg)]
            if errs and first_bad_idx is None:
                first_bad_idx = idx
            for (wid, label, msg) in errs:
                all_errors.append((wid, label, msg, tab_name))

        # edit_name o cap dialog (khong thuoc sheet nao) → kiem tra them.
        if hasattr(self.edit_name, "is_valid") and not self.edit_name.is_valid():
            all_errors.append(
                (self.edit_name, field_display_label(self.edit_name),
                 self.edit_name.get_error_message(), None)
            )

        if all_errors:
            if first_bad_idx is not None:
                self.tab_widget.setCurrentIndex(first_bad_idx)
            lines = []
            for i, (wid, label, msg, tab) in enumerate(all_errors, start=1):
                where = f"[{tab}] " if tab else ""
                lines.append(f"{i}. {where}{label}: {msg}")
            QMessageBox.warning(
                self, tr("dialog.save_guard_title"),
                f"{tr('dialog.save_guard_msg')}\n\n" + "\n".join(lines)
            )
            all_errors[0][0].setFocus()
            return

        # Đóng cửa sổ Input Assistant nếu đang mở
        for sheet in self.sheets:
            if hasattr(sheet, "_ia_dialog") and sheet._ia_dialog and sheet._ia_dialog.isVisible():
                sheet._ia_dialog.close()

        new_name = self.edit_name.text().strip()
        old_name = self.model.name if hasattr(self.model, "name") else ""
        doc = getattr(self.model, "doc", None)

        if new_name != old_name:
            # D-i: Document lan truyen token <old_name> trong animation_elements
            # va model.widgets; con cac widget dang song tren Canvas (model cua
            # chinh no la nguon that cho preview) do GUI lan truyen tiep.
            if doc and hasattr(doc, "rename_widget"):
                doc.rename_widget(old_name, new_name)
            elif doc and hasattr(doc, "model") and hasattr(doc.model, "rename_widget"):
                doc.model.rename_widget(old_name, new_name)
            self._rewrite_scene_references(old_name, new_name)

            self.model.name = new_name
            self.model.put("__NAME__", new_name)
            self.model.put("name", new_name)

            if self.widget and hasattr(self.widget, "name"):
                self.widget.name = new_name
                if hasattr(self.widget, "_refresh_coord_frame"):
                    self.widget._refresh_coord_frame()
                elif hasattr(self.widget, "_refresh_coord_frames"):
                    self.widget._refresh_coord_frames()
            if self.parent() and hasattr(self.parent(), "name"):
                self.parent().name = new_name
            from util import scene_index
            scene_index.invalidate(self.scene)
            if self.widget is not None and hasattr(self.widget, "scene"):
                try:
                    scene_index.invalidate(self.widget.scene())
                except Exception:
                    pass
            self.setWindowTitle(f"{tr('dialog.properties_of', TITLE_PROPERTIES_OF)}{new_name}")

        if doc and hasattr(doc, "transaction"):
            with doc.transaction():
                self.save_properties()
        else:
            if hasattr(self.model, "beginTransaction"):
                self.model.beginTransaction()
            self.save_properties()
            if hasattr(self.model, "endTransaction"):
                self.model.endTransaction()

        self.accept()

    def _rewrite_scene_references(self, old_name: str, new_name: str):
        """Lan truyen ten cu trong model cua moi Widget dang song tren Canvas.

        Truoc day nam trong Document.rename_widget(scene=...) - chuyen ra GUI de
        tang model khong phai import gui.widget.
        """
        scene = self.scene
        if getattr(self, "widget", None) is not None:
            try:
                scene = self.widget.scene() or scene
            except Exception:
                pass
        if scene is None:
            return
        from gui.widget.widget import Widget

        low_old = old_name.lower()
        for it in scene.items():
            if not isinstance(it, Widget) or getattr(it, "model", None) is None:
                continue
            for k, v in list(it.model.data.items()):
                if not isinstance(v, str):
                    continue
                # Khoá target của P1/P2 và coordsys lưu tên trần (vd p1_target='rect2', coordsys='ax1').
                if (k.endswith("_target") or k.lower() == "coordsys") and v.strip().lower() == low_old:
                    nv = new_name
                elif low_old in v.lower():
                    nv = rewrite_object_reference(v, old_name, new_name)
                else:
                    continue
                if nv != v:
                    it.model.data[k] = nv
                    if k in it.model.properties:
                        it.model.properties[k] = nv
        from util import scene_index
        scene_index.invalidate(scene)

    def save_properties(self):
        """Duyệt lưu thuộc tính của toàn bộ các sheets (lưu CoordinateSystemSheet TRƯỚC các sheet hình học)."""
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
        ordered = [s for s in self.sheets if isinstance(s, CoordinateSystemSheet)]
        ordered.extend(s for s in self.sheets if not isinstance(s, CoordinateSystemSheet))
        for sheet in ordered:
            sheet.save_properties(self.model)

    def exec(self) -> int:
        """Hỗ trợ tạm ẩn modal để chọn điểm trực tiếp trên canvas mà không đóng dialog."""
        self._in_exec = True
        try:
            while True:
                rc = super().exec()
                pending = getattr(self, "_pending_canvas_pick", None)
                if pending is None:
                    return rc
                panel, mode, callback, saved_geom, pick_kwargs = pending
                self._pending_canvas_pick = None
                self._canvas_pick_active = True
                result_box = [None]
                loop = QEventLoop(self)
                status_bar = None
                views = panel.views() if hasattr(panel, "views") else []
                if views:
                    win = views[0].window()
                    if win is not None and hasattr(win, "statusBar") and callable(win.statusBar):
                        status_bar = win.statusBar()
                        if status_bar is not None:
                            from util.i18n import tr
                            hint = (
                                tr(
                                    "dialog.point_null_pick_tip",
                                    "Pick or drag the null point directly on the workspace, then press OK / Enter (Right-click / Esc to cancel).",
                                )
                                if (mode == "point" and pick_kwargs.get("confirm"))
                                else (
                                    tr("events.pick_hint_pt", "Click canvas to pick coordinates (Right-click / Esc to cancel)...")
                                    if mode == "point"
                                    else tr("events.pick_hint_widget", "Click a widget on canvas (Right-click / Esc to cancel)...")
                                )
                            )
                            status_bar.showMessage(hint, 0)
                    views[0].setFocus()

                def _done(res):
                    result_box[0] = res
                    if loop.isRunning():
                        loop.quit()

                app = QApplication.instance()
                if app is not None:
                    app.aboutToQuit.connect(loop.quit)
                try:
                    self._invoke_canvas_picker(panel.request_canvas_pick, mode, _done, pick_kwargs)
                    if not sip.isdeleted(self):
                        loop.exec()
                finally:
                    if app is not None:
                        try:
                            app.aboutToQuit.disconnect(loop.quit)
                        except Exception:
                            pass
                    if status_bar is not None and not sip.isdeleted(status_bar):
                        status_bar.clearMessage()
                    self._canvas_pick_active = False

                if sip.isdeleted(self):
                    return QDialog.DialogCode.Rejected
                if callable(callback):
                    try:
                        callback(result_box[0])
                    except Exception:
                        pass
                if saved_geom is not None:
                    self.resize(saved_geom.size())
                    self.move(saved_geom.topLeft())
        finally:
            self._in_exec = False

    @staticmethod
    def _invoke_canvas_picker(picker, mode: str, callback, pick_kwargs: dict) -> None:
        """Gọi ``request_canvas_pick`` có tương thích ngược với các mock 2 tham số trong test."""
        if pick_kwargs:
            try:
                picker(mode, callback, **pick_kwargs)
                return
            except TypeError:
                pass
        picker(mode, callback)

    def run_canvas_pick(self, panel, mode: str, callback, **pick_kwargs) -> bool:
        """Tạm ẩn hộp thoại để người dùng chọn/kéo điểm hoặc chọn vật trên ``panel``, rồi mở lại."""
        picker = getattr(panel, "request_canvas_pick", None)
        if not callable(picker):
            return False
        saved_geom = self.geometry() if self.isVisible() else None
        if getattr(self, "_in_exec", False):
            self._pending_canvas_pick = (panel, mode, callback, saved_geom, dict(pick_kwargs))
            self.hide()
            return True

        # Trường hợp mở không-modal (vd pd.show() trong test): ẩn tạm rồi hiện lại trong callback.
        was_visible = self.isVisible()
        self._canvas_pick_active = True
        if was_visible:
            self.hide()
        views = panel.views() if hasattr(panel, "views") else []
        if views:
            views[0].setFocus()

        def _done_nonmodal(res):
            self._canvas_pick_active = False
            if callable(callback):
                try:
                    callback(res)
                except Exception:
                    pass
            if was_visible and not sip.isdeleted(self):
                if saved_geom is not None:
                    self.resize(saved_geom.size())
                    self.move(saved_geom.topLeft())
                self.show()
                self.raise_()
                self.activateWindow()

        self._invoke_canvas_picker(picker, mode, _done_nonmodal, pick_kwargs)
        return True

    def reject(self):
        """Khi bấm Cancel hoặc đóng cửa sổ (Escape/X): khôi phục nguyên vẹn hình học & model nếu live preview đã dời."""
        if getattr(self, "_pending_canvas_pick", None) is not None or getattr(self, "_canvas_pick_active", False):
            return
        for sheet in getattr(self, "sheets", ()):
            if hasattr(sheet, "on_dialog_rejected") and callable(sheet.on_dialog_rejected):
                try:
                    sheet.on_dialog_rejected()
                except Exception:
                    pass
        w = getattr(self, "widget", None)
        if w is not None:
            if getattr(self, "_initial_model_data", None) is not None and getattr(self, "model", None) is not None:
                self.model.data.clear()
                self.model.data.update(self._initial_model_data)
                if self._initial_model_props is not None and isinstance(getattr(self.model, "properties", None), dict):
                    self.model.properties.clear()
                    self.model.properties.update(self._initial_model_props)
            prev_ign = getattr(w, "_ignore_position_change", False)
            prev_no_write = getattr(w, "_preview_no_model_write", False)
            w._ignore_position_change = True
            w._preview_no_model_write = True
            try:
                if hasattr(w, "_preview_points"):
                    w._preview_points = None
                if hasattr(w, "_preview_is_closed"):
                    w._preview_is_closed = None
                if hasattr(w, "update_from_model"):
                    w.update_from_model()
                if getattr(self, "_initial_pos", None) is not None and hasattr(w, "setPos"):
                    w.setPos(self._initial_pos)
                if getattr(w, "is_rotatable", False) and hasattr(w, "setRotation"):
                    if not (self.model is not None and self.model.contains("angle")):
                        w.setRotation(self._initial_rotation)
                if getattr(w, "supports_shear", False) and hasattr(w, "set_shear_deg"):
                    if not (self.model is not None and self.model.contains("shearangle")):
                        w.set_shear_deg(self._initial_shear)
            finally:
                w._ignore_position_change = prev_ign
                w._preview_no_model_write = prev_no_write
            # Khôi phục lại snapshot model sau update_from_model() (tránh setter color ghi QColor đè hex).
            if getattr(self, "_initial_model_data", None) is not None and getattr(self, "model", None) is not None:
                self.model.data.clear()
                self.model.data.update(self._initial_model_data)
                if self._initial_model_props is not None and isinstance(getattr(self.model, "properties", None), dict):
                    self.model.properties.clear()
                    self.model.properties.update(self._initial_model_props)
            sc = w.scene() if hasattr(w, "scene") else None
            if sc is not None:
                sc.update()
        super().reject()
