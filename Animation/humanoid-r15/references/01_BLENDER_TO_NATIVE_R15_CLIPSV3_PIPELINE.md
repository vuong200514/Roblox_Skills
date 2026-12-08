# 06 — Blender 5.2 → int16 `ClipsV3` → Native Roblox R15 Avatar Pipeline

Complete production runbook for authoring high-craft anime/sports/combat humanoid animations in **Blender 5.2+**, baking them into compact **int16-quantized `ClipsV3`** Luau modules, and driving **players' real Roblox R15 Avatars** (`AnimationConstraint | Motor6D`) at 120 FPS with **zero avatar loss** and **zero cross-owner Roblox `Animation` asset failures**.

---

## 1. Architecture Decision Matrix

| Target Rig | Recommended Runtime Architecture | Why |
| :--- | :--- | :--- |
| **Player Roblox R15 Avatars** (and friend-avatar NPC bots) | **Native R15 `ClipsV3` Driver** (`AnimationConstraint \| Motor6D` in `RunService.Stepped`) | Preserves 100% of player cosmetics (hair, hats, faces, clothes, Layered Clothing, bundles). Zero cross-owner `Animation` asset ID sanitization in live multiplayer. |
| **Custom Non-R15 Hero Creatures / Bosses** (25–59 bones) | **SkinnedMesh `Bone.Transform` `ClipsV3` Driver** (visual shell parented **outside** `Humanoid` in `workspace._Visuals` + `WeldConstraint`) | Full smooth-skinning deformation without Roblox `Animator` resetting `Bone.Transform` to identity every frame. |
| **Simple R15/R6 Emotes / Tools** (same-owner experience) | **Standard Roblox `Animator` / `AnimationTrack`** (`KeyframeMarker` events) | Built-in engine replication when `CreatorId == UploaderId`. |

> [!IMPORTANT]
> **Hard Rule:** NEVER hide a player's R15 body (`LocalTransparencyModifier = 1`) or swap a replacement SkinnedMesh shell onto player characters unless the user explicitly asks to override player avatars.

---

## 2. 1:1 R15-Proportioned Blender Authoring Rig & 3-Wave Roster

Author all humanoid animations in Blender on a **1:1 measured R15-proportioned reference rig** (`+X` Right, `+Y` Forward, `+Z` Up, turf at `Z = 0.000`):
- **Canonical Blocky R15 Measurements:** `HipHeight = 2.1924`, `Thigh = 0.9206`, `Shin = 1.0099`, `Sole = 0.2620`, `Torso = 2.1924..4.2904`, `Head = 4.35..5.51`, `Arm = ±16°` ergonomic A-pose outward slant (`arm_dir = (side * sin 16°, 0, -cos 16°)`).
- **38-Bone Kinematic Chain Mapped to R15's 15 Joints:**
  - Axial: `Pelvis`, `Spine_01`, `Spine_02`, `Spine_03`, `Neck_01`, `Neck_02`, `Head`
  - Arms (L/R): `Clavicle`, `UpperArm`, `Forearm`, `Hand` (+ optional leaf volume/twist helpers)
  - Legs (L/R): `Thigh`, `Shin`, `Foot` (+ optional `Toe` leaf)
- **3-Wave Athletic Roster Standard (21 Clips @ 30 FPS):**
  - **Wave 1 (6 Locomotion — `0.0000` loop closure):** Dual-phase Idles (`Idle_Predator` 72f + `Idle_Egoist` 90f), `Walk_Swagger` (30f), aggressive `37°–40°` forward-lean `Run_Sprint` (16f) & `Run_FlowDash` (14f) with crisp `90°` bent-elbow arm pump, `Run_Dribble` (18f).
  - **Wave 2 (7 Core Strikes/Skills):** Standing power shot, 3-tier height-resolved shots (`LowDrive`, `MidVolley`, true `360°` upside-down `HighBicycle360`), curve shot, dribble cut, slide tackle.
  - **Wave 3 (8 Aerial/Utility/Emotes):** Mid-air chest & foot traps, jumping header, heel flick, 3 distinct GK saves (`DiveSave`, `HighCatch`, `AcrobaticSave`), `FlowAwakening`.
- **Blender 5.2 Visual QA & MP4 Preview Safety:**
  - Always render 3-angle QA contact sheets (`Front / Side / 3/4`) and a 30-FPS H.264 preview MP4 to catch turf clipping, arm-into-torso intersections, or 1-frame FK→IK landing dips before exporting.
  - **Blender 5.2 VSE API:** Use `vscene.render.image_settings.media_type = "VIDEO"` (NOT removed `file_format = "FFMPEG"`) and `seq_ed.strips if hasattr(seq_ed, "strips") else seq_ed.sequences` (never `getattr(..., "strips") or sequences`, because an empty `strips` collection is falsy!).

---

## 3. Exact Pure-3×3 Baking & int16 `ClipsV3` Format

### Pure-3×3 Rest Conjugation (Zero Lever-Arm Distortion)
In Blender, convert each bone's `pose_bone.matrix_basis` into Roblox character-root space (`+X` Right, `+Y` Up, `-Z` Forward) using **pure 3×3 rest rotation ONLY** (NEVER include `head_local` translation in `rest_rot4`!):

```python
C_B2R = Matrix((
    (1.0,  0.0,  0.0, 0.0),
    (0.0,  0.0,  1.0, 0.0),
    (0.0, -1.0,  0.0, 0.0),
    (0.0,  0.0,  0.0, 1.0),
))
C_B2R_INV = C_B2R.inverted()

# Precompute pure 3x3 rest rotation for every animated bone:
r4 = bone.matrix_local.to_3x3().to_4x4()

# Per frame (cyclic clips sample 1..n_frames+1 so frame[0] == frame[-1] seamlessly):
# 1. Pelvis translation delta in Roblox space (3 x int16 = 6 bytes, PosScale = 2048 -> 0.00049 stud precision)
m_pelv = r4["Pelvis"] @ pb_pelv.matrix_basis @ r4_inv["Pelvis"]
p_pos = (C_B2R @ m_pelv @ C_B2R_INV).to_translation()

# 2. Each bone root-space delta rotation (4 x int16 = 8 bytes, QuatScale = 32767 -> 0.0017 deg precision)
m_rot = r4[jn] @ pb.matrix_basis.to_3x3().to_4x4() @ r4_inv[jn]
q = (C_B2R @ m_rot @ C_B2R_INV).to_quaternion().normalized()
if prev_q is not None and q.dot(prev_q) < 0.0:
    q = -q  # enforce hemisphere continuity for artifact-free SLERP!
```

- **Payload size:** `6 + 37 × 8 = 302 bytes/frame` (`-65%` smaller than `float32`, zero visual loss). Split large rosters across 2–3 Luau `ModuleScript`s (`LocoClips`, `ActionClips`, `Wave3Clips`) to stay well under Studio script-size limits.

---

## 4. Exact 38-Bone → 15-Joint Native R15 Retargeting Math

Because every baked `mr(j)` is a root-space delta rotation satisfying `Delta(Child) = Delta(Parent) * mr(Child)`, retargeting onto Roblox R15's 15 joints is **exact**:

1. **Root (`LowerTorso.Root`):** `CFrame.new(pPos * posScale) * mr(Pelvis)` where `posScale = math.clamp(humanoid.HipHeight / 2.1924, 0.70, 1.40)`.
2. **Axial Chain Composition:**
   - `Waist`: `mr(Spine_01) * mr(Spine_02) * mr(Spine_03)`
   - `Neck`: `mr(Neck_01) * mr(Neck_02) * mr(Head)` *(keep `Neck` rest conjugation as `CFrame.identity` so procedural `Neck.C0` head ball-tracking stacks cleanly on top!)*
3. **Telescoping `±α` A-Pose Arm Compensation (`α = 16°`):**
   - Let `ARM_REST_R = CFrame.Angles(0, 0, math.rad(16))`, `ARM_REST_L = CFrame.Angles(0, 0, -math.rad(16))`.
   - `RightShoulder = mr(Clavicle_R) * mr(UpperArm_R) * ARM_REST_R`
   - `RightElbow    = ARM_REST_R:Inverse() * mr(Forearm_R) * ARM_REST_R`
   - `RightWrist    = ARM_REST_R:Inverse() * mr(Hand_R) * ARM_REST_R`
   - *(Same with `ARM_REST_L` on the Left arm.)*
   - Proof: `ARM_REST * ARM_REST⁻¹` cancels telescopically along the chain so `W_R15(Hand) == W_Blender(Hand)` with **zero torso clipping** and **zero elbow axis skew**!
4. **Legs:** `Hip = mr(Thigh)`, `Knee = mr(Shin)`, `Ankle = mr(Foot)`.

---

## 5. Exact YZ-Plane X-Mirroring in Luau

Generate symmetric Left/Right GK dives, cuts, slides, and volleys from a single Blender clip with `0.00`-error symmetry:
1. Precompute `MIRROR_INDEX[i]` swapping `*_L <-> *_R` joint indices.
2. Negate Pelvis X: `Vector3.new(-px, py, pz)`.
3. Reflect root-space quaternion across the YZ plane: `(qx, qy, qz, qw) -> (qx, -qy, -qz, qw)` *(pitch around `+X` preserved, yaw `Y` & roll `Z` negated)*.
4. Apply `ARM_REST_L` / `ARM_REST_R` **after** mirrored sampling — because mirroring flips `+16°` into `-16°`, the A-pose compensation stays 100% exact!

---

## 6. Roblox Runtime Execution & Multiplayer Architecture

- **Hybrid Joint Support (`AnimationConstraint | Motor6D`):** Modern Studio R15 players use `AnimationConstraint` (reads `Attachment0.CFrame.Rotation`), while classic R15 / NPC bots use `Motor6D` (reads `C0.Rotation`). Bind BOTH (`inst:IsA("Motor6D") or inst:IsA("AnimationConstraint")`) and write `joint.Transform`.
- **Execution Slot (`RunService.Stepped`):** Runs strictly **after** Roblox's internal `Animator` step and **before** physics/render → `joint.Transform` sticks 100% with **zero flicker**, while still allowing background `ActionAnimations` `AnimationTrack` markers (VFX/SFX/BootTrails on real `LeftFoot`/`RightFoot`) to fire cleanly!
- **`ApplyDescription()` / `uniformBody` Resilience:** Hook `character.DescendantAdded` to rebind recreated joints immediately (re-applying `lastTransforms[name]` to prevent a 1-frame T-pose flash) and hook `humanoid:GetPropertyChangedSignal("HipHeight")` to keep `posScale` flush with the turf.
- **Multiplayer Remote Players:** Auto-attach with `isRemoteAuto = true` (velocity-driven locomotion) and expose `playOnCharacter(character, clipName, ...)` so replicated action broadcasts animate remote players' real R15 avatars too.

---

## 7. Crisp 1:1 Playback Timing & Transition-Only Crossfade Law

Never stack arbitrary `>1.15×` multipliers AND never apply a continuous low-pass `prev:Lerp(target, small)` filter every frame (which smears fast strikes into sluggish slow-motion):
- **Transition-Only Crossfade:** Track `transitionRemain` (`0.14s` on locomotion clip switch, `0.08s` on action start, `0.12s` on action end). Apply `blend = math.clamp(1 - math.exp(-dt * blendRate), 0.10, 1.0)` **only** while `transitionRemain > 0`; during steady-state playback use **`blend = 1.0`** for razor-sharp 1:1 keyframes.
- **Anchor Divisors to Real `WalkSpeed` / `RunSpeed`:**
  - `Idle`: `0.88×`, tracking idle dwell strictly via `dt` inside `Stepped` (NEVER `+= 1/60` in `RenderStepped`, which runs `2–4×` too fast on `120–240Hz` monitors!).
  - `Walk`: `planarSpeed / (WalkSpeed * 1.03)` (`~0.97×` natural stride).
  - `Run_Sprint`: `planarSpeed / (RunSpeed * 1.04)` (`~0.96×`, matching `RunCycleDuration ≈ 0.56s`).
  - `Run_Dribble`: `planarSpeed / RunSpeed` (`~1.00×`).
  - `Run_FlowDash`: trigger **only** when `isFlowBoost == true or planarSpeed >= RunSpeed + 3.5`, at `planarSpeed / (RunSpeed + 4.0)` (`~0.98×`).
  - **Actions (`ACTION_MAP`):** `0.94× – 1.02×` (quick passes `1.06–1.08×`), action fade-in `dt * 18`, fade-out over last `0.16s`.

---

## 8. Packaging, Upload & Live Play Solo Verification

- **Rojo `.rbxm` Packaging (Windows PowerShell 5.1):** Write temp `*.project.json` as UTF-8 **without BOM** (`[System.IO.File]::WriteAllText(..., [System.Text.UTF8Encoding]::new($false))`) before `rojo build`.
- **Open Cloud `.rbxm` Upload (`open_cloud_invoke`):** **Omit `contentType`** so Studio MCP auto-detects the native `.rbxm` MIME type (passing `application/octet-stream` returns `400 INVALID_ARGUMENT`).
- **Mandatory Play Solo Sign-Off:**
  1. `0` console errors on Server & Client; `15/15` player R15 parts visible (`LocalTransparencyModifier == 0`, `Shirt`/`Pants`/`Accessories` intact).
  2. `15/15` joints bound (`AnimationConstraint` or `Motor6D`) and `Stepped` wall-clock `sumDt / wall ≈ 1.00×`.
  3. Live pose probes pass on player's real R15 avatar: Idle feet flush (`±0.03` studs), Sprint forward lean (`35–42°`) & arms outside torso (`|HandX| > 1.3`), Bicycle360 inverted (`UpY < -0.8`), L/R GK Dive mirror symmetric to `0.01`.
