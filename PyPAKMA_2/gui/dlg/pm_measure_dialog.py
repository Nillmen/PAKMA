"""
Ánh xạ chuẩn 1:1 từ PMMeasureDialog.java và PMMeasurementSource.java trong JPAKMA.
Hộp thoại thuộc tính cho Thẻ Đo lường cảm biến / Đầu vào GUI (PMMeasureWidget).
"""
from PyQt6.QtWidgets import (
    QFormLayout, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QCheckBox, QComboBox, QRadioButton, QButtonGroup, QGroupBox, QWidget
)

from util.constants import (
    LBL_UNIT, LBL_OUTPUT_ANIMATION, MEASURE_CHANNELS,
    ATTR_MEASURE_CHANNEL, ATTR_MEASURE_TYPE, ATTR_GUI_ELEMENT
)
from util.i18n import tr
from gui.dlg.base_dialog import BasePropertyDialog


class PMMeasureDialog(BasePropertyDialog):
    """
    Hộp thoại thuộc tính cho Thẻ Đo lường cảm biến (PMMeasureWidget).
    Ánh xạ từ PMMeasureDialog.java và PMMeasurementSource.java.
    """

    def init_custom_fields(self, layout: QFormLayout):
        # 1. Khung Nguồn đầu vào (Input Source: GUI Element vs Sensor Channel)
        box_source = QGroupBox(tr('dialog.measure_source', "Measurement Source"))
        vbox_source = QVBoxLayout(box_source)
        vbox_source.setContentsMargins(10, 10, 10, 10)
        vbox_source.setSpacing(8)

        self.bg_source = QButtonGroup(self)

        # Chế độ 1: Phần tử GUI (Scrollbar / Button) - measureType = 6
        self.rb_gui = QRadioButton(tr('dialog.radio_gui_element', "Scrollbar / Button"), box_source)
        self.combo_gui = QComboBox(box_source)
        self._populate_gui_elements()
        self.bg_source.addButton(self.rb_gui, 6)

        vbox_source.addWidget(self.rb_gui)
        gui_row = QHBoxLayout()
        gui_row.setContentsMargins(20, 0, 0, 4)
        gui_row.addWidget(self.combo_gui)
        vbox_source.addLayout(gui_row)

        # Chế độ 2: Kênh cảm biến (Hardware Channel) - measureType = 9
        self.rb_channel = QRadioButton(tr('dialog.radio_sensor_channel', "Sensor Channel"), box_source)
        self.combo_channel = QComboBox(box_source)
        self.combo_channel.setEditable(True)  # Cho phép nhập tùy chỉnh nếu phần cứng có tên kênh riêng
        self._populate_channels()
        self.bg_source.addButton(self.rb_channel, 9)

        vbox_source.addWidget(self.rb_channel)
        ch_row = QHBoxLayout()
        ch_row.setContentsMargins(20, 0, 0, 4)
        ch_row.addWidget(self.combo_channel)
        vbox_source.addLayout(ch_row)

        layout.addRow(box_source)

        # 2. Đơn vị đo (Unit)
        unit_str = getattr(self.widget, "unit", "V")
        self.edit_unit = QLineEdit(unit_str)
        self.edit_unit.setPlaceholderText("V, A, m, s...")
        layout.addRow(tr('dialog.lbl_unit', LBL_UNIT), self.edit_unit)

        # 3. Xuất trong Animation (Output in animation)
        is_output = getattr(self.widget, "output_in_animation", True)
        self.cb_output = QCheckBox(tr('dialog.output_animation', LBL_OUTPUT_ANIMATION))
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

        # Nạp dữ liệu hiện tại từ Widget
        measure_type = getattr(self.widget, "measure_type", 9)
        current_ch = getattr(self.widget, "channel", "")
        if current_ch:
            idx = self.combo_channel.findText(current_ch)
            if idx >= 0:
                self.combo_channel.setCurrentIndex(idx)
            else:
                self.combo_channel.insertItem(0, current_ch)
                self.combo_channel.setCurrentIndex(0)

        current_gui = getattr(self.widget, "gui_element", "")
        if current_gui:
            idx = self.combo_gui.findText(current_gui)
            if idx >= 0:
                self.combo_gui.setCurrentIndex(idx)
            else:
                self.combo_gui.insertItem(0, current_gui)
                self.combo_gui.setCurrentIndex(0)

        if measure_type == 6:
            self.rb_gui.setChecked(True)
        else:
            self.rb_channel.setChecked(True)

        self.rb_gui.toggled.connect(self._update_source_controls)
        self._update_source_controls()

    def _populate_channels(self):
        """Nap ten kenh cam bien dong tu MeasleManager (backend hien hanh).

        thay cho hang so MEASURE_CHANNELS tinh: lay danh sach kenh that cua
        thiet bi (Synthetic/LabPro) via get_all_channel_names(). Fallback sang
        MEASURE_CHANNELS neu khong lay duoc manager.
        """
        self.combo_channel.clear()
        names = None
        try:
            from measle.measle_manager import get_shared_measle_manager
            names = get_shared_measle_manager().get_all_channel_names()
        except Exception:
            names = None
        if not names:
            names = list(MEASURE_CHANNELS)
        for ch in names:
            self.combo_channel.addItem(ch)

    def _populate_gui_elements(self):
        """Liệt kê các phần tử Scrollbar và Button trên Scene."""
        self.combo_gui.clear()
        scene = self.widget.scene() if self.widget else None
        found_any = False
        if scene:
            for it in scene.items():
                c_name = it.__class__.__name__
                if "Scrollbar" in c_name or "Button" in c_name:
                    w_name = getattr(it, "name", "")
                    if w_name:
                        self.combo_gui.addItem(w_name)
                        found_any = True
        if not found_any:
            self.combo_gui.addItem(tr('dialog.none_on_canvas', "None (No scrollbar/button on canvas)"))

    def _update_source_controls(self):
        is_gui = self.rb_gui.isChecked()
        self.combo_gui.setEnabled(is_gui)
        self.combo_channel.setEnabled(not is_gui)

    def apply_custom_fields(self) -> bool:
        is_gui = self.rb_gui.isChecked()
        self.widget.measure_type = 6 if is_gui else 9
        if is_gui:
            self.widget.gui_element = self.combo_gui.currentText()
        else:
            self.widget.channel = self.combo_channel.currentText()

        self.widget.unit = self.edit_unit.text().strip()
        self.widget.output_in_animation = self.cb_output.isChecked()

        if hasattr(self.widget, "save_to_model"):
            self.widget.save_to_model()
        return True
