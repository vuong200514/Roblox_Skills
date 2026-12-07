# 01 — Smooth-Skinned Multi-Bone Rigging Manual (`25–59` Bones Standard)

> **Goal:** Build zero-tear, zero-detachment smooth-skinned rigs in Blender and export them cleanly to Roblox (`MeshPart` + `Bone` hierarchy + `SkinAnchor_*` proxy `Motor6D`s) with **100% parity across all evolution/LOD stages**.

---

## 1. Biomechanical Bone Archetypes (`25–59` Real Bones)

Never use coarse rigid rigs or unarticulated limbs for hero creatures/characters. Decompose skeletons according to real anatomy:

| Archetype | Bone Count | Mandatory Bone Chains |
| :--- | :---: | :--- |
| **Apex Sharks / Pelagic Predators / Leviathans** | `28–38` | `Spine_01..03`, `Neck_01`, `Head`, `Jaw`, flaring `GillL/R`, `Dorsal_01..02`, 3-joint `PecL/R_01..03`, `PelvicL/R`, 4-seg `Tail_01..04`, `CaudalUpper`, `CaudalLower` |
| **World-Turtles / Pinnipeds / Armored Reptiles** | `30–40` | Carapace `Spine_01`, revolving `Turret`, recoil `CannonL/R`, `Neck_01 -> Neck_02 -> Head`, `Jaw` + `MandibleL/R`, 3-seg `Tail_01..03`, `4 × 4-bone` limbs (`FlipperFL/FR/BL/BR_01..04`) |
| **Medusae / Cephalopods / Krakens** | `42–59` | `Spine_01`, `BellCrown`, 4 radial jet lobes (`BellRimF/B/L/R`), optional secondary wings, and `8 × 5-bone` tentacles (`Arm_01..08_01..05`) |
| **Crustaceans / Mantis / Armored Walkers** | `35–42` | `Spine_01`, `Head`, optional `Turret`, 4-bone articulated pincer/raptorial arms (`Shoulder -> Forearm -> ClawOuter + ClawInner`), and `6–8 × 3-joint` tripod-gait legs (`Leg1..4L/R_Hip/Knee/Tip`) |
| **Multi-Head Hydras / Multi-Wing Gliders** | `36–52` | `Spine_01..03`, `Head`+`Jaw` + `HeadL/R`+`JawL/R`, `PectoralFinL/R_01..03` + phase-lagged `WingMidL/R_01..03`, 4-seg `Tail_01..04` |
| **Humanoid R15 / R6** | `15` / `6` | Standard Roblox R15 (`LowerTorso`, `UpperTorso`, `Head`, `Left/RightUpperArm/LowerArm/Hand`, `Left/RightUpperLeg/LowerLeg/Foot`) or R6 (`Torso`, `Head`, 4 limbs). See [`references/CONSOLIDATED_CRAFT_MANUAL.md`](CONSOLIDATED_CRAFT_MANUAL.md) |

---

## 2. Canonical Orientation Lock (`[AUTO-ORIENT]`)

### Coordinate System Conversion
- **Blender canonical forward:** **`+Y`** (snout/face points toward `+Y`, tail toward `-Y`, up is `+Z`, right is `+X`).
- **Roblox canonical forward:** **`-Z`** (`root.CFrame.LookVector == (0, 0, -1)` in object space, up is `+Y`, right is `+X`).
- When importing `.glb` / `.fbx` from Blender into Roblox via Open Cloud / Studio, Blender `+Y` maps cleanly onto Roblox `-Z` **only if the source rig is oriented to `+Y` before bone construction**.

### Mandatory `[AUTO-ORIENT]` Check Before Rigging
Never assume an incoming mesh faces `+Y` (many procedural builders export `-Y` snout!):
1. Compute the centroid `y_front` of head/jaw/eye/snout mesh parts and `y_rear` of tail/fluke/posterior mesh parts.
2. If `y_front < y_rear`, rotate the entire mesh root **`180°` around Z** and apply transform (`Ctrl+A -> Rotation`) **before** placing any bones or computing weights.
3. Verify after Roblox import that `Head` / `Jaw` local Z is negative (`relHead.Z < relTail.Z`) so **0% of models swim or run backward (zero moonwalking)**.

---

## 3. Zero-Tear & Zero-Detachment Skinning Rules

These 5 rules eliminate `99%+` of rigging defects in Roblox Skinned MeshParts:

### Rule 3.1 — Core-Corridor Bone Z (`core_median_z`)
- When computing `Spine_01`, `Neck_01`, `Neck_02`, and `Head` pivot heights (`Z` in Blender), sample **only core hull/neck vertices** (`neck_only_recs`).
- **Strictly exclude** tall dorsal crests, crystals, antlers, crowns, dorsal cannons, or downward tusks!
- **Why:** If a high dorsal spire biases `Neck_01.Z` upward by `0.5m`, rotating `Neck_01` swings the neck on a huge off-axis radius, tearing the neck right out of the torso.

### Rule 3.2 — Parent-Pinned Inner `20%` Socket Skinning
- Physically penetrate limb, neck, fin, and tail geometry deep inside the parent torso/socket volume.
- Compute 1D normalized distance `u ∈ [0, 1]` along the 3D bone chain polyline (`polyline_u(v.co, chain_pts)`).
- Pin every vertex in the inner **`u <= 0.18..0.22`** root socket ring **`100.0%` to `Spine_01`** (or the immediate immobile parent bone), then transition smoothly with cubic Hermite (`smooth_weights_1d`) into `Bone_01 -> Bone_02 -> ...`.
- **Result:** Even under `60°+` extreme bite or turn poses, the socket edge stays watertight with zero visible gap.

### Rule 3.3 — Unified Continuous Weight Fields Across Shared Seams
- **NEVER** branch vertex weight logic on material name (`SocketDark`, `ArmorTrim`) or sub-object name (`orig_joint`) across vertices that share coincident 3D positions!
- If two polygons share an edge (`dist < 1e-4`) and receive different bone weights, the mesh **splits open like paper** as soon as the skeleton bends.
- **Saddles / Harnesses / Cross-Body Armor:** Split vertices symmetrically by `±X` sign and pin the midline band (`|X| < eps`) `100%` to `Spine_01`.
- **Multi-Material Tentacles / Layered Appendages:** Weld a temporary proxy mesh (`Merge by Distance`), compute continuous 5-bone smooth weights along the welded tentacle centerline, then transfer weights back to the multi-material render mesh via `mathutils.kdtree.KDTree` nearest-vertex lookup (`extract_welded_tentacles`).
- **Intentional Articulated Splits (Allowed Exceptions):** Only true hinged/mechanical seams may split cleanly: `Jaw`, `MandibleL/R`, `ClawOuter/InnerL/R`, `Turret`, `CannonL/R`.

### Rule 3.4 — Strict 4-Bone Influence Cap & Normalization
- Roblox's GPU skinning shader supports **at most 4 bone influences per vertex**.
- Always run Blender's `limit_total(limit=4)` followed by `normalize_all(lock_active=False)` on every mesh object before export so every vertex satisfies:
  $$\sum_{i=1}^{k} w_i = 1.0000, \quad k \le 4, \quad w_i \ge 0$$

### Rule 3.5 — `SkinAnchor_<Joint>` Bone-Proxy Preparation (For VFX & Trail Sync)
- Every gameplay/VFX-relevant bone (`Head`, `Jaw`, `PectoralFinL/R`, `FlipperFL/FR`, `MandibleL/R`, `Turret`, `CannonL/R`, `WingMidL/R`, `Tail_01..03`) should have a companion lightweight invisible `BasePart` (`Transparency = 1`, `CanCollide = false`, `CanQuery = false`, `CanTouch = false`, `Massless = true`) attached to `PrimaryPart` via a `Motor6D` tagged with attribute:
  ```luau
  motor:SetAttribute("SkinAnchor", "Jaw") -- exact Bone name
  ```
- At runtime, `SkinAnimationSampler.luau` updates `motor.C0` every frame from `bone.TransformedWorldCFrame` — allowing `Trail`, `Beam`, `Attachment`, and 3D Phantom Weapon VFX to lock seamlessly onto Smooth-Skinned bones at `120 FPS`!

---

## 4. Export Metadata Sidecar (`_rig_meta.json`)

Every rigged model exports a tiny JSON sidecar alongside its `.glb` so VFX and combat scripts know exact anatomical offsets without hardcoding guesses:

```json
{
  "species_key": "ExampleLeviathan_Evo2",
  "forward_axis": "-Z",
  "bone_count": 36,
  "muzzle_offset": [0.0, 0.12, -3.45],
  "joints": {
    "Jaw": { "parent": "Head", "pivot": [0.0, -0.18, -2.42] },
    "PectoralFinL": { "parent": "Spine_01", "pivot": [-1.25, -0.35, -0.60] },
    "Turret": { "parent": "Spine_01", "pivot": [0.0, 1.40, 0.15] }
  }
}
```

---

## 5. Mandatory Automated Verification Commands

```powershell
# 1. Single-rig structural check (weights, >4 influences, zero-weight verts, bone rolls)
blender -b rig.blend --python scripts/blender-character-rigging/rig_check.py

# 2. Automated extreme-pose deformation stress test
blender -b rig.blend --python scripts/blender-character-rigging/stress_poses.py

# 3. Batch posed seam-tear & steep-pivot audit across exported GLBs
blender -b --factory-startup -P scripts/skinned-pipeline/audit_posed_seams.py -- --studio-dir ./studio --build-dir ./build
```

**Pass Criteria (Zero Exceptions):**
- `pivot_issues == 0` (no steep vertical neck/jaw pivot jumps)
- `seam_tear_issues == 0` (no coincident-vertex weight divergence outside intentional mechanical splits)
- `max_influences <= 4` and `unweighted_verts == 0`
- `reversed_forward == 0`
