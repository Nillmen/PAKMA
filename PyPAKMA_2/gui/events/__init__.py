"""
Package `gui.events`: Giao dien Quan ly Su kien Khong code (Event Board non-modal,
Rule Editor, Behavior Presets va Event Log).
"""
from gui.events.behavior_presets import BEHAVIOR_PRESETS, create_preset_rule
from gui.events.event_board_frame import EventBoardFrame
from gui.events.event_log_widget import EventLogWidget
from gui.events.rule_editor_widget import RuleEditorWidget

__all__ = [
    "BEHAVIOR_PRESETS",
    "EventBoardFrame",
    "EventLogWidget",
    "RuleEditorWidget",
    "create_preset_rule",
]

