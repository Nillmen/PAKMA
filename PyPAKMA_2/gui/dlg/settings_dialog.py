"""
Hộp thoại "Cài đặt" cấp ỨNG DỤNG (nút bánh răng trên toolbar chính).

Tương đương PAKMA-Einstellungen của PAKMA 2002 (Sources/fpakeig.pas, lưu vào
PAKMA.INI). JPAKMA không có hộp thoại này - ngôn ngữ của nó lấy thẳng từ Locale
của hệ điều hành - nên PyPAKMA_2 đưa ngôn ngữ vào đây và giữ mọi thứ trong
QSettings (xem util/app_settings.py).

Chỉ chứa cấu hình thuộc về MÁY/NGƯỜI DÙNG. Cấu hình thuộc về TỆP (dt, định dạng
số, script...) vẫn nằm ở Project Options để được lưu chung với file .pap.
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QComboBox,
    QSpinBox, QLineEdit, QPushButton, QCheckBox, QGroupBox, QMessageBox,
    QApplication, QFileDialog, QColorDialog
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

from util.i18n import I18nManager, tr, bind_text, bind_tip, bind_title
from util.app_settings import (
    AppSettings, UI_FONT_SIZE_MIN, UI_FONT_SIZE_MAX,
    DEFAULT_ELEMENT_NAME_COLOR, DEFAULT_POINT_MARKER_COLOR,
)
from util.constants import FILE_DIALOG_QSS
from util.resource_manager import load_stylesheet
from gui.dlg.dialog_scroll_fit import fit_fixed_width

# Cờ hiệu cho danh sách ngôn ngữ (chỉ là trang trí trước tên ngôn ngữ).
LANGUAGE_FLAGS = {
    "vi": "\U0001F1FB\U0001F1F3 ",
    "en": "\U0001F1EC\U0001F1E7 ",
    "de": "\U0001F1E9\U0001F1EA ",
}

# Hộp này chỉ có vài ô nên bó hẹp hơn Project Options (480) cho gọn.
SETTINGS_MIN_WIDTH = 400


class SettingsDialog(QDialog):
    """Chọn ngôn ngữ, cỡ chữ, thư mục mặc định, cách in và thói quen cửa sổ."""

    def __init__(self, parent=None, settings: AppSettings = None):
        super().__init__(parent)
        self.app_settings = settings or AppSettings.get_instance()

        self.setWindowTitle(tr("settings.title", "Settings"))
        self.setObjectName("settingsDialog")   # QSS thu gon khoang trong cua nhom
        self.setMinimumWidth(SETTINGS_MIN_WIDTH)
        from gui.util.window_chrome import configure_dialog_window, WINDOW_MODE_COMPACT
        configure_dialog_window(self, mode=WINDOW_MODE_COMPACT, modal=True)

        self.init_ui()
        self.load_values()
        I18nManager.get_instance().register_retranslate_target(self)

    # ------------------------------------------------------------------
    # Giao diện
    # ------------------------------------------------------------------
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 10)
        layout.setSpacing(4)

        # --- Nhóm 1: Ngôn ngữ giao diện -------------------------------
        # Dùng lại khoá "settings.language" của từ điển (trước ở trong Project
        # Options): không tạo khoá mới cho cùng một nhãn.
        box_lang = self._add_group(layout, "settings.language", "UI Language")
        self.combo_language = QComboBox()
        for code, display in I18nManager.get_instance().get_available_languages().items():
            self.combo_language.addItem(LANGUAGE_FLAGS.get(code, "") + display, code)
        box_lang.addWidget(self.combo_language)

        # --- Nhóm 2: Hiển thị -----------------------------------------
        box_view = self._add_group(layout, "settings.grp_appearance", "Appearance")
        row_font = QHBoxLayout()
        row_font.setSpacing(6)
        lbl_font = QLabel()
        bind_text(lbl_font, "settings.lbl_font_size", "Interface font size (pt):")
        self.spin_font_size = QSpinBox()
        self.spin_font_size.setRange(UI_FONT_SIZE_MIN, UI_FONT_SIZE_MAX)
        fit_fixed_width(self.spin_font_size, 64)
        bind_tip(self.spin_font_size, "settings.tip_font_size",
                 "Takes effect immediately on widgets that do not have their own "
                 "font size.")
        row_font.addWidget(lbl_font)
        row_font.addWidget(self.spin_font_size)
        row_font.addStretch()
        box_view.addLayout(row_font)

        # Màu lớp phủ thiết kế trên canvas (tên phần tử & nhãn điểm P1/P2/P3)
        self._element_name_color = DEFAULT_ELEMENT_NAME_COLOR
        self._point_marker_color = DEFAULT_POINT_MARKER_COLOR
        color_grid = QGridLayout()
        color_grid.setContentsMargins(0, 4, 0, 0)
        color_grid.setHorizontalSpacing(8)
        color_grid.setVerticalSpacing(4)
        color_grid.setColumnStretch(3, 1)

        lbl_name_col = QLabel()
        bind_text(lbl_name_col, "settings.lbl_element_name_color", "Element name color:")
        self.btn_element_name_color = self._make_color_swatch()
        bind_tip(self.btn_element_name_color, "settings.tip_element_name_color",
                 "Text color for element names shown on the canvas when "
                 "'Show element names' is enabled.")
        self.btn_element_name_color.clicked.connect(
            lambda: self._pick_overlay_color("element_name"))
        btn_reset_name = QPushButton()
        bind_text(btn_reset_name, "settings.btn_reset_color", "Reset")
        btn_reset_name.clicked.connect(
            lambda: self._set_overlay_color("element_name", DEFAULT_ELEMENT_NAME_COLOR))
        color_grid.addWidget(lbl_name_col, 0, 0)
        color_grid.addWidget(self.btn_element_name_color, 0, 1)
        color_grid.addWidget(btn_reset_name, 0, 2)

        lbl_pt_col = QLabel()
        bind_text(lbl_pt_col, "settings.lbl_point_marker_color", "Point marker color (P1/P2):")
        self.btn_point_marker_color = self._make_color_swatch()
        bind_tip(self.btn_point_marker_color, "settings.tip_point_marker_color",
                 "Color for P1, P2, P3 labels shown when an element is selected "
                 "on the canvas.")
        self.btn_point_marker_color.clicked.connect(
            lambda: self._pick_overlay_color("point_marker"))
        btn_reset_pt = QPushButton()
        bind_text(btn_reset_pt, "settings.btn_reset_color", "Reset")
        btn_reset_pt.clicked.connect(
            lambda: self._set_overlay_color("point_marker", DEFAULT_POINT_MARKER_COLOR))
        color_grid.addWidget(lbl_pt_col, 1, 0)
        color_grid.addWidget(self.btn_point_marker_color, 1, 1)
        color_grid.addWidget(btn_reset_pt, 1, 2)
        box_view.addLayout(color_grid)

        # --- Nhóm 3: Tệp ----------------------------------------------
        box_file = self._add_group(layout, "settings.grp_files", "Files")
        lbl_dir = QLabel()
        lbl_dir.setObjectName("dialogTypeLabel")
        bind_text(lbl_dir, "settings.lbl_default_dir", "Default folder for Open / Save / Snapshot:")
        row_dir = QHBoxLayout()
        row_dir.setSpacing(6)
        self.edit_dir = QLineEdit()
        self.edit_dir.setClearButtonEnabled(True)
        bind_tip(self.edit_dir, "settings.tip_default_dir",
                 "Leave empty to use the demo-pap folder next to the program.")
        self.btn_browse = QPushButton()
        bind_text(self.btn_browse, "settings.btn_browse", "Browse...")
        self.btn_browse.clicked.connect(self.choose_folder)
        row_dir.addWidget(self.edit_dir, 1)
        row_dir.addWidget(self.btn_browse)
        box_file.addWidget(lbl_dir)
        box_file.addLayout(row_dir)

        # --- Nhóm 4: In và Cửa sổ gộp lại -----------------------------
        # Hai tuỳ chọn này chỉ là checkbox đã tự giải thích bản thân, không
        # cần khung nhóm riêng -> bớt được 2 tiêu đề và khoảng trắng xung quanh.
        box_other = self._add_group(layout, "settings.grp_other", "Other")
        self.chk_print_dialog = QCheckBox()
        bind_text(self.chk_print_dialog, "settings.chk_print_dialog",
                  "Ask for printer before printing")
        bind_tip(self.chk_print_dialog, "settings.tip_print_dialog",
                 "If off, the window is printed straight to the default printer, "
                 "like PAKMA 2002.")
        self.chk_remember_window = QCheckBox()
        bind_text(self.chk_remember_window, "settings.chk_remember_window",
                  "Remember window size and position")
        bind_tip(self.chk_remember_window, "settings.tip_remember_window",
                 "Off: every start opens with the standard size, centered.")
        self.chk_show_script_tab = QCheckBox()
        bind_text(self.chk_show_script_tab, "settings.chk_show_script_tab",
                  "Show Script tab")
        bind_tip(self.chk_show_script_tab, "settings.tip_show_script_tab",
                 "Hide the Script tab when working without PASCL code.")
        self.chk_point_binding_live = QCheckBox()
        bind_text(self.chk_point_binding_live, "settings.chk_point_binding_live",
                  "Live P1/P2 point binding (experimental)")
        bind_tip(self.chk_point_binding_live, "settings.tip_point_binding_live",
                 "Re-evaluate point bindings (P1/P2/P3/P1..PN) every frame "
                 "during simulation for supported geometric widgets.")
        box_other.addWidget(self.chk_print_dialog)
        box_other.addWidget(self.chk_remember_window)
        box_other.addWidget(self.chk_show_script_tab)
        box_other.addWidget(self.chk_point_binding_live)

        # --- Ghi chú ---------------------------------------------------
        lbl_hint = QLabel()
        lbl_hint.setWordWrap(True)
        lbl_hint.setObjectName("dialogTypeLabel")
        bind_text(lbl_hint, "settings.hint",
                  "These settings belong to the program and are kept for the next "
                  "start. Settings of the current project are in Project Options.")
        layout.addWidget(lbl_hint)

        layout.addStretch()

        # --- Hàng nút ? Hướng dẫn ... Cancel / OK (giữ thứ tự như PropertyDialog) ------
        from util.constants import BTN_OK, BTN_CANCEL
        from gui.dlg.help_viewer import make_help_button
        btn_bar = QHBoxLayout()
        btn_bar.setSpacing(8)
        self.btn_help = make_help_button(self, topic_id="dialog_settings")
        btn_bar.addWidget(self.btn_help)
        btn_bar.addStretch()
        self.btn_cancel = QPushButton()
        self.btn_cancel.setObjectName("btnCancel")
        bind_text(self.btn_cancel, "dialog.btn_cancel", BTN_CANCEL)
        self.btn_cancel.clicked.connect(self.reject)
        btn_bar.addWidget(self.btn_cancel)
        self.btn_ok = QPushButton()
        self.btn_ok.setObjectName("btnOk")
        bind_text(self.btn_ok, "dialog.btn_ok", BTN_OK)
        self.btn_ok.setDefault(True)
        self.btn_ok.clicked.connect(self.on_accept)
        btn_bar.addWidget(self.btn_ok)
        layout.addLayout(btn_bar)

    def _add_group(self, parent_layout, key, default_name):
        """Thêm một QGroupBox bó sát vào layout và ô xếp trong của nó.

        Tiêu đề nhóm do QSS định dạng (viền + chữ đậm) nên chỉ cần đặt
        contentsMargins/spacing nhỏ là hết khoảng dư.
        """
        grp = QGroupBox()
        bind_title(grp, key, default_name)
        box = QVBoxLayout(grp)
        box.setContentsMargins(8, 2, 8, 6)
        box.setSpacing(3)
        parent_layout.addWidget(grp)
        return box

    def _make_color_swatch(self) -> QPushButton:
        btn = QPushButton("")
        btn.setFixedSize(48, 22)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        return btn

    def _set_overlay_color(self, which: str, hex_color: str):
        col = QColor(hex_color)
        if not col.isValid():
            return
        hx = col.name().upper()
        if which == "element_name":
            self._element_name_color = hx
            btn = self.btn_element_name_color
        else:
            self._point_marker_color = hx
            btn = self.btn_point_marker_color
        btn.setStyleSheet(
            f"QPushButton {{ background-color: {hx}; border: 1px solid #94A3B8; "
            f"border-radius: 4px; }}"
            f"QPushButton:hover {{ border: 1px solid #1E293B; }}"
        )

    def _pick_overlay_color(self, which: str):
        cur = self._element_name_color if which == "element_name" else self._point_marker_color
        chosen = QColorDialog.getColor(
            QColor(cur), self, tr("settings.color_caption", "Choose Color"),
            QColorDialog.ColorDialogOption.DontUseNativeDialog)
        if chosen.isValid():
            self._set_overlay_color(which, chosen.name())

    def retranslate_ui(self):
        """Dịch lại tiêu đề cửa sổ (các nhãn đã tự cập nhật qua bind_text)."""
        self.setWindowTitle(tr("settings.title", "Settings"))

    # ------------------------------------------------------------------
    # Nạp / lưu giá trị
    # ------------------------------------------------------------------
    def load_values(self):
        store = self.app_settings
        cur_lang = I18nManager.get_instance().get_language()
        for idx in range(self.combo_language.count()):
            if self.combo_language.itemData(idx) == cur_lang:
                self.combo_language.setCurrentIndex(idx)
                break
        self.spin_font_size.setValue(store.ui_font_size())
        self._set_overlay_color("element_name", store.element_name_color())
        self._set_overlay_color("point_marker", store.point_marker_color())
        self.edit_dir.setText(store.default_dir())
        self.chk_print_dialog.setChecked(store.show_print_dialog())
        self.chk_remember_window.setChecked(store.remember_window_geometry())
        self.chk_show_script_tab.setChecked(store.show_script_tab())
        self.chk_point_binding_live.setChecked(store.point_binding_live())

    def choose_folder(self):
        """Chọn thư mục mặc định bằng hộp thoại chọn thư mục chuẩn của Qt."""
        start = self.edit_dir.text().strip() or self.app_settings.start_directory()
        path = QFileDialog.getExistingDirectory(
            self, tr("settings.folder_caption", "Choose Default Folder"), start)
        if path:
            self.edit_dir.setText(path)

    def on_accept(self):
        store = self.app_settings
        folder = self.edit_dir.text().strip()
        if folder and not _folder_exists(folder):
            QMessageBox.warning(
                self, tr("settings.title", "Settings"),
                tr("settings.err_folder", "That folder does not exist.") + f"\n{folder}")
            return

        from util.task_progress import wait_cursor

        # Thứ tự quan trọng: ghi cấu hình TRƯỚC khi đổi ngôn ngữ, để mọi ô
        # vừa sửa đã nằm trong kho trước khi hot-switch kéo retranslate_ui().
        with wait_cursor():
            store.set_ui_font_size(self.spin_font_size.value())
            store.set_element_name_color(self._element_name_color)
            store.set_point_marker_color(self._point_marker_color)
            store.set_default_dir(folder)
            store.set_show_print_dialog(self.chk_print_dialog.isChecked())
            store.set_remember_window_geometry(self.chk_remember_window.isChecked())
            store.set_show_script_tab(self.chk_show_script_tab.isChecked())
            store.set_point_binding_live(self.chk_point_binding_live.isChecked())

            chosen = self.combo_language.currentData()
            if chosen:
                I18nManager.get_instance().set_language(chosen)

        self.accept()


def _folder_exists(folder: str) -> bool:
    """Thư mục có thật trên đĩa (tách ra để test dễ ghi đè)."""
    import os
    return os.path.isdir(folder)
