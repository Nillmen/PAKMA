"""
Ánh xạ từ FarbSheet.java / FarbDialog.java / FarbDialogSheet.java trong
de.uniwuerzburg.physik.pakma.gui.dlg.

Tab Display: màu tô, độ trong suốt, công thức màu R/G/B/Opacity, màu viền,
độ dày nét, kiểu nét và xem trước.
Bố cục giữ như JPAKMA; thêm 3 thứ của PAKMA 2002: tick Fill (hình rỗng),
Line width (0..20 px) và bảng màu nhanh 1 click.
"""
import re

from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton, QCheckBox,
    QColorDialog, QSlider, QComboBox, QSpinBox, QGroupBox, QLineEdit,
)
from PyQt6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap
from PyQt6.QtCore import Qt, QSize

from gui.dlg.color_preview_widget import ShapePreviewWidget
from gui.util.color_codec import get_color
from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from gui.dlg.dialog_scroll_fit import fit_fixed_width
from gui.input.formula_line_edit import FormulaLineEdit
from model.widget_model import WidgetModel
from util.constants import (
    TAB_DISPLAY, LBL_FILL_COLOR, LBL_BORDER_COLOR, LBL_OPACITY, LBL_LINE_STYLE,
    LBL_LINE_WIDTH, LBL_FILL_TOGGLE, LBL_BORDER_TOGGLE, GRP_PREVIEW, LINE_WIDTH_MAX,
    LINE_STYLE_SOLID, LINE_STYLE_DASH, LINE_STYLE_DOT,
    DASHES_DASH, DASHES_DOT,
    GRP_COLOR_FORMULA, LBL_COLOR_RED, LBL_COLOR_GREEN, LBL_COLOR_BLUE,
    LBL_COLOR_OPACITY, TIP_COLOR_FORMULA,
    ATTR_COLOR, ATTR_BORDER_COLOR, ATTR_ALPHA, ATTR_DASHES, ATTR_BORDER, ATTR_FILLED,
    ATTR_TOP_LABEL, ATTR_BOTTOM_LABEL, ATTR_LEFT_LABEL, ATTR_RIGHT_LABEL,
    ATTR_TEXT, ATTR_FONT_FAMILY, ATTR_FONT_STYLE,
    SHAPE_FONT_FAMILY, TEXT_DEFAULT_CONTENT,
    ATTR_TERM_COLOR_R, ATTR_TERM_COLOR_G, ATTR_TERM_COLOR_B, ATTR_TERM_COLOR_ALPHA,
    ATTR_COLOR_R_SCRIPT, ATTR_COLOR_G_SCRIPT, ATTR_COLOR_B_SCRIPT,
    ATTR_COLOR_TERM, ATTR_COLOR_SCRIPT,
    SWATCH_PALETTE_COLORS, DEFAULT_FILL_COLOR, DEFAULT_BORDER_COLOR,
    BTN_CUSTOM_COLOR, DLG_TITLE_CHOOSE_FILL_COLOR, DLG_TITLE_CHOOSE_BORDER_COLOR
)
from util.dash_utils import parse_dash_pattern
from util.i18n import tr
from util.math_util import color_channel
from util.shape_style import border_width, is_filled

__all__ = ["FarbSheet"]


class FarbSheet(PropertyDialogSheet):
    """Tab Display: màu tô / độ mờ / công thức màu / viền / nét / xem trước."""

    PRESET_COLORS = SWATCH_PALETTE_COLORS
    SWATCH_SIZE = 22
    SWATCH_COLUMNS = 6
    SPIN_WIDTH = 64
    STYLE_COMBO_WIDTH = 74
    ALPHA_LABEL_WIDTH = 40
    STYLE_ICON_SIZE = QSize(48, 14)
    # Rộng ô công thức màu: đủ hiện "127+128*sin(t)", không làm ngang dialog.
    TERM_EDIT_WIDTH = 130
    # (key lưu model, khóa i18n, nhãn, thứ tự kênh 0=R 1=G 2=B 3=Opacity)
    COLOR_SPECS = (
        (ATTR_TERM_COLOR_R, 'dialog.lbl_color_red', LBL_COLOR_RED, 0),
        (ATTR_TERM_COLOR_G, 'dialog.lbl_color_green', LBL_COLOR_GREEN, 1),
        (ATTR_TERM_COLOR_B, 'dialog.lbl_color_blue', LBL_COLOR_BLUE, 2),
        (ATTR_TERM_COLOR_ALPHA, 'dialog.lbl_color_opacity', LBL_COLOR_OPACITY, 3),
    )
    # Ten key cu cua PyPAKMA (colorr-script...): doc khi mo, xoa khi nguoi dung
    # cham vao o tuong ung -> file cu van hien dung, khong con chay am tham khi
    # da nhap so tinh.
    LEGACY_TERM_KEYS = {
        ATTR_TERM_COLOR_R: ATTR_COLOR_R_SCRIPT,
        ATTR_TERM_COLOR_G: ATTR_COLOR_G_SCRIPT,
        ATTR_TERM_COLOR_B: ATTR_COLOR_B_SCRIPT,
    }
    # CL-01: file cu dung MOT cong thuc mau chung cho ca 3 kenh (PAKMA 2002
    # `colorterm`, PyPAKMA 1 `color-script`). Thu tu uu tien giong
    # Widget.apply_simulation_step: co colortermr/g/b thi dung, khong co moi
    # xuong key chung. Nhap so vao 1 o -> xoa ca key chung (xem _save_color_terms).
    SHARED_TERM_KEYS = (ATTR_COLOR_SCRIPT, ATTR_COLOR_TERM)

    def __init__(self, owner=None, title: str = TAB_DISPLAY, parent=None,
                 supports_fill_color=None,
                 supports_border=None,
                 supports_border_width=None,
                 supports_dashes=None,
                 supports_color_formula=None):
        super().__init__(owner=owner, title=title, parent=parent)

        self.current_fill = QColor(DEFAULT_FILL_COLOR)
        self.current_border = QColor(DEFAULT_BORDER_COLOR)
        self.current_alpha = 255
        # Cờ chặn vòng lặp khi mã tự nạp lại giá trị vào 4 ô công thức màu.
        self._color_term_sync = False
        # CL-01: gia tri key cong thuc mau chung doc duoc lan nap gan nhat.
        self._shared_term = ""
        self._shared_channels = set()
        # Kenh nguoi dung thao tac trong lan nap gan nhat (phat hien qua signal,
        # khong phai qua gia tri, vi o chua key chung luon khac "so tinh").
        self._touched_term_keys = set()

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
        self._loaded_model = None
        self._preview_shape = self._detect_preview_shape()
        widget = getattr(self.owner, "widget", None) if self.owner else None
        self._supports_fill = self._detect_supports_fill()
        self._supports_fill_color = (
            bool(getattr(widget, "supports_fill_color", True))
            if supports_fill_color is None else bool(supports_fill_color)
        )
        self._supports_border = (
            bool(getattr(widget, "supports_border", True))
            if supports_border is None else bool(supports_border)
        )
        self._supports_border_width = (
            bool(getattr(widget, "supports_border_width", True))
            if supports_border_width is None else bool(supports_border_width)
        )
        self._supports_dashes = (
            bool(getattr(widget, "supports_dashes", True))
            if supports_dashes is None else bool(supports_dashes)
        )
        self._supports_color_formula = (
            (bool(getattr(widget, "supports_color_formula", True)) and self._supports_fill_color)
            if supports_color_formula is None else bool(supports_color_formula)
        )
        self._supports_border_labels = self._detect_supports_border_labels()
        self.border_label_edits = {}
        self._loaded_border_labels = {}
        self._mask_override = (False, "replace", False)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)
        self._lbl_mask_notice = QLabel("", self)
        self._lbl_mask_notice.setObjectName("pointPolyDesc")
        self._lbl_mask_notice.setWordWrap(True)
        self._lbl_mask_notice.setVisible(False)
        layout.addWidget(self._lbl_mask_notice)
        self._box_fill = self._build_fill_group()
        self._box_fill.setVisible(self._supports_fill_color)
        layout.addWidget(self._box_fill)
        self._box_opacity = self._build_opacity_group()
        layout.addWidget(self._box_opacity)
        self._box_color_formula = self._build_color_formula_group()
        self._box_color_formula.setVisible(self._supports_color_formula)
        layout.addWidget(self._box_color_formula)
        self._box_border = self._build_border_group()
        self._box_border.setVisible(self._supports_border)
        layout.addWidget(self._box_border)
        if self._supports_border_labels:
            layout.addWidget(self._build_border_labels_group())
        layout.addWidget(self._build_preview_group())
        layout.addStretch()

        self._refresh_preview()

    # ---------------- Dung giao dien ----------------

    def _fill_group_title(self) -> str:
        """Tiêu đề nhóm màu chính khớp bản chất đối tượng (chữ / đường / trục / nền)."""
        if self._preview_shape == "text":
            return tr('dialog.lbl_text_color', 'Text color')
        if self._preview_shape in ("line", "spring", "scale", "vector"):
            return tr('dialog.lbl_line_color', 'Line Color')
        if self._preview_shape == "axes":
            return tr('dialog.lbl_axes_color', 'Axes color')
        return tr('dialog.lbl_fill_color', LBL_FILL_COLOR)

    def _fill_dialog_title(self) -> str:
        """Tiêu đề hộp thoại chọn màu tùy chỉnh tương ứng với nhóm màu chính."""
        if self._preview_shape == "text":
            return tr('dialog.dlg_choose_text_color', 'Choose Text Color')
        if self._preview_shape in ("line", "spring", "scale", "vector"):
            return tr('dialog.dlg_choose_line_color', 'Choose Line Color')
        if self._preview_shape == "axes":
            return tr('dialog.dlg_choose_axes_color', 'Choose Axes Color')
        return tr('dialog.dlg_choose_fill_color', DLG_TITLE_CHOOSE_FILL_COLOR)

    def _build_fill_group(self) -> QGroupBox:
        box = self.create_sub_panel(self._fill_group_title())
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
        fit_fixed_width(self.lbl_alpha_val, self.ALPHA_LABEL_WIDTH)

        row.addWidget(self.slider_alpha)
        row.addWidget(self.lbl_alpha_val)
        return box

    def _build_color_formula_group(self) -> QGroupBox:
        """4 ô Red/Green/Blue/Opacity như FarbDialogSheet.java của JPAKMA.

        Gõ số  -> màu tĩnh (không lưu biểu thức).
        Gõ biểu thức -> lưu vào colortermr/g/b/alpha, màu đổi mỗi bước chạy.
        """
        box = self.create_sub_panel(tr('dialog.grp_color_formula', GRP_COLOR_FORMULA))
        # Giải thich dat tren nhom: FormulaLineEdit ghi de tooltip cua o bang
        # ket qua kiem tra moi lan go nen tro giup o day se bi an.
        tip = tr('dialog.tip_color_formula', TIP_COLOR_FORMULA)
        box.setToolTip(tip)
        grid = QGridLayout(box)
        grid.setContentsMargins(12, 14, 12, 10)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(6)

        self.color_term_edits = {}
        self.color_term_results = {}
        for row, (key, tr_key, label, index) in enumerate(self.COLOR_SPECS):
            grid.addWidget(QLabel(tr(tr_key, label), box), row, 0)
            edit = FormulaLineEdit(box, scope="animation")
            edit.setWhatsThis(tip)
            # Nut X trong o de xoa het va gao lai (o trong = dung mau tinh).
            edit.setClearButtonEnabled(True)
            edit.setPlaceholderText(tr("formula.placeholder_num_or_formula",
                                       example="128, 127+128*sin(t)..."))
            edit.setFixedWidth(self.TERM_EDIT_WIDTH)
            edit.setProperty("isTerm", False)
            edit.textChanged.connect(
                lambda _text, k=key, i=index: self._on_color_term_edited(k, i))
            res = QLabel("", box)
            res.setObjectName("formulaResultLabel")
            edit.set_result_label(res)
            grid.addWidget(edit, row, 1)
            grid.addWidget(res, row, 2)
            self.color_term_edits[key] = edit
            self.color_term_results[key] = res
            self.register_input_target(edit)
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
        self.cb_border.setVisible(self._supports_border_width)
        row.addWidget(self.cb_border)
        v_box.addLayout(row)

        # Do day va kieu net deu thuoc ve NET -> dat cung mot hang rieng.
        row_pen = QHBoxLayout()
        row_pen.setSpacing(8)
        self._lbl_line_width = QLabel(tr('dialog.lbl_line_width', LBL_LINE_WIDTH), box)
        self._lbl_line_width.setVisible(self._supports_border_width)
        row_pen.addWidget(self._lbl_line_width)
        self.spin_width = QSpinBox(box)
        self.spin_width.setRange(0, LINE_WIDTH_MAX)
        self.spin_width.setSuffix(" px")
        fit_fixed_width(self.spin_width, self.SPIN_WIDTH)
        self.spin_width.valueChanged.connect(self._on_width_changed)
        self.spin_width.setVisible(self._supports_border_width)
        row_pen.addWidget(self.spin_width)

        self._lbl_line_style = QLabel(tr('dialog.lbl_line_style', LBL_LINE_STYLE), box)
        self._lbl_line_style.setVisible(self._supports_dashes)
        row_pen.addWidget(self._lbl_line_style)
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
        self.combo_style.setVisible(self._supports_dashes)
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

    def _detect_supports_border_labels(self) -> bool:
        """True nếu widget hỗ trợ 4 nhãn biên nhưng không có tab LabelsSheet riêng."""
        widget = getattr(self.owner, "widget", None) if self.owner else None
        if widget is None or not getattr(widget, "has_labels", False):
            return False
        # LabeledWidget cũ đã có tab LabelsSheet riêng ở đầu hộp thoại -> tránh lặp 2 lần.
        return type(widget).__name__ != "LabeledWidget"

    def _build_border_labels_group(self) -> QGroupBox:
        """Nhóm 4 nhãn biên gọn dạng lưới 2x2 (Top / Bottom / Left / Right) trong tab Display."""
        box = self.create_sub_panel(tr("sheets.border_labels", "Border labels"))
        grid = QGridLayout(box)
        grid.setContentsMargins(12, 14, 12, 10)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(6)

        specs = (
            (ATTR_TOP_LABEL, "menu.top_label_title", "Top label", 0, 0),
            (ATTR_BOTTOM_LABEL, "menu.bottom_label_title", "Bottom label", 0, 2),
            (ATTR_LEFT_LABEL, "menu.left_label_title", "Left label", 1, 0),
            (ATTR_RIGHT_LABEL, "menu.right_label_title", "Right label", 1, 2),
        )
        for attr, tr_key, fallback, r, c in specs:
            lbl = QLabel(f"{tr(tr_key, fallback)}:", box)
            edit = QLineEdit(box)
            edit.setClearButtonEnabled(True)
            grid.addWidget(lbl, r, c)
            grid.addWidget(edit, r, c + 1)
            self.border_label_edits[attr] = edit
            self.register_input_target(edit)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(3, 1)
        return box

    def _detect_preview_shape(self) -> str:
        widget = getattr(self.owner, "widget", None) if self.owner else None
        name = type(widget).__name__.lower() if widget is not None else ""
        if name in ("textwidget", "textareawidget"):
            return "text"
        if name == "linewidget":
            return "line"
        if name == "springwidget":
            return "spring"
        if name == "scalewidget":
            return "scale"
        if name == "coordinatewidget":
            return "axes"
        if name == "vectorwidget":
            return "vector"
        if name in ("ovalwidget", "circlewidget", "clockwidget", "analoggaugewidget", "pinwidget") or "oval" in name:
            return "oval"
        if name == "trianglewidget":
            return "triangle"
        if name == "arrowwidget":
            return "arrow"
        return "rect"

    def _text_preview_context(self) -> dict:
        """Lấy nội dung chữ, nền (bgcolor) và kiểu chữ hiện hành cho khung Preview dạng chữ."""
        widget = getattr(self.owner, "widget", None) if self.owner else None
        model = self._loaded_model or (getattr(widget, "model", None) if widget is not None else None)
        raw_text = ""
        bg_col = None
        font_family = SHAPE_FONT_FAMILY
        bold = False
        italic = False

        # Đọc trực tiếp từ tab Text/TextArea cùng hộp thoại (nếu người dùng vừa sửa trước khi sang tab Display)
        sheets = getattr(self.owner, "sheets", None) if self.owner else None
        if sheets:
            for sheet in sheets:
                if hasattr(sheet, "edit_multiline"):
                    raw_text = sheet.edit_multiline.toPlainText()
                    if hasattr(sheet, "chk_bgcolor") and hasattr(sheet, "_bg_color"):
                        bg_col = QColor(sheet._bg_color) if sheet.chk_bgcolor.isChecked() else None
                    if hasattr(sheet, "cb_font_family"):
                        font_family = sheet.cb_font_family.currentText() or SHAPE_FONT_FAMILY
                    if hasattr(sheet, "chk_bold"):
                        bold = bool(sheet.chk_bold.isChecked())
                    if hasattr(sheet, "chk_italic"):
                        italic = bool(sheet.chk_italic.isChecked())
                    break

        if not raw_text and model is not None:
            raw_text = model.get_string(ATTR_TEXT, "")
        if not raw_text and widget is not None:
            raw_text = str(getattr(widget, "content", "") or "")

        if bg_col is None and model is not None and not (
            sheets and any(hasattr(s, "chk_bgcolor") for s in sheets)
        ):
            bg_col = get_color(model, "bgcolor", None) or get_color(model, "bgColor", None)

        if model is not None and not (sheets and any(hasattr(s, "cb_font_family") for s in sheets)):
            fam = model.get_string(ATTR_FONT_FAMILY, "")
            if fam:
                font_family = fam
            try:
                style = int(model.get(ATTR_FONT_STYLE, 0) or 0)
                bold = bool(style & 1)
                italic = bool(style & 2)
            except (TypeError, ValueError):
                pass

        # Rút gọn về dòng đầu tiên dễ đọc (gỡ thẻ HTML cơ bản nếu có)
        cleaned = re.sub(r"<[^>]+>", " ", str(raw_text or ""))
        first_line = next((ln.strip() for ln in cleaned.splitlines() if ln.strip()), "")
        return {
            "preview_text": first_line or TEXT_DEFAULT_CONTENT,
            "preview_bg": bg_col,
            "preview_font_family": font_family,
            "preview_bold": bold,
            "preview_italic": italic,
        }

    def showEvent(self, event):
        super().showEvent(event)
        if self._preview_shape == "text":
            self._refresh_preview()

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
            self._fill_dialog_title(),
            QColorDialog.ColorDialogOption.DontUseNativeDialog)
        if col.isValid():
            self.current_fill = col
            self.current_fill.setAlpha(self.current_alpha)
            self._refresh_preview()

    def _choose_border_color(self):
        col = QColorDialog.getColor(
            self.current_border, self,
            tr('dialog.dlg_choose_border_color', DLG_TITLE_CHOOSE_BORDER_COLOR),
            QColorDialog.ColorDialogOption.DontUseNativeDialog)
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

    def _on_color_term_edited(self, key: str, index: int):
        """Gõ vào 1 trong 4 ô R/G/B/Opacity.

        Số    -> đổi màu tĩnh ngay (ô đánh dấu 'tinh').
        Bieu thuc -> giu nguyên màu đã chọn, chỉ đánh giá lúc chạy.
        """
        if self._color_term_sync:
            return
        self._touched_term_keys.add(key)
        edit = self.color_term_edits[key]
        edit.setProperty("hasModelTerm", False)
        text = edit.text().strip()
        value = color_channel(text)
        edit.setProperty("isTerm", bool(text) and value is None)
        if value is None:
            self._refresh_preview()
            return
        if index == 3:
            # Opacity: dùng luôn thanh trượt để hai bên không lệch nhau.
            self.slider_alpha.setValue(value)
        else:
            rgb = [self.current_fill.red(), self.current_fill.green(),
                   self.current_fill.blue()]
            rgb[index] = value
            self.current_fill = QColor(rgb[0], rgb[1], rgb[2])
            self.current_fill.setAlpha(self.current_alpha)
        self._refresh_preview()

    def _channel_values(self) -> tuple:
        return (self.current_fill.red(), self.current_fill.green(),
                self.current_fill.blue(), self.current_alpha)

    def _color_terms(self) -> dict:
        """Cac o dang chua bieu thuc: {key model: chuoi} (rong khi chua nhap)."""
        edits = getattr(self, "color_term_edits", None)
        if not edits:
            return {}
        terms = {}
        for key, _tr_key, _label, _index in self.COLOR_SPECS:
            text = edits[key].text().strip()
            if text and color_channel(text) is None:
                terms[key] = text
        return terms

    def _set_terms_from_color(self):
        """Nap 4 ô bằng màu đang chọn (bảng màu / ô picker / thanh trượt).

        Khong bao gio ghi de len chu cua nguoi dung: o dang chua bieu thuc, o
        dang trong (user xoa de gao lai) hoặc o dang duoc focus deu giu nguyen.
        Gia tri kenh hien tai van duoc truyen qua `set_current_value` de cac
        phan tinh toan ben trong (live preview, luu mau) dung dung so that;
        0.7.6 khong con ve con so do canh o nhap.
        """
        edits = getattr(self, "color_term_edits", None)
        if not edits:
            return
        self._color_term_sync = True
        try:
            for (key, _tr_key, _label, _index), value in zip(self.COLOR_SPECS,
                                                              self._channel_values()):
                edit = edits[key]
                edit.set_current_value(value)
                if (edit.property("isTerm") or edit.property("hasModelTerm")
                        or not edit.text().strip() or edit.hasFocus()):
                    continue
                edit.setText(str(value))
        finally:
            self._color_term_sync = False

    def _preview_color(self) -> QColor:
        """Màu xem trước: biểu thức được tính tại t = 0, không tính được thì
        giữ kênh tĩnh (chỉ để minh họa, lúc chạy mới tính lại theo t)."""
        from util.math_util import eval_math_term

        channels = list(self._channel_values())
        terms = self._color_terms()
        for key, _tr_key, _label, index in self.COLOR_SPECS:
            term = terms.get(key)
            if not term:
                continue
            # eval_math_term co the tra chuoi ('#ff0000') / inf -> color_channel
            # tra None va giu kenh tinh, khong duoc crash luc mo Properties.
            number = color_channel(eval_math_term(term, {"t": 0}))
            if number is not None:
                channels[index] = number
        return QColor(channels[0], channels[1], channels[2], channels[3])

    def _apply_fill_enabled(self, enabled: bool):
        for button in getattr(self, "fill_swatches", []):
            button.setEnabled(enabled)
        if hasattr(self, "btn_custom_fill"):
            self.btn_custom_fill.setEnabled(enabled)

    def _apply_border_enabled(self, enabled: bool):
        color_enabled = True if not self._supports_border_width else enabled
        for button in getattr(self, "border_swatches", []):
            button.setEnabled(color_enabled)
        if hasattr(self, "btn_custom_border"):
            self.btn_custom_border.setEnabled(color_enabled)
        for widget in ("spin_width", "combo_style"):
            if hasattr(self, widget):
                getattr(self, widget).setEnabled(enabled)

    # ---------------- Trang thai / xem truoc ----------------

    def _effective_width(self) -> float:
        """Do day net thuc te: 0 khi khong ve vien."""
        if not self._supports_border:
            return 0.0
        if not self._supports_border_width:
            return 2.0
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
        terms = self._color_terms()
        if terms:
            fill = self._preview_color()
        else:
            fill = QColor(self.current_fill)
            fill.setAlpha(self.current_alpha)
        self._set_terms_from_color()
        extra = self._text_preview_context() if self._preview_shape == "text" else {}
        self.shape_preview.set_state(
            fill, self.current_border,
            width=self._effective_width(),
            dash_pattern=self._current_dash_pattern(),
            filled=self.cb_fill.isChecked(),
            shape=self._preview_shape,
            **extra,
        )

    def set_mask_override(self, active: bool, mode: str = "replace", tint: bool = False) -> None:
        """Disable irrelevant Display sections when an Image Mask is active while keeping Opacity enabled."""
        from util.constants import MASK_MODE_CLIP, MASK_MODE_REPLACE
        self._mask_override = (bool(active), str(mode or MASK_MODE_REPLACE), bool(tint))
        fill_disabled = bool(active) and mode in (MASK_MODE_REPLACE, MASK_MODE_CLIP) and (not tint)
        border_disabled = bool(active) and mode == MASK_MODE_REPLACE

        if hasattr(self, "_box_fill"):
            self._box_fill.setEnabled(not fill_disabled)
        if hasattr(self, "color_term_edits"):
            for key, _tr_key, _label, index in self.COLOR_SPECS:
                edit = self.color_term_edits.get(key)
                if edit is not None:
                    # Kênh Opacity (index == 3) luôn giữ bật để làm mờ/đậm ảnh động!
                    edit.setEnabled(True if index == 3 else (not fill_disabled))
        if hasattr(self, "_box_border"):
            self._box_border.setEnabled(not border_disabled)

        if hasattr(self, "_lbl_mask_notice"):
            if fill_disabled and border_disabled:
                self._lbl_mask_notice.setText(
                    tr(
                        "dialog.mask_display_notice_replace",
                        "Image Mask (Replace) is active: Fill/Line color and Border are muted (Opacity still applies, or enable Tint in Mask).",
                    )
                )
                self._lbl_mask_notice.setVisible(True)
            elif fill_disabled:
                self._lbl_mask_notice.setText(
                    tr(
                        "dialog.mask_display_notice_clip",
                        "Image Mask (Clip to shape) is active: Fill color is muted (Opacity and Border still apply, or enable Tint in Mask).",
                    )
                )
                self._lbl_mask_notice.setVisible(True)
            else:
                self._lbl_mask_notice.setText("")
                self._lbl_mask_notice.setVisible(False)

    # ---------------- Nap / luu thuoc tinh ----------------

    def load_properties(self, model: WidgetModel):
        widget = getattr(self.owner, "widget", None) if self.owner else None
        self._loaded_model = model
        self._preview_shape = self._detect_preview_shape()
        if hasattr(self, "_box_fill"):
            self._box_fill.setTitle(self._fill_group_title())
        self._load_fill(model, widget)
        self._load_alpha(model)
        self._load_color_terms(model, widget)
        self._load_border(model, widget)
        self._load_nets(model)
        if self._supports_border_labels:
            self._load_border_labels(model)
        if widget is None or getattr(widget, "supports_image_mask", False):
            from gui.util.bitmap_mask import read_mask_spec
            spec = read_mask_spec(model)
            self.set_mask_override(spec.is_active, spec.mode, spec.tint)
        else:
            self.set_mask_override(False)
        self._refresh_preview()

    def save_properties(self, model: WidgetModel):
        self._save_fill(model)
        self._save_alpha(model)
        self._save_color_terms(model)
        self._save_border(model)
        self._save_nets(model)
        if self._supports_border_labels:
            self._save_border_labels(model)

    def _load_fill(self, model: WidgetModel, widget):
        raw_color = model.get(ATTR_COLOR, None)
        color = get_color(model, ATTR_COLOR, None)
        if not color and widget is not None:
            color = (getattr(widget, "spring_color", None)
                     or getattr(widget, "line_color", None)
                     or getattr(widget, "fill_color", None)
                     or getattr(widget, "text_color", None)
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

    def _load_color_terms(self, model: WidgetModel, widget):
        """Nạp `colortermr/g/b/alpha` từ file; ô trống hiện kênh màu đang dùng.

        Giống FarbDialogSheet.loadProperties (dòng 78-92): biểu thức thì hiện
        nguyên biểu thức, không có biểu thức thì hiện con số của kênh đó.
        """
        exported_vars = self.get_exported_variables()
        all_vars = self.get_all_model_variables()
        channels = self._channel_values()
        # CL-01: neu file chi co cong thuc mau chung thi 3 o R/G/B cung hien
        # bieu thuc do (khong con "so tinh" danh lua nguoi dung).
        shared_term = ""
        for key in self.SHARED_TERM_KEYS:
            shared_term = (model.get_string(key, "") or "").strip()
            if shared_term:
                break
        self._shared_term = shared_term
        self._shared_channels = set()
        self._touched_term_keys = set()
        self._color_term_sync = True
        try:
            for key, _tr_key, _label, index in self.COLOR_SPECS:
                edit = self.color_term_edits[key]
                legacy = self.LEGACY_TERM_KEYS.get(key)
                term = ((model.get_string(key, "")
                         or (model.get_string(legacy, "") if legacy else ""))
                        or "").strip()
                if not term and shared_term and index < 3:
                    term = shared_term
                    self._shared_channels.add(key)
                # So tinh (khong phai bieu thuc) thi khong danh dau 'isTerm',
                # neu khong mo lai file se tu hien "cong thuc" la con so.
                edit.setProperty("isTerm",
                                 bool(term) and color_channel(term) is None)
                # Danh dau o co term tu model (ke ca so tinh) de
                # _set_terms_from_color khong ghi de khi _refresh_preview.
                edit.setProperty("hasModelTerm", bool(term))
                edit.setText(term or str(channels[index]))
                edit.set_allowed_variables(exported_vars, model_variables=all_vars)
                edit.set_formula_context(doc=self.get_document(), widget=widget)
        finally:
            self._color_term_sync = False

    def _load_border(self, model: WidgetModel, widget):
        # Doc ca key moi 'border_color' lan key truyen thong 'bordercolor'.
        raw_border = model.get(ATTR_BORDER_COLOR, None) or model.get("bordercolor", None)
        color = (get_color(model, ATTR_BORDER_COLOR, None)
                 or get_color(model, "bordercolor", None))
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
        if not self._supports_fill_color:
            return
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

    def _save_color_terms(self, model: WidgetModel):
        """JPAKMA FarbDialogSheet.saveProperties: số → xóa biểu thức (màu tĩnh),
        biểu thức → lưu vào `colortermr/g/b/alpha`."""
        if not self._supports_color_formula:
            return
        terms = self._color_terms()
        shared = getattr(self, "_shared_term", "")
        shared_channels = getattr(self, "_shared_channels", set())
        touched = getattr(self, "_touched_term_keys", set())
        channels = self._channel_values()
        shared_edited = False
        for index, (key, _tr_key, _label, _channel) in enumerate(self.COLOR_SPECS):
            legacy = self.LEGACY_TERM_KEYS.get(key)
            if key in shared_channels:
                if key not in touched:
                    continue          # o chua he duoc cham -> giu key chung
                if terms.get(key, "") == shared:
                    continue          # van chua dung bieu thuc chung
                shared_edited = True  # nguoi dung sua bieu thuc chung
                if key not in terms and index < 3:
                    # Nhap so tinh vao kenh dang dung key chung: ghi gia tri
                    # hien hien thanh bieu thuc rieng kenh de 2 kenh con lai
                    # khong bi mat mau dong theo.
                    terms[key] = str(channels[index])
            if key in terms:
                model.put(key, terms[key])
                if legacy:
                    model.remove(legacy)   # de 1 kenh chi co 1 nguon
            else:
                model.remove(key)
                if legacy:
                    model.remove(legacy)
        # CL-01: key chung bi xoa khi mot kenh cua no duoc nguoi dung sua
        # (nhap so tinh hoac doi bieu thuc) -> neu khong mau van "chay am tham".
        if shared and shared_edited:
            for key in self.SHARED_TERM_KEYS:
                model.remove(key)

    def _save_border(self, model: WidgetModel):
        if not self._supports_border:
            return
        border_changed = (self._initial_border is None
                          or self.current_border != self._initial_border)
        if self._loaded_border is not None or border_changed:
            model.set_color(ATTR_BORDER_COLOR, self.current_border)
            # Ghi ca key khong dau de tuong thich JPAKMA (VectorWidget doc no).
            model.set_color("bordercolor", self.current_border)

        if not self._supports_border_width:
            return
        width = self._effective_width()
        if abs(width - self._initial_width) < 1e-9:
            return  # khong doi do day -> giu nguyen so ghi trong file (ke ca so le / > 20)
        number = int(width) if float(width).is_integer() else width
        model.put(ATTR_BORDER, number)

    def _save_nets(self, model: WidgetModel):
        if not self._supports_border or not self._supports_dashes:
            return
        style = self._current_style()
        if style == self._loaded_style:
            return  # khong dong toi 'dashes' -> giu nguyen pattern goc
        if style == LINE_STYLE_DASH:
            model.put(ATTR_DASHES, DASHES_DASH)
        elif style == LINE_STYLE_DOT:
            model.put(ATTR_DASHES, DASHES_DOT)
        else:
            model.remove(ATTR_DASHES)

    def _load_border_labels(self, model: WidgetModel):
        self._loaded_border_labels = {}
        for attr, edit in self.border_label_edits.items():
            val = str(model.get(attr, "") or "")
            self._loaded_border_labels[attr] = val
            edit.setText(val)

    def _save_border_labels(self, model: WidgetModel):
        for attr, edit in self.border_label_edits.items():
            val = edit.text()
            if val == self._loaded_border_labels.get(attr, "") and not model.contains(attr):
                continue
            if val:
                model.put(attr, val)
            else:
                model.remove(attr)
