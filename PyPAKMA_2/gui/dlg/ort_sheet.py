"""
Ánh xạ từ OrtSheet.java trong de.uniwuerzburg.physik.pakma.gui.dlg.

0.7.6: tab này gộp vị trí + kích thước + góc xoay thành MỘT tab "Geometry"
(Position / Anchor / Size / Rotation), thay cho hai tab Location + Angle
trước đây. Vị trí tương đối (Δ), gốc X₀/Y₀ và góc xiên (shear) được đưa vào
mục "Advanced" thu gọn — cơ chế backend giữ nguyên, chỉ đổi chỗ hiển thị.
"""
import math
from typing import Optional
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit, QGroupBox,
    QToolButton, QWidget, QCheckBox, QRadioButton, QButtonGroup, QStackedWidget
)
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.dlg.simple_location_panel import SimpleLocationPanel
from gui.input.formula_line_edit import FormulaLineEdit, install_angle_wrap
from gui.input.number_line_edit import make_number_validator
from model.widget_model import WidgetModel
from util.constants import (
    TAB_GEOMETRY, TAB_LOCATION, TAB_ANGLE, GRP_POSITION, GRP_ROTATION,
    GRP_ADVANCED, LBL_LOCATION, LBL_SIZE, LBL_SCALE_UNIT,
    LBL_COORD_X, LBL_COORD_Y, LBL_WIDTH, LBL_HEIGHT, LBL_ANCHOR,
    LBL_ANGLE_ROTATION, LBL_ANGLE_SHEAR, LBL_DEGREES, LBL_RADIANS,
    ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
    ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT,
    ATTR_SELF_ANCHOR, SELF_ANCHOR_GRID, SELF_ANCHOR_DEFAULT,
    ATTR_POS_RELATIVE, ATTR_BASE_X, ATTR_BASE_Y,
    ATTR_TERM_ANGLE, ATTR_TERM_SHEAR_ANGLE, ATTR_SHEAR_ANGLE, ATTR_ANGLE,
    LBL_INPUT_MODE, LBL_MODE_SIMPLE, LBL_MODE_FORMULA, LBL_LOCATION_REDUCE_HINT,
    LOCATION_MODE_SIMPLE, LOCATION_MODE_FORMULA, ATTR_LOCATION_MODE,
)
from util import scene_index
from util.coord_convention import y_scene_to_user, y_user_to_scene
from util.i18n import tr
from util.resource_manager import scale_css_font_sizes
from util.math_util import format_number, wrap_shear_deg
from util.ref_graph import extract_refs, find_cycle


class AngleControls(QWidget):
    """Cụm ô góc xoay + đơn vị °/rad, dùng chung cho tab Geometry và mọi sheet
    cần chỉnh góc (0.7.18: bỏ lớp WinkelSheet không còn ai dùng).

    Góc xiên (shear) được tạo SẴN nhưng KHÔNG gắn vào layout ở đây: chủ sở
    hữu quyết định đặt `shear_row` vào đâu (Geometry → mục Advanced).
    """

    def __init__(self, parent=None, with_shear: bool = True):
        super().__init__(parent)
        self.angle_is_rad = False  # mặc định hiển thị Độ cho dễ đọc

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        lbl_rot = QLabel(tr('dialog.lbl_angle_rotation', LBL_ANGLE_ROTATION), self)
        self.edit_angle = FormulaLineEdit(self, scope="animation")
        self.edit_angle.setPlaceholderText(
            tr("formula.placeholder_num_or_formula", example="45, theta(t)..."))
        # 0.8.7: roi o (Enter/Tab/click cho khac) ma dang la SO thuan -> viet
        # lại thanh goc tuong duong gon hon (9999999999 -> 279). Cong thuc giu nguyen.
        # Bo gan dung chung `install_angle_wrap` cho moi o goc trong app.
        install_angle_wrap(self.edit_angle, lambda: self.rad_deg.isChecked())
        grid.addWidget(lbl_rot, 0, 0)
        grid.addWidget(self.edit_angle, 0, 1)
        lay.addLayout(grid)

        # Đơn vị đo (° / rad) — đổi đơn vị thì quy đổi luôn số đang hiện.
        unit_row = QWidget(self)
        h_unit = QHBoxLayout(unit_row)
        h_unit.setContentsMargins(0, 0, 0, 0)
        h_unit.setSpacing(16)
        h_unit.addWidget(QLabel(tr('dialog.grp_scale_unit', LBL_SCALE_UNIT), unit_row))
        self.unit_group = QButtonGroup(self)
        self.rad_deg = QRadioButton(tr('dialog.degrees', LBL_DEGREES), unit_row)
        self.rad_deg.setChecked(True)
        self.rad_rad = QRadioButton(tr('dialog.radians', LBL_RADIANS), unit_row)
        self.unit_group.addButton(self.rad_deg, 0)
        self.unit_group.addButton(self.rad_rad, 1)
        self.rad_deg.toggled.connect(self._on_unit_toggled)
        h_unit.addWidget(self.rad_deg)
        h_unit.addWidget(self.rad_rad)
        h_unit.addStretch()
        lay.addWidget(unit_row)

        # Góc xiên (shear) — widget rời, chủ sở hữu tự gắn vào (mục Advanced).
        self.shear_row = None
        self.edit_shear = None
        if with_shear:
            # Một tầng QVBox bọc ngoài hàng ngang là CÓ CHỦ ĐÍCH: khung kiểm tra
            # tại chỗ chèn nhãn lỗi vào layout con của widget chứa ô nhập, và bỏ
            # qua widget mà chính nó đã mang QHBoxLayout (không có chỗ chèn) —
            # thiếu tầng này thì ô góc xiên mất hẳn nhãn lỗi dưới ô.
            self.shear_row = QWidget()
            v_shear = QVBoxLayout(self.shear_row)
            v_shear.setContentsMargins(0, 0, 0, 0)
            v_shear.setSpacing(2)
            h_shear = QHBoxLayout()
            h_shear.setContentsMargins(0, 0, 0, 0)
            h_shear.setSpacing(10)
            lbl_shear = QLabel(tr('dialog.lbl_angle_shear', LBL_ANGLE_SHEAR),
                               self.shear_row)
            h_shear.addWidget(lbl_shear)
            self.edit_shear = FormulaLineEdit(self.shear_row, scope="animation")
            self.edit_shear.setPlaceholderText(
                tr("formula.placeholder_num_or_formula", example="0, shear(t)..."))
            # 0.8.7: quy số hiển thị về đúng giá trị widget đang áp
            # (widget.set_shear_deg cũng gói (-90,90] + kẹp ±80 — giữ đồng bộ 1-1).
            self.edit_shear.editingFinished.connect(self._normalize_shear_display)
            # Nhãn gợi ý cho hộp Save Guard (ngoài QFormLayout nên không tự đọc được).
            self.edit_shear._field_label_text = lbl_shear.text()
            h_shear.addWidget(self.edit_shear)
            v_shear.addLayout(h_shear)

    def _normalize_shear_display(self):
        """0.8.7: góc xiên là SỐ thuần -> hiện đúng giá trị widget áp dụng,
        gọi cùng hàm gói góc `wrap_shear_deg` với widget.set_shear_deg nên số
        trong ô và hình nghiêng trên canvas KHÔNG BAO GIỜ cũng khớp nhau."""
        try:
            val = float(self.edit_shear.text().strip().replace(",", "."))
        except ValueError:
            return
        self.edit_shear.setText(format_number(wrap_shear_deg(val)))

    def _on_unit_toggled(self, checked: bool):
        """Chuyển đổi hiển thị giữa Độ và Radian (giữ nguyên nếu là công thức)."""
        to_deg = self.rad_deg.isChecked()
        if to_deg == (not self.angle_is_rad):
            return  # Không đổi
        text = self.edit_angle.text().strip()
        try:
            val = float(text)
            new_val = math.degrees(val) if to_deg else math.radians(val)
            self.edit_angle.setText(
                f"{new_val:.2f}" if not new_val.is_integer() else str(int(new_val)))
        except ValueError:
            pass  # công thức -> giữ nguyên
        self.angle_is_rad = not to_deg

    def set_allowed_variables(self, exported_vars, all_vars=None):
        self.edit_angle.set_allowed_variables(exported_vars, model_variables=all_vars)
        if self.edit_shear is not None:
            self.edit_shear.set_allowed_variables(exported_vars, model_variables=all_vars)

    def load(self, model: WidgetModel):
        """Nạp góc xoay (term hoặc số, model lưu radian) và góc xiên."""
        angleterm = model.get_string(ATTR_TERM_ANGLE, "")
        self._loaded_angle_rad = float(model.get_double(ATTR_ANGLE, 0.0))
        if angleterm:
            self.edit_angle.setText(angleterm)
        else:
            angle_rad = self._loaded_angle_rad
            if self.rad_deg.isChecked():
                angle_deg = math.degrees(angle_rad)
                self.edit_angle.setText(
                    f"{angle_deg:.1f}" if not angle_deg.is_integer() else str(int(angle_deg)))
            else:
                self.edit_angle.setText(f"{angle_rad:.3f}")
        self._loaded_angle_text = self.edit_angle.text().strip()
        self._loaded_angle_is_deg = self.rad_deg.isChecked()

        if self.edit_shear is not None:
            shearterm = model.get_string(ATTR_TERM_SHEAR_ANGLE, "")
            if shearterm:
                self.edit_shear.setText(shearterm)
            else:
                self.edit_shear.setText(str(model.get_double(ATTR_SHEAR_ANGLE, 0.0)))

    def save(self, model: WidgetModel):
        """Lưu góc (quy về radian) và góc xiên."""
        ta = self.edit_angle.text().strip()
        try:
            val = float(ta)
            if (ta == getattr(self, "_loaded_angle_text", None)
                    and self.rad_deg.isChecked() == getattr(self, "_loaded_angle_is_deg", None)
                    and hasattr(self, "_loaded_angle_rad")):
                model.put(ATTR_ANGLE, self._loaded_angle_rad)
            else:
                model.put(ATTR_ANGLE, math.radians(val) if self.rad_deg.isChecked() else val)
            model.remove(ATTR_TERM_ANGLE)
        except ValueError:
            if ta:
                model.put(ATTR_TERM_ANGLE, ta)
            else:
                model.remove(ATTR_TERM_ANGLE)

        if self.edit_shear is None:
            return
        ts = self.edit_shear.text().strip()
        try:
            model.put(ATTR_SHEAR_ANGLE, float(ts))
            model.remove(ATTR_TERM_SHEAR_ANGLE)
        except ValueError:
            if ts:
                model.put(ATTR_TERM_SHEAR_ANGLE, ts)
            else:
                model.remove(ATTR_TERM_SHEAR_ANGLE)


class OrtSheet(PropertyDialogSheet):
    """
    Tab "Geometry": Position (X, Y + anchor) · Size (W, H) · Rotation (angle).
    Mục "Advanced" thu gọn chứa vị trí tương đối (Δ) và góc xiên.
    """
    def __init__(self, owner=None, title: Optional[str] = None, parent=None,
                 with_rotation: bool = True, with_shear: bool = True):
        super().__init__(
            owner=owner,
            title=title or tr('dialog.tab_geometry', TAB_GEOMETRY),
            parent=parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # Chặn vòng lặp khi đồng bộ Đơn giản -> xterm/yterm (ô công thức bị
        # ghi đè sẽ phát textChanged, không được quay lại ghi tiếp).
        self._syncing_simple = False

        # 1. Khung Vị trí (Position: X, Y + neo 3x3)
        box_loc = self.create_sub_panel(tr('dialog.grp_position', GRP_POSITION))
        grid_loc = QGridLayout(box_loc)
        grid_loc.setContentsMargins(12, 16, 12, 12)
        grid_loc.setHorizontalSpacing(10)
        grid_loc.setVerticalSpacing(8)

        # Hàng 0: cách nhập (0.7.17). Hai trang bên dưới cùng ghi vào cặp
        # xterm/yterm nên file .pap không đổi định dạng.
        grid_loc.addWidget(self._build_mode_row(box_loc), 0, 0, 1, 3)

        # Hai trang nhập chồng nhau: Công thức (như JPAKMA) | Đơn giản
        # (chọn vật + điểm neo + khoảng dời).
        self._input_stack = QStackedWidget(box_loc)
        self._formula_page = QWidget(self._input_stack)
        grid_f = QGridLayout(self._formula_page)
        grid_f.setContentsMargins(0, 0, 0, 0)
        grid_f.setHorizontalSpacing(10)
        grid_f.setVerticalSpacing(8)

        lbl_x = QLabel(tr('dialog.coord_x', LBL_COORD_X), self._formula_page)
        self.edit_x = FormulaLineEdit(self._formula_page, scope="animation")
        self.edit_x.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="100, x(t)..."))
        self.res_x = QLabel("", self._formula_page)
        self.res_x.setObjectName("formulaResultLabel")
        grid_f.addWidget(lbl_x, 0, 0)
        grid_f.addWidget(self.edit_x, 0, 1)
        grid_f.addWidget(self.res_x, 0, 2)

        lbl_y = QLabel(tr('dialog.coord_y', LBL_COORD_Y), self._formula_page)
        self.edit_y = FormulaLineEdit(self._formula_page, scope="animation")
        self.edit_y.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="150, y(t)..."))
        self.res_y = QLabel("", self._formula_page)
        self.res_y.setObjectName("formulaResultLabel")
        grid_f.addWidget(lbl_y, 1, 0)
        grid_f.addWidget(self.edit_y, 1, 1)
        grid_f.addWidget(self.res_y, 1, 2)

        self._simple_page = SimpleLocationPanel(self._input_stack)
        self._simple_page.changed.connect(self._on_simple_changed)
        # Neo vi tri "Don gian": widget khoi (RectWidget) duoc them 2 neo goc
        # P1/P2 nhu PAKMA; cac widget khac giu 3 neo truc mac dinh.
        owner_widget = getattr(self.owner, "widget", None) if self.owner else None
        self._simple_page.set_anchors(
            bool(getattr(owner_widget, "uses_corner_location_anchors", False)))
        self._input_stack.addWidget(self._formula_page)
        self._input_stack.addWidget(self._simple_page)
        grid_loc.addWidget(self._input_stack, 1, 0, 2, 3)

        # --- Self-anchor picker (F): luoi 3x3 = chon DIEM CUA CHINH widget
        # (vhat khoi) ma gia tri X/Y o ben trai tro toi. Mac dinh 'center'
        # (dam bao file cu + hanh vi JPAKMA khong doi). 9 diem sinh tu
        # tu-vung BLOCK_ANCHORS cua @o: ghep X{left,center,right} x Y{top,center,bottom}.
        self._anchor_buttons = {}
        # Diem neo rieng cua widget nam ngoai luoi (vd p0/p1/p2/apex cua tam giac).
        self._custom_self_anchor = None
        self._anchor_panel = QWidget(box_loc)
        self._anchor_grid = QGridLayout(self._anchor_panel)
        self._anchor_grid.setContentsMargins(0, 0, 0, 0)
        self._anchor_grid.setHorizontalSpacing(2)
        self._anchor_grid.setVerticalSpacing(2)
        # Bo nut mac dinh (9 diem hop bao); se dung lai theo tung hinh khi mo
        # Properties (tam giac: 3 dinh + tam; oval: tam + 4 diem giua canh).
        self._rebuild_anchor_buttons(self._default_anchor_layout())
        # Gom nhan + luoi 3x3 thanh MOT khoi gon (nhan nam ngay tren luoi, khong
        # bi roi ra giua hang X va hang Y nua), can trai o ben phai nhap lieu.
        self._lbl_anchor = QLabel(tr('dialog.anchor', LBL_ANCHOR))
        self._lbl_anchor.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self._anchor_box = QWidget(box_loc)
        _abox = QVBoxLayout(self._anchor_box)
        _abox.setContentsMargins(0, 0, 0, 0)
        _abox.setSpacing(3)
        _abox.addWidget(self._lbl_anchor)
        _abox.addWidget(self._anchor_panel, 0, Qt.AlignmentFlag.AlignHCenter)
        grid_loc.addWidget(self._anchor_box, 1, 3, 2, 1,
                           Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)

        # --- Che do Delta (vi tri tuong doi): X/Y = DO DOI so voi goc (X0, Y0) ---
        # Mac dinh TAT -> hanh vi JPAKMA cu (toa do tuyet doi). Khi bat, x0/y0
        # tu dien bang vi tri neo hien tai -> do doi 0 = vat dung yen tai cho.
        self.chk_delta = QCheckBox(tr("dialog.pos_relative", "Vị trí tương đối (Δ)"), box_loc)
        self.chk_delta.setToolTip(tr(
            "dialog.pos_relative_tip",
            "Bật: công thức X/Y là độ dời so với gốc X₀/Y₀, "
            "vật không còn nhảy khỏi vị trí thiết kế khi bắt đầu chạy."))
        self.chk_delta.toggled.connect(self._on_delta_toggled)

        self.edit_x0 = QLineEdit(box_loc)
        self.edit_y0 = QLineEdit(box_loc)
        for _edit0 in (self.edit_x0, self.edit_y0):
            _edit0.setFixedWidth(72)
            # Validator regex (khong phu thuoc locale): QDoubleValidator se nuot "."
            _edit0.setValidator(make_number_validator(_edit0, "float"))
            _edit0.setEnabled(False)
            _edit0.setPlaceholderText("0")
            _edit0.textEdited.connect(self._live_preview_location)

        self._rel_row = QWidget(self)
        _rel_layout = QHBoxLayout(self._rel_row)
        _rel_layout.setContentsMargins(0, 0, 0, 0)
        _rel_layout.setSpacing(6)
        _rel_layout.addWidget(self.chk_delta)
        _rel_layout.addWidget(QLabel("X₀", self._rel_row))
        _rel_layout.addWidget(self.edit_x0)
        _rel_layout.addWidget(QLabel("Y₀", self._rel_row))
        _rel_layout.addWidget(self.edit_y0)
        _rel_layout.addStretch()
        # 0.7.6: KHONG con nam trong nhom Position — chuyen xuong muc
        # "Advanced" (thu gon) o cuoi sheet.

        layout.addWidget(box_loc)

        # 2. Khung Kích thước (Size: Width, Height)
        box_dim = self.create_sub_panel(tr('dialog.size', LBL_SIZE))
        grid_dim = QGridLayout(box_dim)
        grid_dim.setContentsMargins(12, 16, 12, 12)
        grid_dim.setHorizontalSpacing(10)
        grid_dim.setVerticalSpacing(8)

        lbl_w = QLabel(tr('dialog.width', LBL_WIDTH), box_dim)
        self.edit_w = FormulaLineEdit(box_dim, scope="animation")
        self.edit_w.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="60, w(t)..."))
        self.res_w = QLabel("", box_dim)
        self.res_w.setObjectName("formulaResultLabel")
        grid_dim.addWidget(lbl_w, 0, 0)
        grid_dim.addWidget(self.edit_w, 0, 1)
        grid_dim.addWidget(self.res_w, 0, 2)

        lbl_h = QLabel(tr('dialog.height', LBL_HEIGHT), box_dim)
        self.edit_h = FormulaLineEdit(box_dim, scope="animation")
        self.edit_h.setPlaceholderText(tr("formula.placeholder_num_or_formula", example="40, h(t)..."))
        self.res_h = QLabel("", box_dim)
        self.res_h.setObjectName("formulaResultLabel")
        grid_dim.addWidget(lbl_h, 1, 0)
        grid_dim.addWidget(self.edit_h, 1, 1)
        grid_dim.addWidget(self.res_h, 1, 2)

        layout.addWidget(box_dim)

        # 3. Khung Góc xoay (Rotation: angle + deg/rad) — gop tu tab Angle cu
        self.angles = None
        if with_rotation:
            box_rot = self.create_sub_panel(tr('dialog.grp_rotation', GRP_ROTATION))
            v_rot = QVBoxLayout(box_rot)
            v_rot.setContentsMargins(12, 16, 12, 12)
            self.angles = AngleControls(box_rot, with_shear=with_shear)
            v_rot.addWidget(self.angles)
            layout.addWidget(box_rot)

        # 4. Muc "Advanced" (thu gon): vi tri tuong doi (Δ) + goc xien.
        #    Chi hien khi nguoi dung mo ra -> giao dien mac dinh gon, dung
        #    trong tam Position/Size/Rotation; backend giu nguyen hoan toan.
        self._adv_panel = QWidget(self)
        _adv_v = QVBoxLayout(self._adv_panel)
        _adv_v.setContentsMargins(0, 0, 0, 0)
        _adv_v.setSpacing(8)
        _adv_v.addWidget(self._rel_row)
        if self.angles is not None and self.angles.shear_row is not None:
            _adv_v.addWidget(self.angles.shear_row)
        _adv_v.addWidget(QLabel(tr(
            "dialog.advanced_tip",
            "Relative position (Δ) and shear angle — rarely needed, hidden by default."),
            self._adv_panel))

        self.btn_advanced = QToolButton(self)
        self.btn_advanced.setCheckable(True)
        self.btn_advanced.setChecked(False)
        self.btn_advanced.setArrowType(Qt.ArrowType.RightArrow)
        self.btn_advanced.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.btn_advanced.setText(tr('dialog.grp_advanced', GRP_ADVANCED))
        self.btn_advanced.setAutoRaise(True)
        self.btn_advanced.clicked.connect(self._on_advanced_toggled)

        layout.addWidget(self.btn_advanced)
        self._adv_panel.setVisible(False)
        layout.addWidget(self._adv_panel)
        layout.addStretch()

        # Đăng ký các ô nhập liệu vào PropertyDialogSheet để hỗ trợ Input Assistant & Save Guard
        self.register_input_target(self.edit_x)
        self.register_input_target(self.edit_y)
        self.register_input_target(self.edit_w)
        self.register_input_target(self.edit_h)
        if self.angles is not None:
            self.register_input_target(self.angles.edit_angle)
            if self.angles.edit_shear is not None:
                self.register_input_target(self.angles.edit_shear)

        # Xem trước SỐNG: khi một ô Location được định vị hợp lệ (đã validate xong),
        # dời ngay widget trên Canvas tới vị trí biểu thức trỏ tới (không cần bấm OK).
        self.edit_x.validation_changed.connect(self._live_preview_location)
        self.edit_y.validation_changed.connect(self._live_preview_location)

        # Nhan ket qua 3 trang thai (Part D): hien gia tri DETERMINED / bao
        # chua xac dinh khi UNDETERMINED, cap nhat qua validation_changed.
        self.edit_x.set_result_label(self.res_x)
        self.edit_y.set_result_label(self.res_y)
        self.edit_w.set_result_label(self.res_w)
        self.edit_h.set_result_label(self.res_h)

    @staticmethod
    def _anchor_offset_scene(widget, anchor: str, w: float, h: float):
        """Vector độ lệch trên Scene từ tâm (x + w/2, y + h/2) tới điểm neo `anchor`.
        Dùng chung cho load_properties, save_properties và _on_anchor_button_clicked
        để custom triangle / widget xoay không bao giờ bị lệch vị trí khi đóng/mở."""
        u, v = SELF_ANCHOR_GRID.get(anchor, (0.5, 0.5))
        if widget is not None and hasattr(widget, "self_anchor_scene_offset") and not (
            hasattr(widget, "p_from") and hasattr(widget, "p_to")
        ):
            try:
                off = widget.self_anchor_scene_offset(anchor)
                return float(off.x()), float(off.y())
            except Exception:
                pass
        return (u - 0.5) * w, (v - 0.5) * h

    def _resolve_owner_widget(self):
        """Widget đang sửa: ưu tiên `owner.widget`; nếu thiếu (dialog dựng không
        kèm widget/view) thì tra theo `model` trên scene. Tránh phụ thuộc ngầm
        khiến thao tác neo/preview im lặng không làm gì."""
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        if widget is not None:
            return widget
        scene = self._resolve_scene_for_owner()
        model = getattr(self, "model", None)
        if scene is not None and model is not None:
            for item in scene.items():
                if getattr(item, "model", None) is model:
                    return item
        return None

    def _live_preview_location(self, *args):
        """Cầu nối cho tín hiệu `validation_changed` của các ô nhập (không force)."""
        self._preview_location(force=False)

    def _preview_location(self, force: bool = False):
        """Xem trước SỐNG vị trí của điểm neo từ văn bản đang gõ (chưa lưu).

        Bôi trơn qua validation_changed của FormulaLineEdit (đã debounce + chặn
        khi cú pháp sai). Widget khối mới áp dụng; các loại khác bỏ qua.
        Khi bật chế độ Delta, gốc (X0, Y0) được cộng thêm vào độ dời.

        force=False: bỏ qua khi trạng thái trùng `_loaded_state` — tránh dời vật
        ngay lúc mở dialog (setText phát validation). force=True: luôn áp, dùng
        khi người dùng CHỦ ĐỘNG đổi điểm neo.

        0.8.11: ô Y hiển thị theo quy ước vật lý Y-hướng-lên — trước khi đưa
        cho widget (vẫn tính theo scene) phải lật lại: số thuần thì đổi dấu,
        công thức giữ nguyên vì engine đánh giá trực tiếp theo hệ scene.
        """
        st = getattr(self, "_loaded_state", None)
        if st is not None and not force:
            if (self.edit_x.text().strip() == st.get("x")
                    and self.edit_y.text().strip() == st.get("y")
                    and self.edit_x0.text().strip() == st.get("x0")
                    and self.edit_y0.text().strip() == st.get("y0")
                    and self._delta_enabled() == st.get("rel")
                    and self._selected_anchor() == st.get("anchor")):
                return
        widget = self._resolve_owner_widget()
        if widget is None or not hasattr(widget, "preview_location_from_text"):
            return
        base_x = base_y = 0.0
        if self._delta_enabled():
            base_x = self._parse_float(self.edit_x0.text(), 0.0)
            base_y = y_user_to_scene(self._parse_float(self.edit_y0.text(), 0.0))
        widget.preview_location_from_text(self.edit_x.text(), self.edit_y.text(),
                                          anchor_name=self._selected_anchor(),
                                          base_x=base_x, base_y=base_y)

    def _on_anchor_button_clicked(self):
        """Bấm một điểm neo trong lưới 3x3: GIỮ NGUYÊN giá trị X/Y và DỜI vật để
        điểm neo (đối diện qua tâm) rơi đúng giá trị toạ độ đó.

        Nhờ đổi dấu vector lệch neo trong `Widget._apply_anchor_position`, vật dịch
        CÙNG hướng với nút: ấn `top` -> đi LÊN, `bottom` -> đi XUỐNG, `left` ->
        sang TRÁI, `right` -> sang PHẢI; ấn `center` -> quay về vị trí giữa; ấn
        lặp cùng một nút -> lần 2 không dịch (vì neo đã ghim đúng toạ độ).

        Áp cho cả số thuần lẫn công thức; KHÔNG ghi lại X/Y. Model chỉ đổi khi bấm
        OK (live preview không ghi), nên Cancel khôi phục nguyên vị trí.
        """
        # Nguoi dung chu dong chon nut luoi -> bo neo rieng (p0/p1/p2/apex) neu co.
        self._custom_self_anchor = None
        new_anchor = self._selected_anchor()
        self._preview_location(force=True)
        if getattr(self, "_loaded_state", None) is not None:
            self._loaded_state["anchor"] = new_anchor

    def _delta_enabled(self) -> bool:
        """Che do vi tri tuong doi (Delta) co dang bat khong."""
        return getattr(self, "chk_delta", None) is not None and self.chk_delta.isChecked()

    @staticmethod
    def _parse_float(text, fallback: float = 0.0) -> float:
        """Doc so tu o nhap (chap nhan dau phay thap phan), loi -> fallback."""
        try:
            return float(str(text).strip().replace(",", "."))
        except (TypeError, ValueError):
            return fallback

    def _design_anchor_pos(self) -> tuple:
        """Vi tri DIEM NEO hien tai cua widget tren workspace (mac dinh cho X0/Y0)."""
        widget = self._resolve_owner_widget()
        if widget is None or not hasattr(widget, "self_anchor_local_point"):
            return 0.0, 0.0
        try:
            pt = widget.mapToScene(widget.self_anchor_local_point(self._selected_anchor()))
            return float(pt.x()), float(pt.y())
        except Exception:
            return 0.0, 0.0

    def _on_delta_toggled(self, checked: bool):
        """Bat/tat che do Delta: mo khoa o goc va tu dien goc ban dau."""
        self.edit_x0.setEnabled(checked)
        self.edit_y0.setEnabled(checked)
        if checked:
            base_x, base_y = self._design_anchor_pos()
            if not self.edit_x0.text().strip():
                self.edit_x0.setText(self._fmt(base_x))
            if not self.edit_y0.text().strip():
                # 0.8.11: ô Y₀ hiển thị Y-hướng-lên -> lật từ scene sang user.
                self.edit_y0.setText(self._fmt(y_scene_to_user(base_y)))
        self._live_preview_location()

    def _on_advanced_toggled(self, checked: bool):
        """Mo/dong muc "Advanced" va doi mui ten chi huong."""
        self._adv_panel.setVisible(checked)
        self.btn_advanced.setArrowType(
            Qt.ArrowType.DownArrow if checked else Qt.ArrowType.RightArrow)

    def reveal_advanced(self):
        """Mo san muc Advanced (vd khi nguoi dung bam 'Edit angle/shear')."""
        self.btn_advanced.setChecked(True)
        self._on_advanced_toggled(True)

    def focus_angle(self) -> bool:
        """Dua con tro vao o goc xoay (dung cho action 'Rotate/Angle...')."""
        if self.angles is None:
            return False
        self.angles.edit_angle.setFocus()
        self.angles.edit_angle.selectAll()
        return True

    def focus_shear(self) -> bool:
        """Mo muc Advanced + dua con tro vao o goc xien (action 'Shear...')."""
        self.reveal_advanced()
        if self.angles is None or self.angles.edit_shear is None:
            return False
        self.angles.edit_shear.setFocus()
        self.angles.edit_shear.selectAll()
        return True

    # ---------------------------------------- cách nhập vị trí (0.7.17)
    def current_input_mode(self) -> str:
        """Chế độ nhập đang hiển thị: LOCATION_MODE_SIMPLE | LOCATION_MODE_FORMULA."""
        return (LOCATION_MODE_SIMPLE if self.btn_mode_simple.isChecked()
                else LOCATION_MODE_FORMULA)

    def set_input_mode(self, mode: str, show_hint: bool = True) -> bool:
        """Đổi cách nhập X/Y.

        Sang Công thức luôn được. Sang Đơn giản chỉ được khi công thức hiện
        tại rút gọn được (mỗi trục là một số, hoặc một vật + khoảng dời);
        nếu không thì giữ nguyên Công thức - KHÔNG tự sửa công thức người
        dùng đã gõ - và (tùy chọn) báo một dòng nhắc.
        """
        if mode == LOCATION_MODE_FORMULA:
            self.btn_mode_formula.setChecked(True)
            self.lbl_mode_hint.setText("")
            self._input_stack.setCurrentWidget(self._formula_page)
            return True

        names = self._object_names()
        exported_vars = self.get_exported_variables() if hasattr(self, "get_exported_variables") else []
        all_vars = self.get_all_model_variables() if hasattr(self, "get_all_model_variables") else []
        known_vars = list(dict.fromkeys(list(exported_vars or []) + list(all_vars or [])))
        self._syncing_simple = True
        try:
            self._simple_page.set_objects(names)
            self._simple_page.set_variables(known_vars)
            converted = self._simple_page.set_terms(
                self.edit_x.text(), self.edit_y.text(), names, known_vars=known_vars)
        finally:
            self._syncing_simple = False

        if not converted:
            if show_hint:
                self.lbl_mode_hint.setText(
                    tr('dialog.location_reduce_hint', LBL_LOCATION_REDUCE_HINT))
            self.btn_mode_formula.setChecked(True)
            self._input_stack.setCurrentWidget(self._formula_page)
            return False

        self.btn_mode_simple.setChecked(True)
        self.lbl_mode_hint.setText("")
        self._input_stack.setCurrentWidget(self._simple_page)
        return True

    def _build_mode_row(self, parent) -> QWidget:
        """Hàng chọn cách nhập đặt phía trên hai ô X/Y."""
        row = QWidget(parent)
        lay = QHBoxLayout(row)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        lbl = QLabel(tr('dialog.location_input_mode', LBL_INPUT_MODE), row)
        lbl.setStyleSheet("color:#475569;")
        lay.addWidget(lbl)

        self._mode_group = QButtonGroup(self)
        self.btn_mode_simple = self._mode_button(
            tr('dialog.location_mode_simple', LBL_MODE_SIMPLE), row)
        self.btn_mode_formula = self._mode_button(
            tr('dialog.location_mode_formula', LBL_MODE_FORMULA), row)
        self._mode_group.addButton(self.btn_mode_simple)
        self._mode_group.addButton(self.btn_mode_formula)
        # Trang mặc định của QStackedWidget là Công thức -> nút cũng vậy.
        self.btn_mode_formula.setChecked(True)
        self.btn_mode_simple.clicked.connect(
            lambda: self.set_input_mode(LOCATION_MODE_SIMPLE))
        self.btn_mode_formula.clicked.connect(
            lambda: self.set_input_mode(LOCATION_MODE_FORMULA))
        lay.addWidget(self.btn_mode_simple)
        lay.addWidget(self.btn_mode_formula)

        self.lbl_mode_hint = QLabel("", row)
        self.lbl_mode_hint.setStyleSheet(scale_css_font_sizes("color:#B45309;font-size:11px;"))
        self.lbl_mode_hint.setWordWrap(True)
        lay.addWidget(self.lbl_mode_hint, 1)
        return row

    @staticmethod
    def _mode_button(text: str, parent) -> QToolButton:
        """Nút chọn cách nhập dạng viên thuốc, cùng họ màu với lưới neo 3x3."""
        btn = QToolButton(parent)
        btn.setText(text)
        btn.setCheckable(True)
        btn.setAutoExclusive(True)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet(
            "QToolButton{border:1px solid #CBD5E1;background:#F8FAFC;"
            "border-radius:4px;padding:3px 12px;color:#0F172A;}"
            "QToolButton:hover{background:#E2E8F0;}"
            "QToolButton:checked{background:#2563EB;"
            "border:1px solid #1D4ED8;color:#FFFFFF;}")
        return btn

    def _on_simple_changed(self):
        """Chế độ Đơn giản vừa đổi -> ghi ngay chuỗi công thức vào xterm/yterm."""
        if self._syncing_simple:
            return
        self._syncing_simple = True
        try:
            self.edit_x.setText(self._simple_page.term_x())
            self.edit_y.setText(self._simple_page.term_y())
        finally:
            self._syncing_simple = False

    def _sync_mode_from_terms(self):
        """Chọn chế độ hiển thị theo dữ liệu vừa nạp (mở hộp thoại: không báo lỗi)."""
        if not self.set_input_mode(LOCATION_MODE_SIMPLE, show_hint=False):
            self.set_input_mode(LOCATION_MODE_FORMULA)

    def _object_names(self) -> list:
        """Tên các vật có thể bám theo: vật khối cùng scene, trừ chính nó.

        Bỏ vật 2 điểm mút (mũi tên/vector/lò xo/thanh) vì chúng không định
        vị bằng OrtSheet - cùng bộ lọc với bảng chống vòng tham chiếu.
        """
        scene = self._resolve_scene_for_owner()
        if scene is None:
            return []
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None

        own_name = (getattr(widget, "name", "") or "").strip().lower()
        names = set()
        for item in scene_index.name_index(scene).values():
            if item is widget:
                continue
            if (getattr(item, "_is_handle", False)
                    or getattr(item, "_is_modifier", False)):
                continue
            if hasattr(item, "p_from") and hasattr(item, "p_to"):
                continue
            name = (getattr(item, "name", "")
                    or getattr(getattr(item, "model", None), "name", "") or "").strip()
            if name and name.lower() != own_name:
                names.add(name)
        return sorted(names, key=str.lower)

    def _selected_anchor(self) -> str:
        """Ten diem neo dang duoc chon: nut luoi 3x3 dang bat, neu khong co thi
        diem neo rieng cua widget (vd dinh tam giac p0/p1/p2/apex), cuoi cung
        fallback center."""
        for nm, btn in getattr(self, "_anchor_buttons", {}).items():
            if btn.isChecked():
                return nm
        return getattr(self, "_custom_self_anchor", None) or SELF_ANCHOR_DEFAULT

    @staticmethod
    def _anchor_applies(widget) -> bool:
        """Khoi chon diem neo (self-anchor) co hien cho widget nay khong.

        - Widget 2 diem mut (co p_from/p_to): khong dung OrtSheet -> an.
        - Widget khai bao `uses_self_anchor = False` (vd PolygonWidget): an,
          X/Y luon tinh theo TAM (mac dinh)."""
        if widget is None:
            return True
        if hasattr(widget, "p_from") and hasattr(widget, "p_to"):
            return False
        return bool(getattr(widget, "uses_self_anchor", True))

    @staticmethod
    def _valid_anchors_for(widget) -> tuple:
        """Tap diem neo hop le do chinh widget khai bao (valid_self_anchors);
        khong co widget -> 9 diem luoi SELF_ANCHOR_GRID."""
        fn = getattr(widget, "valid_self_anchors", None)
        if callable(fn):
            try:
                return tuple(fn())
            except Exception:
                pass
        return tuple(SELF_ANCHOR_GRID.keys())

    @staticmethod
    def _default_anchor_layout() -> tuple:
        """Luoi 3x3 day du (9 diem hop bao) - mac dinh cho hinh chu nhat/hop."""
        return (
            ("topleft", 0, 0), ("top", 0, 1), ("topright", 0, 2),
            ("left", 1, 0), ("center", 1, 1), ("right", 1, 2),
            ("bottomleft", 2, 0), ("bottom", 2, 1), ("bottomright", 2, 2),
        )

    def _anchor_layout_for(self, widget) -> tuple:
        """Bo nut chon diem neo theo tung hinh do widget khai bao
        (`anchor_picker_layout`); thieu thi dung luoi 3x3 mac dinh."""
        fn = getattr(widget, "anchor_picker_layout", None)
        if callable(fn):
            try:
                items = tuple(fn())
                if items:
                    return items
            except Exception:
                pass
        return self._default_anchor_layout()

    def _rebuild_anchor_buttons(self, items):
        """Dung lai bo nut chon diem neo tu danh sach (ten, hang, cot)."""
        grid = getattr(self, "_anchor_grid", None)
        if grid is not None:
            while grid.count():
                child = grid.takeAt(0)
                wdg = child.widget()
                if wdg is not None:
                    wdg.setParent(None)
                    wdg.deleteLater()
        self._anchor_buttons = {}
        for name, row, col in items:
            btn = QToolButton(self._anchor_panel)
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.setFixedSize(17, 17)
            btn.setToolTip(name)
            btn.setStyleSheet(
                "QToolButton{border:1px solid #CBD5E1;background:#F8FAFC;"
                "border-radius:3px;}"
                "QToolButton:hover{background:#E2E8F0;}"
                "QToolButton:checked{background:#2563EB;border:1px solid #1D4ED8;}"
            )
            btn.clicked.connect(self._on_anchor_button_clicked)
            self._anchor_grid.addWidget(btn, row, col)
            self._anchor_buttons[name] = btn
        default = SELF_ANCHOR_DEFAULT if SELF_ANCHOR_DEFAULT in self._anchor_buttons \
            else next(iter(self._anchor_buttons), None)
        if default is not None:
            self._anchor_buttons[default].setChecked(True)

    def _set_selected_anchor(self, anchor: str):
        """Dat diem neo dang chon. Diem thuoc luoi 3x3 -> bat nut tuong ung;
        diem rieng cua widget (ngoai luoi) -> bo chon ca 9 nut va giu ten neo
        de luu lai nguyen ven khi bam OK."""
        buttons = getattr(self, "_anchor_buttons", {})
        if anchor in buttons:
            self._custom_self_anchor = None
            buttons[anchor].setChecked(True)
            return
        self._custom_self_anchor = anchor
        for btn in buttons.values():
            btn.setAutoExclusive(False)
            btn.setChecked(False)
            btn.setAutoExclusive(True)

    def _set_anchor_visible(self, visible: bool):
        """An bo chon anchor cho doi tuong khong phai vhat khoi (du phong: OrtSheet
        chi gan cho vhat khoi, nhung widget 2 mut khong dung sheet nay)."""
        if getattr(self, "_anchor_box", None) is not None:
            self._anchor_box.setVisible(visible)
        else:
            if getattr(self, "_anchor_panel", None) is not None:
                self._anchor_panel.setVisible(visible)
            if getattr(self, "_lbl_anchor", None) is not None:
                self._lbl_anchor.setVisible(visible)

    def _location_terms(self) -> str:
        """Noi 4 term vi tri/kich thuoc HIEN TAI trong o nhap (pending, chua luu)."""
        return " ".join([self.edit_x.text(), self.edit_y.text(),
                         self.edit_w.text(), self.edit_h.text()])

    def _detect_location_cycle(self) -> Optional[list]:
        """G: dung do thi phthuoc term cua cac vhat khoi trong scene va kiem tra
        viec luu term cua widget dang sua co KHEP VONG cross-object (A<->B) khong.
        Tra duong di [A, B, A] neu co, nguoc lai None. Gia tri so va ty-quy
        (A->A, do normalize_self_refs dong bang) khong bi tinh la vong."""
        owner = self.get_owner()
        widget = getattr(owner, "widget", None) if owner else None
        if widget is None:
            return None
        scene = self._resolve_scene_for_owner()
        if scene is None:
            return None
        from gui.widget.widget import Widget
        my_name = (getattr(widget, "name", "")
                   or getattr(getattr(widget, "model", None), "name", "") or "").strip().lower()
        if not my_name:
            return None
        names, nodes = set(), {}
        for it in scene.items():
            if not isinstance(it, Widget):
                continue
            if getattr(it, "_is_handle", False) or getattr(it, "_is_modifier", False):
                continue
            if hasattr(it, "p_from") and hasattr(it, "p_to"):
                continue  # widget 2 diem mut: khong dinh vi tri bang OrtSheet
            if not (hasattr(it, "model") and it.model):
                continue
            nm = (getattr(it, "name", "") or getattr(it.model, "name", "") or "").strip().lower()
            if not nm:
                continue
            names.add(nm)
            if it is widget:
                nodes[nm] = self._location_terms()  # van ban dang go (pending)
            else:
                nodes[nm] = " ".join(str(it.model.get_string(k, "") or "") for k in
                                     (ATTR_TERM_X, ATTR_TERM_Y, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT))
        names.add(my_name)
        nodes[my_name] = self._location_terms()  # bao dam dung term dang so
        edges = {}
        for nm, text in nodes.items():
            edges[nm] = extract_refs(text, names) - {nm}  # loai ty-quy (normalize xu ly)
        return find_cycle(edges, my_name)

    def validate_all_inputs(self):
        """Mo rong Save Guard: ngoai cu phap tung o, con chan VONG tham chieu vi
        tri cross-object (G). Neu khep vong -> bao loi + tu choi luu (kieu Excel)."""
        ok, wid, msg = super().validate_all_inputs()
        if not ok:
            return ok, wid, msg
        cycle = self._detect_location_cycle()
        if cycle:
            path = " -> ".join(cycle)
            return False, self.edit_x, tr(
                'dialog.cycle_ref',
                "Circular location reference: {path}. Two objects cannot both "
                "position each other.", path=path)
        return True, None, ""

    @staticmethod
    def _fmt(v: float) -> str:
        """Format so: bo du thua so 0 / dau . (100.0 -> '100', 2.5 -> '2.5')."""
        return format_number(v)

    def load_properties(self, model: WidgetModel):
        exported_vars = self.get_exported_variables()
        all_vars = self.get_all_model_variables()
        for edit in (self.edit_x, self.edit_y, self.edit_w, self.edit_h):
            edit.set_allowed_variables(exported_vars, model_variables=all_vars)
        if self.angles is not None:
            self.angles.set_allowed_variables(exported_vars, all_vars)

        # Model luu ATTR_X/Y = goc TREN-TRAI (dung dinh dang .pap cua Java), dong co
        # update_from_model quy tam = x + w/2. Nhung theo OrtSheet.java (JPAKMA), o
        # Location HIEN VA LAP THEO TAM (center): getCenterFromModel = (x + w/2,
        # y + h/2), save dung getMoveCenterCommand + getResizeCommand nen DOI CHIEU
        # DIEN RA QUANH TAM (giu tam co dinh). Ban porttruong day hien top-left ->
        # khi doi Width/Height thi tam DI DONG (hinh 'nhay vi tri'). Sua: hien TAM.
        w0 = float(model.get(ATTR_WIDTH, 50))
        h0 = float(model.get(ATTR_HEIGHT, 50))

        # F: diem neo dang luu (center = mac dinh = hanh vi cu). Ap vao cong
        # thuc quy doi top-left -> vi tri diem neo de Hien thi o Location.
        # Tap neo hop le lay tu chinh widget (tam giac co them p0/p1/p2/apex)
        # de neo ngoai luoi 3x3 khong bi ep ve center roi xoa khi luu.
        _owner = self.get_owner()
        _w = getattr(_owner, "widget", None) if _owner else None
        _anchor_applies = self._anchor_applies(_w)
        # Dung lai bo nut theo tung hinh: tam giac 4 nut (3 dinh + tam), oval 5 nut.
        self._rebuild_anchor_buttons(self._anchor_layout_for(_w))
        _anch = (model.get_string(ATTR_SELF_ANCHOR, "") or SELF_ANCHOR_DEFAULT).strip().lower()
        if not _anchor_applies or _anch not in self._valid_anchors_for(_w):
            _anch = SELF_ANCHOR_DEFAULT
        self._set_selected_anchor(_anch)
        # An bo chon anchor khi widget khong dung (2 diem mut / da giac).
        self._set_anchor_visible(_anchor_applies)

        # Vi tri DIEM NEO dang dat tren workspace: dung de HIEN THI va lam goc Delta.
        cx0 = float(model.get(ATTR_X, 0)) + 0.5 * w0
        cy0 = float(model.get(ATTR_Y, 0)) + 0.5 * h0
        off_x0, off_y0 = self._anchor_offset_scene(_w, _anch, w0, h0)
        # X/Y = điểm ĐỐI DIỆN điểm neo qua tâm (nút neo hành xử như bàn di chuyển:
        # ấn trên-trái -> vật đi lên-trái). center -> off=0 -> giữ nguyên như cũ.
        design_ax = cx0 - off_x0
        design_ay = cy0 - off_y0

        # Che do Delta (vi tri tuong doi): goc (X0, Y0) nam trong model, con hai o
        # X/Y chi hien DO DOI so voi goc -> khong bi "nhay" khi chay mo phong.
        rel = bool(model.get_int(ATTR_POS_RELATIVE, 0))
        base_x = self._parse_float(model.get(ATTR_BASE_X, design_ax), design_ax) if rel else 0.0
        base_y = self._parse_float(model.get(ATTR_BASE_Y, design_ay), design_ay) if rel else 0.0
        self.chk_delta.blockSignals(True)
        self.chk_delta.setChecked(rel)
        self.chk_delta.blockSignals(False)
        self.edit_x0.setEnabled(rel)
        self.edit_y0.setEnabled(rel)
        # X₀/Y₀ là tọa độ scene đã lật sang quy ước hiển thị (0.8.11): Y₀ dương
        # nghĩa là gốc nằm PHÍA TRÊN đỉnh trên-trái, ngược với trị lưu trong model.
        self.edit_x0.setText(self._fmt(base_x) if rel else "")
        self.edit_y0.setText(self._fmt(y_scene_to_user(base_y)) if rel else "")

        # Gia tri HIEN TAI tren workspace (diem neo + kich thuoc): dung lam phuong
        # an hien thi khi term UNDETERMINED (vd tham chieu vat da bi xoa).
        self.edit_x.set_current_value(design_ax - base_x if rel else design_ax)
        self.edit_y.set_current_value(
            y_scene_to_user(design_ay - base_y if rel else design_ay))
        self.edit_w.set_current_value(w0)
        self.edit_h.set_current_value(h0)

        # 1. Nap Toa do X (ANCHOR = center + off_x; center -> off_x=0 = cu)
        #    Delta -> o nhap hien DO DOI = vi tri neo - X0.
        xterm = model.get_string(ATTR_TERM_X, "")
        if xterm:
            self.edit_x.setText(xterm)
        else:
            self.edit_x.setText(self._fmt(design_ax - base_x if rel else design_ax))

        # 2. Nap Toa do Y (ANCHOR = center + off_y; center -> off_y=0 = cu)
        #    Toan bo bieu thuc yterm va so thuan deu thong nhat theo quy uoc
        #    Y-huong-len; neu khong co yterm thi doi toa do scene sang Y-len.
        yterm = model.get_string(ATTR_TERM_Y, "")
        if yterm:
            self.edit_y.setText(yterm)
        else:
            self.edit_y.setText(self._fmt(
                y_scene_to_user(design_ay - base_y if rel else design_ay)))

        # 3. Nạp Chiều rộng Width
        wterm = model.get_string(ATTR_TERM_WIDTH, "")
        if wterm:
            self.edit_w.setText(wterm)
        else:
            self.edit_w.setText(self._fmt(w0))

        # 4. Nạp Chiều cao Height
        hterm = model.get_string(ATTR_TERM_HEIGHT, "")
        if hterm:
            self.edit_h.setText(hterm)
        else:
            self.edit_h.setText(self._fmt(h0))

        # Ep moi tham chieu <chinh-no>.<token> (symbolic vong tron, vd o vi tri
        # cua rect tham chieu chinh width/height/neo cua no) ve HANG SO hien tai.
        for _edit in (self.edit_x, self.edit_y, self.edit_w, self.edit_h):
            _edit.normalize_self_refs()

        # Goc xoay + goc xien (truoc day thuoc tab Angle rieng)
        if self.angles is not None:
            self.angles.load(model)
            self.angles.edit_angle.normalize_self_refs()
            if self.angles.edit_shear is not None:
                self.angles.edit_shear.normalize_self_refs()

        self._loaded_state = {
            "x": self.edit_x.text().strip(),
            "y": self.edit_y.text().strip(),
            "w": self.edit_w.text().strip(),
            "h": self.edit_h.text().strip(),
            "x0": self.edit_x0.text().strip(),
            "y0": self.edit_y0.text().strip(),
            "rel": rel,
            "anchor": _anch,
            "raw_w": w0,
            "raw_h": h0,
            "raw_ax": design_ax if not xterm else None,
            "raw_ay": design_ay if not yterm else None,
            "raw_base_x": base_x,
            "raw_base_y": base_y,
        }

        # 0.7.17: chon cach HIEN THI theo du lieu vua nap. Neu model da luu
        # che do (ATTR_LOCATION_MODE) thi uu tien khoi phuc dung che do nguoi
        # dung da chon; file cu khong co key -> suy dien tu term nhu truoc.
        saved_mode = (model.get_string(ATTR_LOCATION_MODE, "") or "").strip().lower()
        if saved_mode == LOCATION_MODE_FORMULA:
            self.set_input_mode(LOCATION_MODE_FORMULA, show_hint=False)
        elif saved_mode == LOCATION_MODE_SIMPLE:
            if not self.set_input_mode(LOCATION_MODE_SIMPLE, show_hint=False):
                self.set_input_mode(LOCATION_MODE_FORMULA)
        else:
            self._sync_mode_from_terms()

    def save_properties(self, model: WidgetModel):
        # Chan term TU-THAM-CHIEU symbolic ve HANG SO truoc khi luu (parity
        # fusspunkt/endpunkt sheet): '<rect1>.width' trong Width cua rect1 la
        # vong tron -> khong giai duoc luc runtime/preview.
        for _edit in (self.edit_x, self.edit_y, self.edit_w, self.edit_h):
            _edit.normalize_self_refs()
        # Luu che do nhap dang chon (Simple/Formula) vao model de mo lai dung
        # che do; gia tri thuc thi van la xterm/yterm (khong doi .pap schema).
        model.put(ATTR_LOCATION_MODE, self.current_input_mode())
        if self.angles is not None:
            self.angles.edit_angle.normalize_self_refs()
            if self.angles.edit_shear is not None:
                self.angles.edit_shear.normalize_self_refs()
            self.angles.save(model)
        # F: luu diem neo (chi khi khac center de file cu / mac dinh khong lan
        # thuoc tinh thua). center -> u=v=0.5 -> cong thuc duoi quy ve cx-w/2 nhu cu.
        _anch = self._selected_anchor()
        if _anch and _anch != SELF_ANCHOR_DEFAULT:
            model.put(ATTR_SELF_ANCHOR, _anch)
        else:
            model.remove(ATTR_SELF_ANCHOR)
        st = getattr(self, "_loaded_state", None) or {}
        # XU LY Width/Height TRUOC de co kich thuoc dang dung cho quy doi TAM ->
        # top-left, va de DOI CHIEU GIU CO DINH TAM (parity getResizeCommand):
        # khi chi thay doi chieu rong/cao ma tam (o X/Y) khong doi -> goc top-left
        # tu dong tinh lai = center - moi_size/2 nen tam standing yen.
        tw = self.edit_w.text().strip()
        try:
            w_val = float(tw)
            if tw == st.get("w") and "raw_w" in st:
                w_val = float(st["raw_w"])
            model.put(ATTR_WIDTH, int(w_val) if w_val.is_integer() else w_val)
            model.remove(ATTR_TERM_WIDTH)
            w_used = w_val
        except ValueError:
            if tw:
                model.put(ATTR_TERM_WIDTH, tw)
            else:
                model.remove(ATTR_TERM_WIDTH)
            w_used = float(model.get(ATTR_WIDTH, 50))

        th = self.edit_h.text().strip()
        try:
            h_val = float(th)
            if th == st.get("h") and "raw_h" in st:
                h_val = float(st["raw_h"])
            model.put(ATTR_HEIGHT, int(h_val) if h_val.is_integer() else h_val)
            model.remove(ATTR_TERM_HEIGHT)
            h_used = h_val
        except ValueError:
            if th:
                model.put(ATTR_TERM_HEIGHT, th)
            else:
                model.remove(ATTR_TERM_HEIGHT)
            h_used = float(model.get(ATTR_HEIGHT, 50))

        # Dong bo kich thuoc / goc xoay / huong tam giac tren widget chu truoc khi
        # tinh offset diem neo de save_properties khop 100% voi update_from_model.
        _owner = self.get_owner()
        _w = getattr(_owner, "widget", None) if _owner else None
        if _w is not None and not (hasattr(_w, "p_from") and hasattr(_w, "p_to")):
            from PyQt6.QtCore import QRectF
            if hasattr(_w, "_rect") and (abs(_w._rect.width() - w_used) > 1e-9 or abs(_w._rect.height() - h_used) > 1e-9):
                _w.setRect(QRectF(-w_used / 2.0, -h_used / 2.0, w_used, h_used), update_pivot=False)
            if hasattr(_w, "_has_custom_points") and not model.get_bool("is_custom_triangle", False) and hasattr(_w, "_calc_orientation_points"):
                _w._has_custom_points = False
                _w._points = _w._calc_orientation_points()
            if self.angles is not None:
                if model.contains("angle") and hasattr(_w, "set_angle_rad"):
                    _w.set_angle_rad(float(model.get_double("angle", 0.0)))
                if getattr(_w, "supports_shear", False):
                    _w.set_shear_deg(float(model.get_double("shearangle", 0.0) or 0.0))

        off_x, off_y = self._anchor_offset_scene(_w, _anch, w_used, h_used)

        # --- Goc Delta (X0, Y0): doc o nhap; trong -> vi tri neo hien tai ---
        rel = self._delta_enabled()
        fallback_ax = float(model.get(ATTR_X, 0)) + 0.5 * w_used - off_x
        fallback_ay = float(model.get(ATTR_Y, 0)) + 0.5 * h_used - off_y
        if rel and self.edit_x0.text().strip() == st.get("x0") and st.get("rel") and "raw_base_x" in st:
            base_x = float(st["raw_base_x"])
        else:
            base_x = self._parse_float(self.edit_x0.text(), fallback_ax) if rel else 0.0
        # 0.8.11: ô Y₀ người dùng nhập theo Y-hướng-lên -> lật sang scene trước
        # khi lưu/trừ; ô trống thì gốc lấy bằng vị trí neo hiện tại (scene).
        if rel and self.edit_y0.text().strip() == st.get("y0") and st.get("rel") and "raw_base_y" in st:
            base_y = float(st["raw_base_y"])
        else:
            base_y = (y_user_to_scene(self._parse_float(self.edit_y0.text(),
                                                        y_scene_to_user(fallback_ay)))
                      if rel else 0.0)
        if rel:
            model.put(ATTR_POS_RELATIVE, 1)
            model.put(ATTR_BASE_X, int(base_x) if base_x.is_integer() else base_x)
            model.put(ATTR_BASE_Y, int(base_y) if base_y.is_integer() else base_y)
        else:
            model.remove(ATTR_POS_RELATIVE)
            model.remove(ATTR_BASE_X)
            model.remove(ATTR_BASE_Y)

        # Luu X: X/Y = điểm ĐỐI DIỆN neo qua tâm -> goc tren-trai = (x + off_x) - w/2
        # (Delta: tri tuyet doi = X0 + do doi).
        tx = self.edit_x.text().strip()
        try:
            delta_x = float(tx)
            if (tx == st.get("x") and rel == st.get("rel")
                    and _anch == st.get("anchor") and st.get("raw_ax") is not None):
                ax = float(st["raw_ax"])
            else:
                ax = base_x + delta_x if rel else delta_x
            tl_x = (ax + off_x) - 0.5 * w_used
            model.put(ATTR_X, int(tl_x) if tl_x.is_integer() else tl_x)
            model.remove(ATTR_TERM_X)
        except ValueError:
            if tx:
                model.put(ATTR_TERM_X, tx)
            else:
                model.remove(ATTR_TERM_X)
            if rel:
                tl_x = (base_x + off_x) - 0.5 * w_used
                model.put(ATTR_X, int(tl_x) if tl_x.is_integer() else tl_x)

        # Luu Y: nhu X nhưng ô hiển thị theo Y-hướng-lên (0.8.11): số thuần thì
        # lật dấu truoc khi quy ve goc tren-trai = (ay + off_y) - h/2; công thức lưu nguyên.
        ty = self.edit_y.text().strip()
        try:
            delta_y = float(ty)
            if (ty == st.get("y") and rel == st.get("rel")
                    and _anch == st.get("anchor") and st.get("raw_ay") is not None):
                ay = float(st["raw_ay"])
            else:
                ay = base_y - delta_y if rel else y_user_to_scene(delta_y)
            tl_y = (ay + off_y) - 0.5 * h_used
            model.put(ATTR_Y, int(tl_y) if tl_y.is_integer() else tl_y)
            model.remove(ATTR_TERM_Y)
        except ValueError:
            if ty:
                model.put(ATTR_TERM_Y, ty)
            else:
                model.remove(ATTR_TERM_Y)
            if rel:
                tl_y = (base_y + off_y) - 0.5 * h_used
                model.put(ATTR_Y, int(tl_y) if tl_y.is_integer() else tl_y)
