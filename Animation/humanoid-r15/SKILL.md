---
name: humanoid-r15-animation
description: >-
  Complete production-grade Humanoid / Player Animation pipeline from Blender 5.2+
  to Native Roblox R15 Avatars (preserving players' own hair, clothes, hats, faces,
  and accessories with ZERO mesh swap). Covers int16 ClipsV3 baking, hybrid
  AnimationConstraint | Motor6D retargeting in RunService.Stepped, telescoping
  A-pose arm compensation, YZ-plane X-mirroring, crisp 1:1 athletic timing,
  transition-only crossfade, and the full Blue Lock / Ao Ashi / Captain Tsubasa /
  Pro 120fps / REMATCH motion & choreography knowledge base.
---

# Humanoid & Native Roblox R15 Avatar Animation Suite

> **Scope Distinction:** This folder (`Animation/humanoid-r15/`) is strictly for **humanoid characters & players' native Roblox R15 avatars**. For custom multi-limb monsters, sea creatures, dragons, or SkinnedMesh boss rigs, use the parent [`../SKILL.md`](../SKILL.md) custom-rig pipeline.

---

## Progressive-Disclosure Index (Load Only What You Need)

| Task / Need | Load This File |
| :--- | :--- |
| **Motion & Choreography Knowledge Base (Blue Lock Anime/Manga, Ao Ashi, Tsubasa, Pro 120fps, REMATCH, 88-Clip Blueprint & R15 Angle Tables)** | [`knowledge/00_MOTION_KNOWLEDGE_INDEX.md`](knowledge/00_MOTION_KNOWLEDGE_INDEX.md) (`01`–`04` full motion bibles) |
| **End-to-End Blender 5.2 -> int16 `ClipsV3` -> Native Roblox R15 Avatar Pipeline** | [`references/01_BLENDER_TO_NATIVE_R15_CLIPSV3_PIPELINE.md`](references/01_BLENDER_TO_NATIVE_R15_CLIPSV3_PIPELINE.md) |
| **int16 `ClipsV3` Binary Spec, Pure 3×3 Rest-Rotation Baking & Blender 5.x Action Slots** | [`references/02_INT16_CLIPSV3_AND_BAKING_SPEC.md`](references/02_INT16_CLIPSV3_AND_BAKING_SPEC.md) |
| **Native R15 Retargeting & Timing Troubleshooting (Top 7 Traps)** | [`references/03_R15_RETARGETING_TROUBLESHOOTING.md`](references/03_R15_RETARGETING_TROUBLESHOOTING.md) |
| **Production Luau Runtime Driver (`--!strict` + `--!native`, 15 R15 Joints)** | [`templates/luau/NativeR15ClipsV3Driver.luau`](templates/luau/NativeR15ClipsV3Driver.luau) |
| **Reference Blender 5.2 Rig, Action Clips & int16 `ClipsV3` Exporter Scripts** | [`scripts/blender/build_smooth_blocky_rig.py`](scripts/blender/build_smooth_blocky_rig.py), [`build_smooth_blocky_actions.py`](scripts/blender/build_smooth_blocky_actions.py), [`build_smooth_blocky_wave3.py`](scripts/blender/build_smooth_blocky_wave3.py), [`export_smooth_blocky_roblox.py`](scripts/blender/export_smooth_blocky_roblox.py) |

---

## Mandatory Humanoid / Native R15 Laws

1. **Preserve Players' Real Roblox R15 Avatars (Zero Mesh Swap):**
   - **NEVER** hide a player's R15 body (`LocalTransparencyModifier = 1`) or swap it with a custom SkinnedMesh shell.
   - Players MUST bring their own Roblox R15 avatar (hair, clothes, hats, faces, Layered Clothing, accessories) into the game.
   - Retarget Blender `ClipsV3` directly onto all **15 native R15 joints** (`Root`, `Waist`, `Neck`, `Left/RightShoulder`, `Left/RightElbow`, `Left/RightWrist`, `Left/RightHip`, `Left/RightKnee`, `Left/RightAnkle`).
2. **Hybrid `AnimationConstraint | Motor6D` + `RunService.Stepped` Slot:**
   - Modern Roblox Studio R15 players use `AnimationConstraint` (with `Attachment0.CFrame.Rotation`), while classic R15 / NPC rigs may use `Motor6D` (`C0.Rotation`). Bind **both**!
   - Write `joint.Transform` inside **`RunService.Stepped`** (strictly after Roblox's internal `Animator` step and before physics/render) so `Animator` never flickers back while `AnimationTrack` markers / VFX / SFX keep firing.
   - Hook `DescendantAdded` and `Humanoid:GetPropertyChangedSignal("HipHeight")` so joint bindings and Pelvis height scaling (`HipHeight / 2.1924`) survive `ApplyDescription()`.
3. **Pure 3×3 Rest-Rotation Baking & Telescoping A-Pose Compensation:**
   - When baking Blender `ClipsV3`, ALWAYS extract pure 3×3 rest rotation (`r4 = bone.matrix_local.to_3x3().to_4x4()`), NEVER `head_local` translation.
   - If the Blender authoring rig uses `±α` A-pose arms (e.g. `±16°`), apply exact telescoping compensation (`Shoulder = Clavicle * UpperArm * A_side`, `Elbow = A_side⁻¹ * Forearm * A_side`, `Wrist = A_side⁻¹ * Hand * A_side`) so `A * A⁻¹` cancels along the arm chain with zero chest clipping.
   - Enforce quaternion hemisphere continuity (`q.dot(prev_q) >= 0`) and YZ-plane X-mirroring (`(x,y,z,w) -> (x,-y,-z,w)`) for symmetric left/right clips.
4. **Crisp 1:1 Athletic Timing & Transition-Only Crossfade:**
   - Never inflate locomotion/action speeds (`>1.15×`) AND never apply continuous per-frame low-pass `prev:Lerp(target, small)` blending (makes clips look mushy/slow-mo).
   - Anchor Walk/Run playback divisors 1:1 to real `WalkSpeed` / `RunSpeed` (`~0.96×–1.00×`), track idle dwell via `dt` (`0.88×`, NEVER `+= 1/60` in `RenderStepped`), keep Actions near `0.94×–1.02×`, and crossfade **only** during a short `transitionRemain` window (`0.08–0.14s`; `blend = 1.0` in steady state).
5. **Play Solo Native R15 Verification Gate (Mandatory Before Done):**
   - `0` Client & Server console errors.
   - `15/15` R15 parts visible (`LocalTransparencyModifier == 0`, Shirt/Pants/Accessories preserved) and `15/15` joints (`AnimationConstraint` or `Motor6D`) bound.
   - Wall-clock `RunService.Stepped` check confirms `sumDt / wall ≈ 1.00x` (zero double-stepping).
   - Live pose checks confirm grounded Idle (`FootBot ≈ 0`), proper sprint lean (`~37°–40°`), zero chest clipping, exact left/right mirror symmetry, and crisp tempo.
