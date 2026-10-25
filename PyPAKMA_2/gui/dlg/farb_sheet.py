"""
Ánh xạ từ FarbSheet.java / FarbDialog.java trong de.uniwuerzburg.physik.pakma.gui.dlg.

Tab Display: màu tô, độ trong suốt, màu viền, độ dày nét, kiểu nét và xem trước.
Bố cục giữ như JPAKMA; thêm 3 thứ của PAKMA 2002: tick Fill (hình rỗng),
Line width (0..20 px) và bảng màu nhanh 1 click.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton, QCheckBox,
    QColorDialog, QSlider, QComboBox, QSpinBox, QGroupBox
)
from PyQt6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap
from PyQt6.QtCore import Qt, QSize

from gui.dlg.color_preview_widget import ShapePreviewWidget
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    TAB_DISPLAY, LBL_FILL_COLOR, LBL_BORDER_COLOR, LBL_OPACITY, LBL_LINE_STYLE,
    LBL_LINE_WIDTH, LBL_FILL_TOGGLE, LBL_BORDER_TOGGLE, GRP_PREVIEW, LINE_WIDTH_MAX,
    LINE_STYLE_SOLID, LINE_STYLE_DASH, LINE_STYLE_DOT,
    DASHES_DASH, DASHES_DOT,
    ATTR_COLOR, ATTR_BORDER_COLOR, ATTR_ALPHA, ATTR_DASHES, ATTR_BORDER, ATTR_FILLED,
    SWATCH_PALETTE_COLORS, DEFAULT_FILL_COLOR, DEFAULT_BORDER_COLOR,
    BTN_CUSTOM_COLOR, DLG_TITLE_CHOOSE_FILL_COLOR, DLG_TITLE_CHOOSE_BORDER_COLOR
)
from util.dash_utils import parse_dash_pattern
from util.i18n import tr
from util.shape_style import border_width, is_filled

__all__ = ["FarbSheet"]


class FarbSheet(PropertyDialogSheet):
    """Tab Display: màu tô / độ mờ / màu viền / độ dày & kiểu nét / xem trước."""

    PRESET_COLORS = SWATCH_PALETTE_COLORS
    SWATCH_SIZE = 22
    SWATCH_COLUMNS = 6
    SPIN_WIDTH = 64
    STYLE_COMBO_WIDTH = 74
    ALPHA_LABEL_WIDTH = 40
    STYLE_ICON_SIZE = QSize(48, 14)

    def __init__(self, owner=None, title: str = TAB_DISPLAY, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        self.current_fill = QColor(DEFAULT_FILL_COLOR)
        self.current_border = QColor(DEFAULT_BORDER_COLOR)
        self.current_alpha = 255

        # Trang thai goc nap tu model - dung de biet user co thuc su thay doi
        # hay khong khi save_properties (tranh round-trip lam ban file .pap).
        self._loaded_fill = None        # QColor goc cua ATTR_COLOR (None == chua co)
        self._loaded_border = None      # QColor goc cua ATTR_BORDER_COLOR
        self._loaded_alpha = None       # None == model chua tung co alpha
        self._loaded_dashes = ""        # string goc cua ATTR_DASHES
        self._loaded_style = LINE_STYLE_SOLID
        self._initial_fill = None       # gia tri dialog dang hien thi khi load
        self._initial_border = None
        self._initial_width = 0.0       # do day NET dang hien thi khi load
        self._initial_filled = None     # bool hoac None (widget khong ho tro)
        self._preview_shape = "rect"
        self._supports_fill = self._detect_supports_fill()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)
        layout.addWidget(self._build_fill_group())
        layout.addWidget(self._build_opacity_group())
        layout.addWidget(self._build_border_group())
        layout.addWidget(self._build_preview_group())
        layout.addStretch()

        self._refresh_preview()

    # ---------------- Dung giao dien ----------------

    def _build_fill_group(self) -> QGroupBox:
        box = self.create_sub_panel(tr('dialog.lbl_fill_color', LBL_FILL_COLOR))
        v_box = QVBoxLayout(box)
        v_box.setContentsMargins(12, 14, 12, 10)
        v_box.setSpacing(8)

        self.fill_swatches = []
        v_box.addLayout(self._build_palette(box, self.fill_swatches,
                                            self._set_fill_from_preset))

        row = QHBoxLayout()
        row.setSpacing(10)
        self.btn_custom_fill = QPushButton(tr('dialog.btn_custom_color', BTN_CUSTOM_COLOR), box)
        self.btn_custom_fill.clicked.connect(self._choose_custom_fill)
        row.addWidget(self.btn_custom_fill)
        row.addStretch(1)

        # Cai tien tu PAKMA 2002: bo tick = hinh rong ruot (chi con vien).
        self.cb_fill = QCheckBox(tr('dialog.lbl_fill_toggle', LBL_FILL_TOGGLE), box)
        self.cb_fill.setToolTip(tr('dialog.tip_fill_toggle',
                                   'Uncheck to draw the outline only (hollow shape)'))
        self.cb_fill.setChecked(True)
        self.cb_fill.toggled.connect(self._on_fill_toggled)
        self.cb_fill.setVisible(self._supports_fill)
        row.addWidget(self.cb_fill)
        v_box.addLayout(row)
        return box

    def _build_opacity_group(self) -> QGroupBox:
        box = self.create_sub_panel(tr('dialog.lbl_opacity', LBL_OPACITY))
        row = QHBoxLayout(box)
        row.setContentsMargins(12, 14, 12, 10)
        row.setSpacing(10)

        self.slider_alpha = QSlider(Qt.Orientation.Horizontal, box)
        self.slider_alpha.setRange(0, 255)
        self.slider_alpha.setValue(255)
        self.slider_alpha.valueChanged.connect(self._on_alpha_changed)

        self.lbl_alpha_val = QLabel("100%", box)
        self.lbl_alpha_val.setFixedWidth(self.ALPHA_LABEL_WIDTH)

        row.addWidget(self.slider_alpha)
        row.addWidget(self.lbl_alpha_val)
        return box

    def _build_border_group(self) -> QGroupBox:
        box = self.create_sub_panel(tr('dialog.lbl_border_color', LBL_BORDER_COLOR))
        v_box = QVBoxLayout(box)
        v_box.setContentsMargins(12, 14, 12, 10)
        v_box.setSpacing(8)

        self.border_swatches = []
        v_box.addLayout(self._build_palette(box, self.border_swatches,
                                            self._set_border_from_preset))

        row = QHBoxLayout()
        row.setSpacing(10)
        self.btn_custom_border = QPushButton(tr('dialog.btn_custom_color', BTN_CUSTOM_COLOR), box)
        self.btn_custom_border.clicked.connect(self._choose_border_color)
        row.addWidget(self.btn_custom_border)
        row.addStretch(1)

        self.cb_border = QCheckBox(tr('dialog.lbl_border_toggle', LBL_BORDER_TOGGLE), box)
        self.cb_border.setToolTip(tr('dialog.tip_border_toggle',
                                     'Uncheck to hide the outline (line width becomes 0)'))
        self.cb_border.toggled.connect(self._on_border_toggled)
        row.addWidget(self.cb_border)
        v_box.addLayout(row)

        # Do day va kieu net deu thuoc ve NET -> dat cung mot hang rieng.
        row_pen = QHBoxLayout()
        row_pen.setSpacing(8)
        row_pen.addWidget(QLabel(tr('dialog.lbl_line_width', LBL_LINE_WIDTH), box))
        self.spin_width = QSpinBox(box)
        self.spin_width.setRange(0, LINE_WIDTH_MAX)
        self.spin_width.setSuffix(" px")
        self.spin_width.setFixedWidth(self.SPIN_WIDTH)
        self.spin_width.valueChanged.connect(self._on_width_changed)
        row_pen.addWidget(self.spin_width)

        row_pen.addWidget(QLabel(tr('dialog.lbl_line_style', LBL_LINE_STYLE), box))
        self.combo_style = QComboBox(box)
        self.combo_style.setIconSize(self.STYLE_ICON_SIZE)
        self.combo_style.setFixedWidth(self.STYLE_COMBO_WIDTH)
        # Moi muc chi la MOT mau net ve bang QIcon (khong hien chu
        # Solid/Dash/Dot); ten kieu nam o tooltip + userData.
        for style in (LINE_STYLE_SOLID, LINE_STYLE_DASH, LINE_STYLE_DOT):
            self.combo_style.addItem(QIcon(), "", style)
            self.combo_style.setItemData(self.combo_style.count() - 1, style,
                                         Qt.ItemDataRole.ToolTipRole)
        self.combo_style.currentIndexChanged.connect(self._refresh_preview)
        row_pen.addWidget(self.combo_style)
        row_pen.addStretch(1)
        v_box.addLayout(row_pen)
        return box

    def _build_preview_group(self) -> QGroupBox:
        box = self.create_sub_panel(tr('dialog.grp_preview', GRP_PREVIEW))
        v_box = QVBoxLayout(box)
        v_box.setContentsMargins(12, 14, 12, 10)
        self.shape_preview = ShapePreviewWidget(box)
        v_box.addWidget(self.shape_preview)
        return box

    def _build_palette(self, parent: QGroupBox, store: list, on_pick) -> QGridLayout:
        """Dung luoi 12 o mau nhanh; store giu tham chieu de bat/tat ca luoi."""
        grid = QGridLayout()
        grid.setSpacing(4)
        columns = self.SWATCH_COLUMNS
        for index, hex_color in enumerate(self.PRESET_COLORS):
            button = self._make_swatch(parent, hex_color, on_pick)
            store.append(button)
            grid.addWidget(button, index // columns, index % columns)
        return grid

    def _make_swatch(self, parent: QGroupBox, hex_color: str, on_pick) -> QPushButton:
        button = QPushButton(parent)
        button.setObjectName("swatchButton")
        button.setFixedSize(self.SWATCH_SIZE, self.SWATCH_SIZE)
        button.setToolTip(hex_color)
        # To mau bang background-color: icon luon lech tam so voi o vuong.
        button.setStyleSheet(f"background-color: {hex_color};")
        button.clicked.connect(lambda _checked=False, c=hex_color: on_pick(c))
        return button

    # ---------------- Su kien nguoi dung ----------------

    def _detect_supports_fill(self) -> bool:
        """Widget nay co ve duoc hinh rong khong (Rect/Oval/Polygon)."""
        widget = getattr(self.owner, "widget", None) if self.owner else None
        return bool(getattr(widget, "supports_fill", False))

    def _detect_preview_shape(self) -> str:
        widget = getattr(self.owner, "widget", None) if self.owner else None
        name = type(widget).__name__.lower() if widget is not None else ""
        return "oval" if "oval" in name else "rect"

    def _set_fill_from_preset(self, hex_color: str):
        self.current_fill = QColor(hex_color)
        self.current_fill.setAlpha(self.current_alpha)
        self._refresh_preview()

    def _set_border_from_preset(self, hex_color: str):
        self.current_border = QColor(hex_color)
        # Chon mau vien khi dang tat vien -> bat lai cho thay ket qua.
        if not self.cb_border.isChecked():
            self.cb_border.setChecked(True)
        self._refresh_preview()

    def _choose_custom_fill(self):
        col = QColorDialog.getColor(
            self.current_fill, self,
            tr('dialog.dlg_choose_fill_color', DLG_TITLE_CHOOSE_FILL_COLOR))
        if col.isValid():
            self.current_fill = col
            self.current_fill.setAlpha(self.current_alpha)
            self._refresh_preview()

    def _choose_border_color(self):
        col = QColorDialog.getColor(
            self.current_border, self,
            tr('dialog.dlg_choose_border_color', DLG_TITLE_CHOOSE_BORDER_COLOR))
        if col.isValid():
            self.current_border = col
            self._refresh_preview()

    def _on_alpha_changed(self, value: int):
        self.current_alpha = value
        self.current_fill.setAlpha(value)
        self.lbl_alpha_val.setText(f"{int(value / 255.0 * 100)}%")
        self._refresh_preview()

    def _on_fill_toggled(self, checked: bool):
        # Mau to van giu nguyen khi bo tick (bat lai la co ngay),
        # chi khoa bang mau cho khoi chon nham.
        self._apply_fill_enabled(checked)
        self._refresh_preview()

    def _on_border_toggled(self, checked: bool):
        # Bat vien ma do day = 0 thi vien vo hinh -> nang len 1 px.
        if checked and self.spin_width.value() == 0:
            self.spin_width.setValue(1)
        self._apply_border_enabled(checked)
        self._refresh_preview()

    def _on_width_changed(self, value: int):
        if value > 0 and not self.cb_border.isChecked():
            self.cb_border.setChecked(True)
        self._refresh_preview()

    def _apply_fill_enabled(self, enabled: bool):
        for button in getattr(self, "fill_swatches", []):
            button.setEnabled(enabled)
        if hasattr(self, "btn_custom_fill"):
            self.btn_custom_fill.setEnabled(enabled)

    def _apply_border_enabled(self, enabled: bool):
        for button in getattr(self, "border_swatches", []):
            button.setEnabled(enabled)
        for widget in ("btn_custom_border", "spin_width", "combo_style"):
            if hasattr(self, widget):
                getattr(self, widget).setEnabled(enabled)

    # ---------------- Trang thai / xem truoc ----------------

    def _effective_width(self) -> float:
        """Do day net thuc te: 0 khi khong ve vien."""
        if not self.cb_border.isChecked():
            return 0.0
        return float(self.spin_width.value())

    def _current_style(self) -> str:
        return self.combo_style.currentData() or LINE_STYLE_SOLID

    def _style_dash_pattern(self, style: str):
        """Pattern cua mot kieu net - lay tu parser chung voi luc ve tren canvas."""
        if style == LINE_STYLE_DASH:
            return parse_dash_pattern(DASHES_DASH)
        if style == LINE_STYLE_DOT:
            return parse_dash_pattern(DASHES_DOT)
        return []

    def _current_dash_pattern(self):
        """Pattern dang hien thi: giu nguyen chuoi goc cua model neu khong doi."""
        style = self._current_style()
        if style == self._loaded_style and self._loaded_dashes:
            return parse_dash_pattern(self._loaded_dashes)
        return self._style_dash_pattern(style)

    def _refresh_style_icons(self) -> None:
        """Ve lai 3 mau net theo MAU VIEN va DO DAY dang chon."""
        pen_width = max(1.0, self._effective_width())
        for index in range(self.combo_style.count()):
            style = self.combo_style.itemData(index) or LINE_STYLE_SOLID
            pix = QPixmap(self.STYLE_ICON_SIZE)
            pix.fill(Qt.GlobalColor.transparent)
            painter = QPainter(pix)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            pen = QPen(self.current_border, pen_width)
            pattern = self._style_dash_pattern(style)
            if pattern:
                pen.setDashPattern(pattern)
            painter.setPen(pen)
            painter.drawLine(3, 7, 45, 7)
            painter.end()
            self.combo_style.setItemIcon(index, QIcon(pix))

    def _refresh_preview(self, *_args) -> None:
        self._refresh_style_icons()
        fill = QColor(self.current_fill)
        fill.setAlpha(self.current_alpha)
        self.shape_preview.set_state(
            fill, self.current_border,
            width=self._effective_width(),
            dash_pattern=self._current_dash_pattern(),
            filled=self.cb_fill.isChecked(),
            shape=self._preview_shape,
        )

    # ---------------- Nap / luu thuoc tinh ----------------

    def load_properties(self, model: WidgetModel):
        widget = getattr(self.owner, "widget", None) if self.owner else None
        self._preview_shape = self._detect_preview_shape()
        self._load_fill(model, widget)
        self._load_alpha(model)
        self._load_border(model, widget)
        self._load_nets(model)
        self._refresh_preview()

    def save_properties(self, model: WidgetModel):
        self._save_fill(model)
        self._save_alpha(model)
        self._save_border(model)
        self._save_nets(model)

    def _load_fill(self, model: WidgetModel, widget):
        raw_color = model.get(ATTR_COLOR, None)
        color = model.get_color(ATTR_COLOR, None)
        if not color and widget is not None:
            color = (getattr(widget, "spring_color", None)
                     or getattr(widget, "line_color", None)
                     or getattr(widget, "fill_color", None)
                     or getattr(widget, "color", None))
            if not color and hasattr(widget, "curves"):  # GraphWidget
                from util.constants import GRAPH_COLOR_BG
                color = GRAPH_COLOR_BG

        self.current_fill = QColor(color) if color else QColor(DEFAULT_FILL_COLOR)
        self._loaded_fill = QColor(color) if raw_color is not None else None
        self._initial_fill = QColor(self.current_fill)

        if self._supports_fill:
            filled = is_filled(model)
            self.cb_fill.setChecked(filled)
            self._initial_filled = filled
            self._apply_fill_enabled(filled)
        else:
            self.cb_fill.setChecked(True)
            self._initial_filled = None

    def _load_alpha(self, model: WidgetModel):
        raw_alpha = model.get(ATTR_ALPHA, None)
        alpha = model.get_int(ATTR_ALPHA, -1)
        if alpha >= 0:
            self._loaded_alpha = alpha
        else:
            self._loaded_alpha = None if raw_alpha is None else alpha
            alpha = self.current_fill.alpha()
        self.current_alpha = alpha
        self.slider_alpha.setValue(alpha)
        self.lbl_alpha_val.setText(f"{int(alpha / 255.0 * 100)}%")
        self.current_fill.setAlpha(alpha)

    def _load_border(self, model: WidgetModel, widget):
        # Doc ca key moi 'border_color' lan key truyen thong 'bordercolor'.
        raw_border = model.get(ATTR_BORDER_COLOR, None) or model.get("bordercolor", None)
        color = (model.get_color(ATTR_BORDER_COLOR, None)
                 or model.get_color("bordercolor", None))
        if not color and widget is not None:
            color = (getattr(widget, "head_color", None)
                     or getattr(widget, "border_color", None))
            if not color and hasattr(widget, "curves"):  # GraphWidget
                from util.constants import GRAPH_COLOR_BORDER
                color = GRAPH_COLOR_BORDER

        self.current_border = QColor(color) if color else QColor(DEFAULT_BORDER_COLOR)
        self._loaded_border = QColor(color) if raw_border is not None else None
        self._initial_border = QColor(self.current_border)

        width = border_width(model, -1.0)
        if width < 0:
            width = 0.0   # file khong co key 'border'
        self.spin_width.setValue(int(round(width)))
        self.cb_border.setChecked(width > 0)
        self._apply_border_enabled(width > 0)
        self._initial_width = self._effective_width()

    def _load_nets(self, model: WidgetModel):
        dashes = model.get_string(ATTR_DASHES, "")
        self._loaded_dashes = dashes
        if dashes:
            self._loaded_style = self._style_from_dashes(dashes)
        else:
            self._loaded_style = LINE_STYLE_SOLID
        self._set_style(self._loaded_style)

    def _style_from_dashes(self, dashes: str) -> str:
        try:
            first = float(str(dashes).split(',')[0].strip())
        except (TypeError, ValueError):
            return LINE_STYLE_DASH
        return LINE_STYLE_DOT if first <= 2.5 else LINE_STYLE_DASH

    def _set_style(self, style: str) -> None:
        index = self.combo_style.findData(style)
        if index >= 0:
            self.combo_style.setCurrentIndex(index)

    def _save_fill(self, model: WidgetModel):
        fill_changed = (self._initial_fill is None
                        or self.current_fill != self._initial_fill)
        if self._loaded_fill is not None or fill_changed:
            model.set_color(ATTR_COLOR, self.current_fill)

        if not self._supports_fill or self._initial_filled is None:
            return
        filled = self.cb_fill.isChecked()
        if filled == self._initial_filled:
            return
        if filled:
            model.remove(ATTR_FILLED)
        else:
            model.put(ATTR_FILLED, 0)

    def _save_alpha(self, model: WidgetModel):
        if self._loaded_alpha is not None or self.current_alpha != 255:
            model.put(ATTR_ALPHA, self.current_alpha)

    def _save_border(self, model: WidgetModel):
        border_changed = (self._initial_border is None
                          or self.current_border != self._initial_border)
        if self._loaded_border is not None or border_changed:
            model.set_color(ATTR_BORDER_COLOR, self.current_border)
            # Ghi ca key khong dau de tuong thich JPAKMA (VectorWidget doc no).
            model.set_color("bordercolor", self.current_border)

        width = self._effective_width()
        if abs(width - self._initial_width) < 1e-9:
            return  # khong doi do day -> giu nguyen so ghi trong file (ke ca so le / > 20)
        number = int(width) if float(width).is_integer() else width
        model.put(ATTR_BORDER, number)

    def _save_nets(self, model: WidgetModel):
        style = self._current_style()
        if style == self._loaded_style:
            return  # khong dong toi 'dashes' -> giu nguyen pattern goc
        if style == LINE_STYLE_DASH:
            model.put(ATTR_DASHES, DASHES_DASH)
        elif style == LINE_STYLE_DOT:
            model.put(ATTR_DASHES, DASHES_DOT)
        else:
            model.remove(ATTR_DASHES)
