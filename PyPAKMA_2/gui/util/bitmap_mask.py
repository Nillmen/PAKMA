"""
Bitmap Mask rendering, resolution, and caching for Vector/Arrow/Shape widgets.

Supports two mask sources:
  1. Linked ImageWidget / MultiImageWidget on the same scene (`masksource`),
     including live animated frame updates from MultiImageWidget.
  2. Embedded / URL image stored directly on the widget (`embedded` / `image`),
     preserving 100% compatibility with legacy JPAKMA `.pap` files (e.g. esks.pap,
     kanone.pap, mondlandung.pap).

All transformed/tinted pixmaps are cached per widget by Qt cacheKey() so
60 FPS simulation loops incur zero image decoding or pixel allocation overhead.
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass
from typing import Optional, Tuple

from PyQt6 import sip
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QColor, QImage, QPainter, QPainterPath, QPixmap, QTransform

from util.constants import (
    ATTR_IMAGE_DATA,
    ATTR_IMAGE_FLIP_H,
    ATTR_IMAGE_FLIP_V,
    ATTR_IMAGE_URL,
    ATTR_MASK_ANGLE,
    ATTR_MASK_FIT,
    ATTR_MASK_MODE,
    ATTR_MASK_SOURCE,
    ATTR_MASK_THICKNESS,
    ATTR_MASK_TINT,
    ATTR_MASK_UPRIGHT,
    MASK_FIT_PROPORTIONAL,
    MASK_FIT_STRETCH,
    MASK_FIT_TILE,
    MASK_MODE_CLIP,
    MASK_MODE_OVERLAY,
    MASK_MODE_REPLACE,
)

_VALID_MODES = (MASK_MODE_REPLACE, MASK_MODE_CLIP, MASK_MODE_OVERLAY)
_VALID_FITS = (MASK_FIT_STRETCH, MASK_FIT_PROPORTIONAL, MASK_FIT_TILE)
_MAX_TILE_REPEATS = 500


@dataclass(frozen=True)
class MaskSpec:
    source: str = ""
    has_embedded: bool = False
    mode: str = MASK_MODE_REPLACE
    fit: str = MASK_FIT_STRETCH
    thickness: float = 0.0
    angle: int = 0
    upright: bool = False
    flip_h: bool = False
    flip_v: bool = False
    tint: bool = False

    @property
    def is_active(self) -> bool:
        return bool(self.source) or self.has_embedded


def _read_bool(model, key: str, default: bool = False) -> bool:
    if model is None:
        return default
    val = model.get(key, default)
    if isinstance(val, bool):
        return val
    if isinstance(val, (int, float)):
        return bool(val)
    return str(val).strip().lower() in ("1", "true", "yes", "on")


_EMPTY_MASK_SPEC = MaskSpec()


def _model_version_key(model):
    """Khóa phiên bản nhẹ của WidgetModel để cache MaskSpec O(1) không bao giờ stale."""
    data = getattr(model, "data", None)
    props = getattr(model, "properties", None)
    d_ver = getattr(data, "version", None)
    p_ver = getattr(props, "version", None)
    if d_ver is None or p_ver is None:
        return None
    return (id(data), d_ver, id(props), p_ver)


def read_mask_spec(model) -> MaskSpec:
    """Read a normalized MaskSpec from a WidgetModel (cached per _VersionedDict version)."""
    if model is None:
        return _EMPTY_MASK_SPEC

    ver_key = _model_version_key(model)
    if ver_key is not None:
        cached = getattr(model, "_mask_spec_cache", None)
        if cached is not None and cached[0] == ver_key:
            return cached[1]

    source = str(model.get_string(ATTR_MASK_SOURCE, "") or "").strip()
    emb = str(model.get_string(ATTR_IMAGE_DATA, "") or "").strip()
    url = str(model.get_string(ATTR_IMAGE_URL, "") or "").strip()
    has_embedded = bool(emb or url)
    if not source and not has_embedded:
        if ver_key is not None:
            model._mask_spec_cache = (ver_key, _EMPTY_MASK_SPEC)
        return _EMPTY_MASK_SPEC

    raw_mode = str(model.get_string(ATTR_MASK_MODE, MASK_MODE_REPLACE) or MASK_MODE_REPLACE).strip().lower()
    mode = raw_mode if raw_mode in _VALID_MODES else MASK_MODE_REPLACE

    raw_fit = str(model.get_string(ATTR_MASK_FIT, MASK_FIT_STRETCH) or MASK_FIT_STRETCH).strip().lower()
    fit = raw_fit if raw_fit in _VALID_FITS else MASK_FIT_STRETCH

    try:
        thickness = max(0.0, float(model.get_double(ATTR_MASK_THICKNESS, 0.0)))
    except (TypeError, ValueError):
        thickness = 0.0

    try:
        raw_angle = int(round(float(model.get(ATTR_MASK_ANGLE, 0) or 0))) % 360
    except (TypeError, ValueError):
        raw_angle = 0
    angle = min((0, 90, 180, 270), key=lambda a: abs(a - raw_angle))

    spec = MaskSpec(
        source=source,
        has_embedded=has_embedded,
        mode=mode,
        fit=fit,
        thickness=thickness,
        angle=angle,
        upright=_read_bool(model, ATTR_MASK_UPRIGHT, False),
        flip_h=_read_bool(model, ATTR_IMAGE_FLIP_H, False),
        flip_v=_read_bool(model, ATTR_IMAGE_FLIP_V, False),
        tint=_read_bool(model, ATTR_MASK_TINT, False),
    )
    if ver_key is not None:
        model._mask_spec_cache = (ver_key, spec)
    return spec


def find_mask_source_widget(widget, source_name: str):
    """Find the referenced ImageWidget/MultiImageWidget on the same scene."""
    if widget is None or not source_name:
        return None
    scene = widget.scene() if hasattr(widget, "scene") else None
    if scene is None or sip.isdeleted(scene):
        return None
    from util import scene_index
    found = scene_index.find_widget(scene, source_name)
    if found is None or found is widget or sip.isdeleted(found):
        return None
    if not hasattr(found, "current_mask_pixmap"):
        return None
    return found


def load_embedded_pixmap(model) -> Optional[QPixmap]:
    """Decode embedded hex/base64 image or URL from a WidgetModel."""
    if model is None:
        return None
    emb = str(model.get_string(ATTR_IMAGE_DATA, "") or "").strip()
    if emb:
        from gui.widget.image_widget import decode_embedded_image
        pm = decode_embedded_image(emb)
        if pm is not None and not pm.isNull():
            return pm
    img_path = str(model.get_string(ATTR_IMAGE_URL, "") or "").strip()
    if img_path:
        from util.resource_manager import get_image_path
        base = os.path.basename(img_path)
        res_path = get_image_path(base)
        for candidate in (res_path, img_path):
            if candidate and os.path.exists(candidate):
                pm = QPixmap(candidate)
                if not pm.isNull():
                    return pm
    return None


def _cached_embedded_pixmap(widget, model) -> Optional[QPixmap]:
    emb = str(model.get_string(ATTR_IMAGE_DATA, "") or "").strip()
    url = str(model.get_string(ATTR_IMAGE_URL, "") or "").strip()
    if not emb and not url:
        widget._mask_embed_cache = None
        return None
    sig = (len(emb), emb[:32], emb[-16:], url)
    cached = getattr(widget, "_mask_embed_cache", None)
    if cached is not None and cached[0] == sig:
        return cached[1]
    pm = load_embedded_pixmap(model)
    widget._mask_embed_cache = (sig, pm)
    return pm


def resolve_raw_mask_pixmap(widget, spec: Optional[MaskSpec] = None) -> Tuple[Optional[QPixmap], MaskSpec]:
    """Resolve the raw source QPixmap (from linked widget or embedded model)."""
    model = getattr(widget, "model", None) if widget is not None else None
    if spec is None:
        spec = read_mask_spec(model)
    if not spec.is_active:
        return None, spec

    if spec.source:
        src_w = find_mask_source_widget(widget, spec.source)
        if src_w is None:
            return None, spec
        pm = src_w.current_mask_pixmap()
        if pm is None or pm.isNull():
            return None, spec
        return pm, spec

    if spec.has_embedded and model is not None:
        pm = _cached_embedded_pixmap(widget, model)
        if pm is not None and not pm.isNull():
            return pm, spec

    return None, spec


def widget_color_and_opacity(widget) -> Tuple[Optional[QColor], float]:
    """Extract effective display color (for tint) and opacity (0..1) of a widget."""
    col = getattr(widget, "_anim_color", None)
    if col is None or not col.isValid():
        col = getattr(widget, "color", None)
    if col is None or not col.isValid():
        col = getattr(widget, "line_color", None) or getattr(widget, "fill_color", None)
    if col is None or not col.isValid():
        return None, 1.0
    opacity = max(0.0, min(1.0, col.alpha() / 255.0))
    return col, opacity


def _tint_pixmap(pm: QPixmap, color: QColor) -> QPixmap:
    """Colorize a pixmap using its alpha mask while preserving soft edges."""
    img = pm.toImage().convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)
    out = QImage(img.size(), QImage.Format.Format_ARGB32_Premultiplied)
    out.fill(Qt.GlobalColor.transparent)
    p = QPainter(out)
    p.drawImage(0, 0, img)
    p.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
    opaque = QColor(color.red(), color.green(), color.blue(), 255)
    p.fillRect(out.rect(), opaque)
    p.end()
    return QPixmap.fromImage(out)


def prepare_mask_pixmap(widget, raw_pm: QPixmap, spec: MaskSpec,
                        tint_color: Optional[QColor] = None) -> QPixmap:
    """Apply base rotation, flip H/V, and optional tint with per-widget caching."""
    use_tint = spec.tint and tint_color is not None and tint_color.isValid()
    tint_rgb = (tint_color.red(), tint_color.green(), tint_color.blue()) if use_tint else None
    key = (raw_pm.cacheKey(), spec.angle, spec.flip_h, spec.flip_v, tint_rgb)

    cached = getattr(widget, "_mask_prepared_cache", None)
    if cached is not None and cached[0] == key:
        return cached[1]

    pm = raw_pm
    if spec.angle or spec.flip_h or spec.flip_v:
        tf = QTransform()
        if spec.angle:
            tf.rotate(float(spec.angle))
        if spec.flip_h or spec.flip_v:
            tf.scale(-1.0 if spec.flip_h else 1.0, -1.0 if spec.flip_v else 1.0)
        pm = pm.transformed(tf, Qt.TransformationMode.SmoothTransformation)

    if use_tint and tint_color is not None:
        pm = _tint_pixmap(pm, tint_color)

    widget._mask_prepared_cache = (key, pm)
    return pm


def resolve_active_mask(widget) -> Tuple[Optional[QPixmap], MaskSpec]:
    """Return prepared (QPixmap, MaskSpec) ready to draw, or (None, spec)."""
    raw_pm, spec = resolve_raw_mask_pixmap(widget)
    if raw_pm is None or raw_pm.isNull():
        return None, spec
    col, _opacity = widget_color_and_opacity(widget)
    pm = prepare_mask_pixmap(widget, raw_pm, spec, tint_color=col if spec.tint else None)
    if pm is None or pm.isNull() or pm.width() <= 0 or pm.height() <= 0:
        return None, spec
    return pm, spec


def segment_mask_thickness(pm: QPixmap, spec: MaskSpec, length: float,
                           default_thickness: float = 24.0) -> float:
    """Compute drawn strip thickness (px) for a segment mask."""
    if spec.fit == MASK_FIT_PROPORTIONAL:
        pw = max(1.0, float(pm.width()))
        ph = max(1.0, float(pm.height()))
        return max(1.0, length * (ph / pw))
    if spec.thickness > 0.0:
        return float(spec.thickness)
    return max(8.0, float(default_thickness))


def mask_segment_margin(widget, default_thickness: float = 24.0) -> float:
    """Extra half-thickness margin needed for ArrowWidget.boundingRect()."""
    if widget is None or not getattr(widget, "supports_image_mask", False):
        return 0.0
    model = getattr(widget, "model", None)
    if not read_mask_spec(model).is_active:
        return 0.0
    pm, spec = resolve_active_mask(widget)
    if pm is None:
        return 0.0
    p1 = getattr(widget, "p_from", QPointF(0.0, 0.0))
    p2 = getattr(widget, "p_to", QPointF(0.0, 0.0))
    dx = p2.x() - p1.x()
    dy = p2.y() - p1.y()
    if math.isnan(dx) or math.isnan(dy):
        return 0.0
    length = math.hypot(dx, dy)
    if length < 1.0:
        return 0.0
    h = segment_mask_thickness(pm, spec, length, default_thickness)
    return h * 0.5 + 6.0


def paint_segment_mask(painter: QPainter, widget, pm: QPixmap, spec: MaskSpec,
                       p1: QPointF, p2: QPointF,
                       default_thickness: float = 24.0) -> None:
    """Paint a prepared mask pixmap oriented along p1 -> p2."""
    dx = p2.x() - p1.x()
    dy = p2.y() - p1.y()
    if math.isnan(dx) or math.isnan(dy):
        return
    length = math.hypot(dx, dy)
    if length < 1.0:
        return

    h = segment_mask_thickness(pm, spec, length, default_thickness)
    if h < 0.5:
        return

    _col, opacity = widget_color_and_opacity(widget)
    if opacity <= 0.0:
        return

    angle_deg = math.degrees(math.atan2(dy, dx))
    src_rect = QRectF(pm.rect())

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
    if opacity < 1.0:
        painter.setOpacity(painter.opacity() * opacity)

    painter.translate(p1)
    painter.rotate(angle_deg)
    if spec.upright and dx < 0.0:
        painter.scale(1.0, -1.0)

    strip = QRectF(0.0, -h * 0.5, length, h)
    if spec.fit == MASK_FIT_TILE:
        pw = max(1.0, float(pm.width()))
        ph = max(1.0, float(pm.height()))
        tile_w = max(2.0, h * (pw / ph))
        painter.setClipRect(strip)
        x = 0.0
        count = 0
        while x < length and count < _MAX_TILE_REPEATS:
            painter.drawPixmap(QRectF(x, -h * 0.5, tile_w, h), pm, src_rect)
            x += tile_w
            count += 1
    else:
        painter.drawPixmap(strip, pm, src_rect)

    painter.restore()


def paint_shape_mask(painter: QPainter, widget, pm: QPixmap, spec: MaskSpec,
                     target_rect: QRectF,
                     clip_path: Optional[QPainterPath] = None) -> None:
    """Paint a prepared mask pixmap onto a closed shape rect (optionally clipped)."""
    if target_rect.width() <= 0.0 or target_rect.height() <= 0.0:
        return
    _col, opacity = widget_color_and_opacity(widget)
    if opacity <= 0.0:
        return

    src_rect = QRectF(pm.rect())
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
    if opacity < 1.0:
        painter.setOpacity(painter.opacity() * opacity)
    if clip_path is not None and spec.mode == MASK_MODE_CLIP:
        painter.setClipPath(clip_path)
    painter.drawPixmap(target_rect, pm, src_rect)
    painter.restore()


def notify_mask_dependents(source_widget, *, geometry_changed: bool = False) -> None:
    """Repaint any widget in the same scene whose masksource references source_widget."""
    if source_widget is None or sip.isdeleted(source_widget):
        return
    scene = source_widget.scene() if hasattr(source_widget, "scene") else None
    if scene is None or sip.isdeleted(scene):
        return
    src_name = str(getattr(source_widget, "name", "") or "").strip().lower()
    if not src_name:
        return
    try:
        items = scene.items()
    except RuntimeError:
        return
    for it in items:
        if it is source_widget or sip.isdeleted(it):
            continue
        if not getattr(it, "supports_image_mask", False):
            continue
        wm = getattr(it, "model", None)
        if wm is None:
            continue
        ref = str(wm.get_string(ATTR_MASK_SOURCE, "") or "").strip().lower()
        if ref == src_name:
            if geometry_changed and hasattr(it, "prepareGeometryChange"):
                it.prepareGeometryChange()
            it.update()


def count_mask_dependents(scene, source_name: str, exclude_widget=None) -> int:
    """Count widgets on scene currently referencing source_name as masksource."""
    if scene is None or sip.isdeleted(scene) or not source_name:
        return 0
    low = source_name.strip().lower()
    count = 0
    try:
        items = scene.items()
    except RuntimeError:
        return 0
    for it in items:
        if it is exclude_widget or sip.isdeleted(it):
            continue
        if not getattr(it, "supports_image_mask", False):
            continue
        wm = getattr(it, "model", None)
        if wm is None:
            continue
        if str(wm.get_string(ATTR_MASK_SOURCE, "") or "").strip().lower() == low:
            count += 1
    return count
