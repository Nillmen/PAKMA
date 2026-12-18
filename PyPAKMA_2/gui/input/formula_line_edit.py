"""
FormulaLineEdit: Ô nhập công thức với cơ chế kiểm tra cú pháp và tên biến thời gian thực (Live Validation).
Hỗ trợ:
  1. Phân tách ngữ cảnh: Tab Model (Scope='model') vs Tab Animation (Scope='animation').
  2. Tự động kiểm tra cú pháp toán học, cặp ngoặc, hàm và tên biến.
  3. Goi y thong minh Inline Quick-Trigger:
     - @ : Hien MENU CHON NHOM (bien / ham / doi tuong - khong liet ke doan bo).
     - @v: Bien; @f: Ham so; @o: Doi tuong scene (chi scope animation).
     - Gao tiep ky tu trong nhom -> tim kiem kieu 'chua' (contains) truc tiep.
  4. Cung cấp API is_valid() cho cơ chế Save Guard.
"""
import ast
import re
from typing import List, Optional, Set, Tuple
from PyQt6.QtWidgets import QLineEdit, QLabel, QWidget
from PyQt6.QtCore import QTimer, pyqtSignal, Qt, QPoint, QEvent
from PyQt6.QtGui import QKeyEvent

from gui.input.formula_completer_popup import FormulaCompleterPopup
from util.i18n import tr
from util.math_util import format_number, wrap_angle
from util.constants import (
    MATH_FUNCTIONS, MATH_FUNCTIONS_NUMERIC_SUGGESTIONS, MATH_FUNCTIONS_TEXT_EXTRA,
    MATH_CONSTANTS, MATH_CONSTANTS_SUGGESTIONS, TIME_VARIABLES, COMPLETER_BADGE_COLORS,
    ATTR_IMPLICIT_VARIABLE,
    OBJECT_PROPERTIES, ANCHOR_TO_PROPERTY, REF_PROPERTY_TOKENS,
    catalog_for_widget, REF_GROUP_LABELS, REF_GROUP_ORDER,
)


# MATH_FUNCTIONS va MATH_CONSTANTS da chuyen sang util/constants/dialog_constants.py
# (giu import tu util.constants de backward compat voi cac module khac)

# Muc do nghiem trong cua ket qua kiem tra cong thuc (Phase 11):
#   - BLOCK: loi cu phap / du lieu bat kha thi -> vien do, chan nut OK.
#   - WARN : cong thuc dung cu phap, chi thieu bien/ket noi co the bo
#            sung NGOAI hop thoai (noi mui ten, bat output animation,
#            tao bien sau) -> vien vang, VAN cho luu (parity JPAKMA:
#            hop thoai goc khong bao gio chan OK).
#   - OK   : hop le hoan toan.
SEVERITY_OK = "ok"
SEVERITY_WARN = "warn"
SEVERITY_BLOCK = "block"

# 0.8.4: băt tên THUỘC TÍNH sai trên tham chiếu vật thể. Runtime (widget.py
# _REF_TERM_PATTERN) chi dich duoc cac token duoi day — truoc day toan bo
# `<vat>.batkynao` duoc normalize ve __WIDGET__ nen `oval1.cccc` run im lang.
# Thu tu dai -> NGAN (dai hon dat truoc) vi `center` la dau cua `centerx`,
# `top` cua `topy`, `left` cua `leftx`... neu ngan dat truoc se an mot phan
# ten dai va de loi chu -> AST bao nham cu phap.
REF_PROPERTY_ALT = "|".join(sorted(REF_PROPERTY_TOKENS, key=len, reverse=True))
# <vat>.prop / vat.prop — bat ca ten (de bao 'khong tim thay vat') va prop
# (de bao prop khong ton tai). Prop sai van duoc giu nguyen khi normalize
# -> AST bao cu phap (chan do), dung de loi chay im lang.
_REF_PROP_RE = re.compile(r"<([\w\s]+)>(?:\.([A-Za-z_]\w*))?")
_BARE_DOT_RE = re.compile(r"\b([A-Za-z_]\w*)\.([A-Za-z_]\w*)")
# Getter that su ton tai tren WidgetWrapper (khong phai moi `get*` deu chay
# duoc) — getter la lang le thi runtime nem AttributeError im lang.
_KNOWN_GETTERS = frozenset({
    "getattr", "getcenterx", "getcentery", "getendx", "getendy", "getheight",
    "getpointx", "getpointy", "getstartx", "getstarty", "gettext", "getvalue",
    "getvaluex", "getvaluey",
    "getwidth", "getx", "gety", "isvisible",
})
# Nhãn gọn cho gợi ý trong thông báo lỗi
REF_PROPERTY_HINT = "centerx/centery, leftx/rightx, topx/bottomx, width/height, startx/endx/middlex, value/duration/fps/..., get…()"


def _is_known_getter(name: str) -> bool:
    """Ten `getX`/`get_x` co that su co tren wrapper cua widget khong (khong phan biet hoa thuong)."""
    key = name.lower().replace("_", "")
    return key in _KNOWN_GETTERS or key.startswith("getattr")

# 0.9.1: Bật nhãn kết quả tính toán và thông báo tính đúng sai cạnh ô công thức.
SHOW_RESULT_LABELS = True


def install_angle_wrap(field: QLineEdit, is_degrees) -> None:
    """Gắn vào một ô nhập GÓC thói quen 'rời ô -> viết lại số tương đương gọn'.

    Khi rời field (Enter/Tab/click chỗ khác) mà nội dung là SỐ THUẦN thì quy về
    [0,360) (đang Độ) hoặc [0,2π) (đang Radian) bằng `wrap_angle`; công thức hay
    ô trống được GIỮ NGUYÊN (không bao giờ tự sửa chữ người dùng). `is_degrees`
    là hàm trả True/False theo đơn vị đang chọn của chủ sở hữu (đọc radio).
    Dùng chung cho mọi ô góc (OrtSheet/Endpunkt/Pin/Chain/Multi) để logic chỉ có
    MỘT nơi.
    """
    def _normalize():
        try:
            val = float(field.text().strip().replace(",", "."))
        except ValueError:
            return
        field.setText(format_number(wrap_angle(val, bool(is_degrees()))))

    field.editingFinished.connect(_normalize)


class FormulaLineEdit(QLineEdit):
    """
    Ô nhập liệu công thức toán học có phản hồi trạng thái hợp lệ/lỗi thời gian thực (Live Formula Validator)
    va goi y nhanh bang Trigger @ (menu nhom), @f, @v, @o.
    """
    validation_changed = pyqtSignal(bool, str, str)  # (is_valid, message, severity)

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        allowed_variables: Optional[List[str]] = None,
        model_variables: Optional[List[str]] = None,
        scope: str = "model",
        *,
        allow_empty: Optional[bool] = None,
        object_ref_mode: Optional[str] = None,
        var_ref_mode: str = "live",
    ):
        super().__init__(parent)
        self.scope: str = scope  # "model" hoặc "animation"
        # allow_empty=None giu dung hanh vi cu (animation=True, model=False)
        self._allow_empty: Optional[bool] = allow_empty
        # Che do tham chieu vat the @o:
        #   - "live"  : Animation hinh hoc (vat khac -> <obj>.prop song, self -> so tinh)
        #   - "static": Model / bieu thuc khong giai <obj>.prop (luon chen so tinh)
        #   - "none"  : Chi @v + @f (an @o, vd Event Board / Plotter3D z=f(x,y))
        self._object_ref_mode: Optional[str] = object_ref_mode
        # Che do tham chieu bien @v: "live" (chen ten bien) hoac "static" (chen gia tri so tinh, vd Null point).
        self._var_ref_mode: str = "static" if var_ref_mode == "static" else "live"
        self.allowed_variables: Set[str] = set(allowed_variables or [])
        self.model_variables: Set[str] = set(model_variables or [])
        self.status_label: Optional[QLabel] = None
        self._is_valid: bool = True
        self._last_error_message: str = ""
        self._last_warning_message: str = ""
        self._severity: str = SEVERITY_OK
        self._evaluated_text: Optional[str] = None
        self._validation_enabled: bool = True

        # Phan loai 3 trang thai luc thiet ke (Part D):
        #   - Nhan ket qua nho ben canh o cong thuc (hien gia tri DETERMINED /
        #     bao 'chua xac dinh' UNDETERMINED).
        #   - doc va widget chu duoc resolve doc theo chuoi cha (hoac set truc tiep).
        self._result_label: Optional[QLabel] = None
        self._doc = None
        self._owner_widget = None
        self._design_state: Optional[str] = None
        # Gia tri HIEN TAI cua field tren workspace (so that), dung lam phuong
        # an hien thi khi cong thuc UNDETERMINED (khong phase ra so luc thiet ke).
        self._current_value: Optional[float] = None
        # O van bang Script/Text dat False: gia tri phase ra duoc (ke ca chuoi)
        # van la DETERMINED (Part F - script-mode text parity).
        self._expect_number: bool = True

        # Debounce timer để kiểm tra sau khi ngừng gõ
        self._debounce_timer = QTimer(self)
        self._debounce_timer.setSingleShot(True)
        self._debounce_timer.setInterval(200)
        self._debounce_timer.timeout.connect(self._run_validation)

        self.textChanged.connect(self._on_text_changed)

        # Completer popup
        self._completer = FormulaCompleterPopup(self)
        self._completer.item_selected.connect(self._on_completer_selected)

        # Lớp phủ hiển thị KÝ HIỆU TOÁN HỌC (√, π, số mũ, ·...) khi ô KHÔNG
        # soạn thảo. Văn bản thật trong ô vẫn là công thức thô để kiểm tra cú
        # pháp / lưu .pap — lớp phủ chỉ phủ lên để NHÌN cho dễ đọc.
        self._pretty_overlay = QLabel(self)
        self._pretty_overlay.setObjectName("formulaPrettyOverlay")
        self._pretty_overlay.setTextFormat(Qt.TextFormat.RichText)
        self._pretty_overlay.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self._pretty_overlay.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self._pretty_overlay.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._pretty_overlay.hide()

        # Scene reference for @o (animation scope & static @o snapshot in model scope)
        self._scene_ref = None
        self._animation_scene_ref = None
        self._excluded_widget = None  # Widget dang bi edit -> loai khoi @o list
        self._pending_object: Optional[str] = None  # "<Ball>" cho coord sub-popup

        # Style mặc định
        self._update_appearance("neutral", "")

    def set_scope(self, scope: str):
        """Thiết lập ngữ cảnh kiểm tra ('model' hoặc 'animation')."""
        self.scope = scope
        self._run_validation()

    def set_allow_empty(self, allow_empty: Optional[bool]):
        """Thiết lập cho phép chuỗi rỗng hay không (None = mặc định theo scope)."""
        self._allow_empty = allow_empty
        self._run_validation()

    def _effective_allow_empty(self) -> bool:
        if self._allow_empty is not None:
            return bool(self._allow_empty)
        return self.scope == "animation"

    def set_object_ref_mode(self, mode: Optional[str]):
        """Thiết lập chế độ @o: 'live' | 'static' | 'none' | None (mặc định theo scope)."""
        self._object_ref_mode = mode
        self._run_validation()

    def effective_object_ref_mode(self) -> str:
        """Trả về chế độ @o thực tế ('live' | 'static' | 'none')."""
        if self._object_ref_mode in ("live", "static", "none"):
            return self._object_ref_mode
        return "live" if self.scope == "animation" else "static"

    def set_scene(self, scene):
        """Giữ reference toi QGraphicsScene cho @o object autocomplete (animation scope)."""
        self._scene_ref = scene

    def _get_scene(self):
        """Tra ve scene: duoc nap qua set_scene hoac tu resolve doc theo chuoi cha.

        Can bo cho cac sheet chua noi set_scene (Ort/Winkel/Gauge/Text/MultiVector...):
        PropertyDialog da lu san `.scene` (va `.widget` dang bi edit)."""
        if self._scene_ref is not None:
            return self._scene_ref
        w = self.parentWidget()
        while w is not None:
            cand = getattr(w, "scene", None)
            if callable(cand):
                try:
                    cand = cand()
                except Exception:
                    cand = None
            if cand is not None and hasattr(cand, "items"):
                self._scene_ref = cand
                # Tu loai chinh widget dang duoc sua neu chua duoc set explicit
                if self._excluded_widget is None:
                    ow = getattr(w, "widget", None)
                    if ow is not None and hasattr(ow, "name"):
                        self._excluded_widget = ow
                return cand
            w = w.parentWidget()
        return None

    def set_animation_scene(self, scene):
        """Giữ reference tới QGraphicsScene của Tab Animation cho @o tĩnh trong scope='model'."""
        self._animation_scene_ref = scene

    def _get_animation_scene(self):
        """Tìm scene của Tab Animation: dùng _animation_scene_ref nếu có, hoặc dò lên MainView."""
        if self._animation_scene_ref is not None:
            return self._animation_scene_ref
        if self.scope == "animation":
            return self._get_scene()
        w = self.parentWidget()
        while w is not None:
            gv = getattr(w, "graph_view", None)
            if gv is not None:
                panel = getattr(gv, "panel", None) or getattr(gv, "canvas_scene", None)
                if panel is not None and hasattr(panel, "items"):
                    self._animation_scene_ref = panel
                    return panel
            mv = getattr(w, "main_view", None)
            if mv is not None:
                gv = getattr(mv, "graph_view", None)
                panel = (getattr(gv, "panel", None) or getattr(gv, "canvas_scene", None)) if gv is not None else None
                if panel is not None and hasattr(panel, "items"):
                    self._animation_scene_ref = panel
                    return panel
            # Nếu dialog mở từ PMView -> widget.scene().views()[0].window().main_view
            ow = getattr(w, "widget", None)
            if ow is not None and hasattr(ow, "scene") and ow.scene() is not None:
                for v in (ow.scene().views() or []):
                    win = v.window() if hasattr(v, "window") else None
                    mv = getattr(win, "main_view", None) if win is not None else None
                    gv = getattr(mv, "graph_view", None) if mv is not None else None
                    panel = (getattr(gv, "panel", None) or getattr(gv, "canvas_scene", None)) if gv is not None else None
                    if panel is not None and hasattr(panel, "items"):
                        self._animation_scene_ref = panel
                        return panel
            w = w.parentWidget()
        return None

    def _find_widget_in_scene(self, scene, obj_name: str):
        """Tìm Animation Widget theo tên (không phân biệt hoa/thường) trong scene."""
        if scene is None or not obj_name:
            return None
        from gui.widget.widget import Widget as _WidgetCls
        name_clean = obj_name.strip().lower()
        for w in scene.items():
            if isinstance(w, _WidgetCls) and getattr(w, "name", ""):
                if getattr(w, "_is_handle", False) or getattr(w, "_is_modifier", False):
                    continue
                w_name = getattr(w, "name", "").strip().lower()
                m_name = (
                    w.model.name.strip().lower()
                    if hasattr(w, "model") and w.model and hasattr(w.model, "name") else ""
                )
                if w_name == name_clean or m_name == name_clean:
                    return w
        return None

    def set_excluded_widget(self, widget):
        """Loai widget nay khoi danh sach @o (khong cho doi chieu chinh no)."""
        self._excluded_widget = widget

    def set_allowed_variables(self, variables: List[str], model_variables: Optional[List[str]] = None):
        """Cập nhật danh sách các biến hợp lệ được liên kết vào khối."""
        self.allowed_variables = set(variables)
        if model_variables is not None:
            self.model_variables = set(model_variables)
        self._run_validation()

    def set_status_label(self, label: QLabel):
        """Gắn nhãn hiển thị dòng thông báo lỗi/thành công bên dưới ô nhập."""
        self.status_label = label
        if not getattr(self, "_status_label_finish_wired", False):
            self._status_label_finish_wired = True
            self.editingFinished.connect(self._ensure_evaluated)
        self._run_validation()

    def _configure_result_label_geometry(self, label: Optional[QLabel]):
        """Co dinh be rong nhan ket qua de doi gia tri khong day lech o nhap xung quanh."""
        if label is None:
            return
        fm = label.fontMetrics()
        sample = "= -99999.99" if self._expect_number else "= Sample text..."
        target_w = max(84 if self._expect_number else 116, fm.horizontalAdvance(sample) + 12)
        label.setFixedWidth(target_w)
        label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

    def set_result_label(self, label: QLabel):
        """Gan nhan ket qua nho (Part D): chi hien gia tri tinh toan ('= 334', '= —', '= ?')
        voi be rong co dinh, khong lap chu bao loi voi nhan chi tiet ben duoi o."""
        if not SHOW_RESULT_LABELS:
            label.setVisible(False)
            label.setText("")
            self._result_label = None
            return
        self._result_label = label
        self._configure_result_label_geometry(label)
        self._run_validation()

    def set_current_value(self, value):
        """Dat GIA TRI HIEN TAI cua field tren workspace (so that).

        Duoc cac sheet goi khi nap Properties de, khi cong thuc UNDETERMINED
        (tham chieu vat da xoa / can chay mo phong), nhan ket qua hien con số
        nay (mau canh bao) thay vi chi bao 'Not determined'. Truyen None de an."""
        try:
            self._current_value = float(value) if value is not None else None
        except (TypeError, ValueError):
            self._current_value = None
        if self.text().strip():
            self._run_validation()

    def set_formula_context(self, doc=None, widget=None):
        """Truyen truc tiep Document + widget chu (phuc vu phan loai thiet ke).
        Neu khong set, FormulaLineEdit tu resolve doc theo chuoi cha."""
        if doc is not None:
            self._doc = doc
        if widget is not None:
            self._owner_widget = widget
        self._run_validation()

    def configure_context(self, allowed_variables: List[str],
                          model_variables: Optional[List[str]] = None,
                          scene=None, excluded_widget=None,
                          doc=None, widget=None):
        """Gộp thiết lập toàn bộ ngữ cảnh công thức và chỉ validate ĐÚNG 1 LẦN
        (thay vì gọi lẻ từng setter kích hoạt 2-3 lần validate + polish)."""
        self.allowed_variables = set(allowed_variables)
        if model_variables is not None:
            self.model_variables = set(model_variables)
        if scene is not None:
            self._scene_ref = scene
        if excluded_widget is not None:
            self._excluded_widget = excluded_widget
        if doc is not None:
            self._doc = doc
        if widget is not None:
            self._owner_widget = widget
        self._run_validation()

    def set_number_expected(self, expect_number: bool):
        """Dat cach phan loai gia tri: True = chi so huu han la DETERMINED (o vi
        tri/kich thuoc/goc); False = moi gia tri phase ra duoc (so/bool/chuoi)
        deu la DETERMINED (o van bang Script/Text - Part F)."""
        self._expect_number = bool(expect_number)
        self._configure_result_label_geometry(self._result_label)
        self._run_validation()

    def design_state(self) -> Optional[str]:
        """Tra ve trang thai thiet ke gan nhat: determined/undetermined/invalid."""
        self._ensure_evaluated()
        return self._design_state

    def _get_document(self):
        """Resolve Document: duoc set truc tiep hoac di nguoc chuoi cha den
        sheet co phuong thuc get_document() (PropertyDialogSheet)."""
        if self._doc is not None:
            return self._doc
        w = self.parentWidget()
        while w is not None:
            gd = getattr(w, "get_document", None)
            if callable(gd):
                try:
                    d = gd()
                except Exception:
                    d = None
                if d is not None:
                    self._doc = d
                    return d
            w = w.parentWidget()
        return None

    def _get_owner_widget(self):
        """Resolve widget dang duoc sua (co _eval_bound_term) de giai neo scene."""
        if self._owner_widget is not None:
            return self._owner_widget
        w = self.parentWidget()
        while w is not None:
            ow = getattr(w, "widget", None)
            if ow is not None and hasattr(ow, "_eval_bound_term"):
                self._owner_widget = ow
                return ow
            w = w.parentWidget()
        return None

    def _self_snapshot_value(self, obj_name: str, token: str):
        """Neu obj_name la CHINH widget dang duoc sua (self), tra ve gia tri SO
        hien tai cua <self>.<token> (hang so tai thoi diem chen) nham tranh tu
        tham chieu gay deadlock. Khong phai self / khong giai ra so -> None.

        Dung chinh _eval_bound_term cua widget (nguon that duy nhat) nen so chen
        vao bang dung gia tri ma bieu thuc symbolic se giai ra luc do."""
        owner = self._get_owner_widget()
        if owner is None or not hasattr(owner, "_eval_bound_term"):
            return None
        names = set()
        n = getattr(owner, "name", "")
        if n:
            names.add(str(n).strip().lower())
        m = getattr(owner, "model", None)
        if m is not None and getattr(m, "name", ""):
            names.add(str(m.name).strip().lower())
        if obj_name.strip().lower() not in names:
            return None
        import math
        is_x = not (token or "").lower().endswith("y")
        # 1. Anchor / hinh hoc (centerx.., x, y, width, height): dung
        #    _eval_bound_term (nguon that duy nhat cua widget).
        try:
            val = owner._eval_bound_term(f"<{obj_name}>.{token}", {}, is_x=is_x)
            f = float(val)
            if math.isfinite(f):
                return f
        except Exception:
            pass
        # 2. Scalar (length/angle/breadth/radius/value/...) -> tu model + hinh hoc.
        return self._self_scalar_value(owner, token)

    def _self_scalar_value(self, owner, token: str):
        """Gia tri HIEN TAI (hang so) cua cac token vo huong cua widget self.
        Dung chung nguon su that `eval_widget_scalar_value` voi runtime & static @o."""
        import math
        from gui.util.widget_snapshot import eval_widget_scalar_value

        v = eval_widget_scalar_value(owner, token)
        if v is not None:
            return v
        model = getattr(owner, "model", None)
        t = (token or "").strip().lower()
        if model is not None:
            for key in (token, t):
                try:
                    f = float(model.get(key, None))
                except (TypeError, ValueError):
                    f = None
                if f is not None and math.isfinite(f):
                    return f
        return None

    def normalize_self_refs(self):
        """Doi MOI tham chieu <chinh-no>.<token> con sot lai trong o thanh HANG
        SO (gia tri hien tai), ke ca text da ton tai tu truoc (luu boi ban code cu
        / file cu). Tham chieu den doi tuong KHAC giu nguyen symbolic (lien ket
        song). <self>.<token> symbolic LUON khong an toan (tu tham chieu vong
        tron: length/angle cua chinh no ph thuoc chinh vi tri dang dinh nghia,
        gay sup doi doi tuong luc preview/sim) -> ep ve so moi khi mo sheet."""
        owner = self._get_owner_widget()
        if owner is None:
            return
        text = self.text()
        if not text or "<" not in text:
            return
        from util.math_util import format_number

        def _repl(m):
            obj_name = (m.group(1) or "").strip()
            token = m.group(2)
            val = self._self_snapshot_value(obj_name, token)
            if val is None:
                return m.group(0)  # khong phai self / khong giai ra so -> giu nguyen
            return format_number(val)

        new_text = re.sub(r"<\s*([^<>]+?)\s*>\.([a-zA-Z0-9_]+)", _repl, text)
        if new_text != text:
            self.setText(new_text)
            self._run_validation()

    def set_validation_enabled(self, enabled: bool):
        """Bật/tắt kiểm tra công thức theo chế độ (vd: Script mode bật/tắt).

        Khi tắt, nội dung được coi là text thô nên LUÔN hợp lệ (không viền đỏ,
        không chặn Save Guard). Dùng cho các ô đổi bản chất theo toggle như
        TextSheet: tắt = chữ thường, bật = biểu thức.
        """
        self._validation_enabled = enabled
        if not enabled:
            self._is_valid = True
            self._last_error_message = ""
            self._last_warning_message = ""
            self._severity = SEVERITY_OK
            self._update_appearance("neutral", "")
            self.validation_changed.emit(True, "", SEVERITY_OK)
            self._clear_result_label()
        else:
            self._run_validation()

    def is_valid(self) -> bool:
        """Kiểm tra xem biểu thức hiện tại có được phép lưu không (dùng cho Save
        Guard). WARN (thiếu biến/kết nối sửa được ngoài dialog) vẫn trả True."""
        if not self._validation_enabled:
            return True
        text = self.text().strip()
        if not text:
            return self._effective_allow_empty()
        valid, _, sev = self.validate_formula(
            text, self.allowed_variables, self.model_variables, self.scope,
            known_props=self._known_ref_props(),
            allow_empty=self._effective_allow_empty(),
            allow_object_refs=(self.scope == "animation" and self.effective_object_ref_mode() != "none"),
        )
        # 0.8.4: BLOCK only chan luu (WARN van cho luu)
        return valid and sev != SEVERITY_BLOCK

    def get_error_message(self) -> str:
        """Trả về thông báo lỗi CHẶN (block) gần nhất (rỗng nếu chỉ warn/valid)."""
        self._ensure_evaluated()
        return self._last_error_message

    def get_warning_message(self) -> str:
        """Trả về thông báo cảnh báo (warn) gần nhất (rỗng nếu không có)."""
        self._ensure_evaluated()
        return self._last_warning_message

    def severity(self) -> str:
        """Trả về mức độ nghiêm trọng hiện tại: ok | warn | block."""
        self._ensure_evaluated()
        return self._severity

    def _ensure_evaluated(self):
        """Debounce khien trang thai dem (error/warn/severity) tre hon van ban
        neu user bam OK ngay sau khi go. Goi dong bo _run_validation khi
        text doi tu lan danh gia gan nhat → getters luon trung thuc."""
        if self._validation_enabled and self.text().strip() != self._evaluated_text:
            self._run_validation()

    def _on_text_changed(self, text: str):
        self._debounce_timer.start()
        self._update_pretty_overlay()

    def _effective_time_variables(self) -> Set[str]:
        """Trả về tập biến thời gian hiện hành theo Project Options (mặc định {'t', 'dt'})."""
        doc = self._get_document()
        settings = getattr(doc, "settings", None) if doc is not None else None
        if settings is not None and hasattr(settings, "get_string"):
            try:
                var_t = (settings.get_string(ATTR_IMPLICIT_VARIABLE, "t") or "t").strip()
                if var_t and var_t.isidentifier():
                    return {var_t, f"d{var_t}"}
            except Exception:
                pass
        return set(TIME_VARIABLES)

    def _run_validation(self):
        self._evaluated_text = self.text().strip()
        if not self._validation_enabled:
            self._is_valid = True
            self._last_error_message = ""
            self._last_warning_message = ""
            self._severity = SEVERITY_OK
            self._update_appearance("neutral", "")
            self.validation_changed.emit(True, "", SEVERITY_OK)
            self._clear_result_label()
            return
        text = self.text().strip()
        if not text:
            if self._effective_allow_empty():
                self._is_valid = True
                self._last_error_message = ""
                self._last_warning_message = ""
                self._severity = SEVERITY_OK
                self._update_appearance("neutral", "")
                self.validation_changed.emit(True, "", SEVERITY_OK)
                self._clear_result_label()
            else:
                self._is_valid = False
                self._last_error_message = tr("formula.err_empty", "Expression cannot be empty")
                self._last_warning_message = ""
                self._severity = SEVERITY_BLOCK
                self._update_appearance(
                    "invalid" if getattr(self, "_errors_visible", False) else "neutral",
                    self._last_error_message,
                )
                self.validation_changed.emit(False, self._last_error_message, SEVERITY_BLOCK)
                self._clear_result_label()
            return

        effective_allowed = set(self.allowed_variables) | self._effective_time_variables()
        ok, msg, severity = self.validate_formula(
            text, effective_allowed, self.model_variables, self.scope,
            known_props=self._known_ref_props(),
            allow_empty=self._effective_allow_empty(),
            allow_object_refs=(self.scope == "animation" and self.effective_object_ref_mode() != "none"),
        )

        # Section 6: Kiem tra ten doi tuong <Name> co ton tai tren scene khong (WARN)
        scene = self._get_scene() if self.scope == "animation" else None
        if ok and severity == SEVERITY_OK and scene:
            obj_refs = re.findall(r"<([\w\s]+)>", text)
            if obj_refs:
                scene_names = set()
                from gui.widget.widget import Widget
                for it in scene.items():
                    if isinstance(it, Widget) and getattr(it, "name", ""):
                        scene_names.add(it.name.strip().lower())
                for ref in obj_refs:
                    if ref.strip().lower() not in scene_names:
                        msg = tr("formula.warn_object_not_found",
                                 "Object '{name}' not found in scene", name=ref.strip())
                        severity = SEVERITY_WARN
                        break

        # Section 6b: <Name> thieu .property -> runtime lang le dung TAM object.
        # Canh bao de nguoi dung biet ro gia tri nao se duoc lay (khong con 'valid' mo ho).
        if ok and severity == SEVERITY_OK:
            bare_refs = re.findall(r"<([\w\s]+)>(?!\s*\.)", text)
            if bare_refs:
                ref = bare_refs[0].strip()
                msg = tr("formula.warn_bare_object",
                         "Object '{name}' has no .property — its center ({name}.centerx / .centery) will be used",
                         name=ref)
                severity = SEVERITY_WARN

        # Section 6c (0.8.4): prop/gia tri khong ton tai tren vat duoc kiem
        # TRONG validate_formula (known_props) de Save Guard cung phat hiên.

        self._is_valid = ok
        self._severity = severity
        self._last_error_message = msg if severity == SEVERITY_BLOCK else ""
        self._last_warning_message = msg if severity == SEVERITY_WARN else ""

        if severity == SEVERITY_BLOCK:
            self._update_appearance("invalid", msg)
        elif severity == SEVERITY_WARN:
            self._update_appearance("warning", msg)
        else:
            # 0.7.6: cong thuc dung -> trang thai TRUNG TINH, khong con nhãn
            # "Valid static numerical value"/"Valid expression" chay lien tuc
            # ben duoi o. Chi loi moi duoc hien (khi da arm).
            self._update_appearance("neutral", "")
        self.validation_changed.emit(ok, msg if severity != SEVERITY_OK else "", severity)
        self._update_result_label(text, severity)

    def _clear_result_label(self):
        """Xoa noi dung nhan ket qua nhung giu nguyen khe co dinh (khi field dang bat)
        de cot ket qua khong co/gian lam giat bo cuc."""
        self._design_state = None
        if self._result_label is not None:
            self._result_label.setText("")
            self._result_label.setToolTip("")
            if not self.isEnabled() or self.scope != "animation":
                self._result_label.setVisible(False)
            if self._result_label.property("state") not in (None, ""):
                self._result_label.setProperty("state", "")
                self._result_label.style().polish(self._result_label)

    def _set_result_text(self, text: str, state: str, tooltip: str = ""):
        """Cap nhat nhan ket qua + mau qua dynamic property 'state' (co dinh be rong, tu elide)."""
        lbl = self._result_label
        if lbl is None:
            return
        avail_w = max(24, lbl.width() - 6)
        shown = lbl.fontMetrics().elidedText(text, Qt.TextElideMode.ElideRight, avail_w) if text else ""
        lbl.setText(shown)
        lbl.setToolTip(tooltip or (text if shown != text else ""))
        lbl.setVisible(self.isEnabled() and self.scope == "animation")
        if lbl.property("state") != state:
            lbl.setProperty("state", state)
            lbl.style().polish(lbl)

    def _update_result_label(self, text: str, severity: str):
        """Phan loai 3 trang thai luc thiet ke va cap nhat nhan ket qua (Part D).

        Thong nhat hien thi (Huong 2): nhan ben phai CHI hien gia tri tinh toan
        ('= 334', '= —' khi loi, '= ?' khi can chay mo phong); toan bo thong bao
        loi chi tiet nam duy nhat o dong formulaStatusLabel ben duoi o.
        """
        if self._result_label is None:
            return
        if self.scope != "animation" or not self.isEnabled():
            self._clear_result_label()
            return
        if not text.strip():
            self._clear_result_label()
            return
        if severity == SEVERITY_BLOCK:
            self._design_state = "invalid"
            err = getattr(self, "_last_error_message", "")
            self._set_result_text("= \u2014", "invalid", tooltip=err)
            return
        from gui.input.formula_state_classifier import (
            classify_formula, FormulaState,
        )
        state, value = classify_formula(
            text,
            doc=self._get_document(),
            scene=self._get_scene(),
            widget=self._get_owner_widget(),
            expect_number=self._expect_number,
        )
        self._design_state = state
        if state == FormulaState.DETERMINED:
            if self._expect_number:
                from util.math_util import format_number
                shown = format_number(value, 2)
            else:
                shown = str(value)
            self._set_result_text(
                tr("formula.result_value", "= {value}", value=shown), "determined"
            )
        elif state == FormulaState.UNDETERMINED:
            undetermined_tip = tr(
                "formula.result_undetermined",
                "Not determined (needs simulation)",
            )
            if self._expect_number and self._current_value is not None:
                # Cong thuc chua giai duoc luc thiet ke -> hien GIA TRI HIEN TAI
                # tren workspace (mau ho phach), chi tiet nam o tooltip.
                from util.math_util import format_number
                self._set_result_text(
                    tr("formula.result_value", "= {value}",
                       value=format_number(self._current_value, 2)),
                    "current",
                    tooltip=undetermined_tip,
                )
            else:
                self._set_result_text("= ?", "current", tooltip=undetermined_tip)
        else:  # INVALID
            self._set_result_text("= \u2014", "invalid")

    def _known_ref_props(self) -> Optional[Set[str]]:
        """Tap ten thuoc tinh (MAI HIEM hoa) cua vat dang bi tham chieu trong
        cong thuc, lay tu scene (animation scope). Tra None khi khong co scene
        hoac khong tham chieu vat nao — validate_formula se bo qua buoc kiem
        tra prop (0.8.4).
        """
        if self.scope != "animation":
            return None
        refs = [m[0] for m in _REF_PROP_RE.findall(self.text()) if m[0]]
        if not refs:
            return None
        scene = self._get_scene()
        if scene is None:
            return None
        from gui.widget.widget import Widget
        props: Set[str] = set()
        for item in scene.items():
            if not isinstance(item, Widget) or not getattr(item, "name", ""):
                continue
            nm = item.name.strip().lower()
            if any(nm == r.strip().lower() for r in refs):
                for tok, _grp in catalog_for_widget(item):
                    props.add(tok.lower())
        if not props:
            return None
        # getattr la accessor chung (value/text/color/...), khong nam trong
        # catalog theo loai -> luon duoc chap nhan.
        props.add("getattr")
        return props

    @classmethod
    def validate_formula(
        cls,
        expr: str,
        allowed_vars: Optional[Set[str]] = None,
        model_vars: Optional[Set[str]] = None,
        scope: str = "model",
        known_props: Optional[Set[str]] = None,
        allow_empty: Optional[bool] = None,
        allow_object_refs: bool = True,
    ) -> tuple[bool, str, str]:
        """
        Kiem tra tinh hop le cua bieu thuc toan hoc theo Scope.
        Tra ve: (ok, message, severity) voi ok = (severity != BLOCK).
        severity ∈ {SEVERITY_OK, SEVERITY_WARN, SEVERITY_BLOCK}.

        known_props (0.8.4): tap ten thuoc tinh/goi duoc MAI HIEM hoa cua vat
        dang duoc tham chieu (tu scene, neu lay duoc). Token `get*` duoc
        normalize thuy nen cu phap luon dung -> chi so voi known_props moi
        phat hiên getter gay ra (`getCenteX`). De None = khong kiem tra.
        """
        clean_expr = expr.strip()
        can_empty = (scope == "animation") if allow_empty is None else bool(allow_empty)
        if not clean_expr:
            return (True, "", SEVERITY_OK) if can_empty else (False, tr("formula.err_empty"), SEVERITY_BLOCK)

        # 0. Nếu trong Scope Animation: Cho phép số tĩnh thuần túy (e.g. 100, -25.5, 0)
        if scope == "animation":
            try:
                float(clean_expr)
                # 0.7.6: hop le thi tra message rong (khong phat "Valid ...").
                return True, "", SEVERITY_OK
            except ValueError:
                pass  # Không phải số tĩnh thuần túy -> Tiếp tục kiểm tra biểu thức công thức

        # Hỗ trợ gán câu lệnh điều kiện PASCL kiểu: "expr; if cond then var:=val"
        if ";" in clean_expr:
            parts = [p.strip() for p in clean_expr.split(";") if p.strip()]
            warn_msg = ""
            for p in parts:
                if p.lower().startswith("if "):
                    continue
                _v, m, sev = cls.validate_formula(
                    p, allowed_vars, model_vars, scope, known_props=None)
                if sev == SEVERITY_BLOCK:
                    return False, m, SEVERITY_BLOCK
                if sev == SEVERITY_WARN and not warn_msg:
                    warn_msg = m
            if warn_msg:
                return True, warn_msg, SEVERITY_WARN
            return True, "", SEVERITY_OK

        # 1. Kiểm tra cặp ngoặc cơ bản
        open_parens = clean_expr.count("(")
        close_parens = clean_expr.count(")")
        if open_parens > close_parens:
            return False, tr("formula.err_missing_close_paren", count=open_parens - close_parens), SEVERITY_BLOCK
        elif close_parens > open_parens:
            return False, tr("formula.err_extra_close_paren", count=close_parens - open_parens), SEVERITY_BLOCK

        # (Bỏ kiểm tra cân bằng `<` vs `>` vì `<` và `>` còn là toán tử so sánh
        #  trong biểu thức điều kiện `x < 0`, `t >= 5`, ... . Widget-ref `<obj>`
        #  sai cú pháp sẽ bị AST bắt ở bước 3.)

        # Kiểm tra toán tử liên tiếp không hợp lệ.
        # 0.8.4: `**` la phep muu (ket hop ^ -> ** o buoc 2) -> KHONG bi coi la
        # toan tu lien tiep; cac cap dan 2 dau cua `**` (a ** * b) van bi AST chan.
        if re.search(r"\+\+|-{2,}|//|[-+/][*]|[+*/][/]|[*][/+]", clean_expr):
            return False, tr("formula.err_operators"), SEVERITY_BLOCK

        # 2. Chuẩn hóa biểu thức
        #    a) Dạng `<obj>` hoặc `<obj>.prop` / `<obj>.method()` — chi normalize
        #       khi cho phep tham chieu vat the song (anim_geo). O che do thuan cong thuc
        #       (Event Board / Plotter3D / Model khong live-ref), giu nguyen de AST bat loi.
        if allow_object_refs:
            norm_expr = re.sub(
                r"<([\w\s]+)>(?:(?i:\.(?:get[a-zA-Z0-9_]*|" + REF_PROPERTY_ALT + r")(?:\(\))?))?",
                r"__WIDGET__", clean_expr)
            if scope == "animation":
                norm_expr = re.sub(r"\b([a-zA-Z_]\w*)\.[A-Za-z_]\w*(?:\(\))?", r"__WIDGET__", norm_expr)
            else:
                norm_expr = re.sub(r"\b([a-zA-Z_]\w*)\.(x|y|w|h|width|height|pos|center|top|bottom|left|right)(?:\(\))?\b", r"__WIDGET__", norm_expr)
        else:
            if re.search(r"<[A-Za-z_]\w*>\s*\.|(?:^|[+\-*/(,=])\s*<[A-Za-z_]\w*>", clean_expr):
                return False, tr(
                    "formula.err_obj_ref_not_allowed",
                    "Object attribute references are not supported in this field",
                ), SEVERITY_BLOCK
            norm_expr = clean_expr
        norm_expr = norm_expr.replace("^", "**")

        # 3. Phân tích cú pháp AST
        try:
            tree = ast.parse(norm_expr, mode="eval")
        except SyntaxError as e:
            low = (e.msg or "").lower()
            # Chuỗi ký tự chưa đóng dấu nháy (vd: "abc) - bắt qua AST để tránh
            # đếm nháy thủ công gây nhận oan cho chuỗi có dấu apostrophe.
            if "unterminated" in low or "eol while scanning" in low:
                return False, tr("formula.err_unterminated_string",
                                 "Unterminated string literal (missing closing quote)"), SEVERITY_BLOCK
            msg = e.msg or tr("formula.err_syntax_incomplete", "Incomplete expression")
            if "unexpected eof" in low or "was never closed" in low:
                msg = tr("formula.err_syntax_incomplete", "Incomplete expression")
            elif "invalid syntax" in low:
                msg = tr("formula.err_syntax_invalid", "Invalid syntax")
            return False, tr("formula.err_syntax", msg=msg), SEVERITY_BLOCK
        except Exception as e:
            return False, tr("formula.err_syntax", msg=str(e)), SEVERITY_BLOCK

        if not allow_object_refs:
            for node in ast.walk(tree):
                if isinstance(node, ast.Attribute):
                    return False, tr(
                        "formula.err_obj_ref_not_allowed",
                        "Object attribute references are not supported in this field",
                    ), SEVERITY_BLOCK

        # 4. Kiểm tra các biến và hàm sử dụng
        names = [n.id for n in ast.walk(tree) if isinstance(n, ast.Name)]
        # 0.8.4: ten dung sau dau cham (vat.prop) khong phai bien -> khong dem
        # vao tap goi ham (neu khong `<a>.centerx` bi bao nham la ham 'centerx').
        prop_names = {p for (_o, p) in _BARE_DOT_RE.findall(clean_expr)}
        called = {
            n.func.id for n in ast.walk(tree)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
            and n.func.id != "__WIDGET__" and n.func.id not in prop_names
        }
        unknown_vars = []
        unconnected_model_vars = []
        unexported_model_vars = []
        recognized_vars = []
        unknown_funcs = []

        for name in names:
            if name == "__WIDGET__":
                recognized_vars.append(tr("formula.linked_object"))
                continue
            if name in MATH_FUNCTIONS or name in MATH_CONSTANTS or name in TIME_VARIABLES:
                continue
            # 0.8.4: `foo(...)` dang GOI HAM -> bao ham, khong bao bien
            if name in called:
                unknown_funcs.append(name)
                continue
            # Kiem tra bien trong danh sach bien hop le
            if allowed_vars is not None and name in allowed_vars:
                recognized_vars.append(name)
                continue
            if model_vars is not None and name in model_vars:
                if scope == "animation":
                    unexported_model_vars.append(name)
                else:
                    unconnected_model_vars.append(name)
                continue
            # 0.9.0: chi ten KHONG thuoc tap nao moi la bien chua dinh nghia.
            # Loop cu thieu `continue` sau nhanh model_vars nen bien da ton
            # tai (vd hang so c1) bi khai gian them vao unknown_vars -> bao
            # oan "c1 isn't defined yet" che mat canh bao noi day that.
            unknown_vars.append(name)

        # Ba truong hop bien/tham chieu chua du dung: cu phap DUNG, chi thieu
        # ket noi co the bo sung NGOAI hop thoai → WARN (vien vang, van cho
        # luu — parity JPAKMA, runtime tri hon cho den khi bien xuat hien).
        # Thu tu kiem tra: ham -> prop -> bien -> unconnected -> unexported.
        # (Prop sai nghiem trong hon 'bien chua dinh nghia' vi no khong the
        # tu dung khi tao them bien.)
        if unknown_funcs:
            unique_funcs = list(dict.fromkeys(unknown_funcs))
            return True, tr("formula.warn_unknown_func", vars=', '.join(unique_funcs)), SEVERITY_WARN

        # 5. (0.8.4) Ten thuoc tinh tren vat: `get*` duoc normalize thuy nen
        #    AST khong phat hiên -> so voi token runtime + danh sach getter
        #    that; neu biet known_props cua vat thi so ca cac token khac.
        #    `<vat>` tran (khong co dau cham) khong co prop de kiem.
        unknown_props = []
        for obj_name, prop in _REF_PROP_RE.findall(clean_expr):
            if not prop:
                continue
            plow = prop.lower()
            if plow in REF_PROPERTY_TOKENS:
                continue
            if plow.startswith("get"):
                if not _is_known_getter(prop):
                    unknown_props.append((obj_name, prop))
            elif known_props is not None and plow not in known_props:
                unknown_props.append((obj_name, prop))
        if unknown_props:
            obj_name, prop = unknown_props[0]
            return True, tr(
                "formula.warn_unknown_prop",
                prop=prop, obj=(obj_name.strip() or "?"), hint=REF_PROPERTY_HINT
            ), SEVERITY_WARN

        if unknown_vars:
            unique_unknown = list(dict.fromkeys(unknown_vars))
            return True, tr("formula.warn_undefined_var", vars=', '.join(unique_unknown)), SEVERITY_WARN

        if unconnected_model_vars:
            unique_unconn = list(dict.fromkeys(unconnected_model_vars))
            return True, tr("formula.warn_unconnected_var", vars=', '.join(unique_unconn)), SEVERITY_WARN

        if unexported_model_vars:
            unique_unexp = list(dict.fromkeys(unexported_model_vars))
            return True, tr("formula.warn_unexported_var", vars=', '.join(unique_unexp)), SEVERITY_WARN

        # 0.7.6: bieu thuc hop le -> message rong (khong liet ke bien da dung
        # ngay duoi o; danh sach bien chi con o tooltip/help neu can).
        return True, "", SEVERITY_OK

    def _update_appearance(self, state: str, message: str):
        """Cập nhật màu sắc viền và nhãn chú thích.

        Style được quản lý tập trung trong resources/style/dialog.qss
        thông qua dynamic property 'formulaState' (valid/warning/invalid/neutral).

        0.7.6: 'valid' được quy về 'neutral' — hợp lệ thì ô trông bình thường,
        chỉ lỗi/cảnh báo mới tô màu và hiện chữ.
        """
        if state == "valid":
            state = "neutral"
        # Chỉ unpolish/polish khi formulaState thật sự đổi (tránh hàng trăm lần re-polish vô ích lúc mở dialog).
        if self.property("formulaState") != state:
            self.setProperty("formulaState", state)
            self.style().unpolish(self)
            self.style().polish(self)

        if state in ("invalid", "warning"):
            self.setToolTip(f"⚠ {message}")
        else:  # neutral
            if self.toolTip():
                self.setToolTip("")

        if self.status_label:
            if hasattr(self.status_label, "set_status_content"):
                text = f"⚠ {message}" if (state in ("invalid", "warning") and message) else ""
                self.status_label.set_status_content(text, state if text else "neutral")
                self.status_label.setVisible(bool(text))
            else:
                if self.status_label.property("status") != state:
                    self.status_label.setProperty("status", state)
                    self.status_label.style().unpolish(self.status_label)
                    self.status_label.style().polish(self.status_label)
                if state in ("invalid", "warning"):
                    self.status_label.setText(f"⚠ {message}")
                else:
                    if self.status_label.text():
                        self.status_label.setText("")

    # ========== BỘ XỬ LÝ QUICK-TRIGGER (@f, @v, @) ==========

    def focusOutEvent(self, event):
        """An popup goi y khi o nhap mat focus.

        Popup dung co che grab cua Qt.Popup (nay da bo de khong cup focus),
        nen phai tu dong dong khi nguoi dung click ra ngoai.
        """
        if self._completer.isVisible():
            self._completer.hide()
        super().focusOutEvent(event)
        # Roi khoi o -> hien lai cong thuc duoi dang KY HIEU TOAN HOC.
        self._update_pretty_overlay()

    def focusInEvent(self, event):
        """Vao soan thao -> an lop phu de thay dung van ban tho dang go."""
        super().focusInEvent(event)
        self._pretty_overlay.hide()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._sync_pretty_overlay_geometry()

    def showEvent(self, event):
        super().showEvent(event)
        self._update_pretty_overlay()

    def changeEvent(self, event):
        """Ô nhập bị bật/tắt hoặc đổi font -> cập nhật lớp phủ và giữ kích thước nhãn kết quả."""
        super().changeEvent(event)
        if event.type() == QEvent.Type.EnabledChange:
            self._update_pretty_overlay()
            if self._result_label is not None:
                self._result_label.setVisible(self.isEnabled() and self.scope == "animation")
        elif event.type() in (QEvent.Type.FontChange, QEvent.Type.StyleChange):
            if self._result_label is not None:
                self._configure_result_label_geometry(self._result_label)

    def _sync_pretty_overlay_geometry(self):
        """Cho lớp phủ phủ kín phần nội dung bên trong viền ô nhập."""
        overlay = getattr(self, "_pretty_overlay", None)
        if overlay is not None:
            overlay.setGeometry(self.rect().adjusted(2, 2, -2, -2))

    def _update_pretty_overlay(self):
        """Bật/tắt lớp phủ ký hiệu toán học theo trạng thái focus và nội dung."""
        overlay = getattr(self, "_pretty_overlay", None)
        if overlay is None:
            return
        if self.hasFocus() or not self.isEnabled():
            overlay.hide()
            return
        raw = self.text().strip()
        if not raw:
            overlay.hide()
            return
        from util.formula_pretty import is_plain, to_pretty_html
        if is_plain(raw):
            overlay.hide()
            return
        self._sync_pretty_overlay_geometry()
        # Kế thừa ĐÚNG phông / cỡ chữ của ô nhập: trước đây lớp phủ hard-code
        # 'Cambria Math' 11pt nên công thức "tự đổi phông" ngay khi rời ô.
        font = self.font()
        point_size = font.pointSizeF()
        if point_size and point_size > 0:
            overlay.setText(to_pretty_html(raw, font.family(), point_size, "pt"))
        else:
            pixel_size = font.pixelSize()
            overlay.setText(to_pretty_html(raw, font.family(),
                                           pixel_size if pixel_size > 0 else None, "px"))
        overlay.setFont(font)
        overlay.show()
        overlay.raise_()

    def keyPressEvent(self, event: QKeyEvent):
        if self._completer.isVisible():
            if event.key() == Qt.Key.Key_Up:
                self._completer.select_previous()
                return
            elif event.key() == Qt.Key.Key_Down:
                self._completer.select_next()
                return
            elif event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Tab):
                if self._completer.select_current():
                    return
            elif event.key() == Qt.Key.Key_Escape:
                self._completer.hide()
                return

        super().keyPressEvent(event)
        self._check_and_trigger_completer()

    def _check_and_trigger_completer(self):
        """Kiem tra con tro dung sau trigger @f, @v, @o hoac @ don (menu nhom) hay khong.
        Cung ho tro coord sub-popup khi user da go `<Ball>.` (khong can @)."""
        text_before_cursor = self.text()[:self.cursorPosition()]

        # Khop cac mau: @f..., @v..., @o..., hoac @... (chu hoa F/V/O cung duoc)
        match = re.search(r"@([fFvVoO])?([a-zA-Z0-9_]*)$", text_before_cursor)

        # Coord sub-popup: user go `.` (tiep theo co the go chu de tim) sau <ObjectName>
        # -> hien 10 property, lọc live kieu 'chua' (contains) theo query.
        coord_trigger = re.search(r"<([\w\s]+)>\.([a-zA-Z0-9_]*)$", text_before_cursor)

        if not match and not coord_trigger:
            if self._completer.isVisible():
                self._completer.hide()
            return

        trigger_mode = match.group(1).lower() if (match and match.group(1)) else ""
        query = match.group(2) if (match and match.group(2)) else ""
        if coord_trigger and not query:
            query = coord_trigger.group(2)

        items = []

        # 0. Gõ @ đơn (chưa có ký tự sau) -> hiện MENU CHON NHOM, khong liet ke doan bo.
        #    Gõ tiếp v/f/o (hoac click chon 1 dong) se vao thang nhom do.
        ref_mode = self.effective_object_ref_mode()
        if match and trigger_mode == "" and query == "":
            var_cat_desc = (
                tr("completer.cat_variables_static", "Model variables (insert static value)")
                if self._var_ref_mode == "static"
                else tr("completer.cat_variables", "Access variables")
            )
            items.append(("@v", COMPLETER_BADGE_COLORS["var"], "@v", var_cat_desc, False))
            items.append(("@f", COMPLETER_BADGE_COLORS["fn"], "@f",
                          tr("completer.cat_functions", "Access functions"), False))
            if ref_mode == "live" and self._get_scene():
                items.append(("@o", COMPLETER_BADGE_COLORS["obj"], "@o",
                              tr("completer.cat_objects", "Access scene objects (live link)"), False))
            elif ref_mode == "static" and (self._get_animation_scene() or self._get_scene()):
                items.append(("@o", COMPLETER_BADGE_COLORS["obj"], "@o",
                              tr("completer.cat_objects_static", "Animation objects (insert static value)"), False))
            self._completer.set_items(items)
            cursor_rect = self.cursorRect()
            global_pos = self.mapToGlobal(cursor_rect.bottomLeft()) + QPoint(0, 4)
            self._completer.filter_and_show("", global_pos)
            return

        # 1. Nếu mode là 'f': Chỉ hàm số (lọc gọn không trùng alias; chỉ gợi ý format/str ở ô văn bản)
        if match and trigger_mode == "f":
            fn_list = list(MATH_FUNCTIONS_NUMERIC_SUGGESTIONS)
            if not self._expect_number:
                fn_list.extend(MATH_FUNCTIONS_TEXT_EXTRA)
            for fn in sorted(fn_list):
                items.append(("fn", COMPLETER_BADGE_COLORS["fn"], fn, tr("completer.badge_fn", name=fn), True))

        # 2. Neu mode la 'v': uu tien BIEN (lien ket/scene) len truoc, roi bien
        #    thoi gian (theo Project Options) va hang so chuan (pi, e — khong lap PI/Pi/E).
        if match and trigger_mode == "v":
            scope_desc = tr("completer.scope_model") if self.scope == "model" else tr("completer.scope_anim")
            seen: Set[str] = set()

            # 2a. Cac bien hop le theo ngu canh (lien ket day / output animation).
            #     Khi var_ref_mode="static" (vd Null point), mo ca bien model chua export
            #     de nguoi dung trich xuat nhanh gia tri so (x0, y0, g, L0...).
            var_pool = (
                set(self.allowed_variables) | set(self.model_variables)
                if self._var_ref_mode == "static"
                else set(self.allowed_variables)
            )
            static_fmt = None
            static_cls = None
            if self._var_ref_mode == "static":
                from gui.input.formula_state_classifier import classify_formula, FormulaState
                from util.math_util import format_number as _fmt_num
                static_cls = (classify_formula, FormulaState)
                static_fmt = _fmt_num
            for var_name in sorted(var_pool):
                desc = scope_desc
                if static_cls is not None:
                    try:
                        st, val = static_cls[0](
                            var_name,
                            doc=self._get_document(),
                            scene=self._get_scene(),
                            widget=self._get_owner_widget(),
                            expect_number=True,
                        )
                        if st == static_cls[1].DETERMINED and val is not None:
                            desc = f"= {static_fmt(val)}"
                    except Exception:
                        pass
                items.append(("var", COMPLETER_BADGE_COLORS["var"], var_name, desc, False))
                seen.add(var_name.lower())

            # 2b. Bien thoi gian ngam dinh (t, dt hoac ten tuy bien trong Project Options).
            for tv in sorted(self._effective_time_variables()):
                if tv.lower() in seen:
                    continue
                items.append(("var", COMPLETER_BADGE_COLORS["var"], tv,
                              tr("completer.badge_time", "Time"), False))
                seen.add(tv.lower())

            # 2c. Hang so toan hoc chuan (pi, e): bo qua ten da nam trong nhom bien.
            for const in MATH_CONSTANTS_SUGGESTIONS:
                if const.lower() in seen:
                    continue
                items.append(("const", COMPLETER_BADGE_COLORS["const"], const, tr("completer.badge_const"), False))

        # 3. Mode 'o':
        #    - ref_mode="none"  : khong hien @o (tranh lan lon o cac o khong dung vat the)
        #    - ref_mode="static": đối tượng trên Tab Animation -> LUÔN CHÈN GIÁ TRỊ SỐ TĨNH
        #    - ref_mode="live"  : vật khác -> liên kết sống <obj>.prop; chính mình -> số tĩnh
        anim_scene = (
            (self._get_scene() if self.scope == "animation" else self._get_animation_scene())
            if ref_mode != "none"
            else None
        )
        if anim_scene is None and ref_mode == "static":
            anim_scene = self._get_scene()
        if match and trigger_mode == "o" and ref_mode != "none" and anim_scene:
            from gui.widget.widget import Widget
            for w in anim_scene.items():
                if isinstance(w, Widget) and getattr(w, "name", ""):
                    if getattr(w, "_is_handle", False) or getattr(w, "_is_modifier", False):
                        continue
                    cls_name = w.__class__.__name__.replace("Widget", "")
                    if ref_mode == "static":
                        cls_name = f"{cls_name} → " + tr("completer.static_value_hint", "static value")
                    elif self._excluded_widget is not None and w is self._excluded_widget:
                        cls_name = tr("completer.self_hint",
                                      "this object \u2192 fixed value")
                    else:
                        cls_name = f"{cls_name} → " + tr("completer.live_ref_hint", "live link")
                    items.append(("obj", COMPLETER_BADGE_COLORS["obj"],
                                  f"<{w.name}>", cls_name, False))

        # 4. Coord sub-popup (sau `<Name>.`): liet ke thuoc tinh SO theo LOAI doi tuong.
        if coord_trigger and ref_mode != "none":
            obj_name = coord_trigger.group(1).strip()
            target_w = self._find_widget_in_scene(anim_scene, obj_name)
            catalog = catalog_for_widget(target_w)  # target_w=None -> fallback 'unknown'
            ordered = []
            for grp in REF_GROUP_ORDER:
                ordered.extend([(tok, g) for (tok, g) in catalog if g == grp])
            ordered.extend([(tok, g) for (tok, g) in catalog if g not in REF_GROUP_ORDER])
            seen_tok: Set[str] = set()
            from gui.util.widget_snapshot import eval_widget_snapshot_value, unit_label_for_token
            from util.math_util import format_number
            is_self_target = (
                target_w is not None
                and self._excluded_widget is not None
                and target_w is self._excluded_widget
            )
            use_static_preview = (ref_mode == "static") or is_self_target
            for tok, grp in ordered:
                if tok in seen_tok:
                    continue
                seen_tok.add(tok)
                badge = REF_GROUP_LABELS.get(grp, grp)
                if use_static_preview and target_w is not None:
                    val = eval_widget_snapshot_value(target_w, tok)
                    if val is None:
                        continue
                    unit = unit_label_for_token(tok)
                    unit_suffix = f" {unit}" if unit else ""
                    desc = f"= {format_number(val)}{unit_suffix} ({tr('completer.static_value_hint', 'static value')})"
                else:
                    desc = f"<{obj_name}>.{tok}  ({tr('completer.live_ref_hint', 'live link')})"
                items.append((badge, COMPLETER_BADGE_COLORS["obj"], tok, desc, False))

        if not items:
            self._completer.hide()
            return

        self._completer.set_items(items)

        # Tính toán vị trí hiển thị popup ngay dưới con trỏ soạn thảo
        cursor_rect = self.cursorRect()
        global_pos = self.mapToGlobal(cursor_rect.bottomLeft()) + QPoint(0, 4)
        self._completer.filter_and_show(query, global_pos)

    def _on_completer_selected(self, text: str, is_function: bool):
        """Khi người dùng chọn một mục trong popup completer."""
        cur_pos = self.cursorPosition()
        text_before_cursor = self.text()[:cur_pos]
        text_after_cursor = self.text()[cur_pos:]

        # Tim va xoa chuoing trigger @... truoc con tro (bao gom o, ca chu hoa)
        match = re.search(r"@([fFvVoO])?([a-zA-Z0-9_]*)$", text_before_cursor)
        if match:
            prefix = text_before_cursor[:match.start()]
        else:
            # Coord sub-selection: user đa go <Ball>. (+ chu tim kiem) → thay bang <Ball>.<prop>
            coord_match = re.search(r"(<([\w\s]+)>\.)([a-zA-Z0-9_]*)$", text_before_cursor)
            if coord_match:
                prefix = text_before_cursor[:coord_match.start()]
                obj_part = coord_match.group(1)  # "<Ball>."
                obj_name = (coord_match.group(2) or "").strip()
                # 1) ref_mode="static" (Tab Model / anim_expr): LUON chen THANG CON SO TINH
                #    tu Tab Animation, TUYET DOI KHONG chen tham chieu song <obj>.prop
                #    de dam bao 0% deadlock, 0% hong RK4, 100% tuong thich .pap.
                ref_mode = self.effective_object_ref_mode()
                if ref_mode == "static":
                    from gui.util.widget_snapshot import eval_widget_snapshot_value
                    from util.math_util import format_number
                    anim_sc = self._get_animation_scene() or self._get_scene()
                    target_w = self._find_widget_in_scene(anim_sc, obj_name)
                    const_val = eval_widget_snapshot_value(target_w, text)
                    if const_val is not None:
                        num_str = format_number(const_val)
                        new_text = prefix + num_str + text_after_cursor
                        self.setText(new_text)
                        self.setCursorPosition(len(prefix + num_str))
                        self._run_validation()
                    return
                if ref_mode == "none":
                    return
                # 2) ref_mode="live" (anim_geo): Neu doi tuong la CHINH widget dang sua -> chen HANG SO hien tai
                const_val = self._self_snapshot_value(obj_name, text)
                if const_val is not None:
                    from util.math_util import format_number
                    num_str = format_number(const_val)
                    new_text = prefix + num_str + text_after_cursor
                    self.setText(new_text)
                    self.setCursorPosition(len(prefix + num_str))
                    self._run_validation()
                    return
                # Insert property name sau <Ball>.
                new_text = prefix + obj_part + text + text_after_cursor
                self.setText(new_text)
                self.setCursorPosition(len(prefix + obj_part + text))
                self._run_validation()
                return
            else:
                prefix = text_before_cursor

        # Chon tu MENU NHOM ("@v"/"@f"/"@o"): giu nguyen trigger va mo lai nhom do.
        if text.startswith("@"):
            new_text = prefix + text + text_after_cursor
            self.setText(new_text)
            self.setCursorPosition(len(prefix + text))
            self._run_validation()
            # Tu dong mo danh sach cua nhom vua chon (section 1/2/3 ben tren)
            QTimer.singleShot(50, self._check_and_trigger_completer)
            return

        # Object selection: <Ball> → insert "<Ball>." roi hien coord popup
        if text.startswith("<") and text.endswith(">"):
            insert_str = text + "."
            new_text = prefix + insert_str + text_after_cursor
            self.setText(new_text)
            self.setCursorPosition(len(prefix + insert_str))
            self._run_validation()
            # Tu dong trigger coord sub-popup (section 4 trong _check_and_trigger_completer)
            QTimer.singleShot(50, self._check_and_trigger_completer)
            return

        closing_offset = 0
        if is_function:
            insert_str = f"{text}()"
            closing_offset = 1  # Đặt con trỏ vào giữa ()
        elif self._var_ref_mode == "static":
            # Trich xuat gia tri so tinh chinh xac cua bien/hang Model (vd @v -> x0 => 120.5).
            insert_str = text
            try:
                from gui.input.formula_state_classifier import classify_formula, FormulaState
                from util.math_util import format_number
                st, val = classify_formula(
                    text,
                    doc=self._get_document(),
                    scene=self._get_scene(),
                    widget=self._get_owner_widget(),
                    expect_number=True,
                )
                if st == FormulaState.DETERMINED and val is not None:
                    insert_str = format_number(val)
            except Exception:
                pass
        else:
            insert_str = text

        new_text = prefix + insert_str + text_after_cursor
        new_cursor_pos = len(prefix + insert_str) - closing_offset

        self.setText(new_text)
        self.setCursorPosition(new_cursor_pos)
        self._run_validation()
