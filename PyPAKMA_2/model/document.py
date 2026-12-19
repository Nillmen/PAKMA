"""
Ánh xạ từ Document.java.
Đại diện cho toàn bộ tệp dự án PAKMA (.pap / .pm / .xml) chứa Model vật lý, Script PASCL, và Cấu hình Hoạt họa.
Hỗ trợ đầy đủ siêu dữ liệu (metadata), bảo toàn trạng thái 100% tương thích với Java JPAKMA.
Tích hợp SettingsModel, Hàng đợi Transaction tránh giật lag UI và các API Query Helper cho 8 loại PM Node.
"""
from typing import Any, Optional
from contextlib import contextmanager
from model.model import Model
from model.settings_model import SettingsModel
from model.widget_model import WidgetModel
from model.notification_center import NotificationCenter
from util.math_util import rewrite_object_reference


class Document:
    """
    Tài liệu làm việc chính của phiên làm việc (Ánh xạ từ Document.java).
    Bao gồm siêu dữ liệu dự án, cấu hình mô phỏng SettingsModel, mô hình vật lý Model,
    mã kịch bản Script, các đối tượng hoạt họa Animation, và danh sách các kết nối mũi tên.
    """
    def __init__(self, file_path: str = ""):
        self.file_path: str = file_path
        self.is_dirty: bool = False
        self.title: str = ""
        self.author: str = ""
        self.creator: str = "PyPAKMA 2"
        self.date: str = ""
        self.keywords: str = ""

        # Cấu hình dự án & mô phỏng (__SETTINGS__)
        self.settings: SettingsModel = SettingsModel(doc=self)

        # Mô hình vật lý & kết nối
        self.model: Model = Model()
        self.script_content: str = ""
        self.animation_elements: list[dict[str, Any]] = []
        self.connections_data: list[dict[str, Any]] = []
        self.raw_widgets: list[dict[str, Any]] = []
        self.metadata_items: dict[str, Any] = {}
        self.groups: dict[str, dict[str, Any]] = {}

        # Hàng đợi giao dịch (Transaction Queue từ Document.java)
        self._transaction_level: int = 0
        self._event_queue: list[tuple[str, Any]] = []

    # -----------------------------------------------------------------
    # Transaction Queue Mechanism (Ánh xạ từ Document.java lines 87-120)
    # -----------------------------------------------------------------

    def is_transaction(self) -> bool:
        """Kiểm tra xem hệ thống có đang trong khối giao dịch hàng loạt hay không."""
        return self._transaction_level > 0

    def isTransaction(self) -> bool:
        return self.is_transaction()

    def begin_transaction(self) -> int:
        """Bắt đầu một giao dịch (tăng cấp độ lồng transaction level)."""
        self._transaction_level += 1
        return self._transaction_level

    def beginTransaction(self) -> int:
        return self.begin_transaction()

    def end_transaction(self):
        """
        Kết thúc giao dịch. Khi cấp độ transaction về 0, toàn bộ sự kiện tích lũy
        sẽ được xả đồng loạt qua NotificationCenter để View cập nhật 1 lần duy nhất.
        """
        if self._transaction_level > 0:
            self._transaction_level -= 1
            if self._transaction_level == 0:
                self._flush_event_queue()

    def endTransaction(self):
        self.end_transaction()

    @contextmanager
    def transaction(self):
        """Python Context Manager cho giao dịch: with doc.transaction(): ..."""
        self.begin_transaction()
        try:
            yield self
        finally:
            self.end_transaction()

    def post_notification(self, event_name: str, data: Any = None):
        """
        Phát thông báo qua NotificationCenter.
        Nếu đang trong transaction, thông báo được gom vào hàng đợi chờ kết thúc giao dịch.
        """
        if self.is_transaction():
            # Tránh lặp lại sự kiện giống hệt nhau trong cùng 1 transaction
            event_pair = (event_name, data)
            if event_pair not in self._event_queue:
                self._event_queue.append(event_pair)
        else:
            NotificationCenter.default_center().post_notification(event_name, data)

    def _flush_event_queue(self):
        """Xả toàn bộ sự kiện tích lũy trong hàng đợi."""
        if not self._event_queue:
            return
        events_to_fire = list(self._event_queue)
        self._event_queue.clear()
        for event_name, data in events_to_fire:
            NotificationCenter.default_center().post_notification(event_name, data)

    # -----------------------------------------------------------------
    # Quản lý Trạng thái Tài liệu (Dirty / Clean)
    # -----------------------------------------------------------------

    def mark_dirty(self):
        """Đánh dấu tài liệu có thay đổi chưa lưu."""
        self.is_dirty = True
        self.post_notification("document_dirty", self)

    def mark_clean(self):
        """Đánh dấu tài liệu đã được lưu."""
        self.is_dirty = False
        self.post_notification("document_clean", self)

    def clear(self):
        """Xóa trắng nội dung tài liệu về trạng thái ban đầu."""
        self.file_path = ""
        self.is_dirty = False
        self.title = ""
        self.author = ""
        self.script_content = ""
        self.animation_elements.clear()
        self.connections_data.clear()
        self.raw_widgets.clear()
        self.metadata_items.clear()
        self.groups.clear()
        self.model.clear()
        self.settings = SettingsModel(doc=self)
        self.mark_clean()
        self.post_notification("document_cleared", self)

    # -----------------------------------------------------------------
    # Query Helper APIs cho PME Solvers & Topo Engine
    # -----------------------------------------------------------------

    def get(self, name: str) -> Optional[WidgetModel]:
        """Lấy một Model theo tên định danh (tương thích 1:1 với Document.get của Java)."""
        if name == SettingsModel.MODEL_SETTINGS:
            return self.settings
        return self.model.get_widget(name)

    def get_model(self, name: str) -> Optional[WidgetModel]:
        return self.get(name)

    def put(self, widget_model: WidgetModel) -> bool:
        """Thêm hoặc cập nhật một WidgetModel vào tài liệu (tương thích Document.put của Java)."""
        if widget_model is None or not widget_model.name:
            return False
        if widget_model.name == SettingsModel.MODEL_SETTINGS:
            if isinstance(widget_model, SettingsModel):
                self.settings = widget_model
            else:
                self.settings = SettingsModel(doc=self)
                self.settings.data.update(widget_model.data)
                self.settings.properties.update(widget_model.properties)
            self.settings.doc = self
            self.mark_dirty()
            return True
        else:
            widget_model.doc = self
            self.model.add_widget(widget_model)
            self.mark_dirty()
            return True

    def rename_widget(self, old_name: str, new_name: str):
        """Đổi tên Widget trên toàn bộ tài liệu (model, metadata, animation_elements).

        D-i: lan truyen token `<old_name>` / `old_name.<prop>` trong moi cong
        thuc tro den no (animation_elements + model.widgets do Model.rename_widget
        xu ly).
        """
        if old_name == new_name or not old_name or not new_name:
            return
        self.model.rename_widget(old_name, new_name)
        if old_name in self.metadata_items:
            self.metadata_items[new_name] = self.metadata_items.pop(old_name)
        for gid, ginfo in self.groups.items():
            members = ginfo.get("members")
            if isinstance(members, list) and old_name in members:
                ginfo["members"] = [new_name if m == old_name else m for m in members]
            grp_meta = self.metadata_items.get(gid)
            if isinstance(grp_meta, dict) and old_name in grp_meta:
                grp_meta[new_name] = grp_meta.pop(old_name)
        low_old = old_name.lower()
        for elem in self.animation_elements:
            if isinstance(elem, dict):
                if elem.get("name") == old_name:
                    elem["name"] = new_name
                # Quet cong thuc trong dict: moi gia tri chuoi chua ten cu.
                for k, v in list(elem.items()):
                    if not isinstance(v, str):
                        continue
                    if (k.endswith("_target") or k.lower() == "coordsys") and v.strip().lower() == low_old:
                        nv = new_name
                    elif low_old in v.lower():
                        nv = rewrite_object_reference(v, old_name, new_name)
                    else:
                        continue
                    if nv != v:
                        elem[k] = nv
        # Cap nhat tham chieu trong __SETTINGS__.eventRules (No-code Event System)
        raw_rules = self.settings.event_rules_json if hasattr(self.settings, "event_rules_json") else ""
        if raw_rules:
            from model.event_rules import (
                parse_event_rules,
                rewrite_ruleset_references,
                serialize_event_rules,
            )
            from util.constants.event_rule_constants import NOTIF_EVENT_RULES_CHANGED

            ruleset = parse_event_rules(raw_rules)
            updated, changed = rewrite_ruleset_references(ruleset, old_name, new_name)
            if changed:
                self.settings.event_rules_json = serialize_event_rules(updated)
                self.post_notification(NOTIF_EVENT_RULES_CHANGED, self)
        self.mark_dirty()

    def get_pm_widgets(self) -> list[WidgetModel]:
        """Lấy danh sách toàn bộ các PM Node mô hình."""
        return list(self.model.widgets.values())

    def get_constant_models(self) -> list[WidgetModel]:
        """Lấy danh sách các Node hằng số (PMConstantWidget / Konstantengröße)."""
        return [wm for wm in self.model.widgets.values() if "PMConstantWidget" in wm.widget_type or wm.widget_type == "Constant"]

    def get_function_models(self) -> list[WidgetModel]:
        """Lấy danh sách các Node hàm số (PMFunctionWidget / Funktionsgröße)."""
        return [wm for wm in self.model.widgets.values() if "PMFunctionWidget" in wm.widget_type or wm.widget_type == "Function"]

    def get_accumulator_models(self) -> list[WidgetModel]:
        """Lấy danh sách các Node tích lũy (PMCumulateWidget / Sammelgröße)."""
        return [wm for wm in self.model.widgets.values() if "PMCumulateWidget" in wm.widget_type or wm.widget_type == "Cumulate"]

    def get_cumulate_models(self) -> list[WidgetModel]:
        """Bí danh cho get_accumulator_models()."""
        return self.get_accumulator_models()

    def get_variation_models(self) -> list[WidgetModel]:
        """Lấy danh sách các Node biến thiên đạo hàm (PMVariationWidget / Veränderungsgröße)."""
        return [wm for wm in self.model.widgets.values() if "PMVariationWidget" in wm.widget_type or wm.widget_type == "Variation"]

    def get_measure_models(self) -> list[WidgetModel]:
        """Lấy danh sách các Node đo lường (PMMeasureWidget / Messwert)."""
        return [wm for wm in self.model.widgets.values() if "PMMeasureWidget" in wm.widget_type or wm.widget_type == "Measure"]

    def get_adopt_models(self) -> list[WidgetModel]:
        """Lấy danh sách các Node gán giá trị (PMAdoptWidget / Wertübernahme)."""
        return [wm for wm in self.model.widgets.values() if "PMAdoptWidget" in wm.widget_type or wm.widget_type == "Adopt"]

    def get_steer_models(self) -> list[WidgetModel]:
        """Lấy danh sách các Node điều khiển (PMSteerWidget / Steuerwert)."""
        return [wm for wm in self.model.widgets.values() if "PMSteerWidget" in wm.widget_type or wm.widget_type == "Steer"]

    def get_trigger_models(self) -> list[WidgetModel]:
        """Lấy danh sách các Node kích hoạt (PMTriggerWidget / Auslöser)."""
        return [wm for wm in self.model.widgets.values() if "PMTriggerWidget" in wm.widget_type or wm.widget_type == "Trigger"]

    def get_connections(self) -> list[tuple[str, str]]:
        """Lấy danh sách các kết nối dữ liệu (source, dest)."""
        return list(self.model.connections)

    def get_animation_widgets(self) -> list[dict[str, Any]]:
        """Lấy danh sách các đối tượng hoạt họa trên Canvas tab Animation."""
        return list(self.animation_elements)
