"""
Ánh xạ từ VarTable.java.
Bảng biểu tượng biến (Symbol Table) lưu trữ giá trị số học và kiểu dữ liệu của biến trong quá trình thông dịch PASCL.
"""
from typing import Any


class VarTable:
    """
    Bảng biến biểu tượng (Ánh xạ từ VarTable.java).
    """
    def __init__(self):
        self._vars: dict[str, Any] = {}

    def set(self, name: str, val: Any):
        self._vars[name] = val

    def get(self, name: str, default: Any = 0.0) -> Any:
        return self._vars.get(name, default)

    def contains(self, name: str) -> bool:
        return name in self._vars

    def clear(self):
        self._vars.clear()

    def all_vars(self) -> dict[str, Any]:
        return dict(self._vars)
