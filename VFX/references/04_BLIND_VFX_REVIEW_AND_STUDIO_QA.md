# 04 — Blind VFX Review, Slow-Motion `0.1×` & Live Studio QA Gate

> **Hard-Won Truth:** Self-reviews repeatedly approve weak, washed-out, or misaligned effects. Every hero VFX MUST pass a structured **3-Stage Verification Gate** inside **live Roblox Studio** (never Blender renders alone!).

---

## Stage 1 — Pre-Build Specification (`effect_spec.md`)
Before authoring instances or meshes, write a 10-line spec locking:
1. **Gameplay Meaning:** What signal must the player read in `< 100 ms` (danger telegraph, melee cleave, charged shot, heal, shield, goal explosion)?
2. **3-Value Palette:** Deep shadow/anchor hex -> Saturated mid hex -> Bright tinted highlight hex (never `#FFFFFF`).
3. **Timing Curve:** Anticipation (`ms`), Climax frame (`ms`), Hold/Hitstop (`ms`), Dissipation (`ms`).
4. **Budget:** Particle emit count, active lights (`Shadows = false`), 3D mesh tris (`<= 650` proj / `<= 3,500` skill), target client frame cost (`< 0.4 ms`).

---

## Stage 2 — Slow-Motion `0.1×` Kinetic Inspection
Play the effect (together with its paired animation!) at **`0.1×` speed** (`handle:setTimeScale(0.1)` in `EmitVFX.luau`) and inspect 6–10 consecutive frames (`~0.1s` apart in real time):
- [ ] **Anticipation reads clearly** before the climax frame (no abrupt pop-in out of nowhere).
- [ ] **Weapon `Trail` starts on wind-up/snap** and turns off cleanly on recovery (no frozen root trail, no detached gap while moving!).
- [ ] **Climax frame aligns `1:1`** with the weapon/jaw/foot/muzzle tip even while sprinting or dashing.
- [ ] **Hitstop (`handle:freeze(0.06)`)** freezes skeleton + particles + trails + mesh tweens simultaneously on ONE clock.
- [ ] **Dissipation tears/fades cleanly** with zero sudden pop-out disappearance.

---

## Stage 3 — Live Roblox Studio Viewport QA (`screen_capture`)
Blender renders DO NOT simulate Roblox `Neon` + `ForceField` + `Bloom` + `Atmosphere` compositing!
1. **Camera Frustum Particle Trap:** Roblox ONLY simulates `ParticleEmitter`s inside the real live camera view! Hold the camera aimed at the effect for **`2–4 seconds`** before capturing screenshots.
2. **Edit-Mode `require()` Cache Trap:** If hot-editing a VFX `ModuleScript` in Studio `Edit` mode, clone the edited `ModuleScript` under a fresh name before `require()` so Studio doesn't execute the stale cached copy!
3. **Dual-Lighting Test:** Capture real Studio viewport screenshots under **BOTH Daylight (`ClockTime = 14`, sunlit sky) AND Dark/Night lighting (`ClockTime = 22`)** and inspect via `read_file`:
   - [ ] Zero blinding whiteout blobs in Daylight (`Brightness <= 1.38`, `LightEmission <= 0.42`).
   - [ ] Zero dark muddy clay blobs on 3D projectiles (`ForceField` `HSV V >= 0.88` + `Neon` core).
   - [ ] Zero giant flat `FacingCamera` 2D stickers blocking the screen (`VelocityPerpendicular` rings).
   - [ ] Character's face/eyes remain crisp & unobstructed.
   - [ ] Restore `Edit` camera cleanly (`task.delay(2, function() workspace.CurrentCamera.CameraType = Enum.CameraType.Fixed end)`).
4. **100-Cancel Stress & Leak Audit:**
   - Trigger and immediately cancel/interrupt the effect **`100×` rapidly** -> verify **`0` leaked Parts, Attachments, Trails, Beams, Lights, or RBXScriptConnections**, and client VFX frame time **`< 0.4 ms`**!
