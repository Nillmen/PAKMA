"""
Ánh xạ từ FarbSheet.java / FarbDialog.java trong de.uniwuerzburg.physik.pakma.gui.dlg.
Tab cấu hình Màu sắc (Fill Color, Border Color), Độ trong suốt (Alpha) và Kiểu nét vẽ.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton,
    QColorDialog, QSlider, QComboBox, QFrame, QGroupBox
)
from PyQt6.QtGui import QColor, QPainter, QPixmap, QIcon, QPen
from PyQt6.QtCore import Qt

from gui.dlg.property_dialog_sheet import PropertyDialogSheet
from model.widget_model import WidgetModel
from util.constants import (
    TAB_COLOR, LBL_FILL_COLOR, LBL_BORDER_COLOR, LBL_OPACITY,
    LBL_LINE_STYLE, LINE_STYLE_SOLID, LINE_STYLE_DASH, LINE_STYLE_DOT,
    ATTR_COLOR, ATTR_BORDER_COLOR, ATTR_ALPHA, ATTR_DASHES,
    SWATCH_PALETTE_COLORS, DEFAULT_FILL_COLOR, DEFAULT_BORDER_COLOR,
    COLOR_TEXT_WHITE, COLOR_TEXT_BLACK, COLOR_CHECKER_LIGHT, COLOR_CHECKER_DARK,
    BTN_CUSTOM_COLOR, BTN_CHOOSE_BORDER_COLOR,
    DLG_TITLE_CHOOSE_FILL_COLOR, DLG_TITLE_CHOOSE_BORDER_COLOR
)


from gui.dlg.color_preview_widget import ColorPreviewWidget
from util.i18n import tr

__all__ = ["FarbSheet", "ColorPreviewWidget"]


class FarbSheet(PropertyDialogSheet):
    """
    Tab thuộc tính Màu sắc & Trong suốt (Ánh xạ 1:1 từ FarbSheet.java).
    """
    PRESET_COLORS = SWATCH_PALETTE_COLORS

    def __init__(self, owner=None, title: str = TAB_COLOR, parent=None):
        super().__init__(owner=owner, title=title, parent=parent)

        self.current_fill = QColor(DEFAULT_FILL_COLOR)
        self.current_border = QColor(DEFAULT_BORDER_COLOR)
        self.current_alpha = 255

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # 1. Khung Màu nền (Fill Color)
        box_fill = self.create_sub_panel(tr('dialog.lbl_fill_color', LBL_FILL_COLOR))
        v_fill = QVBoxLayout(box_fill)
        v_fill.setContentsMargins(12, 14, 12, 10)
        v_fill.setSpacing(8)

        # Bảng màu mẫu (Swatches)
        grid_swatches = QGridLayout()
        grid_swatches.setSpacing(4)
        for i, hex_c in enumerate(self.PRESET_COLORS):
            btn = QPushButton(box_fill)
            btn.setObjectName("swatchButton")
            btn.setFixedSize(24, 24)
            pix = QPixmap(18, 18)
            pix.fill(QColor(hex_c))
            btn.setIcon(QIcon(pix))
            btn.clicked.connect(lambda _, c=hex_c: self._set_fill_from_preset(c))
            grid_swatches.addWidget(btn, i // 6, i % 6)

        v_fill.addLayout(grid_swatches)

        # Nút chọn màu tùy ý và Xem trước
        h_custom = QHBoxLayout()
        self.btn_custom_fill = QPushButton(tr('dialog.btn_custom_color', BTN_CUSTOM_COLOR), box_fill)
        self.btn_custom_fill.clicked.connect(self._choose_custom_fill)
        h_custom.addWidget(self.btn_custom_fill)

        self.preview = ColorPreviewWidget(box_fill)
        h_custom.addWidget(self.preview)
        v_fill.addLayout(h_custom)

        layout.addWidget(box_fill)

        # 2. Khung Độ trong suốt (Opacity / Alpha)
        box_alpha = self.create_sub_panel(tr('dialog.lbl_opacity', LBL_OPACITY))
        h_alpha = QHBoxLayout(box_alpha)
        h_alpha.setContentsMargins(12, 14, 12, 10)
        h_alpha.setSpacing(10)

        self.slider_alpha = QSlider(Qt.Orientation.Horizontal, box_alpha)
        self.slider_alpha.setRange(0, 255)
        self.slider_alpha.setValue(255)
        self.slider_alpha.valueChanged.connect(self._on_alpha_changed)

        self.lbl_alpha_val = QLabel("100%", box_alpha)
        self.lbl_alpha_val.setFixedWidth(40)

        h_alpha.addWidget(self.slider_alpha)
        h_alpha.addWidget(self.lbl_alpha_val)
        layout.addWidget(box_alpha)

        # 3. Khung Viền & Nét vẽ (Border & Line Style)
        box_border = self.create_sub_panel(tr('dialog.lbl_border_color', LBL_BORDER_COLOR))
        h_border = QHBoxLayout(box_border)
        h_border.setContentsMargins(12, 14, 12, 10)
        h_border.setSpacing(10)

        self.btn_border_color = QPushButton(tr('dialog.btn_choose_border_color', BTN_CHOOSE_BORDER_COLOR), box_border)
        self.btn_border_color.clicked.connect(self._choose_border_color)
        h_border.addWidget(self.btn_border_color)

        lbl_style = QLabel(tr('dialog.lbl_line_style', LBL_LINE_STYLE), box_border)
        h_border.addWidget(lbl_style)

        self.combo_style = QComboBox(box_border)
        self.combo_style.addItems([LINE_STYLE_SOLID, LINE_STYLE_DASH, LINE_STYLE_DOT])
        h_border.addWidget(self.combo_style)

        layout.addWidget(box_border)
        layout.addStretch()

        self._refresh_preview()

    def _set_fill_from_preset(self, hex_color: str):
        self.current_fill = QColor(hex_color)
        self.current_fill.setAlpha(self.current_alpha)
        self._refresh_preview()

    def _choose_custom_fill(self):
        col = QColorDialog.getColor(self.current_fill, self, tr('dialog.dlg_choose_fill_color', DLG_TITLE_CHOOSE_FILL_COLOR))
        if col.isValid():
            self.current_fill = col
            self.current_fill.setAlpha(self.current_alpha)
            self._refresh_preview()

    def _choose_border_color(self):
        col = QColorDialog.getColor(self.current_border, self, tr('dialog.dlg_choose_border_color', DLG_TITLE_CHOOSE_BORDER_COLOR))
        if col.isValid():
            self.current_border = col
            self._refresh_preview()

    def _on_alpha_changed(self, value: int):
        self.current_alpha = value
        self.current_fill.setAlpha(value)
        pct = int((value / 255.0) * 100)
        self.lbl_alpha_val.setText(f"{pct}%")
        self._refresh_preview()

    def _refresh_preview(self):
        self.preview.set_colors(self.current_fill, self.current_border)

    def load_properties(self, model: WidgetModel):
        target_widget = getattr(self.owner, "widget", None) if self.owner else None

        # 1. Fill color / màu vẽ chính
        c = model.get_color(ATTR_COLOR, None)
        if not c and target_widget:
            c = getattr(target_widget, "spring_color", None) or \
                getattr(target_widget, "fill_color", None) or \
                getattr(target_widget, "line_color", None) or \
                getattr(target_widget, "color", None)
            if not c and hasattr(target_widget, "curves"): # GraphWidget
                from util.constants import GRAPH_COLOR_BG
                c = GRAPH_COLOR_BG

        if c:
            self.current_fill = QColor(c)
        else:
            self.current_fill = QColor(DEFAULT_FILL_COLOR)

        # 2. Alpha
        a = model.get_int(ATTR_ALPHA, -1)
        if a >= 0:
            self.current_alpha = a
        else:
            self.current_alpha = self.current_fill.alpha()
        self.slider_alpha.setValue(self.current_alpha)
        self.current_fill.setAlpha(self.current_alpha)

        # 3. Border color / màu viền
        bc = model.get_color(ATTR_BORDER_COLOR, None)
        if not bc and target_widget:
            bc = getattr(target_widget, "border_color", None) or \
                 getattr(target_widget, "head_color", None)
            if not bc and hasattr(target_widget, "curves"): # GraphWidget
                from util.constants import GRAPH_COLOR_BORDER
                bc = GRAPH_COLOR_BORDER

        if bc:
            self.current_border = QColor(bc)
        else:
            self.current_border = QColor(DEFAULT_BORDER_COLOR)

        # 4. Dashes
        dashes = model.get_string(ATTR_DASHES, "")
        if dashes:
            self.combo_style.setCurrentText(LINE_STYLE_DASH)
        else:
            self.combo_style.setCurrentText(LINE_STYLE_SOLID)

        self._refresh_preview()


    def save_properties(self, model: WidgetModel):
        # Lưu Color (chuỗi hex hoặc QColor)
        model.set_color(ATTR_COLOR, self.current_fill)
        model.set_color(ATTR_BORDER_COLOR, self.current_border)
        model.put(ATTR_ALPHA, self.current_alpha)

        # Lưu kiểu nét
        if self.combo_style.currentText() == LINE_STYLE_DASH:
            model.put(ATTR_DASHES, "4,4")
        elif self.combo_style.currentText() == LINE_STYLE_DOT:
            model.put(ATTR_DASHES, "2,2")
        elif "headdesign" not in model.data and "footdesign" not in model.data:
            model.remove(ATTR_DASHES)
