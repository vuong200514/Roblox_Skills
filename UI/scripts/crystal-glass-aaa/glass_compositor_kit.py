"""
AAA Crystal-Glass & Futuristic Sports UI — Reusable Python Compositor & 4x SSAA Sprite Kit.

Dependencies: pillow, numpy, scipy (`pip install pillow numpy scipy`).

Provides battle-tested, Roblox-optimized (<=1024px lossless) production generators:
  1. Single-source asymmetric chassis, showcase, slanted tab, and geodesic card polygons.
  2. Distance-mapped optical frosted-glass translucent panel backgrounds (`1024x590`, 2x SSAA)
     supporting both Light Crystal and Dark Tactical presets.
  3. Radial optical translucent full-screen modal ambient backdrop (`1024x576`).
  4. 4x SSAA Retina asymmetric corner overlays (`512x295` / `512x275` -> zero 1024px blur).
  5. Pixel-locked 1:1 Hero/Player Showcase backdrop + armored chamfer frame (`560x840`, 3x SSAA).
  6. Directional-readability Featured Hero Banner (`960x240`, 3x SSAA).
  7. 4x SSAA Header Cluster (Currency Pill, Close Hex, Header Wing), Sports Tabs, and
     Geodesic Item Card Kit (Contact Shadow, Translucent Faceted Dome, Metallic Flank Wings).
  8. Pre-upload Transparency & Edge QA Contact Sheet (checkerboard + deep arena backdrop).

Usage as library:
    import glass_compositor_kit as gck
    gck.build_translucent_panel_background("raw_inv.jpg", "out/bg_inventory.png", preset="inventory")
    gck.build_retina_asymmetric_corners("out")

Usage as CLI:
    python glass_compositor_kit.py components --out ./out_sprites
    python glass_compositor_kit.py panel --raw ./raw_inv.jpg --out ./out/bg_inv.png --preset inventory
    python glass_compositor_kit.py ambient --raw ./raw_amb.jpg --out ./out/bg_ambient.png
    python glass_compositor_kit.py showcase --raw ./raw_stage.jpg --out ./out
    python glass_compositor_kit.py banner --raw ./raw_ban.jpg --out ./out/hero_banner.png
    python glass_compositor_kit.py qa --dir ./out --out ./out/_qa_sheet.jpg
"""

from __future__ import annotations

import argparse
import glob
import math
import os
from typing import Dict, Iterable, List, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from scipy.ndimage import distance_transform_edt, gaussian_filter

RGBA = Tuple[int, int, int, int]
RGB = Tuple[int, int, int]
Pt = Tuple[float, float]


# =============================================================================
# 1. CORE VECTOR, GRADIENT, BEVEL, SHADOW & OPTICAL COMPOSITING PRIMITIVES
# =============================================================================

def new_rgba(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def downscale(img: Image.Image, tw: int, th: int) -> Image.Image:
    return img.resize((tw, th), Image.Resampling.LANCZOS)


def cubic_bezier(p0: Pt, p1: Pt, p2: Pt, p3: Pt, steps: int = 28) -> List[Pt]:
    pts: List[Pt] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (mt**3) * p0[0] + 3 * (mt**2) * t * p1[0] + 3 * mt * (t**2) * p2[0] + (t**3) * p3[0]
        y = (mt**3) * p0[1] + 3 * (mt**2) * t * p1[1] + 3 * mt * (t**2) * p2[1] + (t**3) * p3[1]
        pts.append((x, y))
    return pts


def poly_mask(w: int, h: int, pts: Sequence[Pt]) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon(list(pts), fill=255)
    return m


def regular_hex_pts(cx: float, cy: float, r: float, pointy_top: bool = False) -> List[Pt]:
    offset = -90.0 if pointy_top else 0.0
    return [
        (cx + r * math.cos(math.radians(60 * k + offset)), cy + r * math.sin(math.radians(60 * k + offset)))
        for k in range(6)
    ]


def linear_grad(w: int, h: int, c0: RGBA, c1: RGBA, angle_deg: float = 90.0) -> Image.Image:
    ang = math.radians(angle_deg)
    dx, dy = math.cos(ang), math.sin(ang)
    xs = np.linspace(-0.5, 0.5, w, dtype=np.float32)
    ys = np.linspace(-0.5, 0.5, h, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)
    t = xx * dx + yy * dy
    t = (t - t.min()) / max(float(t.max() - t.min()), 1e-6)
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    for c in range(4):
        arr[:, :, c] = np.clip(c0[c] + (c1[c] - c0[c]) * t, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def radial_grad(w: int, h: int, cx: float, cy: float, rx: float, ry: float, stops: Sequence[Tuple[float, RGBA]]) -> Image.Image:
    xs = (np.arange(w, dtype=np.float32) - cx) / max(rx, 1e-5)
    ys = (np.arange(h, dtype=np.float32) - cy) / max(ry, 1e-5)
    xx, yy = np.meshgrid(xs, ys)
    r = np.clip(np.sqrt(xx * xx + yy * yy), 0.0, 1.0)
    arr = np.zeros((h, w, 4), dtype=np.float32)
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        seg = (r >= t0) & (r <= t1) if i < len(stops) - 2 else (r >= t0)
        frac = np.clip((r - t0) / max(t1 - t0, 1e-6), 0.0, 1.0)
        for ch in range(4):
            arr[:, :, ch] = np.where(seg, c0[ch] + (c1[ch] - c0[ch]) * frac, arr[:, :, ch])
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def apply_mask(img: Image.Image, mask_l: Image.Image) -> Image.Image:
    a = np.array(img, dtype=np.uint16)
    m = np.array(mask_l, dtype=np.uint16)
    a[:, :, 3] = (a[:, :, 3] * m) // 255
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def composite_all(*layers: Image.Image) -> Image.Image:
    out = layers[0].copy()
    for lyr in layers[1:]:
        out = Image.alpha_composite(out, lyr)
    return out


def poly_fill_grad(w: int, h: int, pts: Sequence[Pt], c0: RGBA, c1: RGBA, angle_deg: float = 90.0) -> Image.Image:
    return apply_mask(linear_grad(w, h, c0, c1, angle_deg), poly_mask(w, h, pts))


def drop_shadow(mask_l: Image.Image, ox: int = 0, oy: int = 8, color: RGBA = (8, 30, 84, 92), sigma: float = 10.0) -> Image.Image:
    w, h = mask_l.size
    m = np.array(mask_l, dtype=np.float32) / 255.0
    shifted = np.zeros_like(m)
    sx0, sx1 = max(0, -ox), min(w, w - ox)
    sy0, sy1 = max(0, -oy), min(h, h - oy)
    dx0, dx1 = max(0, ox), min(w, w + ox)
    dy0, dy1 = max(0, oy), min(h, h + oy)
    if sx1 > sx0 and sy1 > sy0:
        shifted[dy0:dy1, dx0:dx1] = m[sy0:sy1, sx0:sx1]
    blurred = gaussian_filter(shifted, sigma=sigma)
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :, 0], arr[:, :, 1], arr[:, :, 2] = color[0], color[1], color[2]
    arr[:, :, 3] = np.clip(blurred * color[3], 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def inner_bevel(
    mask_l: Image.Image,
    top_col: RGBA = (255, 255, 255, 240),
    bot_col: RGBA = (118, 178, 244, 155),
    depth: int = 5,
) -> Image.Image:
    m = np.array(mask_l, dtype=np.float32) / 255.0
    w, h = mask_l.size
    out = np.zeros((h, w, 4), dtype=np.float32)

    m_dn = np.roll(m, depth, axis=0)
    m_dn[:depth, :] = 0
    m_rt = np.roll(m, depth, axis=1)
    m_rt[:, :depth] = 0
    hi = gaussian_filter(np.clip(m - np.minimum(m_dn, m_rt), 0.0, 1.0) * m, sigma=max(0.8, depth * 0.35))

    m_up = np.roll(m, -depth, axis=0)
    m_up[-depth:, :] = 0
    m_lt = np.roll(m, -depth, axis=1)
    m_lt[:, -depth:] = 0
    lo = gaussian_filter(np.clip(m - np.minimum(m_up, m_lt), 0.0, 1.0) * m, sigma=max(0.8, depth * 0.4))

    for c in range(3):
        out[:, :, c] = top_col[c] * hi + bot_col[c] * lo * (1.0 - hi * 0.65)
    out[:, :, 3] = np.clip(top_col[3] * hi + bot_col[3] * lo, 0, 255)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def polyline_glow(
    w: int,
    h: int,
    pts: Sequence[Pt],
    closed: bool = True,
    core_col: RGBA = (255, 255, 255, 255),
    core_w: int = 3,
    glow_col: RGBA = (48, 214, 255, 195),
    glow_w: int = 7,
    sigma: float = 4.0,
) -> Image.Image:
    seq = list(pts) + ([pts[0]] if closed else [])
    g = new_rgba(w, h)
    ImageDraw.Draw(g).line(seq, fill=glow_col, width=glow_w, joint="curve")
    g = g.filter(ImageFilter.GaussianBlur(radius=sigma))
    c = new_rgba(w, h)
    ImageDraw.Draw(c).line(seq, fill=core_col, width=core_w, joint="curve")
    return Image.alpha_composite(g, c)


def cover_crop(img: Image.Image, tw: int, th: int, align_y: float = 0.5) -> Image.Image:
    sw, sh = img.size
    scale = max(tw / sw, th / sh)
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = (nw - tw) // 2
    y0 = int(round((nh - th) * align_y))
    return resized.crop((x0, y0, x0 + tw, y0 + th)).convert("RGBA")


# =============================================================================
# 2. SINGLE-SOURCE CANONICAL SILHOUETTE POLYGONS
# =============================================================================

def asymmetric_chassis_polygon(w: int, h: int) -> List[Pt]:
    """
    Controlled asymmetric esports crystal chassis (normalized to 1180x680):
      - Sweeping Bezier Top-Left prow cradling Header Wing
      - Recessed Top-Center valley for floating Scoreboard/Broadcast Bar
      - Stepped Top-Right shoulder cradling Currency Pill + Close Hex
      - Staggered asymmetric Left (lower) vs Right (higher) speed notches
      - Recessed Bottom-Center arch framing floating Bottom Wing Dock
      - Sweeping Bottom-Right speed chamfer vs rounded Bottom-Left arc
    """
    sx, sy = w / 1180.0, h / 680.0
    p = lambda x, y: (x * sx, y * sy)
    tl_curve = cubic_bezier(p(16, 76), p(16, 36), p(30, 18), p(68, 16), steps=14)
    bl_curve = cubic_bezier(p(16, 614), p(18, 646), p(34, 660), p(68, 662), steps=12)

    pts: List[Pt] = []
    pts.extend(tl_curve)
    pts.extend([
        p(452, 16), p(484, 44), p(860, 44), p(890, 20), p(1134, 20), p(1164, 48),
        p(1164, 178), p(1154, 194), p(1154, 344), p(1164, 360),
        p(1164, 616), p(1122, 662), p(838, 662), p(808, 640), p(372, 640), p(342, 662),
    ])
    pts.extend(list(reversed(bl_curve)))
    pts.extend([p(16, 466), p(26, 450), p(26, 286), p(16, 270)])
    return pts


def player_showcase_polygon(w: int, h: int) -> List[Pt]:
    """Pixel-locked 560x840 asymmetric chamfered showcase stage silhouette."""
    sx, sy = w / 560.0, h / 840.0
    p = lambda x, y: (x * sx, y * sy)
    return [
        p(54, 16), p(508, 16), p(542, 48),
        p(542, 464), p(533, 478), p(533, 578), p(542, 592),
        p(542, 768), p(484, 824), p(76, 824), p(18, 774), p(18, 52),
    ]


def slanted_tab_polygon(w: float, h: float, pad_x: float, pad_y: float, slant: float = 34, ch: float = 14) -> List[Pt]:
    """Double-chamfered forward-leaning sports tab silhouette."""
    x0, y0 = pad_x, pad_y
    x1, y1 = w - pad_x, h - pad_y
    return [
        (x0 + slant + ch, y0), (x1 - ch * 1.1, y0), (x1 - 2, y0 + ch * 0.9),
        (x1 - slant + 2, y1 - ch * 0.8), (x1 - slant - ch, y1), (x0 + ch * 1.1, y1),
        (x0 + 2, y1 - ch * 0.9), (x0 + slant - 2, y0 + ch * 0.8),
    ]


def geodesic_card_silhouette(w: float, h: float) -> List[Pt]:
    """10-vertex faceted geodesic crystal dome item card silhouette."""
    pts_norm = [
        (0.32, 0.040), (0.68, 0.040), (0.87, 0.175), (0.955, 0.435), (0.885, 0.675),
        (0.755, 0.895), (0.245, 0.895), (0.115, 0.675), (0.045, 0.435), (0.13, 0.175),
    ]
    return [(x * w, y * h) for x, y in pts_norm]


# =============================================================================
# 3. BESPOKE OPTICAL TRANSLUCENT PANEL & AMBIENT BACKGROUNDS
# =============================================================================

PANEL_THEME_PRESETS: Dict[str, dict] = {
    "inventory": dict(brightness=1.04, color=1.12, frost_col=(242, 249, 255), frost_core_mix=0.34, alpha_edge=186.0, alpha_core=236.0, rim_glow=(58, 210, 255, 195), rim_tint=(225, 244, 255), align_y=0.50),
    "shop":      dict(brightness=1.03, color=1.15, frost_col=(246, 250, 255), frost_core_mix=0.32, alpha_edge=186.0, alpha_core=236.0, rim_glow=(86, 206, 255, 190), rim_tint=(235, 246, 255), align_y=0.50),
    "settings":  dict(brightness=1.04, color=1.08, frost_col=(242, 248, 255), frost_core_mix=0.38, alpha_edge=190.0, alpha_core=238.0, rim_glow=(46, 204, 255, 195), rim_tint=(225, 244, 255), align_y=0.50),
    "lobby":     dict(brightness=1.02, color=1.14, frost_col=(242, 249, 255), frost_core_mix=0.30, alpha_edge=182.0, alpha_core=234.0, rim_glow=(48, 218, 255, 200), rim_tint=(225, 244, 255), align_y=0.45),
    "stats":     dict(brightness=1.03, color=1.10, frost_col=(240, 248, 255), frost_core_mix=0.28, alpha_edge=176.0, alpha_core=230.0, rim_glow=(40, 210, 255, 205), rim_tint=(220, 242, 255), align_y=0.50),
    "dark_tactical": dict(brightness=0.95, color=1.12, frost_col=(12, 24, 52), frost_core_mix=0.42, alpha_edge=188.0, alpha_core=240.0, rim_glow=(42, 218, 255, 210), rim_tint=(92, 196, 255), align_y=0.50),
}


def build_translucent_panel_background(raw_path: str, out_path: str, preset: str = "inventory") -> str:
    """
    Composites bespoke real artwork into the asymmetric crystal chassis at exact 1024x590
    (0 Roblox downscale loss!) with EDT-mapped optical translucency, frosted content oval,
    dual elevation drop shadows, glass sheen, inner bevel, and glowing perimeter rim.
    """
    cfg = PANEL_THEME_PRESETS.get(preset, PANEL_THEME_PRESETS["inventory"])
    S = 2
    mw, mh = 1024, 590
    w, h = mw * S, mh * S
    pts = asymmetric_chassis_polygon(w, h)
    mask = poly_mask(w, h, pts)
    mask_f = np.array(mask, dtype=np.float32) / 255.0

    dist = distance_transform_edt(mask_f > 0.5)
    edge_band = np.clip(dist / (76.0 * S), 0.0, 1.0)

    raw = Image.open(raw_path).convert("RGBA")
    art = cover_crop(raw, w, h, align_y=cfg["align_y"])
    art = ImageEnhance.Brightness(art).enhance(cfg["brightness"])
    art = ImageEnhance.Color(art).enhance(cfg["color"])

    arr = np.array(art, dtype=np.float32)
    xs = np.linspace(-1.0, 1.0, w, dtype=np.float32)
    ys = np.linspace(-1.0, 1.0, h, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)
    center_clarity = np.exp(-((xx * 0.92) ** 2 + ((yy - 0.06) * 1.05) ** 2) * 1.35)
    mix = np.clip(cfg["frost_core_mix"] * center_clarity + 0.08 * edge_band, 0.0, 0.56)
    frost_col = cfg["frost_col"]
    for c in range(3):
        arr[:, :, c] = arr[:, :, c] * (1.0 - mix) + frost_col[c] * mix

    diag_ripple = 0.5 + 0.5 * np.sin((xx * 2.4 + yy * 1.8) * math.pi)
    alpha_map = cfg["alpha_edge"] + (cfg["alpha_core"] - cfg["alpha_edge"]) * (0.45 * edge_band + 0.55 * center_clarity)
    alpha_map = alpha_map - (1.0 - edge_band) * 10.0 * diag_ripple
    arr[:, :, 3] = np.clip(alpha_map * mask_f, 0, 255)
    glass_art = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

    sh_far = drop_shadow(mask, 0, int(10 * S), (6, 26, 78, 92), sigma=13.0 * S)
    sh_near = drop_shadow(mask, 0, int(4 * S), (10, 44, 118, 64), sigma=4.5 * S)

    sheen = apply_mask(
        composite_all(
            poly_fill_grad(w, h, [(w * 0.14, 0), (w * 0.25, 0), (w * 0.04, h), (0, h)], (255, 255, 255, 58), (255, 255, 255, 6), 115.0),
            poly_fill_grad(w, h, [(w * 0.68, 0), (w * 0.74, 0), (w * 0.52, h), (w * 0.46, h)], (255, 255, 255, 42), (220, 244, 255, 4), 115.0),
        ),
        mask,
    )
    bev = inner_bevel(mask, (255, 255, 255, 245), (122, 182, 246, 150), depth=4 * S)
    rim = polyline_glow(w, h, pts, True, (255, 255, 255, 250), max(2, int(2.2 * S)), cfg["rim_glow"], int(6 * S), 3.0 * S)

    sx, sy = w / 1180.0, h / 680.0
    accents = new_rgba(w, h)
    da = ImageDraw.Draw(accents)
    da.line([(26 * sx, 294 * sy), (26 * sx, 442 * sy)], fill=(34, 218, 255, 225), width=max(2, int(2.5 * S)))
    da.line([(1154 * sx, 202 * sy), (1154 * sx, 336 * sy)], fill=(34, 218, 255, 225), width=max(2, int(2.5 * S)))
    da.line([(488 * sx, 44 * sy), (856 * sx, 44 * sy)], fill=(255, 255, 255, 245), width=max(2, int(2.0 * S)))
    da.line([(376 * sx, 640 * sy), (804 * sx, 640 * sy)], fill=(120, 232, 255, 220), width=max(2, int(2.0 * S)))

    rim_thickness = np.clip((1.0 - np.clip(dist / (16.0 * S), 0.0, 1.0)) * mask_f, 0.0, 1.0)
    rt_arr = np.zeros((h, w, 4), dtype=np.uint8)
    rt_arr[:, :, 0], rt_arr[:, :, 1], rt_arr[:, :, 2] = cfg["rim_tint"]
    rt_arr[:, :, 3] = np.clip((rim_thickness ** 1.6) * 115, 0, 255).astype(np.uint8)
    rim_glass = Image.fromarray(rt_arr, "RGBA")

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    downscale(composite_all(sh_far, sh_near, glass_art, sheen, rim_glass, bev, accents, rim), mw, mh).save(out_path)
    return out_path


def build_modal_ambient_backdrop(raw_path: str, out_path: str, center_alpha: float = 142.0, edge_alpha: float = 220.0) -> str:
    """Full-screen 1024x576 optical translucent bokeh backdrop (lighter center -> richer perimeter)."""
    aw, ah = 1024, 576
    raw = Image.open(raw_path).convert("RGBA")
    art = ImageEnhance.Color(cover_crop(raw, aw, ah, align_y=0.52)).enhance(1.12)
    aarr = np.array(art, dtype=np.float32)

    xs = np.linspace(-1.0, 1.0, aw, dtype=np.float32)
    ys = np.linspace(-1.0, 1.0, ah, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)
    rad = np.sqrt((xx * 0.92) ** 2 + (yy * 1.02) ** 2)
    t = np.clip((rad - 0.25) / 0.95, 0.0, 1.0) ** 1.15
    aarr[:, :, 3] = np.clip(center_alpha + (edge_alpha - center_alpha) * t, 120, 232)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    Image.fromarray(aarr.astype(np.uint8), "RGBA").save(out_path)
    return out_path


# =============================================================================
# 4. 4x SSAA RETINA ASYMMETRIC CORNERS (DEFEATS ROBLOX 1024PX BLUR)
# =============================================================================

def build_retina_asymmetric_corners(out_dir: str) -> List[str]:
    """
    Exports 4 High-DPI 4x SSAA asymmetric corner overlays locked to `asymmetric_chassis_polygon`:
      - ui_corner_tl.png (512x295 -> Scale(0.30, 0.30) at (0, 0))
      - ui_corner_tr.png (512x295 -> Scale(0.30, 0.30) at (0.70, 0))
      - ui_corner_bl.png (512x275 -> Scale(0.322, 0.30) at (0, 0.70))
      - ui_corner_br.png (512x275 -> Scale(0.322, 0.30) at (0.678, 0.70))
    """
    os.makedirs(out_dir, exist_ok=True)
    S = 4
    saved: List[str] = []

    # A. Top-Left sweeping curved aero wave
    ow, oh = 512, 295
    w, h = ow * S, oh * S
    tx, ty = (lambda x: (x / 354.0) * w), (lambda y: (y / 204.0) * h)
    pt = lambda x, y: (tx(x), ty(y))
    outer_arc = cubic_bezier(pt(4, 152), pt(3, 52), pt(22, 8), pt(124, 6), steps=30)
    inner_arc = cubic_bezier(pt(118, 17), pt(40, 19), pt(20, 44), pt(16, 118), steps=28)
    tail_arc = cubic_bezier(pt(16, 118), pt(14, 146), pt(10, 166), pt(4, 152), steps=12)
    wave_pts = outer_arc + [pt(248, 6), pt(218, 17), pt(118, 17)] + inner_arc + tail_arc
    wmask = poly_mask(w, h, wave_pts)
    w_sh = drop_shadow(wmask, 2 * S, 4 * S, (6, 48, 148, 95), sigma=5.5 * S)
    w_fill = poly_fill_grad(w, h, wave_pts, (56, 224, 255, 242), (10, 86, 242, 246), 125.0)
    rib = apply_mask(
        poly_fill_grad(
            w, h,
            cubic_bezier(pt(8, 130), pt(8, 56), pt(26, 14), pt(118, 11), 24)
            + cubic_bezier(pt(164, 11), pt(64, 15), pt(24, 42), pt(14, 120), 24),
            (226, 252, 255, 235), (34, 226, 255, 165), 115.0,
        ),
        wmask,
    )
    glint = apply_mask(
        radial_grad(w, h, tx(38), ty(30), tx(55), ty(34), [(0.0, (255, 255, 255, 235)), (0.45, (118, 242, 255, 130)), (1.0, (20, 140, 255, 0))]),
        wmask,
    )
    w_rim = polyline_glow(w, h, outer_arc + [pt(248, 6)], False, (255, 255, 255, 245), int(2.2 * S), (46, 226, 255, 195), int(5 * S), 2.5 * S)
    p_tl = os.path.join(out_dir, "ui_corner_tl.png")
    downscale(composite_all(w_sh, w_fill, rib, glint, w_rim), ow, oh).save(p_tl)
    saved.append(p_tl)

    # B. Top-Right integrated gold chamfer + sapphire crystal shoulder (zero floating stickers!)
    txr = lambda x: ((x - 826.0) / 354.0) * w
    ptr = lambda x, y: (txr(x), ty(y))
    gold_pts = [ptr(860, 44), ptr(890, 18), ptr(994, 18), ptr(980, 26), ptr(894, 26), ptr(870, 46)]
    g_sh = drop_shadow(poly_mask(w, h, gold_pts), 0, 2 * S, (160, 96, 6, 70), sigma=3.0 * S)
    g_fill = poly_fill_grad(w, h, gold_pts, (255, 244, 152, 252), (252, 182, 26, 252), 18.0)
    g_rim = polyline_glow(w, h, [ptr(864, 43), ptr(891, 19), ptr(990, 19)], False, (255, 255, 240, 250), int(1.6 * S), (255, 212, 74, 165), int(4 * S), 2.0 * S)

    cyan_pts = [ptr(1062, 18), ptr(1136, 18), ptr(1167, 47), ptr(1167, 134), ptr(1158, 118), ptr(1158, 51), ptr(1131, 26), ptr(1078, 26)]
    cmask = poly_mask(w, h, cyan_pts)
    c_sh = drop_shadow(cmask, 0, 3 * S, (8, 56, 164, 82), sigma=4.0 * S)
    c_fill = poly_fill_grad(w, h, cyan_pts, (72, 230, 255, 245), (14, 102, 248, 248), 55.0)
    c_rim = polyline_glow(w, h, [ptr(1066, 19), ptr(1135, 19), ptr(1166, 48), ptr(1166, 130)], False, (255, 255, 255, 248), int(1.8 * S), (46, 222, 255, 190), int(4.5 * S), 2.2 * S)
    p_tr = os.path.join(out_dir, "ui_corner_tr.png")
    downscale(composite_all(g_sh, c_sh, g_fill, g_rim, c_fill, c_rim), ow, oh).save(p_tr)
    saved.append(p_tr)

    # C. Bottom-Left curved crystal arc + gold arch lead-in
    owb, ohb = 512, 275
    wb, hb = owb * S, ohb * S
    txbl, tybl = (lambda x: (x / 380.0) * wb), (lambda y: ((y - 476.0) / 204.0) * hb)
    pbl = lambda x, y: (txbl(x), tybl(y))
    bl_outer = cubic_bezier(pbl(13, 558), pbl(13, 646), pbl(32, 665), pbl(126, 665), 24)
    bl_inner = cubic_bezier(pbl(110, 657), pbl(40, 656), pbl(22, 639), pbl(21, 574), 22)
    bl_cfill = poly_fill_grad(wb, hb, bl_outer + list(reversed(bl_inner)), (56, 226, 255, 242), (14, 96, 246, 246), 45.0)
    bl_crim = polyline_glow(wb, hb, bl_outer, False, (255, 255, 255, 245), int(1.8 * S), (46, 222, 255, 185), int(4.5 * S), 2.0 * S)
    bl_gpts = [pbl(306, 665), pbl(344, 665), pbl(374, 642), pbl(364, 638), pbl(339, 657), pbl(316, 657)]
    bl_gfill = poly_fill_grad(wb, hb, bl_gpts, (255, 240, 140, 248), (248, 174, 22, 248), 15.0)
    p_bl = os.path.join(out_dir, "ui_corner_bl.png")
    downscale(composite_all(bl_cfill, bl_crim, bl_gfill), owb, ohb).save(p_bl)
    saved.append(p_bl)

    # D. Bottom-Right wide asymmetric chamfer gold + cyan aero speed wing
    txbr = lambda x: ((x - 800.0) / 380.0) * wb
    pbr = lambda x, y: (txbr(x), tybl(y))
    br_gold = [pbr(1167, 560), pbr(1167, 619), pbr(1124, 666), pbr(1038, 666), pbr(1054, 657), pbr(1119, 657), pbr(1158, 614), pbr(1158, 576)]
    br_cyan = [pbr(1161, 594), pbr(1161, 616), pbr(1121, 660), pbr(1078, 660), pbr(1090, 654), pbr(1117, 654), pbr(1154, 612), pbr(1154, 602)]
    br_gfill = poly_fill_grad(wb, hb, br_gold, (255, 242, 142, 252), (252, 178, 22, 252), 135.0)
    br_cfill = poly_fill_grad(wb, hb, br_cyan, (88, 238, 255, 252), (16, 128, 255, 252), 135.0)
    br_rim = polyline_glow(wb, hb, [pbr(1165, 566), pbr(1165, 618), pbr(1123, 664), pbr(1042, 664)], False, (255, 255, 245, 248), int(1.8 * S), (255, 210, 74, 175), int(4.5 * S), 2.2 * S)
    p_br = os.path.join(out_dir, "ui_corner_br.png")
    downscale(composite_all(br_gfill, br_cfill, br_rim), owb, ohb).save(p_br)
    saved.append(p_br)

    return saved


# =============================================================================
# 5. PIXEL-LOCKED 1:1 SHOWCASE PAIR & HERO BANNER
# =============================================================================

def build_player_showcase_pair(stage_raw_path: str, out_dir: str, deep_floor_rgb: RGB = (10, 38, 114)) -> Tuple[str, str]:
    """
    Exports `ui_showcase_bg.png` and `ui_showcase_frame.png` (560x840, 3x SSAA)
    sharing the EXACT same chamfered polygon -> zero dark square corner bleed!
    """
    os.makedirs(out_dir, exist_ok=True)
    S = 3
    ow, oh = 560, 840
    w, h = ow * S, oh * S
    pts = player_showcase_polygon(w, h)
    mask = poly_mask(w, h, pts)
    mask_f = np.array(mask, dtype=np.float32) / 255.0

    # A. Pixel-locked real-artwork backdrop with lower readability fade
    raw = Image.open(stage_raw_path).convert("RGBA")
    art = ImageEnhance.Color(ImageEnhance.Contrast(cover_crop(raw, w, h, align_y=0.42)).enhance(1.06)).enhance(1.12)
    arr = np.array(art, dtype=np.float32)
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    bot_t = np.clip((ys - 0.64) / 0.24, 0.0, 1.0) ** 1.35
    for c in range(3):
        arr[:, :, c] = arr[:, :, c] * (1.0 - bot_t * 0.88) + deep_floor_rgb[c] * (bot_t * 0.88)
    dist = distance_transform_edt(mask_f > 0.5)
    arr[:, :, 3] = np.clip((232.0 + 23.0 * np.clip(dist / (22.0 * S), 0.0, 1.0)) * mask_f, 0, 255)
    stadium_masked = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    aura = apply_mask(radial_grad(w, h, w * 0.45, h * 0.37, w * 0.44, h * 0.30, [(0.0, (70, 224, 255, 86)), (0.55, (20, 128, 255, 34)), (1.0, (10, 40, 120, 0))]), mask)
    bg_path = os.path.join(out_dir, "ui_showcase_bg.png")
    downscale(composite_all(drop_shadow(mask, 0, 8 * S, (6, 26, 84, 110), sigma=10.0 * S), stadium_masked, aura), ow, oh).save(bg_path)

    # B. Pixel-locked armored crystal-gold chamfer frame
    sx, sy = w / 560.0, h / 840.0
    p = lambda x, y: (x * sx, y * sy)
    inner_edge = polyline_glow(w, h, pts, True, (244, 252, 255, 252), int(2.6 * S), (36, 214, 255, 215), int(8.0 * S), 4.2 * S)
    tl_gold = [p(10, 152), p(10, 48), p(50, 8), p(164, 8), p(144, 18), p(56, 18), p(20, 54), p(20, 134)]
    tl_gold_img = poly_fill_grad(w, h, tl_gold, (255, 244, 144, 255), (252, 178, 22, 255), 135.0)
    ban_pts = [p(58, 18), p(376, 18), p(350, 62), p(26, 62), p(26, 48)]
    ban_sh = drop_shadow(poly_mask(w, h, ban_pts), 0, 4 * S, (4, 18, 66, 130), sigma=4.5 * S)
    ban_fill = poly_fill_grad(w, h, ban_pts, (14, 118, 252, 246), (8, 56, 198, 248), 105.0)
    ban_rim = polyline_glow(w, h, [p(28, 62), p(350, 62), p(376, 18)], False, (150, 240, 255, 245), int(2.0 * S), (32, 208, 255, 190), int(5.0 * S), 2.5 * S)
    slashes = new_rgba(w, h)
    ds = ImageDraw.Draw(slashes)
    ds.polygon([p(56, 51), p(67, 29), p(75, 29), p(64, 51)], fill=(64, 232, 255, 245))
    ds.polygon([p(72, 51), p(83, 29), p(91, 29), p(80, 51)], fill=(255, 224, 96, 245))
    tr_gold_img = poly_fill_grad(w, h, [p(398, 10), p(512, 10), p(528, 26), p(508, 20), p(412, 20)], (255, 240, 136, 252), (248, 174, 20, 252), 20.0)
    br_gold_img = poly_fill_grad(w, h, [p(552, 624), p(552, 775), p(489, 835), p(410, 835), p(424, 829), p(486, 829), p(546, 771), p(546, 646)], (255, 244, 146, 255), (252, 180, 24, 255), 135.0)
    br_cyan_img = poly_fill_grad(w, h, [p(548, 672), p(548, 772), p(487, 831), p(354, 831), p(372, 822), p(482, 822), p(538, 767), p(538, 688)], (88, 238, 255, 255), (16, 128, 255, 255), 135.0)
    br_spec = polyline_glow(w, h, [p(541, 690), p(541, 768), p(483, 824), p(376, 824)], False, (255, 255, 255, 255), int(2.2 * S), (62, 234, 255, 220), int(6.0 * S), 3.2 * S)
    r_notch = polyline_glow(w, h, [p(533, 482), p(533, 574)], False, (180, 248, 255, 250), int(2.4 * S), (30, 212, 255, 210), int(6.0 * S), 3.0 * S)
    frame_path = os.path.join(out_dir, "ui_showcase_frame.png")
    downscale(composite_all(inner_edge, ban_sh, ban_fill, ban_rim, slashes, tl_gold_img, tr_gold_img, br_gold_img, br_cyan_img, br_spec, r_notch), ow, oh).save(frame_path)
    return bg_path, frame_path


def build_hero_banner(raw_path: str, out_path: str, left_tint_rgb: RGB = (8, 30, 96)) -> str:
    """Featured promo banner (960x240, 3x SSAA) with smooth left-side readability darkening."""
    S = 3
    ow, oh = 960, 240
    w, h = ow * S, oh * S
    pts = [(36 * S, 10 * S), (w - 18 * S, 10 * S), (w - 10 * S, 24 * S), (w - 28 * S, h - 12 * S), (16 * S, h - 12 * S), (10 * S, h - 26 * S)]
    mask = poly_mask(w, h, pts)
    art = ImageEnhance.Color(ImageEnhance.Contrast(cover_crop(Image.open(raw_path).convert("RGBA"), w, h, 0.58)).enhance(1.08)).enhance(1.12)
    barr = np.array(art, dtype=np.float32)
    xs = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    left_t = np.clip((0.52 - xs) / 0.42, 0.0, 1.0) ** 1.4
    for c in range(3):
        barr[:, :, c] = barr[:, :, c] * (1.0 - left_t * 0.56) + left_tint_rgb[c] * (left_t * 0.56)
    barr[:, :, 3] = 246.0
    art_m = apply_mask(Image.fromarray(np.clip(barr, 0, 255).astype(np.uint8), "RGBA"), mask)
    g_trim = poly_fill_grad(w, h, [(34 * S, 8 * S), (168 * S, 8 * S), (156 * S, 15 * S), (39 * S, 15 * S), (15 * S, 64 * S), (9 * S, 68 * S)], (255, 242, 138, 255), (252, 178, 22, 255), 25.0)
    c_trim = poly_fill_grad(w, h, [(w - 170 * S, h - 10 * S), (w - 26 * S, h - 10 * S), (w - 9 * S, h - 68 * S), (w - 17 * S, h - 62 * S), (w - 31 * S, h - 16 * S), (w - 156 * S, h - 16 * S)], (82, 236, 255, 252), (18, 132, 255, 252), 145.0)
    b_rim = polyline_glow(w, h, pts, True, (226, 248, 255, 245), int(2.0 * S), (38, 212, 255, 205), int(5.5 * S), 3.0 * S)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    downscale(composite_all(drop_shadow(mask, 0, 6 * S, (6, 28, 92, 110), 8.0 * S), art_m, inner_bevel(mask, (180, 236, 255, 220), (14, 72, 210, 160), 3 * S), g_trim, c_trim, b_rim), ow, oh).save(out_path)
    return out_path


# =============================================================================
# 6. 4x SSAA HEADER CLUSTER, SPORTS TABS & GEODESIC ITEM CARD KIT
# =============================================================================

def build_header_cluster(out_dir: str) -> List[str]:
    """Exports 4x SSAA Currency Pill (460x130), Close Hex (192x192), Header Wing (680x116)."""
    os.makedirs(out_dir, exist_ok=True)
    S = 4
    saved: List[str] = []

    # Currency Pill
    cw, ch = 460, 130
    w, h = cw * S, ch * S
    cpts = [(56 * S, 16 * S), (w - 22 * S, 16 * S), (w - 14 * S, 28 * S), (w - 40 * S, h - 16 * S), (36 * S, h - 16 * S), (22 * S, h - 30 * S), (34 * S, 36 * S)]
    cmask = poly_mask(w, h, cpts)
    pill = composite_all(
        drop_shadow(cmask, 0, 5 * S, (12, 52, 136, 74), 6.5 * S),
        poly_fill_grad(w, h, cpts, (252, 255, 255, 236), (222, 238, 254, 226), 95.0),
        apply_mask(poly_fill_grad(w, h, [(0, 0), (w, 0), (w, h * 0.48), (0, h * 0.48)], (255, 255, 255, 115), (255, 255, 255, 10), 90.0), cmask),
        inner_bevel(cmask, (255, 255, 255, 250), (144, 192, 242, 155), 3 * S),
        apply_mask(poly_fill_grad(w, h, [(w - 92 * S, h - 16 * S), (w - 44 * S, h - 16 * S), (w - 38 * S, h - 22 * S), (w - 84 * S, h - 22 * S)], (46, 220, 255, 220), (18, 128, 252, 200), 0.0), cmask),
        polyline_glow(w, h, cpts, True, (255, 255, 255, 250), int(2.2 * S), (124, 198, 252, 185), int(5.0 * S), 2.5 * S),
    )
    p1 = os.path.join(out_dir, "ui_currency_pill.png")
    downscale(pill, cw, ch).save(p1)
    saved.append(p1)

    # Close Hex
    xw, xh = 192, 192
    W, H = xw * S, xh * S
    hpts = regular_hex_pts(W * 0.5, H * 0.5, W * 0.40, pointy_top=False)
    hmask = poly_mask(W, H, hpts)
    close_hex = composite_all(
        drop_shadow(hmask, 0, 5 * S, (12, 62, 156, 86), 7.0 * S),
        poly_fill_grad(W, H, hpts, (252, 255, 255, 242), (210, 236, 255, 232), 125.0),
        apply_mask(radial_grad(W, H, W * 0.39, H * 0.36, W * 0.33, H * 0.26, [(0.0, (255, 255, 255, 220)), (0.55, (232, 248, 255, 90)), (1.0, (180, 226, 255, 0))]), hmask),
        inner_bevel(hmask, (255, 255, 255, 255), (120, 186, 248, 175), 4 * S),
        polyline_glow(W, H, hpts, True, (255, 255, 255, 255), int(2.6 * S), (66, 214, 255, 205), int(6.5 * S), 3.5 * S),
    )
    p2 = os.path.join(out_dir, "ui_close_hex.png")
    downscale(close_hex, xw, xh).save(p2)
    saved.append(p2)

    # Header Wing
    hw, hh = 680, 116
    HW, HH = hw * S, hh * S
    wpts = [(46 * S, 12 * S), (HW - 46 * S, 12 * S), (HW - 12 * S, HH * 0.50), (HW - 38 * S, HH - 14 * S), (16 * S, HH - 14 * S), (10 * S, HH * 0.56)]
    wmask = poly_mask(HW, HH, wpts)
    hwing = composite_all(
        drop_shadow(wmask, 0, 5 * S, (10, 48, 134, 78), 7.0 * S),
        poly_fill_grad(HW, HH, wpts, (255, 255, 255, 246), (226, 240, 255, 236), 92.0),
        apply_mask(poly_fill_grad(HW, HH, [(HW * 0.60, 0), (HW, 0), (HW, HH), (HW * 0.53, HH)], (220, 238, 255, 135), (242, 250, 255, 55), 110.0), wmask),
        apply_mask(poly_fill_grad(HW, HH, [(0, 0), (58 * S, 0), (34 * S, HH), (0, HH)], (56, 228, 255, 235), (14, 102, 248, 240), 125.0), wmask),
        inner_bevel(wmask, (255, 255, 255, 255), (144, 194, 245, 155), 3 * S),
        polyline_glow(HW, HH, wpts, True, (255, 255, 255, 252), int(2.2 * S), (72, 206, 255, 185), int(5.5 * S), 2.8 * S),
    )
    p3 = os.path.join(out_dir, "ui_header_wing.png")
    downscale(hwing, hw, hh).save(p3)
    saved.append(p3)
    return saved


def build_sports_tabs(out_dir: str) -> List[str]:
    """Exports 4x SSAA frosted-glass Inactive Tab & armored electric-cobalt Active Tab (512x136)."""
    os.makedirs(out_dir, exist_ok=True)
    S = 4
    tw, th = 512, 136
    w, h = tw * S, th * S
    pts = slanted_tab_polygon(w, h, 28 * S, 18 * S, 46 * S, 14 * S)
    mask = poly_mask(w, h, pts)

    # Inactive glass tab
    micro = new_rgba(w, h)
    dm = ImageDraw.Draw(micro)
    dm.polygon([(48 * S, h - 28 * S), (62 * S, h - 28 * S), (78 * S, h - 19 * S), (42 * S, h - 19 * S)], fill=(42, 218, 252, 220))
    dm.polygon([(216 * S, h - 32 * S), (234 * S, h - 32 * S), (226 * S, h - 24 * S), (208 * S, h - 24 * S)], fill=(38, 214, 248, 215))
    dm.polygon([(382 * S, h - 30 * S), (398 * S, h - 30 * S), (388 * S, h - 22 * S), (372 * S, h - 22 * S)], fill=(252, 206, 62, 215))
    inact = composite_all(
        drop_shadow(mask, 0, 7 * S, (12, 48, 128, 76), 8.5 * S),
        poly_fill_grad(w, h, pts, (252, 254, 255, 236), (224, 238, 254, 226), 92.0),
        apply_mask(poly_fill_grad(w, h, [(w * 0.44, 0), (w * 0.72, 0), (w * 0.56, h), (w * 0.28, h)], (255, 255, 255, 118), (255, 255, 255, 14), 95.0), mask),
        inner_bevel(mask, (255, 255, 255, 250), (144, 190, 240, 145), 4 * S),
        apply_mask(micro, mask),
        polyline_glow(w, h, pts, True, (255, 255, 255, 248), int(2.4 * S), (126, 192, 248, 175), 5 * S, 2.5 * S),
    )
    p1 = os.path.join(out_dir, "ui_tab_inactive.png")
    downscale(inact, tw, th).save(p1)

    # Active cobalt + gold corner armor tab
    shards = new_rgba(w, h)
    ds = ImageDraw.Draw(shards)
    ds.polygon([(68 * S, 20 * S), (142 * S, 20 * S), (114 * S, 48 * S), (54 * S, 48 * S)], fill=(64, 228, 255, 110))
    ds.polygon([(w - 156 * S, h - 19 * S), (w - 84 * S, h - 19 * S), (w - 58 * S, h - 50 * S), (w - 114 * S, h - 50 * S)], fill=(52, 238, 255, 145))
    gold_tr = [(w - 118 * S, 13 * S), (w - 30 * S, 13 * S), (w - 18 * S, 28 * S), (w - 34 * S, 54 * S), (w - 48 * S, 54 * S), (w - 34 * S, 29 * S), (w - 42 * S, 22 * S), (w - 108 * S, 22 * S)]
    gold_bl = [(30 * S, h - 50 * S), (42 * S, h - 50 * S), (32 * S, h - 28 * S), (42 * S, h - 22 * S), (110 * S, h - 22 * S), (96 * S, h - 13 * S), (30 * S, h - 13 * S), (18 * S, h - 28 * S)]
    act = composite_all(
        drop_shadow(mask, 0, 7 * S, (6, 86, 236, 138), 10.5 * S),
        poly_fill_grad(w, h, pts, (8, 76, 238, 255), (16, 136, 255, 255), 112.0),
        apply_mask(poly_fill_grad(w, h, [(0, 0), (w, 0), (w, h * 0.48), (0, h * 0.48)], (136, 220, 255, 86), (12, 96, 248, 0), 90.0), mask),
        apply_mask(shards, mask),
        polyline_glow(w, h, pts, True, (255, 255, 255, 255), int(2.6 * S), (40, 218, 255, 210), 7 * S, 3.2 * S),
        poly_fill_grad(w, h, gold_tr, (255, 246, 150, 255), (252, 178, 22, 255), 135.0),
        poly_fill_grad(w, h, gold_bl, (255, 244, 146, 255), (252, 178, 22, 255), 135.0),
    )
    p2 = os.path.join(out_dir, "ui_tab_active.png")
    downscale(act, tw, th).save(p2)
    return [p1, p2]


DEFAULT_WING_THEMES: Dict[str, Tuple[RGBA, RGBA, RGBA]] = {
    "emerald": ((46, 248, 198, 252), (10, 182, 118, 252), (132, 255, 228, 220)),
    "volt":    ((78, 234, 255, 252), (14, 112, 248, 252), (166, 246, 255, 225)),
    "blaze":   ((255, 196, 86, 252), (242, 62, 24, 252),  (255, 226, 148, 225)),
    "amber":   ((255, 238, 128, 252), (244, 144, 14, 252), (255, 248, 190, 225)),
    "phantom": ((236, 128, 255, 252), (142, 34, 236, 252), (248, 194, 255, 225)),
    "prism":   ((122, 242, 255, 252), (118, 92, 255, 252), (222, 250, 255, 225)),
    "steel":   ((212, 230, 248, 245), (126, 156, 194, 245), (242, 250, 255, 210)),
}


def build_geodesic_card_kit(out_dir: str, wing_themes: Dict[str, Tuple[RGBA, RGBA, RGBA]] | None = None) -> List[str]:
    """Exports 4x SSAA Contact Shadow, Translucent Geodesic Dome Shell, and modular Flank Wings (512x480)."""
    os.makedirs(out_dir, exist_ok=True)
    themes = wing_themes or DEFAULT_WING_THEMES
    S = 4
    cw, ch = 512, 480
    w, h = cw * S, ch * S
    outer_pts = geodesic_card_silhouette(w, h)
    outer_mask = poly_mask(w, h, outer_pts)
    saved: List[str] = []

    # Contact Shadow
    sh_mask = poly_mask(w, h, [(0.18 * w, 0.80 * h), (0.82 * w, 0.80 * h), (0.76 * w, 0.948 * h), (0.24 * w, 0.948 * h)])
    p_sh = os.path.join(out_dir, "ui_card_contact_shadow.png")
    downscale(drop_shadow(sh_mask, 0, 8 * S, (12, 46, 120, 96), 14 * S), cw, ch).save(p_sh)
    saved.append(p_sh)

    # Translucent Geodesic Crystal Dome Shell
    base = poly_fill_grad(w, h, outer_pts, (244, 250, 255, 236), (214, 234, 254, 232), 95.0)
    sheen = apply_mask(poly_fill_grad(w, h, [(w * 0.14, 0), (w * 0.46, 0), (w * 0.22, h), (0, h)], (255, 255, 255, 92), (255, 255, 255, 6), 108.0), outer_mask)
    tray_pts = [(0.26 * w, 0.52 * h), (0.74 * w, 0.52 * h), (0.86 * w, 0.68 * h), (0.75 * w, 0.88 * h), (0.25 * w, 0.88 * h), (0.14 * w, 0.68 * h)]
    tray = apply_mask(poly_fill_grad(w, h, tray_pts, (254, 255, 255, 240), (232, 242, 254, 234), 90.0), outer_mask)
    dome = composite_all(
        base, sheen, tray,
        inner_bevel(outer_mask, (255, 255, 255, 250), (132, 184, 242, 165), 4 * S),
        polyline_glow(w, h, outer_pts, True, (255, 255, 255, 252), int(2.4 * S), (96, 186, 248, 175), 6 * S, 3.0 * S),
    )
    p_dome = os.path.join(out_dir, "ui_card_dome_shell.png")
    downscale(dome, cw, ch).save(p_dome)
    saved.append(p_dome)

    # Modular Metallic/Crystal Flank Wings
    left_wing = [(0.045 * w, 0.435 * h), (0.130 * w, 0.175 * h), (0.215 * w, 0.235 * h), (0.115 * w, 0.450 * h), (0.195 * w, 0.695 * h), (0.115 * w, 0.675 * h)]
    right_wing = [(w - x, y) for (x, y) in left_wing]
    for key, (c0, c1, rim_c) in themes.items():
        wimg = composite_all(
            poly_fill_grad(w, h, left_wing, c0, c1, 125.0),
            poly_fill_grad(w, h, right_wing, c0, c1, 55.0),
            polyline_glow(w, h, left_wing[:3], False, (255, 255, 255, 245), int(1.8 * S), rim_c, 5 * S, 2.5 * S),
            polyline_glow(w, h, right_wing[:3], False, (255, 255, 255, 245), int(1.8 * S), rim_c, 5 * S, 2.5 * S),
        )
        p_w = os.path.join(out_dir, f"ui_card_wing_{key}.png")
        downscale(wimg, cw, ch).save(p_w)
        saved.append(p_w)
    return saved


# =============================================================================
# 7. PRE-UPLOAD TRANSPARENCY & EDGE QA CONTACT SHEET
# =============================================================================

def build_qa_contact_sheet(image_paths: Iterable[str], out_path: str, cols: int = 3, cell_w: int = 440, cell_h: int = 280) -> str:
    """
    Renders generated RGBA sprites over a half-checkerboard / half-deep-arena split
    backdrop so optical translucency, glow falloff, and zero-artifact edges can be
    visually inspected BEFORE uploading to Roblox!
    """
    paths = [p for p in image_paths if os.path.isfile(p)]
    if not paths:
        raise ValueError("No valid image paths provided for QA contact sheet.")
    rows = math.ceil(len(paths) / cols)
    sheet = Image.new("RGB", (cols * cell_w, rows * cell_h), (14, 24, 52))

    # Prebuild reusable half-checker / half-dark-cobalt cell backdrop
    cell_bg = Image.new("RGB", (cell_w, cell_h), (14, 34, 86))
    dc = ImageDraw.Draw(cell_bg)
    sq = 16
    for y in range(0, cell_h, sq):
        for x in range(0, cell_w // 2, sq):
            col = (214, 224, 238) if ((x // sq + y // sq) % 2 == 0) else (178, 192, 214)
            dc.rectangle([x, y, x + sq - 1, y + sq - 1], fill=col)

    for idx, p in enumerate(paths):
        r, c = divmod(idx, cols)
        tile = cell_bg.copy().convert("RGBA")
        sp = Image.open(p).convert("RGBA")
        sp.thumbnail((cell_w - 28, cell_h - 40), Image.Resampling.LANCZOS)
        ox = (cell_w - sp.width) // 2
        oy = (cell_h - 24 - sp.height) // 2 + 20
        tile.alpha_composite(sp, (ox, oy))
        draw = ImageDraw.Draw(tile)
        draw.rectangle([0, 0, cell_w, 22], fill=(8, 18, 44, 220))
        draw.text((8, 5), os.path.basename(p), fill=(235, 246, 255, 255))
        sheet.paste(tile.convert("RGB"), (c * cell_w, r * cell_h))

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    sheet.save(out_path, quality=92)
    return out_path


# =============================================================================
# 8. CLI ENTRYPOINT
# =============================================================================

def main():
    ap = argparse.ArgumentParser(description="AAA Crystal-Glass UI 4x SSAA Sprite & Translucent Background Kit")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_panel = sub.add_parser("panel", help="Composite bespoke translucent panel background (1024x590)")
    p_panel.add_argument("--raw", required=True)
    p_panel.add_argument("--out", required=True)
    p_panel.add_argument("--preset", default="inventory", choices=sorted(PANEL_THEME_PRESETS.keys()))

    p_amb = sub.add_parser("ambient", help="Build full-screen radial translucent modal ambient (1024x576)")
    p_amb.add_argument("--raw", required=True)
    p_amb.add_argument("--out", required=True)

    p_show = sub.add_parser("showcase", help="Build pixel-locked 1:1 Player/Hero Showcase bg + chamfer frame")
    p_show.add_argument("--raw", required=True)
    p_show.add_argument("--out", required=True)

    p_ban = sub.add_parser("banner", help="Build 3x SSAA Hero Promo Banner (960x240)")
    p_ban.add_argument("--raw", required=True)
    p_ban.add_argument("--out", required=True)

    p_comp = sub.add_parser("components", help="Generate all 4x SSAA Retina corners, header cluster, tabs & geodesic cards")
    p_comp.add_argument("--out", required=True)

    p_qa = sub.add_parser("qa", help="Build transparency & edge QA contact sheet for a sprite folder")
    p_qa.add_argument("--dir", required=True)
    p_qa.add_argument("--out", required=True)

    args = ap.parse_args()
    if args.cmd == "panel":
        print("[OK]", build_translucent_panel_background(args.raw, args.out, args.preset))
    elif args.cmd == "ambient":
        print("[OK]", build_modal_ambient_backdrop(args.raw, args.out))
    elif args.cmd == "showcase":
        print("[OK]", build_player_showcase_pair(args.raw, args.out))
    elif args.cmd == "banner":
        print("[OK]", build_hero_banner(args.raw, args.out))
    elif args.cmd == "components":
        out = []
        out += build_retina_asymmetric_corners(args.out)
        out += build_header_cluster(args.out)
        out += build_sports_tabs(args.out)
        out += build_geodesic_card_kit(args.out)
        print(f"[OK] Generated {len(out)} 4x SSAA sprites in {args.out}")
    elif args.cmd == "qa":
        imgs = sorted(glob.glob(os.path.join(args.dir, "*.png")))
        print("[OK]", build_qa_contact_sheet(imgs, args.out))


if __name__ == "__main__":
    main()
