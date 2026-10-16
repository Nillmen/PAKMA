"""
Package `gui.action` (Ánh xạ 1:1 từ `de.uniwuerzburg.physik.pakma.gui.action`).
Hệ thống Hành động tương tác người dùng đồng bộ cho Toolbar, Menu và Phím tắt:
  - ActionStrategy: Lớp cơ sở trừu tượng kế thừa QAction.
  - ClipboardManager: Bộ quản lý Clipboard nội bộ lưu trữ snapshot đối tượng.
  - UndoAction, RedoAction: Hoàn tác và làm lại đa cấp với tooltip ngữ cảnh động.
  - CutAction, CopyAction, PasteAction, DuplicateAction, DeleteAction, SelectAllAction: Biên tập Canvas.
  - BringToFrontAction, SendToBackAction, BringForwardAction, SendBackwardAction: Quản lý thứ tự hiển thị Z-Order.
  - GridAction, ClearCanvasAction: Thao tác giao diện Canvas (lưới tọa độ, dọn vệt quỹ đạo).
  - ChangeColorAction, RotateWidgetAction, EditWidgetLabelAction, EditTextWidgetAction: Thao tác thuộc tính đối tượng.
"""
from gui.action.action_strategy import ActionStrategy
from gui.action.clipboard_manager import ClipboardManager
from gui.action.undo_action import UndoAction, RedoAction
from gui.action.edit_actions import (
    CutAction, CopyAction, PasteAction, DuplicateAction,
    DeleteAction, SelectAllAction
)
from gui.action.zorder_action import (
    BringToFrontAction, SendToBackAction, BringForwardAction, SendBackwardAction
)
from gui.action.canvas_actions import GridAction, ClearCanvasAction
from gui.action.widget_actions import (
    ChangeColorAction, RotateWidgetAction, EditWidgetLabelAction, EditTextWidgetAction
)
from gui.action.image_actions import ChangeImageAction, RemoveImageAction
from gui.action.shear_widget_action import ShearWidgetAction
from gui.action.graph_create_actions import GraphCreateCurveAction, GraphCreateScaleAction
from gui.action.inspector_action import InspectorAction

__all__ = [
    "ActionStrategy",
    "ClipboardManager",
    "UndoAction",
    "RedoAction",
    "CutAction",
    "CopyAction",
    "PasteAction",
    "DuplicateAction",
    "DeleteAction",
    "SelectAllAction",
    "BringToFrontAction",
    "SendToBackAction",
    "BringForwardAction",
    "SendBackwardAction",
    "GridAction",
    "ClearCanvasAction",
    "ChangeColorAction",
    "RotateWidgetAction",
    "EditWidgetLabelAction",
    "EditTextWidgetAction",
    "ChangeImageAction",
    "RemoveImageAction",
    "ShearWidgetAction",
    "GraphCreateCurveAction",
    "GraphCreateScaleAction",
    "InspectorAction",
]
