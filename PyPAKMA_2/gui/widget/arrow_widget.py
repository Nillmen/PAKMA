"""
Ánh xạ từ ArrowWidget.java trong de.uniwuerzburg.physik.pakma.gui.widget (fatarrow.gif).
Lớp cơ sở cho toàn bộ các mũi tên và lò xo 2 đầu (Arrow, Vector, Spring).
Quản lý 2 điểm mút (Fusspunkt / from và Endpunkt / to) qua ArrowWidgetModifier.
Cho phép xoay 360 độ và co giãn chiều dài tương tác trực tiếp khi kéo điểm ngọn.
"""
import math
import re
from typing import Optional
from PyQt6.QtWidgets import QStyleOptionGraphicsItem, QWidget, QGraphicsItem
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPolygonF, QPainterPath, QPainterPathStroker

from gui.widget.widget import Widget
from gui.util.color_codec import get_color
from gui.widget.arrow_widget_modifier import ArrowWidgetModifier
from util.constants import (
    COLOR_SELECTION_BORDER, COLOR_SELECTION_FILL, SELECTION_FILL_ALPHA,
    SHAPE_FONT_FAMILY, SHAPE_FONT_SIZE_BOLD,
    SHAPE_PREFIX_ARROW, ARROW_DEFAULT_WIDTH, ARROW_DEFAULT_HEIGHT,
    ARROW_SHAPE_COLOR_FILL, ARROW_SHAPE_COLOR_BORDER, ARROW_SHAPE_BORDER_WIDTH,
    HOTSPOT_FROM, HOTSPOT_TO, ATTR_FROM, ATTR_TO, ATTR_BREADTH,
    ATTR_X, ATTR_Y, ATTR_COLOR, ATTR_BORDER, ATTR_BORDER_COLOR, ATTR_CLASS,
    ATTR_DESIGN_HEAD, DESIGN_HEAD_DEFAULT, DESIGN_HEAD_HAT,
    ATTR_ATTACH_TARGET_END, ATTR_ATTACH_TARGET_START, ATTR_ATTACH_ANCHOR_END, ATTR_ATTACH_ANCHOR_START,
    ATTR_START_X_TERM, ATTR_START_Y_TERM, ATTR_END_X_TERM, ATTR_END_Y_TERM,
    ANCHOR_TO_PROPERTY, OBJECT_PROPERTIES, ENDPOINT_ANCHORS,
    POS_SOURCE_LOCATION, POS_SOURCE_POINTS,
)


class ArrowWidget(Widget):
    """
    Mũi tên khối bản to (Ánh xạ từ ArrowWidget.java / fatarrow.gif).
    Thân dày hình đa giác khối và đầu mũi tên lớn, định hướng tự do 360 độ qua 2 điểm mút.
    """
    PREFIX = SHAPE_PREFIX_ARROW
    # Ràng buộc P1/P2: mũi tên (và các lớp con Vector/Bar/Line/Spring/
    # ResistorChain) là 2 điểm from(đuôi)/to(đầu) — dùng adapter from/to.
    supports_point_binding = True
    point_geometry_kind = "fromto"
    supports_image_mask = True
    mask_kind = "segment"
    mask_supports_clip = False

    def _add_point_binding_sheets(self, pd):
        """Thêm tab Geometry thống nhất (song song Đa điểm P1/P2 và Công thức 2 điểm) — đặt TRƯỚC Display."""
        from gui.dlg.ort_sheet import OrtSheet
        pd.add_sheet(OrtSheet(pd))

    def collect_point_marker_specs(self) -> list:
        from gui.widget.point_marker_overlay import segment_marker_specs
        return segment_marker_specs(self, self.p_from, self.p_to)

    def _draw_p1p2_markers(self, painter: QPainter):
        """Vẽ pill nhãn P1/P2 đẩy ra ngoài 2 đầu mút khi được chọn."""
        if not self.isSelected():
            return
        self.paint_segment_point_markers(painter, self.p_from, self.p_to)

    def __init__(self, name: str = f"{SHAPE_PREFIX_ARROW}1", parent=None,
                 width: float = ARROW_DEFAULT_WIDTH, height: float = ARROW_DEFAULT_HEIGHT):
        self._in_init = True
        super().__init__(name=name, parent=parent, width=width, height=height)
        # Các đối tượng 2 điểm mút không dùng 8 hộp co giãn tĩnh mà dùng ArrowWidgetModifier
        self.is_resizable = False
        self.is_rotatable = False

        self.fill_color = QColor(ARROW_SHAPE_COLOR_FILL)
        self.border_color = QColor(ARROW_SHAPE_COLOR_BORDER)
        self.border_width = ARROW_SHAPE_BORDER_WIDTH
        self.breadth = max(24.0, height)
        self.head_design = DESIGN_HEAD_DEFAULT

        # 2 điểm mút cục bộ (Local Coordinates)
        self.p_from = QPointF(0.0, 0.0)
        self.p_to = QPointF(width, 0.0)

        # Khởi tạo dữ liệu from / to trong model nếu chưa có
        if hasattr(self, "model") and self.model:
            self.head_design = self.model.get_int(ATTR_DESIGN_HEAD, DESIGN_HEAD_DEFAULT)
            pt_from = self.model.get_point(ATTR_FROM, None)
            pt_to = self.model.get_point(ATTR_TO, None)
            if pt_from is not None and pt_to is not None:
                fx, fy = float(pt_from[0]), float(pt_from[1])
                tx, ty = float(pt_to[0]), float(pt_to[1])
                self.p_from = QPointF(0.0, 0.0)
                self.p_to = QPointF(tx - fx, ty - fy)
                self.setPos(fx, fy)
                self.model.put(ATTR_X, fx)
                self.model.put(ATTR_Y, fy)
            else:
                sp = self.scenePos()
                self.model.set_point(ATTR_FROM, sp.x(), sp.y())
                self.model.set_point(ATTR_TO, sp.x() + width, sp.y())
                self.model.put(ATTR_X, sp.x())
                self.model.put(ATTR_Y, sp.y())
                self.model.put(ATTR_BREADTH, self.breadth)
            # Chi seed mau/vien cho CHINH ArrowWidget moi tao (khong seed cho subclass
            # nhu SpringWidget/VectorWidget/BarWidget/LineWidget vi chung dat mau rieng sau super().__init__()).
            if type(self) is ArrowWidget and ATTR_CLASS not in self.model.data:
                if ATTR_COLOR not in self.model.data:
                    self.model.set_color(ATTR_COLOR, self.fill_color)
                if ATTR_BORDER_COLOR not in self.model.data and "bordercolor" not in self.model.data:
                    self.model.set_color(ATTR_BORDER_COLOR, self.border_color)
                if ATTR_BORDER not in self.model.data:
                    self.model.put(ATTR_BORDER, self.border_width)
        self._in_init = False


        # Bộ điều khiển 2 điểm mút (ArrowWidgetModifier)
        self.arrow_modifier = ArrowWidgetModifier(self)
        self.arrow_modifier.update_positions(self.p_from, self.p_to)

    def boundingRect(self) -> QRectF:
        p1 = self.p_from
        p2 = self.p_to
        if math.isnan(p1.x()) or math.isnan(p1.y()):
            p1 = QPointF(0.0, 0.0)
        if math.isnan(p2.x()) or math.isnan(p2.y()):
            p2 = p1
        from util.constants import POINT_MARKER_MARGIN
        from gui.util.bitmap_mask import mask_segment_margin
        default_thick = getattr(self, "breadth", 24.0) or 24.0
        margin = max(
            default_thick,
            getattr(self, "head_size", 20.0) or 20.0,
            24.0,
            POINT_MARKER_MARGIN,
            mask_segment_margin(self, default_thick),
        ) + 12.0
        min_x = min(p1.x(), p2.x()) - margin
        min_y = min(p1.y(), p2.y()) - margin
        max_x = max(p1.x(), p2.x()) + margin
        max_y = max(p1.y(), p2.y()) + margin
        return QRectF(min_x, min_y, max_x - min_x, max_y - min_y)

    def shape(self) -> QPainterPath:
        """Định nghĩa đường bao tương tác chuột chính xác theo dải thân (tránh chiếm toàn bộ bounding box chữ nhật)."""
        p1 = self.p_from
        p2 = self.p_to
        if math.isnan(p1.x()) or math.isnan(p1.y()) or math.isnan(p2.x()) or math.isnan(p2.y()):
            return super().shape()
        path = QPainterPath()
        path.moveTo(p1)
        path.lineTo(p2)
        stroker = QPainterPathStroker()
        from gui.util.bitmap_mask import mask_segment_margin
        default_thick = getattr(self, "breadth", 24.0) or 24.0
        mask_w = mask_segment_margin(self, default_thick) * 2.0
        stroke_w = max(default_thick, getattr(self, "head_size", 20.0) or 20.0, 24.0, mask_w) + 6.0
        stroker.setWidth(stroke_w)
        stroker.setCapStyle(Qt.PenCapStyle.RoundCap)
        stroker.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        return stroker.createStroke(path)

    def start_dragging_endpoint(self, spot_type: int, scene_pos: QPointF):
        """Bắt đầu kéo rê điểm mút."""
        self._is_dragging_endpoint = True
        self._drag_spot_type = spot_type
        self._drag_start_from = self.mapToScene(self.p_from)
        self._drag_start_to = self.mapToScene(self.p_to)
        if spot_type == HOTSPOT_FROM:
            self._drag_fixed_tip_scene = self.mapToScene(self.p_to)
        elif spot_type == HOTSPOT_TO:
            self._drag_fixed_tail_scene = self.mapToScene(self.p_from)
        # Snapshot toàn bộ model.data trước khi kéo để khôi phục sạch nếu Cancel guard P1/P2.
        mdl = getattr(self, "model", None)
        self._drag_model_snapshot = dict(mdl.data) if mdl is not None else None
        # Part E: bao ve term cua diem muc bi keo (chi khi dang o che do Formula).
        spot_terms = ([ATTR_START_X_TERM, ATTR_START_Y_TERM]
                      if spot_type == HOTSPOT_FROM
                      else [ATTR_END_X_TERM, ATTR_END_Y_TERM])
        sf = QPointF(self._drag_start_from)
        st = QPointF(self._drag_start_to)
        if self.effective_pos_source() == POS_SOURCE_LOCATION:
            self._begin_formula_guard(
                spot_terms,
                snapshot=(sf, st),
                changed=lambda: (
                    (self.mapToScene(self.p_from) - sf).manhattanLength() > 0.5
                    or (self.mapToScene(self.p_to) - st).manhattanLength() > 0.5
                ),
                restore=lambda: self.set_endpoints(sf, st),
            )
        else:
            self._formula_guard = None

    def continue_dragging_endpoint(self, spot_type: int, scene_pos: QPointF):
        """Kéo rê điểm mút -> Vừa xoay 360 độ vừa thay đổi chiều dài theo thời gian thực."""
        if spot_type == HOTSPOT_TO:
            tail_scene = getattr(self, "_drag_fixed_tail_scene", None)
            if tail_scene is None:
                tail_scene = self.mapToScene(self.p_from)
                self._drag_fixed_tail_scene = tail_scene
            self.set_endpoints(tail_scene, scene_pos)
        elif spot_type == HOTSPOT_FROM:
            tip_scene = getattr(self, "_drag_fixed_tip_scene", None)
            if tip_scene is None:
                tip_scene = self.mapToScene(self.p_to)
                self._drag_fixed_tip_scene = tip_scene
            self.set_endpoints(scene_pos, tip_scene)
        else:
            return
        # Vat KHOI neo cong thuc vao chinh diem mut nay (xterm `<v>.endx ...`) cung
        # phai chay theo trong luc keo; truong hop nay chua tung duoc noi o Phase
        # 58-60 nen vat phu dung yen, lech bang do lech diem mut roi nhay ve khi
        # Play/mo Properties.
        Widget.cascade_formula_updates(self)

    def end_dragging_endpoint(self, spot_type: int, scene_pos: QPointF):
        """Kết thúc kéo rê điểm mút và ghi nhận hoàn tác qua ArrowWidgetCommand."""
        self._is_dragging_endpoint = False
        self._drag_fixed_tip_scene = None
        self._drag_fixed_tail_scene = None

        # Part E: hoi bao ve cong thuc TRUOC khi day undo command. Neu Cancel,
        # restore() dua diem muc ve cu -> cur == old -> khong push undo.
        self._finish_formula_guard()

        # Guard liên kết điểm P1/P2 khi kéo 1 đầu mút ở chế độ Points.
        mdl = getattr(self, "model", None)
        model_snap = getattr(self, "_drag_model_snapshot", None)
        self._drag_model_snapshot = None
        if (mdl is not None
                and getattr(self, "supports_point_binding", False)
                and self.effective_pos_source() == POS_SOURCE_POINTS):
            old_from = getattr(self, "_drag_start_from", None)
            old_to = getattr(self, "_drag_start_to", None)
            if old_from is not None and old_to is not None:
                pt = "P1" if spot_type == HOTSPOT_FROM else "P2"
                old_pt = old_from if spot_type == HOTSPOT_FROM else old_to
                cur_pt = self.mapToScene(self.p_from if spot_type == HOTSPOT_FROM else self.p_to)
                own_delta = (cur_pt.x() - old_pt.x(), cur_pt.y() - old_pt.y())
                if abs(own_delta[0]) >= 0.5 or abs(own_delta[1]) >= 0.5:
                    try:
                        from util.point_binding import (
                            find_broken_point_links,
                            find_dangling_point_targets,
                            detach_point_bindings_for_targets,
                            update_point_binding_offsets,
                            detach_point_bindings_to_fixed,
                        )
                        geom = self.point_adapter()
                        pts_all = getattr(self, "point_names", ("P1", "P2"))
                        alive_names = Widget.scene_widget_names(self.scene())
                        dangling = find_dangling_point_targets(mdl, pts_all, alive_names) if alive_names is not None else set()
                        if dangling:
                            detach_point_bindings_for_targets(mdl, pts_all, dangling, geometry=geom)
                        broken = find_broken_point_links(
                            mdl,
                            points=pts_all,
                            moved_points=[pt],
                            deltas={},
                            self_name=getattr(self, "name", ""),
                            own_delta=own_delta,
                            geometry=geom,
                            existing_targets=alive_names,
                        )
                        if broken:
                            action = self._ask_point_link_change_for_self(broken)
                            if action == "cancel":
                                if model_snap is not None:
                                    mdl.data.clear()
                                    mdl.data.update(model_snap)
                                self.set_endpoints(old_from, old_to)
                            elif action == "update_offset":
                                update_point_binding_offsets(mdl, broken, geometry=geom)
                            elif action == "detach":
                                detach_point_bindings_to_fixed(mdl, broken, geometry=geom)
                    except Exception:
                        pass
            self.sync_point_binding_cache_from_geometry()

        if hasattr(self, "arrow_modifier") and self.arrow_modifier:
            self.arrow_modifier.update_positions(self.p_from, self.p_to)
        self._sync_name_tag()
        self._sync_point_markers()
        self.update()

        # Dinh vi lan cuoi sau khi tha diem mut (dam bao vat phu thuoc nam dung
        # cho du khong co frame continue_dragging_endpoint lien tuc truoc do).
        Widget.cascade_formula_updates(self)

        # Đẩy ArrowWidgetCommand vào CommandProcessor phục vụ Undo/Redo
        old_from = getattr(self, "_drag_start_from", None)
        old_to = getattr(self, "_drag_start_to", None)
        cur_from = self.mapToScene(self.p_from)
        cur_to = self.mapToScene(self.p_to)

        if old_from and old_to and ((cur_from - old_from).manhattanLength() > 0.5 or (cur_to - old_to).manhattanLength() > 0.5):
            from gui.command.arrow_widget_cmd import ArrowWidgetCommand
            cmd = ArrowWidgetCommand(self, old_from, old_to, cur_from, cur_to)
            processor = None
            sc = self.scene()
            if sc:
                if hasattr(sc, "command_processor"):
                    processor = sc.command_processor
                elif hasattr(sc, "views") and sc.views():
                    v = sc.views()[0]
                    if hasattr(v, "command_processor"):
                        processor = v.command_processor

            if processor and hasattr(processor, "push"):
                processor.push(cmd)
            elif processor and hasattr(processor, "undo_stack"):
                processor.undo_stack.append(cmd)
                if hasattr(processor, "can_undo_changed"):
                    processor.can_undo_changed.emit(True)
                if hasattr(processor, "command_executed"):
                    processor.command_executed.emit(cmd)

    def set_to_point(self, x: float, y: float):
        """Cập nhật điểm ngọn (To point) và đồng bộ vào WidgetModel."""
        self.prepareGeometryChange()
        self.p_to = QPointF(x, y)

        if hasattr(self, "model") and self.model:
            scene_from = self.mapToScene(self.p_from)
            scene_to = self.mapToScene(self.p_to)
            self.model.set_point(ATTR_FROM, scene_from.x(), scene_from.y())
            self.model.set_point(ATTR_TO, scene_to.x(), scene_to.y())
            self.model.put(ATTR_X, scene_from.x())
            self.model.put(ATTR_Y, scene_from.y())
            self.sync_point_binding_cache_from_geometry()

        if hasattr(self, "arrow_modifier") and self.arrow_modifier:
            self.arrow_modifier.update_positions(self.p_from, self.p_to)
        self._sync_name_tag()

    def set_endpoints(self, scene_from: QPointF, scene_to: QPointF, commit_model: bool = True) -> bool:
        """Cập nhật tọa độ 2 điểm mút (Gốc & Ngọn) từ Scene Coordinates.

        commit_model=False: chi di chuyen HINH (item tren canvas) phuc vu live
        preview, KHONG ghi ngươc vao model -> model giu nguyen gia tri COMMIT
        (cu) cho toi khi bam OK (xem preview_endpoint_point_from_text).

        CHAN gia tri non-finite (NaN/Inf): day la net chan cuoi cung de khong
        bao gio commit hinh hoc vo ly -> sinh boundingRect NaN -> object thoat
        khoi scene.items() (app tuong da xoa) nhung van con in 'bong ma' tren
        view. Nho do, loi ghost dien ra du la Oval hay Rect (khong ph thuoc
        loai doi tuong duoc dinh).
        Trả True nếu có thay đổi hình học/model, False nếu giữ nguyên (no-op).
        """
        fx, fy = scene_from.x(), scene_from.y()
        tx, ty = scene_to.x(), scene_to.y()
        if not (math.isfinite(fx) and math.isfinite(fy)
                and math.isfinite(tx) and math.isfinite(ty)):
            return False
        dx = tx - fx
        dy = ty - fy
        cur_pos = self.pos()
        visual_same = (
            abs(cur_pos.x() - fx) <= 1e-6
            and abs(cur_pos.y() - fy) <= 1e-6
            and abs(self.p_from.x()) <= 1e-6
            and abs(self.p_from.y()) <= 1e-6
            and abs(self.p_to.x() - dx) <= 1e-6
            and abs(self.p_to.y() - dy) <= 1e-6
        )
        mdl = self.model if (commit_model and hasattr(self, "model")) else None
        if visual_same:
            if mdl is None:
                return False
            mf = mdl.get_point(ATTR_FROM, None)
            mt = mdl.get_point(ATTR_TO, None)
            if (mf is not None and mt is not None
                    and abs(float(mf[0]) - fx) <= 1e-6 and abs(float(mf[1]) - fy) <= 1e-6
                    and abs(float(mt[0]) - tx) <= 1e-6 and abs(float(mt[1]) - ty) <= 1e-6):
                return False
        self._in_init = True
        self.setPos(scene_from)
        self._in_init = False
        self.prepareGeometryChange()
        self.p_from = QPointF(0.0, 0.0)
        self.p_to = QPointF(dx, dy)
        if mdl is not None:
            mdl.set_point(ATTR_FROM, fx, fy)
            mdl.set_point(ATTR_TO, tx, ty)
            mdl.put(ATTR_X, fx)
            mdl.put(ATTR_Y, fy)
            self.sync_point_binding_cache_from_geometry()
        if hasattr(self, "arrow_modifier") and self.arrow_modifier:
            self.arrow_modifier.update_positions(self.p_from, self.p_to)
        self._sync_name_tag()
        self._sync_point_markers()
        self.update()
        return True

    def set_polar(self, length: float, angle_rad: float):
        """Đặt điểm ngọn theo độ dài và góc xoay radian."""
        dx = length * math.cos(angle_rad)
        dy = -length * math.sin(angle_rad)
        self.set_to_point(self.p_from.x() + dx, self.p_from.y() + dy)

    def set_length(self, length: float):
        """Thay đổi độ dài của vector / mũi tên theo phương hiện tại."""
        dx = self.p_to.x() - self.p_from.x()
        dy = self.p_to.y() - self.p_from.y()
        cur_len = math.hypot(dx, dy)
        if cur_len > 1e-4:
            scale = length / cur_len
            self.set_to_point(self.p_from.x() + dx * scale, self.p_from.y() + dy * scale)
        else:
            self.set_to_point(self.p_from.x() + length, self.p_from.y())

    def mousePressEvent(self, event):
        """Keo THAN widget 2 diem mut = tinh tien ca from lan to.

        Bao ve cong thuc DETERMINED khi DI CHUYEN nay duoc xu ly TAP TRUNG tai
        WidgetDesignControl (gop ca selection nhieu doi tuong -> 1 hop thoai).
        Keo DIEM MUT van giu guard rieng qua start_dragging_endpoint."""
        super().mousePressEvent(event)

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange:
            self.arrow_modifier.set_visible(bool(value))
            if value and hasattr(self, "arrow_modifier"):
                self.arrow_modifier.update_positions(self.p_from, self.p_to)
        elif change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            if getattr(self, "_ignore_position_change", False) or getattr(self, "_in_init", False) or getattr(self, "_is_dragging_endpoint", False):
                return super().itemChange(change, value)
            if hasattr(self, "model") and self.model:
                new_pos = value

                # Kiểm tra xem các đầu mút có đang được gắn vào đối tượng nào không
                t_to, anch_to = self.get_attached_target_info("to")
                t_from, anch_from = self.get_attached_target_info("from")

                tw_to = self.find_widget_by_name(t_to) if t_to else None
                tw_from = self.find_widget_by_name(t_from) if t_from else None

                # Dinh vi theo CONG THUC: neu mut co term x/y thi giai FULL
                # bieu thuc (_resolve_endpoint_scene GIU DUOC thanh phan offset
                # '<oval>.centery - <spring>.length'); term khong giai duoc ->
                # None = KHONG pin (dich tu do), tuyet doi khong im lang roi
                # ve anchor thuan. Bug cu: calc_anchor_scene_pos chi tra neo
                # thuan -> le '- length' bi bo roi -> khi CA 2 mut cung tro ve
                # mot vat, ca 2 mut keo ve TRUNG TAM vat do (length = 0) luc
                # keo than, va Cancel cung khong hoi duc (term van giai ve
                # diem trung tam). Attach thuan (khong co term) giu nguyen.
                is_points_mode = (self.effective_pos_source() == POS_SOURCE_POINTS)
                has_term_to = (not is_points_mode) and bool(
                    (self.model.get_string(ATTR_END_X_TERM, "") or "").strip()
                    or (self.model.get_string(ATTR_END_Y_TERM, "") or "").strip())
                has_term_from = (not is_points_mode) and bool(
                    (self.model.get_string(ATTR_START_X_TERM, "") or "").strip()
                    or (self.model.get_string(ATTR_START_Y_TERM, "") or "").strip())
                # KEO THAN TRUC TIEP (body drag) cua vat dinh vi bang CONG THUC
                # DETERMINED PHAI duoc cho phep dich chuyen de WidgetDesignControl
                # phat hien su doi scenePos -> be le hop thoai vang (Part E), roi
                # Cancel khoi phuc model / Accept xoa term. Neu van pin mut co term
                # ve diem cong thuc thi scenePos KHONG doi -> spring bi KHOA CUNG
                # va khong BAO GIO mo duoc hop thoai vang. Vi vay luc body-drag,
                # TAM THOI ngat dinh vi theo TERM (pinned=None); attach thuan
                # (khong term) giu nguyen de dinh theo anchor nhu cu.
                suspend_pin_for_body_drag = getattr(self, "_body_drag_suspend_pin", False)
                if has_term_to:
                    pinned_to = None if suspend_pin_for_body_drag else self._resolve_endpoint_scene("to")
                else:
                    pinned_to = self.calc_anchor_scene_pos(tw_to, anch_to) if tw_to else None
                if has_term_from:
                    pinned_from = None if suspend_pin_for_body_drag else self._resolve_endpoint_scene("from")
                else:
                    pinned_from = self.calc_anchor_scene_pos(tw_from, anch_from) if tw_from else None

                if pinned_to is not None and pinned_from is not None:
                    # Cả 2 đầu đều bị khóa cố định vào 2 vật thể: Không cho phép dịch chuyển vị trí rời khỏi
                    self.prepareGeometryChange()
                    self.p_from = QPointF(0.0, 0.0)
                    self.p_to = QPointF(pinned_to.x() - pinned_from.x(), pinned_to.y() - pinned_from.y())
                    self.model.set_point(ATTR_FROM, pinned_from.x(), pinned_from.y())
                    self.model.set_point(ATTR_TO, pinned_to.x(), pinned_to.y())
                    if hasattr(self, "arrow_modifier") and self.arrow_modifier:
                        self.arrow_modifier.update_positions(self.p_from, self.p_to)
                    self.update()
                    return pinned_from

                elif pinned_to is not None:
                    # Đầu ngọn (to) gắn chặt vào vật thể (ví dụ đỉnh ball):
                    # Khi người dùng kéo rê thân lò xo, đầu from di chuyển theo chuột, còn đầu to giữ nguyên ở đỉnh ball!
                    self.prepareGeometryChange()
                    scene_from = new_pos
                    self.p_from = QPointF(0.0, 0.0)
                    self.p_to = QPointF(pinned_to.x() - scene_from.x(), pinned_to.y() - scene_from.y())
                    self.model.set_point(ATTR_FROM, scene_from.x(), scene_from.y())
                    self.model.set_point(ATTR_TO, pinned_to.x(), pinned_to.y())
                    self.model.put(ATTR_X, scene_from.x())
                    self.model.put(ATTR_Y, scene_from.y())
                    if hasattr(self, "arrow_modifier") and self.arrow_modifier:
                        self.arrow_modifier.update_positions(self.p_from, self.p_to)
                    self.update()
                    return scene_from

                elif pinned_from is not None:
                    # Đầu gốc (from) gắn chặt vào vật thể (ví dụ tường/trần):
                    # Gốc luôn neo tại vật thể; điểm ngọn theo ĐỘ LỆCH TÍCH LŨY
                    # của thao tác kéo tính từ lúc bấm chuột (tính tuyệt đối theo
                    # baseline), KHÔNG cộng dồn delta mỗi frame. Lỗi cũ: p_to +=
                    # delta liên tục trong khi self.pos() bị ghim -> delta là tổng
                    # lệch -> p_to bùng nổ, lò xo giãn thành đường thẳng cực nhanh
                    # và sinh tọa độ vượt ngưỡng khiên không xóa được nữa.
                    self.prepareGeometryChange()
                    base = getattr(self, "_pin_from_drag_baseline", None)
                    if base is None:
                        base = (QPointF(self.pos()), QPointF(self.p_to))
                        self._pin_from_drag_baseline = base
                    base_pos, base_p_to = base
                    delta = QPointF(new_pos.x() - base_pos.x(), new_pos.y() - base_pos.y())
                    self.p_to = QPointF(base_p_to.x() + delta.x(), base_p_to.y() + delta.y())
                    self.model.set_point(ATTR_FROM, pinned_from.x(), pinned_from.y())
                    self.model.set_point(ATTR_TO, pinned_from.x() + self.p_to.x(), pinned_from.y() + self.p_to.y())
                    if hasattr(self, "arrow_modifier") and self.arrow_modifier:
                        self.arrow_modifier.update_positions(self.p_from, self.p_to)
                    self.update()
                    return pinned_from

                else:
                    # Khong dau nao bi neo theo cong thuc: tinh tien tu do ca 2 dau
                    dx = self.p_to.x() - self.p_from.x()
                    dy = self.p_to.y() - self.p_from.y()
                    self.model.set_point(ATTR_FROM, new_pos.x(), new_pos.y())
                    self.model.set_point(ATTR_TO, new_pos.x() + dx, new_pos.y() + dy)
        return super().itemChange(change, value)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None):
        """Vẽ mũi tên khối đa giác 360 độ từ p_from đến p_to."""
        p1 = self.p_from
        p2 = self.p_to
        if (math.isnan(p1.x()) or math.isnan(p1.y()) or math.isnan(p2.x()) or math.isnan(p2.y())
                or math.isinf(p1.x()) or math.isinf(p1.y()) or math.isinf(p2.x()) or math.isinf(p2.y())):
            return

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        from gui.util.bitmap_mask import resolve_active_mask, paint_segment_mask
        from util.constants import MASK_MODE_OVERLAY
        mask_pm, mask_spec = resolve_active_mask(self)
        if mask_pm is None or mask_spec.mode == MASK_MODE_OVERLAY:
            dx = p2.x() - p1.x()
            dy = p2.y() - p1.y()
            length = math.hypot(dx, dy)
            if length < 1.0:
                length = 1.0

            # Vector đơn vị hướng theo mũi tên
            mx = dx / length
            my = dy / length

            # Vector pháp tuyến vuông góc
            nx = -my
            ny = mx

            breadth = self.breadth

            if getattr(self, "head_design", DESIGN_HEAD_DEFAULT) == DESIGN_HEAD_HAT:
                # Hat Design (Ánh xạ 1:1 từ updatePathHatDesign trong ArrowWidget.java / PAKMA cổ điển)
                hat_scale = 1.2
                hat_length = min(14.0, length)
                neck_x = p2.x() - mx * hat_length
                neck_y = p2.y() - my * hat_length
                stem_w = breadth * 0.5

                poly = QPolygonF([
                    QPointF(p1.x() + nx * stem_w, p1.y() + ny * stem_w),
                    QPointF(neck_x + nx * stem_w, neck_y + ny * stem_w),
                    QPointF(neck_x + nx * stem_w * hat_scale, neck_y + ny * stem_w * hat_scale),
                    p2,  # Đỉnh nhọn mũi tên
                    QPointF(neck_x - nx * stem_w * hat_scale, neck_y - ny * stem_w * hat_scale),
                    QPointF(neck_x - nx * stem_w, neck_y - ny * stem_w),
                    QPointF(p1.x() - nx * stem_w, p1.y() - ny * stem_w),
                ])
            else:
                # Default Design (Khối 7 điểm chuẩn xác 1:1 theo ArrowWidget.java)
                stem_h2 = breadth * 0.22  # Bề dày nửa thân
                head_h2 = breadth * 0.5   # Bề rộng nửa đầu mũi tên
                head_len = min(length * 0.4, breadth * 1.3)

                neck_x = p2.x() - mx * head_len
                neck_y = p2.y() - my * head_len

                poly = QPolygonF([
                    QPointF(p1.x() + nx * stem_h2, p1.y() + ny * stem_h2),
                    QPointF(neck_x + nx * stem_h2, neck_y + ny * stem_h2),
                    QPointF(neck_x + nx * head_h2, neck_y + ny * head_h2),
                    p2,  # Đỉnh nhọn mũi tên
                    QPointF(neck_x - nx * head_h2, neck_y - ny * head_h2),
                    QPointF(neck_x - nx * stem_h2, neck_y - ny * stem_h2),
                    QPointF(p1.x() - nx * stem_h2, p1.y() - ny * stem_h2),
                ])

            from util.constants import ATTR_DASHES
            from util.dash_utils import parse_dash_pattern
            from util.shape_style import border_width as _border_width

            fill_col = self.color if self.color else self.fill_color
            painter.setBrush(QBrush(fill_col))

            b_col = self.border_color
            b_w = self.border_width
            dash_pattern = []
            if hasattr(self, "model") and self.model:
                b_w = _border_width(self.model, ARROW_SHAPE_BORDER_WIDTH)
                bc = (get_color(self.model, ATTR_BORDER_COLOR, None)
                      or get_color(self.model, "bordercolor", None))
                if bc:
                    b_col = bc
                dashes_str = self.model.get_string(ATTR_DASHES, "") or ""
                if dashes_str:
                    dash_pattern = parse_dash_pattern(dashes_str)

            if b_w > 0:
                pen = QPen(b_col, b_w, Qt.PenStyle.SolidLine,
                           Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
                if dash_pattern:
                    pen.setDashPattern(dash_pattern)
                painter.setPen(pen)
            else:
                painter.setPen(Qt.PenStyle.NoPen)
            painter.drawPolygon(poly)

        if mask_pm is not None:
            paint_segment_mask(painter, self, mask_pm, mask_spec, p1, p2,
                               default_thickness=max(20.0, self.breadth))

        painter.restore()
        self._draw_p1p2_markers(painter)

    def get_attached_target_info(self, spot: str = "to") -> tuple[Optional[str], Optional[str]]:
        """
        Suy (target_name, anchor_point) cua mut (spot = 'to' hoac 'from') tu
        nguon that duy nhat: bieu thuc term (xterm/yterm); fallback ve
        ATTR_ATTACH_TARGET/ANCHOR_* khi chua co term. Che do attach
        (elastic/tether) da bo nen khong con doc/trả ve mode.
        """
        if not hasattr(self, "model") or not self.model:
            return None, None

        if spot == "to":
            t_name = self.model.get_string(ATTR_ATTACH_TARGET_END, "")
            anch = self.model.get_string(ATTR_ATTACH_ANCHOR_END, "")
            xterm = self.model.get_string(ATTR_END_X_TERM, "")
            yterm = self.model.get_string(ATTR_END_Y_TERM, "")
        else:
            t_name = self.model.get_string(ATTR_ATTACH_TARGET_START, "")
            anch = self.model.get_string(ATTR_ATTACH_ANCHOR_START, "")
            xterm = self.model.get_string(ATTR_START_X_TERM, "")
            yterm = self.model.get_string(ATTR_START_Y_TERM, "")

        # Bieu thuc term (xterm/yterm) la y duong moi nhat cua nguoi dung va
        # cung chinh la nguon ma live-preview dung -> UU TIEN suy ra target +
        # anchor tu term. Neu van tin vao ATTR_ATTACH_ANCHOR da luu khi da co
        # term thi nut OK se keo mút ve anchor CU (lech voi dieu user vua nhap).
        combined = f"{xterm} {yterm}".strip()
        if combined:
            m = re.search(r"<([\w\s]+)>", combined)
            if m:
                target_name = m.group(1).strip()
            else:
                m = re.search(r"\b([a-zA-Z_]\w*)\.(get[a-zA-Z0-9_]*|[xywh]|width|height|pos|center|top|bottom|left|right|centerx|centery|leftx|lefty|rightx|righty|topx|topy|bottomx|bottomy|startx|starty|endx|endy|middlex|middley)\b", combined)
                if m:
                    target_name = m.group(1).strip()
                else:
                    # Term so/static (khong tham chieu doi tuong) -> khong deo
                    # neo vao bat ky anchor nao, giu nguyen vi tri term giai ra.
                    return None, None

            lower_comb = combined.lower()
            if ".topy" in lower_comb or ".top" in lower_comb:
                anchor = "topy"
            elif ".bottomy" in lower_comb or ".bottom" in lower_comb:
                anchor = "bottomy"
            elif ".leftx" in lower_comb or ".left" in lower_comb:
                anchor = "leftx"
            elif ".rightx" in lower_comb or ".right" in lower_comb:
                anchor = "rightx"
            elif ".centery" in lower_comb:
                anchor = "centery"
            elif ".centerx" in lower_comb:
                anchor = "centerx"
            elif ".startx" in lower_comb or ".starty" in lower_comb:
                anchor = "startx"
            elif ".endx" in lower_comb or ".endy" in lower_comb:
                anchor = "endx"
            elif ".middlex" in lower_comb or ".middley" in lower_comb:
                anchor = "middlex"
            else:
                anchor = "center"

            return target_name, anchor

        # Khong co term -> dung ATTR_ATTACH_* da luu (deo neo thuan tuy,
        # vi du keo tha mui ten sat vao goc cua mot vat the).
        if t_name and anch:
            return t_name, anch

        return None, None

    def find_widget_by_name(self, name: str) -> Optional[Widget]:
        """Tìm Widget trên Scene theo tên (hoặc model name)."""
        scene = self.scene()
        if not scene or not name:
            return None
        target_clean = name.strip().lower()
        for it in scene.items():
            if isinstance(it, Widget):
                if getattr(it, "_is_handle", False) or getattr(it, "_is_modifier", False):
                    continue
                w_name = getattr(it, "name", "").strip().lower()
                m_name = it.model.name.strip().lower() if hasattr(it, "model") and it.model and hasattr(it.model, "name") else ""
                if w_name == target_clean or m_name == target_clean:
                    return it
        return None

    def anchor_names(self) -> tuple:
        """Vật 2 điểm mút: tọa độ tách x/y riêng {startx,starty,endx,endy,middlex,middley}."""
        return ENDPOINT_ANCHORS

    def get_anchor_scene_pos(self, anchor: str) -> Optional[QPointF]:
        """Neo theo 2 điểm mút (rotation-safe qua mapToScene); token khác fallback super().

        Toa do LUON tach x/y rieng: startx/starty cung tro ve diem p_from,
        endx/endy tro p_to, middlex/middley tro trung diem (== tam vat 2 mut).
        """
        prop = (anchor or "center").strip().lower()
        if prop in ("start", "startx", "starty"):
            return self.mapToScene(self.p_from)
        if prop in ("end", "endx", "endy"):
            return self.mapToScene(self.p_to)
        if prop in ("center", "middle", "middlex", "middley"):
            mid = QPointF((self.p_from.x() + self.p_to.x()) / 2.0,
                          (self.p_from.y() + self.p_to.y()) / 2.0)
            return self.mapToScene(mid)
        return super().get_anchor_scene_pos(anchor)

    def relative_ref_points(self) -> list:
        """Đối tượng 2 đầu mút: 3 điểm hình học rõ ràng P1 (Start), Center (Middle), P2 (End)."""
        return [
            ("P1", "P1 (Start)"),
            ("Center", "Center (Middle)"),
            ("P2", "P2 (End)"),
        ]

    def canonical_ref_point(self, ref_point: str) -> str:
        low = (ref_point or "").strip().lower()
        if low == "start":
            return "P1"
        if low == "end":
            return "P2"
        if low == "middle":
            return "Center"
        return (ref_point or "").strip()

    @staticmethod
    def calc_anchor_scene_pos(target_widget: Widget, anchor: str = "center") -> QPointF:
        """Tọa Scene cua diem neo tren target (delegator theo loai vat dich)."""
        anch = (anchor or "center").strip().lower()
        prop = ANCHOR_TO_PROPERTY.get(anch, anch)
        # 1. Uy quyen cho widget tu dinh nghia neo theo loai (start/end/middle/rect...)
        if hasattr(target_widget, "get_anchor_scene_pos"):
            result = target_widget.get_anchor_scene_pos(prop)
            if result is not None:
                return result
        # 2. Fallback nhan cho widget la chua override (10 neo truc nhat cu)
        if hasattr(target_widget, "rect") and hasattr(target_widget, "mapToScene"):
            r = target_widget.rect()
            cx = r.center().x()
            cy = r.center().y()
            # Map property name → local coordinate
            if prop == "centerx":
                local_pt = QPointF(cx, cy)
            elif prop == "centery":
                local_pt = QPointF(cx, cy)
            elif prop == "leftx":
                local_pt = QPointF(r.left(), cy)
            elif prop == "lefty":
                local_pt = QPointF(r.left(), cy)
            elif prop == "rightx":
                local_pt = QPointF(r.right(), cy)
            elif prop == "righty":
                local_pt = QPointF(r.right(), cy)
            elif prop == "topx":
                local_pt = QPointF(cx, r.top())
            elif prop == "topy":
                local_pt = QPointF(cx, r.top())
            elif prop == "bottomx":
                local_pt = QPointF(cx, r.bottom())
            elif prop == "bottomy":
                local_pt = QPointF(cx, r.bottom())
            else:
                local_pt = QPointF(cx, cy)  # fallback center
            return target_widget.mapToScene(local_pt)
        elif hasattr(target_widget, "scenePos"):
            return target_widget.scenePos()
        return QPointF(0.0, 0.0)

    def _resolve_endpoint_scene(self, spot: str):
        """Toa Scene cua mut 'from'/'to' giai tu FULL bieu thuc term.

        Khac voi calc_anchor_scene_pos (chi tra diem neo thuan), ham nay dung
        _eval_bound term nen GIU DUOC ca thanh phan so cong/tru (vi du
        '<Ball>.centerx + 30').

        Moi TRUC duoc giai DOC LAP: truc chi co HANG SO (khong co term) hoac
        term chua giai duoc -> giu toa do hien tai cua truc do, truc con lai
        van bam theo cong thuc. Truoc day chi can mot truc thieu term la ca
        diem bi bo qua -> spring/vector dung yen khi keo vat nguon.
        Tra None CHI khi ca hai truc deu khong giai duoc (caller khong pin)."""
        if not (hasattr(self, "model") and self.model):
            return None
        if spot == "to":
            xterm = self.model.get_string(ATTR_END_X_TERM, "")
            yterm = self.model.get_string(ATTR_END_Y_TERM, "")
        else:
            xterm = self.model.get_string(ATTR_START_X_TERM, "")
            yterm = self.model.get_string(ATTR_START_Y_TERM, "")

        frame = self._coord_frame()

        def _ev(term, is_x):
            term = (term or "").strip()
            if not term:
                return None
            try:
                v = float(self._eval_bound_term(term, {}, is_x=is_x, receiver_frame=frame))
            except (TypeError, ValueError):
                return None
            if not math.isfinite(v):
                return None
            return frame.to_scene(v, 0.0)[0] if is_x else frame.to_scene(0.0, v)[1]

        nx = _ev(xterm, True)
        ny = _ev(yterm, False)
        if nx is None and ny is None:
            # Ca 2 truc deu khong giai duoc -> khong pin (caller giu hien trang).
            return None
        # Truc thieu term/khong giai duoc -> giu toa do hien tai cua truc do.
        cur = self.mapToScene(self.p_from if spot == "from" else self.p_to)
        if nx is None:
            nx = cur.x()
        if ny is None:
            ny = cur.y()
        return QPointF(nx, ny)

    @classmethod
    def sync_attached_endpoints(cls, target_widget: Widget):
        """Đồng bộ thời gian thực các đối tượng lò xo/vector/mũi tên gắn mút vào target_widget.

        LUU Y (Phase 60->61): duong dan production da chuyen sang
        `Widget.cascade_formula_updates` (lan qua ca widget khoi lan vat 2 diem
        mut); ham nay chi con duoc script do/audit trong `scratch/` goi truc tiep.
        """
        scene = target_widget.scene()
        if not scene:
            return
        target_name = getattr(target_widget, "name", "").strip().lower()
        if not target_name:
            return

        for item in scene.items():
            if isinstance(item, ArrowWidget) and item != target_widget:
                if getattr(item, "_is_handle", False) or getattr(item, "_is_modifier", False):
                    continue
                # Arrow NAY dang duoc keo TRUC TIEP (nam trong selection cua lan
                # keo nhom) -> no PHAI di RIGID (giu nguyen goc + chieu dai) cung
                # delta voi ca nhom, KHONG duoc tai-neo theo term. Neu khong,
                # keo (spring + rect) ma bo qua oval: sync(rect) keo mut end theo
                # rect nhung giu mut start o oval -> spring BI GIAN + DOI GOC sai
                # (user mong muon chi DOI VI TRI). Keo rieng rect (spring khong
                # duoc chon) van re-anchor binh thuong -> spring deo theo rect.
                if getattr(item, "_body_drag_suspend_pin", False):
                    continue
                # Cac mut duoc dinh vi HOAN TOAN bang cong thuc (term): chi
                # deo theo doi tuong dich ma chinh term tro den.
                t_to, _ = item.get_attached_target_info("to")
                t_from, _ = item.get_attached_target_info("from")
                if (t_to or "").strip().lower() != target_name and \
                   (t_from or "").strip().lower() != target_name:
                    continue
                # Giai LAI ca 2 mut tu FULL cong thuc (GIU offset '<Ball>.center + d.x').
                # Bug cu: dung calc_anchor_scene_pos (chi diem neo thuan) -> mat offset,
                # ca 2 mut cung tro ve tam vat dich -> Spring do chieu dai -> bien mat.
                # Mut nao term khong giai duoc (so tinh/trong/loi) -> GIU vi tri hien tai.
                cur_from = item.mapToScene(item.p_from)
                cur_to = item.mapToScene(item.p_to)
                new_from = item._resolve_endpoint_scene("from") or cur_from
                new_to = item._resolve_endpoint_scene("to") or cur_to
                if new_from != cur_from or new_to != cur_to:
                    item.set_endpoints(new_from, new_to)

    def update_from_model(self):
        """Cập nhật tọa độ và kích thước từ model sau khi lưu PropertyDialog."""
        super().update_from_model()
        self._mask_embed_cache = None
        self._mask_prepared_cache = None
        if hasattr(self, "model") and self.model:
            pt_from = self.model.get_point(ATTR_FROM, None)
            pt_to = self.model.get_point(ATTR_TO, None)
            if pt_from is not None and pt_to is not None:
                fx, fy = float(pt_from[0]), float(pt_from[1])
                tx, ty = float(pt_to[0]), float(pt_to[1])
                if math.isnan(fx) or math.isnan(fy):
                    fx, fy = 0.0, 0.0
                if math.isnan(tx) or math.isnan(ty):
                    tx, ty = fx, fy
                self.prepareGeometryChange()
                self.p_from = QPointF(0.0, 0.0)
                self.p_to = QPointF(tx - fx, ty - fy)
                self._in_init = True
                self.setPos(fx, fy)
                self._in_init = False
                self.model.put("x", fx)
                self.model.put("y", fy)
                if hasattr(self, "arrow_modifier") and self.arrow_modifier:
                    self.arrow_modifier.update_positions(self.p_from, self.p_to)

            b = self.model.get_double(ATTR_BREADTH, -1.0)
            new_hd = self.model.get_int(ATTR_DESIGN_HEAD, DESIGN_HEAD_DEFAULT)
            if (b > 0 and b != getattr(self, "breadth", None)) or new_hd != getattr(self, "head_design", None):
                self.prepareGeometryChange()
            if b > 0:
                self.breadth = b

            self.head_design = new_hd

            c = get_color(self.model, "color", None)
            if c:
                # ArrowWidget ve bang fill_color + border_color (than mui ten khoi).
                # KHONG broadcast sang line_color / head_color / spring_color -
                # VectorWidget va SpringWidget co mau rieng va tu cap nhat
                # trong update_from_model cua lop do (tranh loi "OK -> doi mau").
                if hasattr(self, "fill_color"):
                    self.fill_color = c

            bc = get_color(self.model, "bordercolor", None)
            if bc and hasattr(self, "border_color"):
                self.border_color = bc

            self.update()

    def create_property_dialog(self, parent=None):
        """Tạo hộp thoại thuộc tính đa tab cho ArrowWidget (ArrowSheet, EndpunktSheet, FarbSheet, CoordinateSystemSheet)."""
        from gui.dlg.property_dialog import PropertyDialog
        from gui.dlg.simple_arrow_sheet import ArrowSheet
        from gui.dlg.farb_sheet import FarbSheet
        from gui.dlg.bitmap_mask_sheet import BitmapMaskSheet
        from gui.dlg.coordinate_system_sheet import CoordinateSystemSheet

        pd = PropertyDialog(self.model, parent=parent, widget=self)
        self._add_point_binding_sheets(pd)
        pd.add_sheet(FarbSheet(pd))
        pd.add_sheet(BitmapMaskSheet(pd))
        pd.add_sheet(CoordinateSystemSheet(pd))
        # P1/P2 lo 2 điểm; bỏ Endpunkt/Fusspunkt để tránh trùng.
        pd.add_sheet(ArrowSheet(pd), PropertyDialog.FRONT)
        return pd
