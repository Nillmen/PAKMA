"""
Ánh xạ 1:1 từ PMConnectionTable.java.
Bảng nối dây liên kết giữa các Node mô hình trong PME.
Xây dựng các danh sách phụ thuộc chuyển tiếp và phát hiện lỗi chu trình đại số kín (Zirkelschluss)
cùng không nhất quán thời gian (Zeitinkonsistenz).
"""
import re
from typing import Optional
from model.widget_model import WidgetModel
from model.document import Document
from pme.pm_connection_vector import PMConnectionVector
from util.constants import ATTR_FORMULA

_IDENT_RE = re.compile(r"\b[A-Za-z_][A-Za-z0-9_]*\b")
_QUOTED_RE = re.compile(r'"[^"]*"|\'[^\']*\'')
_BUILTIN_NAMES = frozenset({
    "sin", "cos", "tan", "asin", "acos", "atan", "atan2", "sinh", "cosh", "tanh",
    "sqrt", "abs", "exp", "ln", "log", "log10", "pow", "min", "max", "floor",
    "ceil", "round", "sign", "sgn", "mod", "rand", "random", "if", "and", "or",
    "not", "true", "false", "pi", "e", "t", "dt",
})


def extract_formula_identifiers(formula: str) -> set[str]:
    """Trich xuat ten bien tham chieu trong cong thuc (bo chuoi va ham toan chuan)."""
    text = str(formula or "").strip()
    if not text:
        return set()
    cleaned = _QUOTED_RE.sub(" ", text)
    return {tok for tok in _IDENT_RE.findall(cleaned) if tok.lower() not in _BUILTIN_NAMES}


def would_create_algebraic_cycle(
    edges: list[tuple[str, str]],
    node_types: dict[str, str],
    src_name: str,
    dst_name: str,
) -> bool:
    """Kiem tra them canh (src_name -> dst_name) co tao vong dai so cam hay khong (GAP-01).

    Chi coi la vong CAM khi chu trinh di qua cac nut dai so (Function/Constant/Variation)
    va KHONG di qua nut tich phan (Cumulate/Accumulate). Vong phan hoi vi phan qua
    Cumulate la HOP LE (co tre 1 buoc dt).
    """
    if not src_name or not dst_name:
        return False
    if src_name == dst_name:
        return True

    def _is_cumulate_type(wtype: str) -> bool:
        low = (wtype or "").lower()
        return "cumulate" in low or "accumulate" in low

    def _is_algebraic_type(wtype: str) -> bool:
        low = (wtype or "").lower()
        return ("function" in low) or ("constant" in low) or ("variation" in low)

    # Neu 1 trong 2 dau la Cumulate thi canh nay nam tren nhanh vi phan (hop le)
    if _is_cumulate_type(node_types.get(src_name, "")) or _is_cumulate_type(node_types.get(dst_name, "")):
        return False
    if not (_is_algebraic_type(node_types.get(src_name, "")) and _is_algebraic_type(node_types.get(dst_name, ""))):
        return False

    adj: dict[str, set[str]] = {}
    for u, v in edges:
        if u and v:
            adj.setdefault(u, set()).add(v)
    adj.setdefault(src_name, set()).add(dst_name)

    # DFS tu dst_name chi di qua cac nut dai so (dung tai Cumulate) xem co quay ve src_name khong
    stack = [dst_name]
    visited: set[str] = set()
    while stack:
        curr = stack.pop()
        if curr == src_name:
            return True
        if curr in visited:
            continue
        visited.add(curr)
        for nxt in adj.get(curr, ()):
            if nxt == src_name:
                return True
            if _is_cumulate_type(node_types.get(nxt, "")):
                continue
            if _is_algebraic_type(node_types.get(nxt, "")) and nxt not in visited:
                stack.append(nxt)
    return False


class PMConnectionTable:
    """
    Bảng nối dây liên kết giữa các Node mô hình (Ánh xạ từ PMConnectionTable.java).
    Xây dựng các danh sách phụ thuộc chuyển tiếp và phát hiện lỗi chu trình kín.
    """
    def __init__(self):
        self.vectors: list[PMConnectionVector] = []

    def size(self) -> int:
        return len(self.vectors)

    def get(self, index: int) -> PMConnectionVector:
        return self.vectors[index]

    def contains_wm(self, wm: WidgetModel) -> bool:
        return any(cv.wm_is(wm) for cv in self.vectors)

    def contains_wm2_at_wm(self, wm: WidgetModel, wm2: WidgetModel) -> bool:
        for cv in self.vectors:
            if cv.wm_is(wm) and cv.to_cv_contains(wm2):
                return True
        return False

    def index_of_wm(self, wm: WidgetModel) -> int:
        for idx, cv in enumerate(self.vectors):
            if cv.wm_is(wm):
                return idx
        return -1

    def add_to_model_at_index(self, wm: WidgetModel, index: int):
        if 0 <= index < len(self.vectors):
            if not self.vectors[index].to_cv_contains(wm):
                self.vectors[index].to_cv.append(wm)

    def contains_wm_at_index(self, wm: WidgetModel, index: int, k: int) -> bool:
        if index < 0 or index >= len(self.vectors) or wm is None:
            return False
        cv = self.vectors[index]
        target_name = wm.name
        if k == 1:
            return any(m.name == target_name for m in cv.list_of_dependents_1)
        elif k == 2:
            return any(m.name == target_name for m in cv.list_of_dependents_2)
        elif k == 3:
            return any(m.name == target_name for m in cv.list_of_dependents_3)
        elif k == 4:
            return any(m.name == target_name for m in cv.list_of_dependents_4)
        return False

    def build(self, doc: Document):
        """
        Quét các liên kết ConnectionWidget trong document và nạp vào bảng liên kết
        (Ánh xạ từ PMConnectionTable.build).
        """
        self.vectors.clear()

        # 1. Thu thập từ doc.connections_data
        connections = list(getattr(doc, "connections_data", []))

        # 2. Nếu trống, thu thập từ raw_widgets hoặc model.connections
        if not connections and hasattr(doc, "raw_widgets"):
            for w_data in doc.raw_widgets:
                cls_n = w_data.get("__CLASS__", "") or w_data.get("class", "")
                if "ConnectionWidget" in cls_n:
                    connections.append(w_data)

        for conn in connections:
            from_val = conn.get("from", "")
            to_val = conn.get("to", "")
            src_key = from_val.split("@")[0] if "@" in from_val else from_val
            dst_key = to_val.split("@")[0] if "@" in to_val else to_val

            if not src_key or not dst_key:
                continue

            wm_from = doc.get(src_key)
            wm_to = doc.get(dst_key)

            if wm_from is not None and wm_to is not None:
                j = self.index_of_wm(wm_from)
                if j == -1:
                    cv = PMConnectionVector(wm_from)
                    self.vectors.append(cv)
                    j = len(self.vectors) - 1
                self.add_to_model_at_index(wm_to, j)

        # 3. Đồng bộ bổ sung từ doc.model.connections nếu có kết nối trực tiếp
        if hasattr(doc, "model") and hasattr(doc.model, "connections"):
            for src_name, dst_name in doc.model.connections:
                wm_from = doc.get(src_name)
                wm_to = doc.get(dst_name)
                if wm_from is not None and wm_to is not None:
                    j = self.index_of_wm(wm_from)
                    if j == -1:
                        cv = PMConnectionVector(wm_from)
                        self.vectors.append(cv)
                        j = len(self.vectors) - 1
                    self.add_to_model_at_index(wm_to, j)

        # 4. Hop nhat phu thuoc tu ten bien go trong formula (GAP-02: day noi U bien trong cong thuc).
        #    Giup bat vong an ngay ca khi nguoi dung go truc tiep ten bien ma khong ve mui ten.
        widgets_map = getattr(getattr(doc, "model", None), "widgets", None) or {}
        if widgets_map:
            name_lookup: dict[str, WidgetModel] = {}
            for wm in widgets_map.values():
                if getattr(wm, "name", ""):
                    name_lookup[wm.name] = wm
                if getattr(wm, "display_name", ""):
                    name_lookup[wm.display_name] = wm
            for wm in widgets_map.values():
                if not (self._is_function(wm) or self._is_constant(wm) or self._is_variation(wm)):
                    continue
                formula = wm.get(ATTR_FORMULA, "") or getattr(wm, "expression", "") or ""
                for ident in extract_formula_identifiers(str(formula)):
                    wm_from = name_lookup.get(ident)
                    if wm_from is None:
                        continue
                    j = self.index_of_wm(wm_from)
                    if j == -1:
                        cv = PMConnectionVector(wm_from)
                        self.vectors.append(cv)
                        j = len(self.vectors) - 1
                    self.add_to_model_at_index(wm, j)

    def _is_function(self, wm: WidgetModel) -> bool:
        t = (wm.widget_type or "").lower()
        return "function" in t

    def _is_constant(self, wm: WidgetModel) -> bool:
        t = (wm.widget_type or "").lower()
        return "constant" in t

    def _is_adopt(self, wm: WidgetModel) -> bool:
        t = (wm.widget_type or "").lower()
        return "adopt" in t

    def _is_cumulate(self, wm: WidgetModel) -> bool:
        t = (wm.widget_type or "").lower()
        return "cumulate" in t or "accumulate" in t

    def _is_variation(self, wm: WidgetModel) -> bool:
        t = (wm.widget_type or "").lower()
        return "variation" in t

    def build_list_1(self, wm: WidgetModel, i: int, visited: Optional[set] = None):
        """Xây dựng ListOfDependents1 cho Function & Constant có công thức (GAP-02)."""
        if visited is None:
            visited = set()
        j = self.index_of_wm(wm)
        if j > -1:
            for wm_to in self.vectors[j].to_cv:
                if wm_to not in self.vectors[i].list_of_dependents_1:
                    if self._is_function(wm_to) or self._is_constant(wm_to):
                        self.vectors[i].list_of_dependents_1.append(wm_to)
                        if wm_to.name not in visited:
                            visited.add(wm_to.name)
                            self.build_list_1(wm_to, i, visited)

    def build_list_2(self, wm: WidgetModel, i: int, visited: Optional[set] = None):
        """Xây dựng ListOfDependents2 cho Function + Adopt (Ánh xạ buildList2 của Java)."""
        if visited is None:
            visited = set()
        j = self.index_of_wm(wm)
        if j > -1:
            for wm_to in self.vectors[j].to_cv:
                if wm_to not in self.vectors[i].list_of_dependents_2:
                    if self._is_function(wm_to) or self._is_adopt(wm_to):
                        self.vectors[i].list_of_dependents_2.append(wm_to)
                        if wm_to.name not in visited:
                            visited.add(wm_to.name)
                            self.build_list_2(wm_to, i, visited)

    def build_list_3(self, wm: WidgetModel, b: bool, i: int, visited: Optional[set] = None):
        """Xây dựng ListOfDependents3 cho Function + Adopt + Cumulate (Ánh xạ buildList3 của Java)."""
        if visited is None:
            visited = set()
        j = self.index_of_wm(wm)
        if j > -1:
            for wm_to in self.vectors[j].to_cv:
                if wm_to not in self.vectors[i].list_of_dependents_3:
                    if self._is_function(wm_to):
                        self.vectors[i].list_of_dependents_3.append(wm_to)
                        if wm_to.name not in visited:
                            visited.add(wm_to.name)
                            self.build_list_3(wm_to, False, i, visited)
                    elif self._is_adopt(wm_to):
                        self.vectors[i].list_of_dependents_3.append(wm_to)
                        if wm_to.name not in visited:
                            visited.add(wm_to.name)
                            self.build_list_3(wm_to, True, i, visited)
                    elif self._is_cumulate(wm_to) and b:
                        self.vectors[i].list_of_dependents_3.append(wm_to)
                        if wm_to.name not in visited:
                            visited.add(wm_to.name)
                            self.build_list_3(wm_to, False, i, visited)

    def build_list_4(self, wm: WidgetModel, i: int, visited: Optional[set] = None):
        """Xây dựng ListOfDependents4 cho Variation (Ánh xạ buildList4 của Java)."""
        if visited is None:
            visited = set()
        j = self.index_of_wm(wm)
        if j > -1:
            for wm_to in self.vectors[j].to_cv:
                if wm_to not in self.vectors[i].list_of_dependents_4:
                    self.vectors[i].list_of_dependents_4.append(wm_to)
                    if wm_to.name not in visited:
                        visited.add(wm_to.name)
                        self.build_list_4(wm_to, i, visited)

    def build_lists(self) -> tuple[int, int]:
        """
        Xây dựng 4 danh sách phụ thuộc và kiểm tra tính nhất quán (Zirkelschluss & Zeitinkonsistenz).
        Trả về (p_x, p_y) tương đương Point PError trong Java:
        - p_x: Số vòng lặp đại số cấm giữa các Function (Circular statements - iCS)
        - p_y: Số lỗi không nhất quán thời gian (Time inconsistencies - iTI)
        """
        p_x = 0
        p_y = 0

        # 1. Danh sách 1 (Function + Constant có công thức - GAP-02)
        for idx, cv in enumerate(self.vectors):
            wm = cv.get_wm()
            if self._is_function(wm) or self._is_constant(wm):
                self.build_list_1(wm, idx)

        # 2. Kiểm tra vòng lặp đại số (Zirkelbezüge)
        for cv in self.vectors:
            if cv.list_of_dependents_1:
                target_wm = cv.get_wm()
                if any(m == target_wm or m.name == target_wm.name for m in cv.list_of_dependents_1):
                    p_x += 1

        # 3. Nếu không có vòng lặp đại số cấm, tiếp tục xây dựng Danh sách 2 và 3
        if p_x == 0:
            for idx, cv in enumerate(self.vectors):
                wm = cv.get_wm()
                if self._is_function(wm):
                    self.build_list_2(wm, idx)
            for idx, cv in enumerate(self.vectors):
                wm = cv.get_wm()
                if self._is_function(wm):
                    self.build_list_3(wm, False, idx)

        # 4. Danh sách 4 (Khởi đầu từ Variation)
        for idx, cv in enumerate(self.vectors):
            wm = cv.get_wm()
            if self._is_variation(wm):
                self.build_list_4(wm, idx)

        # 5. Kiểm tra tính nhất quán thời gian (BUG-06: kiem tra bac cau tren list_of_dependents_4)
        for cv in self.vectors:
            if cv.list_of_dependents_4:
                target_wm = cv.get_wm()
                if any(m == target_wm or m.name == target_wm.name for m in cv.list_of_dependents_4):
                    p_y += 1

        return p_x, p_y
