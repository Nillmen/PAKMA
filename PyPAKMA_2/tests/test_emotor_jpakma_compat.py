# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy tương thích JPAKMA cho emotor.pap & emotor2.pap:
1. MultiVectorWidget không tự xoay cả item theo thuộc tính `angle` (rad của vector con).
2. VectorWidget nạp file JPAKMA chỉ có `color` kế thừa màu đầu/chân thay vì xanh dương mặc định.
3. SetAssignNode / WidgetGroupWrapper hỗ trợ cả mảng số `{10, 30}` lẫn truy xuất `ladung[i]`.
4. DocumentReader nạp `groups`/`group*` và `setGroupVisible` an toàn luồng (0 gọi `scene.items()`).
5. Tương thích Y-xuống tự động khi `doc.creator` bắt đầu bằng `"JPAKMA"` và widget không gắn `coordsys`.
6. TextAreaWidget tiêu đề 1 dòng hẹp (`186x22`, bold 12px) không rớt dòng 2 / không hiện thanh cuộn.
"""
import math
import threading
from pathlib import Path

import pytest
from PyQt6.QtGui import QColor, QImage, QPainter
from PyQt6.QtWidgets import QApplication

from conftest import put_on_scene
from gui.widget.coordinate_widget import CoordinateWidget
from gui.widget.multi_vector_widget import MultiVectorWidget
from gui.widget.oval_widget import OvalWidget
from gui.widget.rect_widget import RectWidget
from gui.widget.text_area_widget import TextAreaWidget
from gui.widget.vector_widget import VectorWidget
from model.document import Document
from model.document_reader import DocumentReader
from model.widget_model import WidgetModel
from pme.script.ast_evaluator import ASTEvaluator
from pme.script.pascl_parser import PASCLParser
from pme.script.pascl_scanner import PASCLScanner
from pme.script.script_context import ScriptContext
from util.constants import ATTR_COORDSYS, ATTR_FONT_FAMILY, ATTR_FONT_SIZE, ATTR_FONT_STYLE, ATTR_TEXT
from util.coord_convention import is_legacy_jpakma_creator

DEMO_DIR = Path(__file__).resolve().parents[2] / "demo-pap"


def _run_pascl(code: str, scene):
    ctx = ScriptContext(scene)
    try:
        tokens = PASCLScanner(code).tokenize()
        program = PASCLParser(tokens).parse()
        ev = ASTEvaluator(program, ctx)
        ev.run()
        ctx._flush_dirty_widgets()
        QApplication.processEvents()
        return ev, ctx
    finally:
        ctx.stop()


def test_multi_vector_angle_does_not_rotate_item(qtbot):
    mv = MultiVectorWidget("mv1")
    mv.model.put("x1", 119.0)
    mv.model.put("y1", 438.0)
    mv.model.put("x2", 247.0)
    mv.model.put("y2", 471.0)
    mv.model.put("angle", 4.71)
    mv.update_from_model()
    assert mv.rotation() == pytest.approx(0.0)

    mv.model.put("angle", 7.49)
    mv.update_from_model()
    assert mv.rotation() == pytest.approx(0.0)


def test_vector_widget_inherits_line_color_when_bordercolor_absent(qtbot):
    # File JPAKMA cũ: chỉ có `color` (vàng), không có `bordercolor` -> đầu/chân cùng màu vàng
    wm = WidgetModel("VectorWidget10")
    wm.put("__CLASS__", "de.uniwuerzburg.physik.pakma.gui.widget.VectorWidget")
    wm.set_color("color", QColor("#FFCC00"))
    v_legacy = VectorWidget(wm)
    v_legacy.update_from_model()
    assert v_legacy.line_color.name().upper() == "#FFCC00"
    assert v_legacy.head_color.name().upper() == "#FFCC00"
    assert not v_legacy.model.contains("bordercolor")

    # Có `bordercolor` riêng -> giữ nguyên 2 màu độc lập
    wm2 = WidgetModel("VectorWidgetCustom")
    wm2.set_color("color", QColor("#FF0000"))
    wm2.set_color("bordercolor", QColor("#00AA00"))
    v_custom = VectorWidget(wm2)
    v_custom.update_from_model()
    assert v_custom.line_color.name().upper() == "#FF0000"
    assert v_custom.head_color.name().upper() == "#00AA00"

    # Tạo mới từ palette -> vẫn có sẵn cả color và bordercolor
    v_new = VectorWidget("VectorWidgetNew")
    assert v_new.model.contains("color")
    assert v_new.model.contains("bordercolor")


def test_pascl_set_assign_supports_numeric_arrays_and_indexed_widget_group(qtbot):
    o1 = OvalWidget("OvalWidget5", width=18.0, height=18.0)
    o2 = OvalWidget("OvalWidget6", width=18.0, height=18.0)
    scene = put_on_scene(o1, o2)
    doc = Document()
    doc.creator = "JPAKMA 1.38.8"
    scene.document = doc

    code = """
    ladung := { <OvalWidget5>, <OvalWidget6> };
    posX := { 10.0, 30.0, 50.0 };
    posX[0] := posX[0] + 5.0;
    first_x := posX[0];
    second_x := posX[1];
    ladung[0].setColor(51, 152, 51);
    ladung[1].moveCenterTo(520, 290);
    ladung.setVisible(0);
    """
    ev, _ = _run_pascl(code, scene)
    assert ev.globals["first_x"] == pytest.approx(15.0)
    assert ev.globals["second_x"] == pytest.approx(30.0)
    assert o1.color.getRgb()[:3] == (51, 152, 51)
    assert (o2.pos().x(), o2.pos().y()) == pytest.approx((520.0, 290.0))
    assert o1.isVisible() is False
    assert o2.isVisible() is False


def test_document_reader_loads_groups_and_thread_safe_set_group_visible(qtbot):
    emotor2_path = DEMO_DIR / "emotor2.pap"
    if emotor2_path.exists():
        doc = DocumentReader.read_from_file(str(emotor2_path))
        assert "group0" in doc.groups
        assert doc.groups["group0"]["name"] == "Group #0"
        assert len(doc.groups["group0"]["members"]) == 13
        assert "BarWidget1" in doc.groups["group0"]["members"]
        assert "VectorWidget4" in doc.groups["group0"]["members"]
        doc.rename_widget("BarWidget1", "BarRenamed")
        assert "BarRenamed" in doc.groups["group0"]["members"]

    # Kiểm tra setGroupVisible theo cả ID lẫn display name trên luồng nền (0 gọi scene.items())
    doc2 = Document()
    doc2.groups["group0"] = {"name": "Group #0", "members": ["Rect1", "Vec1"], "hidden": True}
    r1 = RectWidget("Rect1")
    v1 = VectorWidget("Vec1")
    r1.setVisible(False)
    v1.setVisible(False)
    scene = put_on_scene(r1, v1)
    scene.document = doc2

    ctx = ScriptContext(scene)
    orig_items = scene.items
    called_items = []
    scene.items = lambda *a, **kw: called_items.append(1) or orig_items(*a, **kw)
    errors = []

    def _worker():
        try:
            tokens = PASCLScanner('setGroupVisible("group0", 1);').tokenize()
            ASTEvaluator(PASCLParser(tokens).parse(), ctx).run()
        except Exception as exc:
            errors.append(exc)

    try:
        t = threading.Thread(target=_worker)
        t.start()
        t.join(timeout=5.0)
        QApplication.processEvents()
        assert not errors, f"Worker error: {errors}"
        assert called_items == []
        assert r1.isVisible() is True and v1.isVisible() is True

        # Ẩn lại bằng tên hiển thị "Group #0"
        tokens = PASCLScanner('setGroupVisible("Group #0", 0);').tokenize()
        ASTEvaluator(PASCLParser(tokens).parse(), ctx).run()
        QApplication.processEvents()
        assert r1.isVisible() is False and v1.isVisible() is False
    finally:
        scene.items = orig_items
        ctx.stop()


def test_legacy_jpakma_y_down_vs_pypakma_y_up_and_coordsys(qtbot):
    assert is_legacy_jpakma_creator("JPAKMA 1.38.8") is True
    assert is_legacy_jpakma_creator("jpakma 0.1") is True
    assert is_legacy_jpakma_creator("PyPAKMA 2") is False
    assert is_legacy_jpakma_creator("") is False

    # 1. File JPAKMA cũ (không coordsys): moveTo / moveStart / moveEndPolar giữ Y-xuống
    r_leg = RectWidget("RectLeg", width=20.0, height=26.0)
    v_leg = VectorWidget("VecLeg")
    ax = CoordinateWidget("Ax1", width=146.0, height=146.0)
    r_cs = RectWidget("RectCS", width=20.0, height=20.0)
    scene = put_on_scene(r_leg, v_leg, ax, r_cs)
    ax.setPos(300.0, 200.0)  # sx=2, sy=-2
    r_cs.model.put(ATTR_COORDSYS, "Ax1")
    doc_leg = Document()
    doc_leg.creator = "JPAKMA 1.38.8"
    scene.document = doc_leg

    ctx = ScriptContext(scene)
    try:
        assert ctx.legacy_y_down is True
        w_r = ctx.get_widget("RectLeg")
        w_v = ctx.get_widget("VecLeg")
        w_cs = ctx.get_widget("RectCS")

        w_r.moveTo(397.0, 388.0)
        assert float(r_leg.model.get("x")) == pytest.approx(397.0)
        assert float(r_leg.model.get("y")) == pytest.approx(388.0)
        assert (w_r.getX(), w_r.getY()) == pytest.approx((397.0, 388.0))

        w_v.moveStart(170.0, 380.0)
        w_v.moveEndPolar(16.0, -0.217)
        p_to = v_leg.model.get_point("to")
        assert p_to[0] == pytest.approx(170.0 + 16.0 * math.cos(-0.217))
        assert p_to[1] == pytest.approx(380.0 + 16.0 * math.sin(-0.217))

        # Widget gắn CoordinateWidget không bị ảnh hưởng bởi legacy_y_down
        w_cs.moveCenterTo(10.0, 5.0)
        assert (r_cs.pos().x(), r_cs.pos().y()) == pytest.approx((320.0, 190.0))
    finally:
        ctx.stop()

    # 2. Dự án PyPAKMA 2 mới: giữ nguyên quy ước Y_UP = True
    doc_new = Document()
    doc_new.creator = "PyPAKMA 2"
    scene.document = doc_new
    ctx2 = ScriptContext(scene)
    try:
        assert ctx2.legacy_y_down is False
        w_r2 = ctx2.get_widget("RectLeg")
        w_r2.moveTo(100.0, 50.0)
        assert float(r_leg.model.get("y")) == pytest.approx(-50.0)
    finally:
        ctx2.stop()


def test_text_area_narrow_single_line_title_does_not_wrap(qtbot):
    ta = TextAreaWidget("TextAreaWidget1", width=186.0, height=22.0)
    ta.model.put(ATTR_TEXT, "Vorzeichen der Ladungsträger")
    ta.model.put(ATTR_FONT_FAMILY, "sans serif")
    ta.model.put(ATTR_FONT_SIZE, 12)
    ta.model.put(ATTR_FONT_STYLE, 1)  # bold
    ta.update_from_model()

    img = QImage(200, 30, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    painter = QPainter(img)
    painter.translate(100.0, 15.0)
    ta.paint(painter, None)
    painter.end()

    # Vừa khít 1 dòng (không rớt dòng 2 và không tràn chiều cao nội dung 18px -> không hiện thanh cuộn)
    assert ta._last_doc_height <= 18.0
