# -*- coding: utf-8 -*-
"""
Kiểm thử tự động cho bản 0.9.0 — Live values dùng thật được với dự án kịch bản.

Khởi đầu chuỗi kiểm thử TC9 cho Tuần 9 (bản 0.9.0).

Nội dung:
  TC9-01  Đóng bảng (Close) rồi mở lại: bảng TIẾP TỤC ghi bước, không chết
           và không in dòng nhân đôi (nối lại signal trong showEvent).
  TC9-02  Chế độ kịch bản: mỗi khung hình (step_executed) phát một bước
           mang biến số của kịch bản; hằng số PASCL (PI, G) bị loại.
  TC9-03  Biến kịch bản lạ tự mở hàng riêng (bảng biến kiểu PAKMA 2002, chiều dọc).
  TC9-04  Bước chỉ khác nhau mỗi thời gian (giá trị không đổi) bị bỏ qua.
  TC9-05  Khối PM bỏ trống (không có trong state) KHÔNG tạo thêm điểm dò.
  TC9-06  Chế độ ngang: mọi cột chia đều bề ngang (Stretch) phủ kín bảng.
  TC9-07  Script Y hướng lên (0.9.0): moveTo(200,100) lưu model y = -100.
  TC9-08  Getter Y trả số dương hướng lên, khớp số đã viết trong script.
  TC9-09  Widget gắn hệ tọa độ (coordsys): chỉ to_screen MỘT lần, không
           bị đảo dấu chồng lặp.
"""
from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtWidgets import QHeaderView

from gui.dlg.live_values_dialog import LiveValuesDialog
from model.widget_model import WidgetModel
from pme.pme_engine import PMEEngine
from pme.script.widget_wrapper import WidgetWrapper


# ---------------------------------------------------------------- helpers

def _fake_doc(*models):
    return type("Doc", (), {
        "model": type("M", (), {"widgets": {m.name: m for m in models}})(),
        "connections_data": [],
    })()


def _pm_model(name, widget_type):
    return WidgetModel(name=name, widget_type=widget_type)


class _FakeEngine(QObject):
    step_dispatched = pyqtSignal(float, dict)
    state_changed = pyqtSignal(str)
    simulation_finished = pyqtSignal()

    def __init__(self, doc):
        super().__init__()
        self.doc = doc
        self.solver = None
        self.trace_buffer = type("TB", (), {"snapshots": []})()


def _dialog_for(qtbot, engine):
    dlg = LiveValuesDialog(engine)
    qtbot.addWidget(dlg)
    return dlg


# ------------------------------------------------------------- TC9-01

def test_tc9_01_reopen_reconnects_without_duplicates(qtbot):
    """Close roi mo lai: bang van ghi duoc va moi buoc chi ghi MOT cot (khong nhan doi)."""
    engine = _FakeEngine(_fake_doc(_pm_model("c1", "PMConstantWidget")))
    dlg = _dialog_for(qtbot, engine)
    dlg.show()
    dlg.close()
    dlg.show()  # showEvent phai noi lai signal sau khi closeEvent ngat

    engine.step_dispatched.emit(0.1, {"c1": 1.0})
    engine.step_dispatched.emit(0.2, {"c1": 2.0})
    assert dlg.table.rowCount() == 2                 # 2 bien: t, c1
    assert dlg.table.columnCount() == 4              # 2 co dinh + 2 diem do (khong nhan doi)
    r_c1 = dlg.var_names.index("c1")
    assert dlg.table.item(r_c1, dlg.table.columnCount() - 1).text() == "2"  # diem do moi nhat


# ------------------------------------------------------------- TC9-02

def test_tc9_02_script_frame_emits_numeric_vars(qtbot):
    """Che do kich ban: step_executed -> step_dispatched mang bien so, loai hang so."""
    doc = _fake_doc()
    engine = PMEEngine(doc)
    engine.script_interpreter = type("I", (), {
        "thread": type("T", (), {"evaluator": type("Ev", (), {
            "globals": {"t": 0.4, "vx": 3.5, "PI": 3.1416, "G": 9.81,
                        "name": "obj"},
        })()})(),
    })()
    seen = []
    engine.step_dispatched.connect(lambda t, s: seen.append((t, s)))

    engine._on_script_frame()

    assert seen, "khong phat buoc nao"
    t, state = seen[0]
    assert t == 0.4
    assert state == {"t": 0.4, "vx": 3.5}  # PI/G la hang so, name khong so


# ------------------------------------------------------------- TC9-03

def test_tc9_03_script_var_opens_own_column(qtbot):
    """Bien kich ban chua co tu truoc (vx) tu mo hang rieng (chieu doc)."""
    engine = _FakeEngine(_fake_doc(_pm_model("c1", "PMConstantWidget")))
    dlg = _dialog_for(qtbot, engine)

    engine.step_dispatched.emit(0.1, {"c1": 1.0, "vx": 5.0})

    assert dlg.var_names[:3] == ["t", "c1", "vx"]
    assert dlg.table.rowCount() == 3
    r_vx = dlg.var_names.index("vx")
    assert dlg.table.item(r_vx, 2).text() == "5"      # cot diem do dau tien (col 2)


# ------------------------------------------------------------- TC9-04

def test_tc9_04_rows_without_value_change_are_skipped(qtbot):
    """Chi thoi gian tang, moi gia tri giong het -> khong ghi them cot diem do."""
    engine = _FakeEngine(_fake_doc(_pm_model("c1", "PMConstantWidget")))
    dlg = _dialog_for(qtbot, engine)

    engine.step_dispatched.emit(0.0, {"c1": 9.81})
    engine.step_dispatched.emit(0.1, {"c1": 9.81})
    engine.step_dispatched.emit(0.2, {"c1": 9.81})
    assert dlg.table.columnCount() == 3  # 2 cot co dinh + 1 diem do (2 buoc vo nghia bi loc)

    engine.step_dispatched.emit(0.3, {"c1": 10.0})
    assert dlg.table.columnCount() == 4  # co gia tri doi -> ghi them diem do


# ------------------------------------------------------------- TC9-05

def test_tc9_05_empty_block_never_occupies_column(qtbot):
    """Khoi PM bo trong (kanone: F1/C1...) khong tao them cot diem do rong."""
    engine = _FakeEngine(_fake_doc(
        _pm_model("c1", "PMConstantWidget"),
        _pm_model("f1", "PMFunctionWidget")))
    dlg = _dialog_for(qtbot, engine)

    engine.step_dispatched.emit(0.1, {"c1": 2.0})  # f1 khong bao co gia tri

    assert dlg.table.columnCount() == 3            # chi 1 cot diem do
    r_f1 = dlg.var_names.index("f1")
    assert dlg.table.item(r_f1, 2).text() == ""    # o cua f1 trong


# ------------------------------------------------------------- TC9-06

def test_tc9_06_columns_share_width_evenly(qtbot):
    """Che do ngang: moi cot bien chia deu be ngang (Stretch) phu kin bang."""
    engine = _FakeEngine(_fake_doc(_pm_model("c1", "PMConstantWidget")))
    dlg = _dialog_for(qtbot, engine)
    dlg.set_orientation("horizontal")
    engine.step_dispatched.emit(0.1, {"c1": 1.0})

    header = dlg.table.horizontalHeader()
    for column in range(dlg.table.columnCount()):
        assert header.sectionResizeMode(column) == QHeaderView.ResizeMode.Stretch


# ------------------------------------------------- TC9-07 -> 232: script Y len

class _FakeModel:
    def __init__(self):
        self.data = {}

    def put(self, key, value):
        self.data[key] = value

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set_point(self, key, x, y):
        self.data[key] = (float(x), float(y))

    def get_point(self, key, default=None):
        return self.data.get(key, default)


class _FakeWidget:
    def __init__(self):
        self.model = _FakeModel()


def _wrap(widget, scene=None):
    return WidgetWrapper(widget, scene, None)


def test_tc9_07_script_y_up_flips_at_transform():
    """moveTo(200, 100) theo script = model luu y = -100 (Y huong xuong)."""
    w = _FakeWidget()
    _wrap(w).moveTo(200, 100)
    assert w.model.get("x") == 200.0
    assert w.model.get("y") == -100.0


def test_tc9_08_get_y_returns_upward_value():
    """Doc lai bang getY() thi so khop so viet trong script (khong dau)."""
    w = _FakeWidget()
    wrap = _wrap(w)
    wrap.moveTo(200, 100)
    assert wrap.getY() == 100.0


def test_tc9_09_coordsys_not_double_flipped():
    """Widget gan he toa do: to_screen dung 1 lan, khong dao dau them."""
    class _CS:
        name = "cs"

        def to_screen(self, x, y):
            return x * 2.0, y * 3.0   # ty do Y vat ly -> man hinh

    class _Scene:
        def items(self):
            return [_CS()]

    w = _FakeWidget()
    w.model.put("coordsys", "cs")
    _wrap(w, _Scene()).moveTo(1, 2)
    assert w.model.get("x") == 2.0
    assert w.model.get("y") == 6.0  # khong bi -6: to_screen da quyet
