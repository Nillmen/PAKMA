"""
Ánh xạ 1:1 từ ModelParameters.java.
Trích xuất và quản lý toàn bộ các tham số mô hình hóa vật lý từ SettingsModel.
Sử dụng 100% hằng số chuẩn từ constants.py (Single Source of Truth).
"""
from typing import Optional
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_CORE_PROGRAM_OPTION, ATTR_IMPLICIT_VARIABLE, ATTR_TIME_STEP,
    ATTR_START_TIME, ATTR_END_TIME, ATTR_CORE_TIME_SPEED_UP,
    ATTR_BREAK_OPTION, ATTR_BREAK_CONDITION, ATTR_STEPS_OPTION, ATTR_STEPS,
    BREAK_OPTION_END_TIME, BREAK_OPTION_CONDITION, BREAK_OPTION_NEVER,
    ATTR_STAMP_STEP, ATTR_STAMP_CLEAR, ATTR_AUTO_SCRIPT, ATTR_AUTO_START,
    ATTR_RUN_LOOP, ATTR_MODEL_IN_ANIMATION, ATTR_NUMBER_FORMAT,
    ANIMATION_SUB, SETUP_SUB, TIDYUP_SUB,
    E_SUFFIX, EE_SUFFIX, RK_SUFFIX, DOUBLE_UNDERSCORE, OUTPUT_COUNTER
)


class ModelParameters:
    """
    Quản lý tham số mô hình hóa PME (Ánh xạ từ ModelParameters.java).
    """
    ANIMATION_SUB = ANIMATION_SUB
    SETUP_SUB = SETUP_SUB
    TIDYUP_SUB = TIDYUP_SUB
    E_SUFFIX = E_SUFFIX
    EE_SUFFIX = EE_SUFFIX
    RK_SUFFIX = RK_SUFFIX
    DOUBLE_UNDERSCORE = DOUBLE_UNDERSCORE
    OUTPUT_COUNTER = OUTPUT_COUNTER
    NEWLINE = "\n"

    def __init__(self, settings: Optional[WidgetModel] = None):
        self.core_program_option: int = 0
        self.integrator: str = "t"
        self.integrator_step: str = "0.1"
        self.integrator_start: str = "0.0"
        self.end_string: str = "20.0"
        self.integrator_speed_up: str = "1.0"
        self.steps_option: bool = False
        self.output_trigger: str = "0"
        self.break_condition_string: str = "true"
        self.break_option: int = BREAK_OPTION_END_TIME
        self.has_custom_break_condition: bool = False
        self.is_endless: bool = False
        self.number_format: Optional[str] = None
        self.dt: float = 0.1
        self.t0: float = 0.0
        self.t_end: float = 20.0
        self.speed_up: float = 1.0

        if settings is not None:
            self.load_from_settings(settings)

    def load_from_settings(self, settings: WidgetModel):
        """Trích xuất giá trị từ WidgetModel settings."""
        self.core_program_option = settings.get_int(ATTR_CORE_PROGRAM_OPTION, 0)
        self.integrator = settings.get_string(ATTR_IMPLICIT_VARIABLE, "t")
        self.integrator_step = settings.get_string(ATTR_TIME_STEP, "0.1")
        self.integrator_start = settings.get_string(ATTR_START_TIME, "0.0")
        self.integrator_speed_up = settings.get_string(ATTR_CORE_TIME_SPEED_UP, "1.0")
        # Number format toan cuc (ModelParameters.java:42 doc key "format")
        self.number_format = settings.get_string(ATTR_NUMBER_FORMAT, "") or None

        try:
            self.dt = float(self.integrator_step)
        except ValueError:
            self.dt = 0.1

        try:
            self.t0 = float(self.integrator_start)
        except ValueError:
            self.t0 = 0.0

        try:
            self.speed_up = float(self.integrator_speed_up)
        except ValueError:
            self.speed_up = 1.0

        # Tùy chọn bước hiển thị
        if settings.get_int(ATTR_STEPS_OPTION, 0) == 1:
            self.steps_option = True
            self.output_trigger = settings.get_string(ATTR_STEPS, "1")
        else:
            self.steps_option = False

        # Điều kiện ngắt mô phỏng (0: t > end time, 1: Condition, 2: Never / dừng thủ công)
        break_opt = settings.get_int(ATTR_BREAK_OPTION, BREAK_OPTION_END_TIME)
        if break_opt not in (BREAK_OPTION_END_TIME, BREAK_OPTION_CONDITION, BREAK_OPTION_NEVER):
            break_opt = BREAK_OPTION_END_TIME
        self.break_option = break_opt
        self.end_string = settings.get_string(ATTR_END_TIME, "20.0")
        if break_opt == BREAK_OPTION_END_TIME:
            self.has_custom_break_condition = False
            self.is_endless = False
            try:
                self.t_end = float(self.end_string)
            except ValueError:
                self.t_end = 20.0
            self.break_condition_string = f"{self.integrator} > {self.integrator}Ende"
        elif break_opt == BREAK_OPTION_NEVER:
            self.has_custom_break_condition = False
            self.is_endless = True
            self.t_end = float("inf")
            self.break_condition_string = "0"
        else:
            self.has_custom_break_condition = True
            self.is_endless = False
            self.break_condition_string = settings.get_string(ATTR_BREAK_CONDITION, "false")
            try:
                self.t_end = float(self.end_string)
            except ValueError:
                self.t_end = 1000.0
