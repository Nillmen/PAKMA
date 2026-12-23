"""
Lớp cơ sở trừu tượng cho các bộ giải phương trình vi phân số học trực tiếp (Direct Numerical Solvers).
Quản lý từ điển trạng thái các biến {var_name: value}, thời gian t, bước nhảy dt,
và môi trường toán học số học an toàn.
"""
import math
from typing import Optional, Any
from model.document import Document
from model.widget_model import WidgetModel
from pme.model_parameters import ModelParameters
from pme.model_topology import ModelTopology
from util.math_util import eval_math_term
from util.constants import (
    ATTR_FORMULA, ATTR_START, ATTR_CONDITION, ATTR_TRIGGER_CONDITION,
    ATTR_MEASURE_CHANNEL, ATTR_MEASURE_TYPE, ATTR_GUI_ELEMENT,
    BREAK_OPTION_END_TIME,
)
from measle.measle_manager import NoopMeasleProvider


class BaseSolver:
    """
    Bộ giải số học cơ sở cho hệ phương trình vi phân mô hình vật lý.
    """
    def __init__(self, doc: Document, topology: Optional[ModelTopology] = None,
                 provider=None, gui_control_reader=None):
        self.doc: Document = doc
        self.settings: WidgetModel = doc.settings
        self.params: ModelParameters = ModelParameters(self.settings)
        self.topology: ModelTopology = topology or ModelTopology(doc)

        # Nhà cung cấp giá trị kênh đo (measure). Mặc định Noop -> trả 0.0,
        # nên mọi tài liệu không có PM Measure chạy y hệt như trước.
        self.provider = provider or NoopMeasleProvider()
        # Ham doc snapshot thread-safe cho PMMeasure measureType == 6 (GUI controls, BUG-08).
        self.gui_control_reader = gui_control_reader

        self.time: float = self.params.t0
        self.dt: float = self.params.dt
        self.step_count: int = 0
        self.state: dict[str, float] = {}

        self.reset()

    def reset(self):
        """Khởi tạo lại trạng thái ban đầu tại t = t0."""
        self.params = ModelParameters(self.settings)
        self.time = self.params.t0
        self.dt = self.params.dt
        self.step_count = 0
        self.state.clear()

        # 1. Biến thời gian t và vi phân dt
        var_t = self.params.integrator
        self.state[var_t] = self.time
        self.state["dt"] = self.dt
        self.state[f"d{var_t}"] = self.dt

        # 2. Hằng số (Constants)
        for wm in self.topology.list_of_constants.models:
            raw_val = wm.get(ATTR_FORMULA, "") or wm.get("value", 0.0)
            try:
                val = float(eval_math_term(str(raw_val), self.state))
            except Exception:
                val = float(wm.get("value", 0.0) or 0.0)
            self.state[wm.display_name] = val
            self.state[wm.name] = val

        # 3. Giá trị ban đầu của biến tích lũy (Cumulates initial values)
        for wm in self.topology.list_of_cumulates.models:
            raw_val = wm.get(ATTR_START, "") or wm.get("value", 0.0)
            try:
                val = float(eval_math_term(str(raw_val), self.state))
            except Exception:
                val = float(wm.get("value", 0.0) or 0.0)
            self.state[wm.display_name] = val
            self.state[wm.name] = val

        # 4. Giá trị đo lường (Measures) từ thiết bị / provider
        self.eval_measures(self.state)

        # 5. Đánh giá Functions và Variations ban đầu
        self.eval_functions_and_variations(self.state)

    def eval_measures(self, state_dict: dict[str, float], advance: bool = True):
        """Doc gia tri cac kenh do (PM Measure, measureType=9) tu provider.

        Widget Measure loai cam bien phan cung (measureType==9) mang mot ten
        kenh (ATTR_MEASURE_CHANNEL). Gia tri kenh duoc provider cap (vd
        MeasleManager/SyntheticDevice) roi ghi vao state_dict duoi ca ten hien
        thi lan ten dinh danh, de Function/Variable tham chieu duoc.
        provider mac dinh la Noop -> tra 0.0 (khong anh huong mo hinh khong
        co do luong).

        advance=True: tien thiet bi mot mau (goi provider.poll()) de lay gia
        tri moi cho buoc giai hien tai. Chi goi advance=True MOT lan moi buoc
        (dau step) de giu dong ho mau dung nhip vi phan; cac sub-step dung
        advance=False doc lai mau da tien.
        """
        measures = getattr(self.topology, "list_of_measures", None)
        if measures is None or not getattr(measures, "models", None):
            return
        if advance:
            poll = getattr(self.provider, "poll", None)
            if callable(poll):
                try:
                    poll()
                except Exception:
                    pass
        for wm in measures.models:
            mtype = wm.get_int(ATTR_MEASURE_TYPE, 9)
            if mtype == 6:
                # 6 = phan tu GUI (Scrollbar/Button/Edit/Choice/Option/Touchpad - BUG-08).
                # Doc qua snapshot thread-safe (KHONG cham QGraphicsItem tu worker thread).
                gui_name = str(wm.get(ATTR_GUI_ELEMENT, "") or "").strip()
                val = 0.0
                if gui_name:
                    if callable(self.gui_control_reader):
                        try:
                            val = float(self.gui_control_reader(gui_name, 0.0))
                        except Exception:
                            val = 0.0
                    elif gui_name in state_dict:
                        try:
                            val = float(state_dict[gui_name])
                        except (TypeError, ValueError):
                            val = 0.0
                state_dict[wm.display_name] = val
                state_dict[wm.name] = val
                continue

            if mtype != 9:
                continue
            channel = str(wm.get(ATTR_MEASURE_CHANNEL, "") or "")
            if not channel:
                continue
            try:
                val = float(self.provider.get_channel_value(channel))
            except Exception:
                val = 0.0
            state_dict[wm.display_name] = val
            state_dict[wm.name] = val

    def eval_functions_and_variations(self, state_dict: dict[str, float]):
        """
        Đánh giá giá trị các Function (theo thứ tự Topo) và Variation tại trạng thái hiện thời.
        """
        # Đánh giá Functions theo thứ tự Topo đã sắp xếp
        for wm in self.topology.list_of_functions.models:
            expr = wm.get(ATTR_FORMULA, "") or wm.expression or "0.0"
            val = eval_math_term(str(expr), state_dict)
            if val is not None:
                state_dict[wm.display_name] = float(val)
                state_dict[wm.name] = float(val)

        # Đánh giá Variations
        for wm in self.topology.list_of_variations.models:
            expr = wm.get(ATTR_FORMULA, "") or wm.expression or "0.0"
            val = eval_math_term(str(expr), state_dict)
            if val is not None:
                state_dict[wm.display_name] = float(val)
                state_dict[wm.name] = float(val)

    def eval_cumulate_derivatives(self, state_dict: dict[str, float]) -> dict[str, float]:
        """
        Tính toán đạo hàm của từng biến tích lũy d(Cumulate) tại trạng thái hiện thời.
        """
        derivatives = {}
        for wm in self.topology.list_of_cumulates.models:
            expr = wm.get(ATTR_FORMULA, "") or wm.expression or "0.0"
            val = eval_math_term(str(expr), state_dict)
            val_float = float(val) if val is not None else 0.0
            derivatives[wm.display_name] = val_float
            derivatives[wm.name] = val_float
            state_dict[f"d{wm.display_name}"] = val_float
            state_dict[f"d{wm.name}"] = val_float
        return derivatives

    def eval_triggers_and_adopts(self, state_dict: dict[str, float]):
        """Đánh giá các điều kiện Trigger và phép gán Adopt."""
        # 1. Triggers
        for wm in self.topology.list_of_triggers.models:
            cond = wm.get(ATTR_CONDITION, "false")
            res = eval_math_term(str(cond), state_dict)
            state_dict[wm.name] = 1.0 if res else 0.0

        # 2. Adopts
        for idx, wm in enumerate(self.topology.list_of_adopts.models):
            wm_from = self.topology.list_of_adopts.v_from_wm[idx] if idx < len(self.topology.list_of_adopts.v_from_wm) else None
            wm_to = self.topology.list_of_adopts.v_to_wm[idx] if idx < len(self.topology.list_of_adopts.v_to_wm) else None
            if wm_from and wm_to:
                trig_cond = str(wm.get(ATTR_TRIGGER_CONDITION, "true"))
                if eval_math_term(trig_cond, state_dict):
                    state_dict[wm_to.name] = state_dict.get(wm_from.name, 0.0)

    def is_finished(self) -> bool:
        """Kiểm tra xem quá trình mô phỏng đã đạt điều kiện dừng chưa."""
        break_opt = getattr(self.params, "break_option", BREAK_OPTION_END_TIME)
        if break_opt == BREAK_OPTION_END_TIME:
            if math.isfinite(self.params.t_end) and self.time >= self.params.t_end - 1e-12:
                return True
        if (
            getattr(self.params, "has_custom_break_condition", True)
            and self.params.break_condition_string
            and self.params.break_condition_string != "false"
        ):
            try:
                res = eval_math_term(self.params.break_condition_string, self.state)
                if res:
                    return True
            except Exception:
                pass
        return False

    def get_state(self) -> dict[str, float]:
        """Trả về bản sao trạng thái các biến số hiện tại."""
        st = dict(self.state)
        st["t"] = self.time
        return st

    def step(self) -> tuple[float, dict[str, float]]:
        """
        Thực hiện một bước giải số vi phân. Lớp con phải hiện thực hóa phương thức này.
        Trả về (thời gian_mới, từ_điển_biến_số).
        """
        raise NotImplementedError
