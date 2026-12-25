"""
Ánh xạ từ ButtonWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (button.gif).
Nút bấm tương tác trên Canvas hoạt họa.
Được nâng cấp thẩm mỹ 3D Authentic (Metallic gradient, 3D Bevel highlight & Shadow, hiệu ứng lún nút khi click).
"""
import os
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QLinearGradient, QPixmap

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE,
    INPUT_PREFIX_BUTTON, BUTTON_DEFAULT_WIDTH, BUTTON_DEFAULT_HEIGHT,
    BUTTON_COLOR_BG, BUTTON_COLOR_BORDER, BUTTON_COLOR_TEXT,
    BUTTON_GRADIENT_TOP, BUTTON_GRADIENT_MID, BUTTON_GRADIENT_BOT,
    BUTTON_PRESSED_TOP, BUTTON_PRESSED_BOT,
    BUTTON_BEVEL_LIGHT, BUTTON_BEVEL_SHADOW, BUTTON_CORNER_RADIUS,
    ATTR_CLASS, ATTR_TEXT, ATTR_VALUE, ATTR_ICON, ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_DASHES,
)
from util.dash_utils import parse_dash_pattern
from util.shape_style import border_width


class ButtonWidget(Widget):
    """
    Nút bấm tương tác trên Canvas (Ánh xạ từ ButtonWidget.java / button.gif).
    Hỗ trợ nổi khối 3D chân thực, phân biệt rõ ràng với hình chữ nhật thụ động RectWidget,
    kèm phản hồi xúc giác khi nhấp chuột (tactile click feedback).
    """
    PREFIX = INPUT_PREFIX_BUTTON

    def __init__(self, name: str = f"{INPUT_PREFIX_BUTTON}1", parent=None,
                 width: float = BUTTON_DEFAULT_WIDTH, height: float = BUTTON_DEFAULT_HEIGHT):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = True
        self.has_labels = True
        self._is_pressed = False
        self._icon_path_cached = None
        self._icon_pixmap: QPixmap = None

        # Màu/viền khởi tạo khớp 100% với Preview ở tab Display (FarbSheet)
        self.fill_color = QColor(BUTTON_COLOR_BG)
        self.border_color = QColor(BUTTON_COLOR_BORDER)
        self.border_width = 1.0
        if hasattr(self, "model") and self.model and ATTR_CLASS not in self.model.data:
            if not self.model.contains(ATTR_TEXT):
                self.model.put(ATTR_TEXT, self.name)
            if not self.model.contains(ATTR_COLOR):
                self.model.set_color(ATTR_COLOR, self.fill_color)
            if not self.model.contains(ATTR_BORDER_COLOR):
                self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
            if not self.model.contains(ATTR_BORDER):
                self.model.put(ATTR_BORDER, 1)

        self.setCacheMode(self.CacheMode.DeviceCoordinateCache)
        self._init_handles()

    def _resolve_icon_pixmap(self):
        """Nạp và cache QPixmap từ thuộc tính iconfile (ATTR_ICON)."""
        if not hasattr(self, "model") or not self.model:
            return None
        icon_ref = str(self.model.get_string(ATTR_ICON, "") or "").strip()
        if icon_ref == self._icon_path_cached:
            return self._icon_pixmap
        self._icon_path_cached = icon_ref
        self._icon_pixmap = None
        if not icon_ref:
            return None
        from util.resource_manager import get_image_path
        candidates = [icon_ref, get_image_path(os.path.basename(icon_ref))]
        for path in candidates:
            if path and os.path.exists(path):
                pm = QPixmap(path)
                if not pm.isNull():
                    self._icon_pixmap = pm
                    break
        return self._icon_pixmap

    def update_from_model(self):
        self._icon_path_cached = None
        self._icon_pixmap = None
        super().update_from_model()
        if hasattr(self, "model") and self.model:
            c = get_color(self.model, ATTR_COLOR, None)
            if c:
                self.fill_color = QColor(c)
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                self.border_color = QColor(bc)
            self.border_width = border_width(self.model, 1.2)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 1. Vẽ thân nút với dải chuyển sắc Gradient 3D (ưu tiên màu người dùng chọn ở Display nếu có)
        user_col = getattr(self, "_anim_color", None)
        if not (isinstance(user_col, QColor) and user_col.isValid()):
            user_col = get_color(self.model, ATTR_COLOR, None) if (hasattr(self, "model") and self.model) else None

        grad = QLinearGradient(r.topLeft(), r.bottomLeft())
        if isinstance(user_col, QColor) and user_col.isValid():
            if self._is_pressed:
                grad.setColorAt(0.0, user_col.darker(118))
                grad.setColorAt(0.45, user_col)
                grad.setColorAt(1.0, user_col.lighter(108))
            else:
                grad.setColorAt(0.0, user_col.lighter(118))
                grad.setColorAt(0.45, user_col)
                grad.setColorAt(1.0, user_col.darker(112))
        elif self._is_pressed:
            grad.setColorAt(0.0, QColor(BUTTON_PRESSED_TOP))
            grad.setColorAt(0.35, QColor(BUTTON_GRADIENT_MID))
            grad.setColorAt(1.0, QColor(BUTTON_PRESSED_BOT))
        else:
            grad.setColorAt(0.0, QColor(BUTTON_GRADIENT_TOP))
            grad.setColorAt(0.45, QColor(BUTTON_GRADIENT_MID))
            grad.setColorAt(1.0, QColor(BUTTON_GRADIENT_BOT))

        b_col = QColor(BUTTON_COLOR_BORDER)
        b_w = 1.2
        dash_pattern = []
        if hasattr(self, "model") and self.model:
            bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                  or get_color(self.model, "bordercolor", None))
            if bc:
                b_col = QColor(bc)
            b_w = border_width(self.model, 1.2)
            ds = self.model.get_string(ATTR_DASHES, "") or ""
            if ds:
                dash_pattern = parse_dash_pattern(ds)
        if self._is_pressed:
            b_col = b_col.darker(115)

        painter.setBrush(QBrush(grad))
        if b_w > 0:
            pen = QPen(b_col, b_w)
            if dash_pattern:
                pen.setDashPattern(dash_pattern)
            painter.setPen(pen)
        else:
            painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(r, BUTTON_CORNER_RADIUS, BUTTON_CORNER_RADIUS)

        # 2. Đường viền phản quang 3D (Bevel Highlight trên đỉnh / Shadow ở đáy)
        if not self._is_pressed and r.width() > 8 and r.height() > 8:
            bevel_pen = QPen(QColor(BUTTON_BEVEL_LIGHT), 1.0)
            painter.setPen(bevel_pen)
            painter.drawLine(
                QPointF(r.left() + BUTTON_CORNER_RADIUS, r.top() + 1.2),
                QPointF(r.right() - BUTTON_CORNER_RADIUS, r.top() + 1.2)
            )
            shadow_pen = QPen(QColor(BUTTON_BEVEL_SHADOW), 0.9)
            painter.setPen(shadow_pen)
            painter.drawLine(
                QPointF(r.left() + BUTTON_CORNER_RADIUS, r.bottom() - 1.0),
                QPointF(r.right() - BUTTON_CORNER_RADIUS, r.bottom() - 1.0)
            )

        # 3. Khung viền đứt đoạn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), BUTTON_CORNER_RADIUS, BUTTON_CORNER_RADIUS)

        # 4. Biểu tượng (iconfile) + Nhãn văn bản (đồng nhất giữa ô Label và mặt nút ở cả Design lẫn Run)
        text = str(self.model.get(ATTR_TEXT, "") or "")
        bg_ref = user_col if (isinstance(user_col, QColor) and user_col.isValid()) else self.fill_color
        luma = 0.299 * bg_ref.red() + 0.587 * bg_ref.green() + 0.114 * bg_ref.blue()
        text_col = QColor("#F8FAFC") if luma < 128.0 else QColor(BUTTON_COLOR_TEXT)
        icon_pm = self._resolve_icon_pixmap()
        content_rect = r.adjusted(4, 3, -4, -3)
        if self._is_pressed:
            content_rect = content_rect.translated(1.0, 1.0)

        if icon_pm is not None and not icon_pm.isNull():
            icon_side = max(10, int(min(content_rect.height() - 2.0, content_rect.width() * 0.45)))
            scaled_icon = icon_pm.scaled(
                icon_side, icon_side,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            if text:
                gap = 4.0
                painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE, QFont.Weight.Bold))
                fm = painter.fontMetrics()
                tw = fm.horizontalAdvance(str(text))
                total_w = min(content_rect.width(), scaled_icon.width() + gap + tw)
                sx = content_rect.center().x() - total_w / 2.0
                iy = content_rect.center().y() - scaled_icon.height() / 2.0
                painter.drawPixmap(int(sx), int(iy), scaled_icon)
                txt_r = QRectF(sx + scaled_icon.width() + gap, content_rect.top(),
                               max(1.0, content_rect.right() - (sx + scaled_icon.width() + gap)),
                               content_rect.height())
                painter.setPen(QPen(text_col))
                painter.drawText(txt_r, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, str(text))
            else:
                ix = content_rect.center().x() - scaled_icon.width() / 2.0
                iy = content_rect.center().y() - scaled_icon.height() / 2.0
                painter.drawPixmap(int(ix), int(iy), scaled_icon)
        elif text:
            text_rect = r.adjusted(1, 1, 1, 1) if self._is_pressed else r
            painter.setFont(QFont(SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_TITLE, QFont.Weight.Bold))
            painter.setPen(QPen(text_col))
            painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, str(text))

        self._paint_border_labels(painter)
        painter.restore()

    def get_value(self) -> int:
        """Lấy giá trị đếm lần nhấn hiện tại của nút bấm."""
        return int(self.model.get_int(ATTR_VALUE, 0))

    def set_value(self, val):
        """Thiết lập giá trị số của nút bấm (hỗ trợ PASCL / Event Board)."""
        try:
            num = int(round(float(val)))
        except (TypeError, ValueError):
            return
        self.model.put(ATTR_VALUE, num)
        self.update()

    def mousePressEvent(self, event):
        """Xử lý lún nút khi nhấn chuột."""
        if event.button() == Qt.MouseButton.LeftButton:
            if not self._is_design_mode_active():
                self._is_pressed = True
                self.update()
                event.accept()
                return
        try:
            super().mousePressEvent(event)
        except TypeError:
            pass

    def click(self):
        """Kích hoạt hành vi bấm nút theo chương trình hoặc kiểm thử."""
        self._is_pressed = True
        self.mouseReleaseEvent(None)

    def mouseReleaseEvent(self, event=None):
        """Xử lý nảy nút và tăng biến đếm giá trị khi nhả chuột (tương tự ButtonWidget.java)."""
        is_left = True if event is None else (event.button() == Qt.MouseButton.LeftButton)
        if is_left:
            if self._is_pressed:
                self._is_pressed = False
                val = int(self.model.get(ATTR_VALUE, 0)) + 1
                self.model.put(ATTR_VALUE, val)
                self.update()
                try:
                    from pme.pme_engine import PMEEngine
                    engine = PMEEngine.get_instance()
                    if engine:
                        engine.update_variable(self.name, val)
                except Exception:
                    pass
        if event is not None:
            try:
                super().mouseReleaseEvent(event)
            except Exception:
                pass

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính cho ButtonWidget (ButtonDialogSheet, OrtSheet, FarbSheet, OnChangeScriptSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.button_dialog_sheet import ButtonDialogSheet
        from gui.dlg.on_change_script_sheet import OnChangeScriptSheet
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(ButtonDialogSheet(pd))
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        # JPAKMA InteractiveWidgetBase: tab Event script luon them cuoi (BACK).
        pd.add_sheet(OnChangeScriptSheet(pd))
        return pd

