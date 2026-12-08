"""
Ánh xạ chuẩn 1:1 từ PMAdoptDialog.java trong JPAKMA.
Hộp thoại thuộc tính cho Thẻ Kế thừa giá trị (PMAdoptWidget / Wertübernahme).
"""
from PyQt6.QtWidgets import (
    QFormLayout, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QCheckBox, QRadioButton, QButtonGroup, QGroupBox, QWidget
)
from PyQt6.QtCore import Qt

from util.constants import (
    LBL_OUTPUT_ANIMATION, LBL_ADOPT_IN, LBL_ADOPT_OUT,
    LBL_ADOPT_TRIGGER_MODE, LBL_ADOPT_COND_MODE, LBL_ADOPT_CONDITION
)
from gui.dlg.base_dialog import BasePropertyDialog
from gui.input.formula_line_edit import FormulaLineEdit
from util.i18n import tr


class PMAdoptDialog(BasePropertyDialog):
    """
    Hộp thoại thuộc tính cho Thẻ Kế thừa giá trị (PMAdoptWidget).
    Ánh xạ 1:1 từ PMAdoptDialog.java của JPAKMA.
    """

    def init_custom_fields(self, layout: QFormLayout):
        # 1. Hàng hiển thị Nguồn vào (Input) và Đích ra (Output)
        in_name = getattr(self.widget, "adopt_in", "")
        if not in_name:
            # Tra cứu từ mũi tên cắm vào nếu chưa có thuộc tính
            sources = self.get_input_sources()
            if sources:
                in_name = getattr(sources[0], "display_name", getattr(sources[0], "name", ""))
            else:
                in_name = "Not connected"

        out_name = getattr(self.widget, "adopt_out", "")
        if not out_name:
            # Tra cứu từ mũi tên đi ra
            for arrow in getattr(self.widget, "connected_arrows", []):
                if arrow.source == self.widget and arrow.dest:
                    out_name = getattr(arrow.dest, "display_name", getattr(arrow.dest, "name", ""))
                    break
            if not out_name:
                out_name = "Not connected"

        io_widget = QWidget()
        io_layout = QHBoxLayout(io_widget)
        io_layout.setContentsMargins(0, 0, 0, 0)
        io_layout.setSpacing(12)

        lbl_in = QLabel(tr('dialog.adopt_in', LBL_ADOPT_IN))
        self.val_in = QLabel(in_name)
        self.val_in.setObjectName("adoptNodeBadge")

        lbl_out = QLabel(tr('dialog.adopt_out', LBL_ADOPT_OUT))
        self.val_out = QLabel(out_name)
        self.val_out.setObjectName("adoptNodeBadge")

        io_layout.addWidget(lbl_in)
        io_layout.addWidget(self.val_in)
        io_layout.addSpacing(16)
        io_layout.addWidget(lbl_out)
        io_layout.addWidget(self.val_out)
        io_layout.addStretch()

        layout.addRow(tr('dialog.adopt_connections', "Connections:"), io_widget)

        # 2. Khung Chế độ kích hoạt / điều kiện (Trigger / Condition Mode)
        mode_group_box = QGroupBox(tr('dialog.adopt_mode', "Adoption Mode"))
        mode_layout = QVBoxLayout(mode_group_box)
        mode_layout.setContentsMargins(10, 10, 10, 10)
        mode_layout.setSpacing(8)

        # Nhóm radio chế độ chính (Trigger vs Condition)
        self.bg_mode = QButtonGroup(self)
        self.rb_trigger = QRadioButton(tr('dialog.adopt_trigger_mode', LBL_ADOPT_TRIGGER_MODE), mode_group_box)
        self.rb_condition = QRadioButton(tr('dialog.adopt_cond_mode', LBL_ADOPT_COND_MODE), mode_group_box)
        self.bg_mode.addButton(self.rb_trigger, 0)
        self.bg_mode.addButton(self.rb_condition, 1)

        mode_layout.addWidget(self.rb_trigger)

        # Hàng 4 radio chọn số hiệu Trigger (1, 2, 3, 4)
        trig_row = QWidget(mode_group_box)
        trig_layout = QHBoxLayout(trig_row)
        trig_layout.setContentsMargins(20, 0, 0, 4)
        trig_layout.setSpacing(16)

        self.bg_trigger_num = QButtonGroup(self)
        self.trig_radios = []
        for i in range(4):
            rb = QRadioButton(str(i + 1), trig_row)
            rb.setObjectName("triggerNumRadio")
            self.bg_trigger_num.addButton(rb, i)
            trig_layout.addWidget(rb)
            self.trig_radios.append(rb)
        trig_layout.addStretch()
        mode_layout.addWidget(trig_row)

        mode_layout.addWidget(self.rb_condition)

        # Ô nhập điều kiện logic (Condition string)
        cond_row = QWidget(mode_group_box)
        cond_layout = QHBoxLayout(cond_row)
        cond_layout.setContentsMargins(20, 0, 0, 0)
        cond_layout.setSpacing(8)

        lbl_cond_title = QLabel(tr('dialog.adopt_condition', LBL_ADOPT_CONDITION), cond_row)
        # edit_condition: FormulaLineEdit scope="model" + allow_empty=True (mode Trigger
        # khong dung dieu kien; mode Condition kiem tra dung ngu canh Model & @o chen so tinh).
        _input_vars = self.get_input_variables()
        _model_vars = self.get_model_variables()
        self.edit_condition = FormulaLineEdit(
            cond_row,
            allowed_variables=_input_vars,
            model_variables=_model_vars,
            scope="model",
            allow_empty=True,
        )
        self.edit_condition.setPlaceholderText(tr('dialog.adopt_ph_condition', "Logic expression (e.g. t < 8, x > 10)..."))
        cond_layout.addWidget(lbl_cond_title)
        cond_layout.addWidget(self.edit_condition)
        mode_layout.addWidget(cond_row)

        layout.addRow(mode_group_box)

        # 3. Xuất trong Animation
        is_output = getattr(self.widget, "output_in_animation", True)
        self.cb_output = QCheckBox(tr('dialog.adopt_out_anim', LBL_OUTPUT_ANIMATION))
        self.cb_output.setChecked(is_output)
        layout.addRow("", self.cb_output)

        # Nạp dữ liệu hiện tại từ Widget
        adopt_mode = getattr(self.widget, "adopt_mode", 0)
        if adopt_mode == 1:
            self.rb_condition.setChecked(True)
        else:
            self.rb_trigger.setChecked(True)

        adopt_trig = getattr(self.widget, "adopt_trigger", 0)
        if 0 <= adopt_trig < 4:
            self.trig_radios[adopt_trig].setChecked(True)
        else:
            self.trig_radios[0].setChecked(True)

        self.edit_condition.setText(getattr(self.widget, "adopt_condition", ""))

        # Kết nối sự kiện chuyển đổi trạng thái enable/disable
        self.rb_trigger.toggled.connect(self._update_mode_controls)
        self._update_mode_controls()

    def _update_mode_controls(self):
        is_trig = self.rb_trigger.isChecked()
        for rb in self.trig_radios:
            rb.setEnabled(is_trig)
        self.edit_condition.setEnabled(not is_trig)
        self.edit_condition.set_validation_enabled(not is_trig)

    def apply_custom_fields(self) -> bool:
        self.widget.adopt_in = self.val_in.text().strip()
        self.widget.adopt_out = self.val_out.text().strip()
        self.widget.adopt_mode = 0 if self.rb_trigger.isChecked() else 1
        self.widget.adopt_trigger = max(0, self.bg_trigger_num.checkedId())
        self.widget.adopt_condition = self.edit_condition.text().strip()
        self.widget.output_in_animation = self.cb_output.isChecked()

        if hasattr(self.widget, "save_to_model"):
            self.widget.save_to_model()
        return True
