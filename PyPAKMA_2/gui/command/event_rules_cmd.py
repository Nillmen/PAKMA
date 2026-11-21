"""
Lenh Undo/Redo chuyen biet cho tap luat su kien cap du an (__SETTINGS__.eventRules).
Khong dung ChangePropertyCommand vi no gan cung vao 1 widget do hoa + scene().
"""
from gui.command.command import Command
from util.constants.event_rule_constants import (
    ATTR_EVENT_RULES,
    CMD_CHANGE_EVENT_RULES,
    NOTIF_EVENT_RULES_CHANGED,
)
from util.i18n import tr


class ChangeEventRulesCommand(Command):
    """Ghi nhan thay doi JSON eventRules tren Document.settings va thong bao dong bo UI."""

    def __init__(self, doc, old_json: str, new_json: str, description: str = ""):
        desc = description or tr("cmd.change_event_rules", CMD_CHANGE_EVENT_RULES)
        super().__init__(description=desc)
        self.doc = doc
        self.old_json = str(old_json or "").strip()
        self.new_json = str(new_json or "").strip()

    def _apply(self, payload: str) -> bool:
        if self.doc is None or getattr(self.doc, "settings", None) is None:
            return False
        settings = self.doc.settings
        if hasattr(settings, "event_rules_json"):
            settings.event_rules_json = payload
        elif payload:
            settings.put(ATTR_EVENT_RULES, payload)
        else:
            settings.remove(ATTR_EVENT_RULES)
        if hasattr(self.doc, "mark_dirty"):
            self.doc.mark_dirty()
        if hasattr(self.doc, "post_notification"):
            self.doc.post_notification(NOTIF_EVENT_RULES_CHANGED, self.doc)
        return True

    def do_it(self) -> bool:
        return self._apply(self.new_json)

    def undo_it(self) -> bool:
        return self._apply(self.old_json)

