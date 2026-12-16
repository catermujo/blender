"""Steam-style slide-in achievement toast overlay rendered in the 3D Viewport."""

from __future__ import annotations

import os
import time
from collections import deque

import blf
import bpy
import gpu
from gpu_extras.batch import batch_for_shader

from .achievements import ACHIEVEMENTS_BY_ID, Achievement, TIERS

_ICONS_DIR = os.path.join(os.path.dirname(__file__), "icons")

_SLIDE_IN_SEC = 0.42
_HOLD_SEC = 4.20
_SLIDE_OUT_SEC = 0.42
_TOTAL_SEC = _SLIDE_IN_SEC + _HOLD_SEC + _SLIDE_OUT_SEC

_draw_handle = None
_queue: deque[Achievement] = deque()
_active: Achievement | None = None
_active_start: float = 0.0
_timer_running: bool = False

_texture_cache: dict[str, gpu.types.GPUTexture] = {}
_loaded_images: list[bpy.types.Image] = []


def _ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def _ease_in_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * t


def _get_badge_texture(icon_key: str) -> gpu.types.GPUTexture | None:
    tex = _texture_cache.get(icon_key)
    if tex is not None:
        return tex

    png_path = os.path.join(_ICONS_DIR, f"{icon_key}.png")
    if not os.path.exists(png_path):
        return None

    try:
        img = bpy.data.images.load(png_path, check_existing=True)
        img.colorspace_settings.name = "sRGB"
        tex = gpu.texture.from_image(img)
        _texture_cache[icon_key] = tex
        if img not in _loaded_images:
            _loaded_images.append(img)
        return tex
    except Exception:
        return None


def _draw_rect(x: float, y: float, w: float, h: float, color: tuple[float, float, float, float]) -> None:
    shader = gpu.shader.from_builtin("UNIFORM_COLOR")
    vertices = ((x, y), (x + w, y), (x, y + h), (x + w, y + h))
    indices = ((0, 1, 2), (2, 1, 3))
    batch = batch_for_shader(shader, "TRIS", {"pos": vertices}, indices=indices)
    shader.bind()
    shader.uniform_float("color", color)
    batch.draw(shader)


def _draw_textured_rect(x: float, y: float, w: float, h: float, texture: gpu.types.GPUTexture) -> None:
    shader = gpu.shader.from_builtin("IMAGE_SCENE_LINEAR_TO_REC709_SRGB")
    batch = batch_for_shader(
        shader,
        "TRI_STRIP",
        {
            "pos": ((x, y), (x + w, y), (x, y + h), (x + w, y + h)),
            "texCoord": ((0, 0), (1, 0), (0, 1), (1, 1)),
        },
    )
    shader.bind()
    shader.uniform_sampler("image", texture)
    batch.draw(shader)


def _truncate_text(font_id: int, text: str, max_width: float) -> str:
    if blf.dimensions(font_id, text)[0] <= max_width:
        return text
    ellipsis = "..."
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if blf.dimensions(font_id, text[:mid] + ellipsis)[0] <= max_width:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo].rstrip() + ellipsis


def _tag_view3d_redraw() -> None:
    wm = getattr(bpy.context, "window_manager", None)
    if wm is None:
        return
    for window in wm.windows:
        screen = window.screen
        if screen is None:
            continue
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.tag_redraw()


def _draw_toast() -> None:
    global _active, _active_start

    if _active is None:
        return

    now = time.monotonic()
    elapsed = now - _active_start
    if elapsed >= _TOTAL_SEC:
        return

    region = bpy.context.region
    if region is None:
        return

    ui_scale = bpy.context.preferences.system.ui_scale
    card_w = 360.0 * ui_scale
    card_h = 88.0 * ui_scale
    margin = 18.0 * ui_scale
    pad = 12.0 * ui_scale
    icon_size = 64.0 * ui_scale

    if elapsed < _SLIDE_IN_SEC:
        slide = _ease_out_cubic(elapsed / _SLIDE_IN_SEC)
    elif elapsed < _SLIDE_IN_SEC + _HOLD_SEC:
        slide = 1.0
    else:
        slide = 1.0 - _ease_in_cubic((elapsed - _SLIDE_IN_SEC - _HOLD_SEC) / _SLIDE_OUT_SEC)

    x = region.width - card_w - margin
    y = -card_h + (card_h + margin) * slide

    accent = _active.accent_rgba
    tier_label = TIERS[_active.tier].label.upper()

    gpu.state.blend_set("ALPHA")
    try:
        # Outer shadow & border
        _draw_rect(x - 2.0, y - 2.0, card_w + 4.0, card_h + 4.0, (0.02, 0.04, 0.06, 0.80))
        # Main Steam dark slate card
        _draw_rect(x, y, card_w, card_h, (0.106, 0.157, 0.220, 0.96))
        # Subtle top sheen strip
        _draw_rect(x, y + card_h - 2.0 * ui_scale, card_w, 2.0 * ui_scale, (accent[0], accent[1], accent[2], 0.85))
        # Left tier accent bar
        _draw_rect(x, y, 4.0 * ui_scale, card_h, accent)

        # Badge icon
        icon_x = x + pad + 2.0 * ui_scale
        icon_y = y + (card_h - icon_size) * 0.5
        _draw_rect(
            icon_x - 1.5,
            icon_y - 1.5,
            icon_size + 3.0,
            icon_size + 3.0,
            (accent[0], accent[1], accent[2], 0.55),
        )
        tex = _get_badge_texture(_active.icon_key)
        if tex is not None:
            _draw_textured_rect(icon_x, icon_y, icon_size, icon_size, tex)
        else:
            _draw_rect(icon_x, icon_y, icon_size, icon_size, (0.16, 0.22, 0.30, 1.0))

        # Text layout
        text_x = icon_x + icon_size + 12.0 * ui_scale
        text_max_w = (x + card_w - pad) - text_x
        font_id = 0

        # Header: ACHIEVEMENT UNLOCKED • TIER
        blf.size(font_id, 10.5 * ui_scale)
        blf.color(font_id, accent[0], accent[1], accent[2], 1.0)
        blf.position(font_id, text_x, y + card_h - 24.0 * ui_scale, 0.0)
        blf.draw(font_id, _truncate_text(font_id, f"ACHIEVEMENT UNLOCKED  •  {tier_label}", text_max_w))

        # Title
        blf.size(font_id, 14.5 * ui_scale)
        blf.color(font_id, 0.96, 0.97, 0.99, 1.0)
        blf.position(font_id, text_x, y + card_h - 46.0 * ui_scale, 0.0)
        blf.draw(font_id, _truncate_text(font_id, _active.title, text_max_w))

        # Subtitle / Description
        blf.size(font_id, 11.0 * ui_scale)
        blf.color(font_id, 0.72, 0.79, 0.86, 1.0)
        blf.position(font_id, text_x, y + card_h - 68.0 * ui_scale, 0.0)
        blf.draw(font_id, _truncate_text(font_id, _active.description, text_max_w))
    finally:
        gpu.state.blend_set("NONE")


def _tick_timer() -> float | None:
    global _active, _active_start, _timer_running

    now = time.monotonic()
    if _active is not None and (now - _active_start) >= _TOTAL_SEC:
        _active = None

    if _active is None and _queue:
        _active = _queue.popleft()
        _active_start = now

    _tag_view3d_redraw()

    if _active is None and not _queue:
        _timer_running = False
        return None
    return 1.0 / 60.0


def enqueue_toast(achievement_id: str) -> None:
    global _timer_running

    ach = ACHIEVEMENTS_BY_ID.get(achievement_id)
    if ach is None:
        return
    _queue.append(ach)
    if not _timer_running:
        _timer_running = True
        bpy.app.timers.register(_tick_timer, first_interval=0.01)


def register() -> None:
    global _draw_handle
    if _draw_handle is None:
        _draw_handle = bpy.types.SpaceView3D.draw_handler_add(_draw_toast, (), "WINDOW", "POST_PIXEL")


def unregister() -> None:
    global _draw_handle, _active, _timer_running
    if _draw_handle is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_draw_handle, "WINDOW")
        _draw_handle = None
    _queue.clear()
    _active = None
    _timer_running = False
    _texture_cache.clear()
    _loaded_images.clear()
