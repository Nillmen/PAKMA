# -*- coding: utf-8 -*-
"""0.9.3 / 0.11.4: Arrow/Spring đã bỏ Endpunkt/Fusspunkt (điểm do P1/P2 + OrtSheet lo)
và các sheet chết (`endpunkt_sheet`, `circle_sheets`) đã bị xoá khỏi codebase.
"""
import importlib
import pytest

from gui.widget.arrow_widget import ArrowWidget
from gui.widget.spring_widget import SpringWidget
from gui.dlg.fusspunkt_sheet import FusspunktSheet


def _p1p2(dlg):
    return dlg.all_point_sheets()


def test_dead_endpoint_and_circle_sheets_removed():
    """endpunkt_sheet và circle_sheets đã bị xoá sạch sau khi hợp nhất vào OrtSheet."""
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("gui.dlg.endpunkt_sheet")
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("gui.dlg.circle_sheets")


def test_arrow_no_endpoint_has_p1p2(qtbot):
    w = ArrowWidget("arrow1")
    dlg = w.create_property_dialog()
    qtbot.addWidget(dlg)
    dlg.show()
    qtbot.wait(20)

    assert not any(type(s).__name__ == "EndpunktSheet" for s in dlg.sheets)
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

    assert not any(type(s).__name__ == "EndpunktSheet" for s in dlg.sheets)
    assert {s.point_name for s in _p1p2(dlg)} == {"P1", "P2"}

    fs = next(s for s in dlg.sheets if isinstance(s, FusspunktSheet))
    assert fs.start_point_enabled is False
