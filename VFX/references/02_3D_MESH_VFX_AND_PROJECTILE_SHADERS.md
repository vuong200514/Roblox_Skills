# 02 — 3D Mesh VFX, Luminous Projectiles & `1.5s` Charge Shaders

> **Why Top Roblox Games Pair 3D Meshes With Particles:** Flat 2D sprites collapse when viewed edge-on. Sculpted 3D crescents, shockcones, crystalline rings, and multi-part phantom weapons deliver crisp anime/high-fantasy volume from **every** camera angle at `120 FPS`.

---

## 1. Zero `EditableMesh` Quota in Play Mode + `CLOUD_YAW_FIX`

1. **Always Stage 3D VFX Meshes as Native Cloud `MeshPart`s:**
   - Roblox's runtime `EditableMesh` / `CreateMeshPartAsync` shares a tight per-device memory quota that can exhaust in live Play sessions.
   - Export sculpted 3D VFX meshes (`120–650` tris for projectiles, `500–3,500` tris for hero skill setpieces) as `.glb` from Blender, stage them in a dedicated ReplicatedStorage VFX folder (`VFX_*`, `Proj_*`), and clone them at `0` `EditableMesh` cost!
2. **Coordinate Alignment (`CLOUD_YAW_FIX`):**
   - Blender `-Y`-forward meshes face backward relative to Roblox `-Z` `LookVector`. Apply:
     ```luau
     local CLOUD_YAW_FIX = CFrame.Angles(0, math.pi, 0)
     ```
     consistently so blades, arrows, lances, jaws, and muzzle cones always aim `1:1` along `LookVector`.
3. **3-Layer Hero 3D VFX Material Architecture:**
   - **`_Main` (Structural Shell / Relic / Blade):** Baked 4-map PBR `SurfaceAppearance` (`SmoothPlastic`, `Color = (1,1,1)`, `AlphaMode = Overlay`).
   - **`_Core` (Energy Veins / Runes / Hot Heart):** Recessed `Neon` mesh (NO `SurfaceAppearance`, `Transparency = 0`).
   - **`_Aura` (Spectral Fresnel Envelope):** Slightly inflated `ForceField` mesh (`Transparency = 0.06–0.22`, tiled energy `TextureID`) counter-spinning around `_Core`.

---

## 2. Luminous 3D Energy Projectile Law (`V31` Standard — Zero Muddy Blobs!)

| Mistake (BANNED) | Correct Production Solution |
| :--- | :--- |
| Putting dark `Neon` (`HSV V <= 0.52`, `Transparency = 0.22`) on the outer shell -> **No 3D shading + below Bloom threshold = flat ugly clay blob covering the core!** | Use a **hollow luminous `ForceField` Fresnel outer shell (`HSV V >= 0.88`, `Transparency = 0.06`, Energy texture)** so the blazing **`Neon` core (`Transparency = 0`)** shines crisply through! |
| Solid closed cones / torpedoes that read like dull grey rockets | Sculpt **open silhouettes**: crescent blades, spiral lances, rune rings, faceted crystal flowers, forked tridents (`120–650` tris). |
| Dark/black smoke `Trail` (`LightEmission = 0`) behind an energy projectile | Use **luminous energy silk `Trail`s (`LightEmission = 0.62–0.88`)** + dual helical ribbons + orbital rune rings spawned along flight path + `PointLight`! |
| Applying melee shadow-shell darkening to ranged projectiles | Reserve darker outer shadow shells (`HSV V ∈ [0.18, 0.54]`) **strictly for melee 3D phantom weapons** that feature bright ivory/neon fangs/claws/edges for silhouette contrast! |

---

## 3. `1.5s` Hold-to-Charge 3-Phase VFX Architecture (`0.0s -> 1.5s`)

Drive the entire wind-up from ONE scalar `chargeRatio = clamp(heldSec / 1.5, 0, 1)`:
- **Phase 1 (`0.00–0.33` / `< 0.50s`):** Inward suction droplets & fast convergence streaks collapsing toward the live weapon/muzzle anchor.
- **Phase 2 (`0.33–0.95` / `0.50s–1.42s`):** 2–3 counter-rotating helical `Beam` ribbons + smoothly growing `ForceField` prism core crystal (`scale` + `spinSpeed` escalating with `chargeRatio`).
- **Phase 3 (`>= 0.95` / `1.42s–1.50s`):** **One-shot** `ChargeMaxReadyNova` burst + expanding `VelocityPerpendicular` pulse ring + bright core flash (paired with audio ready chime).
- **Zero Unanchored Motor6Ds:** Keep charge VFX on anchored invisible emitter parts updated directly in `RenderStepped` from `ResolveJointCFrame()` (`0` physics destabilization), and guarantee complete cleanup on release, cancel, stun, death, or `AncestryChanged`.

---

## 4. True Body Scaling & Live Anchor Discipline
- **NEVER** call `rigModel:GetBoundingBox()` after attaching `VolAura_*` / VFX parts (auras inflate bounding boxes `3×` and displace mouth/weapon VFX `9–21` studs!). Measure strictly core body `MeshPart`s outside `VFXParts`, and clamp wide wingspans with `bodyDim = math.min(maxDim, (ext.X + ext.Y + ext.Z) * 0.46)`.
- Always pass a live anchor callback `getAnchorCF()` into multi-frame 3D slash/phantom VFX so fast-dashing characters never leave floating VFX behind!
