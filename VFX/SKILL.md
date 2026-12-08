---
name: vfx-particles-trails-lighting
description: >-
  Complete production-grade VFX, ParticleEmitter flipbooks, Trails, Beams,
  3D Cloud MeshPart VFX & luminous ForceField+Neon projectiles, 1.5s hold-charge
  effects, Lighting, Atmosphere, PostFX, Weather FX & Blind VFX Review QA suite
  for Roblox Studio and Blender.
---

# Master VFX, Particles, Trails, 3D Shaders & Lighting Suite (`vfx-particles-trails-lighting`)

A complete, standalone, Git-ready engineering & art skill package for building **AAA stylized & high-fantasy VFX, particles, weapon trails, energy beams, 3D mesh projectiles, lighting, atmosphere, and weather effects** at **120 FPS** in Roblox Studio & Blender.

---

## Progressive-Disclosure Index (Load Only What You Need)

| Topic / Need | Reference / Script / Template |
| :--- | :--- |
| **Particles, Flipbooks (`2×2`/`4×4`/`8×8`), Trails & Beams** | [`references/01_PARTICLES_TRAILS_BEAMS_FLIPBOOKS_MANUAL.md`](references/01_PARTICLES_TRAILS_BEAMS_FLIPBOOKS_MANUAL.md) |
| **3D Cloud Mesh VFX, Luminous Projectiles & `1.5s` Charge** | [`references/02_3D_MESH_VFX_AND_PROJECTILE_SHADERS.md`](references/02_3D_MESH_VFX_AND_PROJECTILE_SHADERS.md) |
| **Lighting, Atmosphere, Bloom, PostFX, Time-of-Day & Weather** | [`references/03_LIGHTING_ATMOSPHERE_POSTFX_MANUAL.md`](references/03_LIGHTING_ATMOSPHERE_POSTFX_MANUAL.md), [`references/blender-time-of-day/`](references/blender-time-of-day/), [`references/blender-weather-fx/`](references/blender-weather-fx/) |
| **Blind VFX Review, Slow-Motion `0.1×` & Live Studio QA** | [`references/04_BLIND_VFX_REVIEW_AND_STUDIO_QA.md`](references/04_BLIND_VFX_REVIEW_AND_STUDIO_QA.md) |
| **VFX Design, Craft, Motion, Explosions, Textures & Camera Encyclopedia** | [`references/vfx-encyclopedia/`](references/vfx-encyclopedia/) (`vfx-design`, `vfx-craft`, `vfx-motion`, `vfx-mesh-shapes`, `vfx-explosions`, `vfx-textures`, `vfx-rendered-flipbooks`, `vfx-generated-textures`, `vfx-camera-world`, `vfx-reference`) |
| **Full Consolidated VFX & Environment Manual** | [`references/CONSOLIDATED_CRAFT_MANUAL.md`](references/CONSOLIDATED_CRAFT_MANUAL.md) |
| **Production Luau Templates (`--!strict`)** | [`templates/luau/EmitVFX.luau`](templates/luau/EmitVFX.luau), [`WeaponTrailAndBeamKit.luau`](templates/luau/WeaponTrailAndBeamKit.luau), [`LightingAndAtmospherePreset.luau`](templates/luau/LightingAndAtmospherePreset.luau) |
| **VFX Painting, Texture Gen, Verification & Blender Scripts** | [`scripts/`](scripts/) (`syphodev-roblox-vfx`, `scenario-roblox-vfx-audio`, `blender-weather-fx`, `blender-time-of-day`, `blender-lighting-lookdev`, `blender-simulation`) |

---

## 1. Non-Negotiable VFX, Particle, Trail & Shader Laws

1. **100% Ban on Primitive Parts & Fake Baked Mesh Auras:**
   - Never use raw `Part` cubes/spheres/cylinders as VFX and never bake opaque plastic rings/cones onto character `.glb` models. Build dynamic `ParticleEmitter` flipbooks, `Trail` ribbons, `Beam` arcs, and sculpted 3D Cloud `MeshPart`s (`0` Play-mode `EditableMesh` quota!).
2. **Daylight Readability & Anti-2D-Sticker Discipline:**
   - Under sunlit sky/bloom (`Bloom.Threshold ≈ 1.5–1.6`), clamp bright emitters/beams: **`Brightness <= 1.38`**, **`LightEmission <= 0.42`**, **`Transparency >= 0.22..0.34`**, and **never** use pure `(255, 255, 255)` white!
   - Shockwave rings (`ShockwaveFlip4x4`) MUST use **`ParticleOrientation.VelocityPerpendicular`** — never huge `FacingCamera` quads that flatten into camera-blocking 2D stickers!
   - Never obscure the character's head, face, eyes, or camera near-plane.
3. **Luminous 3D Projectile Shader Lock (`ForceField` Fresnel + `Neon` Core):**
   - **NEVER** put dark `Neon` (`HSV V <= 0.52`) on the outer shell of a 3D projectile (lacks 3D shading and turns into a muddy flat clay blob!) and **NEVER** put dark smoke trails (`LightEmission = 0`) behind energy shots!
   - Always sculpt open crescent/ring/blade/crystal silhouettes using a **luminous `ForceField` Fresnel outer shell (`HSV V >= 0.88`, `Transparency = 0.06`, Energy texture)** around a blazing **`Neon` inner core (`Transparency = 0`)** + luminous energy `Trail`s (`LightEmission = 0.62–0.88`) + `PointLight`.
   - Apply `CLOUD_YAW_FIX = CFrame.Angles(0, math.pi, 0)` on Blender `-Y`-forward 3D VFX meshes so every projectile and phantom blade points `1:1` along Roblox `-Z` `LookVector`.
4. **Beam & Trail Engineering Rules:**
   - **Beam UV Orientation Trap:** Roblox `Beam` maps texture **width across** the ribbon and **height along** travel length — test every new beam texture on a flat strip first!
   - Always attach weapon `Trail`s to live `SkinAnchor_<Joint>` / weapon tip `Attachment` pairs, disable `Trail.Enabled = false` on swing end or stun/cancel, and let the ribbon fade naturally over `Trail.Lifetime` before destroying attachments.
5. **Lighting, Atmosphere & Zero-Roll Camera Feel:**
   - Calibrate `Lighting` (`Technology = Future` / `ShadowMap`), `Atmosphere` (`Density`, `Offset`, `Haze`, `Glare`, `Color`, `Decay`), `BloomEffect`, `ColorCorrectionEffect`, and pooled temporary `PointLight` flashes together — never leave unthrottled shadow-casting `PointLight`s on every particle!
   - **Strict `0.000°` camera roll on movement** (convey speed via slipstream trails, `VelocityParallel` streaks, and world-space particles `LockedToPart = false`).

---

## 2. Mandatory Blind VFX Review & Live Studio QA Gate

1. Write `effect_spec.md` before building (anticipation, climax frame, dissipation, 3-value palette: shadow anchor -> saturated mid -> crisp highlight).
2. Drive bursts/trails/lights/mesh tweens through `EmitVFX.luau` (`EmitDelay`, `EmitCount`, `EmitDuration`) so hitstop (`handle:freeze(0.06)`) and slow-motion QA (`handle:setTimeScale(0.1)`) work on ONE unified clock.
3. **Mandatory Live Studio Viewport Capture (`screen_capture`):** Hold the live client camera on the effect for `2–4s` (Roblox only simulates particles inside the live camera frustum!), test in **both Daylight & Dark lighting** at `0.1×` slow-motion, verify zero muddy blobs, zero camera obstruction, zero leaked instances after `100×` cancels, and `< 0.4 ms` client frame time!
