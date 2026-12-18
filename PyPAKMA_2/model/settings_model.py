"""
Ánh xạ từ SettingsModel.java.
Model đặc biệt lưu trữ toàn bộ các tùy chọn thiết lập dự án (__SETTINGS__):
- Thuật toán giải số học (Euler vs Runge-Kutta 4)
- Tham số bước nhảy thời gian (dt), thời gian bắt đầu, kết thúc, gia tốc thời gian
- Biến thời gian ngầm định ('t') và điều kiện dừng
- Các kịch bản mở rộng (setupScript, updateScript, tidyupScript, subsScript)
- Cờ hiển thị các đối tượng mô hình trong tab Hoạt họa (modelInAnimation)
"""
from typing import Any, Optional
from model.widget_model import WidgetModel
from util.constants import (
    MODEL_SETTINGS, ATTR_CORE_PROGRAM_OPTION, ATTR_TIME_STEP,
    ATTR_START_TIME, ATTR_END_TIME, ATTR_CORE_TIME_SPEED_UP,
    ATTR_PSEUDO_OPTION, ATTR_STEPS_OPTION, ATTR_STEPS,
    ATTR_BREAK_OPTION, ATTR_BREAK_CONDITION, ATTR_IMPLICIT_VARIABLE,
    ATTR_STAMP_STEP, ATTR_STAMP_CLEAR, ATTR_AUTO_SCRIPT, ATTR_AUTO_START,
    ATTR_SCRIPT_MODE, SCRIPT_MODE_AUTO, VALID_SCRIPT_MODES,
    ATTR_EVENT_RULES, ATTR_MODEL_DATA_TABLE,
    ATTR_SETUP_SCRIPT, ATTR_UPDATE_SCRIPT, ATTR_TIDYUP_SCRIPT, ATTR_SUBS_SCRIPT,
    ATTR_CANVAS_SIZE, ATTR_FRAME_SIZE, ATTR_RESTORE_FRAME_SIZE,
    ATTR_RUN_LOOP, ATTR_MODEL_IN_ANIMATION,
    DEFAULT_SIM_PROGRAM_OPTION, DEFAULT_SIM_START_TIME, DEFAULT_SIM_TIME_STEP,
    DEFAULT_SIM_END_TIME, DEFAULT_SIM_SPEED_UP, DEFAULT_SIM_IMPLICIT_VAR,
    DEFAULT_SIM_STAMP_STEP
)


class SettingsModel(WidgetModel):
    """
    Model cấu hình dự án (Ánh xạ 1:1 từ SettingsModel.java).
    Lưu trữ cấu hình mô phỏng dưới tên quy ước '__SETTINGS__'.
    Các hằng số được định nghĩa tập trung tại util/constants.py và ánh xạ vào lớp.
    """
    MODEL_SETTINGS = MODEL_SETTINGS

    # Hằng số định danh thuộc tính (Constants từ SettingsModel.java)
    ATTR_CORE_PROGRAM_OPTION = ATTR_CORE_PROGRAM_OPTION
    ATTR_TIME_STEP = ATTR_TIME_STEP
    ATTR_START_TIME = ATTR_START_TIME
    ATTR_END_TIME = ATTR_END_TIME
    ATTR_CORE_TIME_SPEED_UP = ATTR_CORE_TIME_SPEED_UP
    ATTR_PSEUDO_OPTION = ATTR_PSEUDO_OPTION
    ATTR_STEPS_OPTION = ATTR_STEPS_OPTION
    ATTR_STEPS = ATTR_STEPS
    ATTR_BREAK_OPTION = ATTR_BREAK_OPTION
    ATTR_BREAK_CONDITION = ATTR_BREAK_CONDITION
    ATTR_IMPLICIT_VARIABLE = ATTR_IMPLICIT_VARIABLE

    ATTR_STAMP_STEP = ATTR_STAMP_STEP
    ATTR_STAMP_CLEAR = ATTR_STAMP_CLEAR
    ATTR_AUTO_SCRIPT = ATTR_AUTO_SCRIPT
    ATTR_AUTO_START = ATTR_AUTO_START
    ATTR_SCRIPT_MODE = ATTR_SCRIPT_MODE
    ATTR_EVENT_RULES = ATTR_EVENT_RULES

    ATTR_SETUP_SCRIPT = ATTR_SETUP_SCRIPT
    ATTR_UPDATE_SCRIPT = ATTR_UPDATE_SCRIPT
    ATTR_TIDYUP_SCRIPT = ATTR_TIDYUP_SCRIPT
    ATTR_SUBS_SCRIPT = ATTR_SUBS_SCRIPT

    ATTR_CANVAS_SIZE = ATTR_CANVAS_SIZE
    ATTR_FRAME_SIZE = ATTR_FRAME_SIZE
    ATTR_RESTORE_FRAME_SIZE = ATTR_RESTORE_FRAME_SIZE

    ATTR_RUN_LOOP = ATTR_RUN_LOOP
    ATTR_MODEL_IN_ANIMATION = ATTR_MODEL_IN_ANIMATION

    def __init__(self, doc: Optional[Any] = None):
        super().__init__(name=self.MODEL_SETTINGS, widget_type="de.uniwuerzburg.physik.pakma.model.SettingsModel")
        self.doc = doc

        # Khởi tạo các giá trị mặc định chuẩn từ SettingsModel.java
        self.put(self.ATTR_CORE_PROGRAM_OPTION, 0)
        self.put(self.ATTR_PSEUDO_OPTION, 0)
        self.put(self.ATTR_START_TIME, "0.0")
        self.put(self.ATTR_TIME_STEP, "0.1")
        self.put(self.ATTR_END_TIME, "20.0")
        self.put(self.ATTR_CORE_TIME_SPEED_UP, "1.0")
        self.put(self.ATTR_STEPS, "10")
        self.put(self.ATTR_STEPS_OPTION, 0)
        self.put(self.ATTR_BREAK_OPTION, 0)
        self.put(self.ATTR_BREAK_CONDITION, "")
        self.put(self.ATTR_IMPLICIT_VARIABLE, "t")
        self.put(self.ATTR_STAMP_STEP, 10)
        self.put(self.ATTR_STAMP_CLEAR, 0)
        self.put(self.ATTR_AUTO_SCRIPT, 1)
        self.put(self.ATTR_AUTO_START, 0)
        self.put(self.ATTR_SETUP_SCRIPT, "")
        self.put(self.ATTR_UPDATE_SCRIPT, "")
        self.put(self.ATTR_TIDYUP_SCRIPT, "")
        self.put(self.ATTR_SUBS_SCRIPT, "")
        self.put(self.ATTR_RUN_LOOP, 0)
        self.put(self.ATTR_MODEL_IN_ANIMATION, 0)

    # -----------------------------------------------------------------
    # Pythonic Getters & Setters tiện dụng cho các module khác
    # -----------------------------------------------------------------

    @property
    def is_rk4(self) -> bool:
        """Kiểm tra xem thuật toán giải là Runge-Kutta 4 (True) hay Euler (False)."""
        val = self.get(self.ATTR_CORE_PROGRAM_OPTION, 0)
        try:
            return int(val) == 1
        except (ValueError, TypeError):
            return False

    @is_rk4.setter
    def is_rk4(self, val: bool):
        self.put(self.ATTR_CORE_PROGRAM_OPTION, 1 if val else 0)

    @property
    def solver_type(self) -> str:
        """Tên thuật toán giải vi phân ('Euler' hoặc 'Runge-Kutta 4')."""
        return "Runge-Kutta 4" if self.is_rk4 else "Euler"

    @solver_type.setter
    def solver_type(self, name: str):
        if "rk" in name.lower() or "runge" in name.lower():
            self.is_rk4 = True
        else:
            self.is_rk4 = False

    @property
    def start_time(self) -> float:
        val = self.get(self.ATTR_START_TIME, "0.0")
        try:
            return float(val)
        except (ValueError, TypeError):
            return 0.0

    @start_time.setter
    def start_time(self, val: float):
        self.put(self.ATTR_START_TIME, str(val))

    @property
    def end_time(self) -> float:
        val = self.get(self.ATTR_END_TIME, "20.0")
        try:
            return float(val)
        except (ValueError, TypeError):
            return 20.0

    @end_time.setter
    def end_time(self, val: float):
        self.put(self.ATTR_END_TIME, str(val))

    @property
    def time_step(self) -> float:
        val = self.get(self.ATTR_TIME_STEP, "0.1")
        try:
            return float(val)
        except (ValueError, TypeError):
            return 0.1

    @time_step.setter
    def time_step(self, val: float):
        self.put(self.ATTR_TIME_STEP, str(val))

    @property
    def time_speedup(self) -> float:
        val = self.get(self.ATTR_CORE_TIME_SPEED_UP, "1.0")
        try:
            return float(val)
        except (ValueError, TypeError):
            return 1.0

    @time_speedup.setter
    def time_speedup(self, val: float):
        self.put(self.ATTR_CORE_TIME_SPEED_UP, str(val))

    @property
    def implicit_variable(self) -> str:
        return str(self.get(self.ATTR_IMPLICIT_VARIABLE, "t"))

    @implicit_variable.setter
    def implicit_variable(self, val: str):
        self.put(self.ATTR_IMPLICIT_VARIABLE, str(val))

    @property
    def break_condition(self) -> str:
        return str(self.get(self.ATTR_BREAK_CONDITION, ""))

    @break_condition.setter
    def break_condition(self, val: str):
        self.put(self.ATTR_BREAK_CONDITION, str(val))

    @property
    def model_in_animation(self) -> bool:
        """Cờ hiển thị các node mô hình trong tab Hoạt họa."""
        val = self.get(self.ATTR_MODEL_IN_ANIMATION, 0)
        try:
            return int(val) != 0
        except (ValueError, TypeError):
            return bool(val)

    @model_in_animation.setter
    def model_in_animation(self, val: bool):
        self.put(self.ATTR_MODEL_IN_ANIMATION, 1 if val else 0)

    # 4 Kịch bản Extensions
    @property
    def setup_script(self) -> str:
        return str(self.get(self.ATTR_SETUP_SCRIPT, ""))

    @setup_script.setter
    def setup_script(self, val: str):
        self.put(self.ATTR_SETUP_SCRIPT, str(val))

    @property
    def update_script(self) -> str:
        return str(self.get(self.ATTR_UPDATE_SCRIPT, ""))

    @update_script.setter
    def update_script(self, val: str):
        self.put(self.ATTR_UPDATE_SCRIPT, str(val))

    @property
    def tidyup_script(self) -> str:
        return str(self.get(self.ATTR_TIDYUP_SCRIPT, ""))

    @tidyup_script.setter
    def tidyup_script(self, val: str):
        self.put(self.ATTR_TIDYUP_SCRIPT, str(val))

    @property
    def subs_script(self) -> str:
        return str(self.get(self.ATTR_SUBS_SCRIPT, ""))

    @subs_script.setter
    def subs_script(self, val: str):
        self.put(self.ATTR_SUBS_SCRIPT, str(val))

    @property
    def script_mode(self) -> str:
        """Che do chay mo phong: 'auto' | 'ode' | 'script' (mac dinh 'auto')."""
        raw = str(self.get(self.ATTR_SCRIPT_MODE, SCRIPT_MODE_AUTO) or "").strip().lower()
        return raw if raw in VALID_SCRIPT_MODES else SCRIPT_MODE_AUTO

    @script_mode.setter
    def script_mode(self, val: str):
        mode = str(val or "").strip().lower()
        if mode not in VALID_SCRIPT_MODES or mode == SCRIPT_MODE_AUTO:
            # Giu tep .pap mac dinh sach, khong chen them key thua khi o che do tu dong.
            self.remove(self.ATTR_SCRIPT_MODE)
        else:
            self.put(self.ATTR_SCRIPT_MODE, mode)

    @property
    def event_rules_json(self) -> str:
        """Chuoi JSON cac luat su kien khong code (__SETTINGS__.eventRules)."""
        return str(self.get(self.ATTR_EVENT_RULES, "") or "").strip()

    @event_rules_json.setter
    def event_rules_json(self, val: str):
        text = str(val or "").strip()
        if not text:
            self.remove(self.ATTR_EVENT_RULES)
        else:
            self.put(self.ATTR_EVENT_RULES, text)

    @property
    def model_data_table_json(self) -> str:
        """Chuỗi JSON bảng dữ liệu import cho tab Model (__SETTINGS__.modelDataTable)."""
        return str(self.get(ATTR_MODEL_DATA_TABLE, "") or "").strip()

    @model_data_table_json.setter
    def model_data_table_json(self, val: str):
        text = str(val or "").strip()
        if not text:
            self.remove(ATTR_MODEL_DATA_TABLE)
        else:
            self.put(ATTR_MODEL_DATA_TABLE, text)
