"""
FormulaLineEdit: Ô nhập công thức với cơ chế kiểm tra cú pháp và tên biến thời gian thực (Live Validation).
Tự động đổi viền xanh lá khi đúng cú pháp và viền đỏ/cam kèm giải thích chi tiết khi sai.
"""
import ast
import re
from typing import List, Optional, Set
from PyQt6.QtWidgets import QLineEdit, QLabel, QWidget, QVBoxLayout, QHBoxLayout
from PyQt6.QtCore import QTimer, pyqtSignal, Qt


MATH_FUNCTIONS = {
    "sin", "cos", "tan", "arcsin", "arccos", "arctan", "asin", "acos", "atan", "sinh", "cosh", "tanh",
    "sqrt", "exp", "log", "ln", "log10", "abs", "round", "floor", "ceil",
    "min", "max", "pow", "rad", "deg"
}

MATH_CONSTANTS = {
    "pi", "PI", "Pi", "e", "E", "dt", "t"
}


class FormulaLineEdit(QLineEdit):
    """
    Ô nhập liệu công thức toán học có phản hồi trạng thái hợp lệ/lỗi thời gian thực (Live Formula Validator).
    """
    validation_changed = pyqtSignal(bool, str)  # (is_valid, message)

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        allowed_variables: Optional[List[str]] = None,
        model_variables: Optional[List[str]] = None
    ):
        super().__init__(parent)
        self.allowed_variables: Set[str] = set(allowed_variables or [])
        self.model_variables: Set[str] = set(model_variables or [])
        self.status_label: Optional[QLabel] = None
        self._debounce_timer = QTimer(self)
        self._debounce_timer.setSingleShot(True)
        self._debounce_timer.setInterval(250)  # Chờ 250ms sau khi ngừng gõ để kiểm tra
        self._debounce_timer.timeout.connect(self._run_validation)

        self.textChanged.connect(self._on_text_changed)

        # Style mặc định
        self._update_appearance("neutral", "")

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

    def _on_text_changed(self, text: str):
        # Đang gõ dở -> reset timer
        self._debounce_timer.start()

    def _run_validation(self):
        text = self.text().strip()
        if not text:
            self._update_appearance("neutral", "")
            self.validation_changed.emit(True, "")
            return

        is_valid, msg = self.validate_formula(text, self.allowed_variables, self.model_variables)
        if is_valid:
            self._update_appearance("valid", msg)
        else:
            self._update_appearance("invalid", msg)
        self.validation_changed.emit(is_valid, msg)

    @classmethod
    def validate_formula(
        cls,
        expr: str,
        allowed_vars: Optional[Set[str]] = None,
        model_vars: Optional[Set[str]] = None
    ) -> tuple[bool, str]:
        """
        Kiểm tra tính hợp lệ của biểu thức toán học và tập biến sử dụng.
        Trả về: (is_valid, message)
        """
        clean_expr = expr.strip()
        if not clean_expr:
            return True, ""

        # Hỗ trợ gán câu lệnh điều kiện PASCL kiểu: "expr; if cond then var:=val"
        if ";" in clean_expr:
            parts = [p.strip() for p in clean_expr.split(";") if p.strip()]
            for p in parts:
                if p.lower().startswith("if "):
                    continue
                v, m = cls.validate_formula(p, allowed_vars, model_vars)
                if not v:
                    return v, m
            return True, "✓ Biểu thức và điều kiện hợp lệ"

        # 1. Kiểm tra cặp ngoặc cơ bản
        open_parens = clean_expr.count("(")
        close_parens = clean_expr.count(")")
        if open_parens > close_parens:
            return False, f"Thiếu {open_parens - close_parens} dấu đóng ngoặc ')'"
        elif close_parens > open_parens:
            return False, f"Thừa {close_parens - open_parens} dấu đóng ngoặc ')'"

        open_brackets = clean_expr.count("<")
        close_brackets = clean_expr.count(">")
        if open_brackets != close_brackets:
            return False, "Dấu tham chiếu đối tượng '<...>' chưa hoàn chỉnh"

        # 2. Xử lý tạm thời các tham chiếu widget dạng <ball>.getX hoặc ball.x thành biến định danh hợp lệ
        norm_expr = re.sub(r"<([\w\s]+)>(?:\.\w+(?:\(\))?)?", r"__WIDGET__", clean_expr)
        norm_expr = re.sub(r"\b([a-zA-Z_]\w*)\.(x|y|w|h|width|height|pos|center|top|bottom|left|right)(?:\(\))?\b", r"__WIDGET__", norm_expr)

        # Thay thế toán tử lũy thừa ^ thành ** để Python AST hiểu được
        norm_expr = norm_expr.replace("^", "**")

        # 3. Phân tích cú pháp trừu tượng AST
        try:
            tree = ast.parse(norm_expr, mode="eval")
        except SyntaxError as e:
            msg = e.msg or "Lỗi cú pháp toán học"
            if "unexpected EOF" in msg.lower() or "was never closed" in msg.lower():
                msg = "Biểu thức chưa hoàn chỉnh hoặc thiếu dấu đóng ngoặc"
            elif "invalid syntax" in msg.lower():
                msg = "Cú pháp không hợp lệ (kiểm tra toán tử +, -, *, / hoặc vị trí dấu)"
            return False, f"Cú pháp lỗi: {msg}"
        except Exception as e:
            return False, f"Lỗi: {e}"

        # 4. Kiểm tra các biến và hàm sử dụng trong biểu thức
        names = [n.id for n in ast.walk(tree) if isinstance(n, ast.Name)]
        unknown_vars = []
        unconnected_model_vars = []
        recognized_vars = []

        for name in names:
            if name == "__WIDGET__":
                recognized_vars.append("Đối tượng liên kết")
                continue
            if name in MATH_FUNCTIONS or name in MATH_CONSTANTS:
                continue
            if allowed_vars and name in allowed_vars:
                recognized_vars.append(name)
            elif model_vars and name in model_vars:
                unconnected_model_vars.append(name)
            else:
                if allowed_vars or model_vars:
                    unknown_vars.append(name)
                else:
                    recognized_vars.append(name)

        if unknown_vars:
            unique_unknown = list(dict.fromkeys(unknown_vars))
            allowed_list = sorted(allowed_vars) if allowed_vars else []
            unconn_list = sorted(set(model_vars or []) - set(allowed_vars or []))

            parts = []
            if allowed_list:
                parts.append(f"Có sẵn/Đã nối: {', '.join(allowed_list)}")
            if unconn_list:
                parts.append(f"Chưa nối dây: {', '.join(unconn_list)}")
            avail_str = " | ".join(parts) if parts else "chưa có"
            return False, f"Biến chưa định nghĩa: '{', '.join(unique_unknown)}' ({avail_str})"

        if unconnected_model_vars:
            unique_unconn = list(dict.fromkeys(unconnected_model_vars))
            return False, f"Chưa nối dây: Biến '{', '.join(unique_unconn)}' cần được nối mũi tên vào khối này"

        # 5. Cảnh báo thông minh về bước thời gian 'dt' trong biểu thức vi phân nếu cần
        used_str = ", ".join(list(dict.fromkeys(recognized_vars))) if recognized_vars else "hằng số"
        return True, f"✓ Cú pháp hợp lệ (Sử dụng: {used_str})"

    def _update_appearance(self, state: str, message: str):
        """Cập nhật màu sắc viền và nhãn chú thích thông qua dynamic property của QSS."""
        self.setProperty("status", state)
        self.style().unpolish(self)
        self.style().polish(self)

        if self.status_label:
            self.status_label.setProperty("status", state)
            self.status_label.style().unpolish(self.status_label)
            self.status_label.style().polish(self.status_label)
            if state == "valid":
                self.status_label.setText(message)
            elif state == "invalid":
                self.status_label.setText(f"⚠ {message}")
            else:  # neutral
                if self.allowed_variables:
                    avail = ", ".join(sorted(self.allowed_variables))
                    self.status_label.setText(f"Biến đầu vào có thể dùng: {avail}")
                else:
                    self.status_label.setText("")


