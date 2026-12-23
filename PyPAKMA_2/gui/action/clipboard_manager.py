"""
Bộ quản lý Clipboard Nội Bộ (Internal Model Clipboard - Singleton).
Lưu trữ bản sao snapshot thuộc tính XML sạch (Dictionary/Model) của các Widget,
hỗ trợ thao tác Sao chép (Copy), Cắt (Cut), Dán (Paste) và Nhân bản (Duplicate)
đồng bộ với hệ thống hoàn tác Undo/Redo (PasteWidgetCommand).
"""
from typing import Sequence, Optional, List, Dict, Any
from PyQt6.QtCore import QPointF
from gui.widget.widget import Widget
from gui.command.paste_widget_cmd import PasteWidgetCommand
from model.widget_model import WidgetModel


class ClipboardManager:
    """
    Bộ quản lý Clipboard nội bộ (Ánh xạ cơ chế Clipboard trong JPAKMA).
    Lưu trữ cấu trúc thuộc tính XML của các đối tượng được chọn độc lập với clipboard hệ thống.
    """
    _instance: Optional["ClipboardManager"] = None

    def __init__(self):
        self._items: List[Dict[str, Any]] = []
        self._paste_count: int = 0

    @classmethod
    def get_instance(cls) -> "ClipboardManager":
        """Lấy thể hiện Singleton của ClipboardManager."""
        if cls._instance is None:
            cls._instance = ClipboardManager()
        return cls._instance

    def has_data(self) -> bool:
        """Kiểm tra clipboard có dữ liệu đối tượng hay không."""
        return len(self._items) > 0

    def count(self) -> int:
        """Số lượng đối tượng hiện có trong clipboard."""
        return len(self._items)

    def clear(self):
        """Xóa sạch nội dung trong clipboard và đặt lại bộ đếm dán."""
        self._items.clear()
        self._paste_count = 0

    def copy_widgets(self, widgets: Sequence[Widget]) -> int:
        """
        Sao chép danh sách các Widget vào clipboard nội bộ.
        Chụp snapshot toàn bộ thuộc tính dữ liệu và lớp của Widget.
        """
        self._items.clear()
        self._paste_count = 0

        for w in widgets:
            if not isinstance(w, Widget):
                continue

            # Sao chép snapshot thuộc tính từ WidgetModel
            model_attrs = {}
            if hasattr(w, "model") and w.model:
                if hasattr(w.model, "data") and isinstance(w.model.data, dict):
                    model_attrs.update(w.model.data)
                if hasattr(w.model, "properties") and isinstance(w.model.properties, dict):
                    model_attrs.update(w.model.properties)
                if hasattr(w.model, "attributes") and isinstance(w.model.attributes, dict):
                    model_attrs.update(w.model.attributes)

            rect_w = (
                float(w.rect().width())
                if callable(getattr(w, "rect", None)) and w.rect().width() > 0
                else float(getattr(w, "width", 100.0))
            )
            rect_h = (
                float(w.rect().height())
                if callable(getattr(w, "rect", None)) and w.rect().height() > 0
                else float(getattr(w, "height", 60.0))
            )

            item_data = {
                "class": w.__class__,
                "prefix": getattr(w.__class__, "PREFIX", "w"),
                "name": getattr(w, "name", "w"),
                "x": float(w.x()),
                "y": float(w.y()),
                "width": rect_w,
                "height": rect_h,
                "model_attrs": model_attrs,
            }

            if hasattr(w, "p_from") and hasattr(w, "p_to"):
                p1_sc = w.mapToScene(w.p_from)
                p2_sc = w.mapToScene(w.p_to)
                item_data["p_from_scene"] = (float(p1_sc.x()), float(p1_sc.y()))
                item_data["p_to_scene"] = (float(p2_sc.x()), float(p2_sc.y()))

            # Lưu thêm các thuộc tính đồ họa đặc thù nếu có
            if hasattr(w, "fill_color") and w.fill_color:
                item_data["fill_color"] = w.fill_color.name()
            if hasattr(w, "border_color") and w.border_color:
                item_data["border_color"] = w.border_color.name()
            if hasattr(w, "angle"):
                item_data["angle"] = float(w.angle)

            self._items.append(item_data)

        return len(self._items)

    def paste_widgets(self, panel, offset: QPointF = QPointF(20.0, 20.0),
                      target_pos: Optional[QPointF] = None) -> Optional[PasteWidgetCommand]:
        """
        Dán các đối tượng từ clipboard lên panel chỉ định.
        Tự động tạo tên mới duy nhất (không trùng lặp) và tính toán tọa độ dịch chuyển.
        Tự động đóng gói vào PasteWidgetCommand để hỗ trợ Undo/Redo.
        """
        if not self.has_data() or not panel:
            return None

        self._paste_count += 1
        created_widgets: List[Widget] = []
        name_map: dict[str, str] = {}

        # Tính toán độ lệch vị trí (mỗi lần Paste tiếp tục dịch thêm một nấc)
        step = self._paste_count
        dx = offset.x() * step
        dy = offset.y() * step

        from util.task_progress import TaskProgress
        from util.i18n import tr

        parent_win = None
        views = panel.views() if hasattr(panel, "views") else []
        if views:
            parent_win = views[0].window()

        total = len(self._items)
        with TaskProgress(
            parent=parent_win,
            label=tr("ui.pasting", "Pasting objects..."),
            total=total,
            threshold=80,
            cancel_text=tr("common.cancel", "Cancel"),
            title=tr("ui.paste", "Paste"),
        ) as progress:
            for item_data in self._items:
                if progress.tick():
                    return None
                widget_cls = item_data["class"]
                prefix = item_data.get("prefix", "w")

                # 1. Sinh tên mới duy nhất trong Scene
                new_name = panel.generate_name(prefix)
                old_name = str(item_data.get("name") or "").strip()
                if old_name:
                    name_map[old_name.lower()] = new_name

                # 2. Khởi tạo Widget mới và gắn ngữ cảnh tài liệu / chế độ thiết kế
                w = widget_cls(name=new_name)
                doc = getattr(panel, "document", None) or getattr(panel, "doc", None)
                if doc is not None:
                    w.doc = doc
                    if hasattr(w, "model") and w.model is not None:
                        w.model.doc = doc
                if hasattr(w, "set_design_mode"):
                    w.set_design_mode(bool(getattr(panel, "is_design_mode", True)))

                # 3. Phục hồi kích thước nếu có (để model_xy_from_pos tính đúng theo _rect)
                w_val = float(item_data.get("width", 100.0))
                h_val = float(item_data.get("height", 60.0))
                if hasattr(w, "set_size"):
                    w.set_size(w_val, h_val)
                elif hasattr(w, "setRect") and not getattr(w, "IS_PM_WIDGET", False):
                    from PyQt6.QtCore import QRectF
                    w.setRect(QRectF(-w_val / 2.0, -h_val / 2.0, w_val, h_val), update_pivot=True)

                # 4. Thiết lập vị trí mới
                new_x = item_data["x"] + dx
                new_y = item_data["y"] + dy
                w.setPos(new_x, new_y)

                # 5. Phục hồi và cập nhật thuộc tính vào WidgetModel theo đúng quy ước tọa độ
                if hasattr(w, "model") and w.model:
                    from util.constants import ATTR_FROM, ATTR_TO, ATTR_X, ATTR_Y
                    for k, v in item_data.get("model_attrs", {}).items():
                        w.model.set(k, v)
                    w.model.name = new_name
                    w.model.set("name", new_name)
                    if "__NAME__" in item_data.get("model_attrs", {}):
                        w.model.set("__NAME__", new_name)
                    if "p_from_scene" in item_data and "p_to_scene" in item_data:
                        p1 = item_data["p_from_scene"]
                        p2 = item_data["p_to_scene"]
                        w.model.set_point(ATTR_FROM, p1[0] + dx, p1[1] + dy)
                        w.model.set_point(ATTR_TO, p2[0] + dx, p2[1] + dy)
                        w.model.remove(ATTR_X)
                        w.model.remove(ATTR_Y)
                    else:
                        if hasattr(w, "model_xy_from_pos"):
                            mx, my = w.model_xy_from_pos(QPointF(new_x, new_y))
                        else:
                            mx, my = new_x, new_y
                        w.model.set(ATTR_X, mx)
                        w.model.set(ATTR_Y, my)
                    w.model.remove("Pos")

                # 6. Phục hồi góc xoay nếu có
                if "angle" in item_data and hasattr(w, "set_angle"):
                    w.set_angle(item_data["angle"])

                # 7. Đồng bộ ngược thuộc tính từ model vào widget để hiển thị đúng
                #    giá trị đã sao chép (text, màu, kích thước, điểm mút...). Nếu bỏ
                #    bước này, model đã copy đủ nhưng widget vẫn giữ giá trị mặc định.
                if hasattr(w, "update_from_model"):
                    w.update_from_model()

                created_widgets.append(w)

        if not created_widgets:
            return None

        # Remap coordsys khi nhân bản đồng thời cả hệ trục và widget gắn kèm
        remapped_widgets: List[Widget] = []
        if name_map:
            from util.constants import ATTR_COORDSYS
            for w in created_widgets:
                mdl = getattr(w, "model", None)
                if mdl is None:
                    continue
                for key in (ATTR_COORDSYS, "coordSys"):
                    raw_cs = mdl.get(key, None)
                    if isinstance(raw_cs, str):
                        mapped = name_map.get(raw_cs.strip().lower())
                        if mapped:
                            mdl.set(key, mapped)
                            if w not in remapped_widgets:
                                remapped_widgets.append(w)

        cmd = PasteWidgetCommand(panel, created_widgets)
        processor = getattr(panel, "command_processor", None)
        if processor:
            processor.execute(cmd)
        else:
            cmd.execute(None)

        for w in remapped_widgets:
            if hasattr(w, "update_from_model"):
                w.update_from_model()

        return cmd

    def duplicate_widgets(self, panel, widgets: Sequence[Widget],
                          offset: QPointF = QPointF(20.0, 20.0)) -> Optional[PasteWidgetCommand]:
        """
        Nhân bản trực tiếp các widget đang chọn (Ctrl+D) mà không làm mất nội dung Clipboard hiện tại.
        """
        if not widgets or not panel:
            return None

        # Tạm lưu trạng thái clipboard cũ
        saved_items = list(self._items)
        saved_count = self._paste_count

        try:
            self.copy_widgets(widgets)
            cmd = self.paste_widgets(panel, offset=offset)
            return cmd
        finally:
            # Khôi phục lại clipboard trước đó
            self._items = saved_items
            self._paste_count = saved_count
