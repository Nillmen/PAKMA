"""
Ánh xạ từ MouseMeasureWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget.
Dụng cụ đo lường tọa độ chuột (Mouse Measure Tool) phục vụ các bài thí nghiệm vật lý tương tác.
"""
import os
import time
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPixmap, QCursor

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from util.dash_utils import parse_dash_pattern
from util.resource_manager import get_image_path
from util.shape_style import border_width
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    GAUGE_PREFIX_MOUSE, MOUSE_MEASURE_DEFAULT_SIZE,
    MOUSE_MEASURE_COLOR_BG, MOUSE_MEASURE_COLOR_BORDER,
    TEXT_COLOR_TEXT, ATTR_COLOR, ATTR_BORDER_COLOR, ATTR_DASHES,
    Icons
)


class MouseMeasureWidget(Widget):
    """
    Dụng cụ đo tọa độ chuột trên Canvas (Ánh xạ từ MouseMeasureWidget.java / mouse.gif).
    """
    PREFIX = GAUGE_PREFIX_MOUSE
    _cached_icon_pixmap: Optional[QPixmap] = None
    _icon_loaded: bool = False

    def __init__(self, name: str = f"{GAUGE_PREFIX_MOUSE}1", parent=None,
                 width: float = MOUSE_MEASURE_DEFAULT_SIZE, height: float = MOUSE_MEASURE_DEFAULT_SIZE):
        super().__init__(name=name, parent=parent, width=width, height=height)
        self.is_resizable = False  # Kích thước cố định của icon đo chuột
        self.has_labels = True
        self.fill_color = QColor(MOUSE_MEASURE_COLOR_BG)
        self.border_color = QColor(MOUSE_MEASURE_COLOR_BORDER)
        self._last_sample_ts: float = 0.0

        # Cấu hình thuộc tính đo chuột mặc định
        if not self.model.contains("active"):
            self.model.put("active", True)
            self.model.put("delay", 50)
            self.model.put("mouseX", 0.0)
            self.model.put("mouseY", 0.0)

    def get_mouse_x(self) -> float:
        try:
            return float(self.model.get("mouseX", 0.0))
        except (TypeError, ValueError):
            return 0.0

    def get_mouse_y(self) -> float:
        try:
            return float(self.model.get("mouseY", 0.0))
        except (TypeError, ValueError):
            return 0.0

    def get_value(self) -> float:
        """Giá trị đo hiện tại (trục X của con trỏ, tương thích `<mouse>.getValue()`)."""
        return self.get_mouse_x()

    def sample_cursor(self, scene_pos: QPointF) -> tuple[float, float]:
        """Ghi nhận toạ độ chuột trên Scene (quy đổi sang hệ toạ độ gắn kèm hoặc Y-hướng-lên)."""
        from util.coord_convention import y_scene_to_user
        coord_w = self._resolve_coord_widget()
        if coord_w is not None and hasattr(coord_w, "to_world"):
            mx, my = coord_w.to_world(float(scene_pos.x()), float(scene_pos.y()))
        else:
            mx = float(scene_pos.x())
            my = float(y_scene_to_user(float(scene_pos.y())))
        self.model.put("mouseX", mx)
        self.model.put("mouseY", my)
        try:
            from pme.pme_engine import PMEEngine
            engine = PMEEngine.get_instance()
            if engine:
                engine.update_variable(f"{self.name}_x", mx)
                engine.update_variable(f"{self.name}_y", my)
                engine.update_variable(self.name, mx)
        except Exception:
            pass
        return mx, my

    def apply_simulation_step(self, t: float, variables: Optional[dict] = None,
                              *, skip_graph: bool = False):
        """Lấy mẫu vị trí con trỏ chuột theo chu kỳ `delay` (ms) khi `active` đang bật."""
        super().apply_simulation_step(t, variables, skip_graph=skip_graph)
        if not (hasattr(self, "model") and self.model and self.model.get_bool("active", True)):
            return
        try:
            delay_ms = max(10, int(self.model.get_int("delay", 50)))
        except (TypeError, ValueError):
            delay_ms = 50
        now = time.monotonic()
        if (now - self._last_sample_ts) * 1000.0 < delay_ms:
            return
        sc = self.scene()
        views = sc.views() if sc is not None else []
        if not views:
            return
        view = views[0]
        try:
            vp_pos = view.viewport().mapFromGlobal(QCursor.pos())
            if view.viewport().rect().contains(vp_pos):
                scene_pos = view.mapToScene(vp_pos)
                self._last_sample_ts = now
                self.sample_cursor(scene_pos)
        except Exception:
            pass

    def update_from_model(self):
        """Đồng bộ thuộc tính từ model và đặt lại mốc thời gian lấy mẫu khi kết thúc/reset mô phỏng."""
        super().update_from_model()
        self._last_sample_ts = 0.0

    def create_property_dialog(self, parent=None):
        """Hộp thoại thuộc tính cho MouseMeasureWidget (MouseMeasureDialogSheet, OrtSheet, FarbSheet, OnChangeScriptSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.mouse_measure_dialog_sheet import MouseMeasureDialogSheet
        from gui.dlg.ort_sheet import OrtSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet
        from gui.dlg.on_change_script_sheet import OnChangeScriptSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        pd.add_sheet(OrtSheet(pd))
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        pd.add_sheet(MouseMeasureDialogSheet(pd), PropertyDialog.FRONT)
        # JPAKMA InteractiveWidgetBase: tab Event script luon them cuoi (BACK).
        pd.add_sheet(OnChangeScriptSheet(pd))
        return pd

    @classmethod
    def _get_icon_pixmap(cls) -> Optional[QPixmap]:
        if not cls._icon_loaded:
            cls._icon_loaded = True
            img_path = get_image_path(Icons.GAUGE_MOUSE)
            if os.path.exists(img_path):
                pm = QPixmap(img_path)
                if not pm.isNull():
                    cls._cached_icon_pixmap = pm
        return cls._cached_icon_pixmap

    def boundingRect(self) -> QRectF:
        """Mở rộng boundingRect để không cắt 4 nhãn biên."""
        return self._expand_bounding_rect_for_labels(super().boundingRect())

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        r = self.rect()

        # 0. Nền & viền tùy chỉnh từ tab Display (nếu người dùng cấu hình)
        anim = getattr(self, "_anim_color", None)
        bg_col = anim if (isinstance(anim, QColor) and anim.isValid()) else (
            get_color(self.model, ATTR_COLOR, None) if (hasattr(self, "model") and self.model) else None
        )
        bw = border_width(self.model, 0.0) if (hasattr(self, "model") and self.model) else 0.0
        if bg_col is not None or bw > 0:
            painter.setBrush(QBrush(bg_col) if bg_col is not None else Qt.BrushStyle.NoBrush)
            if bw > 0:
                bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                      or get_color(self.model, "bordercolor", None)
                      or QColor(MOUSE_MEASURE_COLOR_BORDER))
                pen = QPen(bc, bw)
                ds = self.model.get_string(ATTR_DASHES, "") or ""
                if ds:
                    dp = parse_dash_pattern(ds)
                    if dp:
                        pen.setDashPattern(dp)
                painter.setPen(pen)
            else:
                painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(r, 6.0, 6.0)

        # 1. Vẽ icon chuột (đã cache) từ resources/images/mouse.gif
        pix = self._get_icon_pixmap()

        if pix and not pix.isNull():
            # Căn giữa pixmap trong khung
            px = r.x() + (r.width() - pix.width()) / 2.0
            py = r.y() + (r.height() - pix.height()) / 2.0
            painter.drawPixmap(int(px), int(py), pix)
        else:
            # Fallback: Vẽ hình vector chuột máy tính thanh lịch
            body_r = r.adjusted(4.0, 3.0, -4.0, -3.0)
            painter.setBrush(QBrush(bg_col if bg_col is not None else QColor(MOUSE_MEASURE_COLOR_BG)))
            painter.setPen(QPen(QColor(MOUSE_MEASURE_COLOR_BORDER), 1.5))
            painter.drawRoundedRect(body_r, 8.0, 8.0)

            # Rãnh phân cách 2 phím chuột
            mid_x = body_r.center().x()
            split_y = body_r.top() + body_r.height() * 0.4
            painter.drawLine(QPointF(mid_x, body_r.top()), QPointF(mid_x, split_y))
            painter.drawLine(QPointF(body_r.left(), split_y), QPointF(body_r.right(), split_y))

            # Con lăn chuột (Scroll Wheel)
            wheel_r = QRectF(mid_x - 1.5, body_r.top() + 3.0, 3.0, 6.0)
            painter.setBrush(QBrush(QColor(TEXT_COLOR_TEXT)))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(wheel_r, 1.0, 1.0)

        # Viền chọn khi đối tượng được chọn
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_SELECTION_BORDER), 1.2, Qt.PenStyle.DashLine))
            sel_fill = QColor(COLOR_SELECTION_FILL)
            sel_fill.setAlpha(SELECTION_FILL_ALPHA)
            painter.setBrush(QBrush(sel_fill))
            painter.drawRect(r.adjusted(1, 1, -1, -1))

        self._paint_border_labels(painter)
        painter.restore()
