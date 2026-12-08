# Shark Empire — V27 Smooth-Skinned Rigging, `ClipsV3` Binary & Runtime Sync Playbook

> Authoritative technical reference distilled verbatim from `build_skinned_v4.py`, `build_skinned_v5_all.py`, `se_combat_rig_kinematics.py`, `build_b1..b6_master_skinned_21.py`, `audit_all_126_posed_seams.py`, `stage_skinned_v4.py`, `sync_v27_b*_live.py`, `CreatureSkinAnimation.luau`, `MeshRigFactory.luau`, and `EntityVisualController.luau`.

---

## 1. Biome 1–6 Master Rigger Map (`42` Species × `3` Stages = `126` Forms)

| Biome | Master Rigger Script | Live Studio Sync Script | Bone Range | Species Archetypes Covered |
|---|---|---|---|---|
| **B1 — Coral Bay** | `scripts/blender/build_b1_master_skinned_21.py` | `scripts/sync_v27_b1_and_1_5s_live.py` | `27–48b` | `#01` Shark (28), `#02` Radial Inflation Puffer (27), `#03` Seraph Medusa 8×5b tentacles (42–48), `#04` Split-Pincer Crab (36–38), `#05` 4b-Wing Manta (31–33), `#06` Solar Sanctuary Narwhal (33–36), `#07` Airtight-Neck Xuanwu World-Turtle (34–38) |
| **B2 — Kelp Forest** | `scripts/blender/build_b2_master_skinned_21.py` | `scripts/sync_v27_b2_live.py` | `28–48b` | `#08` 10-seg Anguilliform Eel (30–34), `#09` 6×3j Spider Crab (34), `#10` Panther Shark (28), `#11` 8×5b Mortar Octopus (45–48), `#12` Arched S-Neck Seadrake (30), `#13` Spring Boxer Mantis (29–31), `#14` 2/3-Head Hydra Wyrm (30–34) |
| **B3 — Shipwreck** | `scripts/blender/build_b3_master_skinned_21.py` | `scripts/sync_v27_b3_live.py` | `28–50b` | `#15` Naval Dreadnought Crab (34), `#16` Torpedo Barracuda (28), `#17` Split-Mandible Void Moray (32–38), `#18` 6×5b Lantern Squid (41–43), `#19` Tesla Ray (30), `#20` Revving-Saw Sawshark (29), `#21` 8×5b Cathedral Kraken (50) |
| **B4 — Volcanic** | `scripts/blender/build_b4_master_skinned_21.py` | `scripts/sync_v27_b4_live.py` | `29–50b` | `#22` Caldera Crab (36), `#23` Chimney Vent Eel (36), `#24` Phoenix-Wing Ember Jelly (36–50), `#25` Tail-Club Basalt Shark (29), `#26` 4-Tusk Dunkleosteus (34), `#27` 4-Paddle Mosasaur (34), `#28` Forgemaster Kaiju w/ Gauntlets & Hammer Tail (34–36) |
| **B5 — Sun Temple** | `scripts/blender/build_b5_master_skinned_21.py` | `scripts/sync_v27_b5_live.py` | `30–50b` | `#29` Aegis-Spear Doric Crab (30), `#30` Peacock Fan Lionfish (31), `#31` 8×5b Oracle Octopus (46–50), `#32` Cathedral Sun-Manta (30–34), `#33` Battle-Axe Hammerhead (30), `#34` Double-S Swan Plesiosaur (32), `#35` Rearing Dragon-Emperor Kaiju (33–45) |
| **B6 — Glacial** | `scripts/blender/build_b6_master_skinned_21.py` (+ `build_b6_skinned_all21.py`) | `scripts/sync_v27_b6_live.py` | `27–42b` | `#36` Seraph Clione (27–39), `#37` 4-Flipper Walrus (29–30), `#38` 4-Bar Placoderm (28–30), `#39` Lancer Penguin (28–34), `#40` Kunpeng Canopy Whale (29–35), `#41` Dorsal-Sword Orca (29–37), `#42` Glacier-Citadel Livyatan (32–42) |

---

## 2. Complete Bone Naming Regex & `SkinAnchor` Contract (`CreatureSkinAnimation.luau`)

Name bones in Blender strictly following these patterns so `CreatureSkinAnimation.classifyBone(name, relXSign)` automatically applies procedural steering, climb banking, crab tripod gait, and `EatMeat` (Variant 5) overlays with **0 Luau edits required**:

| Bone Category (`Kind`) | Exact Accepted Bone Name Patterns | Procedural Runtime Behavior |
|---|---|---|
| `Spine` | `Spine_01..03`, `BellCrown`, `BellSkirt` | Core heave/sway/bank (`WingGlider` 0.48, `Predator` 0.36, `Crustacean` 0.18) + hurt flinch |
| `Neck` | `Neck_01..03`, `NeckC_01..03`, `NeckL_01..03`, `NeckR_01..03` | Leads turns smoothly between `SteerHead` & `SteerBody` |
| `Head` | `Head`, `HeadC`, `HeadL`, `HeadR`, `RostrumSaw`, `AntennaL/R`, `CrownL/R`, `TuskL/R` | Leads swim turning (`sHead`) & climb pitch (`sClimb`) |
| `Jaw` / `Mandible` | `Jaw`, `JawC`, `JawL`, `JawR`, `MandibleL`, `MandibleR` | Drives flush bite + `EatMeat` Variant 5 open/clamp/chew cycle |
| `Fin` | `Pec[LR]_01..04`, `Wing[LR]_01..04`, `PectoralFinL/R`, `PectoralTipL/R`, `MantleFin[LR]_01..02`, `SideFinL/R` | Hydrofoil feathering & turn roll counterbalance |
| `WingMid` | `WingMid[LR]`, `WingMid[LR]_01..03`, `BackWing[LR]_01..03`, `LowWing[LR]_01..03` | Secondary canopy wing lag & soaring bank |
| `Flipper` | `Flipper[FB][LR]_01..04`, `Flip[FB][LR]_01..04`, `FlipperFL/FR/BL/BR`, `Leg[FMB][LR]_01..03`, `BackLeg/Knee/Ankle[LR]` | 4-flipper stroke & crustacean leg coordination |
| `Claw` | `ShoulderL/R`, `ForearmL/R`, `ElbowL/R`, `WristL/R`, `ClawOuterL/R`, `ClawInnerL/R`, `FistL/R` | `EatMeat` Variant 5 curls arms inward toward mouthparts to feed (0 weapon swings!) |
| `Arm` (Tentacle) | `Arm_01..08_01..05`, `Hero_01..08_01..05`, `Inner_01..08_01..05`, `Arm[FPWBULT]?[LR]_01..05`, `Tent[FB]?[LR]_01..05`, `Oral_01..04` | Trailing hydrodynamic drag wave (`-sClimb`, `-sTail`) + inward curl on `EatMeat` |
| `Dorsal` | `Dorsal_01..03`, `Dorsal`, `RearDorsal`, `DorsalFin`, `AnalFin`, `CrownCrest`, `TurretTip` | Subtle secondary roll flex |
| `Tail` | `Tail_01..06`, `TailLure`, `TailFanL/R`, `TailFanUpper/Lower`, `Fluke[LR]_01..02`, `CaudalUpper/Lower`, `CaudalL/R`, `TailRudder` | Follow-through yaw lag (`sTail`) & propulsive beat |

### 27 Standard `SkinAnchor_<Name>` VFX/Combat Attachment Points (`stage_skinned_v4.py`)
`stage_skinned_v4.py` automatically creates hidden massless `SkinAnchor_*` Parts attached via `Motor6D` (`Attribute SkinAnchor = targetBoneName`) for these 27 canonical anchors (resolved via `aliases` in `_rig_meta.json`):
- **Core / Head / Jaws:** `Spine_01`, `Spine_02`, `Spine_03`, `Head`, `HeadL`, `HeadR`, `Jaw`, `MandibleL`, `MandibleR`
- **Limbs / Claws / Wings:** `PectoralFinL`, `PectoralFinR`, `FlipperFL`, `FlipperFR`, `FlipperBL`, `FlipperBR`, `ClawOuterL`, `ClawOuterR`, `ClawInnerL`, `ClawInnerR`, `WingMidL`, `WingMidR`
- **Tail & Weapons:** `Tail_01`, `Tail_02`, `Tail_03`, `Turret`, `CannonL`, `CannonR`

> **Rule for New Species:** Always populate `aliases` in `export_skinned_bundle(...)` mapping `PectoralFinL/R` (or `Flipper*`, `Cannon*`, `Turret`) to the actual distal strike bone (e.g., `"PectoralFinL": "FlipperFL_03"`) so every `PhantomWeaponVFX` and `WeaponFlipbookVFX` trail locks onto the real strike tip! Also register species in `CreatureSkinAnimation.resolveSwimStyle` if it uses `Cetacean`, `WingGlider`, `FourFlipper`, or `Cephalopod` (default is `Predator`; `CrabLegs` auto-selects `Crustacean`).

---

## 3. Exact Blender → Roblox Coordinate & Binary `ClipsV3` Specification

### A. Coordinate Conjugation (`build_skinned_v4.py`)
- Rigging space in Blender: `+X` right, **`+Y` forward**, `+Z` up.
- Roblox runtime space: `+X` right, `+Y` up, **`-Z` forward**.
- Exact conjugation matrix `C_B2R`:
  ```python
  C_B2R = Matrix((
      (1.0,  0.0, 0.0, 0.0),
      (0.0,  0.0, 1.0, 0.0),
      (0.0, -1.0, 0.0, 0.0),
      (0.0,  0.0, 0.0, 1.0),
  ))
  # Per bone per frame in sample_actions_to_studio:
  m_local = pb.bone.matrix_local @ pb.matrix_basis @ pb.bone.matrix_local.inverted()
  mr = C_B2R @ m_local @ C_B2R_INV
  pos, q = mr.to_translation(), mr.to_quaternion()
  if q.w < 0.0: q = -q   # Hemisphere lock prevents SLERP flips!
  ```
- On import into Roblox Studio (`stage_skinned_v4.py`), glTF root gets `CFrame.Angles(0, math.pi, 0)` pivot alignment (`RootPart` → `WeldConstraint` → `SkinRoot`), matching `joints[boneName].pivot = b2r(piv) = (piv.x, piv.z, -piv.y)` within `maxBoneDelta < 0.005` studs!

### B. Exact `<7h` Base64 Binary Packing (`stage_skinned_v4.py` ↔ `CreatureSkinAnimation.luau`)
- **Writer (`pack_clips_luau`):**
  1. Keep **100% of 30-FPS frames** for `BiteAttack`, `AttackCombo2`, `AttackCombo3`, `RangedFire`, `SkillCast`; downsample to `(N-1)//2 + 1` frames for `SwimIdle`, `SwimFast`, `Charge1_5s`.
  2. Apply bone pivot rotation offset: `pos = p + q_rotate(pivot)`.
  3. Quantize & pack **14 bytes (`<7h`) per joint per frame**:
     - `px, py, pz`: `clamp(round(p * 8192), -32767, 32767)` (sub-millistud precision up to `±4.0` stud bone offset)
     - `qx, qy, qz, qw`: `clamp(round(q * 32767), -32767, 32767)`
  4. Base64-encode into `ClipsV3/<Key>` ModuleScript returning:
     `{ [ClipName] = { {Joint1, Joint2, ...}, "<Base64>", FrameCount, DurationSeconds } }`.
- **Reader (`CreatureSkinAnimation.luau`):**
  - `EncodingService:Base64Decode(buffer.fromstring(clip[2]))` once on bind and cached per `ModuleScript`.
  - `readRawSample` unpacks `buffer.readi16` with `posScale = scale / 8192` and `q = 1 / 32767`.
  - `sample` evaluates a **C1-continuous 4-frame Catmull-Rom spline** (wrap-around for `isLoop = true`), eliminating any 15Hz keyframe kinks or loop hitches!

---

## 4. Shared Combat Kinematics & Runtime VFX/Audio Sync Matrix

### A. `se_combat_rig_kinematics.py` & `snap_strike_envelope` Timing
- `measure_rest_jaw_close_deg(...)` measures true rest jaw angle from mesh geometry so `predator_bite_rx` closes flush to `rest_close_deg + 1.4°` without jaw-through-skull clipping!
- `rig_crab_cheliped_pincer` + `weight_crab_cheliped_pincer` + `pose_crab_pincer_fingers` drives `ClawOuter` (`54%`) and `ClawInner` (`-46%`) in opposition around the exact hinge axis (`open_axis`), clamping at `-2.0°` molar lock without blade crossing.
- **Exact Normalized Strike Envelope (`t ∈ [0, 1]`):**
  - `w` (Wind-Up): `plateau_pulse(t, 0.00, 0.08, 0.29, 0.37)`
  - `s` (Snap + Hold): cubic-out `0.33 -> 0.41`, locked `1.0` across `0.41 -> 0.54` (jaws locked to `0.68`), smooth release `0.54 -> 0.96`
  - `hs` (Hitstop Tremor): `sin((t - 0.40) * 9τ) * plateau_pulse(t, 0.39, 0.42, 0.50, 0.55)`
  - `tear` (Follow-Through Shake): `sin((t - 0.43) * 3.2τ) * plateau_pulse(t, 0.42, 0.47, 0.65, 0.75)`
- **Seamless `Charge1_5s -> RangedFire` Handoff:** `Charge1_5s` reaches coiled max tension at `t = 0.72..1.00`; `RangedFire` starts from that exact coiled angle (`1.0 - smooth(t / 0.22)`) and blasts backward into recoil (`plateau_pulse(t, 0.08, 0.18, 0.28, 0.76)`).

### B. `EntityVisualController.luau` Synchronization Frame Loop
Each frame in `EntityVisualController.luau`:
1. Computes `chargeRatio` (`BiteCharging` / `BiteChargeRatio`), `biteAlpha`, `skillAlpha`, `activeVariant` (`1..3` melee, `4` SkillCast, `5` EatMeat), `turnRate` (`Entry.TurnSmooth`), `climbRate` (`curLook.Y * 1.45`), and `ranged` flag.
2. Calls in lockstep with identical state:
   - `MeshRigFactory.StepSwimAnimation(Motors, StridePhase, SpeedSmooth, actionAlpha, TurnSmooth, spId, activeVariant, alphaEvo, blend, hurtAlpha, hurtSide, ranged, dt, climbRate)` → delegates directly to `CreatureSkinAnimation.Step(...)`!
   - `CreatureVFXBuilder.StepChargeWindUp(Model, JointParts, spId, alphaEvo, chargeRatio, chargeAimDir)`
   - `CreatureAudioManager.StepChargeHold("Plr_" .. UserId, spId, RootPos, chargeRatio, isLocal)`
3. **Biome Skill VFX Sync (`Biome1SkillVFX.luau` .. `Biome6SkillVFX.luau` + `GlacialSkillVFX.luau`):**
   - Combo 1 (`BiteAttack`): wind-up suction `0 -> 0.33`, snap impact burst `@ 0.33..0.41`.
   - Combo 2 (`AttackCombo2`): coiling wake -> sweeping cleave `@ 0.36..0.41`.
   - Combo 3 (`AttackCombo3`): heavy finisher eruption `@ 0.36..0.56`.
   - Active Skill (`SkillCast`, `variant = 4`): charge singularity `0 -> 0.56..0.74` -> signature radial/beam/vortex ultimate; `CreatureSkinAnimation.applyProceduralSkillOverlay` adds species-specific dramatic bone accents on top of `SkillCast` (`weight = 0.52`).

---

## 5. End-to-End Checklist: Launching a New Species or New Biome (`Base / Evo1 / Evo2`)

1. **Model (`se-3d-modeling`):** Write standalone builder inheriting `V26MasterBuilder` (or `b6_divine_craft_kit`), record all 3-joint limb chains (`record_limb_chain`) + muzzle (`set_muzzle`), export via `pack_v26_species` (generating `_roblox_push_glb`, `CreatureMeshes/*MeshData.luau`, `assets/meshdata_full/*MeshData.luau`, and `_limb_meta_v26/*_limb_meta.json`).
2. **Model QA & Static Vault:** Run `mesh_topology_qa.py` + Contact Sheet render (`render_v26_comprehensive_qa` / `b6_reef_qa_render.py`), visually verify via `read_file`, fix 100% defects, then hot-swap static vault via `python scripts/upload_and_swap_creatures.py`.
3. **V27 Smooth-Skinned Rig & 8 Clips:** Add/run species builder inside Biome master rigger (`build_b*_master_skinned_21.py`) using `import_canonical_glb`, `core_median_z`, parent-pinned `18–22%` sockets, `polyline_u`, `se_combat_rig_kinematics`, `sample_actions_to_studio`, `export_skinned_bundle` + `--render-check` pose sheet!
4. **126-Form Seam & Pivot Audit:** Run `audit_all_126_posed_seams.py` — confirm `missing = 0`, `pivot_issues = 0`, `seam_tear_issues = 0`.
5. **Weapon Tip Profile Sync:** Run `python scripts/update_v26_rig_profiles.py` to update `SpeciesCombatRigProfiles.luau` (`JawCloseDeg`, `JawOpenDeg`, `Tips`).
6. **Open Cloud & Live Studio Staging:**
   - Check `get_studio_state` first (NEVER interrupt Owner Playtest!).
   - Run `python scripts/stage_skinned_v4.py <Keys...>` (chunks of `<= 10` keys; backups in `ServerStorage` before bulk swaps; verifies `maxBoneDelta < 0.005` & installs `ClipsV3/<Key>` + `ClipSet = "ClipsV3"`).
   - Sync updated Luau modules (`SpeciesCatalog`, `SpeciesCombatRigProfiles`, `CreatureSkinAnimation`, `MeshRigFactory`, `Biome*SkillVFX`) via `python scripts/push_sources_to_studio.py <paths>`.
7. **Live Studio Audit:** Run the `ROSTER_AUDIT` Edit-mode check confirming `skinned == totalForms`, `clipsV3 == totalForms`, `missing == 0`, then Playtest verify swim forward (`-Z`), 3-hit combo snap, 1.5s charge → ranged shot, F-skill sync, EatMeat Variant 5, and `0` Console errors!
