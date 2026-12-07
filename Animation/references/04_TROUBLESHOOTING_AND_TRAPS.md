# 04 — Troubleshooting & Top 20 Production Animation / VFX-Sync Traps

A rapid-lookup catalog of real bugs encountered in Blender → Roblox animation & VFX pipelines and their exact, verified fixes.

---

## A. Rigging & Blender Export Traps

| # | Symptom | Root Cause | Verified Fix |
| :-: | :--- | :--- | :--- |
| **1** | **Model swims / runs backward (moonwalking)** | Blender mesh was built facing `-Y` instead of canonical `+Y` before bone generation. | Always run `[AUTO-ORIENT]` (`Head`/`Jaw` vs `Tail` Y centroid check) and rotate `180°` around Z + apply rotation **before** rigging. |
| **2** | **Neck or head detaches from torso when pitching/biting** | Bone pivot Z was averaged from tall dorsal fins, horns, crystals, or tusks (`Z` too high/low) OR inner neck ring wasn't pinned to `Spine_01`. | Compute core spine/neck pivots strictly from `core_median_z` (core hull vertices only) and pin inner `18–22%` socket ring `100%` to `Spine_01`. |
| **3** | **Mesh splits open along color/material seams during pose** | Vertex weights branched on material name or sub-part name across coincident vertices (`dist < 1e-4`). | Compute continuous smooth weight fields from 3D geometry only; for multi-material tentacles/limbs, weld a proxy mesh and transfer weights via `KDTree`. Verify with `audit_posed_seams.py` (`seam_tear_issues == 0`). |
| **4** | **Spiky exploded vertices in Roblox (fine in Blender)** | Vertex has `> 4` bone influences or unnormalized weights (`sum != 1.0`). | Run `limit_total(limit=4)` then `normalize_all()` before export; verify with `rig_check.py`. |
| **5** | **Blender 5.x script crashes on `action.fcurves`** | Blender 5.0 replaced flat `action.fcurves` with layered `ActionSlot` / `Channelbag` APIs. | Use the compatibility wrapper in `scripts/blender-animation/_bpyx.py` (iterates `action.layers -> strips -> channelbags`). |
| **6** | **Cyclic Swim/Run hitches on loop restart** | Frame `0` and Frame `N` have slight position/quaternion mismatch or duplicate end frame played twice. | Audit with `scripts/blender-animation/loop_check.py` (require `< 2e-3` delta) and sample `cycle = t % 1` cleanly across `[0, Count - 1]`. |

---

## B. Roblox Runtime Animation Traps

| # | Symptom | Root Cause | Verified Fix |
| :-: | :--- | :--- | :--- |
| **7** | **R15 procedural script fails / throws error on `C0`/`C1`** | Modern Roblox R15 avatars use `AnimationConstraint` + `BallSocketConstraint` instead of `Motor6D`. | Write procedural offsets to `joint.Transform` inside `RunService.PreSimulation`, never `C0`/`C1`. |
| **8** | **`GetMarkerReachedSignal("Hit")` never fires** | Artist renamed the `Keyframe` (`Keyframe.Name = "Hit"`) instead of adding a `KeyframeMarker` child inside it. | Always author `KeyframeMarker` instances inside the keyframe (`keyframe:AddMarker(marker)`). |
| **9** | **Attack animation gets overridden by Walk/Idle** | `AnimationTrack.Priority` was left on `Core` or `Movement`. | Explicitly assign `Enum.AnimationPriority.Action` (`Action2..4` for combos/skills). |
| **10** | **`Bone.Transform` explodes or disappears rig (`NaN`)** | Division by zero or extreme scale/quaternion slerp produced `NaN` in `CFrame.Position`. | Guard every bone write with `if p.X == p.X and p.Y == p.Y and p.Z == p.Z and p.Magnitude < 200 then bone.Transform = target end`. |
| **11** | **Lower teeth clip straight through upper snout on bite** | Hardcoded excessive upward jaw pitch during strike phase. | Tune per-species `jaw_close_deg` to exact flush tooth occlusion and clamp `strike` plateau smoothly (`0.35..0.56`). |
| **12** | **Eating/interacting triggers sword/weapon swing** | Reuse of `Combo1` clip for non-combat interactions. | Route non-combat actions to a dedicated overlay (e.g. `Variant 5 EatMeat`) keeping smooth locomotion while only animating mouth/frontal curl. |

---

## C. Animation ↔ VFX Synchronization Traps

| # | Symptom | Root Cause | Verified Fix |
| :-: | :--- | :--- | :--- |
| **13** | **Weapon `Trail` or impact burst stays frozen at root instead of following skinned jaw/claw** | Trail/Attachment was parented to static `MeshPart` instead of a bone-synced anchor. | Bind `SkinAnchor_<Joint>` `Motor6D` updated same-frame via `ab.Motor.C0 = rootCf:ToObjectSpace(ab.Bone.TransformedWorldCFrame) * ab.AxisInv`, and resolve via `SkinAnchor_* -> Bone -> Motor6D`. |
| **14** | **Impact VFX spawns `3–5 studs` behind a fast-moving character** | Spawn `CFrame` was cached at `t = 0` before `task.delay(impactDelay)`. | Never cache spawn `CFrame` before a delay! Re-resolve `ResolveLiveWeaponCFrame()` **inside** the delayed callback, and pass a live `getAnchorCF()` function into multi-frame 3D phantom weapons. |
| **15** | **3D Phantom Weapon / Projectile faces backward (`180°` flipped)** | Blender `.glb` mesh exported facing `-Y` while Roblox `LookVector` is `-Z`. | Apply `CLOUD_YAW_FIX = CFrame.Angles(0, math.pi, 0)` on staged Blender VFX `MeshPart`s. |
| **16** | **Wide-wingspan creatures (Manta/Dragon) spawn gigantic `2.5×` VFX** | Scale calculated from `math.max(ext.X, ext.Y, ext.Z)` (wingspan). | Compute visual scale with `bodyDim = math.min(maxDim, (ext.X + ext.Y + ext.Z) * 0.46)`. |
| **17** | **Particles keep spraying at full speed during Hitstop** | Only animation slowed down; VFX `ParticleEmitter.TimeScale` and `Trail.Lifetime` were untouched. | Drive VFX via `EmitVFX.luau` and call `handle:freeze(hitstopSec)` (or `handle:setTimeScale(0.14)`) in lockstep with animation hitstop! |
| **18** | **Weapon `Trail` stays permanently ON after player gets stunned mid-swing** | Cleanup only hooked `track.Ended` or relied on `task.delay` without abort check. | Hook **both** `track.Stopped` (interruption) and `track.Ended`, plus check `rigModel.Parent` inside every delayed callback. |
| **19** | **Shockwave ring looks like a flat giant 2D sticker blocking camera** | Used `ParticleOrientation.FacingCamera` on large ring particle or overbright pure white `(255,255,255)`. | Use `ParticleOrientation.VelocityPerpendicular` for directional shockwaves, clamp `Brightness <= 1.38`, `LightEmission <= 0.42`, and keep faces unobstructed. |
| **20** | **Ranged 3D projectile looks like a muddy dark/black blob in daylight** | Melee shadow-shell darkening (`HSV V <= 0.54`) was accidentally applied to ranged projectiles. | Reserve shadow-shell darkening strictly for melee outer shells with bright fangs/edges; force ranged `Proj_*` to luminous high-saturation palettes (`HSV V >= 0.88`, `Neon` core + `ForceField` aura). |
