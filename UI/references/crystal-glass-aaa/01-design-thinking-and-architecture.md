# 01 — AAA Crystal-Glass & Futuristic Sports UI: Design Thinking, Audit Mindset & End-to-End Pipeline

> **Purpose:** This manual captures the complete thinking framework, aesthetic diagnosis method, and 7-phase production workflow used to elevate Roblox UI from generic flat frames (`2.9/10`) to AAA console/esports crystal-glass broadcast quality (`9.5+/10`). Every principle is game-agnostic and scales across **Sports, Sci-Fi, Anime Action, RPG, Lobby, Shop, Inventory, Settings, and Match Broadcast HUDs**.

---

## 1. The Mindset Shift: Why Most Roblox UIs Fail

When an AI or developer tries to copy high-craft concept art using standard Roblox `Frame` + `UICorner` + `UIStroke`, the result almost always scores `2/10–3/10` because it copies **surface decoration** instead of **architectural structure**:

| Failure Pattern ("Cheap Roblox UI") | AAA Crystal-Glass Equivalent ("Broadcast Quality") |
| :--- | :--- |
| Giant rectangle with 45° corners or uniform `UICorner`, neon border running continuously around the whole box | **Controlled Asymmetric Sculpted Chassis**: Cubic Bezier aero sweeps, staggered side speed-notches, recessed top broadcast valley, recessed bottom dock arch, thin white/cyan wireframe rim |
| Flat dark grey/black `Frame` (`BackgroundTransparency = 0.25`) behind modals; live HUD text bleeds right through | **Bespoke Real-Artwork Translucent Glass**: Individually art-directed background per screen, distance-mapped optical translucency (`88–94%` core clarity, `68–78%` frosted glass perimeter) + `ModalLayer` HUD occlusion |
| Floating yellow/blue decorative shapes pasted on corners like tape stickers | **Integrated Structural Trim**: Corner armor plates share exact mathematical polygon vertices with the chassis silhouette (`0px` seam gap), split into **4 dedicated 512px 4× SSAA Retina corner overlays** |
| Square dark `ViewportFrame` container leaking 90° triangles past a chamfered border | **Pixel-Locked 1:1 Chamfer Masking**: Backdrop `ImageLabel` and `FrameOverlay` generated from the exact same `polygon(w, h)` function, stacked at `Scale(1, 1)`, with transparent inset `StageClip` |
| Identical rectangular buttons/tabs with exposed grey box backgrounds | **Sculpted Sports Module Tabs**: Slanted double-chamfered parallelograms (`4× SSAA`), frosted glass inactive state with micro-accents, luminous cobalt + white wire + metallic gold corner armor active state, single directional energy sweep on switch |
| Uniformly heavy/bold text everywhere, thick muddy black strokes, emoji `▯` tofu boxes | **Hierarchical Typography + Subtle Optical Text Depth**: Display Italic headers, crisp Sans titles, Tabular Numerics (`TitilliumWeb`), `DarkDrop`/`LightEtch`/`GlowRim` micro-strokes (`1.2–1.4px`), uploaded tintable vector PNG icons (zero Unicode emoji tofu!) |
| Everything glowing/pulsing nonstop at 100% saturation | **60 / 25 / 10 / 5 Color Budget + Targeted Motion**: Calm bright/frosted surfaces (`60%`), brand deep/electric tones (`25%`), crisp energy cyan (`10%`), gold/blaze focal accents (`5%`). Motion happens ONLY on interaction (`Open`, `Hover`, `Switch`, `Equip`, periodic `2.9s` Mythic shimmer). |

---

## 2. The 10-Dimension Concept Audit Rubric (Run Before Touching Code)

Before writing a single line of Python or Luau, audit the target reference (or current game UI) across all **10 dimensions** and write concrete target specs for each:

1. **Layout & Proportions:** Define one virtual reference canvas (recommended **`1180×680`** for 16:9 widescreen desktop modals, scaled via responsive `UIScale` clamped `0.42–1.45` with bottom dock clearance `Y = -14px`). Reserve explicit zones: Header Wing (`top-left`), Broadcast/Score Valley (`top-center`), Currency + Close Cluster (`top-right`), Hero Stage (`left 30–34%`), Content Grid (`right 64–68%`), Bottom Floating Dock (`bottom-center`).
2. **Silhouette & Controlled Asymmetry:** Never mirror left/right blindly! Offset left vs right speed notches (e.g., left notch lower `y=270..466`, right notch higher `y=178..360`), pair a sweeping curved top-left prow (`cubic_bezier`) with a crisp stepped top-right shoulder, and carve a wider bottom-right speed chamfer against a rounded bottom-left arc.
3. **Color Discipline (`60 / 25 / 10 / 5`):**
   - **60% Surface Canvas:** Ice White (`#F5F9FF`), Cool White (`#DFEBFA`), Ceramic gradients, or (for Dark Tactical themes) Deep Slate Glass (`#0E1A30`–`#182A4A`).
   - **25% Brand Structure:** Deep Navy Ink (`#10254E`), Electric Cobalt (`#1459F5`), Midnight Stage (`#071844`).
   - **10% Energy Accents:** Energy Cyan (`#19CDEF`), Ice Cyan (`#84EEFF`).
   - **5% High-Value Focal Accents:** Sport Gold (`#FFC83D`), Blaze Orange (`#FF6321`), Emerald Equipped (`#12B878`).
4. **3-Plane Spatial Depth (Background -> Midground -> Foreground):**
   - *Plane 1 (Ambient World):* Live 3D Roblox viewport + `Lighting.BlurEffect` + `ModalLayer` translucent bokeh ambient artwork (`alpha 55–88%` radial).
   - *Plane 2 (Glass Chassis):* Bespoke per-screen real-artwork translucent glass shell (`alpha 68–94%` EDT-mapped) + ambient dual-layer drop shadow (`far + near`) + whisper-subtle tiled texture (`ImageTransparency = 0.94`).
   - *Plane 3 (Foreground Modules):* 4× SSAA Retina corners, 3D Hero Showcase, Geodesic Item Cards with contact shadows, slanted tabs, crisp Typography with `DarkDrop`/`LightEtch`.
5. **Typography Hierarchy:** Minimum 4 distinct visual tiers (never 1 uniform weight!):
   - `ScreenTitle` / `SectionHeading`: `Montserrat ExtraBold Italic` (`22–24px`, `LightEtch` on bright glass).
   - `StageHeading` / `TabLabel`: `Montserrat Bold Italic` (`14–15px`).
   - `CardTitle` / `ActionButton`: `Montserrat Bold` (`14–15px`).
   - `Numeric` / Currency / Timers / XP: `TitilliumWeb ExtraBold Italic` or `Bold` (tabular clarity!).
   - `Rarity` / `Micro`: `Montserrat SemiBold/Medium` (`11–12px`) inside tinted pills.
6. **Genre / Theme DNA:** Embed iconic domain geometry organically (e.g., geodesic pentagon/hexagon soccer-ball facets on item cards & subtle tiled background pattern for football; hex armor/circuitry for mecha; rune arches for fantasy) without ever intruding into text or click hitboxes.
7. **Material Contrast (Glass vs Metal vs Energy):**
   - Frosted glass gets soft white top-left inner bevel + cool lower bevel + diagonal translucent specular sheen (`alpha 6–58`).
   - Metallic corner armor gets tight directional gradient (`#FFF498 -> #FCB61A`) + hairline white rim (`1.6px`).
   - Energy states get radial bloom + `1.8–2.4px` pure-white core line over colored Gaussian aura (`sigma 2.5–4.0`).
8. **Hero / Player Display Stage:** Never leave a raw character floating in an empty box. Always build a **5-layer depth stack**:
   1. Pixel-locked real-artwork stage backdrop (`ZIndex 1`) with darkened lower 34% gradient for bottom metadata legibility.
   2. Gently rotating holographic tactical radar (`ZIndex 2`).
   3. Perspective ground energy ring + contact shadow right under boots (`ZIndex 3`).
   4. `ViewportFrame` + `WorldModel` with auto bounding-box camera framing (`FOV 30`, studio 3-point `LightDirection = (-1,-1,-0.5).Unit`, smooth athletic idle/drag-orbit) (`ZIndex 4`).
   5. Pixel-locked 1:1 armored `FrameOverlay` (`ZIndex 20`) + cleanly aligned header banner + quick-slot hex rail + bottom profile/XP/equipped pill.
9. **Item Card Architecture:** Break out of boring square grids! Use a sculpted silhouette (e.g., 10-vertex 3D faceted geodesic dome) composed of separate layered sprites so rarity/style swaps dynamically in Luau with zero extra image bloat:
   - `ContactShadow` (separate soft base shadow)
   - `DomeShell` (translucent frosted faceted glass housing)
   - `FlankWings[rarityOrStyleKey]` (7+ interchangeable metallic/crystalline colored flank armor sprites!)
   - `PedestalRing` (tinted via `ImageColor3` per style/rarity)
   - `ItemVisual` (3D Cycles PNG render or crisp tintable vector icon — never tofu text!)
   - `EquippedCheckHex` (pops in with `Back.Out` elastic tween on equip) + integrated bottom status ribbon (`Equipped` emerald gradient vs `In shop` translucent ice-blue pill).
10. **Zero-Artifact Polish:** Zero corner bleed, zero blurry stretched decals, zero floating trim, zero Unicode tofu boxes, zero HUD bleed, zero console warnings, zero clipped icons inside pills.

---

## 3. The 7-Phase End-to-End Production Workflow

Follow these exact phases in order — **never skip Phase 1 (Shared Silhouette Math) or Phase 7 (Live Close-Up QA)!**

```mermaid
flowchart TD
    P0["Phase 0: Concept Audit & Design Tokens\n(10-Dim Rubric, 60/25/10/5 Colors, Typography, Motion)"]
    P1["Phase 1: Single-Source Silhouette Math\n(Chassis, Showcase, Tab, Card normalized polygons)"]
    P2["Phase 2: Bespoke Real-Artwork Generation\n(1 unique AI art per screen + Ambient + Showcase + Banner\nSTRICT visual inspection: zero baked lines/text)"]
    P3["Phase 3: Optical Translucency Compositing\n(1024px max-dim, EDT edge-to-core alpha, frost oval,\ninner bevel, dual drop shadow, perimeter rim)"]
    P4["Phase 4: 4x SSAA Retina Corners & Component Sprites\n(4x 512px corner wings, 4x SSAA tabs/cards/pills/hex,\nQA contact sheet on checkerboard + dark backdrop)"]
    P5["Phase 5: Batch Upload & AssetRegistry Sync\n(Upload PNGs -> verify IDs -> PreloadAsync list)"]
    P6["Phase 6: Strict Luau DesignSystem & Components\n(ModalLayer occlusion, AngularPanel + attachRetinaCorners,\nPixelLockedShowcase, Typography.applyTextDepth, Anti-Tofu)"]
    P7["Phase 7: Live Play-Solo QA & 200% Close-Up Audit\n(Capture every screen + tab, hunt edge/padding/tofu bugs,\nfix in-place, re-verify, return Studio to Edit)"]

    P0 --> P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> P7
```

### Phase-by-Phase Execution Checklist

- **Phase 0 — Lock Tokens First (`DesignSystem/`):**
  - Author `ColorTokens.luau`, `Typography.luau`, `Spacing.luau`, `MotionTokens.luau` before building any screen so Inventory, Shop, Settings, Lobby, Stats, and Admin Panel inherit 100% identical tokens automatically.
- **Phase 1 — Define Canonical Polygons in Python (`glass_compositor_kit.py`):**
  - Write `asymmetric_chassis_polygon(w, h)` and `player_showcase_polygon(w, h)` in normalized reference coordinates (`1180×680` and `560×840`).
  - **Golden Rule:** Both the translucent background AND its border/corner overlays MUST call the **exact same coordinate math**. Never eyeball corners separately in two functions!
- **Phase 2 — Art-Direct Individual Screen Backgrounds:**
  - Generate **one dedicated raw artwork per major screen** (never recycle one generic wallpaper everywhere!) plus `ModalAmbient`, `ShowcaseStage`, and `ShopHeroBanner`.
  - Use parallel `image-generator` calls with strict composition & negative-prompt rules (detailed in [`02-bespoke-translucent-backgrounds-guide.md`](02-bespoke-translucent-backgrounds-guide.md)).
  - **Inspect every raw image visually via `read_file` before running Python compositing!** Reject any image containing fake UI frames, straight divider lines, text, or busy central clutter.
- **Phase 3 — Optical Glass Compositing (`1024px` Lossless Rule):**
  - Composite raw art into exact `1024×590` (panel) / `1024×576` (ambient) / `560×840` (showcase) / `960×240` (banner) at `2×–3× SSAA`, then LANCZOS-downscale to target resolution so Roblox performs **0 downscaling blur** on upload.
- **Phase 4 — 4× SSAA Retina Corners & Component Kit + Pre-Upload Contact Sheet:**
  - Generate the 4 Retina corners (`512×295` / `512×275`, 4× SSAA), Header Wing (`680×116`), Currency Pill (`460×130`), Close Hex (`192×192`), Tabs (`512×136`), Geodesic Card Shell + Contact Shadow + Flank Wings (`512×480`).
  - Render `_qa_master_sheet.jpg` compositing every translucent PNG over **both a grey/white checkerboard AND a deep arena backdrop** and inspect it visually BEFORE uploading a single asset! Catching an ugly bevel or opaque corner locally costs 10 seconds instead of 29 re-uploads.
- **Phase 5 — Upload & Wire `AssetRegistry.luau`:**
  - Upload verified PNGs to Roblox (`upload_image` / Open Cloud), update `AssetRegistry.luau` (local + Studio), and register every active UI sprite in `ContentProvider:PreloadAsync()` so menus open instantaneously with zero pop-in.
- **Phase 6 — Build / Upgrade Luau Screens Cleanly:**
  - Wire `ModalLayer.setOpen(screenId, visible)` on every full-screen modal so underlying gameplay HUDs auto-hide and restore cleanly.
  - Use `AngularPanel.create({ bgTheme = "..." })` for full menus and `AngularPanel.attachRetinaCorners(frame, zIndex)` on secondary modals (`LobbyHud`, `StatsHud`, `ClashHud`, `AdminPanel`) so **100% of screens share the exact same Retina corner geometry and bespoke translucent background language**.
  - Apply `Typography.applyTextDepth()` on every heading, button label, tab label, currency readout, and badge.
  - Verify **zero Unicode emojis/symbols** are assigned to `Montserrat`/`TitilliumWeb` text labels (always use `AssetRegistry` icon images).
- **Phase 7 — Live Play-Solo Multi-Screen QA & 200% Close-Up Critique:**
  - Start Play Solo, click through **every screen AND every sub-tab** (Inventory Styles/Jerseys/Balls/Emotes/GoalFX/Trails, Shop Featured + every category + Item Preview, Settings, Lobby Modal, HUD), capture screenshots, and inspect EVERY image with `read_file`.
  - Mentally zoom into all 4 corners, the PlayerShowcase bottom-right chamfer, the Currency Pill coin alignment, Close Hex, Header title centering, and every item card glyph.
  - Fix any 1–3px alignment/clipping/tofu flaw immediately in-place, re-capture to confirm `VERIFIED`, then cleanly return Studio to `Edit` mode.

---

## 4. Adapting This System to ANY Game Genre (Not Just Football)

To reuse this exact architecture for a **Fantasy RPG, Sci-Fi Shooter, Anime Battler, or Racing Game**, only swap **4 modular inputs** while keeping 100% of the engineering math:

| Modular Input | Futuristic Football Example | Sci-Fi Mecha Example | High-Fantasy RPG Example |
| :--- | :--- | :--- | :--- |
| **1. Color Palette (`60/25/10/5`)** | Ice White + Electric Blue + Energy Cyan + Sport Gold | Titanium Dark Glass + Gunmetal + Tactical Teal + Warning Amber | Warm Parchment/Alabaster Glass + Royal Indigo + Arcane Violet + Antique Gold |
| **2. Bespoke Raw Artworks** | Bright day/twilight glass football stadiums, turf bokeh, floodlights | Orbital hangar bays, glowing blueprint holo-decks, plasma cores | Sunlit marble citadel arches, astral observatories, glowing runic libraries |
| **3. Chassis & Card Silhouette** | Sweeping aero prow + geodesic soccer dome cards | Hard-chamfered tactical visor chassis + hexagonal reactor cells | Pointed gothic-crystal arch prow + shield-crest faceted gem cards |
| **4. Optical Glass Preset** | Light Frosted Crystal (`alpha 182–238`, frost mix `0.30–0.38`, dark navy ink + `LightEtch`) | Dark Smoked Glass (`alpha 190–242`, dark tint mix `0.35–0.48`, crisp white ink + `DarkDrop`) | Warm Luminous Crystal (`alpha 188–240`, ivory frost mix `0.32–0.40`, espresso/navy ink + `LightEtch`) |
