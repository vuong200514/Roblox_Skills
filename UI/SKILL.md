---
name: roblox-ui-hud
description: >-
  Complete stylized & AAA Crystal-Glass Roblox UI/HUD production suite:
  AAA real-artwork optical translucent backgrounds (EDT edge-to-core alpha,
  AI prompt blueprint & multi-screen compositing), 4x SSAA Retina corner
  decomposition (defeating 1024px blur), pixel-locked chamfered showcases,
  broadcast typography depth & Anti-Tofu rules, StudUI + StudMotion Luau kit,
  42KB verified icon catalog (CheckUIIcons), headless PNG mockup -> rbxmx ->
  Luau generator, AI icon cutout/Open-Cloud upload & wiring QA, CoreUISafeInsets
  responsive mobile/desktop/gamepad layouts, 120-FPS dirty-checked updates &
  pooled ViewportFrame grids.
---

# Master Stylized & AAA Crystal-Glass Roblox UI, HUD & Icon Suite (`roblox-ui-hud`)

A complete, standalone, Paid-SaaS-Free Roblox UI/HUD production package supporting **TWO complete visual tiers**:
1. **AAA Crystal-Glass / Futuristic Broadcast UI (`crystal-glass-aaa/`)** — Sculpted asymmetric silhouettes, bespoke per-screen real-artwork translucent frosted-glass backgrounds, 4× SSAA 512px Retina corners, pixel-locked chamfered 3D character showcases, faceted geodesic item cards, optical text depth (`DarkDrop`/`LightEtch`/`GlowRim`), `ModalLayer` HUD occlusion, and live 200% close-up Studio QA.
2. **Chunky Stylized Simulator UI (`stud-ui-clean-roblox/` + `syphodev-roblox-ui/`)** — Tactile `StudUI` + `StudMotion` kit, 42 KB verified Roblox icon catalog (`CheckUIIcons`), headless PNG-mockup + `.rbxmx` + Luau builder, AI icon cutout/upload & automated wiring/dead-label QA gates.

---

## Progressive-Disclosure Index (Load Only What You Need)

| Topic / Need | Reference / Script / Template |
| :--- | :--- |
| **AAA Crystal-Glass Mindset, 10-Dim Concept Audit & 7-Phase Pipeline** | [`references/crystal-glass-aaa/01-design-thinking-and-architecture.md`](references/crystal-glass-aaa/01-design-thinking-and-architecture.md) |
| **Bespoke Real-Artwork Translucent Backgrounds (5 Archetypes, Optical Alpha Math & AI Prompts)** | [`references/crystal-glass-aaa/02-bespoke-translucent-backgrounds-guide.md`](references/crystal-glass-aaa/02-bespoke-translucent-backgrounds-guide.md) |
| **4× SSAA Retina Corners, Pixel-Locked Chamfers, Text Depth, Anti-Tofu & 15-Point Live QA** | [`references/crystal-glass-aaa/03-geometry-ssaa-and-hard-won-bugs.md`](references/crystal-glass-aaa/03-geometry-ssaa-and-hard-won-bugs.md) |
| **Reusable 4× SSAA Glass Compositor & Sprite Engine (CLI + Library + QA Contact Sheet)** | [`scripts/crystal-glass-aaa/glass_compositor_kit.py`](scripts/crystal-glass-aaa/glass_compositor_kit.py) |
| **AAA `--!strict` Luau DesignSystem & Components (`ColorTokens`, `Typography`, `MotionTokens`, `ModalLayer`, `AssetRegistry`, `AngularPanel`)** | [`templates/crystal-glass-aaa/src/`](templates/crystal-glass-aaa/src/) |
| **Live Studio AAA Crystal-Glass Visual Proof (6 Verified Benchmarks)** | [`assets/crystal-glass-aaa/references/`](assets/crystal-glass-aaa/references/) |
| **Stud UI Visual Tokens, Components, Archetypes & Motion** | [`references/stud-ui-clean-roblox/design-tokens.md`](references/stud-ui-clean-roblox/design-tokens.md), [`components.md`](references/stud-ui-clean-roblox/components.md), [`layouts-and-archetypes.md`](references/stud-ui-clean-roblox/layouts-and-archetypes.md), [`motion-and-sound.md`](references/stud-ui-clean-roblox/motion-and-sound.md), [`checklist.md`](references/stud-ui-clean-roblox/checklist.md) |
| **Verified Icon Catalog & Asset Specs (`CheckUIIcons` + 42 KB Catalog)** | [`references/stud-ui-clean-roblox/icon-catalog.md`](references/stud-ui-clean-roblox/icon-catalog.md), [`icons-and-assets.md`](references/stud-ui-clean-roblox/icons-and-assets.md), [`templates/stud-ui-clean-roblox/src/CheckUIIcons.luau`](templates/stud-ui-clean-roblox/src/CheckUIIcons.luau) |
| **Production Stud UI Luau Kit & Examples** | [`templates/stud-ui-clean-roblox/src/StudUI.luau`](templates/stud-ui-clean-roblox/src/StudUI.luau), [`StudMotion.luau`](templates/stud-ui-clean-roblox/src/StudMotion.luau), [`templates/stud-ui-clean-roblox/examples/`](templates/stud-ui-clean-roblox/examples/) (`01_ShopWindow` .. `06_MenuController`) |
| **Headless UI Spec -> PNG Mockup + `.rbxmx` + Luau Pipeline** | [`scripts/syphodev-roblox-ui/ui_build.py`](scripts/syphodev-roblox-ui/ui_build.py), [`ui_kit.py`](scripts/syphodev-roblox-ui/ui_kit.py), [`references/syphodev-roblox-ui/ui-recipes.md`](references/syphodev-roblox-ui/ui-recipes.md), [`theme.json`](references/syphodev-roblox-ui/theme.json), [`UIController.client.lua`](references/syphodev-roblox-ui/UIController.client.lua) |
| **Custom Icon Generation, Alpha Cutout, Glyphs, Patterns & Open Cloud Upload** | [`scripts/syphodev-roblox-ui/gen_icon_bank.py`](scripts/syphodev-roblox-ui/gen_icon_bank.py), [`icon_cutout.py`](scripts/syphodev-roblox-ui/icon_cutout.py), [`glyphs.py`](scripts/syphodev-roblox-ui/glyphs.py), [`patterns.py`](scripts/syphodev-roblox-ui/patterns.py), [`upload_icons.py`](scripts/syphodev-roblox-ui/upload_icons.py) |
| **Automated UI, Dead-Label, Name-Contract & Icon-Wiring QA Gates** | [`scripts/syphodev-roblox-ui/verify_ui.py`](scripts/syphodev-roblox-ui/verify_ui.py), [`verify_labels.py`](scripts/syphodev-roblox-ui/verify_labels.py), [`verify_name_contract.py`](scripts/syphodev-roblox-ui/verify_name_contract.py), [`verify_icon_wiring.py`](scripts/syphodev-roblox-ui/verify_icon_wiring.py) |
| **Reference Visual Screenshots (14 StudUI Targets)** | [`assets/stud-ui-clean-roblox/screenshots/`](assets/stud-ui-clean-roblox/screenshots/) |
| **Full Consolidated UI/HUD Craft Manual** | [`references/CONSOLIDATED_CRAFT_MANUAL.md`](references/CONSOLIDATED_CRAFT_MANUAL.md) |

---

## 1. AAA Crystal-Glass & Real-Artwork Translucent UI Laws

1. **Single-Source Silhouette Math + Controlled Asymmetry:**
   - Never copy high-craft concepts with flat rectangles + uniform `UICorner` + continuous neon `UIStroke`. Define ONE normalized silhouette polygon function (with `cubic_bezier` aero sweeps, staggered left/right speed notches, recessed top valley & bottom dock arch) shared identically by the background mask, inner bevel, glowing rim, and corner trims — **zero floating sticker decorations**.
2. **Bespoke Per-Screen Real-Artwork Translucent Glass (`1024×590` Lossless):**
   - Generate an **individually art-directed real artwork** for each screen (`Inventory`, `Shop`, `Settings`, `Lobby`, `Stats`, `ModalAmbient`, `ShowcaseStage`, `ShopHeroBanner`) with strict negative prompts (**NO UI borders, NO straight divider lines, NO text/icons**). Visually inspect every raw image BEFORE compositing!
   - Composite via `scipy.ndimage.distance_transform_edt` optical translucency: **`88–94%` opaque frosted core** behind cards/text tapering smoothly to **`68–75%` luminous crystal edges** + dual elevation drop shadows + diagonal specular sheen + inner bevel (`glass_compositor_kit.py`).
   - Pair full-screen modals with `ModalLayer.luau` (suppresses non-protected HUDs `DisplayOrder <= 45`, restores exact prior `Enabled` states on close, renders `Lighting.BlurEffect` + soft cobalt veil `0.78` + radial translucent `ModalAmbient` bokeh `0.18`).
3. **Defeating Roblox `1024px` Blur (`Retina Corner Decomposition` + `4× SSAA`):**
   - Never stretch one full-panel ornament image across 1080p–1440p screens! Export panel backgrounds at exact `1024×590` (0 Roblox downscale blur) AND split the 4 outer corners (`TL/TR/BL/BR`) into 4 dedicated **`512px`, 4× SSAA** overlays (`Scale(0.30, 0.30)` -> effective ~2× Retina sharpness), mounted via `AngularPanel.attachRetinaCorners(parent, zIndex)`.
   - Render all small curved/slanted sprites (Tabs `512×136`, Geodesic Cards `512×480`, Currency Pill `460×130`, Close Hex `192×192`, Header Wing `680×116`) at **`4× SSAA` + LANCZOS downscale** and verify via `_qa_sheet.jpg` over checkerboard + dark backdrop BEFORE upload.
4. **Pixel-Locked 1:1 Chamfer Masking (Zero Dark Square Bleed):**
   - Never put an opaque `Frame` + `UICorner` behind a 45° chamfered border! Generate both `StageBg` and `FrameOverlay` from the exact same polygon (`player_showcase_polygon`), mount both at `Scale(1, 1)` directly on `root`, and keep inner `StageClip.BackgroundTransparency = 1` cleanly inset (`0.052, 0.044`).
5. **Typography Depth & Anti-Tofu Law:**
   - Apply subtle optical contours via `Typography.applyTextDepth()` (`DarkDrop` `1.4px / 0.56` on vibrant/dark fills, `LightEtch` `1.2px / 0.42` white halo for dark ink on frosted glass, `GlowRim` for cyan callouts) + `UITextSizeConstraint`.
   - **Anti-Tofu:** Roblox `Montserrat` and `TitilliumWeb` DO NOT contain Unicode symbols/emojis (`✦`, `👕`, `⚽`, `★`) — they render as `▯` tofu boxes! ALWAYS use uploaded tintable white-vector `ImageLabel`s for icons and restrict text badges to verified ASCII.
6. **Mandatory Live Play-Solo 200% Close-Up QA:**
   - Open every screen AND every sub-tab in Play Solo, capture screenshots, audit all 4 corners, showcase chamfers, coin/pill padding, banner title centering, zero tofu boxes, zero HUD bleed, and zero console errors, then return Studio to `Edit` mode.

---

## 2. Layout Discipline, Safe Areas & Tactile Craft (`StudUI` + Universal HUD)

1. **Viewport-First HUD Clarity:**
   - Keep the center gameplay viewport clean (zero giant permanent watermarks blocking action).
   - Align rail buttons in strict `UIListLayout` columns/rows so sibling controls share exact pixel axes (`AbsolutePosition.X`/`Y`).
2. **True Top-Right Corner Placement (`CoreUISafeInsets` Compensation):**
   - On `ScreenGui` with `ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets`, Roblox shifts `Y = 0` down by `GuiService:GetGuiInset().Y` (`~58 px`). Subtract `topInsetY` (`UDim2.new(1, -12, 0, -topInsetY + 8)`) when placing corner buttons flush with the physical top-right screen edge.
3. **Cross-Platform Touch, Scaling & Gamepad Support:**
   - **Touch Thumb Zones:** Keep bottom-right action pills clear of the mobile Jump/Thumbstick zone (`jumpClearX >= 112`). Minimum touch target **`44×44 px`** (`72×72 px` for primary combat/action buttons).
   - **Responsive `UIScale`:** Scale HUD docks with `math.clamp(math.min(canvas.X / 1280, canvas.Y / 720), 0.56, 1.08)` (or `0.42–1.45` on `1180×680` modal shells) so `844×390` phones and `2560×1440` monitors remain crisp and overlap-free.
   - **Gamepad / Console Focus:** Keep modal close buttons & cards `Selectable = true` with clean `GuiService.SelectedObject` focus handoff on modal open/close.
4. **Chunky High-Craft Tactile Polish (`StudUI` + `StudMotion`):**
   - Beveled 3D lip (`Face` frame `4 px` shorter than dark base), crisp `UIStroke` (`ApplyStrokeMode.Border`), vertical `UIGradient`, heavy legible typography (`Fredoka` / `Montserrat` / `GothamBlack`) with dark stroke contrast, bouncy spring open/close transitions, and rarity-escalating suspense animations for rewards/unlocks.

---

## 3. Icon & Headless Mockup Pipeline Rules (`syphodev-roblox-ui` + `CheckUIIcons`)

1. **Reuse Verified Icons First — Generate Custom Icons Cleanly When Needed:**
   - Check [`icon-catalog.md`](references/stud-ui-clean-roblox/icon-catalog.md) and [`CheckUIIcons.luau`](templates/stud-ui-clean-roblox/src/CheckUIIcons.luau) first for crisp built-in icons.
   - For bespoke game icons, run `gen_icon_bank.py` / `gen_icons_cf.py` -> clean transparent matting with `icon_cutout.py` -> batch upload via `upload_icons.py` -> audit every UI reference with `verify_icon_wiring.py` (zero broken `rbxassetid://0` or unuploaded paths).
2. **One Spec -> Mockup PNG + `.rbxmx` + Luau (`verify_ui.py` & `verify_labels.py`):**
   - Author every placeholder label as an impossible sentinel string the live game can never emit, then gate builds with `verify_ui.py` (overlap/clipping/margin audit), `verify_name_contract.py`, and `verify_labels.py` (zero dead labels left un-bound in runtime controllers).

---

## 4. Zero-Idle-Polling 120-FPS UI Performance Laws

1. **Integer & Bucket Dirty-Checking (Zero Per-Frame HarfBuzz Thrash):**
   - NEVER assign `TextLabel.Text = string.format(...)` unconditionally inside `RenderStepped`!
   - Compare raw integers (`hpInt ~= lastHpInt`) or quantized buckets (`math.ceil(remCd * 10) ~= lastCdTenths`, `math.floor(chargeRatio * 20) ~= lastChargeBucket`) **BEFORE** formatting strings so **0 strings allocate and 0 HarfBuzz text-shaping passes run on idle 120Hz frames**.
2. **Pooled Scrolling Grids & Deferred `ViewportFrame` Mounting:**
   - Reuse card instances inside pooled `ScrollingFrame`s and mount at most `<= 4` visible 3D `ViewportFrame` models per `0.03s` tick so opening 100+ item inventories causes zero frame stutter.
   - Never move parts inside a `ViewportFrame` every frame — orbit `ViewportFrame.CurrentCamera` (`CFrame.lookAt`) instead (`0` geometry re-tessellation!), and only while visible!
   - Never write PluginSecurity-only properties (`MeshPart.RenderFidelity`, `MeshPart.DoubleSided`) from client runtime UI scripts.
