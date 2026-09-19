"""
Lớp bọc đối tượng đồ họa Widget và Nhóm Widget cho kịch bản PASCL tương tác.
Tương ứng với WidgetFunctions.java trong JPAKMA.
"""
from typing import Any, List, Optional


class WidgetWrapper:
    """Lớp bọc đối tượng đồ họa Widget cho kịch bản tương tác."""
    def __init__(self, widget, scene, context: Any):
        self._widget = widget
        self._scene = scene
        self._context = context

    def setAttr(self, key: str, value: Any):
        """Thiết lập thuộc tính mô hình và đánh dấu cần làm mới."""
        try:
            if hasattr(self._widget, "model") and self._widget.model:
                self._widget.model.put(key, value)
                if hasattr(self._context, "mark_widget_dirty"):
                    self._context.mark_widget_dirty(self._widget)
        except RuntimeError:
            pass

    def getAttr(self, key: str, default: Any = 0) -> Any:
        """Lấy giá trị thuộc tính hiện tại từ mô hình widget."""
        try:
            if hasattr(self._widget, "model") and self._widget.model:
                val = self._widget.model.get(key, default)
                if isinstance(val, (int, float)):
                    return val
                try:
                    if isinstance(val, str) and ("." in val or "e" in val.lower()):
                        return float(val)
                    elif isinstance(val, str):
                        return int(val)
                except Exception:
                    pass
                return val
        except RuntimeError:
            pass
        return default

    def setColor(self, *args):
        """
        Hỗ trợ các dạng gọi setColor:
        - setColor(color_val)
        - setColor(r, g, b)
        - setColor(r, g, b, a)
        - setColor(r, g, b, attr_name)
        - setColor(r, g, b, a, attr_name)
        """
        if not args:
            return
        attr_name = "color"
        a = 255
        if len(args) == 1:
            self.setAttr(attr_name, args[0])
            return
        elif len(args) == 3:
            r, g, b = args
        elif len(args) == 4:
            if isinstance(args[3], str):
                r, g, b, attr_name = args
            else:
                r, g, b, a = args
        elif len(args) >= 5:
            r, g, b, a, attr_name = args[:5]
        else:
            return

        color_int = ((int(a) & 0xFF) << 24) | ((int(r) & 0xFF) << 16) | ((int(g) & 0xFF) << 8) | (int(b) & 0xFF)
        self.setAttr(str(attr_name), color_int)

    def setFgColor(self, color: Any):
        self.setAttr("fgColor", color)

    def setBgColor(self, color: Any):
        self.setAttr("bgColor", color)

    def moveTo(self, x: float, y: float):
        """Di chuyển tọa độ vị trí của widget."""
        self.setAttr("x", x)
        self.setAttr("y", y)
        try:
            if hasattr(self._widget, "setPos"):
                self._widget.setPos(float(x), float(y))
        except Exception:
            pass

    def resize(self, w: float, h: float):
        """Thay đổi kích thước width và height của widget."""
        self.setAttr("width", w)
        self.setAttr("height", h)

    def getValue(self) -> Any:
        """Lấy giá trị value (nút bấm, thanh trượt...)."""
        return self.getAttr("value", 0)

    def setValue(self, val: Any):
        """Đặt giá trị value."""
        self.setAttr("value", val)

    def setVisible(self, val: Any):
        """Ẩn/hiện widget trên scene."""
        is_vis = bool(val)
        self.setAttr("visible", 1 if is_vis else 0)
        try:
            if hasattr(self._widget, "setVisible"):
                self._widget.setVisible(is_vis)
        except Exception:
            pass

    def clearGraph(self):
        """Xóa trắng đồ thị đối với Plot/Graph Widget."""
        try:
            if hasattr(self._widget, "clear_graph"):
                self._widget.clear_graph()
        except RuntimeError:
            pass

    def addGraphPoint(self, curve_idx: int, x: float, y: float):
        """Thêm điểm vẽ vào đường cong đồ thị."""
        try:
            if hasattr(self._widget, "add_point"):
                self._widget.add_point(curve_idx, x, y)
        except RuntimeError:
            pass

    def stamp(self):
        """Vẽ dấu vết tia sáng hoặc điểm quét (Raytrace/Plotting)."""
        if hasattr(self._context, "mark_widget_dirty"):
            self._context.mark_widget_dirty(self._widget)


class WidgetGroupWrapper:
    """Lớp bọc nhóm nhiều widget (ví dụ: arrows := { <w1>, <w2> })."""
    def __init__(self, wrappers: List[WidgetWrapper]):
        self._wrappers = [w for w in wrappers if w is not None]

    def setAttr(self, key: str, value: Any):
        for w in self._wrappers:
            w.setAttr(key, value)

    def setColor(self, *args, **kwargs):
        for w in self._wrappers:
            w.setColor(*args, **kwargs)

    def moveTo(self, x: float, y: float):
        for w in self._wrappers:
            w.moveTo(x, y)

    def setVisible(self, val: Any):
        for w in self._wrappers:
            w.setVisible(val)

    def __iter__(self):
        return iter(self._wrappers)

    def __len__(self):
        return len(self._wrappers)
