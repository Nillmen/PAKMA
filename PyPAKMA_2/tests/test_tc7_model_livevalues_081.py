# -*- coding: utf-8 -*-
"""
Kiểm thử tự động cho gói sửa đổi 0.8.1 (TC7-149 -> TC7-156).

Bộ này NỐI TIẾP đánh số TC7 của bản 0.8.0 (kết thúc ở TC7-148).

Nội dung:
  TC7-149  Tab Model KHÔNG còn âm thầm biến khối lạ thành Function:
           nạp file có widget_type lạ -> sinh load_warnings + khối thay thế
           mang tooltip nêu tên gốc.
  TC7-150  Khối quen thuộc (PMConstantWidget/PMFunctionWidget...) -> không
           có cảnh báo nào (không hồi quy đường nạp bình thường).
  TC7-151  Nút "Values..." nằm trên btnbar Tab Model; bấm mở LiveValuesDialog
           nối vào PMEEngine của MainView (cha gần nhất có pme_engine).
  TC7-152  LiveValuesDialog (chieu doc): moi bien mot hang, moi buoc step_dispatched
           ghi them mot cot diem do, dinh dang 6 chu so co nghia.
  TC7-153  Freeze: hết ghi thêm điểm do, trang thai doi; bam Play (state_changed
           RUNNING) la bang duoc xoa de sang lan chay moi.
  TC7-154  Export CSV: ghi dung tieu dong va tung hang bien (monkeypatch hop thoai
           chon tep, khong mo cua so that trong mode headless).
  TC7-155  PMConstantDialog: chuoi bieu thuc khong phai so tinh ("2*gm") khong
            con bi ep ve 0 - giu gia tri cu, luu nguyen bieu thuc.
  TC7-156  Khoa i18n moi (ui.btn_live_values*, ui.unknown_pm_block*,
           livevals.*) co mat va trung khet ca 3 ngan en/vi/de.
"""
import json
import pathlib

from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtWidgets import QFileDialog, QWidget

from gui.dlg.live_values_dialog import LiveValuesDialog
from gui.pm_view import KNOWN_PM_CLASSES, PMView
from gui.widget.pm_constant_widget import PMConstantWidget
from model.widget_model import WidgetModel
from util.constants import SIM_STATE_RUNNING

I18N_DIR = pathlib.Path(__file__).resolve().parents[1] / "resources" / "i18n"


# ---------------------------------------------------------------- helpers

def _fake_doc(*models):
    """Document gia nhat: chi can .model.widgets (dict) + .connections_data."""
    return type("Doc", (), {
        "model": type("M", (), {"widgets": {m.name: m for m in models}})(),
        "connections_data": [],
    })()


def _pm_model(name, widget_type):
    return WidgetModel(name=name, widget_type=widget_type)


class _FakeEngine(QObject):
    """PMEEngine toi thieu: 3 signal + doc attribute ma LiveValuesDialog dung."""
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


# ------------------------------------------------------- TC7-149 / 150

def test_tc7_149_unknown_block_warns(qtbot):
    """Khoi la khong bi im lang doi ten: co load_warnings + tooltip tren khoi thay."""
    view = PMView()
    qtbot.addWidget(view)
    alien = _pm_model("text1", "de.uniwuerzburg.physik.pakma.gui.widget.PMTextWidget")
    view.set_document(_fake_doc(alien))

    assert len(view.load_warnings) == 1
    msg = view.load_warnings[0]
    assert "PMTextWidget" in msg and "text1" in msg
    # Khoi thay the phai la Function va mang tooltip noi ro ten goc.
    from gui.widget.pm_widgets import PMFunctionWidget
    subs = [i for i in view.canvas_scene.items() if isinstance(i, PMFunctionWidget)]
    assert len(subs) == 1
    assert "PMTextWidget" in subs[0].toolTip()


def test_tc7_150_known_blocks_do_not_warn(qtbot):
    """Duong nap binh thuong (toan khoi quen) khong sinh cảnh báo."""
    view = PMView()
    qtbot.addWidget(view)
    models = [_pm_model("c1", "PMConstantWidget"),
              _pm_model("f1", "PMFunctionWidget")]
    for cls_name in KNOWN_PM_CLASSES:
        models.append(_pm_model("k_" + cls_name, cls_name))
    view.set_document(_fake_doc(*models))
    assert view.load_warnings == []


# ------------------------------------------------------------- TC7-151

def test_tc7_151_values_button_opens_dialog(qtbot):
    """Nut Values... nam tren btnbar va mo LiveValuesDialog gan nhat dung engine."""
    view = PMView()
    qtbot.addWidget(view)
    texts = [a.text() for a in view.btnbar.actions() if a.text()]
    assert "Values..." in texts

    # Khong co engine (PMView chua gan vao MainView) -> phai khong crash.
    view._open_live_values()
    assert view._live_values_dlg is None

    engine = _FakeEngine(_fake_doc(_pm_model("c1", "PMConstantWidget")))
    host = QWidget()
    host.pme_engine = engine
    view.setParent(host)
    view._open_live_values()
    assert view._live_values_dlg is not None
    assert view._live_values_dlg.engine is engine
    # Mo lan hai dung lai cua do, khong mo chen.
    first = view._live_values_dlg
    view._open_live_values()
    assert view._live_values_dlg is first


# ------------------------------------------------------------- TC7-152

def test_tc7_152_rows_append_on_top(qtbot):
    """Chieu doc: moi bien mot hang; moi buoc chay ghi them mot COT diem do."""
    engine = _FakeEngine(_fake_doc(_pm_model("c1", "PMConstantWidget"),
                                   _pm_model("s1", "PMCumulateWidget")))
    dlg = _dialog_for(qtbot, engine)
    assert [dlg.var_names[i] for i in range(3)] == ["t", "c1", "s1"]
    assert dlg.table.rowCount() == 3                 # chieu doc: moi bien 1 hang

    engine.step_dispatched.emit(0.0, {"c1": 9.81, "s1": 0.0})
    engine.step_dispatched.emit(0.5, {"c1": 9.81, "s1": 4.905})
    assert dlg.table.columnCount() == 4              # 2 cot co dinh + 2 diem do
    r_s1 = dlg.var_names.index("s1")
    assert dlg.table.item(r_s1, 3).text() == "4.905"  # cot diem do MOI NHAT
    assert dlg.table.item(r_s1, 2).text() == "0"
    # Bien vang trong state -> o trong, khong ghi "0.0" that la.
    engine.step_dispatched.emit(1.0, {"c1": 9.81})
    assert dlg.table.columnCount() == 5
    assert dlg.table.item(r_s1, 4).text() == ""


# ------------------------------------------------------------- TC7-153

def test_tc7_153_freeze_and_restart(qtbot):
    """Freeze dinh bang (khong ghi them cot diem do); Play (RUNNING) xoa bang cho lan moi."""
    engine = _FakeEngine(_fake_doc(_pm_model("c1", "PMConstantWidget")))
    dlg = _dialog_for(qtbot, engine)
    engine.step_dispatched.emit(0.0, {"c1": 1.0})

    dlg.btn_freeze.setChecked(True)
    engine.step_dispatched.emit(1.0, {"c1": 2.0})
    assert dlg.table.columnCount() == 3       # 2 cot co dinh + 1 diem do (bi Freeze chan)
    assert "Frozen" in dlg.lbl_status.text()

    dlg.btn_freeze.setChecked(False)
    engine.state_changed.emit(SIM_STATE_RUNNING)
    assert len(dlg._snapshots) == 0           # Play lai là bảng sạch
    assert dlg.table.columnCount() == 2
    engine.step_dispatched.emit(0.0, {"c1": 5.0})
    assert "Running" in dlg.lbl_status.text()


# ------------------------------------------------------------- TC7-154

def test_tc7_154_export_csv(qtbot, tmp_path, monkeypatch):
    """Xuat CSV ghi tieu dong + dung tung gia tri trong bang."""
    engine = _FakeEngine(_fake_doc(_pm_model("c1", "PMConstantWidget"),
                                   _pm_model("s1", "PMCumulateWidget")))
    dlg = _dialog_for(qtbot, engine)
    engine.step_dispatched.emit(0.0, {"c1": 9.81, "s1": 0.0})
    engine.step_dispatched.emit(0.5, {"c1": 9.81, "s1": 4.905})

    target = tmp_path / "vals.csv"
    monkeypatch.setattr(QFileDialog, "getSaveFileName",
                        staticmethod(lambda *a, **k: (str(target), "")))
    dlg.export_csv()
    lines = target.read_text(encoding="utf-8-sig").strip().splitlines()
    # Chieu doc: tieu de (Ten bien;Hien tai;diem do...) + mot hang cho moi bien.
    assert lines[0] == "Variable;Current;0;0.5"
    assert "t;0.5;0;0.5" in lines
    assert "c1;9.81;9.81;9.81" in lines
    assert "s1;4.905;0;4.905" in lines


# ------------------------------------------------------------- TC7-155

def test_tc7_155_constant_expression_keeps_value(qtbot):
    """Loi cu: chuoi "2*gm" bi ep ve 0. Nay: giu gia tri cu, luu bieu thuc."""
    from gui.dlg.pm_constant_dialog import PMConstantDialog
    widget = PMConstantWidget("c1")
    widget.value = 3.5
    # PMWidget mo hop thoai bang DIALOG_CLASS truc tiep (widget.py:1757-
    # 1761), khong qua create_property_dialog -> dung dung class ay.
    dlg = PMConstantDialog(widget)
    qtbot.addWidget(dlg)
    dlg.show()

    dlg.edit_val.setText("2*gm")
    assert dlg.apply_custom_fields() is True
    assert widget.value == 3.5                # khong bi ep ve 0
    assert widget.formula == "2*gm"           # bieu thuc van duoc luu de doc khi chay


# ------------------------------------------------------------- TC7-156

def test_tc7_156_new_i18n_keys_in_all_catalogs():
    """Khoa moi phai co du o ca 3 ngan va trung khet placeholder."""
    new_keys = {
        "ui.btn_live_values", "ui.btn_live_values_tip",
        "ui.unknown_pm_block", "ui.unknown_pm_block_tip",
    } | {f"livevals.{k}" for k in (
        "title", "btn_freeze", "btn_clear", "btn_export", "btn_close",
        "export_title", "export_empty", "export_failed", "export_done",
        "status_frozen_row", "status_frozen", "status_running",
        "status_finished", "status_empty")}

    def _flatten(node, prefix=""):
        out = {}
        for key, value in node.items():
            path = f"{prefix}{key}"
            if isinstance(value, dict):
                out.update(_flatten(value, path + "."))
            else:
                out[path] = str(value)
        return out

    catalogs = {}
    for lang in ("en", "vi", "de"):
        catalogs[lang] = _flatten(
            json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8")))
        missing = new_keys - catalogs[lang].keys()
        assert not missing, f"{lang}.json thieu khoa: {sorted(missing)}"

    # Placeholder {x} dong bo giua cac ngan ngu voi ban goc tieng Anh.
    import re
    for key in new_keys:
        expect = set(re.findall(r"\{(\w+)\}", catalogs["en"][key]))
        for lang in ("vi", "de"):
            got = set(re.findall(r"\{(\w+)\}", catalogs[lang][key]))
            assert got == expect, f"{key}: placeholder {lang} {got} != en {expect}"
