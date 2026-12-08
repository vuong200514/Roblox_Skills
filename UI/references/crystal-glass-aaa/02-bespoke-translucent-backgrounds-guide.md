# 02 — Bespoke Real-Artwork Translucent Backgrounds: Art Direction, Optical Alpha Math & Compositing Guide

> **Core Principle:** A truly AAA translucent UI NEVER uses a flat solid-color box with `BackgroundTransparency = 0.25`, and NEVER slaps raw opaque wallpaper behind text. Instead, every major screen gets its **own individually art-directed real artwork**, processed with **distance-mapped optical frosted-glass translucency**, **directional clarity zones**, **inner crystal bevels**, and **dual elevation shadows** so the live 3D Roblox game world breathes gently through the glass edges while foreground text and cards stay 100% razor-legible.

---

## 1. The 5 Background Archetypes & Exact Optical Specifications

Every full UI system requires **5 distinct background layers/archetypes**, each with its own resolution, SSAA factor, opacity curve, and readability strategy:

| Archetype | Target Export Size | SSAA | ScaleType in Roblox | Core Alpha (Text Zone) | Rim / Edge Alpha (Glass Glow) | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Main Panel Chassis** (`Inventory`, `Shop`, `Settings`, `Lobby`, `Stats`) | **`1024 × 590`** (exact Roblox max-dim — ZERO auto-downscale blur!) | `2×` (`2048×1180`) | `Stretch` on `1180×680` ref panel | **`88%–94%`** (`226–238 / 255`) | **`68%–75%`** (`174–192 / 255`) | Primary glass panel surface; unique per-screen artwork tailored to screen mood |
| **2. Full-Screen Modal Ambient** (`ModalLayer`) | **`1024 × 576`** (16:9) | `1×` (soft bokeh art) | `Crop` on full-screen `ScreenGui` | **`55%–62%`** center (`142 / 255`) | **`80%–88%`** corners (`220 / 255`) | Replaces ugly grey modal veil; lets live blurred 3D Roblox world breathe behind the panel while framing edges richly |
| **3. Hero / Player Showcase Stage** | **`560 × 840`** (2:3 portrait) | `3×` (`1680×2520`) | `Stretch` 1:1 on showcase `root` | **`91%–100%`** (`232–255 / 255`) | **`91%`** (`232 / 255` over 22px EDT ramp) | Pixel-locked 1:1 to `FrameOverlay` chamfer mask; lower 36% fades smoothly into deep stage color for profile/XP contrast |
| **4. Featured Promo / Hero Banner** (`Shop` top banner) | **`960 × 240`** (4:1 wide) | `3×` (`2880×720`) | `Stretch` on banner container | **`96%`** (`246 / 255`) | Chamfered mask + shadow | Left 52% darkened via smooth horizontal gradient for white promo typography; right 48% left vivid & glowing for 3D hero item |
| **5. Frosted Glass Controls** (Inactive Tabs, Currency Pill, Close Hex, Header Wing, Item Card Dome) | `512×136`, `460×130`, `192×192`, `680×116`, `512×480` | **`4×`** | `Stretch` / `Fit` | **`89%–95%`** (`226–242 / 255`) | Crisp white/cyan wire glow + inner bevel | Micro-glass cards and tabs let panel artwork softly tint through their lower edge without muddying typography |

---

## 2. The Optical Translucency Math (Exact Formulas)

### 2.1. Main Panel Chassis — Distance-Mapped Frosted Crystal (`build_translucent_panel_background`)

Why uniform alpha (`ImageTransparency = 0.2`) looks cheap: Uniform opacity either makes the middle unreadable (if too transparent) or kills the glass feeling at the edges (if too opaque). Real frosted crystal glass is **denser/creamier behind content** and **more optically transparent along beveled perimeter rims**.

Step-by-step exact pixel pipeline (implemented in [`scripts/crystal-glass-aaa/glass_compositor_kit.py`](../../scripts/crystal-glass-aaa/glass_compositor_kit.py)):

1. **Compute Signed Interior Distance (`scipy.ndimage.distance_transform_edt`):**
   ```python
   mask_f = np.array(mask, dtype=np.float32) / 255.0
   dist = distance_transform_edt(mask_f > 0.5)
   edge_band = np.clip(dist / (76.0 * S), 0.0, 1.0)  # 0.0 at glass rim -> 1.0 inside core
   ```
2. **Build Content Clarity Gaussian Oval (centered slightly over the main content grid/cards):**
   ```python
   xs = np.linspace(-1.0, 1.0, w, dtype=np.float32)
   ys = np.linspace(-1.0, 1.0, h, dtype=np.float32)
   xx, yy = np.meshgrid(xs, ys)
   center_clarity = np.exp(-((xx * 0.92) ** 2 + ((yy - 0.06) * 1.05) ** 2) * 1.35)
   ```
3. **Apply Optical Frosted Diffusion (Calibrated Per Screen Density):**
   - Mix the real artwork gently toward `frost_col` (`(242, 249, 255)` for light crystal, or `(12, 24, 52)` for dark tactical glass) ONLY in the center content zone, leaving upper/corner stadium architecture crisp and colorful!
   ```python
   mix = np.clip(frost_core_mix * center_clarity + 0.08 * edge_band, 0.0, 0.56)
   arr[:, :, c] = arr[:, :, c] * (1.0 - mix) + frost_col[c] * mix
   ```
   - **Recommended `frost_core_mix` Tuning by Screen Density:**
     - **Settings / Keybinds / Dense Forms (`0.38`):** Needs maximum contrast for small sliders/labels -> higher frost diffusion (`alpha 190..238`).
     - **Inventory / Item Grids (`0.34`):** Balanced clarity behind 6+ colorful cards (`alpha 186..236`).
     - **Shop / Storefront (`0.32`):** Slightly richer warm/electric atmosphere behind banner & deals (`alpha 186..236`).
     - **Lobby / Party / Social (`0.30`):** More open glass feeling so live 3D lobby arena breathes (`alpha 182..234`).
     - **Match Stats / Broadcast Overlay (`0.28`):** Most translucent broadcast feel (`alpha 176..230`).
4. **Compute Optical Translucent Alpha + Diagonal Glass Refraction Ripple:**
   ```python
   diag_ripple = 0.5 + 0.5 * np.sin((xx * 2.4 + yy * 1.8) * math.pi)
   alpha_map = alpha_edge + (alpha_core - alpha_edge) * (0.45 * edge_band + 0.55 * center_clarity)
   alpha_map = alpha_map - (1.0 - edge_band) * 10.0 * diag_ripple
   arr[:, :, 3] = np.clip(alpha_map * mask_f, 0, 255)
   ```
5. **Stack Physical Glass Depth Layers (Exact Bottom-to-Top Order):**
   1. `sh_far`: Far ambient elevation drop shadow (`oy = +10*S`, `sigma = 13*S`, deep navy `alpha 92`).
   2. `sh_near`: Tight contact shadow (`oy = +4*S`, `sigma = 4.5*S`, cobalt `alpha 64`).
   3. `glass_art`: Distance-mapped translucent real artwork.
   4. `sheen`: 2 diagonal white crystalline refraction ribbons (`alpha 58 -> 6` and `42 -> 4`, masked to silhouette).
   5. `rim_glass`: Inner glass thickness light-catch (`16px` EDT falloff, `(rim_thickness ** 1.6) * 115`, pale ice blue `(225, 244, 255)`).
   6. `bev`: `inner_bevel(mask)` — razor top-left specular white (`alpha 245`) + lower-right cool sapphire bevel (`alpha 150`, `depth = 4*S`).
   7. `accents`: Subtle luminous energy filaments tucked strictly **inside** asymmetric side notches & recessed valley lips.
   8. `rim`: `polyline_glow(pts)` — razor-thin pure-white core (`2.2*S`) + glowing cyan outer halo (`6*S`, `sigma 3*S`).

### 2.2. Full-Screen Modal Ambient Backdrop (`ModalLayer`)

Instead of dimming the viewport with a dead grey-black rectangle:
1. Generate a lush, atmospheric wide bokeh backdrop matching the game's world (e.g., twilight stadium floodlights + soft turf glow + aerial light trails).
2. Apply an **Inverted Radial Optical Alpha Mask**:
   ```python
   rad = np.sqrt((xx * 0.92) ** 2 + (yy * 1.02) ** 2)
   t = np.clip((rad - 0.25) / 0.95, 0.0, 1.0) ** 1.15
   alpha = 142.0 + 78.0 * t   # Center ~142 (56% opaque) -> Outer edges ~220 (86% opaque)
   ```
3. In Luau (`ModalLayer.luau`), stack:
   - `Lighting.BlurEffect` (`Size = 14`, tweened smoothly in `0.22s`)
   - `Veil` (`Frame`, `Color3.fromRGB(8, 32, 92)`, `BackgroundTransparency = 0.78`, `ZIndex = 1`)
   - `AmbientArt` (`ImageLabel`, `ScaleType.Crop`, `ImageTransparency = 0.18`, `ZIndex = 2`)
   - **Result:** The real 3D Roblox world subtly moves and breathes behind the translucent glass center while outer screen edges look like a AAA console menu screen!

### 2.3. Directional Legibility Gradients (Hero Stages & Promo Banners)

Whenever **white or bright text** sits over **vivid real artwork** (like `PlayerShowcase` bottom stats or `Shop` hero banner copy), NEVER lower overall brightness of the whole artwork (that makes it muddy!). Instead, blend ONLY the exact text safe-zone into a rich deep hue:
- **Vertical Bottom Fade (Showcase Stage, `y = 0.64..0.88`):**
  ```python
  bot_t = np.clip((ys - 0.64) / 0.24, 0.0, 1.0) ** 1.35
  arr[:, :, c] = arr[:, :, c] * (1.0 - bot_t * 0.88) + deep_col[c] * (bot_t * 0.88)
  ```
- **Horizontal Left Fade (Promo Hero Banner, `x = 0.0..0.52`):**
  ```python
  left_tint = np.clip((0.52 - xs) / 0.42, 0.0, 1.0) ** 1.4
  arr[:, :, c] = arr[:, :, c] * (1.0 - left_tint * 0.56) + navy[c] * (left_tint * 0.56)
  ```

---

## 3. AI Image-Generator Prompt Engineering Blueprint (Per-Screen Differentiation)

When generating bespoke raw backgrounds via `image-generator`, **every screen MUST have a distinct visual identity & mood** while sharing one cohesive lighting & color family.

### 3.1. The 5-Part Prompt Formula
Every background prompt MUST include all 5 clauses:
1. **Format & Composition Role:** *"Seamless edge-to-edge wide 16:9 UI glass panel background illustration (for [Screen Name])..."*
2. **Domain Atmosphere & Peripheral Framing:** Describe vivid world/environmental elements pushed toward the **outer perimeter & corners** (arches, floodlights, light beams, bokeh, glass reflections, subtle environmental depth).
3. **Calm Center Safe-Zone:** Explicitly instruct *"very soft, bright, airy, calm frosted-ice/clean atmospheric center so dark-navy [or white] UI cards and text have effortless high contrast."*
4. **Palette & Lighting Lock:** Name exact hex/color moods matching your `ColorTokens` (e.g., *"luminous ice-white, electric cobalt blue, crystal cyan refraction, subtle warm champion-gold rim glints"*).
5. **Mandatory Hard Negative Block (NEVER OMIT!):**
   > *"STRICTLY NO UI frames, NO borders, NO panel edges, NO straight technical divider lines, NO wireframes near edges, NO text, NO letters, NO logos, NO icons, NO buttons, NO cards, NO characters or people — pure seamless atmospheric environmental artwork filling the entire frame edge-to-edge."*

### 3.2. Proven Per-Screen Art Direction Matrix (Example Palette: Bright Futuristic Sports)

| Screen | Unique Visual Theme | Dominant Lighting Mood | Center Safe-Zone |
| :--- | :--- | :--- | :--- |
| **Inventory** | Bright sunlit crystal-dome stadium interior, sweeping curved glass roof ribs at outer corners, soft cyan caustic bokeh | Ice-white + Electric Cobalt + Crystal Cyan | Airy pearl-white frosted haze (`frost_core_mix = 0.34`) |
| **Shop** | Premium championship trophy-vault glass hall, warm sunlit gold & sapphire light rays refracting in periphery, luxury crystal facets | Ice-white + Sapphire + Warm Champion Gold glints | Clean luminous alabaster-ice (`frost_core_mix = 0.32`) |
| **Settings** | Clean serene architectural glass control atrium, soft curved optical light waves, minimal translucent frost depth (NO straight grid lines!) | Cool ice-white + crisp sky-blue clarity | Ultra-clean calm pale frost (`frost_core_mix = 0.38`) |
| **Lobby / Party** | Energetic tunnel-to-pitch stadium overlook, distant glowing crowd bokeh & sky floodlights at edges, fresh cyan/emerald pitch light bounce | Bright sky-blue + Electric Cyan + fresh emerald hint | Soft luminous horizon mist (`frost_core_mix = 0.30`) |
| **Match Stats / Broadcast** | High-altitude night-to-twilight esports broadcast arena, crisp stadium spotlight beams sweeping across outer edges | Luminous icy steel-blue + crisp cyan broadcast flare | Clean frosted broadcast canvas (`frost_core_mix = 0.28`) |
| **Player Showcase Stage** | Dramatic close-up night/twilight pro stadium pitch from low hero angle, glowing floodlight towers upper-left/right, holographic field horizon | Deep royal cobalt + electric cyan aura + crisp stadium lights | Open central spotlight behind character; deep cobalt floor below `y=0.64` |
| **Shop Hero Banner** | High-energy asymmetric arena spotlight burst from right-center (gold + electric blue plasma wisps), calm deep cobalt negative space on left | Deep cobalt left -> fiery gold/cyan starburst right | Calm dark-cobalt left 48% for bold title & CTA |
| **Modal Ambient Backdrop** | Soft shallow-depth-of-field blurred stadium lights, distant arena stands bokeh, subtle grass-pitch glow at bottom strip | Luminous twilight sapphire + stadium white/cyan bokeh + subtle gold flare | Soft blurred low-detail center (`alpha 56%`) |

### 3.3. Mandatory Raw-Art Quality Gate (Before Compositing!)
**ALWAYS open every generated raw `.jpg`/`.png` with `read_file` BEFORE running `glass_compositor_kit.py`!**
Reject and regenerate immediately if ANY of these appear:
- Straight border lines, box corners, or fake wireframe rectangles baked near the image edges (common on "Settings/Tech" prompts — happened on `bg_settings_raw_v2` and was caught & rejected immediately!).
- Gibberish AI text, watermarks, fake logos, or accidental mini-icons/buttons.
- High-contrast dark/busy blobs dead-center where cards or text need to sit.
- Muddy grey/brown desaturated fog instead of clean luminous color.
