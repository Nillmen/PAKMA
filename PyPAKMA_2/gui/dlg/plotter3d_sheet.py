"""
Tab cấu hình thuộc tính không gian 3 chiều (Plotter3DSheet) cho Plotter3DWidget.
Quản lý lưới dữ liệu (numx, numy), công thức bề mặt z = f(x, y), chế độ vẽ 3D
(Flat Shading / Hidden-Line Removal / Wireframe), khẩu độ phối cảnh (aperture),
vector nguồn sáng (light), màu bề mặt 3D (surfacecolor) và màu lưới trục 3D (scalecolor).
(Màu nền và viền khung hộp được quản lý tập trung tại tab Display.)
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QSpinBox,
    QComboBox, QPushButton, QColorDialog
)
from PyQt6.QtGui import QColor, QIcon, QPixmap

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.input.formula_line_edit import FormulaLineEdit
from gui.input.number_line_edit import NumberLineEdit, parse_number
from gui.util.color_codec import get_color
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_PLOT3D_NUM_X, ATTR_PLOT3D_NUM_Y, ATTR_PLOT3D_DRAW_MODE,
    ENGINE3D_WIREFRAME, ENGINE3D_HIDDEN_LINE_REMOVAL, ENGINE3D_FLAT_SHADING,
    PLOTTER3D_DEFAULT_APERTURE, PLOTTER3D_COLOR_SCALE_DEFAULT,
)
from util.i18n import tr
from util.math_util import format_number

_DEFAULT_SURFACE_COLOR = "#4F86C6"


def _color_swatch_icon(color: QColor, size: int = 16) -> QIcon:
    pix = QPixmap(size, size)
    pix.fill(color if (color and color.isValid()) else QColor(_DEFAULT_SURFACE_COLOR))
    return QIcon(pix)


class Plotter3DSheet(PropertyDialogSheet):
    """Tab cấu hình bề mặt, lưới và góc nhìn cho Plotter3DWidget."""

    def __init__(self, owner=None, title: str = None, parent=None):
        super().__init__(
            owner=owner,
            title=title or tr("sheets.plotter3d", "3D Surface"),
            parent=parent,
        )
        self._surface_color = QColor(_DEFAULT_SURFACE_COLOR)
        self._loaded_surface = None
        self._scale_color = None
        self._loaded_scale = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        # 1. Surface & Mesh
        box_mesh = self.create_sub_panel(tr("sheets.p3d_grp_surface", "Surface & Mesh"))
        gm = QGridLayout(box_mesh)
        gm.setContentsMargins(12, 16, 12, 12)
        gm.setHorizontalSpacing(10)
        gm.setVerticalSpacing(8)

        lbl_z = QLabel(tr("sheets.p3d_z_formula", "z = f(x, y):"), box_mesh)
        self.edit_zformula = FormulaLineEdit(box_mesh, scope="animation", object_ref_mode="none")
        self.edit_zformula.setPlaceholderText(
            tr("sheets.p3d_z_ph", "e.g. sin(x)*cos(y) or sin(x+t)")
        )
        gm.addWidget(lbl_z, 0, 0)
        gm.addWidget(self.edit_zformula, 0, 1, 1, 3)

        lbl_nx = QLabel(tr("sheets.p3d_num_x", "Grid X (numx):"), box_mesh)
        self.spin_numx = QSpinBox(box_mesh)
        self.spin_numx.setRange(2, 60)
        self.spin_numx.setValue(10)
        lbl_ny = QLabel(tr("sheets.p3d_num_y", "Grid Y (numy):"), box_mesh)
        self.spin_numy = QSpinBox(box_mesh)
        self.spin_numy.setRange(2, 60)
        self.spin_numy.setValue(10)
        gm.addWidget(lbl_nx, 1, 0)
        gm.addWidget(self.spin_numx, 1, 1)
        gm.addWidget(lbl_ny, 1, 2)
        gm.addWidget(self.spin_numy, 1, 3)

        lbl_xr = QLabel(tr("sheets.p3d_x_range", "X range:"), box_mesh)
        self.edit_xmin = NumberLineEdit(box_mesh, kind="float", allow_empty=True)
        self.edit_xmax = NumberLineEdit(box_mesh, kind="float", allow_empty=True)
        self.edit_xmin.setPlaceholderText("-3.14")
        self.edit_xmax.setPlaceholderText("3.14")
        gm.addWidget(lbl_xr, 2, 0)
        gm.addWidget(self.edit_xmin, 2, 1)
        gm.addWidget(QLabel("..", box_mesh), 2, 2)
        gm.addWidget(self.edit_xmax, 2, 3)

        lbl_yr = QLabel(tr("sheets.p3d_y_range", "Y range:"), box_mesh)
        self.edit_ymin = NumberLineEdit(box_mesh, kind="float", allow_empty=True)
        self.edit_ymax = NumberLineEdit(box_mesh, kind="float", allow_empty=True)
        self.edit_ymin.setPlaceholderText("-3.14")
        self.edit_ymax.setPlaceholderText("3.14")
        gm.addWidget(lbl_yr, 3, 0)
        gm.addWidget(self.edit_ymin, 3, 1)
        gm.addWidget(QLabel("..", box_mesh), 3, 2)
        gm.addWidget(self.edit_ymax, 3, 3)

        layout.addWidget(box_mesh)

        # 2. View & Shading
        box_view = self.create_sub_panel(tr("sheets.p3d_grp_view", "3D View & Shading"))
        gv = QGridLayout(box_view)
        gv.setContentsMargins(12, 16, 12, 12)
        gv.setHorizontalSpacing(10)
        gv.setVerticalSpacing(8)

        lbl_mode = QLabel(tr("sheets.p3d_draw_mode", "Render mode:"), box_view)
        self.combo_mode = QComboBox(box_view)
        self.combo_mode.addItem(tr("sheets.p3d_mode_flat", "Flat shading"), ENGINE3D_FLAT_SHADING)
        self.combo_mode.addItem(tr("sheets.p3d_mode_hlr", "Hidden-line removal"), ENGINE3D_HIDDEN_LINE_REMOVAL)
        self.combo_mode.addItem(tr("sheets.p3d_mode_wireframe", "Wireframe"), ENGINE3D_WIREFRAME)
        gv.addWidget(lbl_mode, 0, 0)
        gv.addWidget(self.combo_mode, 0, 1, 1, 3)

        lbl_ap = QLabel(tr("sheets.p3d_aperture", "Aperture:"), box_view)
        self.edit_aperture = NumberLineEdit(box_view, kind="float", allow_empty=True, min_value=100.0)
        self.edit_aperture.setPlaceholderText(format_number(PLOTTER3D_DEFAULT_APERTURE))
        gv.addWidget(lbl_ap, 1, 0)
        gv.addWidget(self.edit_aperture, 1, 1, 1, 3)

        lbl_light = QLabel(tr("sheets.p3d_light", "Light (x, y, z):"), box_view)
        h_light = QHBoxLayout()
        h_light.setContentsMargins(0, 0, 0, 0)
        h_light.setSpacing(6)
        self.edit_lx = NumberLineEdit(box_view, kind="float", allow_empty=True)
        self.edit_ly = NumberLineEdit(box_view, kind="float", allow_empty=True)
        self.edit_lz = NumberLineEdit(box_view, kind="float", allow_empty=True)
        for ed, ph in ((self.edit_lx, "1"), (self.edit_ly, "0"), (self.edit_lz, "1")):
            ed.setPlaceholderText(ph)
            h_light.addWidget(ed)
        gv.addWidget(lbl_light, 2, 0)
        gv.addLayout(h_light, 2, 1, 1, 3)

        lbl_surf = QLabel(tr("sheets.p3d_surface_color", "Surface color:"), box_view)
        self.btn_surface_color = QPushButton(tr("dialog.btn_custom_color", "Custom color..."), box_view)
        self.btn_surface_color.setIcon(_color_swatch_icon(self._surface_color))
        self.btn_surface_color.clicked.connect(self._choose_surface_color)
        gv.addWidget(lbl_surf, 3, 0)
        gv.addWidget(self.btn_surface_color, 3, 1, 1, 3)

        lbl_sc = QLabel(tr("sheets.p3d_scale_color", "3D grid color:"), box_view)
        h_sc = QHBoxLayout()
        h_sc.setContentsMargins(0, 0, 0, 0)
        h_sc.setSpacing(6)
        self.btn_scale_color = QPushButton(tr("dialog.btn_custom_color", "Custom color..."), box_view)
        self.btn_scale_color.setIcon(_color_swatch_icon(QColor(PLOTTER3D_COLOR_SCALE_DEFAULT)))
        self.btn_scale_color.clicked.connect(self._choose_scale_color)
        self.btn_scale_auto = QPushButton(tr("sheets.p3d_scale_auto", "Auto"), box_view)
        self.btn_scale_auto.clicked.connect(self._reset_scale_color)
        h_sc.addWidget(self.btn_scale_color, 1)
        h_sc.addWidget(self.btn_scale_auto)
        gv.addWidget(lbl_sc, 4, 0)
        gv.addLayout(h_sc, 4, 1, 1, 3)

        layout.addWidget(box_view)
        layout.addStretch()

        # Đăng ký Input Assistance cho z=f(x,y) và Save Guard cho các ô số.
        self.register_input_target(self.edit_zformula)
        for ed in (
            self.edit_xmin, self.edit_xmax, self.edit_ymin, self.edit_ymax,
            self.edit_aperture, self.edit_lx, self.edit_ly, self.edit_lz,
        ):
            self.register_validation_target(ed)

    def _choose_surface_color(self):
        col = QColorDialog.getColor(
            self._surface_color, self,
            tr("sheets.p3d_choose_surface", "Choose 3D surface color"),
            QColorDialog.ColorDialogOption.DontUseNativeDialog,
        )
        if col.isValid():
            self._surface_color = col
            self.btn_surface_color.setIcon(_color_swatch_icon(col))

    def _choose_scale_color(self):
        base = self._scale_color if (self._scale_color and self._scale_color.isValid()) else QColor(PLOTTER3D_COLOR_SCALE_DEFAULT)
        col = QColorDialog.getColor(
            base, self,
            tr("sheets.p3d_choose_scale", "Choose 3D grid color"),
            QColorDialog.ColorDialogOption.DontUseNativeDialog,
        )
        if col.isValid():
            self._scale_color = col
            self.btn_scale_color.setIcon(_color_swatch_icon(col))
            self.btn_scale_auto.setEnabled(True)

    def _reset_scale_color(self):
        self._scale_color = None
        self.btn_scale_color.setIcon(_color_swatch_icon(QColor(PLOTTER3D_COLOR_SCALE_DEFAULT)))
        self.btn_scale_auto.setEnabled(False)

    def load_properties(self, model: WidgetModel):
        self.bind_formula_contexts()
        # Công thức z = f(x, y) luôn cho phép 2 biến nội bộ x, y ngoài biến mô hình.
        exported = set(self.get_exported_variables() or ()) | {"x", "y"}
        all_vars = set(self.get_all_model_variables() or ()) | {"x", "y"}
        self.edit_zformula.set_allowed_variables(exported, model_variables=all_vars)

        self.edit_zformula.setText(model.get_string("zformula", ""))
        self.spin_numx.setValue(max(2, min(60, model.get_int(ATTR_PLOT3D_NUM_X, 10))))
        self.spin_numy.setValue(max(2, min(60, model.get_int(ATTR_PLOT3D_NUM_Y, 10))))

        self.edit_xmin.setText(format_number(model.get_double("xmin", -3.14)))
        self.edit_xmax.setText(format_number(model.get_double("xmax", 3.14)))
        self.edit_ymin.setText(format_number(model.get_double("ymin", -3.14)))
        self.edit_ymax.setText(format_number(model.get_double("ymax", 3.14)))

        mode = model.get_int(ATTR_PLOT3D_DRAW_MODE, ENGINE3D_FLAT_SHADING)
        idx = self.combo_mode.findData(mode)
        if idx >= 0:
            self.combo_mode.setCurrentIndex(idx)

        ap = model.get_double("aperture", PLOTTER3D_DEFAULT_APERTURE)
        self.edit_aperture.setText(format_number(ap))

        self.edit_lx.setText(format_number(model.get_double("lightx", 1.0)))
        self.edit_ly.setText(format_number(model.get_double("lighty", 0.0)))
        self.edit_lz.setText(format_number(model.get_double("lightz", 1.0)))

        raw_surf = model.get("surfacecolor", None)
        sc = get_color(model, "surfacecolor", QColor(_DEFAULT_SURFACE_COLOR))
        self._surface_color = QColor(sc) if sc else QColor(_DEFAULT_SURFACE_COLOR)
        self._loaded_surface = QColor(self._surface_color) if raw_surf is not None else None
        self.btn_surface_color.setIcon(_color_swatch_icon(self._surface_color))

        gc = get_color(model, "scalecolor", None)
        self._scale_color = QColor(gc) if gc else None
        self._loaded_scale = QColor(gc) if gc else None
        self.btn_scale_color.setIcon(
            _color_swatch_icon(self._scale_color or QColor(PLOTTER3D_COLOR_SCALE_DEFAULT))
        )
        self.btn_scale_auto.setEnabled(self._scale_color is not None)

    def save_properties(self, model: WidgetModel):
        zf = self.edit_zformula.text().strip()
        if zf:
            model.put("zformula", zf)
        else:
            model.remove("zformula")

        model.put(ATTR_PLOT3D_NUM_X, int(self.spin_numx.value()))
        model.put(ATTR_PLOT3D_NUM_Y, int(self.spin_numy.value()))

        xmin = parse_number(self.edit_xmin.text(), -3.14)
        xmax = parse_number(self.edit_xmax.text(), 3.14)
        if xmin >= xmax:
            xmax = xmin + 1.0
        ymin = parse_number(self.edit_ymin.text(), -3.14)
        ymax = parse_number(self.edit_ymax.text(), 3.14)
        if ymin >= ymax:
            ymax = ymin + 1.0
        model.put("xmin", xmin)
        model.put("xmax", xmax)
        model.put("ymin", ymin)
        model.put("ymax", ymax)

        mode = self.combo_mode.currentData()
        if mode is not None:
            model.put(ATTR_PLOT3D_DRAW_MODE, int(mode))

        ap = parse_number(self.edit_aperture.text(), PLOTTER3D_DEFAULT_APERTURE)
        if ap is not None and ap >= 100.0:
            model.put("aperture", float(ap))

        lx = parse_number(self.edit_lx.text(), 1.0)
        ly = parse_number(self.edit_ly.text(), 0.0)
        lz = parse_number(self.edit_lz.text(), 1.0)
        model.put("lightx", float(lx))
        model.put("lighty", float(ly))
        model.put("lightz", float(lz))

        if self._loaded_surface is not None or self._surface_color != QColor(_DEFAULT_SURFACE_COLOR):
            model.set_color("surfacecolor", self._surface_color)

        if self._scale_color is not None and self._scale_color.isValid():
            model.set_color("scalecolor", self._scale_color)
        elif self._loaded_scale is not None:
            model.remove("scalecolor")

