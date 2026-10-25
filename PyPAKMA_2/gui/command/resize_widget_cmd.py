"""
Lệnh thay đổi kích thước Widget trên Canvas (Ánh xạ từ ResizeWidgetCommand.java).
"""
from PyQt6.QtCore import QRectF, QPointF
from gui.command.command import Command
from util.constants import CMD_RESIZE_WIDGET
from util.i18n import tr


class ResizeWidgetCommand(Command):
    """
    Thay đổi kích thước cua cua Widget (Width/Height) DONG THOI voi vi tri TAM
    (pos). Phase 46 doi co che resize: keo handle vua doi kich thuoc VUA di chuyen
    pos() de giu bat buoc "_rect LUON dinh tam tren pos" va giu canh/goc doi lap
    co dinh tren Scene. Vi vay undo/redo PHAI phuc hoi DU rect (kich thuoc) LAN
    center (pos), neu khong (kieu cu chi ghi width/height) se de lai pos/model.x/y
    SAI -> vat bi nhay lech khi Ctrl+Z.

    Ap dung qua CHINH code-path cua resize tuong tac (setRect + setPos) de model.x/y
    duoc itemChange ghi lai dung goc tren-trai, khong co drift.
    """
    def __init__(self, widget, old_rect: QRectF, old_center: QPointF,
                 new_rect: QRectF, new_center: QPointF):
        desc = f"{tr('cmd.resize_widget', CMD_RESIZE_WIDGET)}: {getattr(widget, 'name', widget.__class__.__name__)}"
        super().__init__(description=desc)
        self.widget = widget
        # _rect luon dang dinh tam (topLeft = -w/2, -h/2) nen luu truc tiep.
        self.old_rect = QRectF(old_rect)
        self.new_rect = QRectF(new_rect)
        self.old_center = QPointF(old_center)
        self.new_center = QPointF(new_center)

    def _apply(self, rect: QRectF, center: QPointF) -> bool:
        w = float(rect.width())
        h = float(rect.height())
        if w <= 0 or h <= 0:
            return False

        self.widget.prepareGeometryChange()
        # setRect ghi model width/height; update_pivot=False de KHONG dich
        # diem xoay (giu nguyen pivot nhu luc tha chuot thuc te).
        self.widget.setRect(QRectF(-w / 2.0, -h / 2.0, w, h), update_pivot=False)
        # setPos kich hoat itemChange -> model.x/y = goc tren-trai dung theo
        # _rect moi (pos = TAM). Thu tu setRect TRUOC setPos la bat buoc de
        # topLeft moi duoc dung khi tinh model.x/y.
        self.widget.setPos(float(center.x()), float(center.y()))

        # Cap nhat duong noi + cac widget khoi PHU THUOC cong thuc tro den no.
        if hasattr(self.widget, "connected_arrows"):
            for arrow in self.widget.connected_arrows:
                if hasattr(arrow, "update_position"):
                    arrow.update_position()
                elif hasattr(arrow, "update_path"):
                    arrow.update_path()

        from gui.widget.widget import Widget
        Widget.refresh_formula_dependents(self.widget)
        # Widget 2 diem mut (spring/vector/arrow) bi bo qua trong
        # refresh_formula_dependents -> phai dong bo neo/cong thuc rieng.
        from gui.widget.arrow_widget import ArrowWidget
        ArrowWidget.sync_attached_endpoints(self.widget)

        if self.widget.scene():
            self.widget.scene().update()
        return True

    def do_it(self) -> bool:
        return self._apply(self.new_rect, self.new_center)

    def undo_it(self) -> bool:
        return self._apply(self.old_rect, self.old_center)
