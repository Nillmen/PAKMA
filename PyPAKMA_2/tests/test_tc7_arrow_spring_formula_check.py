# -*- coding: utf-8 -*-
"""0.9.3: Arrow/Spring đã bỏ Endpunkt/Fusspunkt (điểm do P1/P2 lo).

Kiểm tra: dialog KHÔNG còn tab Endpunkt; có đủ P1/P2; shape sheet (kế thừa
Fusspunkt) đã tắt điểm đầu (start_point_enabled=False) để tránh trùng.
"""
from gui.widget.arrow_widget import ArrowWidget
from gui.widget.spring_widget import SpringWidget
from gui.dlg.endpunkt_sheet import EndpunktSheet
from gui.dlg.fusspunkt_sheet import FusspunktSheet
from gui.dlg.point_binding_sheet import PointBindingSheet


def _p1p2(dlg):
    return [s for s in dlg.sheets if isinstance(s, PointBindingSheet)]


def test_arrow_no_endpoint_has_p1p2(qtbot):
    w = ArrowWidget("arrow1")
    dlg = w.create_property_dialog()
    qtbot.addWidget(dlg)
    dlg.show()
    qtbot.wait(20)

    assert not any(isinstance(s, EndpunktSheet) for s in dlg.sheets)
    assert {s.point_name for s in _p1p2(dlg)} == {"P1", "P2"}

    # Shape sheet kế thừa Fusspunkt nhưng đã TẮT điểm đầu.
    fs = next(s for s in dlg.sheets if isinstance(s, FusspunktSheet))
    assert fs.start_point_enabled is False
    assert fs.edit_x.isVisible() is False


def test_spring_no_endpoint_has_p1p2(qtbot):
    w = SpringWidget("spring1")
    dlg = w.create_property_dialog()
    qtbot.addWidget(dlg)
    dlg.show()
    qtbot.wait(20)

    assert not any(isinstance(s, EndpunktSheet) for s in dlg.sheets)
    assert {s.point_name for s in _p1p2(dlg)} == {"P1", "P2"}

    fs = next(s for s in dlg.sheets if isinstance(s, FusspunktSheet))
    assert fs.start_point_enabled is False