"""
Cầu nối PME -> Giao diện (Dependency Inversion).

PMEEngine (tầng pme) KHÔNG được biết MainView. Nó chỉ trao đổi qua đối tượng
cầu nối dưới đây do lớp trình diễn (gui) cài đặt. Nhờ vậy chiều phụ thuộc vẫn
là `gui -> pme` như sơ đồ tầng (EA/PyPAKMA Layer Architecture).

Ánh xạ JPAKMA: PME phát tín hiệu (stateChanged, stepDispatched...) và View tự
cập nhật; ở đây PME gọi các lời gọi có tên rõ ràng thay vì tự thao tác widget.
"""


class PMEViewBridge:
    """Cài đặt phần giao diện mà PMEEngine cần (xem pme/pme_engine.py)."""

    def __init__(self, main_view):
        self.main_view = main_view

    # -----------------------------------------------------------------
    # Tiện ích nội bộ
    # -----------------------------------------------------------------

    def _panel_of(self, view_name: str):
        """Panel chứa các item của một tab (GraphView/PMView)."""
        view = getattr(self.main_view, view_name, None)
        if view is None:
            return None
        return (getattr(view, "panel", None)
                or getattr(view, "widget_panel", None)
                or getattr(view, "canvas_scene", None))

    # -----------------------------------------------------------------
    # Tài liệu / kịch bản
    # -----------------------------------------------------------------

    def sync_document(self):
        """Đẩy thay đổi đang có trên canvas xuống Document trước khi sinh script."""
        sync = getattr(self.main_view, "sync_document_from_views", None)
        if callable(sync):
            sync()

    def set_script_text(self, script: str):
        """Hiển thị kịch bản PASCL vừa sinh trong ScriptView (nếu đang mở) mà không làm bẩn trạng thái lưu."""
        script_view = getattr(self.main_view, "script_view", None)
        pane = getattr(script_view, "text_pane", None)
        if pane is not None:
            if hasattr(script_view, "set_editor_text_silently"):
                script_view.set_editor_text_silently(pane, script)
            else:
                pane.setPlainText(script)

    def show_animation_tab(self):
        """Chuyển sang Tab Hoạt họa để người dùng theo dõi."""
        tabbed = getattr(self.main_view, "tabbed_pane", None)
        if tabbed is not None:
            tabbed.setCurrentIndex(0)

    # -----------------------------------------------------------------
    # Canvas hoạt họa
    # -----------------------------------------------------------------

    def animation_scene(self):
        """Scene mà bộ thông dịch PASCL thao tác."""
        gv = getattr(self.main_view, "graph_view", None)
        return getattr(gv, "canvas_scene", None) if gv is not None else None

    def animation_panel(self):
        panel = self._panel_of("graph_view")
        if panel is None:
            gv = getattr(self.main_view, "graph_view", None)
            panel = getattr(gv, "canvas_scene", None) if gv is not None else None
        return panel

    def animation_items(self):
        panel = self.animation_panel()
        return panel.items() if panel is not None else []

    def read_gui_control_values(self) -> dict:
        """Doc gia tri hien tai cua cac GUI control tren Tab Animation (chay tren GUI thread).

        Dung de nap snapshot an toan luong cho PMMeasure (measureType == 6) truoc
        khi khoi chay PMEThread (BUG-08).
        """
        values = {}
        for item in self.animation_items():
            name = getattr(item, "name", "")
            if not name:
                continue
            val = None
            if hasattr(item, "get_value") and callable(item.get_value):
                try:
                    val = float(item.get_value())
                except (TypeError, ValueError):
                    val = None
            elif hasattr(item, "value"):
                raw = item.value() if callable(item.value) else item.value
                try:
                    val = float(raw)
                except (TypeError, ValueError):
                    val = None
            elif hasattr(item, "model") and item.model is not None:
                for key in ("value", "Value", "selected", "checked"):
                    if item.model.contains(key):
                        try:
                            val = float(item.model.get(key))
                            break
                        except (TypeError, ValueError):
                            pass
            if val is not None:
                values[name] = val
            # Touchpad 2 truc (value0/value1 + target0/target1): nap du 2 truc vao snapshot
            mdl = getattr(item, "model", None)
            if mdl is not None and (mdl.contains("value0") or mdl.contains("value1")):
                try:
                    vx = float(item.get_value(0)) if hasattr(item, "get_value") else float(mdl.get_double("value0", 0.0))
                    vy = float(item.get_value(1)) if hasattr(item, "get_value") else float(mdl.get_double("value1", 0.0))
                    values[f"{name}_x"] = vx
                    values[f"{name}_y"] = vy
                    t0 = (mdl.get_string("target0", "") or "").strip()
                    t1 = (mdl.get_string("target1", "") or "").strip()
                    if t0:
                        values[t0] = vx
                    if t1:
                        values[t1] = vy
                except (TypeError, ValueError):
                    pass
            # Scrollbar targetVar: dong bo bien dich ro rang vao snapshot
            if mdl is not None and mdl.contains("targetVar") and val is not None:
                tvar = (mdl.get_string("targetVar", "") or "").strip()
                if tvar:
                    values[tvar] = val
        return values

    def read_gui_target_values(self) -> dict:
        """Doc gia tri ban dau cua cac bien dich duoc gan ro rang (Touchpad target0/1, Scrollbar targetVar)."""
        targets = {}
        for item in self.animation_items():
            mdl = getattr(item, "model", None)
            if mdl is None:
                continue
            if mdl.contains("target0") or mdl.contains("target1"):
                try:
                    t0 = (mdl.get_string("target0", "") or "").strip()
                    t1 = (mdl.get_string("target1", "") or "").strip()
                    if t0:
                        vx = float(item.get_value(0)) if hasattr(item, "get_value") else float(mdl.get_double("value0", 0.0))
                        targets[t0] = vx
                    if t1:
                        vy = float(item.get_value(1)) if hasattr(item, "get_value") else float(mdl.get_double("value1", 0.0))
                        targets[t1] = vy
                except (TypeError, ValueError):
                    pass
            if mdl.contains("targetVar"):
                try:
                    tvar = (mdl.get_string("targetVar", "") or "").strip()
                    if tvar:
                        v = float(item.get_value()) if hasattr(item, "get_value") else float(mdl.get_double("value", 0.0))
                        targets[tvar] = v
                except (TypeError, ValueError):
                    pass
        return targets

    def reset_graphs(self):
        """Xóa các đường cong đồ thị của lần chạy trước."""
        for item in self.animation_items():
            reset = getattr(item, "reset_graph", None)
            if callable(reset):
                reset()

    def capture_graph_counts(self) -> dict:
        """Lấy số điểm hiện có trên từng đường cong của mọi GraphWidget."""
        panel = self.animation_panel()
        fn = getattr(panel, "capture_graph_counts", None)
        return fn() if callable(fn) else {}

    def snapshot_graph_curves(self) -> dict:
        """Chụp đầy đủ các điểm đã vẽ của mọi GraphWidget để cắt lát khi Replay."""
        panel = self.animation_panel()
        fn = getattr(panel, "snapshot_graph_curves", None)
        return fn() if callable(fn) else {}

    def apply_graph_slice(self, full_curves: dict, counts=None) -> None:
        """Cắt lát (hoặc khôi phục đầy đủ khi counts=None) đồ thị theo khung Replay."""
        panel = self.animation_panel()
        fn = getattr(panel, "apply_graph_slice", None)
        if callable(fn):
            fn(full_curves, counts)

    def capture_visual_frame(self) -> dict:
        """Chụp trạng thái trực quan nhẹ của các widget hoạt hình cho Replay."""
        panel = self.animation_panel()
        fn = getattr(panel, "capture_visual_frame", None)
        return fn() if callable(fn) else {}

    def apply_visual_frame(self, frame: dict) -> None:
        """Áp lại trạng thái trực quan của một khung Replay lên các widget hoạt hình."""
        panel = self.animation_panel()
        fn = getattr(panel, "apply_visual_frame", None)
        if callable(fn):
            fn(frame)

    def rebuild_animation(self):
        """Dựng lại toàn bộ widget hoạt họa từ tài liệu thiết kế."""
        gv = getattr(self.main_view, "graph_view", None)
        doc = getattr(self.main_view, "document", None)
        if gv is not None and doc is not None:
            gv.set_document(doc)

    def clear_stamps(self):
        """Xóa vệt quỹ đạo Stamping trên Canvas."""
        gv = getattr(self.main_view, "graph_view", None)
        if gv is None:
            return
        clear = getattr(gv, "clear_canvas_trails", None)
        if not callable(clear):
            clear = getattr(gv, "clear_stamped_canvas", None)
        if callable(clear):
            clear()

    def control_videos(self, action: str, t: float = 0.0, t0: float = 0.0, speed_up: float = 1.0):
        """Đồng bộ tất cả VideoWidget trên Canvas với vòng đời mô phỏng (start/pause/resume/stop/seek)."""
        for item in self.animation_items():
            if not hasattr(item, "on_simulation_start"):
                continue
            try:
                if action == "start":
                    try:
                        item.on_simulation_start(playback_rate=speed_up)
                    except TypeError:
                        item.on_simulation_start()
                elif action == "pause":
                    item.on_simulation_pause()
                elif action == "resume":
                    item.on_simulation_resume()
                elif action == "stop":
                    item.on_simulation_stop()
                elif action == "seek":
                    item.seek_simulation_time(t, t0)
            except Exception:
                pass

    def has_resettable_artifacts(self) -> bool:
        """Kiểm tra Canvas có kết quả chạy cũ cần nút Reset dọn hay không (đường cong Graph, vết Stamp, video đang phát)."""
        for item in self.animation_items():
            if getattr(item, "_is_stamp", False):
                return True
            curves = getattr(item, "curves", None)
            if curves:
                try:
                    if any(len(getattr(c, "points", ())) > 0 for c in curves):
                        return True
                except Exception:
                    pass
            is_playing = getattr(item, "is_playing", None)
            if callable(is_playing):
                try:
                    if is_playing():
                        return True
                except Exception:
                    pass
        return False

    # -----------------------------------------------------------------
    # Tab Mô hình
    # -----------------------------------------------------------------

    def model_items(self):
        panel = self._panel_of("pm_view")
        return panel.items() if panel is not None else []
