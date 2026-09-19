"""
Ánh xạ từ ChangeColorAction, RotateWidgetAction, EditWidgetLabelAction, EditTextWidgetAction
trong package de.uniwuerzburg.physik.pakma.gui.action.
Tập hợp và tái xuất (re-export) các hành động tương tác trực tiếp lên thuộc tính hình thức của Widget:
  - ChangeColorAction: Mở bảng chọn màu QColorDialog và hoàn tác qua ColorWidgetCommand.
  - RotateWidgetAction: Kích hoạt chế độ xoay tự do 360° quanh tâm xoay RotateModifier.
  - EditWidgetLabelAction: Mở biên tập nhãn viền của LabeledWidget qua SetWidgetLabelCommand.
  - EditTextWidgetAction: Kích hoạt bộ soạn thảo trực tiếp (InlineEditor) của EditWidget / TextWidget.
"""
from gui.action.change_color_action import ChangeColorAction
from gui.action.rotate_widget_action import RotateWidgetAction
from gui.action.edit_label_action import EditWidgetLabelAction
from gui.action.edit_text_action import EditTextWidgetAction

__all__ = [
    "ChangeColorAction",
    "RotateWidgetAction",
    "EditWidgetLabelAction",
    "EditTextWidgetAction",
]
