"""
Lệnh thay đổi thuộc tính Widget tổng quát (Ánh xạ từ ChangePropertyCommand trong Java JPAKMA).
Hỗ trợ hoàn tác/làm lại trọn vẹn cả `model.data`, `model.properties`, vị trí `pos`,
và đổi tên `name` (kể cả xóa sạch các khóa mới thêm khi Undo).
"""
from typing import Any, Dict, Optional

from gui.command.command import Command
from util.constants import CMD_CHANGE_PROPERTY
from util.i18n import tr


class ChangePropertyCommand(Command):
    """
    Lệnh ghi nhận và hoàn tác việc thay đổi tập thuộc tính của Widget/Model
    (khi người dùng nhấn OK trong PropertyDialog).
    """

    def __init__(
        self,
        widget,
        old_properties: Dict[str, Any],
        new_properties: Dict[str, Any],
        *,
        old_props_dict: Optional[Dict[str, Any]] = None,
        new_props_dict: Optional[Dict[str, Any]] = None,
        old_pos=None,
        new_pos=None,
        old_name: str = "",
        new_name: str = "",
    ):
        desc = f"{tr('cmd.change_properties', CMD_CHANGE_PROPERTY)}: {getattr(widget, 'name', widget.__class__.__name__)}"
        super().__init__(description=desc)
        self.widget = widget
        self.old_properties = dict(old_properties)
        self.new_properties = dict(new_properties)
        self.old_props_dict = dict(old_props_dict) if old_props_dict is not None else None
        self.new_props_dict = dict(new_props_dict) if new_props_dict is not None else None
        self.old_pos = old_pos
        self.new_pos = new_pos
        self.old_name = old_name
        self.new_name = new_name

    def _apply_state(
        self,
        data_snap: Dict[str, Any],
        props_snap: Optional[Dict[str, Any]],
        pos_snap,
        from_name: str,
        to_name: str,
    ) -> bool:
        model = getattr(self.widget, "model", None)
        if model is not None:
            if props_snap is not None:
                model.data.clear()
                model.data.update(data_snap)
                if hasattr(model, "properties") and isinstance(model.properties, dict):
                    model.properties.clear()
                    model.properties.update(props_snap)
                # Dong bo lai cac truong scalar tren WidgetModel de model.width/x/y... khong bi lech
                for num_key in ("x", "y", "width", "height", "value"):
                    if num_key in data_snap:
                        try:
                            setattr(model, num_key, float(data_snap[num_key]))
                        except (ValueError, TypeError):
                            pass
                if "formula" in data_snap:
                    model.expression = str(data_snap["formula"])
                elif "expression" in data_snap:
                    model.expression = str(data_snap["expression"])
            else:
                for key, val in data_snap.items():
                    model.put(key, val)

        if from_name and to_name and from_name != to_name:
            doc = getattr(model, "doc", None) if model is not None else getattr(self.widget, "doc", None)
            if doc is not None and hasattr(doc, "rename_widget"):
                doc.rename_widget(from_name, to_name)
            if model is not None:
                model.name = to_name
                model.put("__NAME__", to_name)
                model.put("name", to_name)
            if hasattr(self.widget, "name"):
                self.widget.name = to_name
            # Lan truyền đổi tên trên các widget đang sống trên scene (gồm coordsys / _target)
            sc = self.widget.scene() if (hasattr(self.widget, "scene") and callable(self.widget.scene)) else None
            if sc is not None:
                from gui.widget.widget import Widget
                from util.math_util import rewrite_object_reference
                from util import scene_index
                low_from = from_name.strip().lower()
                for it in sc.items():
                    if not isinstance(it, Widget) or getattr(it, "model", None) is None:
                        continue
                    for k, v in list(it.model.data.items()):
                        if not isinstance(v, str):
                            continue
                        if (k.endswith("_target") or k.lower() == "coordsys") and v.strip().lower() == low_from:
                            nv = to_name
                        elif low_from in v.lower():
                            nv = rewrite_object_reference(v, from_name, to_name)
                        else:
                            continue
                        if nv != v:
                            it.model.data[k] = nv
                            if isinstance(getattr(it.model, "properties", None), dict) and k in it.model.properties:
                                it.model.properties[k] = nv
                scene_index.invalidate(sc)

        # Cap nhat hinh hoc/thuoc tinh tu model TRUOC, roi moi phuc hoi pos
        # voi _ignore_position_change=True de itemChange khong ghi de nguoc model.data["x"/"y"].
        if hasattr(self.widget, "update_from_model"):
            self.widget.update_from_model()
        else:
            self.widget.update()

        if pos_snap is not None and hasattr(self.widget, "setPos"):
            prev_ignore = getattr(self.widget, "_ignore_position_change", False)
            self.widget._ignore_position_change = True
            try:
                self.widget.setPos(pos_snap)
            except Exception:
                pass
            finally:
                self.widget._ignore_position_change = prev_ignore

        try:
            from gui.widget.widget import Widget
            if isinstance(self.widget, Widget):
                if hasattr(self.widget, "apply_design_location_preview"):
                    from util.constants import POS_SOURCE_LOCATION
                    if not hasattr(self.widget, "effective_pos_source") or self.widget.effective_pos_source() == POS_SOURCE_LOCATION:
                        self.widget.apply_design_location_preview()
                Widget.cascade_formula_updates(self.widget)
        except Exception:
            pass

        if hasattr(self.widget, "scene") and self.widget.scene():
            self.widget.scene().update()
        return True

    def do_it(self) -> bool:
        return self._apply_state(
            self.new_properties, self.new_props_dict, self.new_pos, self.old_name, self.new_name
        )

    def undo_it(self) -> bool:
        return self._apply_state(
            self.old_properties, self.old_props_dict, self.old_pos, self.new_name, self.old_name
        )
