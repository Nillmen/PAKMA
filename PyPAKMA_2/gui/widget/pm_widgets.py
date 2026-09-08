"""
Ánh xạ từ PMWidget.java và các lớp con PM*Widget.java.
Định nghĩa toàn bộ các khối Node chức năng cho Tab Model (Physical Model).
"""
from gui.widget.widget import Widget
from gui.dlg import (
    PMConstantDialog, PMFunctionDialog, PMCumulateDialog,
    PMVariationDialog, PMMeasureDialog, PMAdoptDialog,
    PMSteerDialog, PMTriggerDialog
)
from util.constants import (
    Icons,
    PM_PREFIX_CONSTANT, PM_PREFIX_FUNCTION, PM_PREFIX_ACCUMULATE,
    PM_PREFIX_VARIATION, PM_PREFIX_MEASURE, PM_PREFIX_ADOPT,
    PM_PREFIX_STEER, PM_PREFIX_TRIGGER,
    DEFAULT_CONSTANT_VALUE, DEFAULT_FUNCTION_FORMULA, DEFAULT_ACCUMULATE_INITIAL
)


class PMWidget(Widget):
    """
    Lớp cơ sở cho các Widget mô hình vật lý (Tab Model).
    Ánh xạ từ PMWidget.java.
    """
    def __init__(self, name: str, icon_id: str, parent=None):
        super().__init__(name=name, icon_id=icon_id, parent=parent)
        self.formula = "0"
        self.value = 0.0
        self.unit = ""
        self.description = ""


class PMConstantWidget(PMWidget):
    """Thẻ Hằng số - Ánh xạ từ PMConstantWidget.java"""
    PREFIX = PM_PREFIX_CONSTANT
    DIALOG_CLASS = PMConstantDialog

    def __init__(self, name: str = f"{PM_PREFIX_CONSTANT}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_CONSTANT, parent=parent)
        self.value = DEFAULT_CONSTANT_VALUE


class PMFunctionWidget(PMWidget):
    """Thẻ Hàm số toán học - Ánh xạ từ PMFunctionWidget.java"""
    PREFIX = PM_PREFIX_FUNCTION
    DIALOG_CLASS = PMFunctionDialog

    def __init__(self, name: str = f"{PM_PREFIX_FUNCTION}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_FUNCTION, parent=parent)
        self.formula = DEFAULT_FUNCTION_FORMULA


class PMCumulateWidget(PMWidget):
    """Thẻ Tích phân / Tích lũy - Ánh xạ từ PMCumulateWidget.java"""
    PREFIX = PM_PREFIX_ACCUMULATE
    DIALOG_CLASS = PMCumulateDialog

    def __init__(self, name: str = f"{PM_PREFIX_ACCUMULATE}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_ACCUMULATE, parent=parent)
        self.initial_value = DEFAULT_ACCUMULATE_INITIAL


class PMVariationWidget(PMWidget):
    """Thẻ Biến thiên - Ánh xạ từ PMVariationWidget.java"""
    PREFIX = PM_PREFIX_VARIATION
    DIALOG_CLASS = PMVariationDialog

    def __init__(self, name: str = f"{PM_PREFIX_VARIATION}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_VARIATION, parent=parent)


class PMMeasureWidget(PMWidget):
    """Thẻ Đo lường cảm biến - Ánh xạ từ PMMeasureWidget.java"""
    PREFIX = PM_PREFIX_MEASURE
    DIALOG_CLASS = PMMeasureDialog

    def __init__(self, name: str = f"{PM_PREFIX_MEASURE}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_MEASURE, parent=parent)


class PMAdoptWidget(PMWidget):
    """Thẻ Kế thừa giá trị - Ánh xạ từ PMAdoptWidget.java"""
    PREFIX = PM_PREFIX_ADOPT
    DIALOG_CLASS = PMAdoptDialog

    def __init__(self, name: str = f"{PM_PREFIX_ADOPT}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_ADOPT, parent=parent)


class PMSteerWidget(PMWidget):
    """Thẻ Điều khiển - Ánh xạ từ PMSteerWidget.java"""
    PREFIX = PM_PREFIX_STEER
    DIALOG_CLASS = PMSteerDialog

    def __init__(self, name: str = f"{PM_PREFIX_STEER}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_STEER, parent=parent)


class PMTriggerWidget(PMWidget):
    """Thẻ Kích hoạt - Ánh xạ từ PMTriggerWidget.java"""
    PREFIX = PM_PREFIX_TRIGGER
    DIALOG_CLASS = PMTriggerDialog

    def __init__(self, name: str = f"{PM_PREFIX_TRIGGER}1", parent=None):
        super().__init__(name=name, icon_id=Icons.PM_TRIGGER, parent=parent)


# Bảng ánh xạ từ mã công cụ trên Palette sang lớp Widget tương ứng
PM_WIDGET_MAP = {
    Icons.PM_CONSTANT: PMConstantWidget,
    Icons.PM_FUNCTION: PMFunctionWidget,
    Icons.PM_ACCUMULATE: PMCumulateWidget,
    Icons.PM_VARIATION: PMVariationWidget,
    Icons.PM_MEASURE: PMMeasureWidget,
    Icons.PM_ADOPT: PMAdoptWidget,
    Icons.PM_STEER: PMSteerWidget,
    Icons.PM_TRIGGER: PMTriggerWidget,
}
