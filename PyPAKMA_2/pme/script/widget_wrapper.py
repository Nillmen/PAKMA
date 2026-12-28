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


_MISSING = object()


class WidgetWrapper:
    """Lớp bọc đối tượng đồ họa Widget cho kịch bản tương tác."""
    def __init__(self, widget, scene, context: Any):
        self._widget = widget
        self._scene = scene
        self._context = context

    def setAttr(self, key: str, value: Any, *, mark_dirty: bool = True):
        """Thiết lập thuộc tính mô hình và đánh dấu cần làm mới khi chưa có đường dispatch riêng."""
        try:
            if hasattr(self._widget, "model") and self._widget.model:
                self._widget.model.put(key, value)
                # Nếu script đổi vị trí/kích thước/dải của CoordinateWidget (vd leiterschaukelind.pap),
                # cập nhật ngay _cached_coord_frame thuần Python (0 lời gọi Qt, an toàn luồng).
                if (str(key) in ("x", "y", "width", "height", "xrange", "yrange", "xdirection", "ydirection")
                        and hasattr(self._widget, "_cached_coord_frame")
                        and not hasattr(self._widget, "_cached_coord_frames")):
                    self._refresh_axis_frame_from_model(self._widget)
                if mark_dirty and hasattr(self._context, "mark_widget_dirty"):
                    self._context.mark_widget_dirty(self._widget)
        except RuntimeError:
            pass

    @staticmethod
    def _refresh_axis_frame_from_model(widget):
        """Cập nhật _cached_coord_frame của CoordinateWidget thuần Python từ model (không gọi Qt)."""
        try:
            from util.coord_convention import CoordFrame
            m = widget.model
            x = float(m.get("x", 0.0) or 0.0)
            y = float(m.get("y", 0.0) or 0.0)
            w = float(m.get("width", 100.0) or 100.0)
            h = float(m.get("height", 100.0) or 100.0)
            xr = float(m.get("xrange", 25.0) if m.get("xrange", None) is not None else 25.0)
            yr = float(m.get("yrange", 25.0) if m.get("yrange", None) is not None else 25.0)
            xd = int(m.get("xdirection", 1) if m.get("xdirection", None) is not None else 1)
            yd = int(m.get("ydirection", 0) if m.get("ydirection", None) is not None else 0)
            margin = float(getattr(widget, "DASH_MARGIN", 23.0))
            widget._cached_coord_frame = CoordFrame.from_axes(
                x + w / 2.0, y + h / 2.0,
                max(1.0, w / 2.0 - margin), max(1.0, h / 2.0 - margin),
                xr, yr, xd, yd,
                label=str(getattr(widget, "name", "") or ""),
            )
        except Exception:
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

    def _is_gui_thread(self) -> bool:
        ctx = self._context
        if ctx is not None and hasattr(ctx, "is_gui_thread") and callable(ctx.is_gui_thread):
            return bool(ctx.is_gui_thread())
        return True

    def _get_coordsys_name(self) -> Optional[str]:
        """Lấy tên hệ tọa độ gắn kèm nếu có (coordsys / coordSys)."""
        if hasattr(self._widget, "model") and self._widget.model:
            cs = self._widget.model.get("coordsys") or self._widget.model.get("coordSys")
            if cs:
                return str(cs).strip()
        if hasattr(self._widget, "coordsys") and getattr(self._widget, "coordsys"):
            return str(getattr(self._widget, "coordsys")).strip()
        return None

    def _get_coordsys_index(self) -> int:
        if hasattr(self._widget, "model") and self._widget.model:
            raw = self._widget.model.get("coordsysidx", 0)
            try:
                idx = int(raw if raw is not None else 0)
                return idx if idx >= 0 else 0
            except (TypeError, ValueError):
                return 0
        return 0

    def _resolve_coord_widget(self) -> Optional[Any]:
        """Tra cứu widget hệ tọa độ gắn kèm (an toàn luồng trên ScriptThread)."""
        coord_name = self._get_coordsys_name()
        if not coord_name:
            return None
        coord_w = None
        ctx = self._context
        if ctx is not None and hasattr(ctx, "find_widget_item") and callable(ctx.find_widget_item):
            coord_w = ctx.find_widget_item(coord_name)
        elif self._scene is not None and self._is_gui_thread():
            try:
                from util import scene_index
                coord_w = scene_index.find_widget(self._scene, coord_name)
            except Exception:
                coord_w = None
        return None if coord_w is self._widget else coord_w

    def _get_coord_frame(self):
        """Trả về CoordFrame bất biến của widget (an toàn luồng trên ScriptThread)."""
        from util.coord_convention import CoordFrame
        screen_frame = (
            CoordFrame.screen_y_down()
            if getattr(self._context, "legacy_y_down", False)
            else CoordFrame.screen()
        )
        coord_w = self._resolve_coord_widget()
        if coord_w is None:
            return screen_frame
        idx = self._get_coordsys_index()
        if self._is_gui_thread() and hasattr(coord_w, "coord_frame") and callable(coord_w.coord_frame):
            try:
                return coord_w.coord_frame(idx)
            except Exception:
                pass
        if self._is_gui_thread() and hasattr(coord_w, "to_screen") and callable(coord_w.to_screen):
            try:
                is_graph = hasattr(coord_w, "get_scale")
                ox, oy = coord_w.to_screen(0.0, 0.0, idx) if is_graph else coord_w.to_screen(0.0, 0.0)
                ux, uy = coord_w.to_screen(1.0, 1.0, idx) if is_graph else coord_w.to_screen(1.0, 1.0)
                return CoordFrame(ox=float(ox), oy=float(oy), sx=float(ux - ox), sy=float(uy - oy))
            except Exception:
                pass
        # Luồng nền (ScriptThread): chỉ đọc cache CoordFrame bất biến, không gọi API Qt.
        frames = getattr(coord_w, "_cached_coord_frames", None)
        if frames:
            return frames[idx] if 0 <= idx < len(frames) else frames[0]
        cached = getattr(coord_w, "_cached_coord_frame", None)
        if cached is not None:
            return cached
        return screen_frame

    def _transform_point(self, x: float, y: float) -> tuple[float, float]:
        """Đổi tọa độ script (hệ quy chiếu của widget hoặc Screen Y-lên) sang Scene px."""
        return self._get_coord_frame().to_scene(float(x), float(y))

    def _transform_delta(self, dx: float, dy: float) -> tuple[float, float]:
        """Chuyển đổi kích thước (luôn không âm) sang Scene px (hỗ trợ cả GraphWidget)."""
        return self._get_coord_frame().size_to_scene(float(dx), float(dy))

    def _scene_size(self) -> tuple[float, float]:
        """Kích thước nội bộ (width, height) theo Scene px (không quy đổi coordsys)."""
        mdl = getattr(self._widget, "model", None)
        if mdl is not None:
            mw = mdl.get("width", None)
            mh = mdl.get("height", None)
            if mw is not None and mh is not None:
                try:
                    return float(mw), float(mh)
                except (TypeError, ValueError):
                    pass
        if self._is_gui_thread() and hasattr(self._widget, "rect"):
            try:
                r = self._widget.rect()
                return float(r.width()), float(r.height())
            except Exception:
                pass
        return float(self.getAttr("width", 0.0) or 0.0), float(self.getAttr("height", 0.0) or 0.0)

    def _scene_xy(self) -> tuple[float, float]:
        """Tọa độ gốc Scene px (top-left; riêng Oval/Circle là center như quy ước cũ)."""
        cls_name = self._widget.__class__.__name__
        is_oval = cls_name == "OvalWidget"
        is_circle = cls_name == "CircleWidget"
        is_center_cls = is_oval or is_circle
        mdl = getattr(self._widget, "model", None)
        if mdl is not None and (not self._is_gui_thread() or not hasattr(self._widget, "mapToScene") or mdl.contains("x")):
            mx = mdl.get("x", None)
            my = mdl.get("y", None)
            if mx is not None and my is not None:
                try:
                    fx, fy = float(mx), float(my)
                    # OvalWidget lưu x,y là top-left -> cộng w/2, h/2; CircleWidget lưu x,y là tâm sẵn.
                    if is_oval:
                        w, h = self._scene_size()
                        return fx + w / 2.0, fy + h / 2.0
                    return fx, fy
                except (TypeError, ValueError):
                    pass
        if self._is_gui_thread() and hasattr(self._widget, "mapToScene") and hasattr(self._widget, "rect"):
            try:
                pt = self._widget.mapToScene(
                    self._widget.rect().center() if is_center_cls else self._widget.rect().topLeft()
                )
                return float(pt.x()), float(pt.y())
            except Exception:
                pass
        if self._is_gui_thread() and hasattr(self._widget, "scenePos"):
            try:
                sp = self._widget.scenePos()
                return float(sp.x()), float(sp.y())
            except Exception:
                pass
        return float(self.getAttr("x", 0.0) or 0.0), float(self.getAttr("y", 0.0) or 0.0)

    def _scene_center(self) -> tuple[float, float]:
        """Tọa độ tâm Scene px của widget khối."""
        if self._is_gui_thread() and hasattr(self._widget, "mapToScene") and hasattr(self._widget, "rect"):
            try:
                pt = self._widget.mapToScene(self._widget.rect().center())
                return float(pt.x()), float(pt.y())
            except Exception:
                pass
        mdl = getattr(self._widget, "model", None)
        if mdl is not None and mdl.contains("x") and mdl.contains("y"):
            try:
                if self._widget.__class__.__name__ == "CircleWidget":
                    return float(mdl.get("x")), float(mdl.get("y"))
                w, h = self._scene_size()
                return float(mdl.get("x")) + w / 2.0, float(mdl.get("y")) + h / 2.0
            except (TypeError, ValueError):
                pass
        sx, sy = self._scene_xy()
        w, h = self._scene_size()
        return sx + w / 2.0, sy + h / 2.0

    def _scene_endpoint(self, which: str) -> tuple[float, float]:
        """Tọa độ Scene px của điểm mút 'from' hoặc 'to'."""
        pt = self.getAttr(which, None)
        if pt is not None and isinstance(pt, (list, tuple)) and len(pt) >= 2:
            return float(pt[0]), float(pt[1])
        mdl = getattr(self._widget, "model", None)
        if mdl is not None and hasattr(mdl, "get_point"):
            p = mdl.get_point(which, None)
            if p is not None and len(p) >= 2:
                return float(p[0]), float(p[1])
        attr_local = "p_from" if which == "from" else "p_to"
        if self._is_gui_thread() and hasattr(self._widget, "mapToScene") and hasattr(self._widget, attr_local):
            try:
                sp = self._widget.mapToScene(getattr(self._widget, attr_local))
                return float(sp.x()), float(sp.y())
            except Exception:
                pass
        sx, sy = self._scene_xy()
        if which == "to":
            w, h = self._scene_size()
            return sx + w, sy + h
        return sx, sy

    def _dispatch_move(self, fx: float, fy: float, top_left_x: float, top_left_y: float,
                       cx: float, cy: float, *, is_center: bool):
        """Đồng bộ model/GUI cho moveTo & moveCenterTo; với GraphWidget trên luồng nền,
        đổi tọa độ trên GUI thread sau khi addGraphPoint/clearGraph trước đó đã chạy."""
        has_dispatch = hasattr(self._context, "dispatch_to_gui")
        coord_w = self._resolve_coord_widget() if (has_dispatch and not self._is_gui_thread()) else None
        if coord_w is not None and hasattr(coord_w, "_cached_coord_frames"):
            mdl = getattr(self._widget, "model", None)
            if mdl is not None:
                mdl.put("x", top_left_x)
                mdl.put("y", top_left_y)
            self._context.dispatch_to_gui(
                self._apply_move_in_graph_frame,
                self._widget, coord_w, self._get_coordsys_index(), fx, fy, is_center,
            )
            return
        mdl = getattr(self._widget, "model", None)
        if mdl is not None:
            cur_x = mdl.get("x", _MISSING)
            cur_y = mdl.get("y", _MISSING)
            if (isinstance(cur_x, (int, float)) and isinstance(cur_y, (int, float))
                    and abs(cur_x - top_left_x) <= 1e-5 and abs(cur_y - top_left_y) <= 1e-5
                    and getattr(self, "_has_dispatched_move", False)):
                return
        self._has_dispatched_move = True
        self.setAttr("x", top_left_x, mark_dirty=False)
        self.setAttr("y", top_left_y, mark_dirty=False)
        if has_dispatch:
            self._context.dispatch_to_gui(self._apply_move_to, self._widget, cx, cy)
        else:
            self._apply_move_to(self._widget, cx, cy)

    @staticmethod
    def _apply_move_in_graph_frame(widget, graph_w, scale_idx: int, fx: float, fy: float, is_center: bool):
        """Tính lại tọa độ trong GraphWidget trên GUI thread để khớp biên auto-scale sau addGraphPoint."""
        try:
            frame = graph_w.coord_frame(scale_idx) if hasattr(graph_w, "coord_frame") else None
            if frame is None:
                return
            sx, sy = frame.to_scene(fx, fy)
            if hasattr(widget, "rect"):
                r = widget.rect()
                w, h = float(r.width()), float(r.height())
            elif getattr(widget, "model", None) is not None:
                w = float(widget.model.get("width", 0.0) or 0.0)
                h = float(widget.model.get("height", 0.0) or 0.0)
            else:
                w, h = 0.0, 0.0
            if is_center:
                off_x, off_y = 0.0, 0.0
                if hasattr(widget, "self_anchor_scene_offset"):
                    off = widget.self_anchor_scene_offset()
                    off_x, off_y = float(off.x()), float(off.y())
                cx, cy = sx - off_x, sy - off_y
                top_left_x, top_left_y = cx - w / 2.0, cy - h / 2.0
            else:
                top_left_x, top_left_y = sx, sy
                cx, cy = sx + w / 2.0, sy + h / 2.0
            mdl = getattr(widget, "model", None)
            if mdl is not None:
                mdl.put("x", top_left_x)
                mdl.put("y", top_left_y)
            if hasattr(widget, "setPos"):
                widget.setPos(cx, cy)
            if hasattr(widget, "update"):
                widget.update()
        except Exception:
            pass

    def moveTo(self, x: float, y: float):
        """Di chuyển tọa độ vị trí của widget (Ánh xạ MoveWidgetCommand.java / MovePolygonWidgetCommand.java)."""
        fx, fy = float(x), float(y)
        sx, sy = self._transform_point(fx, fy)
        w, h = self._scene_size()
        center_x = sx + w / 2.0
        center_y = sy + h / 2.0
        self._dispatch_move(fx, fy, sx, sy, center_x, center_y, is_center=False)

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
        self.setAttr("width", sw, mark_dirty=False)
        self.setAttr("height", sh, mark_dirty=False)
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
            self.setAttr("value", args[0], mark_dirty=False)
            if hasattr(self._context, "dispatch_to_gui"):
                self._context.dispatch_to_gui(self._apply_set_value, self._widget, (args[0],))
            else:
                self._apply_set_value(self._widget, (args[0],))
        elif len(args) >= 2:
            idx = int(args[0])
            val = args[1]
            self.setAttr(f"value{idx}", val, mark_dirty=False)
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
        """Đặt nội dung văn bản hiển thị cho nút hoặc nhãn (bỏ qua nếu không đổi)."""
        text_str = str(text)
        mdl = getattr(self._widget, "model", None)
        if mdl is not None and getattr(self, "_has_dispatched_text", False):
            cur = mdl.get("text", _MISSING)
            if isinstance(cur, str) and cur == text_str:
                return
        self._has_dispatched_text = True
        self.setAttr("text", text_str, mark_dirty=False)
        if hasattr(self._context, "dispatch_to_gui"):
            self._context.dispatch_to_gui(self._apply_set_text, self._widget, text_str)
        else:
            self._apply_set_text(self._widget, text_str)

    @staticmethod
    def _apply_set_text(widget, text_str):
        try:
            if hasattr(widget, "set_text"):
                widget.set_text(text_str)
            else:
                if getattr(widget, "content", None) is not None:
                    widget.content = text_str
                if hasattr(widget, "update"):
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
        w, h = self._scene_size()
        off_x = 0.0
        off_y = 0.0
        if self._is_gui_thread() and hasattr(self._widget, "self_anchor_scene_offset"):
            try:
                off = self._widget.self_anchor_scene_offset()
                off_x, off_y = float(off.x()), float(off.y())
            except Exception:
                pass
        elif hasattr(self._widget, "model") and self._widget.model is not None:
            try:
                from util.constants import ATTR_SELF_ANCHOR, SELF_ANCHOR_DEFAULT, SELF_ANCHOR_GRID
                anch = str(self._widget.model.get(ATTR_SELF_ANCHOR, "") or SELF_ANCHOR_DEFAULT).strip().lower()
                u, v = SELF_ANCHOR_GRID.get(anch, (0.5, 0.5))
                off_x = (u - 0.5) * w
                off_y = (v - 0.5) * h
            except Exception:
                pass
        cx = sx - off_x
        cy = sy - off_y
        top_left_x = cx - w / 2.0
        top_left_y = cy - h / 2.0
        self._dispatch_move(fx, fy, top_left_x, top_left_y, cx, cy, is_center=True)

    def moveStart(self, x: float, y: float):
        """Đặt điểm gốc bắt đầu (from) cho widget 2 điểm mút (BarWidget, ArrowWidget)."""
        fx, fy = float(x), float(y)
        sx, sy = self._transform_point(fx, fy)
        if hasattr(self._widget, "model") and self._widget.model:
            self._widget.model.set_point("from", sx, sy)
        self.setAttr("from", (sx, sy), mark_dirty=False)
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
        self._set_end_scene(sx, sy)

    def _set_end_scene(self, sx: float, sy: float):
        if hasattr(self._widget, "model") and self._widget.model:
            self._widget.model.set_point("to", sx, sy)
        self.setAttr("to", (sx, sy), mark_dirty=False)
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
        """Đặt điểm ngọn theo tọa độ cực tính từ điểm gốc `from` (khớp JPAKMA ArrowWidgetCommand).

        ``p2_scene = p1_scene + frame.polar_to_scene(r, phi)`` — hoạt động thống nhất
        cho cả Screen coordinates lẫn widget gắn CoordinateWidget / GraphWidget.
        """
        fx, fy = self._scene_endpoint("from")
        dsx, dsy = self._get_coord_frame().polar_to_scene(float(r), float(phi))
        self._set_end_scene(fx + dsx, fy + dsy)

    def _set_vector_scene(self, sx1: float, sy1: float, sx2: float, sy2: float):
        """Đặt đồng thời điểm gốc & ngọn trong đúng 1 lần cập nhật model + 1 lệnh GUI."""
        mdl = getattr(self._widget, "model", None)
        if mdl is not None and getattr(self, "_has_dispatched_vec", False):
            pf = mdl.get_point("from", None)
            pt = mdl.get_point("to", None)
            if (pf is not None and pt is not None
                    and abs(float(pf[0]) - sx1) <= 1e-5 and abs(float(pf[1]) - sy1) <= 1e-5
                    and abs(float(pt[0]) - sx2) <= 1e-5 and abs(float(pt[1]) - sy2) <= 1e-5):
                return
        self._has_dispatched_vec = True
        if mdl is not None:
            mdl.set_point("from", sx1, sy1)
            mdl.set_point("to", sx2, sy2)
            mdl.put("from", (sx1, sy1))
            mdl.put("to", (sx2, sy2))
        if hasattr(self._context, "dispatch_to_gui"):
            self._context.dispatch_to_gui(self._apply_move_vector, self._widget, sx1, sy1, sx2, sy2)
        else:
            self._apply_move_vector(self._widget, sx1, sy1, sx2, sy2)

    @staticmethod
    def _apply_move_vector(widget, sx1: float, sy1: float, sx2: float, sy2: float):
        from PyQt6.QtCore import QPointF
        try:
            if hasattr(widget, "set_endpoints"):
                widget.set_endpoints(QPointF(sx1, sy1), QPointF(sx2, sy2), commit_model=False)
                return
            if hasattr(widget, "set_from_point"):
                widget.set_from_point(QPointF(sx1, sy1))
            elif hasattr(widget, "p_from"):
                widget.p_from = QPointF(sx1, sy1)
            if hasattr(widget, "set_to_point"):
                widget.set_to_point(QPointF(sx2, sy2))
            elif hasattr(widget, "p_to"):
                widget.p_to = QPointF(sx2, sy2)
            if hasattr(widget, "update"):
                widget.update()
        except Exception:
            pass

    def moveVector(self, x1: float, y1: float, x2: float, y2: float):
        """Đặt đồng thời cả điểm gốc và điểm ngọn cho vector (1 lệnh gộp thay vì 2)."""
        frame = self._get_coord_frame()
        sx1, sy1 = frame.to_scene(float(x1), float(y1))
        sx2, sy2 = frame.to_scene(float(x2), float(y2))
        self._set_vector_scene(sx1, sy1, sx2, sy2)

    def moveVectorPolar(self, x: float, y: float, r: float, phi: float):
        """Đặt điểm gốc và điểm ngọn theo tọa độ cực (1 lệnh gộp thay vì 2)."""
        frame = self._get_coord_frame()
        sx1, sy1 = frame.to_scene(float(x), float(y))
        dsx, dsy = frame.polar_to_scene(float(r), float(phi))
        self._set_vector_scene(sx1, sy1, sx1 + dsx, sy1 + dsy)

    def rotate(self, angle: float):
        """Xoay góc quay của widget."""
        ang = float(angle)
        self.setAttr("angle", ang, mark_dirty=False)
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
        self.setAttr("shearangle", deg, mark_dirty=False)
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
        sx, sy = self._scene_xy()
        return float(self._get_coord_frame().from_scene(sx, sy)[0])

    def getY(self) -> float:
        """Y theo hệ quy chiếu của chính widget (Screen -> Y hướng lên qua util.coord_convention)."""
        sx, sy = self._scene_xy()
        return float(self._get_coord_frame().from_scene(sx, sy)[1])

    def _model_y(self) -> float:
        """Y thô trong model/scene (Y hướng xuống, quy ước JPAKMA gốc)."""
        return float(self._scene_xy()[1])

    def getWidth(self) -> float:
        sw, sh = self._scene_size()
        return float(self._get_coord_frame().size_from_scene(sw, sh)[0])

    def getHeight(self) -> float:
        sw, sh = self._scene_size()
        return float(self._get_coord_frame().size_from_scene(sw, sh)[1])

    def getRadius(self) -> float:
        """Bán kính của CircleWidget / OvalWidget (quy đổi về hệ quy chiếu của widget)."""
        if self._is_gui_thread() and hasattr(self._widget, "radius") and callable(self._widget.radius):
            try:
                r_s = float(self._widget.radius())
                return float(self._get_coord_frame().size_from_scene(r_s, 0.0)[0])
            except Exception:
                pass
        return min(self.getWidth(), self.getHeight()) / 2.0

    def getLength(self) -> float:
        """Chiều dài của đối tượng 2 điểm mút (Arrow, Vector, Spring, Circle)."""
        if (hasattr(self._widget, "p_from") and hasattr(self._widget, "p_to")):
            fx, fy = self._scene_endpoint("from")
            tx, ty = self._scene_endpoint("to")
            return float(self._get_coord_frame().length_from_scene(tx - fx, ty - fy))
        return self.getWidth()

    def getCenterX(self) -> float:
        """Tọa độ X tâm đối tượng hình khối (theo hệ quy chiếu của widget)."""
        cx, cy = self._scene_center()
        return float(self._get_coord_frame().from_scene(cx, cy)[0])

    def getCenterY(self) -> float:
        """Tọa độ Y tâm đối tượng hình khối (theo hệ quy chiếu của widget)."""
        cx, cy = self._scene_center()
        return float(self._get_coord_frame().from_scene(cx, cy)[1])

    def _model_center_y(self) -> float:
        return float(self._scene_center()[1])

    def getStartX(self) -> float:
        """Tọa độ X điểm gốc của widget 2 điểm mút (Arrow, Spring, Bar)."""
        fx, fy = self._scene_endpoint("from")
        return float(self._get_coord_frame().from_scene(fx, fy)[0])

    def getStartY(self) -> float:
        """Tọa độ Y điểm gốc của widget 2 điểm mút (theo hệ quy chiếu của widget)."""
        fx, fy = self._scene_endpoint("from")
        return float(self._get_coord_frame().from_scene(fx, fy)[1])

    def _model_start_y(self) -> float:
        return float(self._scene_endpoint("from")[1])

    def getEndX(self) -> float:
        """Tọa độ X điểm ngọn của widget 2 điểm mút."""
        tx, ty = self._scene_endpoint("to")
        return float(self._get_coord_frame().from_scene(tx, ty)[0])

    def getEndY(self) -> float:
        """Tọa độ Y điểm ngọn của widget 2 điểm mút (theo hệ quy chiếu của widget)."""
        tx, ty = self._scene_endpoint("to")
        return float(self._get_coord_frame().from_scene(tx, ty)[1])

    def _model_end_y(self) -> float:
        return float(self._scene_endpoint("to")[1])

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
        """Ẩn/hiện widget trên scene (bỏ qua nếu trạng thái hiển thị không đổi)."""
        is_vis = bool(val)
        vis_int = 1 if is_vis else 0
        hid_int = 0 if is_vis else 1
        mdl = getattr(self._widget, "model", None)
        if mdl is not None and getattr(self, "_has_dispatched_vis", False):
            cur_v = mdl.get("visible", _MISSING)
            cur_h = mdl.get("hidden", _MISSING)
            if cur_v == vis_int and cur_h == hid_int:
                return
        self._has_dispatched_vis = True
        self.setAttr("visible", vis_int, mark_dirty=False)
        self.setAttr("hidden", hid_int, mark_dirty=False)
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

    def __getitem__(self, idx: Any) -> Optional[WidgetWrapper]:
        try:
            i = int(idx)
        except (TypeError, ValueError):
            return None
        if 0 <= i < len(self._wrappers):
            return self._wrappers[i]
        return None

    def __iter__(self):
        return iter(self._wrappers)

    def __len__(self):
        return len(self._wrappers)
