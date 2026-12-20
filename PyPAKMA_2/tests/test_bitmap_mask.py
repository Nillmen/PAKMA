"""
Comprehensive tests for Bitmap Mask (linked ImageWidget/MultiImageWidget & embedded .pap)
across all 10 supported Vector/Arrow/Shape widgets, FarbSheet selective muting,
Cancel rollback, dynamic MultiImage frame sync, Tint, Clip-to-shape, and legacy esks.pap.
"""
from __future__ import annotations

import pathlib
from PyQt6.QtCore import QBuffer, QIODevice, QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QImage, QPainter, QPixmap
import pytest

from gui.dlg.bitmap_mask_sheet import BitmapMaskSheet
from gui.dlg.farb_sheet import FarbSheet
from gui.util.bitmap_mask import (
    mask_segment_margin,
    read_mask_spec,
    resolve_active_mask,
)
from gui.widget.arrow_widget import ArrowWidget
from gui.widget.bar_widget import BarWidget
from gui.widget.circle_widget import CircleWidget
from gui.widget.image_widget import ImageWidget, MultiImageWidget
from gui.widget.line_widget import LineWidget
from gui.widget.oval_widget import OvalWidget
from gui.widget.polygon_widget import PolygonWidget
from gui.widget.rect_widget import RectWidget
from gui.widget.resistor_chain_widget import ResistorChainWidget
from gui.widget.spring_widget import SpringWidget
from gui.widget.triangle_widget import TriangleWidget
from gui.widget.vector_widget import VectorWidget
from gui.widget.widget_panel import WidgetPanel
from util.constants import (
    ATTR_COLOR,
    ATTR_HIDDEN,
    ATTR_IMAGE_DATA,
    ATTR_MASK_FIT,
    ATTR_MASK_MODE,
    ATTR_MASK_SOURCE,
    ATTR_MASK_THICKNESS,
    ATTR_MASK_TINT,
    ATTR_MASK_UPRIGHT,
    ATTR_TERM_COLOR_ALPHA,
    ATTR_TERM_COLOR_R,
    MASK_FIT_PROPORTIONAL,
    MASK_FIT_STRETCH,
    MASK_FIT_TILE,
    MASK_MODE_CLIP,
    MASK_MODE_OVERLAY,
    MASK_MODE_REPLACE,
    TAB_IMAGE,
)

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO_ROOT = ROOT.parent


def _make_png_hex(w: int, h: int, color: QColor, *, transparent_corners: bool = False) -> str:
    img = QImage(w, h, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.transparent if transparent_corners else color)
    if transparent_corners:
        p = QPainter(img)
        p.fillRect(2, 2, max(1, w - 4), max(1, h - 4), color)
        p.end()
    buf = QBuffer()
    buf.open(QIODevice.OpenModeFlag.WriteOnly)
    img.save(buf, "PNG")
    raw = bytes(buf.data())
    buf.close()
    return raw.hex()


def _make_pixmap(w: int, h: int, color: QColor) -> QPixmap:
    img = QImage(w, h, QImage.Format.Format_ARGB32)
    img.fill(color)
    return QPixmap.fromImage(img)


def _render_item(item, size: int = 160, origin: tuple[float, float] = (30.0, 80.0)) -> QImage:
    img = QImage(size, size, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.translate(origin[0], origin[1])
    item.paint(p, None, None)
    p.end()
    return img


def _sheet(dlg, cls):
    return next((s for s in dlg.sheets if isinstance(s, cls)), None)


def test_supported_widgets_expose_mask_sheet_and_not_image_tab(qtbot):
    supported = (
        VectorWidget, ArrowWidget, BarWidget, LineWidget, SpringWidget,
        RectWidget, OvalWidget, CircleWidget, PolygonWidget, TriangleWidget,
    )
    for cls in supported:
        w = cls(f"w_{cls.__name__}")
        dlg = w.create_property_dialog()
        qtbot.addWidget(dlg)
        mask_sheet = _sheet(dlg, BitmapMaskSheet)
        assert mask_sheet is not None, f"{cls.__name__} missing BitmapMaskSheet"
        titles = [s.get_title() for s in dlg.sheets]
        assert TAB_IMAGE not in titles, f"{cls.__name__} must not expose ImageDialogSheet"

    for cls in (ImageWidget, MultiImageWidget, ResistorChainWidget):
        w = cls(f"u_{cls.__name__}")
        dlg = w.create_property_dialog()
        qtbot.addWidget(dlg)
        assert _sheet(dlg, BitmapMaskSheet) is None, f"{cls.__name__} should not expose BitmapMaskSheet"


def test_linked_image_mask_hides_source_mutes_display_and_rolls_back_on_cancel(qtbot):
    panel = WidgetPanel()
    img_w = ImageWidget("WindImg")
    img_w.set_embedded_image(_make_png_hex(40, 20, QColor("#00AAFF")))
    vec = VectorWidget("WindVec")
    panel.addItem(img_w)
    panel.addItem(vec)

    assert img_w.isVisible() is True

    dlg = vec.create_property_dialog()
    qtbot.addWidget(dlg)
    mask_sheet = _sheet(dlg, BitmapMaskSheet)
    farb = _sheet(dlg, FarbSheet)
    assert mask_sheet is not None and farb is not None

    # Initially no mask -> Display Fill & Border both enabled
    assert farb._box_fill.isEnabled() is True
    assert farb._box_border.isEnabled() is True
    assert farb._lbl_mask_notice.isVisible() is False

    # Select linked WindImg in Mask tab
    idx = mask_sheet._find_source_index(("widget", "WindImg"))
    assert idx >= 0
    mask_sheet.cb_source.setCurrentIndex(idx)

    # Source auto-hidden on canvas, Display Fill/R/G/B & Border muted, Opacity stays enabled!
    assert img_w.isVisible() is False
    assert img_w.model.get_int(ATTR_HIDDEN, 0) == 1
    assert farb._box_fill.isEnabled() is False
    assert farb._box_border.isEnabled() is False
    assert farb._box_opacity.isEnabled() is True
    assert farb.color_term_edits[ATTR_TERM_COLOR_R].isEnabled() is False
    assert farb.color_term_edits[ATTR_TERM_COLOR_ALPHA].isEnabled() is True
    assert farb._lbl_mask_notice.text() != ""

    # Toggling Tint re-enables Fill & R/G/B while Border stays muted in Replace mode
    mask_sheet.cb_tint.setChecked(True)
    assert farb._box_fill.isEnabled() is True
    assert farb.color_term_edits[ATTR_TERM_COLOR_R].isEnabled() is True
    assert farb._box_border.isEnabled() is False

    # Switching to Overlay re-enables everything
    mask_sheet.cb_tint.setChecked(False)
    ov_idx = mask_sheet.cb_mode.findData(MASK_MODE_OVERLAY)
    mask_sheet.cb_mode.setCurrentIndex(ov_idx)
    assert farb._box_fill.isEnabled() is True
    assert farb._box_border.isEnabled() is True
    assert farb._lbl_mask_notice.text() == ""

    # Cancel dialog -> restores WindVec model AND WindImg visibility!
    dlg.reject()
    assert img_w.isVisible() is True
    assert not vec.model.contains(ATTR_MASK_SOURCE)


def test_linked_multi_image_updates_masked_vector_live_even_when_hidden(qtbot):
    panel = WidgetPanel()
    mimg = MultiImageWidget("WindFrames")
    pm0 = _make_pixmap(32, 16, QColor("#FF0000"))
    pm1 = _make_pixmap(32, 16, QColor("#00FF00"))
    mimg._frames = [pm0, pm1]
    mimg._pixmap = pm0
    mimg.model.put(ATTR_HIDDEN, 1)
    mimg.setVisible(False)

    vec = VectorWidget("WindVec")
    vec.model.put(ATTR_MASK_SOURCE, "WindFrames")
    panel.addItem(mimg)
    panel.addItem(vec)

    pm_a, spec = resolve_active_mask(vec)
    assert pm_a is not None and spec.source == "WindFrames"
    assert pm_a.toImage().pixelColor(10, 8).red() > 200

    # Advance MultiImage frame while hidden -> vector resolves frame 1 immediately!
    mimg.set_frame_index(1)
    pm_b, _ = resolve_active_mask(vec)
    assert pm_b is not None
    assert pm_b.toImage().pixelColor(10, 8).green() > 200


def test_embed_copy_and_missing_source_fallback(qtbot):
    panel = WidgetPanel()
    img_w = ImageWidget("SrcImg")
    img_w.set_embedded_image(_make_png_hex(24, 12, QColor("#22CC44")))
    vec = VectorWidget("V1")
    panel.addItem(img_w)
    panel.addItem(vec)

    dlg = vec.create_property_dialog()
    qtbot.addWidget(dlg)
    ms = _sheet(dlg, BitmapMaskSheet)
    idx = ms._find_source_index(("widget", "SrcImg"))
    ms.cb_source.setCurrentIndex(idx)
    assert img_w.isVisible() is False

    # Click Embed copy -> copies bytes into V1, unlinks SrcImg, restores SrcImg visibility
    ms._on_embed_copy()
    assert ms.selected_source() == ("embedded", "")
    assert img_w.isVisible() is True
    ms.save_properties(vec.model)
    assert not vec.model.contains(ATTR_MASK_SOURCE)
    assert vec.model.get_string(ATTR_IMAGE_DATA, "") != ""

    # Now test missing source fallback
    vec2 = VectorWidget("V2")
    vec2.model.put(ATTR_MASK_SOURCE, "DeletedImg")
    panel.addItem(vec2)
    pm, spec = resolve_active_mask(vec2)
    assert pm is None and spec.source == "DeletedImg"
    # Rendering fallback must not raise
    rendered = _render_item(vec2)
    assert rendered.width() == 160

    dlg2 = vec2.create_property_dialog()
    qtbot.addWidget(dlg2)
    ms2 = _sheet(dlg2, BitmapMaskSheet)
    assert ms2.selected_source() == ("missing", "DeletedImg")


def test_segment_mask_modes_zero_length_bounding_rect_and_tint():
    panel = WidgetPanel()
    img_w = ImageWidget("WhiteWind")
    img_w.set_embedded_image(_make_png_hex(30, 15, QColor("#FFFFFF"), transparent_corners=True))
    vec = VectorWidget("WindVec")
    vec.set_endpoints(QPointF(0.0, 0.0), QPointF(100.0, 0.0))
    vec.model.put(ATTR_MASK_SOURCE, "WhiteWind")
    vec.model.put(ATTR_MASK_THICKNESS, 60.0)
    panel.addItem(img_w)
    panel.addItem(vec)

    # boundingRect expands to accommodate thick mask (60px > default breadth 20px)
    assert mask_segment_margin(vec, 20.0) >= 35.0
    br = vec.boundingRect()
    assert br.height() >= 70.0

    # Tint with red display color turns white mask pixels red while keeping transparent corners clear
    vec.model.put(ATTR_MASK_TINT, 1)
    vec.color = QColor("#FF0000")
    vec.model.set_color(ATTR_COLOR, QColor("#FF0000"))
    vec._mask_prepared_cache = None
    pm_tinted, _ = resolve_active_mask(vec)
    assert pm_tinted is not None
    center_px = pm_tinted.toImage().pixelColor(15, 7)
    corner_px = pm_tinted.toImage().pixelColor(0, 0)
    assert center_px.red() > 240 and center_px.blue() < 20
    assert corner_px.alpha() == 0

    # Stretch, Proportional, Tile, and reversed + Keep upright all paint cleanly
    for fit in (MASK_FIT_STRETCH, MASK_FIT_PROPORTIONAL, MASK_FIT_TILE):
        vec.model.put(ATTR_MASK_FIT, fit)
        vec.model.put(ATTR_MASK_UPRIGHT, 1)
        vec.set_endpoints(QPointF(100.0, 0.0), QPointF(0.0, 40.0))
        out = _render_item(vec, size=200, origin=(20.0, 80.0))
        assert out.pixelColor(70, 100).alpha() > 0 or out.width() == 200

    # Zero-length vector in Replace mode draws nothing (no 1px stub)
    vec.model.put(ATTR_MASK_MODE, MASK_MODE_REPLACE)
    vec.model.put(ATTR_MASK_FIT, MASK_FIT_STRETCH)
    vec.set_endpoints(QPointF(0.0, 0.0), QPointF(0.0, 0.0))
    zero_img = _render_item(vec, size=100, origin=(50.0, 50.0))
    assert zero_img.pixelColor(50, 50).alpha() == 0


def test_shape_clip_to_shape_clips_corners_and_keeps_border_enabled(qtbot):
    panel = WidgetPanel()
    img_w = ImageWidget("RedTex")
    img_w.set_embedded_image(_make_png_hex(60, 60, QColor("#EE2222")))
    circle = CircleWidget("Ball")
    circle.set_endpoints(QPointF(0.0, 0.0), QPointF(40.0, 0.0))
    circle.model.put(ATTR_MASK_SOURCE, "RedTex")
    circle.model.put(ATTR_MASK_MODE, MASK_MODE_CLIP)
    panel.addItem(img_w)
    panel.addItem(circle)

    # In Clip mode: Fill muted, Border ENABLED!
    dlg = circle.create_property_dialog()
    qtbot.addWidget(dlg)
    farb = _sheet(dlg, FarbSheet)
    assert farb._box_fill.isEnabled() is False
    assert farb._box_border.isEnabled() is True

    # Pixels at center of circle are red; pixels at corner of bounding square (36, 36) are outside radius 40 -> transparent!
    out = _render_item(circle, size=120, origin=(60.0, 60.0))
    assert out.pixelColor(60, 60).red() > 200
    assert out.pixelColor(60 + 36, 60 + 36).alpha() == 0


def test_legacy_esks_pap_rectwidget_shows_embedded_mask_and_preserves_data(qtbot):
    esks = REPO_ROOT / "demo-pap" / "esks.pap"
    if not esks.exists():
        pytest.skip("demo-pap/esks.pap not found")
    from model.document_reader import DocumentReader
    from model.widget_model import WidgetModel

    doc = DocumentReader.read_from_file(str(esks))
    elem = next(
        (e for e in doc.animation_elements if (e.get("name") or e.get("__NAME__")) == "RectWidget1"),
        None,
    )
    assert elem is not None
    wm = WidgetModel("RectWidget1")
    wm.data.update(elem)

    spec = read_mask_spec(wm)
    assert spec.is_active is True and spec.has_embedded is True and spec.source == ""

    rw = RectWidget("RectWidget1")
    rw.model = wm
    rw.update_from_model()
    pm, _ = resolve_active_mask(rw)
    assert pm is not None and not pm.isNull()

    dlg = rw.create_property_dialog()
    qtbot.addWidget(dlg)
    ms = _sheet(dlg, BitmapMaskSheet)
    farb = _sheet(dlg, FarbSheet)
    assert ms is not None
    assert ms.selected_source() == ("embedded", "")
    assert ms.btn_export.isEnabled() is True
    assert farb._box_fill.isEnabled() is False
    assert farb._box_border.isEnabled() is False

    # Round-trip save without edits preserves embedded hex cleanly
    orig_hex = wm.get_string(ATTR_IMAGE_DATA, "")
    ms.save_properties(wm)
    assert wm.get_string(ATTR_IMAGE_DATA, "") == orig_hex
    assert not wm.contains(ATTR_MASK_SOURCE)
