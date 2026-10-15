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
from PyQt6.QtCore import QTimer, pyqtSignal, Qt, QPoint
from PyQt6.QtGui import QKeyEvent

from gui.input.formula_completer_popup import FormulaCompleterPopup
from util.i18n import tr
from util.constants import (
    MATH_FUNCTIONS, MATH_CONSTANTS, TIME_VARIABLES, COMPLETER_BADGE_COLORS,
    OBJECT_PROPERTIES, ANCHOR_TO_PROPERTY,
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
        scope: str = "model"
    ):
        super().__init__(parent)
        self.scope: str = scope  # "model" hoặc "animation"
        self.allowed_variables: Set[str] = set(allowed_variables or [])
        self.model_variables: Set[str] = set(model_variables or [])
        self.status_label: Optional[QLabel] = None
        self._is_valid: bool = True
        self._last_error_message: str = ""
        self._last_warning_message: str = ""
        self._severity: str = SEVERITY_OK
        self._evaluated_text: Optional[str] = None
        self._validation_enabled: bool = True

        # Debounce timer để kiểm tra sau khi ngừng gõ
        self._debounce_timer = QTimer(self)
        self._debounce_timer.setSingleShot(True)
        self._debounce_timer.setInterval(200)
        self._debounce_timer.timeout.connect(self._run_validation)

        self.textChanged.connect(self._on_text_changed)

        # Completer popup
        self._completer = FormulaCompleterPopup(self)
        self._completer.item_selected.connect(self._on_completer_selected)

        # Scene reference for @o (animation scope only)
        self._scene_ref = None
        self._excluded_widget = None  # Widget dang bi edit -> loai khoi @o list
        self._pending_object: Optional[str] = None  # "<Ball>" cho coord sub-popup

        # Style mặc định
        self._update_appearance("neutral", "")

    def set_scope(self, scope: str):
        """Thiết lập ngữ cảnh kiểm tra ('model' hoặc 'animation')."""
        self.scope = scope
        self._run_validation()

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
        else:
            self._run_validation()

    def is_valid(self) -> bool:
        """Kiểm tra xem biểu thức hiện tại có được phép lưu không (dùng cho Save
        Guard). WARN (thiếu biến/kết nối sửa được ngoài dialog) vẫn trả True."""
        if not self._validation_enabled:
            return True
        text = self.text().strip()
        if not text:
            # Nếu scope là animation thì cho phép rỗng hoặc số mặc định
            return True if self.scope == "animation" else False
        valid, _, _ = self.validate_formula(text, self.allowed_variables, self.model_variables, self.scope)
        return valid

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

    def _run_validation(self):
        self._evaluated_text = self.text().strip()
        if not self._validation_enabled:
            self._is_valid = True
            self._last_error_message = ""
            self._last_warning_message = ""
            self._severity = SEVERITY_OK
            self._update_appearance("neutral", "")
            self.validation_changed.emit(True, "", SEVERITY_OK)
            return
        text = self.text().strip()
        if not text:
            if self.scope == "animation":
                self._is_valid = True
                self._last_error_message = ""
                self._last_warning_message = ""
                self._severity = SEVERITY_OK
                self._update_appearance("neutral", "")
                self.validation_changed.emit(True, "", SEVERITY_OK)
            else:
                self._is_valid = False
                self._last_error_message = tr("formula.err_empty", "Expression cannot be empty")
                self._last_warning_message = ""
                self._severity = SEVERITY_BLOCK
                self._update_appearance("neutral", "")
                self.validation_changed.emit(False, self._last_error_message, SEVERITY_BLOCK)
            return

        ok, msg, severity = self.validate_formula(text, self.allowed_variables, self.model_variables, self.scope)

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

        self._is_valid = ok
        self._severity = severity
        self._last_error_message = msg if severity == SEVERITY_BLOCK else ""
        self._last_warning_message = msg if severity == SEVERITY_WARN else ""

        if severity == SEVERITY_BLOCK:
            self._update_appearance("invalid", msg)
        elif severity == SEVERITY_WARN:
            self._update_appearance("warning", msg)
        else:
            self._update_appearance("valid", msg)
        self.validation_changed.emit(ok, msg, severity)

    @classmethod
    def validate_formula(
        cls,
        expr: str,
        allowed_vars: Optional[Set[str]] = None,
        model_vars: Optional[Set[str]] = None,
        scope: str = "model"
    ) -> tuple[bool, str, str]:
        """
        Kiem tra tinh hop le cua bieu thuc toan hoc theo Scope.
        Tra ve: (ok, message, severity) voi ok = (severity != BLOCK).
        severity ∈ {SEVERITY_OK, SEVERITY_WARN, SEVERITY_BLOCK}.
        """
        clean_expr = expr.strip()
        if not clean_expr:
            return (True, "", SEVERITY_OK) if scope == "animation" else (False, tr("formula.err_empty"), SEVERITY_BLOCK)

        # 0. Nếu trong Scope Animation: Cho phép số tĩnh thuần túy (e.g. 100, -25.5, 0)
        if scope == "animation":
            try:
                float(clean_expr)
                return True, tr("formula.valid_static"), SEVERITY_OK
            except ValueError:
                pass  # Không phải số tĩnh thuần túy -> Tiếp tục kiểm tra biểu thức công thức

        # Hỗ trợ gán câu lệnh điều kiện PASCL kiểu: "expr; if cond then var:=val"
        if ";" in clean_expr:
            parts = [p.strip() for p in clean_expr.split(";") if p.strip()]
            warn_msg = ""
            for p in parts:
                if p.lower().startswith("if "):
                    continue
                _v, m, sev = cls.validate_formula(p, allowed_vars, model_vars, scope)
                if sev == SEVERITY_BLOCK:
                    return False, m, SEVERITY_BLOCK
                if sev == SEVERITY_WARN and not warn_msg:
                    warn_msg = m
            if warn_msg:
                return True, warn_msg, SEVERITY_WARN
            return True, tr("formula.valid_cond"), SEVERITY_OK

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

        # Kiểm tra toán tử liên tiếp không hợp lệ
        if re.search(r"\+\+|\-\-|\/\/|[\+\-\*\/][\*\/]", clean_expr):
            return False, tr("formula.err_operators"), SEVERITY_BLOCK

        # 2. Chuẩn hóa biểu thức
        #    a) Dạng `<obj>` hoặc `<obj>.prop` / `<obj>.method()`
        norm_expr = re.sub(r"<([\w\s]+)>(?:\.\w+(?:\(\))?)?", r"__WIDGET__", clean_expr)
        #    b) Dạng thô `obj.attr` / `obj.method()`. Scope animation cho
        #       phép gọi bất kỳ property/method nào trên widget (ball.x,
        #       ball.getX(), ball.getCenter(), ...) → normalize rộng. Scope
        #       model giữ danh sách khóa để không ăn nhầm chuỗi có dấu chấm.
        if scope == "animation":
            norm_expr = re.sub(r"\b([a-zA-Z_]\w*)\.[A-Za-z_]\w*(?:\(\))?", r"__WIDGET__", norm_expr)
        else:
            norm_expr = re.sub(r"\b([a-zA-Z_]\w*)\.(x|y|w|h|width|height|pos|center|top|bottom|left|right)(?:\(\))?\b", r"__WIDGET__", norm_expr)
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

        # 4. Kiểm tra các biến và hàm sử dụng
        names = [n.id for n in ast.walk(tree) if isinstance(n, ast.Name)]
        unknown_vars = []
        unconnected_model_vars = []
        unexported_model_vars = []
        recognized_vars = []

        for name in names:
            if name == "__WIDGET__":
                recognized_vars.append(tr("formula.linked_object"))
                continue
            if name in MATH_FUNCTIONS or name in MATH_CONSTANTS or name in TIME_VARIABLES:
                continue

            # Kiểm tra biến trong danh sách biến hợp lệ
            if allowed_vars is not None and name in allowed_vars:
                recognized_vars.append(name)
            elif model_vars is not None and name in model_vars:
                if scope == "animation":
                    unexported_model_vars.append(name)
                else:
                    unconnected_model_vars.append(name)
            else:
                # Bất kỳ tên định danh nào không nằm trong tập biến được phép hoặc mô hình
                # đều là biến chưa định nghĩa!
                unknown_vars.append(name)

        # Ba truong hop bien/tham chieu chua du dung: cu phap DUNG, chi thieu
        # ket noi co the bo sung NGOAI hop thoai → WARN (vien vang, van cho
        # luu — parity JPAKMA, runtime tri hon cho den khi bien xuat hien).
        if unknown_vars:
            unique_unknown = list(dict.fromkeys(unknown_vars))
            return True, tr("formula.warn_undefined_var", vars=', '.join(unique_unknown)), SEVERITY_WARN

        if unconnected_model_vars:
            unique_unconn = list(dict.fromkeys(unconnected_model_vars))
            return True, tr("formula.warn_unconnected_var", vars=', '.join(unique_unconn)), SEVERITY_WARN

        if unexported_model_vars:
            unique_unexp = list(dict.fromkeys(unexported_model_vars))
            return True, tr("formula.warn_unexported_var", vars=', '.join(unique_unexp)), SEVERITY_WARN

        used_str = ", ".join(list(dict.fromkeys(recognized_vars))) if recognized_vars else tr("formula.constant")
        return True, tr("formula.valid_expr", vars=used_str), SEVERITY_OK

    def _update_appearance(self, state: str, message: str):
        """Cập nhật màu sắc viền và nhãn chú thích.

        Style được quản lý tập trung trong resources/style/dialog.qss
        thông qua dynamic property 'formulaState' (valid/warning/invalid/neutral).
        """
        # Thiết lập dynamic property và buộc Qt re-polish để áp dụng selector QSS mới
        self.setProperty("formulaState", state)
        self.style().unpolish(self)
        self.style().polish(self)

        if state == "valid":
            self.setToolTip(message)
        elif state in ("invalid", "warning"):
            self.setToolTip(f"⚠ {message}")
        else:  # neutral
            self.setToolTip("")

        if self.status_label:
            self.status_label.setProperty("status", state)
            self.status_label.style().unpolish(self.status_label)
            self.status_label.style().polish(self.status_label)
            if state == "valid":
                self.status_label.setText(message)
            elif state in ("invalid", "warning"):
                self.status_label.setText(f"⚠ {message}")
            else:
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
        #    Gõ tiếp v/f/o (hoac click chon 1 dong) se vao thang nhom do; giao tiep
        #    van tim kieu 'chua' (contains) nhu cu. Model = 2 nhom, Animation = 3 nhom.
        if match and trigger_mode == "" and query == "":
            items.append(("@v", COMPLETER_BADGE_COLORS["var"], "@v",
                          tr("completer.cat_variables", "Access variables"), False))
            items.append(("@f", COMPLETER_BADGE_COLORS["fn"], "@f",
                          tr("completer.cat_functions", "Access functions"), False))
            if self.scope == "animation" and self._get_scene():
                items.append(("@o", COMPLETER_BADGE_COLORS["obj"], "@o",
                              tr("completer.cat_objects", "Access scene objects"), False))
            self._completer.set_items(items)
            cursor_rect = self.cursorRect()
            global_pos = self.mapToGlobal(cursor_rect.bottomLeft()) + QPoint(0, 4)
            self._completer.filter_and_show("", global_pos)
            return

        # 1. Nếu mode là 'f': Chỉ hàm số
        if match and trigger_mode == "f":
            for fn in sorted(MATH_FUNCTIONS):
                items.append(("fn", COMPLETER_BADGE_COLORS["fn"], fn, tr("completer.badge_fn", name=fn), True))

        # 2. Neu mode la 'v': uu tien BIEN (lien ket/scene) len truoc, roi hang
        #    so toan hoc. 't'/'dt' la bien thoi gian -> badge 'var' (khong ph
        #    'const') va chi xuat hien DUNG MOT LAN (chong trung lap voi danh
        #    sach bien da co san cua get_input_variables).
        if match and trigger_mode == "v":
            scope_desc = tr("completer.scope_model") if self.scope == "model" else tr("completer.scope_anim")
            seen: Set[str] = set()

            # 2a. Cac bien hop le theo ngu canh (lien ket day / output animation).
            for var_name in sorted(self.allowed_variables):
                items.append(("var", COMPLETER_BADGE_COLORS["var"], var_name, scope_desc, False))
                seen.add(var_name.lower())

            # 2b. Bien thoi gian ngam dinh (t, dt): bo sung neu chua co trong 2a.
            for tv in sorted(TIME_VARIABLES):
                if tv.lower() in seen:
                    continue
                items.append(("var", COMPLETER_BADGE_COLORS["var"], tv,
                              tr("completer.badge_time", "Time"), False))
                seen.add(tv.lower())

            # 2c. Hang so toan hoc: bo qua ten da nam trong nhom bien.
            for const in sorted(MATH_CONSTANTS):
                if const.lower() in seen:
                    continue
                items.append(("const", COMPLETER_BADGE_COLORS["const"], const, tr("completer.badge_const"), False))

        # 3. Nếu mode là 'o' (chi scope animation): Chỉ đối tượng scene
        scene = self._get_scene()
        if match and trigger_mode == "o" and scene and self.scope == "animation":
            from gui.widget.widget import Widget
            for w in scene.items():
                if isinstance(w, Widget) and getattr(w, "name", ""):
                    if getattr(w, "_is_handle", False) or getattr(w, "_is_modifier", False):
                        continue
                    # Loai chinh widget dang duoc sua (khong cho <self>.centerx)
                    if self._excluded_widget is not None and w is self._excluded_widget:
                        continue
                    cls_name = w.__class__.__name__.replace("Widget", "")
                    items.append(("obj", COMPLETER_BADGE_COLORS["obj"],
                                  f"<{w.name}>", cls_name, False))

        # 4. Coord sub-popup (sau `<Name>.`, go tiep chu -> tim contains trong 10 property)
        if coord_trigger:
            obj_name = coord_trigger.group(1).strip()
            for prop in OBJECT_PROPERTIES:
                items.append(("coord", COMPLETER_BADGE_COLORS["obj"], prop,
                              f"<{obj_name}>.{prop}", False))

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
        else:
            insert_str = text

        new_text = prefix + insert_str + text_after_cursor
        new_cursor_pos = len(prefix + insert_str) - closing_offset

        self.setText(new_text)
        self.setCursorPosition(new_cursor_pos)
        self._run_validation()
