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

    def _get_coordsys_name(self) -> Optional[str]:
        """Lấy tên hệ tọa độ gắn kèm nếu có (coordsys / coordSys)."""
        if hasattr(self._widget, "model") and self._widget.model:
            cs = self._widget.model.get("coordsys") or self._widget.model.get("coordSys")
            if cs:
                return str(cs)
        if hasattr(self._widget, "coordsys") and getattr(self._widget, "coordsys"):
            return str(getattr(self._widget, "coordsys"))
        return None

    def _transform_point(self, x: float, y: float) -> tuple[float, float]:
        """Chuyển đổi tọa độ (x, y) sang màn hình nếu widget gắn với coordsys (Ánh xạ CoordinateTransform.java)."""
        coord_name = self._get_coordsys_name()
        if not coord_name or not self._scene:
            return float(x), float(y)
        coord_w = next((it for it in self._scene.items() if getattr(it, "name", "") == coord_name and hasattr(it, "to_screen")), None)
        if coord_w:
            return coord_w.to_screen(float(x), float(y))
        return float(x), float(y)

    def moveTo(self, x: float, y: float):
        """Di chuyển tọa độ vị trí của widget (Ánh xạ MoveWidgetCommand.java / MovePolygonWidgetCommand.java)."""
        fx, fy = float(x), float(y)
        sx, sy = self._transform_point(fx, fy)
        self.setAttr("x", sx)
        self.setAttr("y", sy)
        try:
            if hasattr(self._widget, "setPos"):
                self._widget.setPos(sx, sy)
            if hasattr(self._widget, "update"):
                self._widget.update()
        except Exception:
            pass

    def resize(self, w: float, h: float):
        """Thay đổi kích thước width và height của widget."""
        self.setAttr("width", w)
        self.setAttr("height", h)

    def getValue(self, *args) -> Any:
        """Lấy giá trị value (nút bấm, thanh trượt, bàn rê cảm ứng 2 trục Touchpad)."""
        if args:
            idx = int(args[0])
            val = self.getAttr(f"value{idx}", None)
            if val is not None:
                return val
            val = self.getAttr(f"value_{idx}", None)
            if val is not None:
                return val
            if hasattr(self._widget, "get_value"):
                try:
                    return self._widget.get_value(idx)
                except Exception:
                    pass
            return self.getAttr("value", 0)
        return self.getAttr("value", 0)

    def setValue(self, *args):
        """Đặt giá trị value (hỗ trợ cả giá trị đơn và đa trục)."""
        if len(args) == 1:
            self.setAttr("value", args[0])
            if hasattr(self._widget, "set_value"):
                try:
                    self._widget.set_value(args[0])
                except Exception:
                    pass
        elif len(args) >= 2:
            idx = int(args[0])
            val = args[1]
            self.setAttr(f"value{idx}", val)
            if hasattr(self._widget, "set_value"):
                try:
                    self._widget.set_value(idx, val)
                except Exception:
                    pass

    def setText(self, text: Any):
        """Đặt nội dung văn bản hiển thị cho nút hoặc nhãn."""
        self.setAttr("text", str(text))
        if hasattr(self._widget, "set_text"):
            try:
                self._widget.set_text(str(text))
            except Exception:
                pass
        elif hasattr(self._widget, "update"):
            self._widget.update()

    def getText(self) -> str:
        """Lấy văn bản hiển thị của widget."""
        return str(self.getAttr("text", ""))

    def moveCenterTo(self, x: float, y: float):
        """Di chuyển tâm của widget tới tọa độ (x, y) (Ánh xạ MoveWidgetCenterCommand.java)."""
        fx, fy = float(x), float(y)
        sx, sy = self._transform_point(fx, fy)
        w = float(self.getWidth() or 0.0)
        h = float(self.getHeight() or 0.0)
        top_left_x = sx - w / 2.0
        top_left_y = sy - h / 2.0
        self.setAttr("x", top_left_x)
        self.setAttr("y", top_left_y)
        try:
            if hasattr(self._widget, "setPos"):
                self._widget.setPos(top_left_x, top_left_y)
            if hasattr(self._widget, "update"):
                self._widget.update()
        except Exception:
            pass

    def moveStart(self, x: float, y: float):
        """Đặt điểm gốc bắt đầu (from) cho widget 2 điểm mút (BarWidget, ArrowWidget)."""
        from PyQt6.QtCore import QPointF
        fx, fy = float(x), float(y)
        sx, sy = self._transform_point(fx, fy)
        self.setAttr("from", f"({sx}, {sy})")
        try:
            if hasattr(self._widget, "set_endpoints"):
                cur_to = self._widget.mapToScene(self._widget.p_to) if hasattr(self._widget, "p_to") else QPointF(sx, sy)
                self._widget.set_endpoints(QPointF(sx, sy), cur_to)
            elif hasattr(self._widget, "set_from_point"):
                self._widget.set_from_point(QPointF(sx, sy))
            elif hasattr(self._widget, "p_from"):
                self._widget.p_from = QPointF(sx, sy)
            if hasattr(self._widget, "update"):
                self._widget.update()
        except Exception:
            pass

    def moveEnd(self, x: float, y: float):
        """Đặt điểm ngọn kết thúc (to) cho widget 2 điểm mút (BarWidget, ArrowWidget)."""
        from PyQt6.QtCore import QPointF
        fx, fy = float(x), float(y)
        sx, sy = self._transform_point(fx, fy)
        self.setAttr("to", f"({sx}, {sy})")
        try:
            if hasattr(self._widget, "set_endpoints"):
                cur_from = self._widget.mapToScene(self._widget.p_from) if hasattr(self._widget, "p_from") else self._widget.scenePos()
                self._widget.set_endpoints(cur_from, QPointF(sx, sy))
            elif hasattr(self._widget, "set_to_point"):
                self._widget.set_to_point(QPointF(sx, sy))
            elif hasattr(self._widget, "p_to"):
                self._widget.p_to = QPointF(sx, sy)
            if hasattr(self._widget, "update"):
                self._widget.update()
        except Exception:
            pass

    def moveEndPolar(self, r: float, phi: float):
        """Đặt điểm ngọn theo tọa độ cực (chiều dài r, góc quay phi)."""
        import math
        from PyQt6.QtCore import QPointF
        fr, fphi = float(r), float(phi)
        coord_name = self._get_coordsys_name()
        if coord_name:
            sx, sy = self._transform_point(fr * math.cos(fphi), fr * math.sin(fphi))
            self.moveEnd(sx, sy)
        else:
            cur_from = self._widget.mapToScene(self._widget.p_from) if hasattr(self._widget, "p_from") else self._widget.scenePos()
            dx = fr * math.cos(fphi)
            dy = -fr * math.sin(fphi)
            self.moveEnd(cur_from.x() + dx, cur_from.y() + dy)

    def moveVector(self, x1: float, y1: float, x2: float, y2: float):
        """Đặt đồng thời cả điểm gốc và điểm ngọn cho vector."""
        self.moveStart(x1, y1)
        self.moveEnd(x2, y2)

    def moveVectorPolar(self, x: float, y: float, r: float, phi: float):
        """Đặt điểm gốc và điểm ngọn theo tọa độ cực."""
        self.moveStart(x, y)
        self.moveEndPolar(r, phi)

    def rotate(self, angle: float):
        """Xoay góc quay của widget."""
        self.setAttr("angle", float(angle))
        try:
            if hasattr(self._widget, "setRotation"):
                self._widget.setRotation(float(angle))
        except Exception:
            pass

    def getX(self) -> float:
        return float(self.getAttr("x", 0.0))

    def getY(self) -> float:
        return float(self.getAttr("y", 0.0))

    def getWidth(self) -> float:
        return float(self.getAttr("width", 0.0))

    def getHeight(self) -> float:
        return float(self.getAttr("height", 0.0))

    def isVisible(self) -> bool:
        return bool(self.getAttr("visible", 1))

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
        """Vẽ dấu vết tia sáng hoặc điểm quét (Raytrace/Plotting/Trajectory Stamping)."""
        try:
            if hasattr(self._widget, "stamp_current_state"):
                self._widget.stamp_current_state()
            elif hasattr(self._context, "mark_widget_dirty"):
                self._context.mark_widget_dirty(self._widget)
        except Exception:
            pass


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
