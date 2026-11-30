# -*- coding: utf-8 -*-
"""Kiểm thử tab Labels (LabelsSheet) cho LabeledWidget (lrect)."""
from conftest import FakeOwner
from gui.dlg.labels_sheet import LabelsSheet
from gui.widget.labeled_widget import LabeledWidget
from model.widget_model import WidgetModel
from util.constants import (
    ATTR_TOP_LABEL, ATTR_BOTTOM_LABEL, ATTR_LEFT_LABEL, ATTR_RIGHT_LABEL,
    TAB_LABELS
)


def test_labels_sheet_load_save(qtbot):
    model = WidgetModel("lrect1")
    model.put(ATTR_TOP_LABEL, "Top text")
    model.put(ATTR_BOTTOM_LABEL, "Bottom text")
    model.put(ATTR_LEFT_LABEL, "Left text")
    model.put(ATTR_RIGHT_LABEL, "Right text")

    owner = FakeOwner(model)
    qtbot.addWidget(owner)
    sheet = LabelsSheet(owner)
    qtbot.addWidget(sheet)

    sheet.load_properties(model)
    assert sheet.edit_top.text() == "Top text"
    assert sheet.edit_bottom.text() == "Bottom text"
    assert sheet.edit_left.text() == "Left text"
    assert sheet.edit_right.text() == "Right text"

    # Sửa nội dung
    sheet.edit_top.setText("New Top")
    sheet.edit_bottom.setText("New Bot")
    sheet.edit_left.setText("")
    sheet.edit_right.setText("New Right")

    saved_model = WidgetModel("lrect1")
    sheet.save_properties(saved_model)

    assert saved_model.get(ATTR_TOP_LABEL) == "New Top"
    assert saved_model.get(ATTR_BOTTOM_LABEL) == "New Bot"
    assert saved_model.get(ATTR_LEFT_LABEL) == ""
    assert saved_model.get(ATTR_RIGHT_LABEL) == "New Right"


def test_labeled_widget_dialog_has_labels_sheet(qapp):
    widget = LabeledWidget("lrect1")
    dlg = widget.create_property_dialog()
    # Kiểm tra tab Labels là tab đầu tiên
    assert isinstance(dlg.sheets[0], LabelsSheet)
    assert dlg.sheets[0].title == TAB_LABELS


def _count_dark_pixels_above_rect(widget) -> int:
    """Đếm pixel chữ sẫm màu nằm ngay phía trên cạnh trên của widget.rect()."""
    from PyQt6.QtGui import QColor, QImage, QPainter
    r = widget.rect()
    pad = 40
    w = int(r.width() + pad * 2)
    h = int(r.height() + pad * 2)
    img = QImage(w, h, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    p = QPainter(img)
    p.translate(-r.left() + pad, -r.top() + pad)
    widget.paint(p, None)
    p.end()
    # Dải phía trên cạnh trên của rect(): y trong [pad - 24, pad - 2]
    return sum(
        1
        for y in range(max(0, pad - 24), max(0, pad - 2))
        for x in range(max(0, pad - 10), min(w, w - pad + 10))
        if img.pixelColor(x, y).lightness() < 180
    )


def test_rect_and_interactive_widgets_paint_border_labels_and_expand_bounds(qapp):
    """Rect + toàn bộ 8 điều khiển tương tác đều vẽ nhãn biên thật và mở rộng boundingRect khi có nhãn."""
    from gui.widget.rect_widget import RectWidget
    from gui.widget.button_widget import ButtonWidget
    from gui.widget.scrollbar_widget import ScrollbarWidget
    from gui.widget.choice_widget import ChoiceWidget
    from gui.widget.option_widget import OptionWidget
    from gui.widget.edit_widget import EditWidget
    from gui.widget.touchpad_widget import TouchpadWidget
    from gui.widget.mouse_measure_widget import MouseMeasureWidget
    from gui.widget.text_view_widget import TextViewWidget

    for cls in (
        RectWidget, ButtonWidget, ScrollbarWidget, ChoiceWidget,
        OptionWidget, EditWidget, TouchpadWidget, MouseMeasureWidget, TextViewWidget,
    ):
        w = cls(f"{cls.__name__}1")
        assert getattr(w, "has_labels", False) is True, f"{cls.__name__} thiếu has_labels"
        br_empty = w.boundingRect()
        px_empty = _count_dark_pixels_above_rect(w)

        w.model.put(ATTR_TOP_LABEL, "LabelTren")
        w.model.put(ATTR_LEFT_LABEL, "TraiDaiHonNhieu")
        br_labeled = w.boundingRect()
        px_labeled = _count_dark_pixels_above_rect(w)

        assert br_labeled.left() <= br_empty.left(), f"{cls.__name__} không mở boundingRect trái"
        assert px_labeled > px_empty, f"{cls.__name__} không vẽ nhãn biên lên canvas"


def test_farb_sheet_border_labels_round_trip_and_scoping(qtbot):
    """Tab Display (FarbSheet) hiển thị nhóm Labels 2x2 cho Rect/Edit, không lặp ở LabeledWidget, ẩn ở Oval."""
    from gui.dlg.farb_sheet import FarbSheet
    from gui.widget.rect_widget import RectWidget
    from gui.widget.edit_widget import EditWidget
    from gui.widget.oval_widget import OvalWidget

    # Rect & Edit: có nhóm Labels trong Display
    for cls, name in ((RectWidget, "r1"), (EditWidget, "e1")):
        w = cls(name)
        w.model.put(ATTR_TOP_LABEL, "m = 2 kg")
        w.model.put(ATTR_LEFT_LABEL, "v0:")
        dlg = w.create_property_dialog()
        qtbot.addWidget(dlg)
        farb = [s for s in dlg.sheets if isinstance(s, FarbSheet)][0]
        assert set(farb.border_label_edits.keys()) == {
            ATTR_TOP_LABEL, ATTR_BOTTOM_LABEL, ATTR_LEFT_LABEL, ATTR_RIGHT_LABEL,
        }
        assert farb.border_label_edits[ATTR_TOP_LABEL].text() == "m = 2 kg"
        assert farb.border_label_edits[ATTR_LEFT_LABEL].text() == "v0:"

        farb.border_label_edits[ATTR_TOP_LABEL].setText("m = 5 kg")
        farb.border_label_edits[ATTR_LEFT_LABEL].setText("")
        farb.border_label_edits[ATTR_RIGHT_LABEL].setText("m/s")
        farb.save_properties(w.model)
        assert w.model.get(ATTR_TOP_LABEL) == "m = 5 kg"
        assert not w.model.contains(ATTR_LEFT_LABEL)
        assert w.model.get(ATTR_RIGHT_LABEL) == "m/s"

    # Oval: không có has_labels -> không hiện nhóm Labels
    oval_dlg = OvalWidget("o1").create_property_dialog()
    qtbot.addWidget(oval_dlg)
    oval_farb = [s for s in oval_dlg.sheets if isinstance(s, FarbSheet)][0]
    assert oval_farb.border_label_edits == {}

    # LabeledWidget cũ: đã có tab LabelsSheet riêng -> FarbSheet không lặp lại
    lw_dlg = LabeledWidget("l1").create_property_dialog()
    qtbot.addWidget(lw_dlg)
    lw_farb = [s for s in lw_dlg.sheets if isinstance(s, FarbSheet)][0]
    assert lw_farb.border_label_edits == {}


def test_label_rect_hidden_from_palette_but_kept_in_loader(qapp):
    """Ẩn nút trùng lặp Rectangle with labels khỏi palette, nhưng giữ đăng ký loader file .pap cũ."""
    from gui.graph_view import JAVA_CLASS_TO_WIDGET
    from gui.widget.widget_panel import ANIMATION_WIDGET_GROUPS, ANIMATION_WIDGET_MAP
    from util.constants import Icons

    in_palette = [
        icon for _k, _d, _c, icons in ANIMATION_WIDGET_GROUPS
        for icon in icons if icon == Icons.SHAPE_LABEL_RECT
    ]
    assert in_palette == []
    assert ANIMATION_WIDGET_MAP[Icons.SHAPE_LABEL_RECT] is LabeledWidget
    assert JAVA_CLASS_TO_WIDGET["LabeledWidget"] is LabeledWidget


