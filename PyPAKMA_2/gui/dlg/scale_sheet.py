"""
Tab thuộc tính bổ sung cho linh kiện PAKMA Borland Delphi 5.0:
  pakconst.pas: zSkala (id 18) -> TSkala
Cấu hình thang chia độ theo đúng tab "Scale" của PAKMA 2002 (tsSkala):
  - nhóm "Reference element": Reference element (+ Choose), Point, Show element name
  - nhóm "More properties": Minimum, Maximum, Divisions, Coordinate (x/y),
    Subdivision displacement, Automatic scale subdivision, Unit, Position of unit
  - nhóm "While the project runs": Always keep 0, Always display one subdivision more
"""
from PyQt6.QtWidgets import (
    QButtonGroup, QCheckBox, QComboBox, QGridLayout, QLabel, QLineEdit,
    QRadioButton, QVBoxLayout,
)

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.formula_line_edit import FormulaLineEdit
from gui.input.number_line_edit import NumberLineEdit, parse_number
from model.widget_model import WidgetModel
from util.constants import (
    LBL_MORE_PROPERTIES,
    ATTR_X, ATTR_Y, ATTR_WIDTH, ATTR_HEIGHT, ATTR_TERM_WIDTH, ATTR_TERM_HEIGHT,
    SCALE_MIN, SCALE_MAX, SCALE_TICKS,
    ATTR_SCALE_MIN, ATTR_SCALE_MAX, ATTR_SCALE_TICKS, ATTR_SCALE_VERTICAL,
    ATTR_SCALE_VALUE, ATTR_TERM_VALUE,
    ATTR_SCALE_REFERENCE, ATTR_SCALE_REF_POINT, ATTR_SCALE_SHOW_NAME,
    ATTR_SCALE_SPACING, ATTR_SCALE_AUTO_DIVISION, ATTR_SCALE_UNIT,
    ATTR_SCALE_UNIT_POS, ATTR_SCALE_KEEP_ZERO, ATTR_SCALE_EXTRA_DIV,
    SCALE_REF_POINT_START, SCALE_REF_POINT_END,
    SCALE_UNIT_POS_ABOVE_LEFT, SCALE_UNIT_POS_UNDER_RIGHT,
)
from util.i18n import tr
from util.math_util import format_number


class ScaleSheet(PropertyDialogSheet):
    """Tab thang chia độ: tham chiếu, vạch chia, đơn vị và các tuỳ chọn khi chạy."""

    def __init__(self, owner=None, title: str = None, parent=None):
        if title is None:
            title = tr("sheets.scale", "Scale")
        super().__init__(owner=owner, title=title, parent=parent)

        # Sheet đứng riêng (không kế thừa FusspunktSheet) nên tự dựng layout:
        # trước 0.7.20 chỗ này dùng self.main_layout (không tồn tại) nên mở tab
        # "Scale" là lỗi AttributeError.
        page = QVBoxLayout(self)
        page.setContentsMargins(8, 8, 8, 8)
        page.setSpacing(8)

        box_ref = self.create_sub_panel(tr("sheets.scale_reference",
                                          "Reference element"))
        grid_ref = QGridLayout(box_ref)
        grid_ref.setContentsMargins(12, 16, 12, 12)
        grid_ref.setHorizontalSpacing(10)
        grid_ref.setVerticalSpacing(8)

        # ReferenzName: chọn phần tử tham chiếu (thay cho nút "Choose" của PAKMA,
        # PyPAKMA chọn trong danh sách thay vì bấm lên canvas).
        self.combo_ref = QComboBox(box_ref)
        self.combo_ref.addItem(tr("sheets.scale_none", "(none)"), "")
        self.combo_ref.currentIndexChanged.connect(self._update_state)
        grid_ref.addWidget(QLabel(tr("sheets.scale_reference",
                                     "Reference element"), box_ref), 0, 0)
        grid_ref.addWidget(self.combo_ref, 0, 1)

        # ReferenzPunkt: mốc của phần tử tham chiếu (đầu / cuối)
        self.combo_point = QComboBox(box_ref)
        self.combo_point.addItem(tr("sheets.scale_ref_start", "Start"),
                                 SCALE_REF_POINT_START)
        self.combo_point.addItem(tr("sheets.scale_ref_end", "End"),
                                 SCALE_REF_POINT_END)
        grid_ref.addWidget(QLabel(tr("sheets.scale_ref_point", "Point"), box_ref), 1, 0)
        grid_ref.addWidget(self.combo_point, 1, 1)

        self.chk_show_name = QCheckBox(
            tr("sheets.scale_show_name", "Show element name"), box_ref)
        grid_ref.addWidget(self.chk_show_name, 2, 0, 1, 2)

        box = self.create_sub_panel(tr("dialog.lbl_more_properties", LBL_MORE_PROPERTIES))
        grid = QGridLayout(box)
        grid.setContentsMargins(12, 16, 12, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)

        lbl_min = QLabel(tr("sheets.scale_min", "Minimum"), box)
        self.edit_min = NumberLineEdit(box, kind="float", allow_empty=True)
        self.edit_min.setPlaceholderText(tr("sheets.ph_scale_min", "e.g. 0"))
        self.register_validation_target(self.edit_min)
        grid.addWidget(lbl_min, 0, 0)
        grid.addWidget(self.edit_min, 0, 1)

        lbl_max = QLabel(tr("sheets.scale_max", "Maximum"), box)
        self.edit_max = NumberLineEdit(box, kind="float", allow_empty=True)
        self.edit_max.setPlaceholderText(tr("sheets.ph_scale_max", "e.g. 10"))
        self.register_validation_target(self.edit_max)
        grid.addWidget(lbl_max, 1, 0)
        grid.addWidget(self.edit_max, 1, 1)

        lbl_ticks = QLabel(tr("sheets.scale_ticks", "Divisions"), box)
        self.edit_ticks = NumberLineEdit(box, kind="int", allow_empty=True)
        self.edit_ticks.setPlaceholderText(tr("sheets.ph_scale_ticks", "e.g. 10"))
        self.register_validation_target(self.edit_ticks)
        grid.addWidget(lbl_ticks, 2, 0)
        grid.addWidget(self.edit_ticks, 2, 1)

        # Coordinate (Cartesian): x = thang ngang, y = thang đứng (scalevertical)
        self.rad_x = QRadioButton("x", box)
        self.rad_y = QRadioButton("y", box)
        self.axis_group = QButtonGroup(box)
        self.axis_group.addButton(self.rad_x)
        self.axis_group.addButton(self.rad_y)
        grid.addWidget(QLabel(tr("sheets.scale_axis", "Coordinate (Cartesian)"), box), 3, 0)
        grid.addWidget(self.rad_x, 3, 1)
        grid.addWidget(self.rad_y, 3, 2)

        # StrichAbstand: bước chia theo đơn vị giá trị, 0 = tự động
        lbl_sub = QLabel(tr("sheets.scale_subdivision", "Subdivision displacement"), box)
        self.edit_spacing = NumberLineEdit(box, kind="float", allow_empty=True, min_value=0.0)
        self.edit_spacing.setPlaceholderText(
            tr("sheets.ph_scale_subdivision", "0 = auto (e.g. 1)"))
        self.register_validation_target(self.edit_spacing)
        grid.addWidget(lbl_sub, 4, 0)
        grid.addWidget(self.edit_spacing, 4, 1)

        self.chk_auto_division = QCheckBox(
            tr("sheets.scale_auto_division", "Automatic scale subdivision"), box)
        grid.addWidget(self.chk_auto_division, 5, 0, 1, 3)

        # EinheitX / EinheitY + EinheitPositionObenLinks
        lbl_unit = QLabel(tr("sheets.scale_unit", "Unit"), box)
        self.edit_unit = QLineEdit(box)
        self.edit_unit.setPlaceholderText(tr("sheets.ph_scale_unit", "e.g. V"))
        grid.addWidget(lbl_unit, 6, 0)
        grid.addWidget(self.edit_unit, 6, 1)

        lbl_unit_pos = QLabel(tr("sheets.scale_unit_pos", "Position of unit"), box)
        self.combo_unit_pos = QComboBox(box)
        self.combo_unit_pos.addItem(tr("sheets.scale_unit_pos_above", "above / left"),
                                    SCALE_UNIT_POS_ABOVE_LEFT)
        self.combo_unit_pos.addItem(tr("sheets.scale_unit_pos_under", "under / right"),
                                    SCALE_UNIT_POS_UNDER_RIGHT)
        grid.addWidget(lbl_unit_pos, 7, 0)
        grid.addWidget(self.combo_unit_pos, 7, 1)

        # Giá trị kim chỉ (tĩnh hoặc công thức động valueterm)
        lbl_val = QLabel(tr("sheets.scale_pointer_value", "Pointer value"), box)
        self.edit_value = FormulaLineEdit(box, scope="animation")
        self.edit_value.setPlaceholderText(
            tr("sheets.ph_scale_pointer_value", "Optional number or formula (e.g. 5 or x)"))
        self.register_input_target(self.edit_value)
        grid.addWidget(lbl_val, 8, 0)
        grid.addWidget(self.edit_value, 8, 1, 1, 2)

        box_run = self.create_sub_panel(tr("sheets.scale_runtime",
                                           "While the project runs"))
        grid_run = QGridLayout(box_run)
        grid_run.setContentsMargins(12, 16, 12, 12)
        grid_run.setVerticalSpacing(8)
        self.chk_keep_zero = QCheckBox(
            tr("sheets.scale_keep_zero", "Always keep 0 in the scale"), box_run)
        grid_run.addWidget(self.chk_keep_zero, 0, 0)
        self.chk_extra_div = QCheckBox(
            tr("sheets.scale_extra_div", "Always display one subdivision more"), box_run)
        grid_run.addWidget(self.chk_extra_div, 1, 0)

        page.addWidget(box_ref)
        page.addWidget(box)
        page.addWidget(box_run)
        page.addStretch()

    # ------------------------------------------------------------------
    # Dữ liệu
    # ------------------------------------------------------------------
    def _fill_reference_names(self, model: WidgetModel):
        """Đổ danh sách phần tử có thể tham chiếu (giữ nguyên lựa chọn hiện tại)."""
        current = model.get_string(ATTR_SCALE_REFERENCE, "") or ""
        self.combo_ref.blockSignals(True)
        self.combo_ref.clear()
        self.combo_ref.addItem(tr("sheets.scale_none", "(none)"), "")
        names = []
        try:
            for name, _cls in self.get_scene_object_list():
                if name and name not in names:
                    names.append(name)
        except Exception:
            names = []
        if current and current not in names:
            names.append(current)
        for name in names:
            self.combo_ref.addItem(name, name)
        idx = self.combo_ref.findData(current)
        self.combo_ref.setCurrentIndex(idx if idx >= 0 else 0)
        self.combo_ref.blockSignals(False)

    def _update_state(self, *args):
        has_ref = self.combo_ref.currentIndex() > 0
        self.combo_point.setEnabled(has_ref)
        # Có phần tử tham chiếu thì 2 đầu thang do hệ toạ độ quyết định.
        self.edit_min.setEnabled(not has_ref)
        self.edit_max.setEnabled(not has_ref)
        self.edit_ticks.setEnabled(not has_ref)

    # ------------------------------------------------------------------
    # Nạp / lưu
    # ------------------------------------------------------------------
    def load_properties(self, model: WidgetModel):
        super().load_properties(model)
        self._fill_reference_names(model)
        self.edit_min.setText(format_number(model.get_double(ATTR_SCALE_MIN, SCALE_MIN)))
        self.edit_max.setText(format_number(model.get_double(ATTR_SCALE_MAX, SCALE_MAX)))
        self.edit_ticks.setText(str(model.get_int(ATTR_SCALE_TICKS, SCALE_TICKS)))

        if bool(model.get_int(ATTR_SCALE_VERTICAL, 0)):
            self.rad_y.setChecked(True)
        else:
            self.rad_x.setChecked(True)

        point = str(model.get_string(ATTR_SCALE_REF_POINT, "") or SCALE_REF_POINT_START)
        idx = self.combo_point.findData(point)
        self.combo_point.setCurrentIndex(idx if idx >= 0 else 0)
        self.chk_show_name.setChecked(bool(model.get_int(ATTR_SCALE_SHOW_NAME, 0)))

        self.edit_spacing.setText(format_number(model.get_double(ATTR_SCALE_SPACING, 0.0)))
        self.chk_auto_division.setChecked(bool(model.get_int(ATTR_SCALE_AUTO_DIVISION, 0)))
        self.edit_unit.setText(str(model.get_string(ATTR_SCALE_UNIT, "") or ""))
        pos = str(model.get_string(ATTR_SCALE_UNIT_POS, "") or SCALE_UNIT_POS_ABOVE_LEFT)
        idx = self.combo_unit_pos.findData(pos)
        self.combo_unit_pos.setCurrentIndex(idx if idx >= 0 else 0)

        self.chk_keep_zero.setChecked(bool(model.get_int(ATTR_SCALE_KEEP_ZERO, 0)))
        self.chk_extra_div.setChecked(bool(model.get_int(ATTR_SCALE_EXTRA_DIV, 0)))

        self.edit_value.set_allowed_variables(
            self.get_exported_variables(),
            model_variables=self.get_all_model_variables(),
        )
        vterm = str(model.get_string(ATTR_TERM_VALUE, "") or "").strip()
        if vterm:
            self.edit_value.setText(vterm)
        else:
            has_val = any(k.lower() == ATTR_SCALE_VALUE for k in getattr(model, "data", ()))
            raw_val = model.get(ATTR_SCALE_VALUE, None) if has_val else None
            if raw_val not in (None, ""):
                try:
                    self.edit_value.setText(format_number(float(raw_val)))
                except (TypeError, ValueError):
                    self.edit_value.setText(str(raw_val))
            else:
                self.edit_value.setText("")

        self._update_state()

    def save_properties(self, model: WidgetModel):
        super().save_properties(model)
        vmin = parse_number(self.edit_min.text(), None)
        if vmin is not None:
            model.put(ATTR_SCALE_MIN, vmin)
        vmax = parse_number(self.edit_max.text(), None)
        if vmax is not None:
            model.put(ATTR_SCALE_MAX, vmax)
        ticks = parse_number(self.edit_ticks.text(), None)
        if ticks is not None and int(ticks) > 0:
            model.put(ATTR_SCALE_TICKS, int(ticks))
        old_vertical = bool(model.get_int(ATTR_SCALE_VERTICAL, 0))
        new_vertical = not self.rad_x.isChecked()
        model.put(ATTR_SCALE_VERTICAL, 1 if new_vertical else 0)
        if old_vertical != new_vertical:
            self._adjust_box_for_orientation(model, new_vertical)

        ref = self.combo_ref.currentData() or ""
        if ref:
            model.put(ATTR_SCALE_REFERENCE, str(ref))
            point = self.combo_point.currentData() or SCALE_REF_POINT_START
            if point != SCALE_REF_POINT_START:
                model.put(ATTR_SCALE_REF_POINT, str(point))
            else:
                model.remove(ATTR_SCALE_REF_POINT)
        else:
            model.remove(ATTR_SCALE_REFERENCE)
            model.remove(ATTR_SCALE_REF_POINT)

        if self.chk_show_name.isChecked():
            model.put(ATTR_SCALE_SHOW_NAME, 1)
        else:
            model.remove(ATTR_SCALE_SHOW_NAME)

        spacing = parse_number(self.edit_spacing.text(), None)
        if spacing is not None and spacing > 0:
            model.put(ATTR_SCALE_SPACING, spacing)
        else:
            model.remove(ATTR_SCALE_SPACING)
        if self.chk_auto_division.isChecked():
            model.put(ATTR_SCALE_AUTO_DIVISION, 1)
        else:
            model.remove(ATTR_SCALE_AUTO_DIVISION)

        unit = self.edit_unit.text().strip()
        if unit:
            model.put(ATTR_SCALE_UNIT, unit)
        else:
            model.remove(ATTR_SCALE_UNIT)
        unit_pos = self.combo_unit_pos.currentData() or SCALE_UNIT_POS_ABOVE_LEFT
        if unit_pos != SCALE_UNIT_POS_ABOVE_LEFT:
            model.put(ATTR_SCALE_UNIT_POS, str(unit_pos))
        else:
            model.remove(ATTR_SCALE_UNIT_POS)

        if self.chk_keep_zero.isChecked():
            model.put(ATTR_SCALE_KEEP_ZERO, 1)
        else:
            model.remove(ATTR_SCALE_KEEP_ZERO)
        if self.chk_extra_div.isChecked():
            model.put(ATTR_SCALE_EXTRA_DIV, 1)
        else:
            model.remove(ATTR_SCALE_EXTRA_DIV)

        val_txt = self.edit_value.text().strip()
        val_num = parse_number(val_txt, None)
        if val_num is not None:
            model.put(ATTR_SCALE_VALUE, int(val_num) if float(val_num).is_integer() else float(val_num))
            model.remove(ATTR_TERM_VALUE)
        elif val_txt:
            model.put(ATTR_TERM_VALUE, val_txt)
            model.remove(ATTR_SCALE_VALUE)
        else:
            model.remove(ATTR_SCALE_VALUE)
            model.remove(ATTR_TERM_VALUE)

    def _adjust_box_for_orientation(self, model: WidgetModel, new_vertical: bool):
        """Đổi ngang <-> dọc: hoán đổi rộng/cao quanh tâm và kẹp độ dày hợp lý nếu hộp chưa khớp hướng mới."""
        if model.get(ATTR_TERM_WIDTH) or model.get(ATTR_TERM_HEIGHT):
            return
        try:
            from util.point_binding import MODE_ABSOLUTE, MODE_FIXED, point_attr, read_binding
            for p in ("P1", "P2"):
                if model.contains(point_attr(p, "mode")):
                    b = read_binding(model, p)
                    if (b.mode not in (MODE_FIXED, MODE_ABSOLUTE)
                            or b.has_variable or b.displace or b.polar):
                        return
        except Exception:
            pass

        owner_widget = getattr(self.owner, "widget", None)
        raw_w = model.get(ATTR_WIDTH, None)
        raw_h = model.get(ATTR_HEIGHT, None)
        try:
            w = float(raw_w) if raw_w is not None else (
                float(owner_widget.rect().width()) if owner_widget is not None else 0.0
            )
            h = float(raw_h) if raw_h is not None else (
                float(owner_widget.rect().height()) if owner_widget is not None else 0.0
            )
        except (TypeError, ValueError):
            return
        if w <= 0.0 or h <= 0.0:
            return
        if new_vertical and w <= h:
            return
        if (not new_vertical) and h <= w:
            return

        max_h = float(getattr(owner_widget, "max_depth_horizontal", 80.0))
        max_v = float(getattr(owner_widget, "max_depth_vertical", 100.0))
        if new_vertical:
            nw = max(40.0, min(max_v, h))
            nh = max(40.0, w)
        else:
            nw = max(40.0, h)
            nh = max(24.0, min(max_h, w))

        model.put(ATTR_WIDTH, int(nw) if float(nw).is_integer() else nw)
        model.put(ATTR_HEIGHT, int(nh) if float(nh).is_integer() else nh)
        raw_x = model.get(ATTR_X, None)
        raw_y = model.get(ATTR_Y, None)
        if raw_x is not None and raw_y is not None:
            try:
                nx = float(raw_x) + (w - nw) / 2.0
                ny = float(raw_y) + (h - nh) / 2.0
                model.put(ATTR_X, int(nx) if float(nx).is_integer() else nx)
                model.put(ATTR_Y, int(ny) if float(ny).is_integer() else ny)
            except (TypeError, ValueError):
                pass
        if owner_widget is not None and hasattr(owner_widget, "sync_point_binding_cache_from_geometry"):
            owner_widget.sync_point_binding_cache_from_geometry()
