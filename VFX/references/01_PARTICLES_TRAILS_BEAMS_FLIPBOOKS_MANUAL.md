# 01 — Particles, Flipbooks, Trails & Beams Production Manual (`120 FPS`)

> **Core Principle:** Great real-time VFX combines **clear timing hierarchy** (anticipation -> crisp climax -> controlled dissipation), **3-value contrast** (shadow anchor -> saturated mid -> bright highlight), and **strict 120-FPS draw/fill-rate discipline**.

---

## 1. `ParticleEmitter` Engineering Rules

### Burst vs Continuous Emitters
- **Impact / Hit / Explosion Bursts:** ALWAYS set `Rate = 0` and trigger via `emitter:Emit(count)` (or attribute `EmitCount` + `EmitDelay` in `EmitVFX.luau`). Never toggle `Enabled = true` for `0.05s` to fake a burst (frame-rate dependent!).
- **Continuous Charge / Aura / Wake:** Use bounded `Rate` scaled by distance tier (`1.0×` near, `0.4×` mid, `0` far/off-screen), and always disable cleanly before destroying parent so live particles finish gracefully.

### Orientation Modes — Eliminate 2D Sticker Artifacts!
| Orientation Mode | Exact Use Case | Warning / Trap |
| :--- | :--- | :--- |
| **`VelocityPerpendicular`** | **Mandatory for 3D shockwave rings, ground ripples, directional blasts, muzzle rings** | Aligns ring perpendicular to velocity vector — looks truly 3D from any camera angle! |
| **`VelocityParallel`** | **Mandatory for speed streaks, sparks, hydro-slips, slashing shards, rain** | Stretches naturally along travel trajectory (`Squash` adds extra dynamic motion blur!). |
| **`FacingCamera`** | Small soft ambient dust, embers, core glow sprites ONLY | **NEVER** use on large crisp shockwave rings (looks like a flat giant 2D sticker blocking the screen!). |
| **`FacingCameraWorldUp`** | Vertical flames, rising pillars, standing smoke plumes | Prevents flames from tilting sideways when looking straight down. |

### Flipbooks (`2×2`, `4×4`, `8×8` Animated Sprites)
- **Fire, Smoke, Explosions & Slash Arcs:** Always animate using flipbook sprite sheets (`FlipbookLayout = Grid4x4` or `Grid8x8`, `FlipbookMode = OneShot`, `FlipbookFramerate`) rather than scaling a single static PNG up and down (a single scaling blob always looks cheap!).
- **Erosion & Alpha-Cutout Feel:** Author flipbooks in Blender or `scripts/syphodev-roblox-vfx/vfxtex.py` so shapes tear apart organically into wisps across frames `8 -> 16` instead of uniformly fading transparency.

### Daylight Readability & Anti-Whiteout Clamping
Under sunlit outdoor lighting (`Bloom.Threshold = 1.50–1.60`), additive pure white blows out into an unreadable blinding blob:
- Clamp `Brightness <= 1.38`
- Clamp `LightEmission <= 0.42` (for bright sunlit gameplay layers; up to `0.65–0.85` strictly for slender high-energy beams/trails)
- Keep minimum `Transparency >= 0.22..0.34` on large overlapping clouds/flashes
- **NEVER use pure `(255, 255, 255)` white** — tint highlights gently (`#FFF4D6`, `#D8F8FF`, `#FFE6F2`)!
- Pair bright glowing cores with a subtle **darker/saturated secondary anchor layer** (`LightEmission = 0.0–0.15`, deeper hue) so silhouettes pop unmistakably against bright skies!

---

## 2. `Trail` Engineering (Weapon Swings, Dashes & Projectile Ribbons)

1. **Attachment Pair Placement:** Place `Attachment0` at weapon guard/base and `Attachment1` at weapon tip (`tipOffset` scaled by rig size). On smooth-skinned rigs, parent attachments to the live-synced **`SkinAnchor_<Joint>`** proxy part (never the static `MeshPart`!).
2. **Smooth Taper & Timing:**
   - Use `WidthScale` tapering from `1.0 -> 0.0` over `0..1` and `Transparency` fading smoothly `0.24 -> 0.55 -> 1.0`.
   - Set `MinLength = 0.06–0.10` and `MaxLength` (optional) so stationary idle jitters never create ugly tangled knots.
   - Set `Lifetime = 0.16–0.28s` for fast sword/claw swings, `0.35–0.55s` for dashes/projectiles.
3. **Zero-Leak Trail Teardown:**
   - At swing end (or immediately on stun/cancel/`track.Stopped`), set `trail.Enabled = false` and wait `trail.Lifetime + 0.08s` before destroying the trail and attachments so the ribbon disappears gracefully without abruptly popping out of existence!

---

## 3. `Beam` Engineering (Helical Charges, Lasers, Shock Arcs & Auras)

1. **CRITICAL Beam UV Orientation Trap:**
   - Roblox `Beam` lays the texture's **WIDTH across** the ribbon (`Width0`/`Width1`) and **HEIGHT along** the path from `Attachment0` to `Attachment1` (`TextureLength`, `TextureSpeed`)!
   - Always test a new beam texture on a straight `10`-stud flat strip before curving it into helices or arcs!
2. **Smooth Curves & Multi-Strand Depth:**
   - Set `Segments = 16–28` on curved arcs (`CurveSize0`, `CurveSize1`) so bends never look angular.
   - Combine **2–3 counter-rotating helical `Beam` pairs** (opposite `TextureSpeed` & phase offsets, `FaceCamera = true`) for rich high-fantasy charge-up spirals and boss tethers.
   - Always set a clear cleanup owner (`Destroying` / `AncestryChanged`) for BOTH `Attachment0` and `Attachment1`!

---

## 4. `120 FPS` Particle & Overdraw Budgets
- **Overdraw Kills Mobile GPUs Faster Than Polycount:** 20 overlapping full-screen transparent particles drop low-end phones from `60 FPS` to `15 FPS`!
- Keep active combat particle count per hit `<= 25–45` total emitted across all sub-emitters; cap `EmitCount` safely (`<= 500` hard clamp); cull ambient/NPC particles beyond `> 160–220` studs; reuse pooled effect rigs for high-frequency attacks.
- Never forget: **`Model:ScaleTo()` does NOT scale `PointLight.Range` or `ParticleEmitter.ZOffset`** — scale those explicitly when scaling a VFX template!
