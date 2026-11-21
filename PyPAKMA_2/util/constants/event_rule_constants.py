"""
Hang so cho He thong Su kien Khong code (No-code Event Rules v1).
Luu tru tap trung tai __SETTINGS__.eventRules (JSON string).
"""

ATTR_EVENT_RULES = "eventRules"
EVENT_RULES_SCHEMA_VERSION = 1

# NotificationCenter topic khi eventRules thay doi (Undo/Redo/UI/Rename)
NOTIF_EVENT_RULES_CHANGED = "event_rules_changed"

# 8 loai Trigger chot (Phan C2)
TRIGGER_VALUE_CHANGED = "value_changed"
TRIGGER_VALUE_COND = "value_cond"
TRIGGER_OVERLAP = "overlap"
TRIGGER_VAR_COND = "var_cond"
TRIGGER_SIM_TIME = "sim_time"
TRIGGER_TIMER = "timer"
TRIGGER_ON_START = "on_start"
TRIGGER_ON_STOP = "on_stop"

VALID_TRIGGERS = (
    TRIGGER_VALUE_CHANGED,
    TRIGGER_VALUE_COND,
    TRIGGER_OVERLAP,
    TRIGGER_VAR_COND,
    TRIGGER_SIM_TIME,
    TRIGGER_TIMER,
    TRIGGER_ON_START,
    TRIGGER_ON_STOP,
)

# Edge mode cho dieu kien / va cham
EDGE_ENTER = "enter"
EDGE_EXIT = "exit"
EDGE_BOTH = "both"
VALID_EDGES = (EDGE_ENTER, EDGE_EXIT, EDGE_BOTH)

# Toan tu so sanh
OP_GT = ">"
OP_GE = ">="
OP_LT = "<"
OP_LE = "<="
OP_EQ = "=="
OP_NE = "!="
VALID_OPERATORS = (OP_GT, OP_GE, OP_LT, OP_LE, OP_EQ, OP_NE)

# Che do lap lai
REPEAT_ONCE = "once"
REPEAT_REPEAT = "repeat"
VALID_REPEATS = (REPEAT_ONCE, REPEAT_REPEAT)

# 11 loai Action (Phan C3 + UX toggle)
ACTION_SET_TEXT = "set_text"
ACTION_SET_VALUE = "set_value"
ACTION_SET_VISIBLE = "set_visible"
ACTION_TOGGLE_VISIBLE = "toggle_visible"
ACTION_MOVE_TO = "move_to"
ACTION_MOVE_BY = "move_by"
ACTION_SET_COLOR = "set_color"
ACTION_TOGGLE_COLOR = "toggle_color"
ACTION_ROTATE_TO = "rotate_to"
ACTION_ROTATE_BY = "rotate_by"
ACTION_SET_ATTR = "set_attr"

VALID_ACTIONS = (
    ACTION_SET_TEXT,
    ACTION_SET_VALUE,
    ACTION_SET_VISIBLE,
    ACTION_TOGGLE_VISIBLE,
    ACTION_MOVE_TO,
    ACTION_MOVE_BY,
    ACTION_SET_COLOR,
    ACTION_TOGGLE_COLOR,
    ACTION_ROTATE_TO,
    ACTION_ROTATE_BY,
    ACTION_SET_ATTR,
)

CMD_CHANGE_EVENT_RULES = "Change Event Rules"

