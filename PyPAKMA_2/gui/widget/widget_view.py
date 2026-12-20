"""
Ánh xạ từ JScrollPane và Viewport camera trong JPAKMA.
Điều khiển Camera, Zoom mượt mà (Mouse Wheel), Kéo rê góc nhìn (Pan Canvas)
và vùng chọn nhiều đối tượng (Rubberband Selection).
"""
from PyQt6.QtWidgets import QGraphicsView
from PyQt6.QtCore import Qt, QCoreApplication, QPoint, QPointF, QRect, pyqtSignal, QEvent, QTimer
from PyQt6.QtGui import QPainter, QWheelEvent, QKeyEvent, QMouseEvent

from util.constants import Icons, ZOOM_DEFAULT, ZOOM_MIN, ZOOM_MAX, ZOOM_STEP_FACTOR, ZOOM_BAR_MARGIN
from util.coord_convention import y_scene_to_user


class WidgetView(QGraphicsView):
    """
    Khung nhìn đồ họa (Camera Viewport) hỗ trợ:
      - Kéo rê khung nhìn (Pan) bằng chuột giữa.
      - Di chuyển đối tượng khi nhấp trực tiếp vào Widget.
      - Kéo chuột trái trên vùng trống để quét hộp chọn nhiều đối tượng (Marquee).
      - Giữ Ctrl/Shift + kéo trên vùng trống để chọn cộng thêm (multi-select).
      - Lăn chuột (Mouse Wheel) để phóng to / thu nhỏ mượt mà theo vị trí con trỏ.
      - Phím tắt Ctrl + 0 để đưa mức Zoom về 100% chuẩn ban đầu.
    """
    zoom_changed = pyqtSignal(float)

    def __init__(self, scene=None, parent=None, show_axis_hint: bool = False):
        super().__init__(scene, parent)
        self._flushing_scene_paint = False
        self.setRenderHints(
            QPainter.RenderHint.Antialiasing |
            QPainter.RenderHint.SmoothPixmapTransform
        )
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.NoAnchor)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        # Cache nền lưới vào pixmap để tránh vẽ lại hàng trăm đường kẻ mỗi frame animation.
        self.setCacheMode(QGraphicsView.CacheModeFlag.CacheBackground)
        # Nhan su kien ban phim (Space de pan, Ctrl+0 de reset zoom) khi click vao canvas.
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)
        self.viewport().setMouseTracking(True)

        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        self._zoom_level = ZOOM_DEFAULT
        self._is_panning = False
        self._pan_start = QPoint()
        # Phan biet CLICK (bo chon) vs DRAG (pan) khi keo tren vung trong:
        self._pan_origin = QPoint()
        self._pan_moved = False
        self._pan_should_deselect = False

        # Danh sách điều khiển nổi (vd ZoomControlBar) luôn ghim vào viewport.
        self._floating_controls = []

        # Thanh dieu khien Zoom noi o goc duoi-phai.
        from gui.widget.zoom_control_bar import ZoomControlBar
        self.zoom_bar = ZoomControlBar(self)
        self.add_floating_control(self.zoom_bar, ZOOM_BAR_MARGIN, corner="bottom-right")

        # Hinh bieu dien truc Oxy da duoc LOAI BO khoi Workspace (user yeu cau
        # "xoa cai truc trong hinh"): mac dinh khong tao overlay. API
        # set_axis_hint_visible(True) van tao lai LAZY khi can chup anh /
        # lam tai lieu, nhung khong con chiem goc duoi-trai canh badge toa do.
        self.axis_hint = None
        if show_axis_hint:
            self.set_axis_hint_visible(True)

        # Lop phu text mo, trong suot hien thi toa do con tro (x, y) khi re tren workspace
        from gui.widget.cursor_coord_overlay import CursorCoordOverlay
        self.cursor_overlay = CursorCoordOverlay(self)
        # Thanh goi y noi khi dang o che do chon diem/doi tuong tren canvas (tao lazy).
        self.pick_banner = None
        self._pick_cancel_cb = None

        # Lắng nghe Resize của CHÍNH viewport (không phải view) để định vị lại
        # thanh nổi mỗi khi viewport đổi kích thước do cửa sổ layout lần đầu hoặc
        # do scrollbar ẩn/hiện (vd khi bam nut 100% -> reset_zoom).
        self.viewport().installEventFilter(self)

    @property
    def zoom_level(self) -> float:
        """Trả về hệ số phóng đại hiện tại."""
        return self._zoom_level

    @staticmethod
    def to_user_coords(scene_pos: QPointF):
        """Quy ước tọa độ Descartes chuẩn (vật lý) của Workspace.

        Gốc O(0,0) ở góc DƯỚI-TRÁI: Ox hướng sang phải, Oy hướng LÊN TRÊN, nên
        Scene (y hướng xuống) được lật dấu: y_người_dùng = -y_scene.
        Nhờ vậy điểm bên phải/trên gốc có tọa độ dương, bên trái/dưới gốc có
        tọa độ âm — đúng mô tả "X âm bên trái, Y âm phía dưới gốc".

        0.8.11: phép lật dùng chung util.coord_convention với hộp thoại Position
        để badge tọa độ chuột và ô nhập Y không bao giờ ngược dấu nhau nữa.
        """
        return scene_pos.x(), y_scene_to_user(scene_pos.y())

    def center_on_origin(self):
        """Đặt gốc tọa độ O(0,0) vào GÓC DƯỚI-TRÁI của viewport.

        Dùng cho canvas trống: toàn bộ vùng làm việc nhìn thấy nằm trong góc
        phần tư dương (x >= 0, y >= 0), không còn giá trị âm vô cớ khi mới mở
        trang. Kéo góc nhìn sang trái / xuống dưới sẽ vào miền X âm / Y âm.
        """
        vp = self.viewport()
        if vp.width() < 50 or vp.height() < 50:
            self.centerOn(0, 0)
            return
        visible = self.mapToScene(vp.rect()).boundingRect()
        # Tâm viewport phải rơi vào (nửa bề rộng, -nửa chiều cao) để O ở góc trái-dưới.
        self.centerOn(visible.width() / 2.0, -visible.height() / 2.0)

    def center_on_content(self):
        """Căn giữa góc nhìn vào toàn bộ nội dung hiện có trên Canvas."""
        scene = self.scene()
        if scene:
            import math
            rect = scene.itemsBoundingRect()
            if not (math.isnan(rect.x()) or math.isnan(rect.y()) or math.isnan(rect.width()) or math.isnan(rect.height())):
                if not rect.isEmpty() and rect.width() > 0 and rect.height() > 0:
                    vp_w = self.viewport().width()
                    vp_h = self.viewport().height()
                    if vp_w > 50 and vp_h > 50:
                        cx = rect.center().x()
                        cy = rect.center().y()
                        if rect.width() > vp_w:
                            cx = rect.left() + vp_w / 2.0 - 20.0
                        if rect.height() > vp_h:
                            cy = rect.top() + vp_h / 2.0 - 20.0
                        self.centerOn(cx, cy)
                        return
                    self.centerOn(rect.center())
                    return
            # Fallback: tính bounding box an toàn trên các item hợp lệ
            from PyQt6.QtCore import QRectF
            valid_rect = QRectF()
            for item in scene.items():
                if item.isVisible():
                    br = item.sceneBoundingRect()
                    if not (math.isnan(br.x()) or math.isnan(br.y()) or math.isnan(br.width()) or math.isnan(br.height())):
                        valid_rect = valid_rect.united(br)
            if valid_rect.isValid() and not valid_rect.isEmpty() and valid_rect.width() > 0:
                self.centerOn(valid_rect.center())
                return
        # Nếu chưa có đối tượng: đặt gốc O(0,0) ở góc dưới-trái (quy ước Descartes)
        self.center_on_origin()

    def scroll_to_origin(self):
        """Đưa góc nhìn về vị trí căn giữa nội dung."""
        self.center_on_content()

    def center_on_default_bounds(self):
        """Căn góc nhìn vào nội dung hiện có."""
        self.center_on_content()

    def zoom_in(self):
        """Phóng to góc nhìn 1 nấc."""
        factor = ZOOM_STEP_FACTOR
        new_zoom = self._zoom_level * factor
        if new_zoom <= ZOOM_MAX:
            self._zoom_level = new_zoom
            self.scale(factor, factor)
            self.zoom_changed.emit(self._zoom_level)

    def zoom_out(self):
        """Thu nhỏ góc nhìn 1 nấc."""
        factor = 1.0 / ZOOM_STEP_FACTOR
        new_zoom = self._zoom_level * factor
        if new_zoom >= ZOOM_MIN:
            self._zoom_level = new_zoom
            self.scale(factor, factor)
            self.zoom_changed.emit(self._zoom_level)

    def reset_zoom(self):
        """Đặt lại mức zoom về 1.0 (100%) và căn giữa vào nội dung."""
        self._zoom_level = ZOOM_DEFAULT
        self.resetTransform()
        self.zoom_changed.emit(self._zoom_level)
        self.center_on_content()
        self._schedule_reposition()

    def set_zoom_level(self, zoom: float):
        """Phong to/thu nho den MUC zoom tuyet doi (khong theo nấc), giem tam khung nhin.

        Du dung cho nut [-] [+] va thanh truot: tam khung nhin du giu co
        (AnchorViewCenter) de khong bi nhay goc khi keo thanh truot lien tuc.
        """
        zoom = max(ZOOM_MIN, min(ZOOM_MAX, float(zoom)))
        if self._zoom_level <= 0:
            return
        factor = zoom / self._zoom_level
        if abs(factor - 1.0) < 1e-6:
            self.zoom_changed.emit(self._zoom_level)
            return
        old_anchor = self.transformationAnchor()
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.scale(factor, factor)
        self.setTransformationAnchor(old_anchor)
        self._zoom_level = zoom
        self.zoom_changed.emit(zoom)
        self._schedule_reposition()

    def fit_view(self):
        """Fit: tu dong chon muc zoom de CA SO DO nam trong khung nhin va can giua no."""
        import math
        scene = self.scene()
        if not scene:
            return
        rect = scene.itemsBoundingRect()
        if (rect.isEmpty() or rect.width() <= 0 or rect.height() <= 0
                or math.isnan(rect.width()) or math.isnan(rect.height())):
            self.reset_zoom()
            return
        vp = self.viewport()
        avail_w = max(10, vp.width() - 2 * ZOOM_BAR_MARGIN)
        avail_h = max(10, vp.height() - 2 * ZOOM_BAR_MARGIN)
        fit = min(avail_w / rect.width(), avail_h / rect.height())
        self.set_zoom_level(fit)
        self.centerOn(rect.center())
        self._schedule_reposition()

    # ------------------------------------------------------------------
    # Dieu khien noi (floating) tren viewport - ZoomControlBar
    # ------------------------------------------------------------------
    def add_floating_control(self, widget, margin: int = ZOOM_BAR_MARGIN,
                             corner: str = "bottom-left"):
        """Ghim một widget điều khiển nổi vào một góc của Canvas viewport.

        corner: "bottom-left", "bottom-right", "top-left", "top-right".

        PHAI la con cua chinh view (QGraphicsView), KHONG phai viewport: khi cuon/
        pan, QGraphicsView gọi viewport()->scroll() làm lê luôn các widget con của
        viewport -> thanh nổi se bi trôi theo sơ đô. View thì khong bi scroll nên
        con cua nó co dinh.
        """
        widget.setParent(self)
        self._floating_controls.append((widget, margin, corner))
        widget.show()
        widget.raise_()
        self._reposition_floating()

    def _reposition_floating(self):
        """Dat lại vị trí các điều khiển nổi theo goc cua viewport (toạ độ view).

        Cac điều khiển góc PHẢI được đặt trước: thanh Zoom có bề rộng cố định
        (~400px), nên ở cửa sổ hẹp nó trùm gần hết đáy và sẽ đè lên hint Oxy ở
        góc trái. Khi đó hint Oxy được đẩy lên ngay trên thanh Zoom.
        """
        vp = self.viewport()
        origin = vp.mapTo(self, QPoint(0, 0))
        vx, vy = origin.x(), origin.y()
        vw, vh = vp.width(), vp.height()
        ordered = sorted(self._floating_controls,
                         key=lambda it: 0 if it[2].endswith("right") else 1)
        placed = []
        for widget, margin, corner in ordered:
            if not widget.isVisible():
                continue
            widget.adjustSize()
            w, h = widget.width(), widget.height()
            if corner == "top-left":
                x = vx + margin
                y = vy + margin
            elif corner == "top-center":
                x = vx + max(margin, (vw - w) // 2)
                y = vy + margin
            elif corner == "top-right":
                x = vx + vw - w - margin
                y = vy + margin
            elif corner == "bottom-right":
                x = vx + vw - w - margin
                y = vy + vh - h - margin
            else:  # "bottom-left" (mac dinh)
                x = vx + margin
                y = vy + vh - h - margin
            rect = QRect(x, y, w, h)
            # Tranh chong lan: day len tren (voi bottom-*) hoac xuong duoi (voi top-*).
            for other in placed:
                if rect.intersects(other):
                    if corner.startswith("top-"):
                        rect.moveTop(other.bottom() + margin)
                    else:
                        rect.moveBottom(other.top() - margin)
            rect.moveTop(max(vy + margin, rect.top()))
            widget.move(rect.x(), rect.y())
            placed.append(rect)

    def _schedule_reposition(self):
        """Hoãn định vị tới vòng lặp sự kiện kế tiếp.

        Cac thao doi zoom/transform (set_zoom_level, fit_view, reset_zoom, wheel)
        co the khien viewport co gian TAM THOI khi scrollbar bat/tat. Dinh vi truc
        tiep se an phai kich thuoc trung gian va ket o vi tri sai; hoãn 0ms giup
        doc kich thuoc CUOI CUNG da on dinh (sau khi moi dao dong ket thuc).
        """
        QTimer.singleShot(0, self._reposition_floating)

    def set_axis_hint_visible(self, visible: bool):
        """An/hiện hình biểu diễn trục tọa độ Oxy (tạo LAZY khi cần)."""
        hint = getattr(self, "axis_hint", None)
        if visible and hint is None:
            from gui.widget.axis_hint_overlay import AxisHintOverlay
            self.axis_hint = hint = AxisHintOverlay(self)
            self.add_floating_control(hint, ZOOM_BAR_MARGIN, corner="bottom-left")
        if hint is not None:
            hint.setVisible(visible)
            if visible:
                hint.raise_()
            self._schedule_reposition()

    def set_zoom_bar_visible(self, visible: bool):
        """An/hiện thanh Zoom (ẩn khi sang Presentation Mode)."""
        bar = getattr(self, "zoom_bar", None)
        if bar is not None:
            bar.setVisible(visible)
            if visible:
                bar.raise_()
            self._schedule_reposition()

    def set_pick_hint(self, text: str = "", *, on_cancel=None, on_confirm=None) -> None:
        """Hiện/ẩn banner gợi ý nổi ở top-center kèm nút OK (nếu có xác nhận) và nút Hủy."""
        self._pick_cancel_cb = on_cancel if text else None
        self._pick_confirm_cb = on_confirm if text else None
        banner = getattr(self, "pick_banner", None)
        if not text:
            if banner is not None:
                banner.setMinimumWidth(0)
                banner.hide()
            return
        from util.i18n import tr
        if banner is None:
            from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton
            banner = QFrame(self)
            banner.setObjectName("CanvasPickBanner")
            banner.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
            banner.setCursor(Qt.CursorShape.ArrowCursor)
            lay = QHBoxLayout(banner)
            lay.setContentsMargins(12, 6, 8, 6)
            lay.setSpacing(8)
            lbl = QLabel(banner)
            lbl.setObjectName("CanvasPickLabel")
            btn_ok = QPushButton(banner)
            btn_ok.setObjectName("CanvasPickOkBtn")
            btn_ok.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_ok.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            btn_ok.clicked.connect(self._on_pick_confirm_clicked)
            btn_cancel = QPushButton(banner)
            btn_cancel.setObjectName("CanvasPickCancelBtn")
            btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_cancel.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            btn_cancel.clicked.connect(self._on_pick_cancel_clicked)
            lay.addWidget(lbl)
            lay.addWidget(btn_ok)
            lay.addWidget(btn_cancel)
            banner._lbl = lbl
            banner._btn_ok = btn_ok
            banner._btn_cancel = btn_cancel
            self.pick_banner = banner
            self.add_floating_control(banner, margin=12, corner="top-center")
        was_hidden = banner.isHidden()
        banner._lbl.setText(str(text))
        has_confirm = callable(on_confirm)
        banner._btn_ok.setText(tr("dialog.btn_ok", "OK"))
        banner._btn_ok.setVisible(has_confirm)
        banner._btn_cancel.setText(tr("dialog.btn_cancel", "Cancel"))
        if was_hidden:
            banner.setMinimumWidth(0)
        banner.adjustSize()
        if has_confirm:
            # Giữ chiều rộng không co giật khi số chữ số tọa độ (x, y) thay đổi lúc kéo marker.
            banner.setMinimumWidth(max(banner.minimumWidth(), banner.sizeHint().width()))
            banner.adjustSize()
        banner.setVisible(True)
        banner.raise_()
        self._reposition_floating()

    def _on_pick_confirm_clicked(self) -> None:
        cb = getattr(self, "_pick_confirm_cb", None)
        if callable(cb):
            cb()
            return
        scene = self.scene()
        confirm = getattr(scene, "confirm_canvas_pick", None)
        if callable(confirm):
            confirm()

    def _on_pick_cancel_clicked(self) -> None:
        cb = self._pick_cancel_cb
        if callable(cb):
            cb()
            return
        scene = self.scene()
        cancel = getattr(scene, "cancel_canvas_pick", None)
        if callable(cancel):
            cancel(notify=True)

    def resizeEvent(self, event):
        """Giữ các điều khiển nổi bám đúng goc khi canvas bi thay doi kich thuoc."""
        super().resizeEvent(event)
        self._schedule_reposition()

    def changeEvent(self, event):
        """Doi co chu cua ung dung (hop Cai dat) -> dinh lai dieu khien noi.

        Thanh ZoomControlBar tu no ra theo co chu (o %, nut [-]/[+]), nen neu
        khong goi lai adjustSize + reposition thi no vuot ra ngoai goc hoac
        de len hint Oxy o goc trai."""
        super().changeEvent(event)
        if event.type() == QEvent.Type.FontChange:
            self._schedule_reposition()

    def viewportEvent(self, event):
        """Đẩy hết MetaCall chờ của scene trước khi Qt xử lý QPaintEvent cục bộ.

        Trong Qt 6, nếu lớp phủ nổi (vd SimStatusBadge cập nhật t, CursorCoordOverlay)
        hoặc hệ điều hành gửi Paint cục bộ trong khoảng giữa lúc item.setPos()/
        scene.update() chạy và lúc _q_emitUpdated()/_q_processDirtyItems() kịp phát,
        QGraphicsView::viewportEvent có thể xóa cờ/vùng bẩn chờ của scene trước khi
        vùng cũ của vật được chuyển sang viewport, để lại bóng ma pixel (vd tường và
        bia đích trong kanone.pap).
        """
        if (
            event.type() == QEvent.Type.Paint
            and not self._flushing_scene_paint
            and hasattr(event, "region")
            and hasattr(event, "rect")
        ):
            scene = self.scene()
            if scene is not None:
                reg = event.region()
                if reg.rectCount() > 1 or event.rect() != self.viewport().rect():
                    self._flushing_scene_paint = True
                    try:
                        QCoreApplication.sendPostedEvents(scene, int(QEvent.Type.MetaCall))
                    finally:
                        self._flushing_scene_paint = False
        return super().viewportEvent(event)

    def eventFilter(self, obj, event):
        """Dinh lại vị trí điều khiển nổi khi viewport Resize, an cursor_overlay khi chuot roi khoi."""
        if obj is self.viewport():
            if event.type() == QEvent.Type.Resize:
                self._schedule_reposition()
                # Toa do da doi theo khung moi -> badge cu se sai vi tri, an di.
                if hasattr(self, "cursor_overlay") and self.cursor_overlay is not None:
                    self.cursor_overlay.hide()
            elif event.type() == QEvent.Type.Leave:
                if hasattr(self, "cursor_overlay") and self.cursor_overlay is not None:
                    self.cursor_overlay.hide()
        return super().eventFilter(obj, event)

    def leaveEvent(self, event):
        """An lop phu toa do con tro khi chuot roi khoi View."""
        super().leaveEvent(event)
        if hasattr(self, "cursor_overlay") and self.cursor_overlay is not None:
            self.cursor_overlay.hide()

    def showEvent(self, event):
        """Khi hiển thị View lần đầu, tự động căn giữa vào nội dung sau khi layout hoàn tất."""
        super().showEvent(event)
        if not hasattr(self, "_init_centered"):
            self._init_centered = True
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(0, self.center_on_content)
            # Dam bao thanh noi nam dung goc sau khi layout dau tien hoan tat
            # (tru hop cua so chua maximized luc khoi dong)-> viewport Resize
            # co the chay truoc khi co kich thuoc that).
            QTimer.singleShot(0, self._reposition_floating)

    # ----- UU TIEN dieu khien khi dang cong cu ve (khac phuc diem yeu UX
    #           ke thua tu JPAKMA/PAKMA: keo resize la them component moi) ----
    def _is_creation_tool(self, tool_id) -> bool:
        """Cong cu VE COMPONENT (Pointer va noi day arrow khong tinh)."""
        from gui.widget.widget_panel import ANIMATION_WIDGET_MAP, PM_WIDGET_MAP
        return tool_id in ANIMATION_WIDGET_MAP or tool_id in PM_WIDGET_MAP

    def _handle_item_at(self, viewport_pos):
        """Tra ve diem neo ResizeHandle/ArrowHandle dang hien duoi con tro, hoac
        None. Chung chi xuat hien khi mot widget dang duoc chon (vi du vua dat
        xong component) -> do la luc nguoi dung muon keo nong to no."""
        scene = self.scene()
        if scene is None:
            return None
        from gui.widget.resize_handle import ResizeHandle
        from gui.widget.arrow_widget_modifier import ArrowHandle
        sp = self.mapToScene(viewport_pos)
        for item in scene.items(sp):
            if isinstance(item, (ResizeHandle, ArrowHandle)) and item.isVisible():
                return item
        return None

    def _widget_body_at(self, viewport_pos):
        """Tra ve Widget (than, co the keo di) dang nam duoi con tro, hoac None.
        Loai tru diem neo resize/mui ten, day noi (ConnectionWidget) va cac item
        con cua modifier. Dung trong mousePress de uu tien DI CHUYEN widget da co
        thay vi dat mot component moi de trung len."""
        scene = self.scene()
        if scene is None:
            return None
        from PyQt6.QtWidgets import QGraphicsItem
        from gui.widget.widget import Widget
        from gui.widget.connection_widget import ConnectionWidget
        from gui.widget.resize_handle import ResizeHandle
        from gui.widget.arrow_widget_modifier import ArrowHandle
        sp = self.mapToScene(viewport_pos)
        for item in scene.items(sp):
            if isinstance(item, (ResizeHandle, ArrowHandle)):
                continue
            if not isinstance(item, Widget) or isinstance(item, ConnectionWidget):
                continue
            if getattr(item, "_is_handle", False) or getattr(item, "_is_modifier", False):
                continue
            if item.parentItem() is not None:
                continue
            if not (item.flags() & QGraphicsItem.GraphicsItemFlag.ItemIsMovable):
                continue
            local_pt = item.mapFromScene(sp)
            # boundingRect() của nhiều widget được mở rộng thêm POINT_MARKER_MARGIN (26px)
            # để tránh vết hằn khi kéo; kiểm tra thân thực (shape() nếu widget có
            # override, ngược lại rect()) để vùng lề 26px quanh vật không nuốt click tạo mới.
            has_custom_shape = any(
                "shape" in cls.__dict__
                for cls in type(item).__mro__
                if cls not in (Widget, QGraphicsItem, object)
            )
            if has_custom_shape:
                if item.shape().contains(local_pt):
                    return item
            elif callable(getattr(item, "rect", None)) and not (hasattr(item, "p_from") and hasattr(item, "p_to")):
                body = item.rect()
                if body is not None and not body.isEmpty() and body.contains(local_pt):
                    return item
            elif item.boundingRect().contains(local_pt):
                return item
        return None

    def mousePressEvent(self, event: QMouseEvent):
        """
        Xử lý thông minh giữa:
          1. Quét chọn nhiều đối tượng (Marquee) khi kéo chuột trái trên vùng trống.
          2. Kéo góc nhìn (Pan) khi giữ chuột giữa.
          3. Di chuyển Widget khi nhấp trúng đối tượng.
          4. Thực thi công cụ khi Toolbar đang chọn tool khác Pointer.
        """
        current_scene = self.scene()
        if getattr(current_scene, "_pick_request", None) is not None:
            # Khi đang pick tọa độ/đối tượng: vẫn cho pan bằng chuột giữa;
            # chuột trái/phải chuyển thẳng xuống WidgetPanel.mousePressEvent
            # để không nuốt click nền trống thành pan hay kích hoạt tool vẽ.
            if event.button() != Qt.MouseButton.MiddleButton:
                super().mousePressEvent(event)
                return
        active_tool = getattr(current_scene, "current_tool", Icons.POINTER)

        # 1. Neu dang chon cong cu ve component -> mac dinh TAO doi tuong MOI
        #    tai cho click (chuyen thang cho Scene). HAI NGOAI LE uu tien DIEU
        #    KHIEN doi tuong da co thay vi de trung (cai tien UX so voi
        #    JPAKMA/PAKMA):
        #      a) con tro nam tren diem neo resize/mui ten cua widget DANG chon
        #         -> tra ve POINTER de keo nong to chay ngay;
        #      b) con tro nam tren THAN cua mot widget da co -> tra ve POINTER de
        #         phep bam tiep theo CHON + KEO DI widget do (uu tien di chuyen
        #         hon la tao moi de trung len). Chi ap dung cho cong cu ve
        #         component; tool noi day (Effect Arrow) khong thuoc tap nay nen
        #         van giu duoc cach bam-len-khoi-de-noi nhu cu.
        if active_tool != Icons.POINTER:
            ctrl = getattr(current_scene, "mouse_control", None)
            in_polygon_drawing = (
                ctrl is not None
                and (
                    getattr(ctrl, "state", None) == getattr(ctrl, "STATE_POLYGON_DRAWING", "polygon_drawing")
                    or getattr(ctrl, "polygon_strategy", None) is not None
                )
            )
            if in_polygon_drawing:
                super().mousePressEvent(event)
                return
            prioritize_existing = (
                self._is_creation_tool(active_tool)
                and (self._handle_item_at(event.pos()) is not None
                     or self._widget_body_at(event.pos()) is not None)
            )
            if not prioritize_existing:
                super().mousePressEvent(event)
                return
            if ctrl is not None:
                ctrl.cancel_active_tool()   # ve POINTER + dong bo palette highlight
            else:
                current_scene.set_tool(Icons.POINTER)
            active_tool = Icons.POINTER

        # 2. Chuột giữa luôn dùng để kéo khung nhìn
        if event.button() == Qt.MouseButton.MiddleButton:
            self._is_panning = True
            self._pan_moved = False
            self._pan_should_deselect = False
            self._pan_start = event.pos()
            self._pan_origin = QPoint(event.pos())
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return

        # 3. Chuột trái
        if event.button() == Qt.MouseButton.LeftButton:
            item = self.itemAt(event.pos())
            is_shift = bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
            is_ctrl = bool(event.modifiers() & Qt.KeyboardModifier.ControlModifier)

            # 3a: Nhấp/kéo trên vung TRONG cua Canvas:
            #   - Giu Shift/Ctrl -> chuyen tiep cho Scene de ve HOP CHON VUNG
            #     (Marquee Selection Box), cong tru them doi tuong.
            #   - Khong giu phim -> PAN workspace (thao tac dung nhieu hon).
            #     Neu chi CLICK khong keo (khong di chuyen) se bo chon o release.
            if item is None:
                if is_shift or is_ctrl:
                    super().mousePressEvent(event)
                    return
                self._is_panning = True
                self._pan_moved = False
                self._pan_should_deselect = True
                self._pan_start = event.pos()
                self._pan_origin = QPoint(event.pos())
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
                event.accept()
                return

            # Trường hợp 3b: Nhấp trúng Widget/Item
            if is_shift and not is_ctrl:
                # Đồng bộ phím Shift để Qt QGraphicsScene nhận diện tương đương Ctrl (Multi-selection)
                synthetic_event = QMouseEvent(
                    event.type(),
                    event.position(),
                    event.scenePosition(),
                    event.globalPosition(),
                    event.button(),
                    event.buttons(),
                    event.modifiers() | Qt.KeyboardModifier.ControlModifier,
                    event.pointingDevice()
                )
                super().mousePressEvent(synthetic_event)
                return

            super().mousePressEvent(event)
            return

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        """Thực hiện kéo góc nhìn khi cờ _is_panning đang bật và cập nhật tọa độ con trỏ (x, y)."""
        # Cập nhật lớp phủ text mờ hiển thị tọa độ con trỏ theo quy ước Descartes (Oy hướng lên)
        x, y = self.to_user_coords(self.mapToScene(event.pos()))
        if hasattr(self, "cursor_overlay") and self.cursor_overlay is not None:
            self.cursor_overlay.update_coords(x, y, event.pos(), self.viewport().geometry())

        if self._is_panning:
            # Nguong 3px phan biet click vs drag (de release quyet dinh bo chon).
            if (event.pos() - self._pan_origin).manhattanLength() > 3:
                self._pan_moved = True
            delta = event.pos() - self._pan_start
            self._pan_start = event.pos()
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() - delta.x()
            )
            self.verticalScrollBar().setValue(
                self.verticalScrollBar().value() - delta.y()
            )
            event.accept()
            return

        # Khi dang cong cu VE ma di qua diem neo cua doi tuong da chon -> bo
        # cursor Cross de cursor huong cua chinh diem neo (resize) tu hien, bao
        # nguoi dung noi day keo nong duoc ngay khong can doi sang mui ten.
        move_tool = getattr(self.scene(), "current_tool", Icons.POINTER)
        if self._is_creation_tool(move_tool) and getattr(self.scene(), "_pick_request", None) is None:
            if self._handle_item_at(event.pos()) is not None:
                self.viewport().unsetCursor()
            else:
                self.viewport().setCursor(Qt.CursorShape.CrossCursor)

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        """Kết thúc kéo rê hoặc kết thúc hộp quét chọn."""
        if self._is_panning:
            self._is_panning = False
            # CLICK don (khong keo) tren vung trong -> bo chon toan bo (giua
            # nguyen hanh vi nhu khi click o che do marquee cu).
            if self._pan_should_deselect and not self._pan_moved:
                scene = self.scene()
                if scene is not None:
                    scene.clearSelection()
            self._pan_should_deselect = False
            self._pan_moved = False
            curr_scene = self.scene()
            curr_tool = getattr(curr_scene, "current_tool", Icons.POINTER)
            if getattr(curr_scene, "_pick_request", None) is not None:
                self.setCursor(Qt.CursorShape.CrossCursor)
            elif curr_tool != Icons.POINTER:
                self.setCursor(Qt.CursorShape.CrossCursor)
            else:
                self.unsetCursor()
            event.accept()
            return

        if self.dragMode() == QGraphicsView.DragMode.RubberBandDrag:
            self.setDragMode(QGraphicsView.DragMode.NoDrag)

        if (event.modifiers() & Qt.KeyboardModifier.ShiftModifier) and not (event.modifiers() & Qt.KeyboardModifier.ControlModifier):
            synthetic_event = QMouseEvent(
                event.type(),
                event.position(),
                event.scenePosition(),
                event.globalPosition(),
                event.button(),
                event.buttons(),
                event.modifiers() | Qt.KeyboardModifier.ControlModifier,
                event.pointingDevice()
            )
            super().mouseReleaseEvent(synthetic_event)
            return

        super().mouseReleaseEvent(event)

    def wheelEvent(self, event: QWheelEvent):
        """Lăn chuột để phóng to / thu nhỏ mượt mà theo vị trí con trỏ.

        Widget có nội dung dài hơn khung (TextViewWidget) tự nhận lăn chuột để
        cuộn nội dung; chỉ khi widget không cuộn được mới zoom cả sân khấu.
        """
        if self._forward_wheel_to_item(event):
            return

        delta = event.angleDelta().y()
        if delta == 0:
            return

        factor = ZOOM_STEP_FACTOR if delta > 0 else (1.0 / ZOOM_STEP_FACTOR)
        new_zoom = self._zoom_level * factor

        # Giới hạn zoom từ ZOOM_MIN đến ZOOM_MAX
        if ZOOM_MIN <= new_zoom <= ZOOM_MAX:
            self._zoom_level = new_zoom
            self.scale(factor, factor)
            self.zoom_changed.emit(self._zoom_level)
            self._schedule_reposition()

        event.accept()

    def _forward_wheel_to_item(self, event: QWheelEvent) -> bool:
        """Chuyển lăn chuột cho widget nội dung dưới con trỏ (nếu nó cuộn được)."""
        item = self.itemAt(event.position().toPoint())
        while item is not None:
            scroll = getattr(item, "scroll_by_wheel", None)
            if callable(scroll) and scroll(event):
                event.accept()
                return True
            item = item.parentItem()
        return False

    def keyPressEvent(self, event: QKeyEvent):
        """Phim tat: Ctrl+0 reset zoom ve 100%. (Pan = keo chuot trai/mac dinh; khong dung Space nua.)"""
        if (event.modifiers() & Qt.KeyboardModifier.ControlModifier) and event.key() == Qt.Key.Key_0:
            self.reset_zoom()
            event.accept()
            return

        super().keyPressEvent(event)
