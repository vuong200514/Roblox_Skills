# 03 — Lighting, Atmosphere, PostFX & Weather FX Manual

> **Lighting Is 50% of Visual Polish:** Even AAA 3D meshes and particles look flat under default gray lighting or washed out under uncalibrated Bloom. Treat `Lighting`, `Atmosphere`, PostFX, and Weather as a single cohesive shader pipeline.

---

## 1. Roblox `Lighting` & `Atmosphere` Calibration

### Core Lighting Architecture
- **`Lighting.Technology`:** Use `Enum.Technology.Future` (for crisp per-pixel specular highlights & local combat `PointLight` shadows on hero arenas) or `Enum.Technology.ShadowMap` (when targeting high-player-count low-end mobile rooms).
- **Never Crush Shadows to Pure Black (`#000000`):** Set `Ambient` and `OutdoorAmbient` to tinted shadow colors (cool slate-blue for daylight, deep teal/violet for night/underwater, warm ember-umber for volcanic arenas) so shaded forms retain rich 3D depth!
- **`EnvironmentDiffuseScale` & `EnvironmentSpecularScale`:** Keep `0.6–1.0` for PBR `SurfaceAppearance` metallic/roughness response (without environment reflection, metallic gold/steel turns dead black!).
- **Calibrated `Atmosphere` (Replaces Legacy `FogStart`/`FogEnd`):**
  - `Density` (`0.22–0.48` daylight open world; `0.45–0.72` deep ocean/cavern/storm)
  - `Offset` (`0.0–0.25` controls where horizon mist begins)
  - `Color` (mid-distance air tint) vs `Decay` (far horizon absorption color — contrasting `Color` and `Decay` gives breathtaking aerial perspective!)
  - `Glare` (`0.15–0.45`) & `Haze` (`0.8–2.2` for sunlit atmospheric bloom around horizon).

### Post-Processing Stack Discipline (`Lighting` Children)
| PostFX | Safe Production Ranges | Common Trap to Avoid |
| :--- | :--- | :--- |
| **`BloomEffect`** | `Threshold = 1.45–1.65`, `Intensity = 0.35–0.75`, `Size = 18–28` | Threshold `< 1.0` turns every bright white/tan surface into a blurry glowing mess! |
| **`ColorCorrectionEffect`** | `Brightness ∈ [-0.04, 0.06]`, `Contrast ∈ [0.04, 0.14]`, `Saturation ∈ [0.05, 0.18]` | Over-cranking `Contrast > 0.25` crushes darks and clips highlights! |
| **`SunRaysEffect`** | `Intensity = 0.04–0.12`, `Spread = 0.45–0.75` | `Intensity > 0.25` washes out outdoor HUD readability. |
| **`DepthOfFieldEffect`** | Subtle far blur ONLY (`FarIntensity <= 0.15`, `FocusDistance >= 80`) or modal/menu blur | Strong gameplay `NearIntensity` causes eye strain and hides incoming projectiles! |

---

## 2. Dynamic Combat Lighting (`PointLight` / `SpotLight` Pooling)

1. **Shadow Budget Law:** Set `PointLight.Shadows = false` on fast combat flashes, impacts, and projectiles! Reserve `Shadows = true` strictly for 1–3 key environmental hero lights (shadow-casting dynamic lights are the #1 GPU stall in `Future` lighting!).
2. **Smooth Quad-Out Light Decay:** Every hit flash or muzzle blast `PointLight` should decay smoothly to `Brightness = 0` over `0.12–0.28s` (`EmitVFX.luau` automatically eases `PointLight` brightness via `Quad Out` on the unified hitstop clock!).
3. **Max Simultaneous Combat Lights:** Cap active dynamic VFX `PointLight`s to `<= 8–12` nearby (prioritize `LocalPlayer` and closest impacts; skip beyond `> 120` studs).

---

## 3. Environment Lighting Presets & Smooth Zone Transitions

Use [`templates/luau/LightingAndAtmospherePreset.luau`](../templates/luau/LightingAndAtmospherePreset.luau) to smoothly tween `Lighting`, `Atmosphere`, `Bloom`, and `ColorCorrection` over `1.2–2.0s` when transitioning between zones (e.g. Daylight Stadium -> Golden Sunset -> Neon Night Arena -> Deep Underwater -> Boss Enrage Domain) with **zero harsh visual snaps**!

---

## 4. Weather FX & Blender Look-Dev Integration
- See [`references/blender-time-of-day/`](blender-time-of-day/) (`light-values.md`, `fog-volumetrics.md`, `night-and-moods.md`) and [`references/blender-weather-fx/`](blender-weather-fx/) (`weather-values.md`, `realtime-engines.md`) for exact Kelvin color temperatures, sun elevation angles, storm lightning ramps, precipitation densities, and wet-roughness surface modifiers!
- **Zero Motion-Sickness Camera Rule:** Never roll or sway `CurrentCamera` during weather gusts or player movement (`maxCamRollDeg = 0.000°`); express wind and storms with `VelocityParallel` rain/ember streaks, cloth/foliage sway, and distant lightning `ColorCorrection` flashes!
