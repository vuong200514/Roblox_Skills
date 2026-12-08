# 03 — Razor-Sharp Geometry, 4× SSAA Retina Decomposition, Typography Depth & Hard-Won Roblox UI Traps

> **Purpose:** Every visual blemish that separates an "almost good" UI from an **indistinguishable-from-concept AAA UI** lives in edge sharpness, chamfer precision, optical depth, font rendering, and live QA discipline. This guide documents the exact engineering laws and real production bugs solved during GoalBreak V2 -> V3.

---

## Law 1 — Defeating Roblox's `1024px` Texture Auto-Downscale Blur (`Retina Corner Split`)

### The Problem
Roblox Studio **automatically downscales any uploaded image whose longest axis exceeds `1024 px`**.
If you draw your outer corner wings, bevels, and glowing trims onto a single full-panel ornament overlay (`1180×680` or `2048×1180`):
1. Roblox squashes it down to `1024×590` on upload.
2. When stretched across a `1920×1080` or `2560×1440` monitor, every corner bevel scales up **`~1.8×–2.3×`**, causing soft blurry corners, jagged glows, and fuzzy gold trim!

### The Solution (2-Part Architecture)
1. **Main Translucent Background Panel:** Render at `2× SSAA` (`2048×1180`) and LANCZOS-downscale to **exact `1024×590`** before upload -> **0% Roblox downscale loss!**
2. **4 Dedicated Retina Corner Overlays (`512px`, `4× SSAA`):**
   Split the 4 asymmetric outer corners into 4 separate PNG assets, each covering ONLY its corner fraction of the `1180×680` chassis:
   - `CornerTL` (`512×295`, rendered at `2048×1180` = **4× SSAA**): placed at `Position (0, 0)`, `Size Scale(0.30, 0.30)` -> maps to `x = 0..354, y = 0..204` in `1180×680` ref space!
   - `CornerTR` (`512×295`, 4× SSAA): `Position Scale(0.70, 0)`, `Size Scale(0.30, 0.30)` -> maps to `x = 826..1180, y = 0..204`.
   - `CornerBL` (`512×275`, 4× SSAA): `Position Scale(0, 0.70)`, `Size Scale(0.322, 0.30)` -> maps to `x = 0..380, y = 476..680`.
   - `CornerBR` (`512×275`, 4× SSAA): `Position Scale(0.678, 0.70)`, `Size Scale(0.322, 0.30)` -> maps to `x = 800..1180, y = 476..680`.
   - **Result:** Each corner delivers `512 / 0.30 ≈ 1,706 px` equivalent panel width = **true ~2× Retina razor-sharp Bezier curves & specular highlights on 1080p–1440p screens!**
   - Attach them cleanly to ANY modal (`AngularPanel`, `LobbyHud`, `StatsHud`, `ClashHud`, `AdminPanel`) via one shared helper: `AngularPanel.attachRetinaCorners(parent, zIndex)`.

---

## Law 2 — Controlled Asymmetric Geometry & Integrated Structural Trim (Zero Floating Stickers!)

### Real Production Defects Caught at 200% Zoom (and How They Were Fixed)
1. **Defect: Flat blue protruding spike + stray green shard on Top-Left corner.**
   - *Cause:* Linear 4-point polygon sticking horizontally off the straight side edge.
   - *Fix:* Replaced with a **dual Cubic Bezier aerodynamic wave** (`cubic_bezier(pt(4,152), pt(3,52), pt(22,8), pt(124,6), steps=30)`) hugging the exact chassis prow curve (`tl_curve`), layered with an inner translucent aqua-white crystalline ribbon, radial specular glint, and white+cyan glowing outer arc.
2. **Defect: Floating yellow trapezoid above Top-Right edge + flat blue bar beside Close Hex.**
   - *Cause:* Decorative polygons placed with arbitrary offsets disconnected from the chassis outline.
   - *Fix:* Mapped trim vertices **directly onto the exact chassis shoulder coordinates** (`(860,44) -> (890,18) -> (994,18)` for the flush champagne-gold bevel; `(1062,18) -> (1136,18) -> (1167,47) -> (1167,134)` for the wrapped sapphire-crystal prism). Zero floating gaps!
3. **Defect: Gold coin clipped the left edge of the slanted Currency Pill.**
   - *Cause:* Coin positioned at `x = 6` inside a pill whose slanted left inner boundary starts around `x = 22`.
   - *Fix:* Centered Gold Coin cleanly at `x = 22` (`30×30px`, `AnchorPoint (0, 0.5)`) inside a wider 4× SSAA slanted crystal pill (`460×130`), paired with italic `TitilliumWeb ExtraBold` (`NumericExtra`) + `LightEtch`.
4. **Defect: Blurry, crooked cyan/gold chamfer on Bottom-Right of `PlayerShowcase` + dark square corner poking out behind it.**
   - *Cause:* (a) `stageClip` had an opaque dark `BackgroundColor3` with `UICorner` whose 90° corner leaked past the 45° chamfer; (b) chamfer stroke was drawn hand-approximated instead of parallel to the polygon.
   - *Fix:* See **Law 3** below! Both `br_gold` and `br_cyan` strips are mathematically offset parallel to `(542,768 -> 484,824)` at `3× SSAA`, plus a razor pure-white specular ridge on top.

---

## Law 3 — Pixel-Locked 1:1 Chamfer Masking (Eliminating Dark Square Corner Bleed Forever)

Whenever a container has a **45° chamfer, angled cutaway, or multi-vertex polygon border** (e.g., `PlayerShowcase`, `HeroBanner`, `GeodesicCard`):
- **NEVER** rely on `UICorner` + opaque `Frame.BackgroundColor3` inside a chamfered `ImageLabel` border! `UICorner` creates circular arcs, NOT 45° chamfers, so a dark right-angle triangle WILL poke outside the angled border!
- **THE EXACT FIX:**
  1. Generate **both** the background sprite (`StadiumBg`) AND the armored border sprite (`FrameOverlay`) from the **exact same `player_showcase_polygon(w, h)` function** at the same aspect ratio (`560×840`).
  2. Mount `StadiumBg` directly on `root` (`Size = Scale(1, 1)`, `ZIndex = 1`, `ScaleType = Stretch`) and `FrameOverlay` directly on `root` (`Size = Scale(1, 1)`, `ZIndex = 20`, `ScaleType = Stretch`).
  3. Set the inner clipping container `stageClip.BackgroundTransparency = 1` (100% transparent!) and inset it cleanly inside the bevel (`Position = Scale(0.052, 0.044)`, `Size = Scale(0.896, 0.912)`, `ClipsDescendants = true`).
  4. Keep all inner child panels (Profile Card, Equipped Bar, Quick-Slot Hexes) safely inset from chamfer corners so nothing clips or pokes out.

---

## Law 4 — High-DPI 4× SSAA Standards for Every UI Component

Never render small curved/angled UI sprites at `1×` or `2×` — slanted diagonal lines and hexagon rims alias noticeably without **4× Supersampling (`S = 4`) + LANCZOS downscaling**:

| Component Sprite | Export Size | Render Canvas (`4× SSAA`) | Key Visual Craft Details |
| :--- | :--- | :--- | :--- |
| **Sports Tabs (`Inactive` / `Active`)** | `512 × 136` | `2048 × 544` | Slanted double-chamfered parallelogram (`slant=46, ch=14`); inactive = frosted white-blue glass + diagonal sheen + 4 tiny jewel micro-accents; active = electric cobalt fill + translucent internal cyan shards + razor white wire + metallic champion-gold TR & BL corner armor |
| **Bottom Wing Dock Tabs** | `512 × 128` | `2048 × 512` | Same slanted sports DNA; active tab pops upward `-4px` with outer cobalt aura |
| **Geodesic Item Card (`DomeShell` + `FlankWings` + `ContactShadow`)** | `512 × 480` | `2048 × 1920` | 10-vertex faceted soccer-dome crown with carved 3D pentagon/hexagon facets, translucent frosted glass (`alpha 228–236`), separate soft elevation `ContactShadow`, and modular colored metallic flank wings (`emerald`, `volt`, `blaze`, `amber`, `phantom`, `prism`, `steel`) |
| **Currency Pill** | `460 × 130` | `1840 × 520` | Asymmetric slanted frosted pill + glossy upper sweep + tiny cyan speed pip on bottom-right bevel |
| **Close Hex Button** | `192 × 192` | `768 × 768` | Flat-top crystal hexagon + top-left radial specular crescent + inner bevel + pure-white & ice-cyan luminous rim |
| **Header Wing** | `680 × 116` | `2720 × 464` | Slanted aerodynamic ribbon + far-left glowing cyan/blue speed wedge + diagonal translucent sky-blue facet behind page title |
| **Retina Corners (`TL/TR/BL/BR`)** | `512×295` / `512×275` | `2048×1180` / `2048×1100` | Smooth `cubic_bezier` aero sweeps + flush chamfered gold/cyan trims, mapped strictly to chassis coordinates |

---

## Law 5 — Typography Hierarchy & Optical Text Depth (`DarkDrop` / `LightEtch` / `GlowRim`)

Thick black outlines (`UIStroke.Thickness = 2.5–4`) belong to chunky cartoon simulator UI (`StudUI`), **NOT** AAA crystal-glass sports/esports UI!
For AAA crystal-glass UI, use **razor-subtle optical text depth** via a single shared helper (`Typography.applyTextDepth`):

```luau
-- Strictly ApplyStrokeMode.Contextual + LineJoinMode.Round:
-- 1. "DarkDrop" (White/Gold/Light text on Electric Blue, Deep Navy, Green, or Artwork):
--    Color = Color3.fromRGB(6, 22, 68), Thickness = 1.4, Transparency = 0.56
-- 2. "LightEtch" (Deep Navy text on bright Ice-White / Frosted Glass):
--    Color = Color3.fromRGB(255, 255, 255), Thickness = 1.2, Transparency = 0.42
-- 3. "GlowRim" (Holographic / Energy Cyan callouts):
--    Color = ColorTokens.EnergyCyan, Thickness = 1.3, Transparency = 0.52
```

- **Why `LightEtch` works wonders on frosted glass:** Adding a `1.2px`, `42%` transparent pure-white halo behind Deep Navy text (`#10254E`) etched on top of translucent real artwork gives crisp editorial separation even when colorful stadium light beams pass directly behind the letters!
- **Always attach `UITextSizeConstraint`** (`MinTextSize` / `MaxTextSize`) to every label so responsive scaling never collapses small text into illegible pixels or blows up headlines.

---

## Law 6 — Anti-Tofu Glyph Rule (Roblox Font Unicode Trap)

**HARD-WON BUG CAUGHT IN LIVE QA:**
Roblox's `Montserrat` and `TitilliumWeb` font families **DO NOT contain Unicode pictographs or emojis** (`✦`, `👕`, `⚽`, `★`, `⚡`, `🔥`, `🏆`). Assigning any of those to a `TextLabel.Text` renders ugly white **`▯` tofu boxes** in live Play Solo!

### Strict Rule
1. **NEVER** use Unicode symbols/emojis as icons or placeholder artwork in `Montserrat`/`TitilliumWeb` labels!
2. **ALWAYS** render category emblems, shop placeholders, currency coins, shopping carts, checkmarks, lightning bolts, and arrows using **uploaded tintable white-vector PNG `ImageLabel`s** (`AssetRegistry.Icons.*` or `AssetRegistry.categoryIcon(category)`) tinted cleanly via `ImageColor3`.
3. Only use `TextLabel` symbols for verified pure **ASCII** strings (e.g., text emotes like `"GG!"`, `"ACE #1"`, `"FIRE!"`, `"VIP"`).

---

## Law 7 — Modal Layer Occlusion & Targeted Motion Discipline

1. **Central `ModalLayer.luau`:**
   - Every full-screen menu calls `ModalLayer.setOpen(screenId, isOpen)`.
   - When the first modal opens: snapshot the exact `Enabled` boolean of every non-protected `ScreenGui` (`DisplayOrder <= 45`) and set `Enabled = false`, fade in `Lighting.BlurEffect` + `Veil` (`0.78`) + `ModalAmbient` artwork (`0.18`).
   - When the last modal closes: fade out ambient backdrop & restore every `ScreenGui`'s exact saved `Enabled` state (`0` stuck HUDs, `0` text bleed!).
2. **Targeted Micro-Motion (`MotionTokens.luau`):**
   - `Open`: `0.22s Quart.Out` | `Close`: `0.15s Quad.In`
   - `TabHover`: `0.10s Quad.Out` (`1.028×`) | `TabSwipe`: `0.18s Quart.Out`
   - `CardHover`: `0.12s Quad.Out` (`1.03×` scale + gentle lift) | `CardPress`: `0.975×`
   - `Equip`: `0.25s Quart.Out` + single directional `EnergySweep` across card + `Back.Out` check-hex pop
   - `MythicShimmer`: Periodic sweep every `2.9s` (`0.65s` travel) ONLY while the panel is visible (immediately disconnect/pause when closed — **0 idle loops when hidden!**)
   - Respect `ReducedMotion` preference everywhere (snap immediately with zero sweeps/blurs).

---

## Law 8 — Mandatory 15-Point Live Play-Solo Visual QA & Close-Up Blemish Hunt

**NEVER declare a UI complete from code or Python mockups alone!** Always boot live Play Solo in Roblox Studio and inspect screenshots via `read_file`:

1. **Zero Console Errors:** Check `get_console_output` — 0 Luau syntax/runtime errors, 0 missing asset warnings.
2. **Open Every Major Screen:** Inventory, Shop, Settings, Lobby/Party Modal, HUD (and Match/Stats/Admin if applicable).
3. **Click Every Sub-Tab:** Verify every tab (`Styles`, `Jerseys`, `Balls`, `Emotes`, `Goal effects`, `Trails`, `Passes`, etc.) renders crisp art/icons with **zero `▯` tofu boxes**.
4. **200% Corner Zoom Audit (All 4 Panel Corners):** Verify zero blurry pixels, zero floating disconnected stickers, zero misaligned trims, zero clipped shadows.
5. **Showcase Chamfer Zoom Audit:** Verify **0 dark square pixels** leaking past the 45° bottom-right / bottom-left / top-left chamfers.
6. **Optical Translucency Check:** Confirm live blurred 3D Roblox world visibly breathes softly through the `ModalAmbient` center and translucent chassis glass edges while core text remains 100% razor-legible.
7. **Header & Pill Alignment Audit:** Confirm Brand Logo, Page Title, Currency Coin inside Pill (not clipping left bevel!), Gold Amount (`TitilliumWeb Italic`), and Close Hex sit on clean visual axes.
8. **Player Display Banner Centering:** Verify `// Player Display` text sits vertically centered inside the slanted top-left blue banner (not sagging 3–4px low).
9. **Corner Decoration Tuck:** Verify decorative football/emblems sit cleanly tucked inside chamfer arcs without overlapping cards or buttons.
10. **Bottom Dock Clearance:** Verify the main panel clears the floating Bottom Wing Dock cleanly without overlap.
11. **Zero Background HUD Bleed:** Verify gameplay/lobby text, keybind hints, and debug overlays are 100% suppressed behind open modals and cleanly restored when closed.
12. **Interactive State Verification:** Verify Active Tab vs Inactive Tab contrast, Equipped Emerald Ribbon + Checkmark Hex vs `In shop` Ice Pill, and Item Preview panel updates on click.
13. **Studio-Divergent Script Safety:** Never wholesale-overwrite Studio-only/divergent scripts (`Bootstrap`, `SkillHud`, `AdminPanel`, etc.) — always use surgical `multi_edit`.
14. **Responsive Check:** Confirm `UIScale` keeps panels cleanly centered without clipping off-screen.
15. **Clean Studio Return:** Always return Studio to `Edit` mode after agent-initiated Play Solo QA, and never call `save_place` without explicit Owner approval.
