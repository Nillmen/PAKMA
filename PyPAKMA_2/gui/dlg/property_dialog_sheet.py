"""
Ánh xạ từ PropertyDialogSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Lớp cơ sở trừu tượng cho mọi Tab thuộc tính trong hộp thoại PropertyDialog đa tab.
Tích hợp:
  - Quản lý danh sách ô nhập công thức (input_targets).
  - Tự động theo dõi ô nhập đang có Focus để kết nối với InputAssistanceDialog.
  - Cung cấp API validate_all_inputs() hỗ trợ chốt chặn Save Guard.
"""
from typing import Optional, List, Tuple, TYPE_CHECKING
from PyQt6.QtWidgets import QWidget, QGroupBox, QLayout, QLineEdit
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt, QEvent

from util.constants import (
    ATTR_SCRIPT_SUFFIX, ATTR_ANIMATION_VISIBLE, ANIMATION_SHEET_CLASSES,
)
from gui.dlg.input_assistance_dialog import InputAssistanceDialog
from gui.input.formula_line_edit import FormulaLineEdit
from util.i18n import tr

if TYPE_CHECKING:
    from gui.dlg.property_dialog import PropertyDialog
    from model.widget_model import WidgetModel


# Tiêu đề tab mặc định (các hằng TAB_* trong util.constants và vài chuỗi viết
# tay trong sheet) -> khoá catalog "tab.*". Sheet không có trong bảng này thì
# ghi nguyên tiêu đề như cũ.
TITLE_KEYS = {
    "Properties": "tab.properties",
    "Options": "tab.options",
    "General": "tab.general",
    "Location": "tab.location",
    "Angle": "tab.angle",
    "Display": "tab.display",
    "Digits": "tab.digits",
    "Labels": "tab.labels",
    "Text": "tab.text",
    "Text view": "tab.text_view",
    "Image": "tab.image",
    "Video": "tab.video",
    "Spring": "tab.spring",
    "Graph": "tab.graph",
    "Range": "tab.range",
    "Vectors": "tab.vectors",
    "Vector tail": "tab.vector_tail",
    "Vector tip": "tab.vector_tip",
    "Vector Properties": "tab.vector_properties",
    "Coordinate system": "tab.coordinate_system",
    "Axes": "tab.axes",
    "Event script": "tab.event_script",
    "Pin": "tab.pin",
    "Scale": "tab.scale",
    "Arrow": "tab.arrow",
    "Dashes": "tab.dashes",
    "Border": "tab.border",
    "Zip file": "tab.zip_file",
    "Clock": "tab.clock",
    "Triangle": "tab.triangle",
    "3D Surface": "tab.plotter3d",
    "Touchpad": "tab.touchpad",
    "Input": "tab.input",
    "Mouse measure": "tab.mouse_measure",
    "Arc": "tab.arc",
}


class PropertyDialogSheet(QWidget):
    """
    Lớp cơ sở trừu tượng cho các Tab thuộc tính (Property Sheets).
    Ánh xạ 1:1 từ PropertyDialogSheet.java & PropertyDialogSheetIA.java.
    """
    SCRIPT_SUFFIX = ATTR_SCRIPT_SUFFIX

    def __init__(self, owner: Optional['PropertyDialog'] = None, title: str = "", icon: Optional[QIcon] = None, parent=None):
        super().__init__(parent or owner)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.owner = owner
        self.title = title
        self.icon = icon

        self.input_targets: List[QWidget] = []
        # Widgets chi tham gia Save Guard (is_valid), KHONG bat Input Assistant.
        # Dung cho NumberLineEdit (o so thuan - Nhom B) va cac validator sau nay.
        self.validation_targets: List[QWidget] = []
        self.active_input_target: Optional[QWidget] = None
        self._ia_dialog: Optional[InputAssistanceDialog] = None

    def get_owner(self) -> Optional['PropertyDialog']:
        return self.owner

    def active_coordsys_key(self) -> Tuple[str, int]:
        """Khóa hệ tọa độ đang hoạt động (ưu tiên lựa chọn pending trên CoordinateSystemSheet)."""
        owner = self.get_owner()
        if owner is not None and hasattr(owner, "active_coordsys_key") and callable(owner.active_coordsys_key):
            return owner.active_coordsys_key()
        widget = getattr(owner, "widget", None) if owner is not None else None
        model = getattr(owner, "model", None) if owner is not None else None
        if model is None and widget is not None:
            model = getattr(widget, "model", None)
        if model is not None:
            from util.constants import ATTR_COORDSYS, ATTR_COORDSYS_IDX
            cs = str(model.get(ATTR_COORDSYS) or model.get("coordSys") or "").strip()
            if cs:
                raw_idx = model.get(ATTR_COORDSYS_IDX, None)
                try:
                    idx = int(raw_idx) if raw_idx is not None else -1
                except (TypeError, ValueError):
                    idx = -1
                return (cs, idx)
        return ("", -1)

    def active_coord_frame(self):
        """CoordFrame đang hoạt động trong hộp thoại (ưu tiên pending từ CoordinateSystemSheet)."""
        owner = self.get_owner()
        if owner is not None and hasattr(owner, "active_coord_frame") and callable(owner.active_coord_frame):
            return owner.active_coord_frame()
        widget = getattr(owner, "widget", None) if owner is not None else None
        if widget is not None and hasattr(widget, "_coord_frame"):
            return widget._coord_frame()
        from util.coord_convention import CoordFrame
        return CoordFrame.screen()

    def get_title(self) -> str:
        """Tiêu đề tab hiển thị: dịch theo catalog nếu biết khoá "tab.*"."""
        key = TITLE_KEYS.get(self.title)
        return tr(key, self.title) if key else self.title

    def is_applicable(self) -> bool:
        """Tab này có nghĩa cho component đang sửa không (0.7.6).

        `PropertyDialog.add_sheet` gọi hàm này TRƯỚC khi tạo tab: trả False thì
        tab bị bỏ hẳn (không chiếm chỗ, không nạp dữ liệu). Sheet con override
        theo capability của widget chủ — vd ImageDialogSheet chỉ hiện khi
        widget thật sự nhúng được ảnh (`supports_image`).
        """
        return True

    def get_icon(self) -> Optional[QIcon]:
        return self.icon

    def register_input_target(self, line_edit: QWidget):
        """Đăng ký một ô nhập liệu công thức/số để theo dõi focus và kiểm tra lỗi.

        Chấp nhận cả QLineEdit lẫn QPlainTextEdit (ô script nhiều dòng),
        khớp PropertyDialogSheetIA.java vốn theo dõi mọi JTextComponent.
        """
        if line_edit not in self.input_targets:
            self.input_targets.append(line_edit)
            line_edit.installEventFilter(self)
            if self.active_input_target is None:
                self.active_input_target = line_edit

    def register_validation_target(self, widget: QWidget):
        """Đăng ký widget chỉ thảm gia Save Guard (kiểm `is_valid()`)
        mà không bật Input Assistant. Dùng cho NumberLineEdit và các
        validator định danh/tên sau này."""
        if widget not in self.validation_targets:
            self.validation_targets.append(widget)

    def eventFilter(self, watched, event):
        """Bắt sự kiện FocusIn để cập nhật ô văn bản mục tiêu hiện tại cho Input Assistant."""
        if event.type() == QEvent.Type.FocusIn and watched in self.input_targets:
            self.active_input_target = watched
            if self._ia_dialog and self._ia_dialog.isVisible():
                self._ia_dialog.set_target(watched)
        return super().eventFilter(watched, event)

    def sheet_enter(self) -> bool:
        """Được gọi khi người dùng chuyển sang Tab này."""
        return True

    def sheet_leave(self) -> bool:
        """Được gọi khi người dùng rời khỏi Tab này."""
        from gui.input.status_feedback import arm_validation_errors
        arm_validation_errors(self)
        return True

    def get_document(self):
        """Tìm đối tượng Document của phiên làm việc hiện tại qua model, widget hoặc MainView.
        Cache kết quả trên owner (PropertyDialog) để tránh quét topLevelWidgets() lặp lại."""
        owner = self.owner
        if owner is not None and getattr(owner, "_doc_cache_ready", False):
            return getattr(owner, "_doc_cache_value", None)

        doc = getattr(owner.model, "doc", None) if owner and owner.model else None
        if not doc and hasattr(self, "model") and hasattr(self.model, "doc"):
            doc = self.model.doc
        if not doc and owner and hasattr(owner, "widget") and owner.widget:
            w = owner.widget
            doc = getattr(w, "doc", None)
            if not doc and hasattr(w, "scene") and callable(w.scene):
                scene = w.scene()
                if scene:
                    doc = getattr(scene, "document", None)

        if not doc:
            from PyQt6.QtWidgets import QApplication
            for top in QApplication.topLevelWidgets():
                if hasattr(top, "main_view") and hasattr(top.main_view, "document"):
                    doc = top.main_view.document
                    break
                if hasattr(top, "document"):
                    doc = top.document
                    break

        if owner is not None:
            try:
                owner._doc_cache_value = doc
                owner._doc_cache_ready = True
            except Exception:
                pass
        return doc

    def _model_var_label(self, name: str, wm) -> str:
        """Tra ve TEN DUNG TRONG CONG THUC cua mot node Model.

        Khi doi ten PM widget, `set_display_name` chi cap nhat `__NAME__`
        (display_name) ma KHONG doi `_name` (khoa dict cua doc.model.widgets).
        Cong thuc animation phai tham chieu display_name (dung boi solver va
        Java getDisplayName()), nen bo sung display_name, khong phai khoa cu.
        """
        disp = getattr(wm, "display_name", "") or wm.get("__NAME__") or name
        return str(disp)

    @staticmethod
    def _is_non_value_pm_node(cls_name: str) -> bool:
        """Các khối điều khiển thuần (Adopt/Steer) không tạo biến giá trị trong solver.state."""
        low = (cls_name or "").lower()
        return "adopt" in low or "steer" in low

    def get_exported_variables(self) -> List[str]:
        """Lấy danh sách các biến từ Model có output_in_animation = True."""
        owner = self.owner
        if owner is not None and getattr(owner, "_exported_vars_cache", None) is not None:
            return list(owner._exported_vars_cache)
        vars_list = []
        doc = self.get_document()
        if doc and hasattr(doc, "model") and doc.model:
            for name, wm in doc.model.widgets.items():
                pid = str(wm.get("__PID__", "")).upper()
                cls_name = str(wm.get("__CLASS__", ""))
                if self._is_non_value_pm_node(cls_name):
                    continue
                if pid == "PM" or "PM" in cls_name or getattr(wm, "IS_PM_WIDGET", False):
                    anim_vis = wm.get(ATTR_ANIMATION_VISIBLE, 1)
                    try:
                        if int(anim_vis) != 0:
                            vars_list.append(self._model_var_label(name, wm))
                    except (ValueError, TypeError):
                        vars_list.append(self._model_var_label(name, wm))
        if doc is not None:
            from model.data_table import load_model_data_table
            tbl = load_model_data_table(doc)
            if tbl is not None and tbl.is_active():
                existing = {v.lower() for v in vars_list}
                for col in tbl.variable_names():
                    if col.lower() not in existing:
                        vars_list.append(col)
                        existing.add(col.lower())
        result = sorted(vars_list)
        if owner is not None:
            try:
                owner._exported_vars_cache = result
            except Exception:
                pass
        return list(result)

    def get_all_model_variables(self) -> List[str]:
        """Lấy toàn bộ danh sách biến trong Model."""
        owner = self.owner
        if owner is not None and getattr(owner, "_all_model_vars_cache", None) is not None:
            return list(owner._all_model_vars_cache)
        vars_list = []
        doc = self.get_document()
        if doc and hasattr(doc, "model") and doc.model:
            for name, wm in doc.model.widgets.items():
                pid = str(wm.get("__PID__", "")).upper()
                cls_name = str(wm.get("__CLASS__", ""))
                if self._is_non_value_pm_node(cls_name):
                    continue
                if pid == "PM" or "PM" in cls_name or getattr(wm, "IS_PM_WIDGET", False):
                    vars_list.append(self._model_var_label(name, wm))
        if doc is not None:
            from model.data_table import load_model_data_table
            tbl = load_model_data_table(doc)
            if tbl is not None and tbl.is_active():
                existing = {v.lower() for v in vars_list}
                for col in tbl.variable_names():
                    if col.lower() not in existing:
                        vars_list.append(col)
                        existing.add(col.lower())
        result = sorted(vars_list)
        if owner is not None:
            try:
                owner._all_model_vars_cache = result
            except Exception:
                pass
        return list(result)

    def get_scene_object_list(self):
        """Section 7.2: Liệt kê (widget_name, class_short_name) cho Animation scope.
        Return [] khi sheet thuộc Model scope (PM*) hoặc khong co scene."""
        if not any(cls.__name__ in ANIMATION_SHEET_CLASSES for cls in type(self).__mro__):
            return []
        scene = self._resolve_scene_for_owner()
        if scene is None:
            return []
        from gui.widget.widget import Widget
        out = []
        owner_widget = getattr(self.owner, "widget", None) if self.owner else None
        for it in scene.items():
            if not isinstance(it, Widget):
                continue
            if getattr(it, "_is_handle", False) or getattr(it, "_is_modifier", False):
                continue
            wname = getattr(it, "name", "") or ""
            if not wname.strip():
                continue
            c_short = it.__class__.__name__.replace("Widget", "")
            # Loai chinh no (khong cho trena chinh no)
            if owner_widget is not None and it is owner_widget:
                continue
            out.append((wname, c_short))
        return out

    def _resolve_scene_for_owner(self):
        """Resolve QGraphicsScene tu owner (widget → scene → canvas)."""
        owner = self.owner
        if not owner:
            return None
        scene = getattr(owner, "scene", None)
        if callable(scene):
            scene = scene()
        if not scene and getattr(owner, "widget", None):
            sc_attr = getattr(owner.widget, "scene", None)
            if callable(sc_attr):
                scene = sc_attr()
        if not scene and hasattr(owner, "parent") and callable(getattr(owner, "parent", None)) and owner.parent():
            p = owner.parent()
            if hasattr(p, "scene") and callable(p.scene):
                scene = p.scene()
            elif hasattr(p, "canvas_scene"):
                scene = p.canvas_scene
        return scene

    def has_input_assistance(self) -> bool:
        """Kiểm tra nhanh sheet có hỗ trợ Input Assistance hay không mà KHÔNG khởi tạo dialog."""
        return bool(self.input_targets)

    def get_input_assistance(self) -> Optional[QWidget]:
        """Trả về cửa sổ trợ giúp nhập liệu toán học / cú pháp nếu có."""
        if not self.input_targets:
            return None

        if self._ia_dialog is None:
            self._ia_dialog = InputAssistanceDialog(self.window())

        # Cập nhật danh sách biến cho Input Assistant
        exported_vars = self.get_exported_variables()
        self._ia_dialog.set_variables(exported_vars, group_title=tr("dialog.tab_animation_outputs"))

        # Section 7.2: Inject Scene Objects cho Animation scope
        try:
            scene_objs = self.get_scene_object_list()
        except Exception:
            scene_objs = []
        self._ia_dialog.set_scene_objects(scene_objs)

        target = self.active_input_target or (self.input_targets[0] if self.input_targets else None)
        self._ia_dialog.set_target(target)
        return self._ia_dialog

    def bind_formula_contexts(self):
        """Tự động truyền allowed_variables, model_variables, scene, excluded_widget và doc
        cho mọi FormulaLineEdit trên sheet này để kiểm tra công thức đồng nhất."""
        targets = []
        seen_ids = set()
        for target in list(self.input_targets) + list(self.findChildren(FormulaLineEdit)):
            if isinstance(target, FormulaLineEdit) and id(target) not in seen_ids:
                seen_ids.add(id(target))
                targets.append(target)
        if not targets:
            return
        exported_vars = self.get_exported_variables()
        all_vars = self.get_all_model_variables()
        scene = self._resolve_scene_for_owner()
        owner_widget = getattr(self.owner, "widget", None) if self.owner else None
        doc = self.get_document()
        for target in targets:
            target.configure_context(
                exported_vars,
                model_variables=all_vars,
                scene=scene,
                excluded_widget=owner_widget,
                doc=doc,
                widget=owner_widget,
            )

    def validate_all_inputs(self) -> Tuple[bool, Optional[QWidget], str]:
        """
        Kiểm tra tính hợp lệ của toàn bộ ô nhập trên sheet này.
        Duck-type: mọi widget cung cấp `is_valid()` + `get_error_message()`
        (FormulaLineEdit, NumberLineEdit, NameLineEdit, ...) đều được tôn trọng.
        Lưu ý: cả `input_targets` (ô công thức + IA) lẫn `validation_targets`
        (ô số/thủt – chỉ Save Guard) đều được duyệt. Bỏ qua ô bị vô hiệu hóa hoặc ẩn.
        Trả về: (is_valid, invalid_widget, error_message)
        """
        for target in list(self.input_targets) + list(self.validation_targets):
            if not target.isEnabled() or target.isHidden():
                continue
            if hasattr(target, "is_valid") and hasattr(target, "get_error_message"):
                try:
                    ok = bool(target.is_valid())
                except Exception:
                    continue
                if not ok:
                    return False, target, target.get_error_message()
        return True, None, ""

    def load_properties(self, model: 'WidgetModel'):
        """Đọc và nạp các giá trị thuộc tính từ WidgetModel vào giao diện."""
        pass

    def save_properties(self, model: 'WidgetModel'):
        """Lưu lại các giá trị từ giao diện vào WidgetModel."""
        pass

    def create_sub_panel(self, text: str, layout: Optional[QLayout] = None) -> QGroupBox:
        """Tạo khung viền QGroupBox chuẩn có tiêu đề (ánh xạ createSubPanel)."""
        box = QGroupBox(text, self)
        if layout is not None:
            box.setLayout(layout)
        return box


def _normalize_coordsys_key_and_label(scene, cs_name: str, scale_idx: int) -> Tuple[Tuple[str, int], str]:
    """Chuẩn hóa (name.lower(), idx) và nhãn hiển thị để so sánh hai hệ quy chiếu."""
    from util.constants import LBL_SCREEN_COORDS
    clean = str(cs_name or "").strip()
    if not clean:
        return (("", -1), tr("dialog.screen_coords", LBL_SCREEN_COORDS))
    cw = None
    if scene is not None:
        from util import scene_index
        cw = scene_index.find_widget(scene, clean)
    if cw is not None and hasattr(cw, "get_scale"):
        nidx = int(scale_idx) if int(scale_idx) >= 0 else 0
        return ((clean.lower(), nidx), f"{clean}:Scale{nidx}")
    if int(scale_idx) >= 0 and cw is None:
        return ((clean.lower(), int(scale_idx)), f"{clean}:Scale{int(scale_idx)}")
    return ((clean.lower(), -1), clean)


def format_coordsys_cross_hint(scene, owner_widget, active_key: Tuple[str, int], ref_names) -> str:
    """Trả về chuỗi gợi ý mờ khi có đối tượng tham chiếu dùng hệ quy chiếu khác; cùng hệ -> ''."""
    if scene is None or not ref_names:
        return ""
    from util import scene_index
    from util.constants import ATTR_COORDSYS, ATTR_COORDSYS_IDX
    my_key, my_disp = _normalize_coordsys_key_and_label(scene, active_key[0], active_key[1])
    diffs = []
    seen = set()
    for raw in ref_names:
        nm = str(raw or "").strip()
        if not nm or nm.lower() in seen:
            continue
        rw = scene_index.find_widget(scene, nm)
        if rw is None or rw is owner_widget:
            continue
        rm = getattr(rw, "model", None)
        rcs = str(rm.get(ATTR_COORDSYS) or rm.get("coordSys") or "").strip() if rm is not None else ""
        try:
            ridx = int(rm.get(ATTR_COORDSYS_IDX, -1)) if (rm is not None and rm.get(ATTR_COORDSYS_IDX, None) is not None) else -1
        except (TypeError, ValueError):
            ridx = -1
        rkey, rdisp = _normalize_coordsys_key_and_label(scene, rcs, ridx)
        if rkey != my_key:
            seen.add(nm.lower())
            disp_name = str(getattr(rw, "name", "") or nm)
            diffs.append(f"{disp_name} ({rdisp})")
    if not diffs:
        return ""
    return tr(
        "dialog.coordsys_cross_hint",
        "Note: references {refs} — converted into {target}.",
        refs=", ".join(diffs),
        target=my_disp,
    )
