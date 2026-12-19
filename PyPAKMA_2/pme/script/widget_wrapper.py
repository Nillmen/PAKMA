"""
Lớp bọc đối tượng đồ họa Widget và Nhóm Widget cho kịch bản PASCL tương tác.
Tương ứng với WidgetFunctions.java trong JPAKMA.

Quy ước tọa độ script (từ 0.9.0): Y HUONG LEN, giống ô tọa độ chuột và hộp
Position (0.8.11). Model/scene bên trong vẫn Y hướng xuống như JPAKMA để tệp
.pap không đổi định dạng; phép đổi chiếu tập trung ở _transform_point (lệnh
vào) và các getter _raw_* + phủ dấu (kết quả ra). Widget gắn hệ tọa độ
(coordsys) KHÔNG bị đảo thêm vì to_screen() đã là Y hướng lên vật lý.

CHÚ Ý tương thích: kịch bản cũ viết theo Y hướng xuống (kanone, sinusbommel
và toàn bộ demo JPAKMA) sẽ chạy LẬT NGƯỢC hình học với quy ước này - đã cân
nhắc và chấp nhận theo quyết định bản 0.9.0.
"""
from typing import Any, List, Optional

# DynamicArray (pme thuần, không phụ thuộc Qt/gui): cần cho setPoint nhận đối
# số dạng mảng [x, y] kiểu ArrayDataObj như Java SetPointFunctionNode dòng 400.
from pme.script.dynamic_array import DynamicArray


def _java_rgb(val: Any) -> int:
    """Ép một giá trị màu thô về số nguyên đóng gói kiểu Java 0xAARRGGBB
    (trả như getColor()/Color.getRGB()).

    Model PyPAKMA lưu màu thô bằng nhiều dạng (xem gui/util/color_codec.py):
    QColor, tuple/list (r,g,b[,a]), số nguyên đã đóng gói, hoặc chuỗi
    ("#RRGGBB" / tên màu / số). Hàm này quy tất cả về MỘT dạng số nguyên
    để script nhận kết quả đồng nhất bất kể tệp .pap lưu kiểu nào - thay vì
    tra thẳng getAttr (gặp màu lưu dưới dạng chuỗi sẽ trả sai loại). Chuỗi
    không parse được thì trả 0 (đen đục) - an toàn hơn crash trong vòng chạy
    time-critical của engine.
    """
    if val is None:
        return 0
    # QColor / đối tượng Qt có phương thức getRgb(): (r, g, b, a).
    get_rgb = getattr(val, "getRgb", None)
    if callable(get_rgb):
        r, g, b, a = get_rgb()
        return ((a & 0xFF) << 24) | ((r & 0xFF) << 16) | ((g & 0xFF) << 8) | (b & 0xFF)
    if isinstance(val, bool):
        return 0
    if isinstance(val, (int, float)):
        return int(val) & 0xFFFFFFFF
    if isinstance(val, (tuple, list)) and len(val) >= 3:
        a = int(val[3]) if len(val) >= 4 else 255
        return (((a & 0xFF) << 24) | (int(val[0]) & 0xFF) << 16
                | (int(val[1]) & 0xFF) << 8 | (int(val[2]) & 0xFF))
    s = str(val).strip()
    try:
        # Chuỗi số (thập phân hoặc hex "0x...") - dạng hay gặp trong .pap.
        return int(s, 0) & 0xFFFFFFFF
    except ValueError:
        pass
    try:
        # Màu đặt tên ("red") hay "#AARRGGBB": dựa QColor parse rồi đóng gói.
        # Import chậm trong nhánh này để _java_rgb không bắt mọi đường đi
        # phải kéo theo PyQt (module pme vốn chạy được cả headless).
        from PyQt6.QtGui import QColor
        c = QColor(s)
        if c.isValid():
            r, g, b, a = c.getRgb()
            return ((a & 0xFF) << 24) | ((r & 0xFF) << 16) | ((g & 0xFF) << 8) | (b & 0xFF)
    except Exception:
        pass
    return 0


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

    def getColor(self, attr: Any = "color") -> int:
        """Lấy màu dạng số nguyên đóng gói 0xAARRGGBB kiểu Java
        (GetColorFunctionNode.java:418-430: getColor([attrName]), mặc định
        WidgetModel.ATTR_COLOR -> Color.getRGB()).

        JPAKMA luôn trả số nguyên hóa ngay cả khi tệp .pap lưu màu dưới dạng
        chuỗi, nên ở đây ép qua _java_rgb() thay vì trả raw getAttr.
        """
        return _java_rgb(self.getAttr(str(attr), 0))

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
        """Đổi tọa độ SCRIPT (Y hướng lên, quy ước 0.9.0) sang model/scene.

        Widget gắn coordsys: to_screen() tự quy chiếu Y hướng lên vật lý của
        hệ đó nên giữ nguyên, KHÔNG đảo thêm. Widget thường (tọa độ canvas):
        dao dau y - diem that DUY NHAT thuc hien quy uoc Y huong len toan cuc.
        """
        coord_name = self._get_coordsys_name()
        if not coord_name or not self._scene:
            return float(x), -float(y)
        coord_w = next((it for it in self._scene.items() if getattr(it, "name", "") == coord_name and hasattr(it, "to_screen")), None)
        if coord_w:
            return coord_w.to_screen(float(x), float(y))
        return float(x), -float(y)

    def _transform_delta(self, dx: float, dy: float) -> tuple[float, float]:
        """Chuyển đổi kích thước độ dài nếu widget gắn với coordsys (deltaTransformToScreen)."""
        coord_name = self._get_coordsys_name()
        if not coord_name or not self._scene:
            return float(dx), float(dy)
        coord_w = next((it for it in self._scene.items() if getattr(it, "name", "") == coord_name and hasattr(it, "delta_to_screen")), None)
        if coord_w:
            return coord_w.delta_to_screen(float(dx), float(dy))
        return float(dx), float(dy)

    def moveTo(self, x: float, y: float):
        """Di chuyển tọa độ vị trí của widget (Ánh xạ MoveWidgetCommand.java / MovePolygonWidgetCommand.java)."""
        fx, fy = float(x), float(y)
        sx, sy = self._transform_point(fx, fy)
        w = float(self.getWidth() or 0.0)
        h = float(self.getHeight() or 0.0)
        self.setAttr("x", sx)
        self.setAttr("y", sy)
        center_x = sx + w / 2.0
        center_y = sy + h / 2.0
        if hasattr(self._context, "dispatch_to_gui"):
            self._context.dispatch_to_gui(self._apply_move_to, self._widget, center_x, center_y)
        else:
            self._apply_move_to(self._widget, center_x, center_y)

    @staticmethod
    def _apply_move_to(widget, cx, cy):
        try:
            if hasattr(widget, "setPos"):
                widget.setPos(cx, cy)
            if hasattr(widget, "update"):
                widget.update()
        except Exception:
            pass

    def resize(self, w: float, h: float):
        """Thay đổi kích thước width và height của widget (Ánh xạ ResizePolygonWidgetCommand.java)."""
        sw, sh = self._transform_delta(float(w), float(h))
        sw, sh = abs(sw), abs(sh)
        self.setAttr("width", sw)
        self.setAttr("height", sh)
        if hasattr(self._context, "dispatch_to_gui"):
            self._context.dispatch_to_gui(self._apply_resize, self._widget, sw, sh)
        else:
            self._apply_resize(self._widget, sw, sh)

    @staticmethod
    def _apply_resize(widget, sw, sh):
        try:
            from PyQt6.QtCore import QRectF
            if hasattr(widget, "setRect"):
                widget.setRect(QRectF(-sw / 2.0, -sh / 2.0, sw, sh), update_pivot=False)
            if hasattr(widget, "update"):
                widget.update()
        except Exception:
            pass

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

    def getValueX(self) -> Any:
        """Lấy giá trị trục X (value0) của bàn rê cảm ứng Touchpad."""
        return self.getValue(0)

    def getValueY(self) -> Any:
        """Lấy giá trị trục Y (value1) của bàn rê cảm ứng Touchpad."""
        return self.getValue(1)

    def setValue(self, *args):
        """Đặt giá trị value (hỗ trợ cả giá trị đơn và đa trục)."""
        if len(args) == 1:
            self.setAttr("value", args[0])
            if hasattr(self._context, "dispatch_to_gui"):
                self._context.dispatch_to_gui(self._apply_set_value, self._widget, (args[0],))
            else:
                self._apply_set_value(self._widget, (args[0],))
        elif len(args) >= 2:
            idx = int(args[0])
            val = args[1]
            self.setAttr(f"value{idx}", val)
            if hasattr(self._context, "dispatch_to_gui"):
                self._context.dispatch_to_gui(self._apply_set_value, self._widget, (idx, val))
            else:
                self._apply_set_value(self._widget, (idx, val))

    @staticmethod
    def _apply_set_value(widget, val_args):
        try:
            if hasattr(widget, "set_value"):
                widget.set_value(*val_args)
            elif hasattr(widget, "update"):
                widget.update()
        except Exception:
            pass

    def setText(self, text: Any):
        """Đặt nội dung văn bản hiển thị cho nút hoặc nhãn."""
        text_str = str(text)
        self.setAttr("text", text_str)
        if hasattr(self._context, "dispatch_to_gui"):
            self._context.dispatch_to_gui(self._apply_set_text, self._widget, text_str)
        else:
            self._apply_set_text(self._widget, text_str)

    @staticmethod
    def _apply_set_text(widget, text_str):
        try:
            if hasattr(widget, "set_text"):
                widget.set_text(text_str)
            elif hasattr(widget, "update"):
                widget.update()
        except Exception:
            pass

    def getText(self) -> str:
        """Lấy văn bản hiển thị của widget."""
        return str(self.getAttr("text", ""))

    def moveCenterTo(self, x: float, y: float):
        """Di chuyển tâm (hoặc điểm neo self_anchor đã chọn) của widget tới tọa độ (x, y)."""
        fx, fy = float(x), float(y)
        sx, sy = self._transform_point(fx, fy)
        w = float(self.getWidth() or 0.0)
        h = float(self.getHeight() or 0.0)
        off_x = 0.0
        off_y = 0.0
        if hasattr(self._widget, "self_anchor_scene_offset"):
            try:
                off = self._widget.self_anchor_scene_offset()
                off_x, off_y = float(off.x()), float(off.y())
            except Exception:
                pass
        cx = sx - off_x
        cy = sy - off_y
        top_left_x = cx - w / 2.0
        top_left_y = cy - h / 2.0
        self.setAttr("x", top_left_x)
        self.setAttr("y", top_left_y)
        if hasattr(self._context, "dispatch_to_gui"):
            self._context.dispatch_to_gui(self._apply_move_to, self._widget, cx, cy)
        else:
            self._apply_move_to(self._widget, cx, cy)

    def moveStart(self, x: float, y: float):
        """Đặt điểm gốc bắt đầu (from) cho widget 2 điểm mút (BarWidget, ArrowWidget)."""
        fx, fy = float(x), float(y)
        sx, sy = self._transform_point(fx, fy)
        if hasattr(self._widget, "model") and self._widget.model:
            self._widget.model.set_point("from", sx, sy)
        self.setAttr("from", (sx, sy))
        if hasattr(self._context, "dispatch_to_gui"):
            self._context.dispatch_to_gui(self._apply_move_start, self._widget, sx, sy)
        else:
            self._apply_move_start(self._widget, sx, sy)

    @staticmethod
    def _apply_move_start(widget, sx, sy):
        from PyQt6.QtCore import QPointF
        try:
            if hasattr(widget, "set_endpoints"):
                if hasattr(widget, "model") and widget.model:
                    pt_to = widget.model.get_point("to", None)
                    cur_to = QPointF(float(pt_to[0]), float(pt_to[1])) if pt_to else (widget.mapToScene(widget.p_to) if hasattr(widget, "p_to") else QPointF(sx, sy))
                else:
                    cur_to = widget.mapToScene(widget.p_to) if hasattr(widget, "p_to") else QPointF(sx, sy)
                widget.set_endpoints(QPointF(sx, sy), cur_to)
            elif hasattr(widget, "set_from_point"):
                widget.set_from_point(QPointF(sx, sy))
            elif hasattr(widget, "p_from"):
                widget.p_from = QPointF(sx, sy)
            if hasattr(widget, "update"):
                widget.update()
        except Exception:
            pass

    def moveEnd(self, x: float, y: float):
        """Đặt điểm ngọn kết thúc (to) cho widget 2 điểm mút (BarWidget, ArrowWidget)."""
        fx, fy = float(x), float(y)
        sx, sy = self._transform_point(fx, fy)
        if hasattr(self._widget, "model") and self._widget.model:
            self._widget.model.set_point("to", sx, sy)
        self.setAttr("to", (sx, sy))
        if hasattr(self._context, "dispatch_to_gui"):
            self._context.dispatch_to_gui(self._apply_move_end, self._widget, sx, sy)
        else:
            self._apply_move_end(self._widget, sx, sy)

    @staticmethod
    def _apply_move_end(widget, sx, sy):
        from PyQt6.QtCore import QPointF
        try:
            if hasattr(widget, "set_endpoints"):
                if hasattr(widget, "model") and widget.model:
                    pt_from = widget.model.get_point("from", None)
                    cur_from = QPointF(float(pt_from[0]), float(pt_from[1])) if pt_from else (widget.mapToScene(widget.p_from) if hasattr(widget, "p_from") else widget.scenePos())
                else:
                    cur_from = widget.mapToScene(widget.p_from) if hasattr(widget, "p_from") else widget.scenePos()
                widget.set_endpoints(cur_from, QPointF(sx, sy))
            elif hasattr(widget, "set_to_point"):
                widget.set_to_point(QPointF(sx, sy))
            elif hasattr(widget, "p_to"):
                widget.p_to = QPointF(sx, sy)
            if hasattr(widget, "update"):
                widget.update()
        except Exception:
            pass

    def moveEndPolar(self, r: float, phi: float):
        """Đặt điểm ngọn theo tọa độ cực: góc phi đếm NGƯỢC chiều theo quy
        ước Y hướng lên (0.9.0), nhất quán cả widget thường lẫn coordsys.

        Chỉ goi _transform_point MOT LAN (qua moveEnd) - truong hop coordsys
        truoc day bien doi 2 lan (toi trung to_screen), nay tra ve dung he.
        """
        import math
        fr, fphi = float(r), float(phi)
        coord_name = self._get_coordsys_name()
        if coord_name:
            self.moveEnd(fr * math.cos(fphi), fr * math.sin(fphi))
            return
        fx, fy = 0.0, 0.0
        if hasattr(self._widget, "model") and self._widget.model:
            pt_from = self._widget.model.get_point("from", None)
            if pt_from:
                fx, fy = float(pt_from[0]), float(pt_from[1])
            elif hasattr(self._widget, "scenePos"):
                sp = self._widget.scenePos()
                fx, fy = sp.x(), sp.y()
        elif hasattr(self._widget, "scenePos"):
            sp = self._widget.scenePos()
            fx, fy = sp.x(), sp.y()
        # diem goc doc tu model (Y xuong) -> quy sang script (Y len) roi cong
        # vector cuc; moveEnd dao nguoc ve model: hinh hoc y het nhu cu.
        self.moveEnd(fx + fr * math.cos(fphi), -fy + fr * math.sin(fphi))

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
        ang = float(angle)
        self.setAttr("angle", ang)
        if hasattr(self._context, "dispatch_to_gui"):
            self._context.dispatch_to_gui(self._apply_rotate, self._widget, ang)
        else:
            self._apply_rotate(self._widget, ang)

    @staticmethod
    def _apply_rotate(widget, angle):
        try:
            if hasattr(widget, "set_angle_rad"):
                widget.set_angle_rad(angle)
            elif hasattr(widget, "setRotation"):
                import math
                widget.setRotation(math.degrees(angle))
        except Exception:
            pass

    def shear(self, beta: Any):
        """Làm nghiêng widget theo góc xiên - ShearFunctionNode.java:206-221.

        Đơn vị ĐẦU VÀO là RADIANS (Java: getRealValue() -> AlternShearTransformCommand
        - đối số beta của lệnh shear trong script JPAKMA viết theo radian),
        trong khi model PyPAKMA lưu shearangle theo ĐỘ (từ 0.8.6, OrtSheet
        lưu nguyên văn số người dùng gõ). Vì vậy bước quy đổi rad → độ rồi
        gọi wrap_shear_deg() để kết quả giống hệt đường dialog: cùng một
        định nghĩa gói góc (-90, 90] + kẹp |beta| ≤ 80, xem util/math_util.py)
        → số trong Advanced và hình nghiêng trên canvas không bao giờ lệch.
        Widget không hỗ trợ xiên (supports_shear = False) bị bỏ qua im lặng,
        khớp hành vi Java: proto.getShearCommand() trả null thì không làm gì.
        """
        import math
        from util.math_util import wrap_shear_deg
        deg = wrap_shear_deg(math.degrees(float(beta)))
        self.setAttr("shearangle", deg)
        if hasattr(self._context, "dispatch_to_gui"):
            self._context.dispatch_to_gui(self._apply_shear, self._widget, deg)
        else:
            self._apply_shear(self._widget, deg)

    @staticmethod
    def _apply_shear(widget, deg):
        try:
            if getattr(widget, "supports_shear", False):
                widget.set_shear_deg(deg)
            if hasattr(widget, "update"):
                widget.update()
        except Exception:
            pass

    def moveStartPointTo(self, x: float, y: float):
        """Bí danh của moveStart(x, y) phục vụ tương thích tối đa."""
        self.moveStart(x, y)

    def moveEndPointTo(self, x: float, y: float):
        """Bí danh của moveEnd(x, y) phục vụ tương thích tối đa."""
        self.moveEnd(x, y)

    def getX(self) -> float:
        if hasattr(self._widget, "mapToScene") and hasattr(self._widget, "rect"):
            if self._widget.__class__.__name__ in ("OvalWidget", "CircleWidget"):
                return float(self._widget.mapToScene(self._widget.rect().center()).x())
            return float(self._widget.mapToScene(self._widget.rect().topLeft()).x())
        elif hasattr(self._widget, "scenePos"):
            return float(self._widget.scenePos().x())
        return float(self.getAttr("x", 0.0))

    def getY(self) -> float:
        """Y theo quy uoc script 0.9.0 (HUONG LEN) = -gia tri model/scene."""
        return -self._model_y()

    def _model_y(self) -> float:
        """Y thô trong model/scene (Y hướng xuống, quy ước JPAKMA gốc)."""
        if hasattr(self._widget, "mapToScene") and hasattr(self._widget, "rect"):
            if self._widget.__class__.__name__ in ("OvalWidget", "CircleWidget"):
                return float(self._widget.mapToScene(self._widget.rect().center()).y())
            return float(self._widget.mapToScene(self._widget.rect().topLeft()).y())
        elif hasattr(self._widget, "scenePos"):
            return float(self._widget.scenePos().y())
        return float(self.getAttr("y", 0.0))

    def getWidth(self) -> float:
        if hasattr(self._widget, "rect"):
            return float(self._widget.rect().width())
        return float(self.getAttr("width", 0.0))

    def getHeight(self) -> float:
        if hasattr(self._widget, "rect"):
            return float(self._widget.rect().height())
        return float(self.getAttr("height", 0.0))

    def getRadius(self) -> float:
        """Bán kính của CircleWidget / OvalWidget."""
        if hasattr(self._widget, "radius") and callable(self._widget.radius):
            return float(self._widget.radius())
        return min(self.getWidth(), self.getHeight()) / 2.0

    def getLength(self) -> float:
        """Chiều dài của đối tượng 2 điểm mút (Arrow, Vector, Spring, Circle)."""
        import math
        if hasattr(self._widget, "p_from") and hasattr(self._widget, "p_to"):
            return float(math.hypot(self._widget.p_to.x() - self._widget.p_from.x(),
                                    self._widget.p_to.y() - self._widget.p_from.y()))
        return self.getWidth()

    def getCenterX(self) -> float:
        """Tọa độ X tâm đối tượng hình khối."""
        if hasattr(self._widget, "mapToScene") and hasattr(self._widget, "rect"):
            return float(self._widget.mapToScene(self._widget.rect().center()).x())
        return self.getX() + self.getWidth() / 2.0

    def getCenterY(self) -> float:
        """Tọa độ Y tâm đối tượng hình khối (Y hướng lên - 0.9.0)."""
        return -self._model_center_y()

    def _model_center_y(self) -> float:
        if hasattr(self._widget, "mapToScene") and hasattr(self._widget, "rect"):
            return float(self._widget.mapToScene(self._widget.rect().center()).y())
        return self._model_y() + self.getHeight() / 2.0

    def getStartX(self) -> float:
        """Tọa độ X điểm gốc của widget 2 điểm mút (Arrow, Spring, Bar)."""
        pt = self.getAttr("from", None)
        if pt is not None and isinstance(pt, (list, tuple)) and len(pt) >= 1:
            return float(pt[0])
        if hasattr(self._widget, "model") and self._widget.model:
            p = self._widget.model.get_point("from", None)
            if p is not None:
                return float(p[0])
        if hasattr(self._widget, "mapToScene") and hasattr(self._widget, "p_from"):
            return float(self._widget.mapToScene(self._widget.p_from).x())
        return self.getX()

    def getStartY(self) -> float:
        """Tọa độ Y điểm gốc của widget 2 điểm mút (Y hướng lên - 0.9.0)."""
        return -self._model_start_y()

    def _model_start_y(self) -> float:
        pt = self.getAttr("from", None)
        if pt is not None and isinstance(pt, (list, tuple)) and len(pt) >= 2:
            return float(pt[1])
        if hasattr(self._widget, "model") and self._widget.model:
            p = self._widget.model.get_point("from", None)
            if p is not None:
                return float(p[1])
        if hasattr(self._widget, "mapToScene") and hasattr(self._widget, "p_from"):
            return float(self._widget.mapToScene(self._widget.p_from).y())
        return self._model_y()

    def getEndX(self) -> float:
        """Tọa độ X điểm ngọn của widget 2 điểm mút."""
        pt = self.getAttr("to", None)
        if pt is not None and isinstance(pt, (list, tuple)) and len(pt) >= 1:
            return float(pt[0])
        if hasattr(self._widget, "model") and self._widget.model:
            p = self._widget.model.get_point("to", None)
            if p is not None:
                return float(p[0])
        if hasattr(self._widget, "mapToScene") and hasattr(self._widget, "p_to"):
            return float(self._widget.mapToScene(self._widget.p_to).x())
        return self.getX() + self.getWidth()

    def getEndY(self) -> float:
        """Tọa độ Y điểm ngọn của widget 2 điểm mút (Y hướng lên - 0.9.0)."""
        return -self._model_end_y()

    def _model_end_y(self) -> float:
        pt = self.getAttr("to", None)
        if pt is not None and isinstance(pt, (list, tuple)) and len(pt) >= 2:
            return float(pt[1])
        if hasattr(self._widget, "model") and self._widget.model:
            p = self._widget.model.get_point("to", None)
            if p is not None:
                return float(p[1])
        if hasattr(self._widget, "mapToScene") and hasattr(self._widget, "p_to"):
            return float(self._widget.mapToScene(self._widget.p_to).y())
        return self._model_y() + self.getHeight()

    def getPointX(self, attr: str = "to") -> float:
        """Ánh xạ GetPointXFunctionNode trong Java."""
        if str(attr).lower() in ("from", "start", "fusspunkt"):
            return self.getStartX()
        return self.getEndX()

    def getPointY(self, attr: str = "to") -> float:
        """Ánh xạ GetPointYFunctionNode trong Java."""
        if str(attr).lower() in ("from", "start", "fusspunkt"):
            return self.getStartY()
        return self.getEndY()

    def setPoint(self, *args):
        """Đặt điểm có tên attr trong model - SetPointFunctionNode.java:389-416.

        Java: wm.setPoint(attr, Point2D) - lúc này `attr` là TÊN THUỘC TÍNH
        điểm ("from", "to", "center",...) chứ không phải tọa độ x/y như moveTo.
        Ba dạng đối số hợp lệ (dòng 395-408), tái hiện đúng cả ba:
          setPoint(attr, x, y)   -> hai số rời từng trục
          setPoint(attr, [x, y]) -> mảng 2 phần tử (ArrayDataObj)
          setPoint(attr, x)      -> y mặc định 0 (hành vi Java dòng 405-406)
        Điểm được biến đổi qua coordsys giống moveTo (nhất quán toàn wrapper),
        lưu vào model qua set_point (tuple hóa - khớp định dạng moveStart/
        moveEnd đang dùng) rồi phát lệnh refresh hình vẽ.
        """
        if not args:
            return
        attr = str(args[0])
        rest = args[1:]
        if len(rest) >= 2:
            x, y = float(rest[0]), float(rest[1])
        elif rest and isinstance(rest[0], (DynamicArray, tuple, list)):
            seq = (rest[0].to_list() if isinstance(rest[0], DynamicArray)
                   else list(rest[0]))
            x = float(seq[0]) if len(seq) > 0 else 0.0
            y = float(seq[1]) if len(seq) > 1 else 0.0
        elif rest:
            x, y = float(rest[0]), 0.0
        else:
            return
        sx, sy = self._transform_point(x, y)
        if hasattr(self._widget, "model") and self._widget.model:
            self._widget.model.set_point(attr, sx, sy)
        self.setAttr(attr, (sx, sy))
        # refresh: không biết riêng kiểu hình vẽ theo điểm nào, nên gửi lệnh
        # update tổng hợp - mọi widget QGraphicsItem đều có update().
        if hasattr(self._context, "dispatch_to_gui"):
            self._context.dispatch_to_gui(self._apply_refresh, self._widget)
        else:
            self._apply_refresh(self._widget)

    @staticmethod
    def _apply_refresh(widget):
        """Vẽ lại widget sau khi model bị thay đổi trực tiếp (setPoint).
        Điểm "from"/"to" của widget 2 điểm mút cần đồng bộ hình qua
        set_endpoints; các điểm khác (center...) được đọc lại khi refresh nên
        chỉ cần update()."""
        try:
            model = getattr(widget, "model", None)
            if model is not None and hasattr(widget, "set_endpoints"):
                from PyQt6.QtCore import QPointF
                p_from = model.get_point("from", None)
                p_to = model.get_point("to", None)
                if p_from is not None and p_to is not None:
                    widget.set_endpoints(QPointF(float(p_from[0]), float(p_from[1])),
                                         QPointF(float(p_to[0]), float(p_to[1])))
            if hasattr(widget, "update"):
                widget.update()
        except Exception:
            pass

    def isVisible(self) -> bool:
        return bool(self.getAttr("visible", 1))

    def setVisible(self, val: Any):
        """Ẩn/hiện widget trên scene."""
        is_vis = bool(val)
        self.setAttr("visible", 1 if is_vis else 0)
        self.setAttr("hidden", 0 if is_vis else 1)
        if hasattr(self._context, "dispatch_to_gui"):
            self._context.dispatch_to_gui(self._apply_visible, self._widget, is_vis)
        else:
            self._apply_visible(self._widget, is_vis)

    @staticmethod
    def _apply_visible(widget, is_vis):
        try:
            if hasattr(widget, "setVisible"):
                widget.setVisible(is_vis)
        except Exception:
            pass

    def clearGraph(self):
        """Xóa trắng đồ thị đối với Plot/Graph Widget."""
        if hasattr(self._context, "dispatch_to_gui"):
            self._context.dispatch_to_gui(self._apply_clear_graph, self._widget)
        else:
            self._apply_clear_graph(self._widget)

    @staticmethod
    def _apply_clear_graph(widget):
        try:
            if hasattr(widget, "clear_graph"):
                widget.clear_graph()
        except Exception:
            pass

    def addGraphPoint(self, curve_idx: int, x: float, y: float):
        """Thêm điểm vẽ vào đường cong đồ thị."""
        c_idx, fx, fy = int(curve_idx), float(x), float(y)
        if hasattr(self._context, "dispatch_to_gui"):
            self._context.dispatch_to_gui(self._apply_add_point, self._widget, c_idx, fx, fy)
        else:
            self._apply_add_point(self._widget, c_idx, fx, fy)

    @staticmethod
    def _apply_add_point(widget, curve_idx, x, y):
        try:
            if hasattr(widget, "add_point"):
                widget.add_point(curve_idx, x, y)
        except Exception:
            pass

    def stamp(self):
        """Vẽ dấu vết tia sáng hoặc điểm quét (Raytrace/Plotting/Trajectory Stamping)."""
        if hasattr(self._context, "dispatch_to_gui"):
            self._context.dispatch_to_gui(self._apply_stamp, self._widget)
        else:
            self._apply_stamp(self._widget)

    @staticmethod
    def _apply_stamp(widget):
        try:
            if hasattr(widget, "stamp_current_state"):
                widget.stamp_current_state()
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

    def moveStart(self, x: float, y: float):
        for w in self._wrappers:
            w.moveStart(x, y)

    def moveEnd(self, x: float, y: float):
        for w in self._wrappers:
            w.moveEnd(x, y)

    def moveStartPointTo(self, x: float, y: float):
        for w in self._wrappers:
            w.moveStartPointTo(x, y)

    def moveEndPointTo(self, x: float, y: float):
        for w in self._wrappers:
            w.moveEndPointTo(x, y)

    def setVisible(self, val: Any):
        for w in self._wrappers:
            w.setVisible(val)

    def __iter__(self):
        return iter(self._wrappers)

    def __len__(self):
        return len(self._wrappers)
