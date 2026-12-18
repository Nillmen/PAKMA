"""
Cấu hình động cơ mô phỏng PME (Simulation Engine), tham số mô hình toán và giải thuật vi phân (Euler, Runge-Kutta).
"""

MODEL_SETTINGS = "__SETTINGS__"

# Tên các thuộc tính cấu hình trong XML/SettingsModel
ATTR_CORE_PROGRAM_OPTION = "coreProgramOption"  # 0: Euler, 1: Runge-Kutta 4
ATTR_TIME_STEP = "coreTimeStep"
ATTR_START_TIME = "coreStartTime"
ATTR_END_TIME = "coreEndTime"
ATTR_CORE_TIME_SPEED_UP = "coreTimeSpeedUp"
ATTR_PSEUDO_OPTION = "corePseudoOption"
ATTR_STEPS_OPTION = "coreStepsOption"
ATTR_STEPS = "coreSteps"
ATTR_BREAK_OPTION = "coreBreakOption"
ATTR_BREAK_CONDITION = "coreBreakCondition"
ATTR_IMPLICIT_VARIABLE = "implicitVariable"

ATTR_STAMP_STEP = "stampStep"
ATTR_STAMP_CLEAR = "stampClear"
ATTR_AUTO_SCRIPT = "autoScript"
ATTR_AUTO_START = "autoRun"
ATTR_SCRIPT_MODE = "scriptMode"

SCRIPT_MODE_AUTO = "auto"
SCRIPT_MODE_ODE = "ode"
SCRIPT_MODE_SCRIPT = "script"
VALID_SCRIPT_MODES = (SCRIPT_MODE_AUTO, SCRIPT_MODE_ODE, SCRIPT_MODE_SCRIPT)

ATTR_SETUP_SCRIPT = "setupScript"
ATTR_UPDATE_SCRIPT = "updateScript"
ATTR_TIDYUP_SCRIPT = "tidyupScript"
ATTR_SUBS_SCRIPT = "subsScript"

ATTR_CANVAS_SIZE = "canvasSize"
ATTR_FRAME_SIZE = "frameSize"
ATTR_RESTORE_FRAME_SIZE = "restoreFrameSize"
ATTR_RUN_LOOP = "loopMode"
ATTR_MODEL_IN_ANIMATION = "modelInAnimation"
ATTR_MODEL_DATA_TABLE = "modelDataTable"

# Giá trị mặc định chuẩn Java JPAKMA
DEFAULT_SIM_PROGRAM_OPTION = 0       # 0: Euler, 1: Runge-Kutta 4
DEFAULT_SIM_START_TIME = "0.0"
DEFAULT_SIM_TIME_STEP = "0.1"
DEFAULT_SIM_END_TIME = "20.0"
DEFAULT_SIM_SPEED_UP = "1.0"
DEFAULT_SIM_IMPLICIT_VAR = "t"
DEFAULT_SIM_STAMP_STEP = 10

# Action Labels
ACTION_SIM_RUN = "Run"
ACTION_SIM_STOP = "Stop"
ACTION_SIM_PAUSE = "Pause"
ACTION_SIM_STEP = "Step"
ACTION_SIM_RESET = "Reset"
ACTION_SIM_REPLAY = "Replay"

# Tooltips
TOOLTIP_SIM_RUN = "Run simulation (F9)"
TOOLTIP_SIM_STOP = "Stop simulation (F9)"
TOOLTIP_SIM_PAUSE = "Pause simulation (Space)"
TOOLTIP_SIM_RESUME = "Resume simulation (Space)"
TOOLTIP_SIM_RUN_AGAIN = "Run again from start (Space)"
TOOLTIP_SIM_STEP = "Single step (F11)"
TOOLTIP_SIM_REPLAY = "Replay trace (F10)"
TOOLTIP_SIM_RESET = "Reset simulation to t0"

# Global Shortcuts
SHORTCUT_SIM_RUN = "F9"
SHORTCUT_SIM_REPLAY = "F10"
SHORTCUT_SIM_STEP = "F11"
SHORTCUT_SIM_PAUSE = "Space"

# Simulation States
SIM_STATE_STOPPED = "STOPPED"
SIM_STATE_RUNNING = "RUNNING"
SIM_STATE_PAUSED = "PAUSED"
SIM_STATE_FINISHED = "FINISHED"
SIM_STATE_REPLAYING = "REPLAYING"

# Break condition options (coreBreakOption)
BREAK_OPTION_END_TIME = 0
BREAK_OPTION_CONDITION = 1
BREAK_OPTION_NEVER = 2

# Solver Core Program Options
SOLVER_OPT_EULER_LN = 0
SOLVER_OPT_EULER_ENHANCED_LN = 1
SOLVER_OPT_RK4_LN = 2
SOLVER_OPT_EULER_QN = 3
SOLVER_OPT_EULER_ENHANCED_QN = 4
SOLVER_OPT_RK4_QN = 5
SOLVER_OPT_EULER_PSEUDO_LN = 6
SOLVER_OPT_EULER_PSEUDO_QN = 7

# Subroutine names & Suffixes
ANIMATION_SUB = "updateAnimation"
SETUP_SUB = "setupAnimation"
TIDYUP_SUB = "tidyupAnimation"
E_SUFFIX = "Old"
EE_SUFFIX = "Old"
RK_SUFFIX = "RK"
DOUBLE_UNDERSCORE = "__"
OUTPUT_COUNTER = "Index__"

# Project Options Dialog strings
PROJECT_OPTIONS_TITLE = "Project options"
PROJECT_OPTIONS_MIN_WIDTH = 480
PROJECT_OPTIONS_TAB_GENERAL = "General"
PROJECT_OPTIONS_TAB_CALC = "Calculation"

GRP_LOADING = "Loading"
LBL_RUN_IMMEDIATELY = "Start script on load"
LBL_REMEMBER_SIZE = "Restore window size"

GRP_SCRIPT = "Script"
LBL_AUTO_SCRIPT = "Model-based script generation"
LBL_LOOPED_EXECUTION = "Looped execution:"
LOOP_MODE_SINGLE = "single run"
LOOP_MODE_ENDLESS = "endless"
LBL_EXECUTION_MODE = "Execution mode:"
SCRIPT_MODE_LBL_AUTO = "Automatic"
SCRIPT_MODE_LBL_ODE = "ODE model"
SCRIPT_MODE_LBL_SCRIPT = "PASCL script"

GRP_STAMPING = "Stamping"
LBL_EVERY = "every"
LBL_STEPS = "steps"
LBL_STAMP_CLEAR = "Clear on start"

GRP_MODELING = "Modeling"
LBL_MODEL_IN_ANIMATION = "Model in animation panel"
TIP_MODEL_IN_ANIMATION = "Show PM Model nodes palette in Tab Animation"

GRP_SOLVER_METHOD = "Integration method"
SOLVER_EULER = "Euler"
SOLVER_EULER_ENHANCED = "Euler, enhanced"
SOLVER_RUNGE_KUTTA = "Runge-Kutta"

GRP_TIME_SETTINGS = "Time settings"
LBL_START_TIME = "Start value t0:"
LBL_TIME_STEP = "Increment dt:"
LBL_END_TIME = "End time:"
LBL_TIME_SPEED_UP = "Time speed-up:"

GRP_BREAK_CONDITION = "Break condition"
LBL_BREAK_END = "t > end time"
LBL_BREAK_COND = "Condition"
LBL_BREAK_NEVER = "Never (stop manually)"

GRP_IMPLICIT_VAR = "Implicit variable"
LBL_TIME_VAR = "Time variable:"
