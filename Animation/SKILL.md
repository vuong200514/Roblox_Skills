---
name: animation-and-vfx-sync
description: >-
  Complete production-grade 3D Animation, Smooth-Skinned Rigging (25-59 bones),
  R6/R15/AnimationConstraint authoring, 30-FPS ClipsV3 baking, and frame-exact
  Animation-to-VFX synchronization suite for Blender and Roblox Studio. Use when
  rigging characters or creatures, authoring combat/locomotion/facial animations,
  auditing seams or loops, exporting to Roblox, or synchronizing VFX (trails,
  3D phantom weapons, flipbooks, 1.5s charge-ups, projectiles, hitstop, markers)
  with live animated rigs.
---

# Master Animation, Smooth-Skinned Rigging & Animation-VFX Sync Suite

A complete, standalone, zero-paid-SaaS engineering skill package covering the full pipeline from **Blender rigging & animation** to **Roblox runtime playback** and **frame-exact Animation ↔ VFX synchronization**.

---

## Progressive-Disclosure Index (Load Only What You Need)

| Task / Need | Load This Reference / Script |
| :--- | :--- |
| **Humanoid / Player Native Roblox R15 Avatar Pipeline & Motion Knowledge Base (Separate Folder — Zero Overlap with Custom Creature Rigs)** | [`humanoid-r15/SKILL.md`](humanoid-r15/SKILL.md) + [`humanoid-r15/knowledge/`](humanoid-r15/knowledge/) |
| **Smooth-Skinned 25–59 bone rigging & zero-seam weighting** | [`references/01_SMOOTH_SKINNED_RIGGING_MANUAL.md`](references/01_SMOOTH_SKINNED_RIGGING_MANUAL.md) |
| **Custom Rigging & Anatomical Part-Decomposition Theory + Math** | [`references/05_CUSTOM_RIGGING_AND_ANATOMY_DECOMPOSITION_PLAYBOOK.md`](references/05_CUSTOM_RIGGING_AND_ANATOMY_DECOMPOSITION_PLAYBOOK.md) + [`scripts/custom-rigging/`](scripts/custom-rigging/) |
| **30-FPS 8-Clip authoring, 4-phase strike envelope & `ClipsV3`** | [`references/02_ANIMATION_AUTHORING_AND_CLIPSV3.md`](references/02_ANIMATION_AUTHORING_AND_CLIPSV3.md) |
| **Animation ↔ VFX Synchronization (Bone-Proxy, Markers, 1.5s Charge, Hitstop, Trails, 3D Phantom Weapons)** | [`references/03_ANIMATION_VFX_SYNC_PLAYBOOK.md`](references/03_ANIMATION_VFX_SYNC_PLAYBOOK.md) |
| **V27 Multi-Biome Rigging (`27–50+` Bones), `ClipsV3` `<7h` Binary Packing, Bone Regex & Runtime Sync** | [`references/06_V27_RIGGING_CLIPSV3_SYNC_PLAYBOOK.md`](references/06_V27_RIGGING_CLIPSV3_SYNC_PLAYBOOK.md) |
| **Upstream 3D Creature & Pet Modeling Pipeline (Conformal V26/V29 & 12-Gate QA)** | [`../3DModeling/SKILL.md`](../3DModeling/SKILL.md) |
| **Troubleshooting & Top 20 Production Traps** | [`references/04_TROUBLESHOOTING_AND_TRAPS.md`](references/04_TROUBLESHOOTING_AND_TRAPS.md) |
| **Deep Blender + Headless Roblox + Studio Craft Manual** | [`references/CONSOLIDATED_CRAFT_MANUAL.md`](references/CONSOLIDATED_CRAFT_MANUAL.md) |
| **Human R15/R6 Character Animation & Pose Recipes** | [`references/roblox-animation-vfx/character-animation.md`](references/roblox-animation-vfx/character-animation.md), [`references/roblox-animation/pose-recipes.md`](references/roblox-animation/pose-recipes.md) |
| **Multi-Limb / Custom Creature Animation (Waves, Gaits, Wings)** | [`references/roblox-animation-vfx/creature-animation.md`](references/roblox-animation-vfx/creature-animation.md) |
| **Roblox `Animator` / `AnimationTrack` / Server Authority Playback** | [`references/roblox-animation-vfx/full.md`](references/roblox-animation-vfx/full.md) |
| **VFX Design, Craft, Motion, Meshes, Flipbooks, Explosions & Camera** | [`references/roblox-animation-vfx/vfx-design.md`](references/roblox-animation-vfx/vfx-design.md), [`vfx-craft.md`](references/roblox-animation-vfx/vfx-craft.md), [`vfx-motion.md`](references/roblox-animation-vfx/vfx-motion.md), [`vfx-mesh-shapes.md`](references/roblox-animation-vfx/vfx-mesh-shapes.md), [`vfx-camera-world.md`](references/roblox-animation-vfx/vfx-camera-world.md) |
| **Production Luau Runtime Templates (`--!strict` + `--!native`)** | [`templates/luau/SkinAnimationSampler.luau`](templates/luau/SkinAnimationSampler.luau), [`AnimationVFXSyncBridge.luau`](templates/luau/AnimationVFXSyncBridge.luau), [`EmitVFX.luau`](templates/luau/EmitVFX.luau), [`AnimatorTrackController.luau`](templates/luau/AnimatorTrackController.luau) |
| **Blender Headless Rigging, Custom Auto-Rigging, Animation, Seam Audit & ClipsV3 Scripts** | [`scripts/custom-rigging/`](scripts/custom-rigging/), [`scripts/blender-character-rigging/`](scripts/blender-character-rigging/), [`scripts/blender-animation/`](scripts/blender-animation/), [`scripts/blender-facial-shapekeys/`](scripts/blender-facial-shapekeys/), [`scripts/skinned-pipeline/`](scripts/skinned-pipeline/) |
| **Headless Roblox KeyframeSequence & Studio AgentKit Scripts** | [`scripts/roblox-headless/`](scripts/roblox-headless/), [`scripts/scenario-roblox-animation/`](scripts/scenario-roblox-animation/) |

---

## 1. Mandatory Rigging Laws (Blender -> Roblox)

1. **Real Biomechanical Skeletons (`25–59` Bones for Hero Creatures; Clean R15/R6 for Humanoids):**
   - Decompose skeletons by real anatomy (e.g. `Spine_01..03`, `Neck_01..02`, `Head`, `Jaw`, 3-joint limbs/fins, 4-seg tails, 5-bone tentacles, 3-joint tripod-gait legs, revolving `Turret` / `CannonL/R`). Never fall back to coarse rigid rigs for hero assets.
2. **Canonical Forward Orientation (`[AUTO-ORIENT]` — `+Y` Blender -> `-Z` Roblox):**
   - Always verify anatomical front (`Head`/`Jaw` centroid vs `Tail` centroid) before rigging and exporting. Rotate `180°` around Z if inverted so **100% of models face forward (`-Z` in Roblox, zero moonwalking)**.
3. **Zero Seam Tears & Zero Pivot Detachment:**
   - Compute core spine/neck/head bone pivots exclusively from core hull vertices (`core_median_z`), excluding tall dorsal fins, horns, crystals, or tusks.
   - Penetrate limb/neck/tail sockets inside the parent hull and pin the inner `18–22%` socket ring **`100.0%` to `Spine_01`**.
   - Use continuous smooth weight fields across shared material seams (weld proxy + KDTree transfer for multi-material tentacles/appendages).
   - Clamp every vertex to **at most 4 bone influences**, normalized to `sum = 1.0000`.
4. **R15 `AnimationConstraint` Compatibility:**
   - Modern Roblox R15 rigs use `AnimationConstraint` + `BallSocketConstraint` instead of legacy `Motor6D`. Drive procedural offsets via `joint.Transform` in `PreSimulation`, never by writing read-only `C0`/`C1`.

---

## 2. Mandatory Animation Authoring Laws

1. **8-Clip Standard (`ClipsV3` 30 FPS) for Action Creatures & Bosses:**
   - Author & verify all 8 clips: `SwimIdle` (or `Idle`), `SwimFast` (or `Run`), `Charge1_5s`, `BiteAttack` (`Combo1`), `AttackCombo2`, `AttackCombo3`, `RangedFire`, `SkillCast` (+ optional procedural overlay for feeding/emotes).
   - **Loop Closure Gate:** Cyclic locomotion clips MUST satisfy `frame[0] == frame[N]` within `< 2e-3` position/rotation delta (`scripts/blender-animation/loop_check.py`).
2. **4-Phase Game-Feel Strike Envelope (Every Melee Attack):**
   - **Anticipation Coil (`0–24%`):** Pull back / open jaws / raise weapon to telegraph intent clearly.
   - **Explosive Snap Lunge (`22–36%`):** High-velocity forward strike across `1–3` frames.
   - **Hitstop Impact Lock (`35–56%`):** Crisp impact plateau (`jaw_close_deg` flush without over-closing; pair with client hitstop `timeScale = 0.14` + VFX freeze!).
   - **Follow-Through & Recovery (`56–100%`):** Weighted recoil settling cleanly into idle.
   - Each combo step (`Combo1`, `Combo2`, `Combo3`) MUST read with a distinct anatomical silhouette.
3. **Exact Blender → Roblox Conjugation (`C_B2R`) & `<7h` Buffer Format:**
   - Conjugate every sampled pose matrix with `C_B2R` (`(x, y_fwd, z_up) → (x, z_up, -y_fwd)`), hemisphere-lock `qw >= 0`, conjugate bone pivots (`pos = px + q·pivot`), and pack `struct.pack("<7h", round(pos*8192), round(quat*32767))` (`14 bytes/joint/frame`) → Base64 → Luau `{ Joints, Base64, Count, Duration }` (keep **100% lossless 30-FPS frames** on all 5 combat clips; cyclic swim clips use half-rate + 4-pt Catmull-Rom; see [`references/06_V27_RIGGING_CLIPSV3_SYNC_PLAYBOOK.md`](references/06_V27_RIGGING_CLIPSV3_SYNC_PLAYBOOK.md)).
4. **Blender 5.x Action Slots Safety:**
   - In Blender 5.x, `Action` data uses **layered `ActionSlot` / `Channelbag`** APIs (`action.layers -> strips -> channelbags`). Always check API wrappers in `scripts/blender-animation/_bpyx.py` and `references/CONSOLIDATED_CRAFT_MANUAL.md`.

---

## 3. Mandatory Animation ↔ VFX Synchronization Protocol (6 Core Pillars)

Never fire detached, delayed, or camera-blocking VFX! Always follow [`references/03_ANIMATION_VFX_SYNC_PLAYBOOK.md`](references/03_ANIMATION_VFX_SYNC_PLAYBOOK.md):

1. **Bone-Proxy Spatial Binding (`SkinAnchor_*`):**
   - For Smooth-Skinned `Bone` rigs, bind lightweight `SkinAnchor_<Joint>` `Motor6D` / `BasePart` anchors updated right after `bone.Transform` on the same frame:
     ```luau
     ab.Motor.C0 = rootCf:ToObjectSpace(ab.Bone.TransformedWorldCFrame) * ab.AxisInv
     ```
   - Resolve VFX spawn CFrames in strict priority order: **`SkinAnchor_<Joint>` -> `Bone.TransformedWorldCFrame` -> `Motor6D` / `Part` -> `Root` fallback**.
   - Batch world-space anchor updates with `workspace:BulkMoveTo(..., Enum.BulkMoveMode.FireCFrameChanged)` for `120 FPS` performance.
2. **Live Coordinate & Scale Alignment:**
   - Apply `CLOUD_YAW_FIX = CFrame.Angles(0, math.pi, 0)` on Blender `-Y`-forward VFX meshes so they match Roblox `-Z` `LookVector` `1:1`.
   - Compute creature/character VFX scale via `bodyDim = math.min(maxDim, (ext.X + ext.Y + ext.Z) * 0.46)` so wide-wingspan rigs never spawn `2×` oversized VFX.
   - Pass live anchor-resolver callbacks (`getAnchorCF()`) into multi-frame 3D phantom weapons & beams so VFX rides fast-moving rigs with zero detachment.
3. **Frame-Exact Timing Alignment (2 Supported Modes):**
   - **Custom Envelope / `ClipsV3` Mode:** Attach weapon swing `Trail` at `t = 0.00s` (wind-up start), trigger impact burst & 3D phantom weapon climax at `impactDelay = 0.06–0.08s` (matching snap peak `a ≈ 0.34`), and hold peak lock through `a = 0.35–0.56`.
   - **Standard Roblox `Animator` Mode:** Bind VFX cues exclusively to **`track:GetMarkerReachedSignal("MarkerName")`** (authored via `KeyframeMarker`, NEVER `Keyframe.Name`), and always disconnect/cleanup on both `track.Stopped` (interruption) and `track.Ended` (post-fade).
4. **`1.5s` 3-Phase Hold-to-Charge Continuous Sync:**
   - Drive charge pose (`Charge1_5s`, progress `0 -> 1`) and charge VFX (`StepChargeWindUp`) from the **exact same `chargeRatio` clock**:
     - `0.00–0.33` (`< 0.5s`): suction droplets & convergence streaks at live weapon/muzzle anchor.
     - `0.33–0.95` (`0.5s–1.42s`): counter-rotating helical `Beam`s + growing energy core crystal + rising tremor.
     - `>= 0.95` (`1.42s–1.50s`): one-shot full-charge ready nova flash + audio ready chime.
     - Release `< 1.5s` -> normal combo; Release `>= 1.5s` -> fire 3D `Proj_*` from live `muzzle_offset` OR trigger charged heavy-breaker burst.
5. **Unified Hitstop Sync (Animation + VFX + Shudder on One Clock):**
   - On confirmed melee hit, freeze **both** the animation clock (`timeScale = 0.14` for `0.06–0.10s`, with micro-shudder `RightVector * sin(t * 95) * 0.22`) **and** the VFX handle (`handle:freeze(0.06)` in `EmitVFX.luau` scaling `ParticleEmitter.TimeScale`, `Trail.Lifetime`, and mesh tweens together).
6. **Readability, Zero Camera Roll & Server Authority:**
   - Never use primitive `Part` spheres/boxes as VFX, never obscure the rig's face/eyes, and never use large `FacingCamera` shockwave stickers (`ParticleOrientation.VelocityPerpendicular` for rings).
   - **Strict `0.000°` camera roll on movement** (prevent motion sickness; convey speed via slipstream trails & wake particles).
   - Under Roblox **Server Authority**, evaluate deterministic animation logic in `RunService:BindToSimulation()`, query active tracks instead of caching rollback-invalid handles, and ensure predicted VFX is reversible/idempotent.

---

## 4. Mandatory Verification & QA Gates

Before signing off on any rig, animation, or synced VFX:

```powershell
# 1. Blender Rig Health & Extreme Pose Deformation Check
blender -b rig.blend --python scripts/blender-character-rigging/rig_check.py
blender -b rig.blend --python scripts/blender-character-rigging/stress_poses.py

# 2. Cyclic Loop Closure Audit (max delta < 2e-3)
blender -b anim.blend --python scripts/blender-animation/loop_check.py -- --action SwimIdle

# 3. Multi-Rig Posed Seam Tear & Steep Pivot Audit (require pivot_issues=0, seam_tear_issues=0)
blender -b --factory-startup -P scripts/skinned-pipeline/audit_posed_seams.py -- --project-root <PROJECT_ROOT>
```

**Live Roblox Studio Sign-Off Checklist:**
- [ ] `pivot_issues = 0`, `seam_tear_issues = 0`, `maxBoneDelta < 0.005`, `reversed_forward = 0`.
- [ ] Tested in slow motion (`0.1×` speed) to verify VFX trails start on swing, climax aligns `1:1` with limb/jaw impact frame, and hitstop freezes anim + particles + meshes simultaneously.
- [ ] Verified in live Studio viewport (daylight + dark lighting): zero dark muddy projectile blobs, zero face/camera obstruction, zero leaked instances after 100 rapid attack cancels, client VFX+Anim frame time `< 0.5 ms` (`120 FPS` safe).
