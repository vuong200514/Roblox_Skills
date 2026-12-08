# 05 — Custom Rigging & Anatomical Part-Decomposition Playbook

> **Why Auto-Riggers Fail on Custom Characters & Creatures:** Mixamo, Rigify defaults, and blind automatic weights collapse wing chains, invert jaws, rip necks off curved bodies, weld crab claws shut, and tear multi-material seams wide open.
> This playbook codifies the **complete first-principles theory + production mathematics** for analyzing **ANY custom 3D mesh** (humanoid, quadruped, dragon, shark, mech, crab, octopus, boss, articulated weapon) and building a **zero-tear, zero-detachment custom skeleton** in Blender -> Roblox.

---

## 1. Phase 0 — Anatomical Part-Decomposition Protocol (BEFORE Placing Any Bone!)

Never start placing bones blindly! First inspect the mesh in **straight neutral rest pose** (Front, Side, Top, Bottom `-70°`) and classify **every geometric sub-part** into one of **8 Biomechanical Motion Classes**:

| Class | Motion Role | Bone Strategy | Weighting Strategy |
| :--- | :--- | :--- | :--- |
| **1. Rigid Core Hull** | Torso, carapace, chassis, pelvis | `Root` (at body CoM, NOT tail-shifted bbox center!) -> `Spine_01` | `100%` `Spine_01` (or smooth `Spine_01..03` bend if flexible torso) |
| **2. Axial Flex Chain** | Spine, neck (`Neck_01..02`), tail (`Tail_01..04`) | Continuous chain along **core hull centerline** (`core_median_z`) | 1D parametric smooth blend `smooth_weights_1d(polyline_u)` with inner **`18–22%`** pinned `100%` to parent! |
| **3. Hinged Bite / Pincer** | `Jaw`, `MandibleL/R`, `ClawOuter` / `ClawInner` | Dedicated pivot at **true mechanical hinge** (back of jaw / wrist joint); axis strictly forward (`j_tip_y > j_piv_y`) | **Intentional articulated split allowed**; teeth/fangs/eyes get single-bone rigid weight (no rubber stretching!) |
| **4. 3-Joint Articulated Limb** | Arms, legs, flippers, claws, wings | Exact 3-4 bone chain (`Shoulder/Hip -> Elbow/Knee -> Wrist/Ankle -> Hand/Foot/Digits`) from measured 3D joint bends | Penetrate root `>= 1.0` stud into torso; pin inner `20%` socket ring `100%` to `Spine_01`; smooth falloff across bend zones |
| **5. Spanwise Aerofoil / Fin** | Wings (`PecL/R_01..03`, `WingMidL/R`), caudal flukes | Order pivots strictly from midline **`abs(x)` inner -> outer** (`_wing_chain_pivots`) so root & tip never invert! | Smooth spanwise weight blend; thin single-sheet membranes split to a `DoubleSided` part by bone-weight share |
| **6. Soft-Body Tentacles / Ribbons** | `Arm_01..08_01..05`, jellyfish whips, tails, capes, hair | `4–6` uniform segments per strand along true 3D centerline curve | **Weld proxy copy (`remove_doubles`) -> compute smooth 5-bone weights -> KDTree transfer** back to multi-material render mesh (`0` seam splits!) |
| **7. Mechanical / Turret / Weapon** | Dorsal cannons, revolving turrets, shields, spears, helmets | Rigid child bone (`Turret -> CannonL/R`, `WeaponGrip`, `ShieldBone`) | **`100%` rigid single-bone weight** (NEVER split solid shields/swords into movable claw halves!) |
| **8. Floating / Orbiting Ornaments** | Hovering lanterns, halo rings, drones, floating runes | Independent child bone parented to `Head` or `Spine_01` (NEVER merged into floor limbs/tentacles!) | `100%` single-bone rigid weight so it orbits cleanly without stretching |

### Mandatory Pre-Rig Orientation & Mesh Hygiene Checklist
1. **`[AUTO-ORIENT]` Canonical Forward (`+Y` Blender -> `-Z` Roblox):**
   - Measure centroid `y_front` (`Head`/`Jaw`/`Eyes`) vs `y_rear` (`Tail`/`Pelvis`). If `y_front < y_rear`, rotate entire rig root `180°` around Z and apply transform (`Ctrl+A -> Rotation`) **before** computing any bone coordinates!
2. **Place `Root` Under Core Body Center (Not Bounding Box Center):**
   - Long tails, spears, or wings shift the bounding box center backward; exporting the root at bbox center makes the character swing around its tail when turning! Place `Root` directly under the torso/pelvis mass center.
3. **Never Trust Raw `L`/`R` Suffixes After Orientation Flips:**
   - Compute lateral sign directly from bone X position: `sx = +1 if bone_x >= 0 else -1` (`combat_rig_kinematics.bone_sx(positions, bone)`). This guarantees `rz = +sx * deg` **always** sweeps left and right limbs symmetrically forward!

---

## 2. Exact Pivot Placement Mathematics (Zero Detachment Laws)

### Law 2.1 — Core-Corridor Bone Z (`core_median_z`)
Tall dorsal crests, antlers, crowns, dorsal cannons, or downward tusks skew naive bounding-box averages vertically!
- **Failure Mode:** Averaging `Head + Antlers` raises `Neck_01.Z` by `+1.5..+2.3` studs above the real neck. Pitching the head swings the neck on a giant arc and **rips the neck clean out of the shoulders**.
- **Exact Algorithm (`scripts/custom-rigging/custom_auto_rigger_reference.py`):**
  1. Filter vertices belonging ONLY to the **core neck/spine tube** (`neck_only_recs`, excluding dorsal/crest/horn/tusk materials and vertices outside the core lateral corridor `|x| <= core_r`).
  2. Set each spine/neck/head bone's `Z` to the **median Z** (`core_median_z`) of vertices inside a local Y-slice `[y - dy, y + dy]`.
  3. Extend the neck/tail geometry `>= 1.0` stud inside the torso volume before skinning.

### Law 2.2 — True Jaw Hinge & Rest Occlusion Measurement (`measure_rest_jaw_close_deg`)
- **Bone Axis Rule:** Always point the `Jaw` bone strictly forward (`j_tip_y > j_piv_y`). Never anchor the jaw pivot using a long spear/horn snout (`y_head`) — anchor at the **rear temporomandibular hinge** where the lower jaw meets the skull base!
- **Flush Bite Angle:** Measure rest mouth opening by comparing the **6th-percentile non-tooth upper lip** vs **90th-percentile lower gumline** across snout interval `[0.66..0.97]` (strictly excluding long fangs/tusks!).
  - Closed-mouth rest meshes measure `~0°` (preventing `+28°` skull-jamming clips!).
  - Wide bites combine **2-part motion**: subtle upper-skull/neck lift (`15°–22°`) + lower-jaw drop (`55°–65°`) = dynamic `74°–82°` apex gape while keeping the torso level (`|spine_pitch| <= 6°`).

### Law 2.3 — T-Pose Limb Lowering Pivot Rule
- When lowering a horizontal T-pose arm/wing/flipper into an A-pose or relaxed pose, rotate around the **lower edge of the root joint**, NOT the vertical middle of the shoulder! Rotating around the middle swings the underside inward into the chest, creating inverted armpit faces.

### Law 2.4 — Articulated Split Pincers vs Solid Weapons (`rig_crab_cheliped_pincer`)
- **2-Fingered Pincers / Scissors:** Run 2-Means clustering ONLY on the distal tip zone (`u >= 0.58` from wrist hinge) to split vertices cleanly into movable `ClawOuter` (dactyl) and fixed `ClawInner` (pollex), enabling crisp `70°–80°` open -> `1°–9°` clamped snap!
- **Solid Shields / Swords / Hammers:** Keep `100%` single rigid mesh on the wrist/weapon bone — NEVER run claw-splitting logic on solid weapons!

---

## 3. Exact Smooth-Skinning Weight Mathematics (Zero Seam Tear Laws)

### Law 3.1 — Position-Only Continuous Weight Fields (`L1 diff == 0.0000`)
**THE #1 CAUSE OF SEAM TEARS IN ROBLOX SKINNED MESHES:**
> If two vertices share the same 3D coordinate (`dist < 0.008`) across a UV seam, material split (`__SocketDark`, armor trim), or sub-part border (`orig_joint == "Head"` vs `"Neck"`), and receive different bone weights (`L1 diff > 0.05`), the mesh **splits open visibly** the moment the skeleton poses!

**Exact Prevention Rules:**
1. **Compute weights purely from 3D vertex coordinates `v.co`** along continuous bone chain polylines `u = polyline_u(v.co, chain_pts)` using cubic Hermite / Gaussian falloff (`smooth_weights_1d`).
2. **NEVER** write conditional weight branches like `if material == "SocketDark":` or `if orig_joint == "Head":` across shared geometry borders!
3. **Parent-Pinned Inner `20%` Socket Ring:** For every appendage (neck, arm, leg, flipper, wing, tail), vertices with `u <= 0.18..0.22` MUST be weighted **`100.0%` to `Spine_01`** (or the immediate immobile parent) so the torso socket boundary never pulls apart under extreme poses.
4. **Cross-Body Saddles / Chest Harnesses:** Split vertices symmetrically by lateral sign (`p.x >= 0` -> Left, `p.x < 0` -> Right) and pin the midline band `|x| <= 0.22 * half_width` `100%` to `Spine_01`.
5. **Multi-Material Tentacles & Layered Appendages (`scripts/custom-rigging/tentacle_kdtree_seam_repair.py`):**
   - Duplicate the appendage mesh -> weld coincident vertices (`bmesh.ops.remove_doubles(dist=0.075)`) -> assign smooth 5-bone weights on the single welded proxy -> transfer weights back to EVERY vertex of the multi-material render mesh (including decorative bands/suckers/rings!) via `mathutils.kdtree.KDTree` nearest-vertex lookup!
6. **Loose Rigid Shells (Teeth, Fangs, Eyes, Gems, Rigid Claws):** Assign every vertex in the connected loose island the **same single bone weight** (computed at the island's centroid) so teeth and eyes never stretch like taffy!
7. **Strict 4-Bone Influence Cap & Normalization:** Always execute `limit_total(limit=4)` followed by `normalize_all()` on every mesh object before export ($\sum w_i = 1.0000$, $k \le 4$).

---

## 4. Custom Rig Blueprints by Archetype

| Archetype | Bone Count | Core Hierarchy Blueprint | Special Rigging Rules |
| :--- | :---: | :--- | :--- |
| **Humanoid / Stylized Hero (R15)** | `15–24` | `Root -> LowerTorso -> UpperTorso -> Neck -> Head (+ Jaw/Hair/Cape)`; `UpperArm -> LowerArm -> Hand (+ WeaponGrip)`; `UpperLeg -> LowerLeg -> Foot` | Use `AnimationConstraint` + `BallSocketConstraint` (write offsets to `joint.Transform` in `PreSimulation`); keep `Head` yaw small (`±4°` on thick necks), drive big turns from torso! |
| **Quadruped / Beast** | `28–36` | `Root -> Spine_01..03 -> Neck_01..02 -> Head -> Jaw`; `4 × (Shoulder/Hip -> Upper -> Lower -> Paw -> Toe)`; `Tail_01..04` | See [`scripts/custom-rigging/quadruped_rig.py`](../scripts/custom-rigging/quadruped_rig.py). Ensure rear leg hock (`Ankle`) bends backward accurately! |
| **Winged / Avian / Dragon** | `34–48` | `Spine_01..03 -> Neck_01..02 -> Head -> Jaw`; `WingL/R_01 (Shoulder) -> 02 (Elbow) -> 03 (Wrist) -> 04 (Tip)`; `LegL/R_01..03`; `Tail_01..04` | Order wing pivots strictly by `abs(x)` inner->outer; roll front-facing wing sheets for flight; blend chest->wing shoulder over `~1.0` stud; single-sheet feathers go in `DoubleSided` sub-part! |
| **Aquatic / Shark / Leviathan** | `28–38` | `Spine_01..03 -> Neck_01 -> Head -> Jaw (+ GillL/R)`; `Dorsal_01..02`; `PecL/R_01..03`; `PelvicL/R`; `Tail_01..04 -> CaudalUpper/Lower` | `~1.15` wavelength travelling S-wave snout-to-fluke; rigid fangs on `Jaw`/`Head`; `core_median_z` excluding tall dorsal fins! |
| **Crustacean / Spider / Multi-Limb** | `35–44` | `Spine_01 -> Head (+ Turret)`; `2 × (Shoulder -> Forearm -> ClawOuter + ClawInner)`; `6–8 × (Leg1..4L/R_Hip -> Knee -> Tip)` | 2-Means split pincers on `u >= 0.58`; alternating tripod gait phases `(leg-1)*(π-0.24) + (R? π : 0)`! |
| **Cephalopod / Medusa / Soft-Body** | `42–59` | `Spine_01 -> BellCrown + BellRimF/B/L/R`; `8 × (Arm_01..08_01..05)` | Mandatory welded proxy + KDTree tentacle weight transfer (`0` seam splits); bury tentacle roots deep inside muscular collar skirt (`0.000` gap)! |
| **Mecha / Boss / Articulated Weapon** | `20–40` | `Root -> Chassis -> Torso -> Turret -> CannonL/R`; rigid armor limb plates + piston/thruster bones | `100%` rigid single-bone weights on metal plates; zero organic squash/stretch; add `SkinAnchor_MuzzleL/R` & `SkinAnchor_Thruster*` for VFX! |
| **Secondary Cloth / Cape / Hair** | `+4–12` | `Spine_Upper -> Cape_01..04` (or `CapeL/C/R_01..03`); `Head -> Hair_01..03` | Progressive phase lag (`0.25–0.45 rad`/segment) behind parent motion for natural follow-through; clamp forward angle to prevent clipping through torso! |

---

## 5. Mandatory Custom Rig QA Gates (Zero-Defect Sign-Off)

Every custom rig MUST pass ALL 5 automated & visual checks before animation authoring or Roblox upload:

1. **Structural & Weight Audit (`rig_check.py`):**
   - `unweighted_verts == 0`, `max_influences <= 4`, `unnormalized_verts == 0`, clean bone rolls, zero duplicate bone names.
2. **Extreme Pose Deformation & Stretch Audit (`stress_poses.py`):**
   - Pose every joint to extreme combat angles (`±45°–75°`). Measure triangle stretch ratio — **any visible facet stretching `> 30%` reads as a visual glitch** and MUST be re-weighted!
3. **Coincident-Vertex Seam & Steep Pivot Audit (`scripts/skinned-pipeline/audit_posed_seams.py`):**
   - Require **`pivot_issues == 0`** and **`seam_tear_issues == 0`** (`weight L1 diff <= 0.85` across all non-intentional coincident seams `< 0.008` studs apart).
4. **Roblox Scale & Assembly Verification:**
   - Anchor `RootPart` ONLY (Roblox skinning only deforms parts inside `RootPart`'s assembly!).
   - Test rig at **`0.5×`**, **`1.0×`**, **`2.0×`**, and **`3.0×`** scale (`Model:ScaleTo` does NOT scale `PointLight.Range` or `ParticleEmitter.ZOffset`).
   - Confirm `Head.Z < Tail.Z` in live Roblox Studio (`0` reversed rigs) and verify every `SkinAnchor_<Joint>` tracks `Bone.TransformedWorldCFrame` with `< 0.005` stud drift!
5. **Reference Scripts Included in This Skill:**
   - [`scripts/custom-rigging/custom_auto_rigger_reference.py`](../scripts/custom-rigging/custom_auto_rigger_reference.py) — Full multi-archetype custom smooth-skinned auto-rigger reference.
   - [`scripts/custom-rigging/tentacle_kdtree_seam_repair.py`](../scripts/custom-rigging/tentacle_kdtree_seam_repair.py) — Welded proxy + KDTree seam-repair reference.
   - [`scripts/custom-rigging/quadruped_rig.py`](../scripts/custom-rigging/quadruped_rig.py) — Quadruped custom skeleton builder reference.
   - [`scripts/skinned-pipeline/combat_rig_kinematics.py`](../scripts/skinned-pipeline/combat_rig_kinematics.py) — Jaw occlusion, pincer split, sign-safe `bone_sx()`, 4-phase strike math.
