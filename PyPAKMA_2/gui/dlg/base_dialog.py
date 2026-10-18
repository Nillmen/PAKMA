"""
Ánh xạ từ AbstractDialog.java và PMAbstractDialog.java.
Lớp cơ sở cho toàn bộ các Hộp thoại Thuộc tính (Properties Dialogs) của PyPAKMA_2.
Cung cấp bố cục Header, Form nhập liệu, danh sách liên kết Dependencies và hàng nút OK/Cancel.
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton,
    QGroupBox, QMessageBox, QWidget, QRadioButton, QButtonGroup,
    QScrollArea, QFrame
)
from PyQt6.QtCore import Qt, QSize, QEvent, QTimer
from PyQt6.QtGui import QFont, QPixmap
import re

from util.constants import (
    DLG_DEFAULT_WIDTH, DLG_DEFAULT_HEIGHT, DLG_HEADER_ICON_SIZE,
    BTN_OK, BTN_CANCEL, LBL_OBJECT, LBL_TYPE, LBL_NAME, LBL_DESCRIPTION,
    GRP_GENERAL, GRP_PARAMETERS, FILE_DIALOG_QSS,
    GRP_SYMBOL_SIZE, LBL_SIZE_SMALL, LBL_SIZE_MEDIUM, LBL_SIZE_LARGE,
    ATTR_DESCRIPTION, ATTR_SYMBOL_SIZE
)
from util.resource_manager import load_stylesheet
from gui.widget.widget import Widget
from gui.input.name_line_edit import NameLineEdit
from util.i18n import tr


class BasePropertyDialog(QDialog):
    """
    Cửa sổ thuộc tính cơ sở cho mọi Widget trên Canvas.
    Hỗ trợ:
      - Hiển thị Icon, Loại đối tượng và Tên trên thanh tiêu đề Header.
      - Tự động phát hiện và liệt kê các Node nguồn đang cắm dây ConnectionWidget vào.
      - Kiểm tra tính hợp lệ và duy nhất của Tên đối tượng trước khi áp dụng.
      - Cập nhật dữ liệu tức thì lên Canvas khi nhấn OK.
    """

    def __init__(self, widget: Widget, parent=None):
        super().__init__(parent)
        self.widget = widget
        disp_title = getattr(self.widget, "display_name", getattr(self.widget, "name", "Widget"))
        self.setWindowTitle(f"{tr('dialog.properties_of', 'Properties of ')}{disp_title}")
        self.resize(DLG_DEFAULT_WIDTH, DLG_DEFAULT_HEIGHT)
        self.setModal(True)

        # Nạp stylesheet nếu app chưa nạp
        from PyQt6.QtWidgets import QApplication
        app = QApplication.instance()
        if app and not app.styleSheet():
            dlg_css = load_stylesheet(FILE_DIALOG_QSS)
            if dlg_css:
                self.setStyleSheet(dlg_css)

        self.edit_name = None
        self.edit_desc = None

        self.init_ui()
        # JPAKMA parity: AbstractDialog.java (Windows) dua dialog theo
        # preferred-size cua noi dung (pack + setResizable(false)) -> chieu
        # ngang LUON vua khop. QScrollArea voi horizontal scrollbar AlwaysOff
        # khong lan chieu rong cua form_container len sizeHint cua dialog,
        # nen no dinh o DLG_DEFAULT_WIDTH va chen ep noi dung dai (hang radio
        # Symbol size, label dai...). Tu do va phong rong dialog theo noi dung.
        self._autofit_width_to_content()
        # Noi dung co the thay doi SAU khi mo (hot-switch ngon ngu, hien/an
        # field dong theo combo/radio, nhan validation dai...) -> do lai chieu
        # rong moi lan layout cua form bien thien. QScrollArea khong lan
        # chieu rong cua widget con, nen khong co cach nao khac ngoai tu bat
        # LayoutRequest cua chinh form_container.
        self._width_fit_pending = False
        if getattr(self, "_form_container", None) is not None:
            self._form_container.installEventFilter(self)

    def eventFilter(self, obj, event):
        if (obj is getattr(self, "_form_container", None)
                and event.type() == QEvent.Type.LayoutRequest
                and not self._width_fit_pending):
            # Debounce: nhieu LayoutRequest lien tiep trong 1 lan bien thien
            # layout -> chi do dung 1 lan o cuoi vong su kien.
            self._width_fit_pending = True
            QTimer.singleShot(0, self._refit_width_to_content)
        return super().eventFilter(obj, event)

    def _refit_width_to_content(self):
        self._width_fit_pending = False
        self._autofit_width_to_content()

    def _autofit_width_to_content(self):
        """Nong chieu ngang dialog vừa khop noi dung form (toi thieu van la
        DLG_DEFAULT_WIDTH, chan 90% man hinh de khong bao gio vo ly)."""
        needed = 0
        lay = self.layout()
        m = lay.contentsMargins() if lay is not None else None
        chrome_w = (m.left() + m.right()) if m is not None else 28
        container = getattr(self, "_form_container", None)
        if container is not None:
            try:
                from PyQt6.QtWidgets import QStyle
                sb_w = self.style().pixelMetric(
                    QStyle.PixelMetric.PM_ScrollBarExtent)
                needed = max(container.sizeHint().width(),
                             container.minimumSizeHint().width()) \
                    + chrome_w + sb_w + 4
            except Exception:
                needed = 0
        if lay is not None:
            needed = max(needed, lay.sizeHint().width() + chrome_w)
        if needed <= 0:
            return
        from PyQt6.QtWidgets import QApplication
        screen_w = 1920
        app = QApplication.instance()
        if app is not None and app.primaryScreen() is not None:
            screen_w = app.primaryScreen().availableGeometry().width()
        needed = min(needed, int(screen_w * 0.9))
        if needed > self.width():
            self.resize(needed, self.height())

    def showEvent(self, event):
        """Lan dau tien hien thi: gan nhan status duoi moi o validate (idempotent)."""
        super().showEvent(event)
        from gui.input.status_feedback import install_validation_feedback
        install_validation_feedback(self)

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(14, 14, 14, 14)
        main_layout.setSpacing(12)

        # ========== 1. HEADER AREA ==========
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        # Icon đại diện
        icon_lbl = QLabel()
        pm = self.widget.pixmap
        if pm and not pm.isNull():
            icon_lbl.setPixmap(pm.scaled(
                DLG_HEADER_ICON_SIZE, DLG_HEADER_ICON_SIZE,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
        icon_lbl.setFixedSize(DLG_HEADER_ICON_SIZE, DLG_HEADER_ICON_SIZE)
        header_layout.addWidget(icon_lbl)

        # Tiêu đề & Loại đối tượng
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        disp_title = getattr(self.widget, "display_name", self.widget.name)
        title_lbl = QLabel(f"{tr('dialog.lbl_object', LBL_OBJECT)} {disp_title}")
        title_lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        type_lbl = QLabel(f"{tr('dialog.lbl_type', LBL_TYPE)} {self.widget.__class__.__name__}")
        type_lbl.setObjectName("dialogTypeLabel")
        title_box.addWidget(title_lbl)
        title_box.addWidget(type_lbl)
        header_layout.addLayout(title_box)
        header_layout.addStretch()

        main_layout.addLayout(header_layout)

        # ===== Vung form cuoc duoc (giu header + nut OK/Cancel co dinh) =====
        # Khi nhieu tham so (vd PM Measure/Steer/Trigger) vuot chieu cao,
        # chi vung nay cuoc doc; header va hang nut khong bi day ra khoi view.
        form_container = QWidget()
        form_container.setObjectName("pmFormContainer")
        form_layout = QVBoxLayout(form_container)
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setSpacing(12)
        self._form_container = form_container

        form_scroll = QScrollArea(self)
        form_scroll.setObjectName("pmFormScrollArea")
        form_scroll.setWidgetResizable(True)
        form_scroll.setFrameShape(QFrame.Shape.NoFrame)
        form_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        form_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        form_scroll.setWidget(form_container)
        self._form_scroll = form_scroll

        # ========== 2. FORM THUỘC TÍNH CƠ BẢN ==========
        general_group = QGroupBox(tr('dialog.grp_general', GRP_GENERAL))
        general_layout = QFormLayout(general_group)
        general_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        general_layout.setContentsMargins(10, 10, 10, 10)
        general_layout.setSpacing(8)

        # edit_name dung NameLineEdit (Nhom C – dinh danh) voi callback
        # chong trung ten trong scene. Live check + bao ton backward-compat
        # (ten goc du "xa lop" van cho qua cho den khi nguoi dung sua).
        self.edit_name = NameLineEdit(
            self, disp_title,
            kind="identifier",
            current_value=disp_title,
            uniqueness_provider=self._scene_name_taken,
        )
        general_layout.addRow(tr('dialog.lbl_name', LBL_NAME), self.edit_name)

        desc_val = getattr(self.widget, "description", "")
        self.edit_desc = QLineEdit(desc_val)
        general_layout.addRow(tr('dialog.lbl_desc', LBL_DESCRIPTION), self.edit_desc)

        form_layout.addWidget(general_group)

        # ========== 3. FORM THUỘC TÍNH RIÊNG (Custom Fields) ==========
        self.custom_group = QGroupBox(tr('dialog.grp_parameters', GRP_PARAMETERS))
        self.custom_layout = QFormLayout(self.custom_group)
        self.custom_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        self.custom_layout.setContentsMargins(10, 10, 10, 10)
        self.custom_layout.setSpacing(8)

        # Cho phép các lớp con gắn các trường riêng
        self.init_custom_fields(self.custom_layout)
        form_layout.addWidget(self.custom_group)

        # ========== 4. KÍCH THƯỚC BIỂU TƯỢNG (Symbol Size chuẩn PMAbstractDialog) ==========
        if getattr(self.widget, "IS_PM_WIDGET", False):
            self.group_size = QGroupBox(tr('dialog.grp_symbol_size', GRP_SYMBOL_SIZE))
            self.group_size.setObjectName("symbolSizeGroup")
            size_layout = QHBoxLayout(self.group_size)
            size_layout.setContentsMargins(10, 8, 10, 8)
            size_layout.setSpacing(16)

            self.bg_size = QButtonGroup(self)

            # Lấy kích thước thực tế cho từng size (Small, Medium, Large) của loại widget cụ thể này
            if hasattr(self.widget, "get_preferred_size"):
                s_sz = self.widget.get_preferred_size(0)
                m_sz = self.widget.get_preferred_size(1)
                l_sz = self.widget.get_preferred_size(2)
                lbl_s = f"{tr('dialog.size_word_small', 'Small')} ({int(s_sz[0])} x {int(s_sz[1])})"
                lbl_m = f"{tr('dialog.size_word_medium', 'Medium')} ({int(m_sz[0])} x {int(m_sz[1])})"
                lbl_l = f"{tr('dialog.size_word_large', 'Large')} ({int(l_sz[0])} x {int(l_sz[1])})"
            else:
                lbl_s = tr('dialog.size_small', LBL_SIZE_SMALL)
                lbl_m = tr('dialog.size_medium', LBL_SIZE_MEDIUM)
                lbl_l = tr('dialog.size_large', LBL_SIZE_LARGE)

            self.rb_small = QRadioButton(lbl_s, self.group_size)
            self.rb_medium = QRadioButton(lbl_m, self.group_size)
            self.rb_large = QRadioButton(lbl_l, self.group_size)

            self.bg_size.addButton(self.rb_small, 0)
            self.bg_size.addButton(self.rb_medium, 1)
            self.bg_size.addButton(self.rb_large, 2)

            cur_size = getattr(self.widget, "symbol_size", 1)
            if hasattr(self.widget, "model") and self.widget.model:
                try:
                    cur_size = int(self.widget.model.get(ATTR_SYMBOL_SIZE, cur_size))
                except Exception:
                    pass

            if cur_size == 0:
                self.rb_small.setChecked(True)
            elif cur_size == 2:
                self.rb_large.setChecked(True)
            else:
                self.rb_medium.setChecked(True)

            size_layout.addStretch()
            size_layout.addWidget(self.rb_small)
            size_layout.addWidget(self.rb_medium)
            size_layout.addWidget(self.rb_large)
            size_layout.addStretch()

            form_layout.addWidget(self.group_size)

        form_layout.addStretch()

        # Gắn vung form cuoc vao layout chinh (chiem phan lan)
        main_layout.addWidget(form_scroll, 1)

        # ========== 5. NÚT ĐIỀU KHIỂN (Input assistance ... Cancel / Ok) ==========
        # Bo tri GIONG HET PropertyDialog (Animation): [Input assistance] <stretch> [Cancel] [Ok],
        # dung QHBoxLayout tuong minh thay cho QDialogButtonBox de nhi tuong bat guong.
        btn_bar = QHBoxLayout()
        btn_bar.setSpacing(8)

        self.btn_input_ass = QPushButton(tr('dialog.input_assistance', "Input assistance"), self)
        self.btn_input_ass.setObjectName("btnInputAss")
        self.btn_input_ass.clicked.connect(self._on_input_assistance)
        btn_bar.addWidget(self.btn_input_ass)

        btn_bar.addStretch()

        self.btn_cancel = QPushButton(tr('dialog.btn_cancel', BTN_CANCEL), self)
        self.btn_cancel.setObjectName("btnCancel")
        self.btn_cancel.clicked.connect(self.reject)
        btn_bar.addWidget(self.btn_cancel)

        self.btn_ok = QPushButton(tr('dialog.btn_ok', BTN_OK), self)
        self.btn_ok.setObjectName("btnOk")
        self.btn_ok.setDefault(True)
        self.btn_ok.clicked.connect(self.on_accept)
        btn_bar.addWidget(self.btn_ok)

        main_layout.addLayout(btn_bar)

    def _on_input_assistance(self):
        """Mở cửa sổ Input Assistant với danh sách biến của khối này."""
        if not hasattr(self, "_ia_dialog") or self._ia_dialog is None:
            from gui.dlg.input_assistance_dialog import InputAssistanceDialog
            self._ia_dialog = InputAssistanceDialog(self)
        input_vars = self.get_input_variables()
        self._ia_dialog.set_variables(input_vars, group_title=tr('dialog.model_inputs_connected', "Model Inputs (Connected)"))
        target = getattr(self, "edit_formula", None)
        self._ia_dialog.set_target(target)
        self._ia_dialog.show()
        self._ia_dialog.raise_()
        self._ia_dialog.activateWindow()

    def get_input_sources(self):
        """Lấy danh sách các Widget đang nối mũi tên ConnectionWidget vào Widget này."""
        sources = []
        for arrow in getattr(self.widget, "connected_arrows", []):
            if arrow.dest == self.widget and arrow.source:
                sources.append(arrow.source)
        return sources

    def get_input_variables(self) -> list[str]:
        """
        Lấy danh sách tên các biến đầu vào hợp lệ có thể sử dụng trong biểu thức công thức của Widget này:
        1. Các Node nguồn có mũi tên kết nối trực tiếp (kèm d{disp} nếu là vi phân/tích lũy).
        2. Toàn bộ các Hằng số vật lý (PMConstantWidget) trong toàn bộ mô hình (ví dụ l, m, g, D...).
           Trong PAKMA, hằng số có phạm vi toàn cục (global parameter), luôn có thể tham chiếu tự do.
        3. Tên của chính đối tượng này (hỗ trợ câu lệnh điều kiện PASCL tự tham chiếu).
        4. Các biến thời gian ngầm định ("t", "dt").
        """
        vars_list = []
        # 1. Các nguồn có dây nối trực tiếp
        for src in self.get_input_sources():
            disp = getattr(src, "display_name", None) or getattr(src, "name", "")
            src_cls = src.__class__.__name__
            if disp:
                vars_list.append(disp)
                if "Variation" in src_cls or "Cumulate" in src_cls:
                    vars_list.append(f"d{disp}")
        # 2. Biến thời gian ngầm định
        vars_list.extend(["t", "dt"])

        return list(dict.fromkeys(vars_list))

    def get_model_variables(self) -> list[str]:
        """Lấy toàn bộ các biến PM khác đang tồn tại trong mô hình và biến kịch bản (dù chưa có mũi tên nối tới)."""
        model_vars = []
        scene = getattr(self.widget, "scene", None)
        if callable(scene):
            scene = scene()
        if scene:
            for it in scene.items():
                if it == self.widget:
                    continue
                if getattr(it, "IS_PM_WIDGET", False):
                    disp = getattr(it, "display_name", None) or getattr(it, "name", "")
                    c_name = it.__class__.__name__
                    if disp:
                        model_vars.append(disp)
                        if "Variation" in c_name or "Cumulate" in c_name:
                            model_vars.append(f"d{disp}")

        # Tra cứu từ document nếu có
        doc = getattr(self.widget, "doc", None)
        if not doc and hasattr(self.widget, "model") and self.widget.model:
            doc = getattr(self.widget.model, "doc", None)
        if not doc and scene and hasattr(scene, "doc"):
            doc = getattr(scene, "doc", None)

        if doc:
            if hasattr(doc, "model") and hasattr(doc.model, "widgets"):
                for w_name, wm in doc.model.widgets.items():
                    disp = getattr(wm, "display_name", None) or wm.name or w_name
                    cname = wm.get("__CLASS__", "")
                    if disp and disp != getattr(self.widget, "display_name", ""):
                        model_vars.append(disp)
                        if "Variation" in cname or "Cumulate" in cname:
                            model_vars.append(f"d{disp}")

            # Quét các biến được gán trong Script của Animation Elements (ví dụ: onChangeScript, text-script)
            reserved = {"from", "to", "if", "then", "else", "while", "do", "begin", "end", "var", "function", "procedure", "program"}
            for anim in getattr(doc, "animation_elements", []):
                for k, v in anim.items():
                    if isinstance(v, str) and (":=" in v or "var " in v):
                        for m in re.finditer(r"\b([a-zA-Z_]\w*)\s*:=", v):
                            var_name = m.group(1)
                            if var_name.lower() not in reserved:
                                model_vars.append(var_name)

            # Quét các biến trong cấu hình Scripts (setup_script, subs_script,...)
            if hasattr(doc, "settings") and doc.settings:
                for k in ["setup_script", "update_script", "tidyup_script", "subs_script"]:
                    v = doc.settings.get(k, "")
                    if isinstance(v, str) and ":=" in v:
                        for m in re.finditer(r"\b([a-zA-Z_]\w*)\s*:=", v):
                            var_name = m.group(1)
                            if var_name.lower() not in reserved:
                                model_vars.append(var_name)

        return list(dict.fromkeys(model_vars))

    def _scene_name_taken(self, name: str) -> bool:
        """NameLineEdit uniqueness_provider: tra True neu `name` da bi don
        boi Widget khac trong cung scene (bo qua chinh widget dang sua).

        Anh xa 1:1 voi logic kiem tra trung ten o `PMViewDialog` JPAKMA."""
        scene = self.widget.scene() if self.widget else None
        if not scene:
            return False
        for item in scene.items():
            if not isinstance(item, Widget) or item is self.widget:
                continue
            disp = getattr(item, "display_name", None)
            if disp and disp == name:
                return True
            n = getattr(item, "name", None)
            if n and n == name:
                return True
        return False

    def init_custom_fields(self, layout: QFormLayout):
        """Hook để các lớp con bổ sung các trường nhập liệu cụ thể."""
        pass

    def apply_custom_fields(self) -> bool:
        """Hook để các lớp con trích xuất và áp dụng dữ liệu. Trả về False nếu dữ liệu lỗi."""
        return True

    def on_accept(self):
        """Xử lý xác thực dữ liệu và áp dụng thay đổi vào Widget.

        Name (trong/trim/trùng) + cac field khac deu dug NameLineEdit /
        FormulaLineEdit / NumberLineEdit tu bao qua hop dong `is_valid()`,
        nen chi can Save Guard (findChildren) duoi day la du che chan.
        """
        new_name = self.edit_name.text().strip()

        # Save Guard: kiem tra tinh hop le cua MOI truong tu khai bao
        # (is_valid + get_error_message – FormulaLineEdit, NumberLineEdit,
        # NameLineEdit, ...). Duck-type de mo rong cho validator tuong lai.
        # Save Guard: gom TAT CA loi block (khong chi loi dau tien) va bao
        # mot lan kem ten tung field. Duck-type van bo qua widget khong co
        # is_valid/get_error_message.
        from gui.input.status_feedback import collect_validation_errors, format_error_summary
        errors = collect_validation_errors(self)
        if errors:
            QMessageBox.warning(
                self, tr("dialog.save_guard_title"),
                format_error_summary(errors)
            )
            errors[0][0].setFocus()
            return

        # Đóng Input Assistant nếu đang mở
        if hasattr(self, "_ia_dialog") and self._ia_dialog and self._ia_dialog.isVisible():
            self._ia_dialog.close()

        # 4. Áp dụng thuộc tính riêng từ lớp con
        if not self.apply_custom_fields():
            return

        # 4. Lưu tên và mô tả chung
        if hasattr(self.widget, "set_display_name"):
            self.widget.set_display_name(new_name)
        else:
            self.widget.name = new_name
            if hasattr(self.widget, "model") and self.widget.model:
                self.widget.model.name = new_name
                self.widget.model.put("__NAME__", new_name)
        self.widget.description = self.edit_desc.text().strip()

        # Lưu Symbol Size và áp dụng kích thước
        if getattr(self.widget, "IS_PM_WIDGET", False) and hasattr(self, "bg_size"):
            chosen_size = self.bg_size.checkedId()
            if chosen_size < 0:
                chosen_size = getattr(self.widget, "symbol_size", 1)
            if hasattr(self.widget, "apply_symbol_size"):
                self.widget.apply_symbol_size(chosen_size)
            else:
                self.widget.symbol_size = chosen_size

        # Đồng bộ lưu vào WidgetModel
        if hasattr(self.widget, "save_to_model"):
            self.widget.save_to_model()
        elif hasattr(self.widget, "model") and self.widget.model:
            self.widget.model.put(ATTR_DESCRIPTION, self.widget.description)

        # 5. Cập nhật giao diện Widget trên Canvas
        self.widget.prepareGeometryChange()
        self.widget.update()
        if self.widget.scene():
            self.widget.scene().update()

        self.accept()
