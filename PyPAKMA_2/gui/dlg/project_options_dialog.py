"""
Ánh xạ 1:1 từ ProjectOptionsDialog.java.
Hộp thoại cấu hình tham số toàn cục của dự án (Project Options):
- Tab 1: General (Nạp dự án, kịch bản Script, Stamping vệt quỹ đạo, và cờ hiển thị Model in Animation).
- Tab 2: Calculation (Phương pháp giải số Euler/RK4, bước nhảy dt, t0, tEnd, điều kiện ngắt, biến thời gian).
Toàn bộ kiểu dáng được chuẩn hóa theo Pure Code UI và hệ thống QSS.
"""
from typing import Optional, Callable
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QFrame,
    QLineEdit, QPushButton, QCheckBox, QRadioButton, QButtonGroup,
    QComboBox, QTabWidget, QGroupBox, QWidget, QMessageBox, QApplication
)
from PyQt6.QtCore import Qt, pyqtSignal

from util.constants import (
    Icons, FILE_DIALOG_QSS,
    ATTR_CORE_PROGRAM_OPTION, ATTR_TIME_STEP, ATTR_START_TIME, ATTR_END_TIME,
    ATTR_CORE_TIME_SPEED_UP, ATTR_BREAK_OPTION, ATTR_BREAK_CONDITION,
    BREAK_OPTION_END_TIME, BREAK_OPTION_CONDITION, BREAK_OPTION_NEVER,
    ATTR_IMPLICIT_VARIABLE, ATTR_STAMP_STEP, ATTR_STAMP_CLEAR,
    ATTR_AUTO_SCRIPT, ATTR_AUTO_START, ATTR_RESTORE_FRAME_SIZE,
    ATTR_RUN_LOOP, ATTR_MODEL_IN_ANIMATION, ATTR_NUMBER_FORMAT,
    ATTR_SCRIPT_MODE, SCRIPT_MODE_AUTO, SCRIPT_MODE_ODE, SCRIPT_MODE_SCRIPT,
    PROJECT_OPTIONS_TITLE, PROJECT_OPTIONS_MIN_WIDTH,
    PROJECT_OPTIONS_TAB_GENERAL, PROJECT_OPTIONS_TAB_CALC,
    GRP_LOADING, LBL_RUN_IMMEDIATELY, LBL_REMEMBER_SIZE,
    GRP_SCRIPT, LBL_AUTO_SCRIPT, LBL_LOOPED_EXECUTION,
    LOOP_MODE_SINGLE, LOOP_MODE_ENDLESS,
    LBL_EXECUTION_MODE, SCRIPT_MODE_LBL_AUTO, SCRIPT_MODE_LBL_ODE, SCRIPT_MODE_LBL_SCRIPT,
    GRP_STAMPING, LBL_EVERY, LBL_STEPS, LBL_STAMP_CLEAR,
    GRP_MODELING, LBL_MODEL_IN_ANIMATION, TIP_MODEL_IN_ANIMATION,
    GRP_SOLVER_METHOD, SOLVER_EULER, SOLVER_EULER_ENHANCED, SOLVER_RUNGE_KUTTA,
    GRP_TIME_SETTINGS, LBL_START_TIME, LBL_TIME_STEP, LBL_END_TIME, LBL_TIME_SPEED_UP,
    GRP_BREAK_CONDITION, LBL_BREAK_END, LBL_BREAK_COND, LBL_BREAK_NEVER,
    GRP_IMPLICIT_VAR, LBL_TIME_VAR, DLG_DEFAULT_HEIGHT
)
from util.resource_manager import get_icon, load_stylesheet
from gui.input.number_line_edit import (
    NumberLineEdit, run_save_guard, check_min_lt_max, check_positive,
    normalize_number_text, parse_number,
)
from gui.input.formula_line_edit import FormulaLineEdit
from gui.input.name_line_edit import NameLineEdit
from model.settings_model import SettingsModel
from util.i18n import I18nManager, tr
from gui.dlg.dialog_scroll_fit import (
    DialogWidthAutoFitMixin, make_vscroll_container)
from gui.dlg.format_pane import NumberFormatPane
from gui.dlg.extensions_editor_widget import ExtensionsEditorWidget


class ProjectOptionsDialog(DialogWidthAutoFitMixin, QDialog):
    """
    Hộp thoại cấu hình dự án (Ánh xạ từ ProjectOptionsDialog.java).
    Quản lý các thông số của SettingsModel và tùy chọn 'Model in animation panel'.
    """
    settings_saved = pyqtSignal(object)

    def __init__(self, settings_model: Optional[SettingsModel] = None, parent=None, on_saved: Optional[Callable] = None):
        super().__init__(parent)
        self.settings_model = settings_model
        self.on_saved_callback = on_saved

        self.setWindowTitle(tr('projopt.title', PROJECT_OPTIONS_TITLE))
        self.setModal(True)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)
        self.setMinimumWidth(PROJECT_OPTIONS_MIN_WIDTH)

        # Nạp CSS ngoài nếu cần
        app = QApplication.instance()
        if app and not app.styleSheet():
            dlg_css = load_stylesheet(FILE_DIALOG_QSS)
            if dlg_css:
                self.setStyleSheet(dlg_css)

        self.init_ui()
        if self.settings_model:
            self.load_from_model(self.settings_model)

    def showEvent(self, event):
        """Lan dau hien thi: gan nhan status TRUOC super().showEvent de do dung chieu cao ngay khung dau."""
        self.ensurePolished()
        from gui.input.status_feedback import install_validation_feedback
        install_validation_feedback(self)
        super().showEvent(event)

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(10)

        # 1. Tab Widget chính (2 tab: General và Calculation). Moi tab duoc boc
        # QScrollArea de khi vuot chieu cao thi cuoc doc (hanh nut ben duoi co dinh).
        self.tab_widget = QTabWidget(self)

        tab_general = self._create_general_tab()
        self.tab_widget.addTab(
            make_vscroll_container(tab_general, self.tab_widget),
            get_icon(Icons.PRJ_OPTIONS),
            tr('projopt.tab_general', PROJECT_OPTIONS_TAB_GENERAL))

        tab_calc = self._create_calculation_tab()
        self.tab_widget.addTab(
            make_vscroll_container(tab_calc, self.tab_widget),
            get_icon(Icons.TAB_MODEL),
            tr('projopt.tab_calc', PROJECT_OPTIONS_TAB_CALC))

        # Tab 3: Extensions (chi tu hien khi file .pap thuc su co ma mo rong PASCL)
        self.extensions_editor = ExtensionsEditorWidget(self.tab_widget)
        self.extensions_editor.hide()
        self._has_extensions_tab = False

        main_layout.addWidget(self.tab_widget)

        # 2. Bottom Button Bar (OK, Cancel, Help)
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.btn_help = QPushButton(tr('projopt.btn_help', "Help"))
        self.btn_help.setObjectName("btnHelp")
        self.btn_help.clicked.connect(self._show_help)
        btn_layout.addWidget(self.btn_help)

        self.btn_cancel = QPushButton(tr('dialog.btn_cancel', "Cancel"))
        self.btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(self.btn_cancel)

        self.btn_ok = QPushButton(tr('dialog.btn_ok', "OK"))
        self.btn_ok.setObjectName("btnOk")
        self.btn_ok.setDefault(True)
        self.btn_ok.clicked.connect(self.save_and_accept)
        btn_layout.addWidget(self.btn_ok)

        main_layout.addLayout(btn_layout)

        # Tu nong chieu ngang dialog vua khop noi dung tab dai nhat (parity
        # AbstractDialog.java pack()). QScrollArea khong lan chieu rong widget
        # con nen phai tu do chieu rong cua chinh 2 trang tab.
        self._register_autofit_containers(
            [tab_general, tab_calc], min_width=PROJECT_OPTIONS_MIN_WIDTH)
        # Tu nong chieu CAO theo tab dai nhat (QScrollArea khong lan chieu cao
        # noi dung). extra lon hon vi con tab bar + hanh nut o ben ngoai scroll.
        self._enable_content_height_fit(min_height=DLG_DEFAULT_HEIGHT, extra=90)

    def _create_general_tab(self) -> QWidget:
        """Tab 1: General Options (Loading, Script, Stamping, Modeling)."""
        widget = QWidget()
        layout = QGridLayout(widget)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # Group 1: Loading
        grp_loading = QGroupBox(tr('projopt.grp_loading', GRP_LOADING))
        box_loading = QVBoxLayout(grp_loading)
        self.cb_run_immediately = QCheckBox(tr('projopt.run_immediately', LBL_RUN_IMMEDIATELY))
        self.cb_remember_size = QCheckBox(tr('projopt.remember_size', LBL_REMEMBER_SIZE))
        box_loading.addWidget(self.cb_run_immediately)
        box_loading.addWidget(self.cb_remember_size)
        layout.addWidget(grp_loading, 0, 0)

        # Group 2: Script
        grp_script = QGroupBox(tr('projopt.grp_script', GRP_SCRIPT))
        box_script = QVBoxLayout(grp_script)
        self.cb_auto_script = QCheckBox(tr('projopt.auto_script', LBL_AUTO_SCRIPT))
        self.cb_auto_script.toggled.connect(self._sync_calculation_availability)
        box_script.addWidget(self.cb_auto_script)

        row_loop = QHBoxLayout()
        row_loop.addWidget(QLabel(tr('projopt.looped_execution', LBL_LOOPED_EXECUTION)))
        self.combo_loop_mode = QComboBox()
        self.combo_loop_mode.addItems([tr('projopt.loop_single', LOOP_MODE_SINGLE), tr('projopt.loop_endless', LOOP_MODE_ENDLESS)])
        row_loop.addWidget(self.combo_loop_mode)
        box_script.addLayout(row_loop)

        row_mode = QHBoxLayout()
        row_mode.addWidget(QLabel(tr('projopt.script_mode', LBL_EXECUTION_MODE)))
        self.combo_script_mode = QComboBox()
        self.combo_script_mode.addItem(tr('projopt.script_mode_auto', SCRIPT_MODE_LBL_AUTO), SCRIPT_MODE_AUTO)
        self.combo_script_mode.addItem(tr('projopt.script_mode_ode', SCRIPT_MODE_LBL_ODE), SCRIPT_MODE_ODE)
        self.combo_script_mode.addItem(tr('projopt.script_mode_script', SCRIPT_MODE_LBL_SCRIPT), SCRIPT_MODE_SCRIPT)
        self.combo_script_mode.currentIndexChanged.connect(self._sync_calculation_availability)
        row_mode.addWidget(self.combo_script_mode)
        box_script.addLayout(row_mode)

        # Number format toan cuc (ProjectOptionsDialog.java: TextFormatPane
        # "Number format" trong nhom Script) -> ModelParameters.number_format
        # -> dong `format( "..." );` o dau kich ban.
        self.pane_number_format = NumberFormatPane(
            grp_script, title=tr('dialog.number_format', "Number format"))
        box_script.addWidget(self.pane_number_format)
        layout.addWidget(grp_script, 0, 1)

        # Group 3: Stamping
        grp_stamp = QGroupBox(tr('projopt.grp_stamping', GRP_STAMPING))
        box_stamp = QVBoxLayout(grp_stamp)
        row_step = QHBoxLayout()
        row_step.addWidget(QLabel(tr('projopt.every', LBL_EVERY)))
        self.txt_stamp_step = NumberLineEdit(None, "0", kind="int", min_value=0, allow_negative=False, allow_empty=True)
        self.txt_stamp_step.setFixedWidth(50)
        row_step.addWidget(self.txt_stamp_step)
        row_step.addWidget(QLabel(tr('projopt.steps', LBL_STEPS)))
        row_step.addStretch()
        box_stamp.addLayout(row_step)

        self.cb_stamp_clear = QCheckBox(tr('projopt.stamp_clear', LBL_STAMP_CLEAR))
        box_stamp.addWidget(self.cb_stamp_clear)
        layout.addWidget(grp_stamp, 1, 0)

        # Group 4: Modeling (Trọng tâm: Model in animation panel)
        grp_model = QGroupBox(tr('projopt.grp_modeling', GRP_MODELING))
        box_model = QVBoxLayout(grp_model)
        self.cb_model_in_animation = QCheckBox(tr('projopt.model_in_animation', LBL_MODEL_IN_ANIMATION))
        self.cb_model_in_animation.setToolTip(tr('projopt.tip_model_in_animation', TIP_MODEL_IN_ANIMATION))
        box_model.addWidget(self.cb_model_in_animation)
        layout.addWidget(grp_model, 1, 1)

        # Ngôn ngữ giao diện KHÔNG còn ở đây: nó thuộc về ỨNG DỤNG (giữ trong
        # QSettings, áp dụng cho mọi tệp) chứ không thuộc về TỆP đang mở, nên đã
        # chuyển sang hộp Cài đặt cấp ứng dụng (gui/dlg/settings_dialog.py).
        # JPAKMA cũng không có tuỳ chọn ngôn ngữ trong ProjectOptionsDialog.java.

        return widget

    def _create_calculation_tab(self) -> QWidget:
        """Tab 2: Calculation & Numerical ODE Solver Options."""
        widget = QWidget()
        layout = QGridLayout(widget)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # Banner cảnh báo khi dự án chạy kịch bản PASCL thủ công (dùng chung QSS #LegacyScriptBanner)
        self.manual_script_banner = QFrame(widget)
        self.manual_script_banner.setObjectName("LegacyScriptBanner")
        hl_manual = QHBoxLayout(self.manual_script_banner)
        hl_manual.setContentsMargins(8, 6, 8, 6)
        self.lbl_manual_script_warn = QLabel(
            tr(
                'projopt.calc_manual_script_note',
                "This project runs a manual PASCL script (not auto-generated). "
                "Calculation settings below are not applied.",
            ),
            self.manual_script_banner,
        )
        self.lbl_manual_script_warn.setWordWrap(True)
        hl_manual.addWidget(self.lbl_manual_script_warn)
        self.manual_script_banner.hide()
        layout.addWidget(self.manual_script_banner, 0, 0, 1, 2)

        # Group 1: Integration method (ODE Solver)
        grp_solver = QGroupBox(tr('projopt.grp_solver_method', GRP_SOLVER_METHOD))
        self.grp_solver = grp_solver
        box_solver = QVBoxLayout(grp_solver)
        self.btn_group_solver = QButtonGroup(self)
        self.rb_euler = QRadioButton(tr('projopt.solver_euler', SOLVER_EULER))
        self.rb_euler_enh = QRadioButton(tr('projopt.solver_euler_enhanced', SOLVER_EULER_ENHANCED))
        self.rb_runge_kutta = QRadioButton(tr('projopt.solver_runge_kutta', SOLVER_RUNGE_KUTTA))
        self.btn_group_solver.addButton(self.rb_euler, 0)
        self.btn_group_solver.addButton(self.rb_euler_enh, 1)
        self.btn_group_solver.addButton(self.rb_runge_kutta, 2)
        box_solver.addWidget(self.rb_euler)
        box_solver.addWidget(self.rb_euler_enh)
        box_solver.addWidget(self.rb_runge_kutta)
        layout.addWidget(grp_solver, 1, 0)

        # Group 2: Time settings (t0, dt, tEnd, SpeedUp)
        grp_time = QGroupBox(tr('projopt.grp_time_settings', GRP_TIME_SETTINGS))
        self.grp_time = grp_time
        grid_time = QGridLayout(grp_time)
        grid_time.addWidget(QLabel(tr('projopt.start_time', LBL_START_TIME)), 0, 0)
        self.txt_start_time = NumberLineEdit(None, "0.0", kind="float", allow_empty=True)
        grid_time.addWidget(self.txt_start_time, 0, 1)

        grid_time.addWidget(QLabel(tr('projopt.time_step', LBL_TIME_STEP)), 1, 0)
        self.txt_time_step = NumberLineEdit(None, "0.01", kind="float", allow_empty=True)
        grid_time.addWidget(self.txt_time_step, 1, 1)

        grid_time.addWidget(QLabel(tr('projopt.end_time', LBL_END_TIME)), 2, 0)
        self.txt_end_time = NumberLineEdit(None, "10.0", kind="float", allow_empty=True)
        grid_time.addWidget(self.txt_end_time, 2, 1)

        grid_time.addWidget(QLabel(tr('projopt.time_speed_up', LBL_TIME_SPEED_UP)), 3, 0)
        self.txt_speed_up = NumberLineEdit(None, "1.0", kind="float", allow_empty=True)
        grid_time.addWidget(self.txt_speed_up, 3, 1)
        layout.addWidget(grp_time, 1, 1)

        # Group 3: Break condition
        grp_break = QGroupBox(tr('projopt.grp_break_condition', GRP_BREAK_CONDITION))
        self.grp_break = grp_break
        box_break = QVBoxLayout(grp_break)
        self.btn_group_break = QButtonGroup(self)
        self.rb_break_end = QRadioButton(tr('projopt.break_end', LBL_BREAK_END))
        self.rb_break_cond = QRadioButton(tr('projopt.break_cond', LBL_BREAK_COND))
        self.rb_break_never = QRadioButton(tr('projopt.break_never', LBL_BREAK_NEVER))
        self.btn_group_break.addButton(self.rb_break_end, BREAK_OPTION_END_TIME)
        self.btn_group_break.addButton(self.rb_break_cond, BREAK_OPTION_CONDITION)
        self.btn_group_break.addButton(self.rb_break_never, BREAK_OPTION_NEVER)
        box_break.addWidget(self.rb_break_end)

        row_cond = QHBoxLayout()
        row_cond.addWidget(self.rb_break_cond)
        # break_cond = bieu thuc/điều kiện toan cuc (tham chieu bien PM nao
        # cung duoc, khong phuc thu vao ket noi mui ten). Dung
        # FormulaLineEdit scope="model" + mode-aware: chi check khi
        # rb_break_cond duoc chon, nguoc lai coi nhu text trong (khong chan
        # Save Guard).
        self.txt_break_cond = FormulaLineEdit(self, scope="model")
        row_cond.addWidget(self.txt_break_cond)
        box_break.addLayout(row_cond)
        box_break.addWidget(self.rb_break_never)
        self.rb_break_end.setChecked(True)
        self.rb_break_end.toggled.connect(self._sync_break_controls)
        self.rb_break_cond.toggled.connect(self._sync_break_controls)
        self.rb_break_never.toggled.connect(self._sync_break_controls)
        self._sync_break_controls()
        layout.addWidget(grp_break, 2, 0)

        # Group 4: Implicit variable
        grp_var = QGroupBox(tr('projopt.grp_implicit_var', GRP_IMPLICIT_VAR))
        self.grp_var = grp_var
        box_var = QVBoxLayout(grp_var)
        row_var = QHBoxLayout()
        row_var.addWidget(QLabel(tr('projopt.time_var', LBL_TIME_VAR)))
        # Ten bien thoi gian la mot dinh danh (se xuat hien trong cong thuc
        # PASCL, vd `t` hoac `time`) → NameLineEdit kind="identifier".
        self.txt_implicit_var = NameLineEdit(self, "t", kind="identifier", current_value="t")
        self.txt_implicit_var.setFixedWidth(80)
        row_var.addWidget(self.txt_implicit_var)
        row_var.addStretch()
        box_var.addLayout(row_var)
        layout.addWidget(grp_var, 2, 1)
        layout.setRowStretch(0, 0)
        layout.setRowStretch(1, 1)
        layout.setRowStretch(2, 1)

        return widget

    def _is_manual_script_mode(self) -> bool:
        """True khi dự án đang chạy kịch bản PASCL thủ công theo trạng thái hiện tại trên hộp thoại."""
        doc = getattr(self.settings_model, "doc", None) if self.settings_model is not None else None
        if doc is None:
            return False
        from pme.execution_mode import is_manual_script
        return is_manual_script(
            doc,
            auto_script=self.cb_auto_script.isChecked(),
            script_mode=self.combo_script_mode.currentData() or SCRIPT_MODE_AUTO,
        )

    def _sync_calculation_availability(self, *_args):
        """Hiện ghi chú và làm mờ tab Calculation khi dự án chạy kịch bản PASCL thủ công."""
        if not hasattr(self, "manual_script_banner"):
            return
        manual = self._is_manual_script_mode()
        self.manual_script_banner.setVisible(manual)
        for grp in (self.grp_solver, self.grp_time, self.grp_break, self.grp_var):
            grp.setEnabled(not manual)
        self._sync_break_controls()

    def _sync_break_controls(self, *_args):
        """Chỉ bật ô End time khi chọn `t > end time` và ô Condition khi chọn `Condition`."""
        manual = self._is_manual_script_mode()
        use_end = self.rb_break_end.isChecked()
        use_cond = self.rb_break_cond.isChecked()
        self.txt_end_time.setEnabled(use_end)
        self.txt_break_cond.setEnabled(use_cond)
        self.txt_break_cond.set_validation_enabled(use_cond and not manual)

    def load_from_model(self, model: SettingsModel):
        """Đọc và nạp các giá trị từ SettingsModel vào các trường giao diện."""
        self.settings_model = model

        # General Tab
        self.cb_run_immediately.setChecked(bool(model.get(ATTR_AUTO_START, False)))
        self.cb_remember_size.setChecked(bool(model.get(ATTR_RESTORE_FRAME_SIZE, True)))
        self.cb_auto_script.setChecked(bool(model.get(ATTR_AUTO_SCRIPT, True)))

        loop_val = int(model.get(ATTR_RUN_LOOP, 0))
        self.combo_loop_mode.setCurrentIndex(1 if loop_val == 1 else 0)
        mode_val = model.script_mode if hasattr(model, "script_mode") else str(model.get(ATTR_SCRIPT_MODE, SCRIPT_MODE_AUTO) or SCRIPT_MODE_AUTO).strip().lower()
        mode_idx = self.combo_script_mode.findData(mode_val)
        self.combo_script_mode.setCurrentIndex(mode_idx if mode_idx >= 0 else 0)
        self.pane_number_format.set_pattern(model.get_string(ATTR_NUMBER_FORMAT, ""))

        self.txt_stamp_step.setText(str(model.get(ATTR_STAMP_STEP, "0")))
        self.cb_stamp_clear.setChecked(bool(model.get(ATTR_STAMP_CLEAR, False)))

        # modelInAnimation
        self.cb_model_in_animation.setChecked(bool(model.model_in_animation))

        # Calculation Tab
        prog_opt = int(model.get(ATTR_CORE_PROGRAM_OPTION, 2))
        if prog_opt == 0:
            self.rb_euler.setChecked(True)
        elif prog_opt == 1:
            self.rb_euler_enh.setChecked(True)
        else:
            self.rb_runge_kutta.setChecked(True)

        self.txt_start_time.setText(str(model.get(ATTR_START_TIME, "0.0")))
        self.txt_time_step.setText(str(model.get(ATTR_TIME_STEP, "0.01")))
        self.txt_end_time.setText(str(model.get(ATTR_END_TIME, "10.0")))
        self.txt_speed_up.setText(str(model.get(ATTR_CORE_TIME_SPEED_UP, "1.0")))

        break_opt = int(model.get(ATTR_BREAK_OPTION, BREAK_OPTION_END_TIME))
        if break_opt == BREAK_OPTION_CONDITION:
            self.rb_break_cond.setChecked(True)
        elif break_opt == BREAK_OPTION_NEVER:
            self.rb_break_never.setChecked(True)
        else:
            self.rb_break_end.setChecked(True)
        self._sync_break_controls()

        self.txt_break_cond.setText(str(model.get(ATTR_BREAK_CONDITION, "")))
        self.txt_implicit_var.setText(str(model.get(ATTR_IMPLICIT_VARIABLE, "t")))
        if hasattr(self, "extensions_editor"):
            self.extensions_editor.load_from_model(model)
            self._sync_extensions_tab_visibility(
                ExtensionsEditorWidget.has_extensions(model)
            )

        # Cap nhat bien toan cuc cho break_cond: toan bo display_name +
        # `d{name}` Variation/Cumulate + PMConstant + `t`/`dt` + ten bien
        # an- (implicit_var). Dung `allowed == model` de validator khong bao
        # "not connected" (trường hợp này là scope toan cuc, khong co ket noi).
        self._refresh_break_condition_variables()
        self._sync_calculation_availability()

    def _sync_extensions_tab_visibility(self, show: bool) -> None:
        """An tab Extensions tren du an moi; chi hien khi tep .pap co ma mo rong PASCL."""
        if not hasattr(self, "extensions_editor"):
            return
        idx = self.tab_widget.indexOf(self.extensions_editor)
        if show:
            if idx < 0:
                self.tab_widget.addTab(
                    self.extensions_editor,
                    get_icon(Icons.TAB_SCRIPT),
                    tr('ui.extensions', "Extensions"),
                )
            self._has_extensions_tab = True
        else:
            if idx >= 0:
                self.tab_widget.removeTab(idx)
            self.extensions_editor.hide()
            self._has_extensions_tab = False

    def _refresh_break_condition_variables(self):
        """Gom toan bo bien toan cuc co the xuat hien trong break_cond."""
        vars_list = ["t", "dt"]
        # Ten bien an- (vd. nguoi dung doi `t` → `time`) cung hop le.
        implicit = self.txt_implicit_var.text().strip() if hasattr(self, "txt_implicit_var") else ""
        if implicit and implicit not in vars_list:
            vars_list.append(implicit)

        doc = getattr(self.settings_model, "doc", None) if self.settings_model else None
        model_root = getattr(doc, "model", None) if doc else None
        widgets = getattr(model_root, "widgets", None) if model_root else None
        if widgets:
            for w_name, wm in widgets.items():
                disp = getattr(wm, "display_name", None) or (wm.name if hasattr(wm, "name") else w_name)
                cname = wm.get("__CLASS__", "") if hasattr(wm, "get") else ""
                if disp and disp not in vars_list:
                    vars_list.append(disp)
                if ("Variation" in cname) or ("Cumulate" in cname):
                    dname = f"d{disp}"
                    if dname not in vars_list:
                        vars_list.append(dname)

        # Cap nhat vao FormulaLineEdit (allowed == model → khong bao
        # "not connected", chi bao "undefined" neu sai ten).
        self.txt_break_cond.set_allowed_variables(vars_list, model_variables=vars_list)

    def save_to_model(self, model: SettingsModel):
        """Lưu các giá trị từ giao diện vào SettingsModel."""
        # General Tab
        model.put(ATTR_AUTO_START, self.cb_run_immediately.isChecked())
        model.put(ATTR_RESTORE_FRAME_SIZE, self.cb_remember_size.isChecked())
        model.put(ATTR_AUTO_SCRIPT, self.cb_auto_script.isChecked())
        model.put(ATTR_RUN_LOOP, self.combo_loop_mode.currentIndex())
        selected_mode = self.combo_script_mode.currentData() or SCRIPT_MODE_AUTO
        if hasattr(model, "script_mode"):
            model.script_mode = selected_mode
        elif selected_mode == SCRIPT_MODE_AUTO:
            model.remove(ATTR_SCRIPT_MODE)
        else:
            model.put(ATTR_SCRIPT_MODE, selected_mode)
        # Number format toan cuc: "default" (hoac pattern rong) -> xoa key
        pattern = self.pane_number_format.pattern()
        if pattern:
            model.put(ATTR_NUMBER_FORMAT, pattern)
        else:
            model.remove(ATTR_NUMBER_FORMAT)
        model.put(ATTR_STAMP_STEP, self.txt_stamp_step.text().strip() or "0")
        model.put(ATTR_STAMP_CLEAR, self.cb_stamp_clear.isChecked())

        # modelInAnimation
        model.model_in_animation = self.cb_model_in_animation.isChecked()

        # Calculation Tab
        solver_id = self.btn_group_solver.checkedId()
        if solver_id >= 0:
            model.put(ATTR_CORE_PROGRAM_OPTION, solver_id)

        # Chuẩn hoá dấu thập phân trước khi lưu: engine đọc bằng float() nên
        # "0,52" (bàn phím dấu phẩy) phải thành "0.52", nếu không dt bị reset.
        model.put(ATTR_START_TIME, normalize_number_text(self.txt_start_time.text(), "0.0"))
        model.put(ATTR_TIME_STEP, normalize_number_text(self.txt_time_step.text(), "0.01"))
        model.put(ATTR_END_TIME, normalize_number_text(self.txt_end_time.text(), "10.0"))
        model.put(ATTR_CORE_TIME_SPEED_UP, normalize_number_text(self.txt_speed_up.text(), "1.0"))

        if self.rb_break_cond.isChecked():
            break_id = BREAK_OPTION_CONDITION
        elif self.rb_break_never.isChecked():
            break_id = BREAK_OPTION_NEVER
        else:
            break_id = BREAK_OPTION_END_TIME
        model.put(ATTR_BREAK_OPTION, break_id)
        model.put(ATTR_BREAK_CONDITION, self.txt_break_cond.text().strip())
        model.put(ATTR_IMPLICIT_VARIABLE, self.txt_implicit_var.text().strip() or "t")
        if hasattr(self, "extensions_editor"):
            self.extensions_editor.save_to_model(model)

    def save_and_accept(self):
        """Xử lý khi người dùng nhấn OK."""
        # Save Guard + chĩo: time_step > 0, start_time < end_time (gom hết lỗi).
        if not run_save_guard(self):
            return
        problems = []
        first_wid = None
        if not self._is_manual_script_mode():
            ok, msg = check_positive(self.txt_time_step)
            if not ok:
                problems.append(msg)
                first_wid = self.txt_time_step
            if self.rb_break_end.isChecked():
                ok, msg = check_min_lt_max(self.txt_start_time, self.txt_end_time)
                if not ok:
                    problems.append(tr("numeric.err_end_le_start",
                        "End must be greater than start (got {end} <= {start})",
                        end=parse_number(self.txt_end_time.text(), 0.0),
                        start=parse_number(self.txt_start_time.text(), 0.0)))
                    first_wid = first_wid or self.txt_end_time
        if problems:
            QMessageBox.warning(
                self, tr("dialog.save_guard_title"), "\n".join(problems))
            if first_wid:
                first_wid.setFocus()
            return

        # 1. Ngôn ngữ giao diện do hộp Cài đặt cấp ứng dụng quản lý (xem
        #    gui/dlg/settings_dialog.py) - o day chi con cau hinh cua chinh tep.

        if self.settings_model:
            self.save_to_model(self.settings_model)
            self.settings_saved.emit(self.settings_model)

        if self.on_saved_callback:
            self.on_saved_callback(self.settings_model)

        self.accept()

    def _show_help(self):
        """Hiển thị trợ giúp về các thông số cấu hình dự án."""
        QMessageBox.information(
            self, tr('projopt.help_title', "Project Options Help"),
            tr('projopt.help_body',
               "Project Options Configuration:\n\n"
               "- General Tab:\n"
               "  + Auto Script: Generates simulation equations automatically from model nodes.\n"
               "  + Model in animation panel: Shows PM Model Nodes directly on Tab Animation.\n"
               "  + Stamping: Leave visual trail of moving shapes every N simulation steps.\n\n"
               "- Calculation Tab:\n"
               "  + Integration Method: Euler vs 4th-order Runge-Kutta (RK4) numerical ODE solver.\n"
               "  + Time Settings: Start time (t0), step increment (dt), and final time (tEnd).\n"
               "  + Implicit Variable: Independent time coordinate name (default 't').")
        )
