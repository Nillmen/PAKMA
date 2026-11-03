# -*- coding: utf-8 -*-
"""
Kiem tu tu dong cho goi 0.8.3 (TC7-164 -> TC7-169).

Bo nay N NOI TIEP danh so TC7 cua ban 0.8.2 (ket thuc o TC7-163).

Noi dung: (A) Tab Model duoc them menu chuot phai "thêm khoi" - bam vao cho
trong thi danh sach 8 khoi PM xuat ra ngay (khong qua 2 cap trung gian), khoi
xuat hien tai cho chuot, co Undo va tu duoc chon; bam chuot phai TREN mot khoi
van ra menu cua chinh khoi do (Properties...) nhu cu. (B) Doi co chu trong hop
Cai dat thi chu "Animation / Model / Script" to/hoi NGAY, khong phai mo lai app.
"""
import pytest
from PyQt6.QtCore import QPointF, QPoint
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QMenu, QGraphicsScene, QTabBar

from gui.pm_view import PMView
from gui.widget import PM_WIDGET_GROUPS, PM_WIDGET_LABELS, WidgetPanel
from gui.widget.pm_label_item import PMLabelItem
from gui.widget.pm_widgets import PM_WIDGET_MAP, PMConstantWidget
from gui.widget.widget import Widget
from util.constants import Icons, APP_FONT_FAMILY
from util.app_settings import AppSettings
from util.resource_manager import apply_app_stylesheet


class _FakeCtxEvent:
    """The gia cho QGraphicsSceneContextMenuEvent.

    Luu y kieu tra gia tri theo dung Qt6: scenePos() la QPointF con
    screenPos() la QPoint (menu.exec() chi nhan QPoint).
    """

    def __init__(self, pos):
        self._pos = pos
        self._accepted = False

    def scenePos(self):
        return self._pos

    def screenPos(self):
        return QPoint(int(self._pos.x()), int(self._pos.y()))

    def accept(self):
        self._accepted = True

    def isAccepted(self):
        return self._accepted


class _NoExecMenu(QMenu):
    """Menu khong thuc su popup (mode offscreen khong co man hinh)."""

    def exec(self, *args, **kwargs):
        return 0


def _model_panel() -> WidgetPanel:
    """Panel dung nhu Tab Model trong app that: bat menu, kind = model."""
    panel = WidgetPanel(width=1000, height=800)
    panel.component_menu_enabled = True
    panel.component_menu_kind = "model"
    return panel


def _flat_group_tools():
    return [tid for _k, _d, _c, ids in PM_WIDGET_GROUPS for tid in ids]


class _FakeStore:
    """Kho QSettings gia de test khong vit vao registry that."""

    def __init__(self, initial=None):
        self.data = dict(initial or {})

    def value(self, key, default=None):
        return self.data.get(key, default)

    def setValue(self, key, value):
        self.data[key] = value

    def remove(self, key):
        self.data.pop(key, None)

    def sync(self):
        pass


@pytest.fixture
def qss_app(qapp):
    """Bat stylesheet nhu app that - chinh QSS la ly do QTabBar khong theo font
    ung dung - va tra lai stylesheet cu sau test (qapp dung chung ca phien)."""
    cu = qapp.styleSheet()
    apply_app_stylesheet(qapp)
    yield qapp
    qapp.setStyleSheet(cu)


@pytest.fixture
def store():
    settings = AppSettings(store=_FakeStore())
    AppSettings._instance = settings
    yield settings
    AppSettings._instance = None


# ------------------------------------------------------------- TC7-164

def test_tc7_164_pm_groups_is_single_source():
    """PM_WIDGET_GROUPS phai khop 1:1 voi map + labels va khong co Effect Arrow."""
    tools = _flat_group_tools()
    assert tools == list(PM_WIDGET_MAP.keys())
    assert all(tid in PM_WIDGET_LABELS for tid in tools)
    # Mui ten Effect Arrow la cong cu keo noi hai khoi, khong tao duoc bang 1 chut.
    assert Icons.PM_EFFECT_ARROW not in tools

    # Palette Tab Model dung chinh danh muc nay -> van 10 nut, dung ten khoi.
    view = PMView()
    tips = [b.toolTip() for b in view.tool_button_group.buttons()]
    assert len(tips) == 10
    for _key, default in PM_WIDGET_LABELS.values():
        assert default in tips


# ------------------------------------------------------------- TC7-165

def test_tc7_165_model_menu_is_flat_list_of_blocks():
    """Model chi co mot loai khoi -> menu thang: 8 muc khoi ngay tren menu,
    khong con cap "Add Component > Model widgets" gian doan."""
    menu = _model_panel().build_component_menu(QPointF(0, 0))
    items = menu.actions()                      # giu tham chieu de QMenu khong bi GC

    assert [a.text() for a in items] == [d for _k, d in PM_WIDGET_LABELS.values()]
    assert all(not a.icon().isNull() for a in items)
    # Khong co menu con o tab Model.
    assert all(a.menu() is None for a in items)
    assert "Add Component" not in [a.text() for a in items]


# ------------------------------------------------------------- TC7-166

def test_tc7_166_menu_action_creates_block_at_click_with_undo():
    """Chon mot muc trong menu: khoi PM dung loai xuat hien tai cho chuot, duoc
    chon, va Undo go di duoc (dung lenh CreateWidgetCommand nhu Animation)."""
    panel = _model_panel()
    pos = QPointF(140.0, 90.0)
    before = len([i for i in panel.items() if isinstance(i, Widget)])
    menu = panel.build_component_menu(pos)       # giu tham chieu menu + submenu
    items = menu.actions()

    items[0].trigger()          # khoi dau tien = Constant
    created = [i for i in panel.items() if isinstance(i, PMConstantWidget)]
    assert len(created) == 1
    w = created[0]
    # Mot khoi PM them 1 Widget (PMLabelItem nhan ben trong khong phai Widget).
    assert len([i for i in panel.items() if isinstance(i, Widget)]) == before + 1
    assert w.isSelected() is True
    assert (w.pos().x(), w.pos().y()) == (pos.x(), pos.y())
    assert w.name == "c1"       # sinh ten theo PREFIX cua PMConstantWidget

    assert panel.command_processor.undo() is True
    assert w not in panel.items()
    assert panel.command_processor.redo() is True
    assert w in panel.items()


# ------------------------------------------------------------- TC7-167

def test_tc7_167_right_click_on_block_keeps_its_own_menu(monkeypatch):
    """Uu tien nhu Animation: chuot phai TREN khoi -> menu cua chinh no; con
    cho trong -> menu Add Component.

    Khoi PM co the bi chan boi PMLabelItem (nhan ben trong) - ca hai deu la
    'menu cua doi tuong' nen test chap nhan nhan dung la duoc.
    """
    panel = _model_panel()
    block = panel.create_widget_at(Icons.PM_CONSTANT, QPointF(120.0, 80.0))
    assert block is not None

    background_calls, object_calls = [], []

    def fake_build(scene_pos=None):
        background_calls.append(scene_pos)
        menu = _NoExecMenu()
        menu.addAction("Add Component")
        return menu

    def fake_item_menu(self, event):
        object_calls.append(self)
        event.accept()

    monkeypatch.setattr(panel, "build_component_menu", fake_build)
    monkeypatch.setattr(Widget, "contextMenuEvent", fake_item_menu)
    monkeypatch.setattr(PMLabelItem, "contextMenuEvent", fake_item_menu)

    # 1. Ngay tren khoi -> menu cua khoi, menu nen im lang
    ev = _FakeCtxEvent(QPointF(120.0, 80.0))
    panel.contextMenuEvent(ev)
    assert len(object_calls) == 1
    hit = object_calls[0]
    assert hit is block or hit.parentItem() is block
    assert background_calls == []
    assert ev.isAccepted()

    # 2. Cho trong -> menu Add Component van chay
    object_calls.clear()
    ev2 = _FakeCtxEvent(QPointF(600.0, 600.0))
    panel.contextMenuEvent(ev2)
    assert object_calls == []
    assert background_calls == [QPointF(600.0, 600.0)]


# ------------------------------------------------------------- TC7-168

def test_tc7_168_animation_menu_unchanged():
    """Ham dung chung da duoc mo rong: tab Animation (kind mac dinh) khong thay
    doi - van 3 nhom va khong lẫn khoi PM."""
    panel = WidgetPanel(width=1000, height=800)
    assert panel.component_menu_kind == "animation"
    assert panel.component_menu_enabled is False     # GraphView bat sau

    menu = panel.build_component_menu(QPointF(0, 0))   # giu tham chieu de khong bi GC
    add = menu.actions()[0]
    groups = add.menu().actions()
    assert [g.text() for g in groups] == [
        "Input controls", "Shapes & drawing", "Gauges & measurement"]
    texts = [a.text() for g in groups for a in g.menu().actions()]
    assert "Constant Widget" not in texts
    assert "Button" in texts


# ------------------------------------------------------------- TC7-169

def test_tc7_169_no_add_menu_outside_design_mode(monkeypatch):
    """Chuong trinh dang chay (khong phai design mode): chuot phai nen trong
    khong duoc mo menu them khoi nua."""
    panel = _model_panel()
    panel.set_design_mode(False)

    calls, fell_through = [], []
    monkeypatch.setattr(panel, "build_component_menu",
                        lambda scene_pos=None: calls.append(scene_pos) or _NoExecMenu())
    # Khi khong co menu nen, scene tra ve xu ly mac dinh cua QGraphicsScene.
    monkeypatch.setattr(QGraphicsScene, "contextMenuEvent",
                        lambda self, event: fell_through.append(event))

    ev = _FakeCtxEvent(QPointF(400.0, 400.0))
    panel.contextMenuEvent(ev)
    assert calls == []
    assert fell_through == [ev]


# ------------------------------------------------------------- TC7-170

def test_tc7_170_tab_caption_font_follows_setting_immediately(qss_app, store, qtbot):
    """Doi co chu trong hop Cai dat: chu "Animation / Model / Script" to len
    NGAY, khong phai tat mo lai app.

    Nguyen nhan: khi app co stylesheet, QTabBar khong lay font moi tu
    app.setFont() (do thuc nghiem: sau setFont(16), tabBar.font() van 9 va
    tabSizeHint nguyen 132x27), nen MainFrame phai ep font truc tiep len
    tung tab bar dang ton tai.
    """
    from gui.main_frame import MainFrame

    store.set_ui_font_size(8)
    qss_app.setFont(QFont(APP_FONT_FAMILY, 8))

    frame = MainFrame()
    qtbot.addWidget(frame)
    bar = frame.main_view.tabbed_pane.tabBar()
    assert bar.font().pointSize() == 8
    rong_ben = bar.tabSizeHint(0).width()

    # Dung dung duong cua hop Cai dat: ghi kho -> phat signal changed.
    store.set_ui_font_size(14)
    assert bar.font().pointSize() == 14
    # Tab must be re-measured too (text to hon thi bản tab phải nở ra, khong cat chu).
    assert bar.tabSizeHint(0).width() > rong_ben
    assert qss_app.font().pointSize() == 14
