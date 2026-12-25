"""
Ngữ cảnh thực thi kịch bản (Script Execution Context) cho máy ảo PASCL.
Tương ứng với LocalVarStack.java và VarTable.java trong JPAKMA.
Cung cấp API truy cập đối tượng Widget, điều phối cập nhật luồng GUI an toàn và xử lý độ trễ.
"""
import collections
import threading
import time
from typing import Any, List, Optional, Set
from PyQt6.QtCore import QObject, pyqtSignal, QTimer

from pme.script.widget_wrapper import WidgetWrapper, WidgetGroupWrapper

# Các hàm áp trạng thái đồ họa có tính lũy đẳng (idempotent) trên cùng 1 widget:
# nếu cùng (func, widget) xuất hiện nhiều lần trong một lô trước barrier (stamp/graph),
# chỉ cần chạy lệnh cuối cùng để tránh vẽ trung gian thừa.
_COALESCIBLE_GUI_FUNCS = frozenset({
    WidgetWrapper._apply_move_to,
    WidgetWrapper._apply_resize,
    WidgetWrapper._apply_set_value,
    WidgetWrapper._apply_set_text,
    WidgetWrapper._apply_move_start,
    WidgetWrapper._apply_move_end,
    WidgetWrapper._apply_move_vector,
    WidgetWrapper._apply_rotate,
    WidgetWrapper._apply_shear,
    WidgetWrapper._apply_visible,
})


class ScriptContext(QObject):
    """
    Ngữ cảnh thực thi kịch bản (Script Execution Context).
    Cung cấp API truy cập đối tượng, điều phối cập nhật luồng GUI an toàn và xử lý độ trễ.
    """
    step_executed = pyqtSignal()
    ui_action_dispatched = pyqtSignal(object, tuple)
    _ui_flush_requested = pyqtSignal()
    # Mot dong output cua lenh print/println trong kich ban (ap runtimePrintEvent
    # cua PASCLEvent.java: JPAKMA in thang ConsoleMsg xuong console cuoi tab Script).
    console_output = pyqtSignal(str)

    def __init__(self, scene, parent=None):
        super().__init__(parent)
        self.scene = scene
        self._gui_thread_id: int = threading.get_ident()
        # Manager do luong Measle cho cac ham setupMeasurement()/getMeasurement()...
        # (WidgetFunctions.java:762-925); PMEEngine truyen vao khi chay kich ban.
        self.measle = None
        self._stopped = False
        self._paused = False
        self._pending_widgets: Set[Any] = set()
        self._ui_queue: collections.deque = collections.deque()
        self._ui_flush_lock = threading.Lock()
        self._ui_flush_scheduled: bool = False
        # Cache Wrapper theo tên: PASCL truy cập cùng một vật thể rất nhiều lần
        # mỗi bước, không cần dựng lại WidgetWrapper (và không quét lại Scene).
        self._wrapper_cache: dict = {}
        # Bảng tên (chữ thường) -> widget & bảng nhóm dựng trên GUI thread để ScriptThread
        # tra cứu coordsys / setGroupVisible mà không gọi scene.items() từ luồng nền.
        self._name_map: dict = {}
        self._group_map: dict[str, list[str]] = {}
        self.legacy_y_down: bool = False
        self.refresh_widget_map()

        self.ui_action_dispatched.connect(self._execute_gui_action)
        self._ui_flush_requested.connect(self.drain_ui_actions)

        self._flush_timer = QTimer(self)
        self._flush_timer.setInterval(25)  # 40 FPS
        self._flush_timer.timeout.connect(self._flush_dirty_widgets)
        self._flush_timer.start()

    def is_gui_thread(self) -> bool:
        """True nếu lời gọi hiện tại đang chạy trên luồng GUI sở hữu ScriptContext."""
        return threading.get_ident() == self._gui_thread_id

    def refresh_widget_map(self):
        """Dựng bảng tên (chữ thường) -> item trên GUI thread và làm mới cache CoordFrame."""
        if not self.scene or not self.is_gui_thread():
            return
        new_map: dict = {}
        group_map: dict[str, list[str]] = {}

        def _add_group_member(g_key: str, w_key: str):
            gk = str(g_key or "").strip().lower()
            wk = str(w_key or "").strip().lower()
            if not gk or not wk:
                return
            bucket = group_map.setdefault(gk, [])
            if wk not in bucket:
                bucket.append(wk)

        from util.coord_convention import is_legacy_jpakma_creator
        doc = getattr(self.scene, "document", None)
        self.legacy_y_down = is_legacy_jpakma_creator(
            getattr(doc, "creator", "") if doc is not None else ""
        )
        doc_groups = getattr(doc, "groups", None) if doc is not None else None
        if isinstance(doc_groups, dict):
            for gid, ginfo in doc_groups.items():
                if not isinstance(ginfo, dict):
                    continue
                g_disp = str(ginfo.get("name") or "").strip()
                for m in ginfo.get("members", ()):
                    _add_group_member(gid, m)
                    if g_disp and g_disp.lower() != str(gid).strip().lower():
                        _add_group_member(g_disp, m)

        try:
            items = self.scene.items()
        except (RuntimeError, AttributeError):
            return
        for it in items:
            if getattr(it, "_is_handle", False) or getattr(it, "_is_modifier", False):
                continue
            nm = str(getattr(it, "name", "") or "").strip().lower()
            if nm:
                new_map.setdefault(nm, it)
            mdl = getattr(it, "model", None)
            mnm = str(getattr(mdl, "name", "") or "").strip().lower() if mdl is not None else ""
            if mnm:
                new_map.setdefault(mnm, it)
            if mdl is not None:
                g_attr = mdl.get("group", "")
                if isinstance(g_attr, str) and g_attr.strip():
                    _add_group_member(g_attr, nm or mnm)
            # Đảm bảo _cached_coord_frame / _cached_coord_frames sẵn sàng trước khi ScriptThread chạy
            if hasattr(it, "coord_frame") and callable(it.coord_frame):
                try:
                    it.coord_frame(0)
                except Exception:
                    pass
        self._name_map = new_map
        self._group_map = group_map

    def get_group_widgets(self, group_name: str) -> list[Any]:
        """Trả về danh sách widget item thuộc nhóm theo ID hoặc tên hiển thị (an toàn luồng)."""
        key = str(group_name or "").strip().lower()
        if not key:
            return []
        result = []
        seen = set()
        for w_key in self._group_map.get(key, ()):
            it = self._name_map.get(w_key)
            if it is not None and id(it) not in seen:
                seen.add(id(it))
                result.append(it)
        if not result and self.scene is not None and self.is_gui_thread():
            try:
                for it in self.scene.items():
                    mdl = getattr(it, "model", None)
                    if mdl is not None and str(mdl.get("group", "") or "").strip().lower() == key:
                        if id(it) not in seen:
                            seen.add(id(it))
                            result.append(it)
            except Exception:
                pass
        return result

    def find_widget_item(self, name: str) -> Optional[Any]:
        """Tra cứu widget item an toàn luồng (không phân biệt hoa/thường)."""
        key = str(name or "").strip().lower()
        if not key:
            return None
        hit = self._name_map.get(key)
        if hit is not None:
            return hit
        cached = self._wrapper_cache.get(key)
        if cached is not None:
            return cached[0]
        if self.scene is not None and self.is_gui_thread():
            try:
                from util import scene_index
                it = scene_index.find_widget(self.scene, key)
                if it is not None:
                    self._name_map[key] = it
                    return it
            except Exception:
                pass
        return None

    def dispatch_to_gui(self, func, *args):
        """Chuyển giao hành động cập nhật GUI an toàn sang luồng GUI theo lô (batch)
        thay vì phát hàng nghìn tín hiệu Qt rời rạc làm nghẽn vòng lặp sự kiện chuột/vẽ."""
        if self._stopped:
            return
        if threading.get_ident() == self._gui_thread_id:
            try:
                func(*args)
            except Exception:
                pass
            return
        self._ui_queue.append((func, args))
        if not self._ui_flush_scheduled:
            self.request_ui_flush()

    def request_ui_flush(self):
        """Đặt lịch xả lô cập nhật GUI đúng 1 lần (coalesced signal) khi có mục chờ."""
        if self._stopped or not self._ui_queue:
            return
        with self._ui_flush_lock:
            if self._ui_flush_scheduled:
                return
            self._ui_flush_scheduled = True
        try:
            self._ui_flush_requested.emit()
        except (RuntimeError, Exception):
            with self._ui_flush_lock:
                self._ui_flush_scheduled = False

    def drain_ui_actions(self):
        """Thực thi toàn bộ lô thao tác GUI đang chờ trong một lượt (gộp lệnh trùng)."""
        with self._ui_flush_lock:
            self._ui_flush_scheduled = False
        if not self._ui_queue:
            return
        batch = []
        q = self._ui_queue
        while q:
            try:
                batch.append(q.popleft())
            except IndexError:
                break
        if not batch:
            return

        # Gộp các lệnh lũy đẳng trên cùng (func, widget) trong mỗi đoạn giữa các rào chắn
        # (stamp, addGraphPoint, clearGraph, move_in_graph_frame, ... luôn giữ nguyên thứ tự).
        # Các chuỗi addGraphPoint liên tiếp trên cùng GraphWidget được nạp gộp để chỉ
        # gọi _refresh_coord_frames() + update() ĐÚNG 1 LẦN mỗi lô.
        coalescible = _COALESCIBLE_GUI_FUNCS
        add_pt_fn = WidgetWrapper._apply_add_point
        segment: dict = {}
        dirty_graphs: dict = {}

        def _flush_graphs():
            if not dirty_graphs:
                return
            for gw in dirty_graphs.values():
                try:
                    if hasattr(gw, "finish_batch_points"):
                        gw.finish_batch_points()
                    elif hasattr(gw, "update"):
                        gw.update()
                except Exception:
                    pass
            dirty_graphs.clear()

        def _run_segment():
            if not segment:
                return
            for fn, a in segment.values():
                try:
                    fn(*a)
                except Exception:
                    pass
            segment.clear()

        for func, args in batch:
            if func is add_pt_fn and len(args) == 4:
                _run_segment()
                gw, c_idx, fx, fy = args
                try:
                    if hasattr(gw, "finish_batch_points"):
                        gw.add_point(c_idx, fx, fy, defer_update=True)
                        dirty_graphs[id(gw)] = gw
                    elif hasattr(gw, "add_point"):
                        gw.add_point(c_idx, fx, fy)
                except Exception:
                    pass
            elif func in coalescible and args:
                _flush_graphs()
                key = (func, id(args[0]))
                if key in segment:
                    del segment[key]
                segment[key] = (func, args)
            else:
                _flush_graphs()
                _run_segment()
                try:
                    func(*args)
                except Exception:
                    pass
        _flush_graphs()
        _run_segment()

    def console_print(self, text: str):
        """Phat mot dong output kich ban.

        Goi duoc tu luong chay nen: ScriptContext song o luong GUI nen Qt
        tu dong queue signal ve dung luong (chi nhu step_executed van lam)."""
        self.console_output.emit(text)

    def _execute_gui_action(self, func, args):
        """Thực thi thao tác đồ họa trên luồng GUI chính."""
        try:
            func(*args)
        except Exception:
            pass

    def mark_widget_dirty(self, widget):
        """Ghi nhận widget cần cập nhật vào tập hợp."""
        self._pending_widgets.add(widget)

    def _flush_dirty_widgets(self):
        """Hàm đồng bộ chạy trên GUI thread để cập nhật giao diện nhịp nhàng."""
        self.drain_ui_actions()
        if not self._pending_widgets:
            return
        to_update = list(self._pending_widgets)
        self._pending_widgets.clear()
        for widget in to_update:
            try:
                if hasattr(widget, "update_from_model"):
                    widget.update_from_model()
                elif hasattr(widget, "update"):
                    widget.update()
            except RuntimeError:
                pass

    def get_widget(self, name: str) -> Optional[WidgetWrapper]:
        """Tìm widget theo tên trong Scene và bọc trong WidgetWrapper.

        Dùng chỉ mục tên của Scene (`util.scene_index`) + cache Wrapper theo tên
        thay vì quét `scene.items()` cho mỗi lần truy cập từ kịch bản PASCL.
        """
        if not self.scene or not name:
            return None
        target_name = str(name).strip().lower()

        cached = self._wrapper_cache.get(target_name)
        if cached is not None:
            item, wrapper = cached
            try:
                if not self.is_gui_thread() or item.scene() is self.scene:
                    return wrapper
            except RuntimeError:
                pass
            self._wrapper_cache.pop(target_name, None)

        if not self.is_gui_thread():
            hit = self._name_map.get(target_name)
            return self._wrap_widget(hit, target_name) if hit is not None else None

        try:
            from util import scene_index

            # 1. Tra cứu chính xác theo tên (không phân biệt hoa thường)
            item = scene_index.find_widget(self.scene, target_name)
            if item is not None:
                return self._wrap_widget(item, target_name)

            # 2. Dự phòng thông minh cho quả cầu / bóng / oval
            if target_name in ("ball", "circle", "oval", "sphere", "bong", "quabong", "qua_bong", "qua_cau"):
                for it in self.scene.items():
                    if it.__class__.__name__ == "OvalWidget" or getattr(it, "name", "").lower().startswith("oval"):
                        return self._wrap_widget(it, target_name)

            # 3. Dự phòng nếu chỉ có duy nhất 1 widget hình khối trên canvas
            # Dùng duck-typing (model + rect) thay vì isinstance(Widget) để tầng
            # PME không phải import lớp GUI.
            other_widgets = [
                it for it in self.scene.items()
                if getattr(it, "model", None) is not None
                and hasattr(it, "rect")
                and not getattr(it, "_is_handle", False)
                and not getattr(it, "_is_modifier", False)
                and it.__class__.__name__ not in ("ResizeHandle", "RotateModifier", "ArrowWidgetModifier")
            ]
            if len(other_widgets) == 1:
                return self._wrap_widget(other_widgets[0], target_name)
        except RuntimeError:
            pass
        return None

    def _wrap_widget(self, item, key: str) -> WidgetWrapper:
        """Bọc item thành WidgetWrapper và lưu vào cache theo tên tra cứu."""
        wrapper = WidgetWrapper(item, self.scene, self)
        self._wrapper_cache[key] = (item, wrapper)
        if isinstance(key, str) and key:
            self._name_map[key] = item
        return wrapper

    def wrap_widget(self, item) -> WidgetWrapper:
        """0.8.12: Bọc widget được tạo TRỰC TIẾP từ script (hàm toàn cục
        createWidget - CreateWidgetNode.java) thành wrapper để gọi method ngay:
        `<w> := createWidget("Rect",0,0,50,50); <w>.setColor(..)`.

        Khác get_widget(): ở đây đã có sẵn đối tượng (không cần tìm theo tên),
        nhưng vẫn ghi cache theo tên của chính widget đó để lần sau tham
        chiếu `<tên>` trúng cùng một wrapper (duy nhất một đối tượng, không
        phóng wrapper trùng lặp). Cách này nằm trong pme, không nợ gui.
        """
        name = str(getattr(item, "name", "") or "").strip().lower()
        return self._wrap_widget(item, name or id(item))

    def get_widget_group(self, items: list) -> WidgetGroupWrapper:
        """Tạo nhóm tập hợp các widget."""
        wrappers = []
        for it in items:
            if isinstance(it, WidgetWrapper):
                wrappers.append(it)
            elif isinstance(it, str):
                w = self.get_widget(it)
                if w:
                    wrappers.append(w)
        return WidgetGroupWrapper(wrappers)

    def get_all_widgets(self) -> WidgetGroupWrapper:
        """Lấy toàn bộ các widget trong Scene (< * >)."""
        wrappers = []
        if self.scene:
            try:
                for item in self.scene.items():
                    if hasattr(item, "model") and item.model:
                        wrappers.append(WidgetWrapper(item, self.scene, self))
            except Exception:
                pass
        return WidgetGroupWrapper(wrappers)

    def should_stop(self) -> bool:
        return self._stopped

    def is_paused(self) -> bool:
        return self._paused

    def stop(self):
        self._stopped = True
        self._ui_queue.clear()
        if hasattr(self, "_flush_timer"):
            try:
                if threading.get_ident() == self._gui_thread_id:
                    if self._flush_timer.isActive():
                        self._flush_timer.stop()
                else:
                    self.ui_action_dispatched.emit(self._flush_timer.stop, ())
            except Exception:
                pass

    def pause(self):
        self._paused = True

    def resume(self):
        self._paused = False

    def sleep(self, ms: float):
        """Tạm dừng luồng có kiểm tra cờ dừng/tạm dừng, xả lô GUI ngay đầu nhịp và tạo áp lực ngược nhẹ."""
        if not self._stopped:
            self.request_ui_flush()
        total_sec = max(0.0005, float(ms) / 1000.0)
        start = time.perf_counter()
        while True:
            try:
                if self._stopped:
                    return
                while self._paused and not self._stopped:
                    time.sleep(0.02)
            except (RuntimeError, Exception):
                return
            elapsed = time.perf_counter() - start
            remaining = total_sec - elapsed
            if remaining <= 0.0:
                # Backpressure nhẹ: nếu luồng GUI chưa kịp xả hàng đợi quá dài, nhường CPU thêm tối đa 30ms
                if len(self._ui_queue) > 256 and elapsed < total_sec + 0.03:
                    self.request_ui_flush()
                    time.sleep(0.005)
                    continue
                break
            time.sleep(min(0.015, max(0.001, remaining)))
        try:
            if not self._stopped:
                self.step_executed.emit()
        except (RuntimeError, Exception):
            pass
