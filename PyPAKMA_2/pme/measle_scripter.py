"""
Ánh xạ 1:1 từ MeasleScripter.java.
Bơm chuỗi lệnh đo lường (setupMeasurement / openMeasurementChannels /
startMeasurement / getMeasurement / stopMeasurement / tidyupMeasurement) vào
kịch bản PASCL do bộ sinh mã tự động tạo, để giá trị từ thiết bị đo thật
(qua MeasleManager + driver LabPro/Mouse/Synthetic) chảy vào biến mô hình
bằng đường KỊCH BẢN, bổ sung cho đường_SOLVER (BaseSolver.eval_measures).

Kiến trúc: bản Java quét Document qua WidgetFactory.getPrototype + instanceof
PMMeasureWidget (lớp gui). PyPAKMA giữ nguyên tắc pme/model không import gui:
nguồn dữ liệu tương đương là ModelTopology.list_of_measures — danh sách đã
được phân loại theo widget_type ngay trong tầng model/pme.
"""
from typing import List, Optional

from pme.model_parameters import ModelParameters
from pme.model_topology import ModelTopology
from pme.script_writer import ScriptWriter
from util.constants import ATTR_MEASURE_CHANNEL, ATTR_MEASURE_TYPE

# measureType == 9: kênh cảm biến (thiết bị đo cung cấp giá trị).
# Giá trị khác (vd 6): phần tử GUI, không lấy từ thiết bị đo.
# Quy ước này dùng chung với BaseSolver.eval_measures() và
# PMEEngine._collect_measure_channels() — tránh hai nguồn sự thật khác nhau.
SENSOR_MEASURE_TYPE = 9


class MeasleScripter:
    """
    Bộ sinh mã nối thiết bị đo vào kịch bản PASCL (Ánh xạ từ MeasleScripter.java).
    """
    def __init__(self, params: Optional[ModelParameters] = None,
                 topology: Optional[ModelTopology] = None):
        self.params: Optional[ModelParameters] = params
        # Đối số của openMeasurementChannels( "kênh1", "kênh2" )
        self.channels: List[str] = []
        # Vế trái của { Bien1, Bien2 } := getMeasurement();
        self.variables: List[str] = []
        self._scan_topology(topology)

    def _scan_topology(self, topology: Optional[ModelTopology]):
        """Thu thập kênh + tên biến từ các PM Measure loại cảm biến (Ánh xạ scanDocument)."""
        if topology is None:
            return
        measures = getattr(topology, "list_of_measures", None)
        if measures is None:
            return
        for wm in measures.models:
            if wm.get_int(ATTR_MEASURE_TYPE, SENSOR_MEASURE_TYPE) != SENSOR_MEASURE_TYPE:
                continue
            name = wm.display_name
            if name and name not in self.variables:
                self.variables.append(name)
            channel = str(wm.get(ATTR_MEASURE_CHANNEL, "") or "")
            if channel and channel not in self.channels:
                self.channels.append(channel)

    def has_measurement(self) -> bool:
        """Có ít nhất một Measure cảm biến trên mô hình hay không."""
        return bool(self.variables)

    def print_setup(self, script: ScriptWriter):
        """Mở thiết bị, đăng ký kênh và đặt chu kỳ lấy mẫu theo bước tích phân
        (Ánh xạ printSetup: setupMeasurement + openMeasurementChannels +
        startMeasurement( d<t>*1000 ) — MeasleScripter.java dòng 72-90)."""
        if not self.has_measurement():
            return
        script.add_line("setupMeasurement();")
        if self.channels:
            joined = ", ".join(f'"{channel}"' for channel in self.channels)
            script.add_line(f"openMeasurementChannels( {joined} );")
        var_t = self.params.integrator if self.params is not None else "t"
        script.add_line(f"startMeasurement( d{var_t}*1000 );")

    def print_update(self, script: ScriptWriter):
        """Đọc một mẫu đo cho mỗi nhịp vòng lặp, phân rã vào từng biến mô hình
        (Ánh xạ printUpdate: { Var1, Var2 } := getMeasurement(); —
        MeasleScripter.java dòng 50-70)."""
        if not self.has_measurement():
            return
        joined = ", ".join(self.variables)
        script.add_line(f"{{ {joined} }} := getMeasurement();")

    def print_tidyup(self, script: ScriptWriter):
        """Dừng lấy mẫu và đóng thiết bị khi mô phỏng kết thúc
        (Ánh xạ printTidyup: stopMeasurement + tidyupMeasurement —
        MeasleScripter.java dòng 92-97)."""
        if not self.has_measurement():
            return
        script.add_line("stopMeasurement();")
        script.add_line("tidyupMeasurement();")
