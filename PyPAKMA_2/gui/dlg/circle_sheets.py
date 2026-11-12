"""
Các Tab thuộc tính chuyên biệt cho CircleWidget (PAKMA TKreis).

Kế thừa FusspunktSheet và EndpunktSheet nhưng chuẩn hoá tên tab và nhãn trường
cho đúng hình học của hình tròn:
  - CircleCenterSheet: Tâm hình tròn P1 (Center), bỏ ô chiều rộng của vector/mũi tên.
  - CircleRadiusSheet: Bán kính R / Điểm vành tròn P2 (Radius / Perimeter).
"""
from typing import Optional
from gui.dlg.fusspunkt_sheet import FusspunktSheet
from gui.dlg.endpunkt_sheet import EndpunktSheet
from util.i18n import tr


class CircleCenterSheet(FusspunktSheet):
    """Tab thuộc tính Tâm hình tròn P1 (Center)."""

    def __init__(self, owner=None, title: Optional[str] = None, parent=None):
        tab_title = title or tr('dialog.circle_tab_center', "Center (P1)")
        p_title = tr('dialog.circle_grp_center', "Center coordinates (P1)")
        super().__init__(
            owner=owner,
            title=tab_title,
            parent=parent,
            panel_title=p_title,
            show_breadth=False,
        )


class CircleRadiusSheet(EndpunktSheet):
    """Tab thuộc tính Bán kính R & Điểm trên vành tròn P2 (Radius / Perimeter)."""

    def __init__(self, owner=None, title: Optional[str] = None, parent=None):
        tab_title = title or tr('dialog.circle_tab_radius', "Radius / Perimeter (P2)")
        c_title = tr('dialog.circle_grp_perimeter', "Point on perimeter (P2)")
        p_title = tr('dialog.circle_grp_radius', "Radius & Rotation angle")
        len_lbl = tr('dialog.circle_radius_len', "Radius (R)")
        len_ph = tr('sheets.ph_radius', "Radius or expression (e.g. 50, R(t)...)")
        super().__init__(
            owner=owner,
            title=tab_title,
            parent=parent,
            cartesian_title=c_title,
            polar_title=p_title,
            length_label=len_lbl,
            length_placeholder=len_ph,
        )

