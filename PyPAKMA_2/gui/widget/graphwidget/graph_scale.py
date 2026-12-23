"""
Ánh xạ từ GraphScale.java trong de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.
Quản lý hệ thống thang đo tọa độ khoa học (Tọa độ X/Y, min, max, vạch chia, lưới tọa độ, màu sắc).
"""
import math
from typing import Tuple
from PyQt6.QtCore import QPointF, QRectF
from PyQt6.QtGui import QColor

from gui.util.color_codec import get_color

from util.constants import (
    ATTR_SCALE_ANAME, ATTR_SCALE_XMIN, ATTR_SCALE_XMAX, ATTR_SCALE_XSTEP,
    ATTR_SCALE_YMIN, ATTR_SCALE_YMAX, ATTR_SCALE_YSTEP,
    ATTR_SCALE_POS_X_AXIS, ATTR_SCALE_POS_Y_AXIS,
    ATTR_SCALE_LABEL_X, ATTR_SCALE_LABEL_Y,
    ATTR_SCALE_SCHRIFT_X, ATTR_SCALE_SCHRIFT_Y,
    ATTR_SCALE_GRID_X, ATTR_SCALE_GRID_Y,
    ATTR_SCALE_GRID_WIDTH, ATTR_SCALE_GRID_HEIGHT,
    ATTR_SCALE_GENTLE_GRID, ATTR_SCALE_AUTOSCALING,
    ATTR_SCALE_SHOW_MARGINS, ATTR_SCALE_SCI_NOT,
    ATTR_SCALE_AXES_COLOR, ATTR_SCALE_GRID_COLOR, ATTR_SCALE_TEXT_COLOR,
    POS_X_AXIS_TOP, POS_X_AXIS_BOTTOM, POS_X_AXIS_ORIGIN,
    POS_Y_AXIS_LEFT, POS_Y_AXIS_RIGHT, POS_Y_AXIS_ORIGIN,
    SCHRIFT_X_TOP, SCHRIFT_X_BOTTOM, SCHRIFT_Y_LEFT, SCHRIFT_Y_RIGHT,
    GRAPH_COLOR_AXIS, GRAPH_COLOR_GRID, GRAPH_COLOR_TEXT
)
from util.math_util import format_axis_label
from util.scale_ticks import tick_values


class GraphScale:
    """
    Hệ trục và thang đo tọa độ của GraphWidget.
    Hỗ trợ chuyển đổi qua lại giữa tọa độ vật lý (World) và tọa độ hiển thị màn hình (Screen).
    """

    def __init__(self, name: str = "scale1"):
        self.name: str = name
        self.x_min: float = -10.0
        self.x_max: float = 10.0
        self.x_step: float = 0.0
        self.y_min: float = -10.0
        self.y_max: float = 10.0
        self.y_step: float = 0.0

        # Vị trí hiển thị trục (0: trên/trái, 1: dưới/phải, 2: tại điểm 0)
        # theo đúng GraphScale.java: POS_XACHSE_* / POS_YACHSE_*
        self.pos_x_axis: int = POS_X_AXIS_ORIGIN
        self.pos_y_axis: int = POS_Y_AXIS_ORIGIN

        # Nhãn tên trục
        self.label_x: str = "x"
        self.label_y: str = "y"

        # Hiển thị số vạch chia (0: trên/trái, 1: dưới/phải)
        self.schrift_x: int = SCHRIFT_X_BOTTOM
        self.schrift_y: int = SCHRIFT_Y_LEFT

        # Lưới tọa độ: grid_x/grid_y là bề rộng/bề cao MỘT ô lưới
        # (đơn vị giá trị, 0 = tự chia theo x_step/y_step)
        self.grid_x: float = 0.0
        self.grid_y: float = 0.0
        self.show_grid: bool = True
        self.gentle_grid: bool = False
        self.auto_scale: bool = False

        # Hiện giá trị ở hai đầu mút trục / nhãn kiểu khoa học
        self.show_margins: bool = False
        self.sci_not: bool = False

        # Màu sắc hiển thị
        self.axes_color: str = GRAPH_COLOR_AXIS
        self.grid_color: str = GRAPH_COLOR_GRID
        self.text_color: str = GRAPH_COLOR_TEXT

        # Biên thiết kế gốc & phạm vi dữ liệu thực tế cho autoscaling
        self._design_xmin: float = self.x_min
        self._design_xmax: float = self.x_max
        self._design_ymin: float = self.y_min
        self._design_ymax: float = self.y_max
        self._auto_bounds_initialized: bool = False
        self._data_xmin = None
        self._data_xmax = None
        self._data_ymin = None
        self._data_ymax = None

    def to_screen(self, px: float, py: float, plot_rect: QRectF) -> QPointF:
        """Chuyển đổi tọa độ vật lý (px, py) sang tọa độ màn hình QPointF(sx, sy) trong plot_rect.

        Hỗ trợ trục đảo (x_max < x_min hoặc y_max < y_min); chỉ chặn khoảng suy biến |d| <= 1e-12.
        """
        dx = self.x_max - self.x_min
        dy = self.y_max - self.y_min
        if abs(dx) <= 1e-12:
            dx = 1.0
        if abs(dy) <= 1e-12:
            dy = 1.0

        sx = plot_rect.left() + (px - self.x_min) / dx * plot_rect.width()
        sy = plot_rect.bottom() - (py - self.y_min) / dy * plot_rect.height()
        return QPointF(sx, sy)

    def to_world(self, sx: float, sy: float, plot_rect: QRectF) -> Tuple[float, float]:
        """Chuyển đổi tọa độ màn hình pixel (sx, sy) sang tọa độ vật lý (px, py)."""
        w = plot_rect.width() if abs(plot_rect.width()) > 1e-12 else 1.0
        h = plot_rect.height() if abs(plot_rect.height()) > 1e-12 else 1.0
        dx = self.x_max - self.x_min
        dy = self.y_max - self.y_min
        if abs(dx) <= 1e-12:
            dx = 1.0
        if abs(dy) <= 1e-12:
            dy = 1.0

        px = self.x_min + (sx - plot_rect.left()) / w * dx
        py = self.y_min + (plot_rect.bottom() - sy) / h * dy
        return (px, py)

    def load_from_model(self, model, prefix: str):
        """Nạp thuộc tính từ WidgetModel với tiền tố scale{index}_."""
        self.name = str(model.get(f"{prefix}_{ATTR_SCALE_ANAME}", self.name))
        self.x_min = float(model.get(f"{prefix}_{ATTR_SCALE_XMIN}", self.x_min))
        self.x_max = float(model.get(f"{prefix}_{ATTR_SCALE_XMAX}", self.x_max))
        self.x_step = float(model.get(f"{prefix}_{ATTR_SCALE_XSTEP}", self.x_step))
        self.y_min = float(model.get(f"{prefix}_{ATTR_SCALE_YMIN}", self.y_min))
        self.y_max = float(model.get(f"{prefix}_{ATTR_SCALE_YMAX}", self.y_max))
        self.y_step = float(model.get(f"{prefix}_{ATTR_SCALE_YSTEP}", self.y_step))

        self.pos_x_axis = int(model.get(f"{prefix}_{ATTR_SCALE_POS_X_AXIS}", self.pos_x_axis))
        self.pos_y_axis = int(model.get(f"{prefix}_{ATTR_SCALE_POS_Y_AXIS}", self.pos_y_axis))
        # Tệp do PyPAKMA < 0.7.21 lưu luôn ghi posxachse=2 / posyachse=1 dù hai
        # khoá này chưa từng được dùng khi vẽ (trục luôn vẽ tại gốc toạ độ).
        # Nhận ra tệp cũ qua việc có khoá gridx/gridy (chỉ PyPAKMA ghi) mà
        # chưa có gridwidth/gridheight -> đọc về mặc định "tại gốc" để hình
        # không đổi so với trước.
        legacy_pakma_pos = (
            not model.contains(f"{prefix}_{ATTR_SCALE_GRID_WIDTH}")
            and not model.contains(f"{prefix}_{ATTR_SCALE_GRID_HEIGHT}")
            and (model.contains(f"{prefix}_{ATTR_SCALE_GRID_X}")
                 or model.contains(f"{prefix}_{ATTR_SCALE_GRID_Y}"))
        )
        if legacy_pakma_pos:
            self.pos_x_axis = POS_X_AXIS_ORIGIN
            self.pos_y_axis = POS_Y_AXIS_ORIGIN
        self.label_x = str(model.get(f"{prefix}_textxachse", model.get(f"{prefix}_{ATTR_SCALE_LABEL_X}", self.label_x)))
        self.label_y = str(model.get(f"{prefix}_textyachse", model.get(f"{prefix}_{ATTR_SCALE_LABEL_Y}", self.label_y)))

        self.schrift_x = int(model.get(f"{prefix}_{ATTR_SCALE_SCHRIFT_X}", self.schrift_x))
        self.schrift_y = int(model.get(f"{prefix}_{ATTR_SCALE_SCHRIFT_Y}", self.schrift_y))

        grid_w = model.get(f"{prefix}_{ATTR_SCALE_GRID_WIDTH}", None)
        if grid_w is None:
            grid_w = model.get(f"{prefix}_{ATTR_SCALE_GRID_X}", self.grid_x)
        grid_h = model.get(f"{prefix}_{ATTR_SCALE_GRID_HEIGHT}", None)
        if grid_h is None:
            grid_h = model.get(f"{prefix}_{ATTR_SCALE_GRID_Y}", self.grid_y)
        self.grid_x = float(grid_w)
        self.grid_y = float(grid_h)
        self.gentle_grid = bool(int(model.get(f"{prefix}_{ATTR_SCALE_GENTLE_GRID}", 1 if self.gentle_grid else 0)))
        self.show_margins = bool(int(model.get(
            f"{prefix}_{ATTR_SCALE_SHOW_MARGINS}", 1 if self.show_margins else 0)))
        self.sci_not = bool(int(model.get(
            f"{prefix}_{ATTR_SCALE_SCI_NOT}", 1 if self.sci_not else 0)))
        grid_val = model.get(f"{prefix}_gridon", None)
        if grid_val is not None:
            self.show_grid = bool(int(grid_val))
        auto_val = model.get(f"{prefix}_{ATTR_SCALE_AUTOSCALING}", None)
        if auto_val is None:
            auto_val = model.get(f"{prefix}_automarginon", 1 if self.auto_scale else 0)
        self.auto_scale = bool(int(auto_val))
        self._design_xmin = self.x_min
        self._design_xmax = self.x_max
        self._design_ymin = self.y_min
        self._design_ymax = self.y_max
        self._auto_bounds_initialized = False
        self._data_xmin = None
        self._data_xmax = None
        self._data_ymin = None
        self._data_ymax = None

        ax_col = get_color(model, f"{prefix}_coloraxis", None) or get_color(model, f"{prefix}_{ATTR_SCALE_AXES_COLOR}", None)
        if ax_col:
            self.axes_color = ax_col.name()

        gr_col = get_color(model, f"{prefix}_colorgrid", None) or get_color(model, f"{prefix}_{ATTR_SCALE_GRID_COLOR}", None)
        if gr_col:
            self.grid_color = gr_col.name()

        tx_col = get_color(model, f"{prefix}_colortext", None) or get_color(model, f"{prefix}_{ATTR_SCALE_TEXT_COLOR}", None)
        if tx_col:
            self.text_color = tx_col.name()

    @staticmethod
    def _nice_ceil(val: float) -> float:
        """Làm tròn lên giá trị dương tới mốc đẹp {1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10} x 10^n."""
        if not math.isfinite(val) or val <= 0.0:
            return 1.0
        exp = math.floor(math.log10(val))
        base = 10.0 ** exp
        mantissa = val / base
        for m in (1.0, 1.2, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0):
            if m >= mantissa - 1e-12:
                return m * base
        return 10.0 * base

    @classmethod
    def _compute_auto_axis(
        cls,
        dmin: float,
        dmax: float,
        design_min: float = 0.0,
        design_max: float = 1.0,
    ) -> Tuple[float, float]:
        """Tính (vmin, vmax) theo dữ liệu thực tế [dmin, dmax], chuẩn GraphScale.java.

        - Dữ liệu không âm (dmin >= 0) KHÔNG BAO GIỜ tự mở rộng sang miền âm:
          cận dưới là 0 (hoặc design_min nếu người dùng cố ý đặt design_min > 0 <= dmin).
        - Dữ liệu không dương (dmax <= 0) không mở sang miền dương.
        - Dữ liệu có cả âm lẫn dương: mở tròn đều hai phía theo mốc đẹp.
        """
        # Triệt sai số dấu phẩy động cỡ 1e-12 quanh gốc 0 so với biên đối diện
        if dmin < 0.0 and dmax > 0.0 and abs(dmin) <= 1e-12 * dmax:
            dmin = 0.0
        elif dmax > 0.0 and dmin < 0.0 and abs(dmax) <= 1e-12 * abs(dmin):
            dmax = 0.0

        if dmin >= 0.0:
            vmin = design_min if (design_min > 0.0 and dmin >= design_min) else 0.0
            if dmax <= vmin:
                vmax = design_max if (design_max > vmin and dmax == 0.0 and design_min > 0.0) else (vmin + 1.0)
            else:
                vmax = cls._nice_ceil(dmax)
                if vmax <= vmin:
                    vmax = vmin + cls._nice_ceil(max(1.0, dmax - vmin))
            return (vmin, vmax)

        if dmax <= 0.0:
            vmax = design_max if (design_max < 0.0 and dmax <= design_max) else 0.0
            if dmin >= vmax:
                vmin = vmax - 1.0
            else:
                vmin = -cls._nice_ceil(abs(dmin))
                if vmin >= vmax:
                    vmin = vmax - cls._nice_ceil(max(1.0, vmax - dmin))
            return (vmin, vmax)

        return (-cls._nice_ceil(abs(dmin)), cls._nice_ceil(dmax))

    def reset_auto_bounds(self, model=None, prefix: str = ""):
        """Đặt lại bộ theo dõi autoscaling và khôi phục biên thiết kế của thang đo."""
        self._auto_bounds_initialized = False
        self._data_xmin = None
        self._data_xmax = None
        self._data_ymin = None
        self._data_ymax = None
        if model is not None and prefix:
            self.x_min = float(model.get(f"{prefix}_{ATTR_SCALE_XMIN}", self._design_xmin))
            self.x_max = float(model.get(f"{prefix}_{ATTR_SCALE_XMAX}", self._design_xmax))
            self.y_min = float(model.get(f"{prefix}_{ATTR_SCALE_YMIN}", self._design_ymin))
            self.y_max = float(model.get(f"{prefix}_{ATTR_SCALE_YMAX}", self._design_ymax))
            self._design_xmin, self._design_xmax = self.x_min, self.x_max
            self._design_ymin, self._design_ymax = self.y_min, self.y_max
        else:
            self.x_min, self.x_max = self._design_xmin, self._design_xmax
            self.y_min, self.y_max = self._design_ymin, self._design_ymax

    def update_auto_bounds(self, px: float, py: float):
        """Tự động mở rộng biên trục tọa độ theo dữ liệu thực tế (Ánh xạ từ GraphScale.java updateKOS).

        Không tự chèn phần âm (-1.0, -0.1) khi dữ liệu hoàn toàn không âm.
        """
        if not (math.isfinite(px) and math.isfinite(py)):
            return
        changed_x = False
        changed_y = False
        if not getattr(self, "_auto_bounds_initialized", False):
            # Ghi nhận biên thiết kế ngay trước lần autoscale đầu tiên
            self._design_xmin = self.x_min
            self._design_xmax = self.x_max
            self._design_ymin = self.y_min
            self._design_ymax = self.y_max
            self._auto_bounds_initialized = True
            self._data_xmin = px
            self._data_xmax = px
            self._data_ymin = py
            self._data_ymax = py
            changed_x = True
            changed_y = True
        else:
            if self._data_xmin is None or px < self._data_xmin:
                self._data_xmin = px
                changed_x = True
            if self._data_xmax is None or px > self._data_xmax:
                self._data_xmax = px
                changed_x = True
            if self._data_ymin is None or py < self._data_ymin:
                self._data_ymin = py
                changed_y = True
            if self._data_ymax is None or py > self._data_ymax:
                self._data_ymax = py
                changed_y = True

        if changed_x:
            self.x_min, self.x_max = self._compute_auto_axis(
                self._data_xmin, self._data_xmax,
                getattr(self, "_design_xmin", 0.0),
                getattr(self, "_design_xmax", 1.0),
            )
        if changed_y:
            self.y_min, self.y_max = self._compute_auto_axis(
                self._data_ymin, self._data_ymax,
                getattr(self, "_design_ymin", 0.0),
                getattr(self, "_design_ymax", 1.0),
            )

    def save_to_model(self, model, prefix: str):
        """Lưu thuộc tính vào WidgetModel với tiền tố scale{index}_."""
        model.put(f"{prefix}_{ATTR_SCALE_ANAME}", self.name)
        model.put(f"{prefix}_{ATTR_SCALE_XMIN}", self.x_min)
        model.put(f"{prefix}_{ATTR_SCALE_XMAX}", self.x_max)
        model.put(f"{prefix}_{ATTR_SCALE_XSTEP}", self.x_step)
        model.put(f"{prefix}_{ATTR_SCALE_YMIN}", self.y_min)
        model.put(f"{prefix}_{ATTR_SCALE_YMAX}", self.y_max)
        model.put(f"{prefix}_{ATTR_SCALE_YSTEP}", self.y_step)

        model.put(f"{prefix}_{ATTR_SCALE_POS_X_AXIS}", self.pos_x_axis)
        model.put(f"{prefix}_{ATTR_SCALE_POS_Y_AXIS}", self.pos_y_axis)
        # Chỗ đặt số của hai trục (JPAKMA: schriftxachse / schriftyachse) -
        # trước 0.7.21 chỉ nạp vào mà không ghi ra nên mất khi lưu tệp.
        model.put(f"{prefix}_{ATTR_SCALE_SCHRIFT_X}", self.schrift_x)
        model.put(f"{prefix}_{ATTR_SCALE_SCHRIFT_Y}", self.schrift_y)
        model.put(f"{prefix}_coloraxis", self.axes_color)
        model.put(f"{prefix}_{ATTR_SCALE_AXES_COLOR}", self.axes_color)
        model.put(f"{prefix}_colorgrid", self.grid_color)
        model.put(f"{prefix}_{ATTR_SCALE_GRID_COLOR}", self.grid_color)
        model.put(f"{prefix}_colortext", self.text_color)
        model.put(f"{prefix}_{ATTR_SCALE_TEXT_COLOR}", self.text_color)

        model.put(f"{prefix}_textxachse", self.label_x)
        model.put(f"{prefix}_{ATTR_SCALE_LABEL_X}", self.label_x)
        model.put(f"{prefix}_textyachse", self.label_y)
        model.put(f"{prefix}_{ATTR_SCALE_LABEL_Y}", self.label_y)

        model.put(f"{prefix}_gridon", 1 if self.show_grid else 0)
        model.put(f"{prefix}_gentlegridon", 1 if self.gentle_grid else 0)
        model.put(f"{prefix}_{ATTR_SCALE_GENTLE_GRID}", 1 if self.gentle_grid else 0)
        model.put(f"{prefix}_automarginon", 1 if self.auto_scale else 0)
        model.put(f"{prefix}_{ATTR_SCALE_AUTOSCALING}", 1 if self.auto_scale else 0)
        model.put(f"{prefix}_{ATTR_SCALE_GRID_WIDTH}", self.grid_x)
        model.put(f"{prefix}_{ATTR_SCALE_GRID_HEIGHT}", self.grid_y)
        model.put(f"{prefix}_{ATTR_SCALE_SHOW_MARGINS}", 1 if self.show_margins else 0)
        model.put(f"{prefix}_{ATTR_SCALE_SCI_NOT}", 1 if self.sci_not else 0)

    # ------------------------------------------------------------------
    # Hình học trục / nhãn (dùng chung cho GraphWidget.paint và dialog)
    # ------------------------------------------------------------------
    def axis_padding(self, num_w: float = 0.0, num_h: float = 0.0):
        """Lề (trái, trên, phải, dưới) của vùng vẽ theo chỗ đặt nhãn số.

        Nhãn trục X ở trên thì cần lề trên, ở dưới thì cần lề dưới; nhãn trục Y
        bên phải thì cần lề phải. Nhờ vậy nhãn không bị cắt khi đổi vị trí.

        num_w/num_h là rộng/cao của một nhãn số đo theo cỡ chữ hiện hành; phía
        nào đặt số sẽ mở lề tối thiểu theo num_w/num_h để số không bị cắt khi
        phóng to widget. Để trống (0) thì giữ đúng lề mặc định cũ.
        """
        if self.schrift_y == SCHRIFT_Y_RIGHT:
            left, right = 14.0, max(46.0, num_w)
        else:
            left, right = max(36.0, num_w), 16.0
        if self.schrift_x == SCHRIFT_X_TOP:
            top, bottom = max(30.0, num_h), 16.0
        else:
            top, bottom = 16.0, max(26.0, num_h)
        return (left, top, right, bottom)

    def x_axis_screen_y(self, plot_rect: QRectF) -> float:
        """Tung độ màn hình của trục X (trên / dưới / tại y = 0)."""
        if self.pos_x_axis == POS_X_AXIS_TOP:
            return plot_rect.top()
        if self.pos_x_axis == POS_X_AXIS_BOTTOM:
            return plot_rect.bottom()
        if self.y_min <= 0.0 <= self.y_max:
            return self.to_screen(0.0, 0.0, plot_rect).y()
        # 0 nằm ngoài dải: kẹp về mép gần nhất (GraphScale.getYPosXAchse).
        return plot_rect.bottom() if self.y_min > 0.0 else plot_rect.top()

    def y_axis_screen_x(self, plot_rect: QRectF) -> float:
        """Hoành độ màn hình của trục Y (trái / phải / tại x = 0)."""
        if self.pos_y_axis == POS_Y_AXIS_LEFT:
            return plot_rect.left()
        if self.pos_y_axis == POS_Y_AXIS_RIGHT:
            return plot_rect.right()
        if self.x_min <= 0.0 <= self.x_max:
            return self.to_screen(0.0, 0.0, plot_rect).x()
        return plot_rect.left() if self.x_min > 0.0 else plot_rect.right()

    def grid_step_x(self) -> float:
        """Bề rộng một ô lưới theo đơn vị giá trị (0 = chia theo x_step)."""
        return float(self.grid_x) if self.grid_x and self.grid_x > 0.0 else 0.0

    def grid_step_y(self) -> float:
        """Bề cao một ô lưới theo đơn vị giá trị (0 = chia theo y_step)."""
        return float(self.grid_y) if self.grid_y and self.grid_y > 0.0 else 0.0

    # ------------------------------------------------------------------
    # Bước và vị trí vạch ghi số (GraphScale.getXSchrittweite / zeichneEinteilung)
    # ------------------------------------------------------------------
    @staticmethod
    def _axis_exponent(v_small: float, v_big: float) -> int:
        """Bậc 10 của điểm có trị tuyệt đối lớn nhất (GraphMath.exponent).

        JPAKMA chọn phía có |giá trị| lớn hơn rồi lấy số mũ của nó; dải quanh 0
        (cả hai đầu đều 0) trả về bậc 0.
        """
        if abs(v_big) > abs(v_small) and v_big != 0.0:
            ref = v_big
        elif v_small != 0.0:
            ref = v_small
        else:
            return 0
        return int(math.floor(math.log10(abs(ref))))

    @classmethod
    def _auto_label_step(cls, vmin: float, vmax: float, pick_min: bool) -> float:
        """Bước số tự động 0.5 / 1 / 2 x 10^n (getXSchrittweite khi để trống).

        Đếm xem dải giá trị chứa được bao nhiêu 'nửa bậc' rồi chọn mật độ vạch:
        <= 5 thì bước 0.5, > 10 thì bước 2, còn lại bước 1 (nhân 10^n).
        """
        exponent = (cls._axis_exponent(vmax, vmin) if pick_min
                    else cls._axis_exponent(vmin, vmax))
        base = 10.0 ** exponent
        count = int((vmax - vmin) / (0.5 * base)) if base > 0 else 4
        if count > 10:
            mantissa = 2.0
        elif count <= 5:
            mantissa = 0.5
        else:
            mantissa = 1.0
        return mantissa * base

    def label_step_x(self) -> float:
        """Bước ghi số trục X: theo x_step nếu đã nhập, ngược lại tự tính."""
        if self.x_step and self.x_step > 0.0:
            return abs(float(self.x_step))
        return self._auto_label_step(self.x_min, self.x_max, pick_min=False)

    def label_step_y(self) -> float:
        """Bước ghi số trục Y: theo y_step nếu đã nhập, ngược lại tự tính."""
        if self.y_step and self.y_step > 0.0:
            return abs(float(self.y_step))
        # JPAKMA lấy bậc phía min cho trục Y (do trục y được lật khi vẽ).
        return self._auto_label_step(self.y_min, self.y_max, pick_min=True)

    def _label_values(self, vmin: float, vmax: float, step: float) -> list:
        """Các giá trị ghi số: bội số của `step` trong [vmin, vmax] (JPAKMA đếm
        vạch từ 0). Bước quá nhỏ so với dải -> chia đều 4 khoảng cho đủ nhãn."""
        values = tick_values(vmin, vmax, step)
        if not values:
            values = [vmin + i * (vmax - vmin) / 4.0 for i in range(5)]
        return values

    def label_values_x(self) -> list:
        """Vị trí giá trị các vạch ghi số trên trục X."""
        return self._label_values(self.x_min, self.x_max, self.label_step_x())

    def label_values_y(self) -> list:
        """Vị trí giá trị các vạch ghi số trên trục Y."""
        return self._label_values(self.y_min, self.y_max, self.label_step_y())

    def format_value(self, value: float, step: float = 0.0) -> str:
        """Nhãn số của một vạch chia: kiểu khoa học (1.5E3) hoặc thập phân."""
        try:
            v = float(value)
        except (TypeError, ValueError):
            return str(value)
        if self.sci_not:
            if v == 0.0:
                return "0"
            mantissa, _, exponent = f"{v:.1E}".partition("E")
            sign = "-" if exponent.startswith("-") else ""
            digits = exponent.lstrip("+-").lstrip("0") or "0"
            return f"{mantissa}E{sign}{digits}"
        return format_axis_label(v, step)
