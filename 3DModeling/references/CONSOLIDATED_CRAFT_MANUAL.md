# se-3d-modeling — Consolidated Deep Craft Manual (100% Paid-SaaS-Free)


---
## Reference Module: `sharkempire-creature-pipeline`

# Shark Empire — 12-Gate Creature, Evolution, Egg & Projectile Pipeline

This skill enforces the Owner's locked art direction and 12 Quality Gates for **Shark Empire** (`D:\SharkEmpire`).

### Mandatory Pre-Read & Visual Reference Gate (Before Gate 01)
Every creature, evolution (`Base` / `Evo1` / `Evo2`), species-trait egg (`Egg_<SpeciesId>`), animation, or VFX task **MUST** first:
1. Read [`vault/Style Bible.md`](../../../vault/Style%20Bible.md), [`vault/References/marine_evolution_design_study.md`](../../../vault/References/marine_evolution_design_study.md), and skill [`iconic-creature-design`](../iconic-creature-design/SKILL.md).
2. Read **`D:\SharkEmpire\CreatureDesignVault\knowledge\00_MASTER_CREATURE_DESIGN_BIBLE.md`** and **`D:\SharkEmpire\CreatureDesignVault\knowledge\05_ELEMENTAL_VFX_AND_DIVERSITY_SYSTEM.md`**.
3. **Visually inspect** 3–6 domain reference boards/chains in **`D:\SharkEmpire\CreatureDesignVault\images\01_land_100\`, `02_flying_100\`, `03_bug_100\`, and `04_underwater_100\`** using `read_file`! *(Old `#01 ReefHunter`/`#10 LeopardHunter` gold-trim style lock is RETIRED per Owner 2026-12-02: NO forced gold/yellow trim, NO derpy oval eyes — use deeply recessed scowling predator slit eyes and heavy muscular body mass!)*

---

## I. Locked Art, Anatomy, Egg & Combat Formula

> **Premium Stylized Blocky Low-to-Mid-Poly Creatures with Classic Roblox Studded Surface & High-Fantasy VFX (100% Original IP)**

1. **The Golden Rule & 100% Bespoke Zero-Reuse Craft Law (Owner Lock 2026-12-02):**
   - Every `Base`, `Evo1`, `Evo2`, `Egg_<SpeciesId>`, and `Proj_*` model **MUST read as iconic, anatomically distinct, and powerful in unlit/clay/flat shading with ALL textures and ALL VFX turned OFF**.
   - **MANDATORY DEEP PRE-DESIGN, V26 CONFORMAL SURFACE SKINNING, SOCKETED RELIEF & 3-JOINT LIMB DECOMPOSITION (`V26` · `scripts/blender/se_conformal_mastercraft_kit.py` · 0% Reuse — Owner Lock 2026-12-04):**
     - **BAN non-conformal flat plate stamping on curved hulls** (`add_imbricated_body_armor` or large flat `dual_mat_armor_plate`/`sculpted_shield_plate` glued onto curved bodies is strictly forbidden — causes protruding black scrap-metal corners and sawtooth clipping!). All body scales, armor bands, visors, harnesses, carapace scutes, and rune trims MUST be evaluated as subdivided `(Nu × Nv)` curved grids directly on the exact parametric surface `S(u, θ) + h·N(u, θ)` (`conformal_hull_armor_patch`, `conformal_dome_scute`, `conformal_hull_seam_line`, `h = 0.020–0.046`) or `BVHTree`-projected so they hug the 3D body 100% flush.
     - **Intentional Socketed 3D Relief ONLY:** Prominent 3D relief is reserved strictly for bulging muscle bellies, mounted cannons/weapons, recessed dark fissures/gill louvers (`SocketDark`), and socket-mounted prism gems / elemental ice-crystal knuckles / reef coral & kelp (`socketed_prism_gem`, `socketed_staghorn_coral_cluster`).
     - **Mandatory 3-Joint Limb & Detailed Foot/Hand/Paddle Decomposition:** Never build 1-piece slab flippers/legs! Every limb on turtles (`#07`), marine reptiles, pinnipeds, kaiju, and crustaceans MUST decompose into **3 articulated joint assemblies**: **(1) Body Socket Collar + Muscular Upper Arm/Thigh + Conformal Pauldron** → **(2) Mid Elbow/Knee Hinge Collar + Armored Forearm/Crus Bracer + Knuckle Relief** → **(3) Wrist/Ankle Collar + Sculpted Metacarpal Palm/Paddle + Multi-Phalanx Sheathed Clawed Digits**, exporting exact 3D joint coordinates (`_limb_meta.json`) for 3-bone per-limb smooth skinning (`FlipperFL_01 -> 02 -> 03`). Always render & inspect a tight dorsal/shoulder seam closeup + limb/head closeup before delivery!
2. **Form (`Chiseled Planar Low-to-Mid Poly`):**
   - Construct volumes using deliberate flat/chiseled polygonal planes (`Flat Shaded` / sharp crease `≥ 28°`, `8–14`-sided tapering cross-sections) — **never** stacked axis-aligned bricks and **never** smooth blobby vinyl clay.
3. **Anatomy, Multi-Stage Evolution (`Base → Evo1 → Evo2`) & Bespoke Species-Trait Eggs:**
   - **Jaws, Teeth & Eyes:** Hinged `Jaw` (`+ JawL/JawR` on multi-head hydras, `+ MandibleL/R` on split-maw titans) with **individual 3D conical fangs** (`SmoothPlastic` `#F4F6FA`) and recessed sockets housing **flat glowing eye plates**.
   - **True Evolution Metamorphosis:** `Evo1` (`Lv.20`, `~1.30–1.45×`) and `Evo2` (`Lv.40`, `~1.60–1.85×+`) execute real posture breaks (crawler → semi-upright Shogun/Kaiju), bio-ordnance escalation (howitzers, railgun bows, sunken cathedrals, armillary spheres), and appendage multiplication (`4–6` wings, `3` hydra heads).
   - **35 Bespoke Species-Trait Eggs (`Egg_<SpeciesId>`, `450–1,150` tris):** Every species drops and incubates a unique 3D egg (`<EggKey>__Root__<Zone>`) combining a `ClassicStuddedHide` shell with parent-species `SmoothPlastic`/`Neon` traits (shark dorsal fin + gill slits + tooth collar, sea-mine puffer spines, fluted jelly skirt, coral horns + claw clasp, spiral horn, tortoise ziggurat plates, Tesla coils, battleship cupola, volcano caldera, Orichalcum shield, trident crown — **zero generic recolored ovals!**).
4. **Classic Roblox Studded Surface + Clean Edge-Loop Color Zones:**
   - Split pieces cleanly into `<Asset>__<Joint>__<Zone>` (`60 / 30 / 10` dorsal/flank/belly/accent zones), keeping hide/armor untextured (`TextureID = ""`) for `ClassicStuddedHide` `MaterialVariant` while teeth, claws, blades, eyes, and cores use `SmoothPlastic` / `Neon`.
5. **Anatomy-Specific Deep Multi-Bone Smooth-Skinned Rig (`25–48` Bones), Zero-Detachment Sockets & `1.5s`-Hold Combat:**
   - **100% Smooth-Skinned Parity (`Base`, `Evo1`, `Evo2`):** Never leave `Base` or `Evo1` on rigid `Motor6D` fallback! Decompose armatures deeply (`25–48` bones: flaring gills, dorsals, 3–4 bone wings/flippers with curling claws, 2-jaw snapping pincers, radial bell-rim lobes + oral veils, revolving turrets/cannons).
   - **Zero Neck/Limb Detachment & Zero Torn Tentacle Seams (`V27`):** Penetrate separate neck/limb/tail hulls `>= 0.8–1.2` studs inside parent sockets, pin their inner `20%` root vertices `100%` to `Spine_01`, compute axial bone Z strictly via `core_median_z` (excluding `Head` horns/crowns), and cluster multi-zone tentacles via welded proxy + KDTree (`extract_welded_tentacles`). Always verify with `scripts/blender/audit_all_126_posed_seams.py` (`0` pivot jumps, `0` torn seams) + posed closeup renders!
   - **3 Forceful Combos + Complete `1.5s` Hold VFX/SFX:** Author 3 silhouette-distinct combo clips (`BiteAttack`, `AttackCombo2`, `AttackCombo3`) with anticipation -> snap -> hitstop -> follow-through. Holding `0.0s -> 1.5s` drives 3-phase CFrame-synced charge VFX (`StepChargeWindUp` + `>= 95%` ready nova) + rising monophonic charge hum (`StepChargeHold`); releasing at `1.5s` fires faceted 3D `Proj_*` from `muzzle_offset` (ranged) or unleashes an empowered `SpawnChargedBreakerBurst` + `PlayChargedBreaker` (melee) with zero audio overlap!
6. **Triangle Budgets (Every Rendered Piece Counted):**
   - `3D Ranged Projectile (Proj_*)`: `120–650 tris`
   - `Bespoke Species-Trait Egg (Egg_<SpeciesId>)`: `450–1,150 tris` (`≤ 1,200` max)
   - `Small Fish / Companion Pet`: `≤ 2,500 tris`
   - `Base Creature`: `≤ 4,500–7,500 tris` (`≤ 10,500` Secret Leviathan)
   - `Evo1 (Lv.20)` / `Evo2 (Lv.40)`: `≤ 6,500–7,500 tris` (`Evo1`) / `≤ 8,500–11,500 tris` (`Evo2`) by rarity tier

---

## II. The 12 Mandatory Quality Gates

Work inside `D:\SharkEmpire\assets\inbox\<AssetKey>\` (`refs/`, `design/`, `work/`, `glb/`, `kit/`, `qa/`, `NOTE.md`). **Never advance to Gate `N+1` while Gate `N` is `FAIL`.** Stop after 3 failed fix attempts on the same check and present cropped evidence + options to the Owner.

| Gate | Stage | Deliverable | Measurable PASS Criteria |
|---|---|---|---|
| **01** | **Art Lock & `CreatureDesignVault` Study** | `refs/SOURCES.md` + `CreatureDesignVault` pre-read + inspected `images\01..04\` boards | `00_MASTER_CREATURE_DESIGN_BIBLE` + `05_ELEMENTAL_VFX` + `style_lock` + domain image boards inspected via `read_file` |
| **02** | **Concept, Anti-Clone & Egg/Evo Card** | `design/anatomy_card.md` | 8-Axis Anti-Clone coordinates, `Base → Evo1 → Evo2` silhouette break, `Egg_<SpeciesId>` trait list, articulated joints & `muzzle_offset` |
| **03** | **Multi-View Blueprint** | `design/<asset>_blueprint.png` (`FRONT / LEFT / TOP / 3-4 HERO`) | Neutral rest pose, multi-wings/arms separated cleanly for rigging, limb/fin/head counts exact across views |
| **04** | **3D Blockout** | `work/<asset>_04_blockout.blend` (`1:1` shared camera across `Base/Evo1/Evo2`) | Honest `1:1` physical growth (`Base < Evo1 < Evo2`); silhouette passes `64×64` squint test in clay at 35 studs |
| **05** | **Detailed Geometry** | `work/<asset>_05_detail.blend` (`+ Egg_<SpeciesId>` & `Proj_*` meshes) | Individual 3D fangs, recessed gills, flat eye plates, thick fins (`≥ 0.08` studs), physical cannon/horn/turret bores |
| **06** | **Visual QA & Topology (`mesh-qa`)** | `qa/gate06_topology.json` + multi-view magenta backface sheet | Tris ≤ budget, symmetry `p95 < 0.5%` (except intentional asymmetric siege lineages), `magenta = 0`, `open_edges = 0`, `floaters = 0`, `inner_shells = 0`, `non_manifold = 0` |
| **07** | **Color Zones & Studded Materials** | `<Asset>__<Joint>__<Zone>` pieces | Crisp facet-loop `60/30/10` borders, untextured `ClassicStuddedHide` hide/shell zones, `SmoothPlastic`/`Neon` teeth/eyes/blades/cores |
| **08** | **Articulated Per-Stage Rigging** | `<Asset>_rig_meta.json` + compact `<Asset>MeshData.luau` | Exact Roblox-space `[-bx, bz, by]` pivots (`< 0.005` stud alignment) + `muzzle_offset`; `HeadL/R`, `JawL/R`, `WingMidL/R`, `FlipperBL/BR`, `Turret`, `CannonL/R`, `MandibleL/R` wired cleanly |
| **09** | **Per-Stage Creature Animation (`30 FPS`)** | Stage-aware `SwimIdle`, `SwimFast`, `Charge1_5s`, `MeleeBite`, `RangedFire`, `SkillCast` | Distinct `Base` / `Evo1` / `Evo2` mass & phase-lagged multi-wing/multi-head/turret-recoil choreography; every joint group moves `≥ 5°` |
| **10** | **High-Fantasy VFX & `1.5s` Projectiles** | `design/effect_spec.md` + Goal Board + Studio time-strip (`vfx-review` + `roblox-animation-vfx`) | `1.5s`-hold-only 3D `Proj_*` launch from `muzzle_offset`; 3-layer color core (`LightEmission 0.30–0.60`); unobstructed head/face; **Blind Reviewer PASS** |
| **11** | **Roblox Studio & Showroom Integration** | Live Studio + Isolated Showroom staging (`-Z` forward, `RootPart` anchored) | Tested across `Base`/`Evo1`/`Evo2`, `Egg_<SpeciesId>`, `1.5s` ranged 3D projectiles, and `GeneticSize` `0.5×..3×` |
| **12** | **Final QA, Zero-IP Audit & Performance** | `NOTE.md` + posed `mesh-qa` + Fresh Appeal Critic + FPS/load check | `0` external IP terms, posed `mesh-qa` PASS, Appeal Critic PASS, smooth 10-player + Single Army performance, **Owner sign-off** |

---

## III. Headless Blender Commands (`D:\Blender\blender.exe`)

Always pass **absolute Windows paths** to Blender scripts:

```powershell
# Gate 06 / 12 — Automated Topology, Symmetry, Budget & Watertight QA
"D:\Blender\blender.exe" -b --factory-startup -P "D:\SharkEmpire\scripts\blender\mesh_topology_qa.py" -- --input "D:\SharkEmpire\assets\inbox\<Asset>\glb\<Asset>.glb" --out "D:\SharkEmpire\assets\inbox\<Asset>\qa\gate06_topology.json" --budget 7500

# Gate 06 / 12 — Multi-Angle Clay, Flat-Color & Magenta-Backface Sheet Renderer
"D:\Blender\blender.exe" -b --factory-startup -P "D:\SharkEmpire\scripts\blender\render_creature_qa_views.py" -- --input "D:\SharkEmpire\assets\inbox\<Asset>\glb\<Asset>.glb" --out-dir "D:\SharkEmpire\assets\inbox\<Asset>\qa\views"
```


---
## Reference Module: `iconic-creature-design`

# iconic-creature-design

Turn every creature, species-trait egg, boss, evolution line, animation rig, and elemental attack into an **instantly recognizable, collectible, zero-clone original icon** by applying the structural design grammar distilled in `D:\SharkEmpire\CreatureDesignVault\`.

> **Project Style & Original-IP Firewall:** Pair this skill with `vault/Style Bible.md` (*Chiseled Planar Facets + Classic Roblox Studded Surface + High-Fantasy VFX*). Extract **abstract structural principles only** (silhouette negative space, posture shifts, limb chunking, bio-ordnance escalation, `60/30/10` color blocking, and 3-phase geometric VFX) — **never** copy 1:1 external franchise faces, symbols, head crests, or color-on-part layouts.

---

## 1. Mandatory Pre-Read & Visual Reference Inspection (`D:\SharkEmpire\CreatureDesignVault\`)

Every creature, egg, animation, or VFX workflow **MUST** start by reading the two master Vault documents AND visually inspecting real reference sheets via `read_file`:

### Required Vault Knowledge Docs (Read Both First)
1. `D:\SharkEmpire\CreatureDesignVault\knowledge\00_MASTER_CREATURE_DESIGN_BIBLE.md` — 6 Visual Pillars, 6 Structural Evolution Archetypes, 4 Ecosystem Comparisons, and Original-IP Firewall.
2. `D:\SharkEmpire\CreatureDesignVault\knowledge\05_ELEMENTAL_VFX_AND_DIVERSITY_SYSTEM.md` — 5 Golden Laws of Stylized Geometric VFX, 18-Element `Core → Mid → Dark Rim` Matrix, 4-Step Evolution Mask & Reveal Ceremony, and 8-Axis Anti-Clone Matrix.
3. Optional domain deep-dives in `D:\SharkEmpire\CreatureDesignVault\knowledge\`:
   - `01_LAND_100_VISUAL_ANALYSIS.md`
   - `02_FLYING_100_VISUAL_ANALYSIS.md`
   - `03_BUG_100_VISUAL_ANALYSIS.md`
   - `04_UNDERWATER_100_VISUAL_ANALYSIS.md`
   - `creature_400_catalog.json` & `D:\SharkEmpire\vault\References\marine_evolution_design_study.md`

### Mandatory Visual Inspection via `read_file` (`images\01_land_100..04_underwater_100\`)
Before modeling, rigging, animating, or authoring VFX, **call `read_file` on 3–6 relevant boards/strips** inside:
- `D:\SharkEmpire\CreatureDesignVault\images\01_land_100\` (`species\`, `forms_and_stages\`, `evolution_lines\`, `inspection_boards\`)
- `D:\SharkEmpire\CreatureDesignVault\images\02_flying_100\`
- `D:\SharkEmpire\CreatureDesignVault\images\03_bug_100\`
- `D:\SharkEmpire\CreatureDesignVault\images\04_underwater_100\`

### Distilled Skill Playbooks (`references/`)
- `references/evolution_vfx_and_diversity_playbook.md` — 5 Evolution Laws, 8-Axis Anti-Clone Matrix, 18-Element VFX rules, Original-IP Firewall.
- `references/land_100_design_patterns.md` — Terrestrial beasts, martial bipeds, kaiju juggernauts, weapon-bearers.
- `references/flying_100_design_patterns.md` — Raptors, sky-serpents, jet-dragons, multi-wing architectures & rigging.
- `references/bug_100_design_patterns.md` — Arthropods, leg-simplification laws, larva→cocoon→shogun metamorphosis.
- `references/underwater_100_design_patterns.md` — Sharks, leviathans, krakens, crustaceans, shell cannons & hydro VFX.

---

## 2. Mandatory 6-Stage Design, Articulation & VFX Workflow

### Step 1 — Ground in `CreatureDesignVault` Docs & Reference Boards
Read `00_MASTER_CREATURE_DESIGN_BIBLE.md` + `05_ELEMENTAL_VFX_AND_DIVERSITY_SYSTEM.md`, read the matching `references/<domain>_100_design_patterns.md`, and inspect 3–6 `inspection_boards/evo_progression_*.png` or `evolution_lines/chain_*.png` images via `read_file`.

### Step 2 — Lock the Dual-Concept Fusion & 8-Axis Anti-Clone Card
- **Dual-Concept Hook:** `<Real Biological Species>` × `<Weapon / Architecture / Vehicle / Myth / Warrior Class>`.
- **8-Axis Differentiation:** Differ on at least **5 of 8 axes** vs every sibling creature in the same biome (base volume, concept fusion, spinal posture angle, symmetry vs deliberate asymmetry, chunky limb simplification, eye archetype, `60/30/10` color blocking, and physical VFX sockets).
- **Character Counterweight:** Balance apex ferocity with crisp eye personality and clean `60 / 30 / 10` studded vs smooth/neon zone contrast.

### Step 3 — Architect True Morphological Evolution (`Base → Evo1 → Evo2`)
- **Ban "Scale + Extra Spikes":** `Base` (`Lv.1`), `Evo1` (`Lv.20`), and `Evo2` (`Lv.40`) must pass the `64×64` black-silhouette squint test at a locked `1:1` shared-camera distance (`1.0× → ~1.30–1.45× → ~1.60–1.85×+` physical bulk).
- **Execute Structural Metamorphosis:** Combine posture breaks (`0°` crawler → `45°–75°` semi-upright Shogun/Kaiju), bio-ordnance escalation (fin buds → twin turrets → asymmetric siege-howitzer, railgun bow, sunken cathedral belfry, or armillary sphere), and apex appendage multiplication (`2 → 4/6` tiered wings, `2 → 3` crowned hydra heads, glowing `Primal` armor conduits).

### Step 4 — Build Bespoke Species-Trait Eggs (`Egg_<SpeciesId>`)
- **Zero Generic Recolored Ovals:** Every species (`#01..#35`) owns a bespoke `Egg_<SpeciesId>` (`450–1,150` tris, `<EggKey>__Root__<Zone>`) whose silhouette & `60/30/10` palette immediately telegraph its parent creature:
  - Combine a `ClassicStuddedHide` egg shell with crisp `SmoothPlastic` / `Neon` species landmarks (shark dorsal fin + gill slits + tooth collar, sea-mine puffer spines, fluted jellyfish bell-skirt, branching coral horns + claw clasp, spiral prism horn, tortoise ziggurat plates, Tesla coils, battleship cupola, erupting volcano caldera, Orichalcum columns/shield, or imperial trident crown).

### Step 5 — Anatomy-Specific Per-Stage Joint Split & `1.5s`-Hold Ranged 3D Projectiles
1. **Stage-Aware Joint Articulation (`<Asset>__<Joint>__<Zone>` + `<Asset>_rig_meta.json`):**
   - Export exact Roblox-space (`[-bx, bz, by]`) `{ parent, pivot }` entries and `muzzle_offset` so every evolved appendage animates independently:
     - **Multi-Head Hydras:** `Head`+`Jaw` (center sovereign maw), `HeadL`+`JawL`, `HeadR`+`JawR` (staggered tracking & triple-bite clamp).
     - **Multi-Wing / Scythe-Wing Flyers & Swimmers:** `PectoralFinL/R` (primary wings/scythe-arms), `WingMidL/R` (secondary upper/aft pinions with phase-lagged strokes), `FlipperBL/BR` (hind paddles/pillars).
     - **Heavy Siege Ordnance & Halos:** `Turret` (dorsal volcano forge-cannon, battleship turret, cathedral belfry, or armillary sphere), `CannonL/R` (shoulder howitzers with recoil kickback), `MandibleL/R` (lateral split-jaw shields that flare on charge and slam shut with `Jaw`).
   - Choreograph `Base`, `Evo1`, and `Evo2` with distinct stage-appropriate mass, stride/swim frequency, follow-through, and weapon recoil.
2. **`1.5s`-Hold-Only Ranged 3D Projectiles (`Proj_*`, `120–650` tris):**
   - Quick clicks (`< 1.5s`) execute responsive close-range melee bites/slashes; **ranged elemental projectiles fire ONLY when holding a full `1.5s` max charge (or casting an active skill)**.
   - Spawn real faceted 3D projectile meshes (fluted cavitation shells, railgun plasma slugs, rune-caged ink mortars, spiked naval shells, molten meteors, Atlantean javelins, sovereign trident bolts — **zero plain spheres!**) directly from `_rig_meta.json`'s `muzzle_offset` with 3-phase stylized VFX (`1.5s` inward charge convergence → muzzle shockwave + 3D projectile flight → contrast impact flash & clean dissipation, `LightEmission = 0.30–0.60`, face/eyes 100% unobstructed).

### Step 6 — Visual & Geometry QA Gate (`1:1` Shared-Camera Sheet + `mesh-qa`)
- Render `Base | Evo1 | Evo2`, bespoke `Egg_<SpeciesId>` master sheets, and `Proj_*` sheets with VFX OFF (`Golden Rule`) and inspect via `read_file`.
- Pass automated `mesh-qa` (`0` magenta backfaces, `0` open edges, `0` floaters, `0` inner shells, within triangle budget) and confirm **zero external franchise terms or copied IP**.


---
## Reference Module: `build-asset`

# build-asset

Idea → a model that looks like it belongs in the game, inside the triangle budget, animated, checked, delivered,
then shown to the user before it goes live. The look is **not** decided here: `vault/Style Bible.md` §1 (models),
§4 (image jobs) is the rulebook and wins over anything in this skill. Overview and the why:
`vault/Pipelines/Asset Build Pipeline.md`.

## 0. Before starting (every route)
1. Read `vault/Style Bible.md` §1 and §4, `vault/Project Home.md` → Now, and search `vault/Log/Lessons Learned.md`
   for the creature type and the route. If an earlier asset of the same kind exists, read its `NOTE.md` first and
   reuse its scripts.
2. Before any paid step (Tripo credits, GPU jobs), give the user the job list with each cost, the total and the
   balance, and wait for a yes.
3. Blender runs in the background: `"<blender.exe>" -b --factory-startup -P <script> -- <args>`, absolute paths.
4. Work in `assets/inbox/<Asset>/` (`refs/`, `design/`, `glb/`, `work/`, `kit/`, `qa/`); never in the repo root.

## 1. References
Skim widely, then work from a **larger, varied set** (3-5 is too few):
- **8-12 images in the target style:** the same animal or object, the same body type, the same tier look, a similar
  palette, variant versions too. From the reference-game studies (`references/`), the wiki, video stills, Google
  Images. Rank by similarity and drop near-duplicates (the `game-research` style study).
- **6-10 real-world photos / footage stills** for anatomy and motion: the anatomy card in `mesh-qa` →
  `references/anatomy_refs.md`.
- **The user's own references come first:** list each one's features and follow them feature by feature; never add
  your own.
- Mix angles (front, side, 3/4, the game camera at game distance) and states (idle, moving, variants). List them with
  a reason each in the asset's `NOTE.md`.

## 2. Design images (Style Bible §4)
Use the §4 prompt template exactly: labelled reference images (max ~5), full design brief, plan → generate →
self-review → report. Which images:
- **Hand-built:** blueprint sheets A (orthographic views with guide lines) + B (hero and details, colour strip).
- **Tripo:** an epic hero first; then orthographic FRONT / LEFT / BACK at one scale, stud-free, T-pose, wings
  spread, limbs held out (normalise the views to one scale on a flat background; RIGHT = LEFT mirrored).
- **Image-to-3D:** one clean, single, symmetric HERO (3/4 front, straight pose) + the blueprint for clean-up.
- **Keyframe sheet** (optional, for motion): the active loop in 4 keys + idle + special, drawn from real motion strips.
Read the report and look at the image before using it. Count limbs per side; look for extra appendages. Show the user
the hero before building if the design is new.

**No image generator?** Ask the user for views, use Tripo's Image tool, or trace the hand-built blueprint from
photos and your own sketch renders.

## 3. Build: pick the route
**Simple, compact creatures are hand-built** (unless the user picked otherwise). **A new kind** (a body type not
built before) gets a **bake-off:** two routes to the same check level, shown with the same renders and clips; the
user picks, the winner becomes that kind's route (record it in the Asset Build Pipeline note).

| Route | Steps |
|---|---|
| **Hand-built** | Trace the blueprint in Blender with low-segment lofts and primitives (12-sided head and body, 8-sided legs, a ring at every joint, blade shards for fur and feathers, plates for eyes and inner ears). One mesh per colour area per joint; cut colour areas along edge loops. Never sphere-merge + remesh + decimate. A trace-overlay check (render the model over the blueprint views) after each step. |
| **headless Blender** (`tripo-studio` skill) | Smart Mesh P2.0 multi-view, 4 variants at per-model polycounts under the budget (Tripo overshoots ~5 %) → export all → `mesh-qa` each, pick the cleanest → Smart UV → export (check the GLB has `TEXCOORD_0`) → weld UV seams, scale, face +Y → decimate only where triangles are wasted (feet, toes) → snap the midline and mirror the clean half → paint flat areas from the views (below) → rig. |
| **Image-to-3D + clean-up** (Modal, `vault/Tools/Modal and Open 3D Models.md`) | Generate from the hero → weld → drop inner shells → **decimate the whole closed mesh first** (start at ratio ~0.15) to the budget → compare raw vs low from the same cameras → symmetrize (`mesh-qa` symmetry tool) → flat colour areas → fix only what the checks flag. Never rebuild the whole body. Remesh (voxel / blocks) only as a variant on a closed chunky body. |
| **Parts** | A body from any route; **one wing / leg / fin made once and mirrored**; reusable feet and claws from a parts kit (save each good part in `tools/parts/` with its pivot and size); join with a designed shoulder / hip, not a blend band. |
| **Body + designed parts and effects** | A real body (any route above) + designed parts (crowns, fins, horns, glow strips) and procedural motion. **Never a whole body from code.** |

**Flat-area paint from views** (Tripo and image-to-3D; write `tools/paint_areas.py` the first time): project each
reference view onto the mesh, vote each surface point's colour area from the views that see it best, smooth the
votes as fields on a fine grid of surface points (not per vertex), mirror the fields, remove small islands
(respecting the mirror side), paint eyes analytically (round / almond, iris and highlight, mirrored), anti-alias
borders 2x, write a clean texture. Config per asset: palette with area names, eye centres and sizes, any region
rules (e.g. "horn colour above 90 % height").

**Mutation-ready split** (write `tools/area_split.py`): cut the mesh along the texture's area borders into one
untextured piece per area, snapping each cut per **edge** (never per face; whole-face snaps make T-junction
pinholes), lay designed plates for eyes and thin features (smile, nostrils) that are thinner than the triangles, name
pieces `<Asset>__<Joint>__<Area>`. The cuts add ~2 triangles per border face: leave room in the budget.

Whatever the route: the Style Bible's surface rules, symmetric, inside the triangle budget with every piece counted.

## 4. Rig and animate (`vault/Pipelines/Rigging and Animation.md`)
- **Study a reference rig of the same body type first** and match its chain density and motion layering.
- **Bones are Claude's job:** auto-riggers (Tripo Rig, TokenRig) are a starting point. Review every skeleton: pivots
  at the real joints (check against the anatomy card), names in the project's scheme, no missing or extra bones.
  A hand-placed symmetric skeleton (a script that places bones from measured landmarks) is often the better start.
- Weights: a function of position only (never per colour area), cut planes with even bands, loose shells take one
  weight set, wing / frill membranes in the DoubleSided part by weight share. Mirror weights.
- Clips: hand-keyed in Blender from the anatomy card's motion strips (or a keyframe sheet). Scene fps 30 before
  baking; reset the pose before saving; root bone as the pivot under the body.
- Motion rules: an idle and a real gait, the whole model moving in every clip, feet planted, mirrored limbs, light
  parts lag, smooth transitions. Enough bones for that: a chain in every tail, fin, ear and wing.

## 5. Checks (before anyone sees it)
1. **Mesh:** the `mesh-qa` skill in rest pose **and** posed frames of every clip, plus its in-game angle shots and
   the appeal check; at most 3 fix rounds, then the user gets options.
2. **Reference match:** render the model from the reference's own views (same framing) and overlay it; measure
   head, body, neck, limb, tail, fin and horn lengths as fractions of height on both; flag anything more than ~10 %
   off. Put the overlay sheet in the delivery.
3. **Motion check:** measure the max rotation / offset per bone over each clip, grouped by part (spine, neck, head,
   each limb, tail, fins, ears, wings). Every part moves in every clip (≥ ~5°), light parts lag. Starting minimums:
   idle head turn ≥ 10°, body bob ≥ 1.5 % of height, a weight shift; walk body rise and fall ≥ 3 % of height; fliers
   wing arc ≥ 60°. A clip where every bone stays under ~2° fails.
4. **Colour check:** render under game light and compare each area's brightness and saturation with the matching
   area on the references; flag anything more than ~15 % darker or duller.
5. **Play each animation by hand:** parts move with the right body part, no clipping, no joint gaps.

## 6. Deliver and show
In `assets/inbox/<Asset>/`: the `.blend`, the `.glb` (Roblox axes after export, feet on Y = 0), the area kit, the
`mesh-qa` report, the overlay sheet with the proportion numbers, the motion and colour numbers, turntable renders and
in-game angle shots beside the refs, clips, and a `NOTE.md` (`vault/Templates/Asset NOTE.md`: references, route and
tools step by step, numbers, checks, open issues).

**Every asset comes to the user before it goes live:** renders, clips and a short list of choices. Only after the
user's OK: upload, wire into the game, test in Play, ask before saving. Then update the Dashboard (with a picture),
Project Home → Now and the Decisions Log, and log new mistakes as one-line rules in Lessons Learned.


---
## Reference Module: `mesh-qa`

# mesh-qa

Every model problem a user catches by eye (holes "somewhere", jagged colour borders, splotches, lopsided bodies,
glitchy stretch, floating bits, too many triangles) is measurable. This skill measures them before anyone looks,
shows the evidence as zoomed crops, and says PASS / WARN / FAIL. Hand-picked renders let big holes survive version
after version, and hid fin undersides. Don't eyeball: run the gate.

## Standing rules
- **Triangle budget:** ≤ <N> per <asset kind> (Style Bible §1). Everything rendered counts (glow strips, eye plates,
  FX meshes). Cut surface detail and rig, never the silhouette.
- **Symmetric:** generated meshes are always a little lopsided. Fix it right after generation, before anything is
  built on it, and mirror weights, effects and motion later.
- **Clean areas:** colour areas are clean shapes with smooth borders, never paint snapped per face.
- **No visible holes in any pose from any side, below included.** Roblox culls back faces: anything open is
  see-through in game unless the piece is DoubleSided.

## Tools (write them the first time; keep them in `.claude/skills/mesh-qa/scripts/`)
These run in background Blender (Python + `bmesh`). Build `mesh_topology.py` and `mesh_views.py` first; they catch
most problems. Thresholds: `references/checks.md`.

| Script | What it must do |
|---|---|
| `mesh_topology.py <model> <out> [--open pieces] [--poses Clip@frame,…]` | On the **welded** mesh (weld ~1e-5 × size): open loops (holes, cracks, T-junction pinholes), floaters, inner shells, double walls, inverted faces, non-manifold edges, slivers, colour splotches and stray facets, symmetry error, UV smear, per-pose stretch, the triangle total and a per-piece breakdown. Writes JSON + a summary. ~5 s. |
| `mesh_views.py <model> <out> [--views 74\|26] [--pose Clip@frame]` | Renders flat unlit colours from ~74 fixed cameras around and below the model, with every visible **back face painted magenta** = exactly what is see-through in Roblox. |
| `mesh_report.py <views dir> [--original <views dir>]` | From the renders: see-through regions, 2D floaters, holes vs an original, jagged colour borders, specks, silhouette symmetry; cross-checks which 3D loops are actually visible; writes `_summary.md` and sheets with zoomed crops (left clean, right marked). |
| `mesh_symmetrize.py <raw.glb> <out> --preview \| --apply left\|right [--shift-box …]` | Finds the best mirror plane (yaw search ±50°), reports the mirror error and off-centre midline features, renders keep-left / keep-right previews; `--shift-box` slides a feature onto the plane; `--apply` cuts, mirrors and welds. |
| `mesh_qa` wrapper (`.ps1` or `.py`) | Runs the whole gate in one command for rest + each pose and writes one summary. |

Put QA output in the asset's `work/qa/<version>/`.

## Workflow

### 1. Before modeling: anatomy and motion references
Build an anatomy card from real sources: side / top / front photos, a skeleton diagram, slow-motion strips.
Proportions as ratios, limb counts, how each part moves. Feed the best 2-4 refs to the image generator, then check
its panels against the card. Template and sources: `references/anatomy_refs.md`.

### 2. Right after generation: symmetry
Run `mesh_symmetrize.py --preview`. A p95 mirror error above ~0.5 % = asymmetric (it nearly always is). Look at the
previews and the off-centre midline features (tail, dorsal fin, crest, horn): mirroring one side can double them or
cut them off. Slide them onto the plane, or keep them out of the mirror and rebuild them. Then `--apply` (keep the
cleaner side) and re-run topology: the seam must add no open loops.

### 3. While building: quick topology after every geometry or colour step
Seconds per run. Run it after decimation, cuts, recolouring, part attachment. A check that goes from PASS to FAIL
points at the step that broke it.

### 4. Before showing or uploading: the full gate
Run the gate with every clip's extreme poses and the original (the generated source or the last approved build):
1. Read the summary.
2. Open every sheet whose check isn't PASS and look at the zoomed crops. Magenta = see-through, yellow = sawtooth
   border, green = speck, orange = enclosed blob, cyan = floater, red = hole vs original.
3. Classify each finding: **real defect** → fix it (`references/fixes.md`); **by design** → say why and pass the
   flag (`--open` for single-sided overlays laid on the skin, a DoubleSided list, a float-OK list for parts that
   hover on purpose). Don't flag your way to a PASS: anything visible from a normal game camera is a defect.
4. Re-run until it passes. If something stays WARN / FAIL, say so plainly when showing the model, with the crop.

**Defects stay strict:** a see-through, inner-shell, inverted-face or floater FAIL blocks integration; only named
cosmetic classes (tiny-tip jag, splotches) may stay, listed in the NOTE.

### 4b. In-game angle shots
The QA views are close and orthographic; players see the asset small, from above, under game light. Render three
shots at its **in-game height** (Style Bible size ladder; a 5-stud avatar block for scale) under game light:
| Shot | Camera |
|---|---|
| **Usual view** | the player's usual camera on the asset, e.g. ~28 studs away, ~14 up (≈ 27° down) |
| **Carry / follow view** | over the shoulder, ~10 studs behind the avatar, ~6 up |
| **Reveal close-up** | the hatch / unlock framing, ~8 studs, slightly above eye level |
Check the silhouette, eyes and colour areas still read at that size. Before the user sees it, add real Studio shots
(a preview copy in the working place, not live).

### 4c. Three-round limit
If the same check still fails after **three** fix rounds, stop fixing and give the user options with the crops:
**switch route**, **accept named flaws** (each listed with its crop), or **park** the asset.

### 4d. Appeal check
After the gate passes, a **fresh critic** (a new subagent with no history; prompt in `references/checks.md` →
Appeal) looks at the turntable and the in-game shots, gives first impressions, then sees the reference images and
says what reads cheaper. Severe findings are fixed before the user sees it.

### 5. Record
Put the verdict table in the asset's `NOTE.md` (version, triangles, checks). New failure modes and fixes go in
`vault/Log/Lessons Learned.md`.

## Things that fooled earlier checks
- Back faces drawn in a viewer hid holes that Roblox shows (culled) → the magenta render exists for that.
- A 3D open loop isn't necessarily visible (buried tube ends) → only loops that show magenta fail.
- Glow strips and plates laid on the skin look like double walls and holes → pass them with `--open`.
- Parts that only touch by intersection read as floaters → count triangle overlap as touching; a real gap still
  fails.
- Whole-face colouring of any kind makes sawtooth borders; check borders on the flat render, never a shaded one.
- Thin necks and tail stocks vanish at some angles and make the next part look detached → 2D floaters catch it.
- A one-sided fold only shows when a pose turns it to the camera → always run the posed frames.


---
## Reference Module: `blender-core`

# Blender Core for Antigravity (Blender 5.2 LTS+ / 5.3)

## Route to the specialized skill
| Task | Skill |
|---|---|
| Units, collections, naming, linking, asset libraries | `blender-scene-setup` |
| Hard-surface modeling, bevels, booleans, normals | `blender-hardsurface-modeling` |
| Sculpting, multires, remesh | `blender-sculpting` |
| Retopology, UV unwrap, texel density | `blender-retopology-uv` |
| PBR materials, color spaces, texture sets | `blender-pbr-materials` |
| Wear, grime, dust, decals, trim sheets, texture painting | `blender-texturing` |
| Baking high->low maps (normal, AO, curvature, ...) | `blender-texture-baking` |
| Geometry Nodes, procedural modeling | `blender-geometry-nodes` |
| Body rigging, Rigify, weight painting | `blender-character-rigging` |
| Face rig, shape keys, ARKit, visemes | `blender-facial-shapekeys` |
| Keyframes, actions, NLA, mocap retarget, loops, root motion | `blender-animation` |
| Garments, layered clothing, body poke-through | `blender-clothing` |
| Hair, fur, grooming, hair cards | `blender-hair-grooming` |
| Poly budgets, LODs, draw calls, cleanup | `blender-game-optimization` |
| Export: glTF/FBX/USD to Roblox, Unity, Unreal, Godot, web | `blender-export-pipelines` |
| Cycles/EEVEE settings, compositor, batch render | `blender-rendering` |
| Lighting, HDRI, camera, turntable | `blender-lighting-lookdev` |
| Toon/cel/anime shading, outlines, Line Art, Grease Pencil | `blender-stylized-npr` |
| Terrain, biome scatter, modular kits | `blender-environment-kits` |
| Video editing (VSE), motion tracking, camera solve | `blender-video-editing` |
| Time of day, night, sunset, fog, mood (cyberpunk, underwater...) | `blender-time-of-day` |
| Rain, snow, wet surfaces, puddles, lightning, dust/embers | `blender-weather-fx` |
| Cloth, rigid body, fluids, hair, GN physics | `blender-simulation` |
| Writing add-ons / extensions | `blender-addon-development` |
| Batch/headless pipelines, file conversion | `blender-pipeline-automation` |
| Checking a mesh/asset before delivery (always) | `blender-asset-qa` |
| End-to-end playbooks (prop, character, Roblox, product shot) | `blender-workflow-recipes` |

## Execute in Antigravity (Windows PowerShell)
**Primary — Headless CLI (`run_in_blender.py` auto-detects `D:\Blender\blender.exe`)**:
`run_in_blender.py` resolves any skill script by bare name (`qa_check.py`), `<skill>/scripts/<name>.py`, or absolute path, and prints only compact UTF-8 JSON:
```powershell
$RUN = "D:\SharkEmpire\.agents\skills\blender-core\scripts\run_in_blender.py"
python $RUN env_report.py
python $RUN --blend "D:\SharkEmpire\assets\inbox\Shark\work\shark.blend" qa_check.py -- --profile roblox
python $RUN --import "D:\SharkEmpire\assets\inbox\Shark\glb\Shark.glb" qa_check.py -- --profile roblox
python $RUN --expr "import bpy; print(bpy.app.version_string)"
```
- Always pass **absolute Windows paths** (`D:\SharkEmpire\...`) in PowerShell; avoid `//` relative paths unless `--blend` is opened first.
- **Visual inspection in Antigravity (replaces MCP `look`)**: render contact sheets with `review_shots.py` (or Shark Empire's `D:\SharkEmpire\scripts\blender\render_creature_qa_views.py` for clay + `#FF00FF` magenta backface views), then call Antigravity's **`read_file`** tool directly on the generated `.png` image!
- **Optional Live Mode (`blender-mcp`)**: if an interactive `blender-mcp` server is connected, import scripts via `sys.path.insert(0, r"D:\SharkEmpire\.agents\skills\<skill>\scripts")` and call `module.run(...)`.

## Shark Empire Project Rules Override (`D:\SharkEmpire`)
When building assets for **Shark Empire**, `vault/Style Bible.md`, `sharkempire-creature-pipeline`, and `mesh-qa` take precedence over generic Roblox defaults:
- **Triangle Budgets**: Species Egg `<= 1,200`, Small Fish/Pet `<= 2,500`, Standard Shark `<= 4,500`, Apex Predator `<= 7,500`, Layer Boss `<= 12,000` (stricter than Roblox's generic 20k/MeshPart cap).
- **Chiseled Planar Facets & Untextured Studded Zones**: Split hide into `3-4` edge-loop zones named `<Species>__<Joint>__<Zone>` with `TextureID = ""` so Roblox `ClassicStuddedHide` `MaterialVariant` + Mutations work; keep teeth/eyes smooth (`SmoothPlastic`/`Neon`).
- **Animation & Export**: Scene `30 FPS`, rest pose before export, `-Z` forward in Roblox, plus Gate 06/12 `mesh_topology_qa.py` & `render_creature_qa_views.py`.

## Core bpy Rules (5.2 LTS+ / 5.3)
- **Data API over operators**: use `bpy.data`, `bmesh`, `mesh.attributes`, and `foreach_get/set` with numpy. Operators need 3D View context Overrides (`with bpy.context.temp_override(...):`) in `-b` background mode.
- **Edit mode isolation**: `ob.data` isn't updated in Edit Mode. Use `bmesh.from_edit_mesh` or switch to `OBJECT` mode before reading.
- **Nodes**: find by `type` (`n.type == "BSDF_PRINCIPLED"`), never localized `name`.
- **Enums**: inspect `[i.identifier for i in T.bl_rna.properties[p].enum_items]`; wrap dynamic enums (`render.engine`, `view_transform`, `look`) in `try/except TypeError`.
- **Evaluated data**: `eo = ob.evaluated_get(depsgraph)` -> `me = eo.to_mesh()` -> always `eo.to_mesh_clear()`. Call `view_layer.update()` before reading `matrix_world`.
- **Freed data**: applying/removing modifiers or IDs frees Python refs immediately; collect names first.
- **Scale**: 1 unit = 1 m (or 1 glTF unit = 1 Roblox stud in Shark Empire creature scenes). Apply rotation/scale (`transform_apply`) before bevels, rigging, physics, baking and export.
- **GPU module in background**: call `gpu.init()` first (5.2+). `bgl` is removed.

## 5.x API changes that break 3.x/4.x code
`action.fcurves` -> channelbags · `scene.node_tree` -> `scene.compositing_node_group` · `material.use_nodes` deprecated (already enabled) · `mod["Socket_2"]` -> `mod.properties.inputs.Socket_2.value` (5.2) · `BLENDER_EEVEE_NEXT` -> `BLENDER_EEVEE` · Boolean `FAST` -> `FLOAT` · bone layers -> bone collections · `bl_info` -> `blender_manifest.toml` · `bpy.props` no longer dict-accessible. Full table: [references/api-changes-5x.md](references/api-changes-5x.md).

## Verify (required before saying "done")
1. Numbers, not adjectives: report tris, objects, materials, dimensions (`ob.dimensions`) and output files written.
2. Geometry changed -> run `qa_check.py` (and `mesh_topology_qa.py` for Shark Empire creatures).
3. Visually inspect -> render `review_shots.py` (and `render_creature_qa_views.py` for creatures) and view the PNGs with `read_file`.
4. Confirm exported files exist with non-zero byte size.

## References
- [references/api-changes-5x.md](references/api-changes-5x.md): 4.x->5.3 migration table.
- [references/bpy-patterns.md](references/bpy-patterns.md): verified snippets for bmesh, attributes, numpy, temp_override, depsgraph, drivers, append/link.


---
## Reference Module: `blender-hardsurface-modeling`

# Hard-Surface Modeling

The execution model is in `blender-core`. Run `blender-asset-qa` after every modeling pass.

## Pick the workflow first
| Workflow | When | Output |
|---|---|---|
| **Mid-poly** (bevel + weighted normals, no bake) | modern games, props seen up close, fast iteration | game mesh directly; tiling materials/trim sheets |
| **High → low** (high via booleans+bevel or subd, low baked) | hero assets, unique textures, tight tri budgets | `_high` + `_low` → `blender-texture-baking` |
| **Subdivision** (support loops/creases + Subsurf) | renders, product viz, film | smooth surfaces, edges held by loops/creases |

## Procedure
1. **Blockout** at real scale (`ob.dimensions`) from primitives. Settle the silhouette and proportions before any detail. Check against references.
2. **Apply scale** (`transform_apply(scale=True)`) before bevels, booleans or solidify, because modifier distances use object space.
3. **Primary → secondary → tertiary** forms. Booleans for cuts and panels, then bevels. Small tertiary details go in normal maps/decals, or into the high-poly as "floaters" for baking.
4. **UV the base mesh now** (mid-poly). Bevel/Boolean modifiers propagate UVs, but after bevels no edge is sharp enough to auto-seam. Then **build the stack** with `scripts/apply_stack.py -- --objects Body --preset midpoly --cutters Cut1 Cut2`. Order: Mirror → Booleans → Bevel → Weighted Normal → (Triangulate at export).
5. **Shading check**: smooth shading + Weighted Normal (keep sharp). There must be no gradients across flat faces. View with a matcap or `look` in `solid` shading.
6. **QA** with `blender-asset-qa`, then apply the stack only on an export copy (`--apply`), keeping the editable source.

## Stack rules
- **Booleans**: put cutters in a `Cutters` collection with display `WIRE` and `hide_render=True`. Solver: `EXACT` (robust default), `MANIFOLD` (much faster, but inputs must be closed manifold), `FLOAT` (legacy fast, fragile with coplanar faces). With many cutters, use `operand_type="COLLECTION"`.
- Avoid coplanar boolean faces: extend cutters slightly past the surface. They also cause z-fighting.
- **Bevel**: `limit_method="ANGLE"` (30°), or `"WEIGHT"` with a `bevel_weight_edge` attribute for hand-picked edges. Turn on `use_clamp_overlap`, `harden_normals=True`, `miter_outer="MITER_ARC"`. Width ≈ 0.5–2% of the part's size, kept consistent across the asset.
- **Weighted Normal** after Bevel: `mode="FACE_AREA"`, `keep_sharp=True`, weight 50. Needs smooth faces (remove the `sharp_face` attribute or call `shade_smooth`).
- **Smooth by Angle** (4.1+, replaces auto smooth): `bpy.ops.object.shade_auto_smooth(angle=rad)` adds a GN modifier, or `shade_smooth_by_angle` sets `sharp_edge` destructively.
- **Mirror**: `use_clip=True`, `use_mirror_merge=True`. Model one half only at x ≥ 0.
- **Subdivision**: hold edges with support loops (a loop 1–5% of the face width from the edge) or `crease_edge` (0–1). Turn on `use_limit_surface`. Don't use creases if the asset goes to an engine.
- **Triangulate** only for export/baking (`keep_custom_normals=True`, `BEAUTY`). Triangulating the bake mesh and the export mesh identically keeps normal maps synced.

## Topology rules
- **N-gons**: fine on flat, non-deforming faces in mid-poly/game meshes. Never use them on curved surfaces or anything that subdivides or deforms.
- **Poles** (5+ edges) should sit on flat areas, never on a curvature peak or bevel.
- **Cylinder segments by on-screen size**: small (bolts) 6–8, medium (handles) 12–16, large (barrels) 24–32, hero/close-up 48+. Use multiples of 4 or 8 so booleans/mirrors line up with existing loops.
- **No long, thin triangles** across visible curved areas (shading and LOD artifacts).
- **Panel lines**: inset + extrude in (mid-poly) or a boolean groove on the high-poly, then bake.
- Spend density where the silhouette needs it, not on flat faces.

## Edge/face attributes from Python (4.0+ names)
```python
me = ob.data
bw = me.attributes.get("bevel_weight_edge") or me.attributes.new("bevel_weight_edge", "FLOAT", "EDGE")
cr = me.attributes.get("crease_edge") or me.attributes.new("crease_edge", "FLOAT", "EDGE")
sh = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
bw.data[edge_index].value = 1.0; sh.data[edge_index].value = True
me.edges[edge_index].use_seam = True          # seams are still an edge property
```
Select sharp edges by angle in bmesh: `e.calc_face_angle(0) > math.radians(30)`.

## Gotchas
- A bevel that looks blobby or flips usually means unapplied/non-uniform scale or overlapping geometry (turn on clamp).
- A Boolean that returns nothing or garbage: the cutter isn't closed/manifold (Exact copes, Manifold fails), or its normals are inverted.
- Weighted Normal has no effect: faces are flat-shaded, or an earlier modifier destroyed the custom normals.
- 5.2: the GN `Mesh Bevel` node exists for procedural bevels inside node trees (`blender-geometry-nodes`).
- 5.3: LoopTools is built in (`mesh.relax_edge_loops`, `curve_edge_loops_between_selected`, `fit_edge_loops_to_annotation`, `space_edge_loops_evenly`). `mesh.primitive_quad_sphere_add(segments=4)` gives an all-quad cube-sphere: no pinched poles, so it subdivides and bevels cleanly.
- Trim-sheet/mid-poly assets: UVs go to the trim strips (`blender-retopology-uv`) and materials tile (`blender-pbr-materials`).


---
## Reference Module: `blender-sculpting`

# Sculpting

The execution model is in `blender-core`. The handoff goes to `blender-retopology-uv` → `blender-texture-baking`.

## Agents: what you can and can't do
- **Sculpt Mode operators crash Blender in background mode** (`-b`), including `mesh_filter`. Never enter Sculpt Mode headless.
- Headless or MCP: use `scripts/sculpt_ops.py` for object-level ops: `remesh=SIZE`, `symmetrize=+X`, `multires=N`, `inflate=D`, `detail=STR,SCALE`, `smooth=N`, `apply`. Combine these with Geometry Nodes (`blender-geometry-nodes`: SDF grid booleans/fillets, noise displacement) and shape modeling for procedural organic forms.
- Live sessions with a UI: brush strokes via `bpy.ops.sculpt.brush_stroke(stroke=[...])` need a 3D View region override and are fragile. Prefer procedural ops, then show the user with `look`. Hand detailed brushwork to the human.

## Professional workflow
1. **Base mesh / blockout**: primitives, metaballs, Skin modifier, or a low-poly base at real scale. Proportions first: compare with references and check against a human 1.75 m.
2. **Unify**: voxel remesh (`remesh=0.02` for a 2 m character, smaller for detail) fuses parts and gives even density. Repeat it while the big forms change.
3. **Primary forms** at low resolution (Grab, Snake Hook, Clay Strips, Inflate, Smooth). **Secondary** (muscle groups, folds) at medium resolution. **Tertiary** (pores, scratches, fabric weave) with Multires levels 4–6, or as normal/displacement maps.
4. **Dynamic topology** (`sculpt.dynamic_topology_toggle`): adds detail where you stroke. Good for concept sculpting, bad for final topology and multires (it destroys UVs/multires). Use voxel remesh + multires for production.
5. **Multires**: subdivide (`multires_subdivide`, Catmull-Clark) on a clean quad base (after retopo) to sculpt high detail that bakes back to the base level (`blender-texture-baking`, multires bake or high→low).
6. **Handoff**: export the high (or keep it in-file), retopo to `_low`, UV, bake normal/AO/curvature, then texture.

## Brushes (5.x: brushes are assets in the Essentials library)
| Purpose | `sculpt_brush_type` |
|---|---|
| Build volume | `CLAY_STRIPS`, `CLAY`, `CLAY_THUMB`, `LAYER`, `INFLATE`, `BLOB` |
| Shape / move | `GRAB`, `SNAKE_HOOK`, `ELASTIC_DEFORM`, `POSE`, `BOUNDARY`, `CLOTH`, `NUDGE`, `ROTATE`, `THUMB` |
| Details / edges | `DRAW`, `DRAW_SHARP`, `CREASE`, `PINCH` |
| Flatten / hard surface | `PLANE` (flatten/fill/scrape), `MULTIPLANE_SCRAPE` |
| Clean up | `SMOOTH`, `SIMPLIFY` (dyntopo), `DISPLACEMENT_ERASER`/`SMEAR` (multires) |
| Masking / grouping | `MASK`, `DRAW_FACE_SETS`; Expand (`sculpt.expand`), mask from cavity |
5.0 renamed `brush.sculpt_tool` → `sculpt_brush_type`. 5.1 folded the stroke options into `brush.stroke_method` (`DOTS`, `DRAG_DOT`, `SPACE`, `AIRBRUSH`, `ANCHORED`, `LINE`, `CURVE`). 5.2 moved automasking to `brush.mesh_automasking_settings` / `paint.mesh_automasking_settings`.

## Rules of thumb
- Sculpt at **real scale**, with scale applied. Brush radius is in screen space but strength and remesh sizes depend on scale.
- Use symmetry (`mesh.use_mirror_x`, radial: `mesh.radial_symmetry`) on characters until the asymmetry pass at the end.
- Face Sets organise parts (head, torso, hands). Hide them and mask by face set to isolate.
- Watch density: a 2 m character at voxel 0.005 is already millions of polys. Keep viewport FPS usable and work up in levels.
- Silhouette first. Check from several angles in flat matcap (`look` shading `solid`) before adding detail.
- Floaters/kitbash for hard-surface details on organic models: separate objects, combined at bake time.
- Before baking, run `blender-asset-qa` on the high (no inverted parts, no huge self-intersections in the bake range).

## References
[references/forms-and-bake-sources.md](references/forms-and-bake-sources.md): human proportions in meters and heads, form order (primary → tertiary), hard-surface sculpting (trim gestures, mask extract, face sets, mesh filters), multires rebuild/reshape, and preparing a high-poly bake source (density, cage, naming, exploding). Load it before character, creature or bake-source work.

## Gotchas
- `voxel_remesh` destroys UVs, vertex groups (unless preserve attributes) and multires levels. Do it before UVs/rigging.
- Multires + topology changes don't mix: never edit the base topology after subdividing (apply the base or rebuild).
- `symmetrize` on a non-centered object mirrors across the **object's local axis**. Center the origin on the symmetry plane first.
- Sculpting on shape keys: enable `use_shape_key_edit_mode` and sculpt on the active key (facial work, `blender-facial-shapekeys`).


---
## Reference Module: `blender-retopology-uv`

# Retopology & UVs

The execution model is in `blender-core`.

## Retopology
**Automatic** (`scripts/auto_retopo.py -- --objects Sculpt --tris 8000 --method ...`) makes `<name>_low` and leaves the source hidden:
| Method | Use for | Notes |
|---|---|---|
| `quadriflow` | organic props, static characters, scans | clean quads. Voxel-remeshes first so the input is manifold (retries on the source if that fails); UVs are lost (re-unwrap) |
| `decimate` | background props, LODs, AI-generated meshes | keeps UVs/shape, gives triangles. Fast |
| `planar` | hard-surface CAD/boolean results | dissolves flat areas; keeps seams/sharp/material/UV borders |

**Manual** (hero characters, anything that deforms). Set up a new mesh object with a Shrinkwrap modifier (`PROJECT`, target = sculpt), snapping to `FACE_PROJECT` + `use_snap_project`, and the source in a different viewport color/x-ray. Clean loops with `mesh.relax_edge_loops` / `space_edge_loops_evenly` (LoopTools, built in since 5.3). Auto retopo isn't good enough for deforming hero meshes, because the edge flow below matters.

### Edge flow rules for deforming meshes
- Concentric loops around the eyes and mouth (≥3 rings). The nasolabial loop flows from the nose wing to the mouth corner.
- **3 loops** at every bending joint (elbow, knee, finger knuckles), plus a loop on each side to keep volume. The shoulder needs extra loops for raising the arm.
- Keep poles (3/5-edge verts) out of bending areas. Put them on flat, stiff regions (chest, back of skull).
- Distribute quads evenly, with density where deformation and silhouette need it. Use triangles only in hidden, non-deforming spots.
- Character tri budgets in 2026: mobile 5–15k, Roblox body ≤ 10.7k total, console/PC third-person 30–80k, hero/cinematic 100k+. Check the target in `blender-game-optimization`.

## UVs
1. **Seams**: hide them (under arms, inner legs, back of the head, under parts), follow hard edges, cut cylinders on the back side. Rule for game meshes: every hard edge (>~60°, `sharp_edge`) **must** be a UV seam, or the normal map shows artifacts. `scripts/uv_pack.py --seams-from-sharp 60` does this.
2. **Unwrap**: `--method seams` (Angle Based with marked seams), `--method min_stretch` (SLIM, 4.3+, least distortion on organics), `--method smart` (hard-surface/auto, `--angle 66`).
3. **Straighten** rectangular islands (Follow Active Quads, live only) so trims and pixel grids line up.
4. **Average island scale + pack** with margin in pixels: 2k → 8 px, 4k → 16 px, mobile 1k → 4 px. `--shape CONCAVE` gives the tightest pack (slow headless). The default `AABB` is instant.
5. **Texel density** (`scripts/texel_density.py --res 2048`): keep `spread` ≤ 1.3 within an asset. Set it with `--set <px/m>`; if `fits_0_1` is false, change res or density.
6. QA: `blender-asset-qa` reports zero-area UV faces and overlap %.

### Texel density targets (px/m; studio baselines, not laws)
| Context | px/m |
|---|---|
| First-person hero / weapons | 1024–2048 |
| First-person environment | 512–1024 |
| Third-person games | 512 (console/PC), 256 (mobile) |
| Top-down / strategy | 128–256 |
| Roblox | ~256–512 per texture: 5×5 studs → 256², 10×10 → 512², 20×20 → 1024² |
Everything in the same scene should share one density. The exception is hero assets, kept within 2x.

## Special cases
- **Mirrored/stacked UVs** save space but break unique bakes. Move the duplicate islands exactly +1 U (outside 0–1) during baking, then move them back. Their normal maps must be mirror-safe (tangent space handles it in engines with MikkTSpace).
- **Lightmap UV2** (`--lightmap`, gives `UVMap_Lightmap`): no overlaps, every island inside 0–1, generous margin. Unreal/Unity can generate their own; ship one only if the engine pipeline wants it. Keep UV0 active for texturing.
- **UDIMs** (film/hero): islands in tiles 1001+ (U offset 1 per tile). Texture node image `source="TILED"`. Game engines mostly don't support UDIMs.
- **Trim sheets**: unwrap the strips, then scale/move the islands onto the trim rows (V positions from the trim layout). Islands may exceed 0–1 in U for tiling.
- **Roblox**: exactly one UV set, all inside 0–1. Overlaps are allowed.

## Gotchas
- 5.0+: UV selection is shared across UV maps (`.uv_select_*` attributes). Old `BMLoopUV.select` code fails.
- `uv.*` operators run in Edit Mode and act on selected faces. Select everything first (scripts handle this).
- Headless `uv.pack_islands` with `CONCAVE`/`CONVEX` + rotation can take 2–25 s even on tiny meshes. Use `AABB` while iterating.
- Unwrap warning "failed to solve island": the island has no seams (closed shape). Add seams.
- Apply scale before measuring texel density, or the density reads wrong (the scripts use world space and already account for scale).


---
## Reference Module: `blender-pbr-materials`

# PBR Materials

The execution model is in `blender-core`. Measured values are in [references/pbr-values.md](references/pbr-values.md).

## Fast paths
- Texture set → material: `scripts/build_pbr_material.py -- --name M_Crate --textures //tex/crate --objects SM_Crate`. It detects maps by filename (Poly Haven, ambientCG, Substance, UE suffixes), sets color spaces, splits ORM, flips DirectX normals, and routes AO to glTF.
- Solid physically-plausible material: `--preset gold|iron|plastic|rubber|wood|glass|skin|...` with an optional `--color R G B` (sRGB).

## The rules (violations are what make renders look "CG")
1. **Metallic is binary**: 0 (dielectric) or 1 (raw metal). Use in-between values only on transition pixels (dust or rust edges on metal). Painted metal counts as dielectric.
2. **Base color = albedo with no lighting**: no baked shadows/AO/highlights. Dielectric range is sRGB ~30–240 (linear 0.012–0.87): charcoal ≈ 50, fresh snow ≈ 240. Metals: base color = F0 reflectance, sRGB 180–255, never dark.
3. **Roughness carries the realism**. Break it up with grunge, smudges and wear. A constant roughness value looks fake; vary it ±0.1–0.2 across a surface.
4. **Color spaces**: Base Color and Emission use `sRGB`. Roughness, Metallic, Normal, AO, Height, Opacity and ORM use `Non-Color`. A wrong color space is the #1 bug (washed-out normals, wrong roughness).
5. **Specular**: leave `IOR` 1.5 and `Specular IOR Level` 0.5 for almost all dielectrics. Change IOR only for known materials (water 1.33, glass 1.5, diamond 2.42).
6. **Normal maps**: Blender, glTF, Unity and Roblox use **OpenGL** (Y+). Unreal and Substance's DirectX preset use **DirectX** (Y-), so flip G when converting. The bake and the target must use the same tangent basis (MikkTSpace) and the same triangulation.
7. **AO**: the Principled BSDF has no AO input. For engines, ship AO in the ORM red channel. For Cycles renders, don't multiply AO into base color, because the renderer computes occlusion.

## Principled BSDF (5.2) quick map
`Base Color`, `Metallic`, `Roughness`, `IOR`, `Alpha`, `Normal`, `Thin Wall` (5.2: leaves/paper/fabric sheets without volume), `Subsurface Weight/Radius/Scale` (skin, wax; Scale in meters ≈ 0.005–0.02 for skin), `Specular IOR Level`, `Specular Tint`, `Anisotropic`, `Transmission Weight` (glass/liquids), `Coat Weight/Roughness/Normal` (car paint, varnish), `Sheen Weight` (cloth, velvet), `Emission Color/Strength` (strength in W/m²-ish units; 1–10 for screens, 50+ for bulbs), `Thin Film Thickness/IOR` (soap, oil, coated lenses), `Diffuse Roughness`, `Transmission Dispersion Scale/Abbe Number` (5.3: gems, prisms; Abbe ≈ 64 crown glass, 55 diamond, 30–40 flint glass; lower = more color fringing). 5.3 transmission also follows `Anisotropic`.

## Engine export rules
| Target | Maps | Packing | Normal |
|---|---|---|---|
| glTF / web / Godot | baseColor(+alpha), metallicRoughness, normal, occlusion, emissive | glTF: **R=AO G=Rough B=Metal** (ORM) | OpenGL |
| Unreal | BaseColor, Normal, ORM | R=AO G=Rough B=Metal | DirectX (UE flips on import if the texture is marked) |
| Unity URP/HDRP | BaseMap, Normal, MetallicSmoothness / HDRP MaskMap | URP: R=Metal A=**Smoothness** (1-rough). HDRP Mask: R=Metal G=AO B=DetailMask A=Smoothness | OpenGL |
| Roblox SurfaceAppearance | ColorMap(+alpha), NormalMap, MetalnessMap, RoughnessMap, EmissiveMaskContent | separate grayscale maps, no packing | OpenGL, tangent space |
- Only image-texture → BSDF chains export. Procedural nodes, Mix nodes and math become nothing in engines, so bake them first (`blender-texture-baking`).
- One material per texture set. Every extra material is an extra draw call (`blender-game-optimization`).
- Power-of-two textures (512/1024/2048/4096). Use PNG/TGA for data maps, never JPEG for normals.

## Alpha
`mat.surface_render_method = "DITHERED"` (cutout/alpha-clip, sorts correctly, good for foliage/hair cards) or `"BLENDED"` (true transparency, glass/UI). Connect `Alpha`. glTF exports CLIP/BLEND from the alpha setup. Prefer dithered/clip for games.

## Displacement
Height map → `Displacement` node → Material Output `Displacement`. `mat.displacement_method`: `BUMP` (shading only, everywhere), `BOTH`/`DISPLACEMENT` (Cycles, needs dense or adaptively subdivided geometry: Subdivision modifier `use_adaptive_subdivision`). Scale is in meters; midlevel 0.5 for 8-bit, 0 for 32-bit EXR.

## View transform (judge materials under the right one)
`scene.view_settings.view_transform`: **AgX** (default, photographic), **Khronos PBR Neutral** (what-you-see-is-the-albedo; use for asset/product review and glTF parity), **Standard** (UI/graphics/textures that must match pixels), ACES 1.3/2.0 (VFX pipelines). Never bake or author textures while looking through Filmic/AgX with an extreme "Look".

## Procedural → texture
Procedural setups (noise/voronoi wear, curvature masks via `Geometry > Pointiness` (Cycles) or `Ambient Occlusion` node, edge wear via `Bevel` node normals) are fine for renders. For engines, bake them to the texture set (`blender-texture-baking`). Node Wrangler (bundled) `Ctrl+Shift+T` does the same as `build_pbr_material.py`, but needs the UI.

## Gotchas
- `material.use_nodes` is deprecated in 5.x. New materials already have Principled + Output.
- `mat.diffuse_color` only affects the viewport (Solid mode/workbench), not renders or export.
- Images loaded headless need `image.colorspace_settings.name` set **before** baking or export.
- Shared texture images used by several materials: change the color space once, because it's per image.


---
## Reference Module: `blender-texturing`

# Texturing

The execution model is in `blender-core`. Material wiring and measured values are in `blender-pbr-materials`, and bakes are in `blender-texture-baking`. This skill authors the *surface story*: where paint chips, where dirt collects, what's printed on it.

## One call each
```
scripts/smart_material.py -- --objects Crate --wear 0.5 --grime 0.4 --dust 0.3
scripts/smart_material.py -- --objects Crate --rust 0.6 --under-color 0.3 0.29 0.28    # rusty iron
scripts/smart_material.py -- --objects SM_Crate --wear 0.5 --curvature-map //tex/T_Crate_CURV.png --ao-map //tex/T_Crate_AO.png
scripts/decal.py -- --target Wall --at 0 -0.1 1.5 --image //decals/hazard.png --size 0.4
scripts/smart_material.py -- --objects Crate --remove                                  # exact restore
```

## How pros layer a material
Start with a clean base (correct albedo/roughness, `blender-pbr-materials`), then stack from the inside out: **base → edge wear → rust → grime → dust**. Each layer has a physical cause:
| Layer | Mask (cause) | Look |
|---|---|---|
| Edge wear | convex curvature (edges get hit) + chip noise | reveals the under-material: bare metal, primer, raw wood |
| Rust | cavities and worn edges + blotch noise | orange-brown, metallic 0, roughness ~0.85 |
| Grime | concave curvature + (1 − AO) (dirt collects where it can't be wiped) | dark, rougher, not metallic |
| Dust | world up-facing normal × patch noise (it settles from above) | light, roughness ~0.9 |
| Breakup | fine noise on roughness (±25%) | the cheapest realism win; never ship a flat roughness value |
Pure curvature looks procedural and even. Always multiply in noise so wear is heavy in some places and absent in others. Less is more: wear 0.2–0.4 reads as "used", and 0.7+ reads as "abandoned".

## smart_material.py
- Inserts one `TX_Layers` group in front of every Principled BSDF (Base Color, Roughness, Metallic) and records the originals, so `--remove` restores links and values exactly. Re-running updates values in place. All layer amounts stay inputs on the group node, so you can tweak them there.
- **Curvature**, live and portable (Cycles + EEVEE, no bake): the `TX_Curvature` point attribute is the mean elevation of the neighbours within `--edge-width` (m, default 0.02). It's density-independent: band ≈ edge width. Set the width to roughly the bevel width (1–3 cm on props, 5–10 cm on buildings). Cost: ~1.5 s per 30k verts.
- It needs **mid-poly density** (bevels/supports). When the median edge is > 4× the edge width, the result carries a `note`: wear would smear across whole faces. On low-poly game meshes, bake from the high (`bake_maps.py --high ... --maps normal ao curvature`) and pass `--curvature-map`/`--ao-map` (loaded as Non-Color, read through `--uv`).
- Noise is in **object space** (`--scale` = feature size in m), so masks stick to the asset when it moves. Mirrored/linked duplicates share the pattern, so vary `--scale` or the object if that shows.
- Colors are sRGB 0–1. Defaults: steel under paint (0.56, 0.57, 0.58, metallic 1, roughness 0.35). For wood under paint, use `--under-color 0.45 0.32 0.2 --under-metallic 0 --under-roughness 0.7`.

## To game engines
Engines don't run Blender node trees. Bake the result into a texture set: `bake_maps.py -- --low SM_Crate --maps basecolor roughness metallic normal --pack-orm` (self-bake, no `--high`). Then `build_pbr_material.py --textures` and export. Check the result with `blender-asset-qa` and a lit `look`.

## Decals (decal.py)
- Places a subdivided plane at the closest surface point to `--at`, oriented to the normal and spun by `--rotation`. A Shrinkwrap (project, above surface) keeps it `--offset` (2 mm) off the surface. It's parented, has no shadow, uses Dithered alpha, and its height follows the image aspect.
- It measures the gap at every triangle like `blender-asset-qa` does, and doubles `--subdiv` (to 128) until flat triangles stop dipping over convex creases. The result reports `gap_min_m`/`gap_max_m`. Never place decals at 0 offset: that's guaranteed z-fighting.
- Games: mesh decals cost a draw call each and need alpha sorting. Merge decals that share an atlas into one mesh, use engine projectors (UE Decal Actor, Unity URP Decal Projector, Godot `Decal`) for dynamic ones, or bake them into the base texture.

## Trim sheets, tiling, painting
Trim sheets, tiling with vertex-color blends, hand/texture painting (5.2 brush assets) and headless pixel writes: [references/trims-tiling-painting.md](references/trims-tiling-painting.md).

## Gotchas
- Mask textures (curvature, AO, roughness, ID) must be **Non-Color**. The script forces it, but hand-made nodes often don't.
- Apply scale before computing curvature or setting `--scale`. Both are world-sized.
- `TX_Curvature` is mesh data. Applying modifiers or remeshing afterward invalidates it, so re-run after topology changes.
- Viewport EEVEE vs Cycles: identical masks (no Bevel/Pointiness/AO shader nodes are used, because those are Cycles-only or screen-space).


---
## Reference Module: `blender-texture-baking`

# Texture Baking (Cycles)

The execution model is in `blender-core`. UVs come from `blender-retopology-uv` and materials from `blender-pbr-materials`.

## One call
```
scripts/bake_maps.py -- --low SM_Crate --high Crate_high Crate_bolts --maps normal ao curvature id \
   --res 2048 --samples 64 --margin-px 16 --pack-orm --out //textures
```
Self-bake (procedural → textures, no `--high`): `--low SM_Crate --maps basecolor roughness metallic normal --pack-orm`.
The script picks the GPU (OptiX/CUDA/HIP/Metal/oneAPI) and falls back to CPU, creates the target images with correct color spaces, cleans up its temporary nodes, and saves `T_<name>_<N|AO|CURV|BC|R|M|ORM...>.png`.

## Preparation checklist (most bake bugs come from this list)
1. **Low poly**: UVs unwrapped, no overlaps (stacked/mirrored islands moved +1 U), padding ≥ 8 px at the bake resolution, scale applied.
2. **Hard edges = UV seams** on the low poly. Use either smooth shading with the bake handling gradients, or hard edges split at seams. Never put a hard edge inside a UV island.
3. **Triangulate the low poly the same way the engine will**, or export the triangulated mesh. Mismatched triangulation shows as shading seams.
4. **High poly** covers the low completely and pokes out of it only a little. Floaters (bolts, panel details) can hover just above the surface, but must stay within the extrusion distance.
5. **Names**: `X_low` / `X_high` pairs. Bake per part, or explode the parts apart (move each pair along an axis) so neighbouring parts don't project onto each other, then put them back.
6. Apply modifiers on the high poly as needed (multires and subd are evaluated automatically).

## Rays: extrusion vs cage
- `--extrusion` (meters) pushes the ray origin outward from the low surface. It must be **greater than the farthest distance the high poly sticks out** of the low. The default is 2% of the low's diagonal; `max_ray_distance` is 2 × extrusion.
- **Cage** (`--cage Crate_cage`): a copy of the low with the same topology, inflated (Displace/"Push"). Use it when uniform extrusion fails (sharp concave corners, thin parts). Edit the cage locally where rays miss.
- Too small: holes or missing details. Too large: other parts of the mesh project in (intersections, "ghosting").

## Map guide
| Map | Space | Notes |
|---|---|---|
| normal | Non-Color, tangent, OpenGL (`--directx` for Unreal) | 16-sample AA is plenty; 8-bit PNG is fine for games |
| ao | Non-Color | 64–256 samples; bake with the high only (no ground) unless contact AO is wanted |
| curvature | Non-Color, 0.5 = flat | derived from the baked normal (convex white / concave dark); drives edge wear |
| id | sRGB | one flat color per high-poly **material**; use materials as masks |
| thickness | Non-Color | AO with inside rays; dark = thin; for SSS/translucency masks |
| basecolor/metallic/opacity | via emission override | reads the Principled inputs of the source materials (also procedural chains) |
| roughness, emit, combined | native Cycles passes | combined = lit result (lightmaps, stylized) |
| position | float | gradient masks |
ORM = R:AO G:Roughness B:Metallic, the glTF/Unreal standard. Unity uses a different packing (`blender-pbr-materials`).

## Fixing common artifacts
| Symptom | Cause | Fix |
|---|---|---|
| Wavy lines on cylinders | low poly too low, smoothing gradients | add segments, use a cage, or more support on the low |
| Skewed details (bolts lean) | ray direction follows the averaged low normals | hard edges + seams, a cage, or bake the floater separately |
| Black/garbage areas | rays miss or hit the back faces | raise extrusion, fix flipped normals (`blender-asset-qa`), check high coverage |
| Seams visible in engine | margin too small, hard edge without a seam, different tangents | margin ≥ 16 px @2k, seams at hard edges, export tangents (MikkTSpace) |
| Details from a neighbouring part | parts too close | explode the bake, or bake per object pair |
| Inverted green look in engine | OpenGL/DirectX mismatch | `--directx` for Unreal, or flip G in the texture importer |
| Stepping/banding | 8-bit with large flat gradients | bake to 16-bit (`float_buffer`) and dither on export |

## Baking non-PBR data
- **Vertex colors**: `bake.target = "VERTEX_COLORS"` with an active color attribute (useful for mobile and Roblox-free shading).
- **Lightmaps**: bake `combined` onto UV2 (`--uv-layer UVMap_Lightmap`) with the scene lights.
- **Multires** (no separate high object): `bake.use_multires=True`, `bake.type="NORMALS"|"DISPLACEMENT"|"VECTOR_DISPLACEMENT"`, `bake.use_lores_mesh=True`, then `bpy.ops.object.bake_image()`. The viewport level is the low, the sculpt level is the high.

## Gotchas
- The target image must be the **active** Image Texture node in **every** material of the low object (the script handles this).
- Baking in Cycles uses the active UV map (`--uv-layer` to pick).
- Images aren't saved automatically: `img.save()` or `save_render`. Packed or internal images disappear on reload.
- 5.2: the Cycles texture cache (`.tx`) is for render memory and doesn't affect bake results.
- Run `blender-asset-qa` on low + high first, because flipped normals and floating chunks produce most bake garbage.


---
## Reference Module: `blender-lighting-lookdev`

# Lighting & Look-dev

The execution model is in `blender-core`. Render settings are in `blender-rendering`. Full time-of-day, night and fog environments are in `blender-time-of-day`.

## One call: presentation scene
```
scripts/turntable.py -- --objects Hero --rig studio --backdrop --frames 120 --lens 85
scripts/turntable.py -- --objects Hero --rig both --hdri //hdri/studio_small_09_2k.exr --hdri-strength 0.8
```
This builds a camera framed to the bounding sphere (on the narrower frame axis), a key/fill/rim area-light rig scaled to the asset, an optional 18%-grey cyclorama, and a pivot that orbits camera + lights + backdrop in a seamless loop. **The asset itself isn't modified.** Everything lives in the `LD_Lookdev` collection, and re-running replaces it. Set the render resolution **before** running, because framing depends on the aspect ratio.

## Lighting recipes
| Situation | Setup |
|---|---|
| Asset / product review | 3-point: key 45° side, 30–40° up; fill opposite at ⅓ power and lower; rim behind for silhouette. Large soft area lights (size ≈ object), neutral grey backdrop, Khronos PBR Neutral view |
| Reflective product (metal, glass, car paint) | large softboxes/strip lights *reflected* in the surface, plus a black/white gradient environment. Shape the reflections, not the illumination |
| Exterior day | Sun light (angle 0.5° for sharp, 2–5° for softer) + sky (`ShaderNodeTexSky`, `sky_type` `MULTIPLE_SCATTERING`/`SINGLE_SCATTERING`; 5.x replaced "Nishita"; `PREETHAM`/`HOSEK_WILKIE` legacy) with `sun_elevation`/`sun_rotation` matching the Sun light (5.3: `sun_disc` now emits light, so turn it off when a Sun lamp is the sun), or an HDRI of the matching time of day |
| Interior | HDRI/sky through the windows + portal area lights in the openings, bounces ≥ 4, then practical lights (lamps) at real wattage |
| Character / portrait | soft key from above-front, a reflector-like fill, rim or hair light, an eye catchlight. 85–135 mm lens |
| Stylized / game screenshot | match the engine: one directional + ambient/HDRI, no fancy GI, so it looks like it will in-game |
- **HDRI**: Poly Haven (CC0) via local `.exr`/`.hdr` files with `ShaderNodeTexEnvironment` (or `blender-mcp` if live) + Mapping (Z rotation aligns the sun). Strength 0.5–1.5. Clamp sun hotspots if they cause fireflies.
- **Light linking** (4.0+, Cycles + EEVEE): set `light_obj.light_linking.receiver_collection` / `blocker_collection` (on the light **object**) to light only what you choose, like a hero rim that doesn't touch the backdrop. Portals: `light.cycles.is_portal = True` on area lights in window openings.
- **Units**: point/spot/area in Watts (a 60 W bulb ≈ point light 40–60 W in Blender), sun in W/m² (irradiance; 1000 ≈ physical midday, but use 3–10 with AgX for natural results), emission strength ≈ W/m². Keep lights physically plausible and control the overall image with exposure.
- **Shadows**: light size controls softness. A bigger, closer light is softer. Contact shadows should exist where objects touch, so check that nothing floats (`blender-asset-qa` `ground_z`).

## Camera rules
- Focal length: 24–35 mm environments/interiors (keep verticals straight: camera level, or shift instead of tilting), 50 mm natural, **85–135 mm products and portraits** (no distortion), 200 mm+ compressed telephoto.
- Composition: rule of thirds / centered symmetric for products, horizon off-center, leading lines, headroom. Show the silhouette (3/4 view at slight elevation 10–25°).
- DOF (`cam.data.dof.use_dof`, `focus_object`, `aperture_fstop`): f/2.8–5.6 for products at real scale. DOF depends on scale, so a wrong scene scale ruins it.
- Clip start/end tight around the subject (the script does this), which avoids precision artifacts.
- Sensor fit AUTO uses the larger axis. Portrait renders need framing on the width.

## Look-dev procedure (material approval)
1. Neutral setup: `--rig studio` or a neutral HDRI, grey backdrop, Khronos PBR Neutral or AgX (pick one and keep it).
2. Add a calibration chart object if needed (a grey 18% sphere, a chrome sphere, a Macbeth chart) next to the asset.
3. Turntable at 24–30 fps, 120–240 frames, 85 mm. Render previews with `render_batch.py --preset preview --format MP4`.
4. Check the materials under 2–3 different HDRIs. A good PBR material holds up in all of them (`blender-pbr-materials` sanity checks).

## Gotchas
- World lighting is invisible if `world.node_tree` has no Background → World Output link (the script ensures one).
- EEVEE needs `use_raytracing` for good reflections. Light probes (Volume/Sphere/Plane) still help static GI in interiors.
- Area lights that are too small and bright make fireflies in Cycles. Increase the size, decrease the power.
- A turntable that rotates the **asset** changes its transforms and animation data, which is why this rig orbits the camera instead.


---
## Reference Module: `blender-rendering`

# Rendering

The execution model is in `blender-core`. Scene lighting and cameras are in `blender-lighting-lookdev`.

## One call
```
scripts/render_batch.py -- --engine CYCLES --preset final --res 1920 1080 --out //render/hero_#### --frames 1
scripts/render_batch.py -- --preset preview --frames 1-120 --format MP4 --out //render/turntable
scripts/render_batch.py -- --cameras CamA CamB CamC --format EXR_MULTI --out //render/shots/
```
Presets: `preview` (Cycles 64 spp, threshold 0.05, 50% res; EEVEE 16), `final` (512 spp, 0.01; EEVEE 128 + raytracing), `product` (1024 spp, transparent background). GPU is picked automatically (OptiX > CUDA > HIP > Metal > oneAPI), and the denoiser matches (OptiX or OpenImageDenoise).

## Engine choice
| Engine | Use | Notes |
|---|---|---|
| Cycles | final quality, product, archviz, glass/SSS/caustics, baking | path tracer; set the GPU; adaptive sampling + denoise |
| EEVEE (5.x, ex-"Next") | fast look-dev, stylized, motion graphics, previews | ray-traced reflections/GI (`use_raytracing`), virtual shadow maps; needs a GPU even headless |
| Workbench | playblasts, clay/matcap reviews, QA sheets | instant, no lighting accuracy |
Engine ids: `CYCLES`, `BLENDER_EEVEE`, `BLENDER_WORKBENCH`.

## Cycles quality levers (ordered by impact)
1. **Adaptive sampling** (`adaptive_threshold` 0.01 final / 0.05 preview) + **denoise** (OIDN with albedo+normal passes, `denoising_input_passes="RGB_ALBEDO_NORMAL"`). Raising samples alone is the least efficient fix.
2. **Light paths**: interiors need diffuse bounces ≥ 4. Product shots: total 12, glossy 4, transmission 8–12 for glass. Clamp indirect 5–10 kills fireflies at a small energy cost.
3. **Light tree** (`use_light_tree`, on) for many lights. **Path guiding** (CPU only) for difficult indirect light.
4. Fewer, larger lights beat many small ones. Emissive meshes are noisier than area lights.
5. Persistent data (`render.use_persistent_data`) speeds up animations and turntables. Use `simplify` (max subdivision, texture limit) for previews.
6. 5.2: **texture cache** (`render.use_texture_cache`, `use_auto_generate_texture_cache`) cuts memory in texture-heavy scenes by generating `.tx` mip tiles.

## Color management (decide once per project)
- **AgX** (default): photographic, handles bright highlights. Looks: `AgX - Punchy`, `- Base Contrast`...
- **Khronos PBR Neutral**: shows albedo faithfully. Use it for product/e-commerce and asset reviews, and to match three.js `NeutralToneMapping`.
- **Standard**: graphics/UI/texture output that must match pixel values.
- **ACES 1.3 / 2.0**: VFX pipelines (plates, other DCCs).
- Use exposure (`view_settings.exposure`), not light power, for global brightness tweaks. Display device sRGB, or Display P3 / Rec.2100 for HDR delivery.

## Output formats
- Stills: PNG 8/16-bit (RGBA when the film is transparent) or JPEG for web previews.
- Comp/VFX: **EXR multilayer** (`EXR_MULTI`, DWAA 16-bit) with passes (Denoising Data, Cryptomatte, AO, Mist, Z). 5.0 renamed passes: `Diffuse Color`, `Depth`, etc.
- Video: render **frames first** (PNG/EXR), then encode (FFmpeg or the VSE), because a crash mid-MP4 loses everything. Direct MP4 is fine for previews. Set `image_settings.media_type` **before** `file_format` (5.0+).
- Transparent: `film_transparent=True` + PNG/EXR. A glass-only alpha needs `film_transparent_glass`.

## Compositor (5.0+ API)
```python
ng = bpy.data.node_groups.new("Comp", "CompositorNodeTree"); scene.compositing_node_group = ng
ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
rl, glare, out = ng.nodes.new("CompositorNodeRLayers"), ng.nodes.new("CompositorNodeGlare"), ng.nodes.new("NodeGroupOutput")
ng.links.new(rl.outputs["Image"], glare.inputs["Image"]); ng.links.new(glare.outputs["Image"], out.inputs[0])
```
There's no Composite node anymore: the group output is the final image. Many node options are now **input sockets** (Glare `Type`, `Threshold`, `Strength`), so `--describe` them with `blender-geometry-nodes/scripts/gn_builder.py`. File Output node: `directory`, `file_name`, `file_output_items`.
5.3: the compositor is an **effects stack** (`scene.compositor_effects`, each with its own `node_group`, `enable_for_render`/`enable_for_preview`). `scene.compositing_node_group` still gets/sets the active effect's group. The Essentials **Bloom** node group restores the old EEVEE bloom.

## CLI rendering (render farms, CI)
- `blender -b scene.blend -E CYCLES -o //out/frame_#### -F PNG -s 1 -e 120 -a` renders an animation. `-f 10` renders a single frame. Python args go after `--`.
- `-- --cycles-device OPTIX` (or CUDA/HIP/METAL/ONEAPI) selects the device without Python.
- Split frames across machines with `-s/-e`, or with Placeholders + No Overwrite (`render.use_placeholder`, `use_overwrite=False`) on shared storage.

## Gotchas
- `scene.render.engine` enum under-reports (add-on engines). Assign in try/except (the script does).
- EEVEE in background still needs a GPU context. In CI without a GPU, use Cycles CPU or Workbench.
- `bpy.ops.render.render(write_still=True)` writes `render.filepath`. Without `write_still`, the result only lives in `Render Result`.
- Noise in glass/caustics: enable caustics only if needed (`caustics_refractive`), raise transmission bounces, or fake it with Thin Wall (5.2) for windows.
- Fireflies: clamp indirect, a filter glossy / blur glossy (`blur_glossy` 0.5–1), and bigger light sources.


---
## Reference Module: `blender-game-optimization`

# Game Optimization

The execution model is in `blender-core`. Always re-run `blender-asset-qa` after optimizing.

## Procedure
1. **Measure**: `scripts/mesh_stats.py -- --objects ... --budget mobile|roblox|web|vr|console|pc`. It returns tris, estimated draw calls, materials, texture VRAM, bones, and the over-budget items.
2. **Clean**: `make_lods.py --cleanup` (merge by distance 0.1 mm, dissolve degenerate, delete loose). Remove hidden faces: back-to-back faces and faces under other parts (`qa_check` → `back_to_back`, plus manual xray).
3. **Reduce in this order** (cheapest visual loss first): hidden/interior geometry → unnecessary edge loops on flat areas (Limited Dissolve 1–5°) → over-segmented cylinders → Decimate → bake detail to normals (`blender-texture-baking`).
4. **Materials**: merge to 1–2 per asset (atlas / trim sheet / shared tiling material). Each material slot per mesh is roughly one draw call.
5. **LODs**: `scripts/make_lods.py -- --objects SM_X --rename` creates `_LOD1.._LOD3` at 50/25/12.5%. Check every LOD silhouette with `look`/`review_shots`.
6. **Re-measure**, then QA, then export (`blender-export-pipelines`).

## Budgets (guidance per asset, 2026)
| Platform | Hero char tris | Prop tris | Mats/asset | Max texture | Bones |
|---|---|---|---|---|---|
| Mobile | 5–15k | 0.3–3k | 1–2 | 1024 | ≤75 |
| Roblox | body ≤10,742 (head 4k, torso 1.75k, limb 1,248); accessory/clothing 4k | ≤20k per MeshPart | 1 (SurfaceAppearance) | 1024 (PBR), 4k max | R15 + optional |
| Web (three.js/Babylon) | 10–30k | 1–10k | 1–2 | 2048 | ≤100 |
| Standalone VR (Quest) | 10–40k | 1–10k | 1–3 | 2048 | ≤100 |
| Console / PC | 50–150k | 5–50k | 2–6 | 4096 | 150–300 |
| UE5 Nanite (static) | — | millions OK | few | 4096+ | n/a |
Whole-scene limits matter more than single assets: mobile ≈ 100–300k tris visible and < 100–200 draw calls; PC ≈ millions of tris and < 2–5k draw calls.

## Decimate modes
| Mode | Use | Notes |
|---|---|---|
| `COLLAPSE` (ratio) | organic, scans, LODs | `use_symmetry`, vertex group factor to protect faces/hands; triangulates |
| `UNSUBDIV` (iterations) | meshes made by subdividing quads | restores the quad grid cleanly |
| `DISSOLVE` (planar, angle) | hard-surface / CAD | delimit `{"SEAM","SHARP","MATERIAL","UV"}`; keeps the silhouette, makes n-gons → triangulate on export |
Protect UV seams and silhouette: decimate a copy, then compare. If UVs tear at LOD1, the ratio is too aggressive for that topology, so re-unwrap or use a manual LOD.

## The hidden cost: vertex splits
GPU vertex count = unique (position, normal, UV, color) combinations. Every UV seam and hard edge **duplicates** vertices, so engine vertex counts are often 1.5–3× Blender's. Minimize seams where they aren't needed, keep hard edges = seams (so the split happens once), and don't add vertex colors or extra UV sets you don't use.

## LOD rules
- Halve the tris per level. Switch at screen size ~0.5 / 0.25 / 0.125 (UE "Screen Size", Unity LOD Group %, Godot `lod_bias` auto).
- LODs keep the same materials (or fewer: merge them at LOD2+), same pivot, same bounds.
- Skeletal LODs: remove finger/face bones at LOD2+ (the engine bone-reduction tools handle this). Keep the skinning on the same skeleton.
- Far LOD / foliage: impostor/billboard. Unreal Nanite (static, opaque/masked) and Godot's auto mesh LOD can replace a hand-made chain.
- Roblox: no manual LODs. `RenderFidelity=Automatic` does it. Keep each MeshPart ≤ 20k tris and use a simple `CollisionFidelity` (Box/Hull) for non-walkable parts.

## Draw calls and batching
- **Merge** static meshes that share a material and are always seen together (join objects). **Don't merge** across large areas, because that defeats frustum/occlusion culling.
- **Instancing**: repeated objects as linked duplicates (Alt+D, shared mesh) or collection instances. They export as instances (glTF `EXT_mesh_gpu_instancing` with `export_gpu_instances`) or as one mesh + transforms in the engine.
- **Atlases/trim sheets**: put many props on one texture set. Trim sheets let walls, panels and pipes share one 2k material.
- **Texture memory** (upper bound, uncompressed RGBA8 + mips): 1k = 5.3 MB, 2k = 21 MB, 4k = 85 MB. Engines compress (BC7/ASTC ≈ 4–8×). Pack grayscale maps into ORM channels to cut it 3×.

## Collision
Keep collision separate and simple: boxes/convex hulls of ≤ 32–255 verts. UE `UCX_<Mesh>_##`, Godot `-colonly`/`-convcolonly` suffix, Unity MeshCollider on a simplified mesh, Roblox `CollisionFidelity`. Never use the render mesh as a physics mesh for anything that moves.

## Rig and animation cost
Limit to 4 influences per vertex (`vertex_group_limit_total(limit=4)` + normalize). Remove non-deforming bones from the export (`use_armature_deform_only`). Bake constraints and drivers to keys. Shape keys cost memory per vertex, so drop unused ones and keep only deltas (glTF sparse accessors handle this).

## Gotchas
- Decimate on meshes with unapplied modifiers: `make_lods.py` evaluates them first. Other paths need you to apply them.
- Join (`Ctrl+J`) merges materials and UV maps by **name**. Rename the UV maps identically first, or the UVs get lost.
- The `Weld` modifier is the non-destructive merge by distance. Use `mode="CONNECTED"` to avoid welding separate parts.
- Triangulate before measuring if the engine will. Quads already count as 2 tris in the stats.


---
## Reference Module: `blender-asset-qa`

# Asset QA (review gate)

Never assume a generated or edited mesh is correct. Check it with numbers, then look at it.

## Procedure
1. **Automated check**, passing one asset's objects together:
   `scripts/qa_check.py -- --objects Body Head Hat --profile game`
   Profiles: `game` (default), `render` (lenient), `print` (watertight required), `roblox` (20k tris/mesh, watertight, no n-gons, ≤4 influences).
2. **Fix every `errors` entry** (table below), then re-run until `"pass": true`. Each warning must be either fixed or explicitly accepted, with the reason reported to the user.
3. **Visual check, always**:
   - Antigravity Headless (primary): run `review_shots.py` (`--mode random`, `--mode solid`, `--mode wire`) and inspect the rendered PNG contact sheet with `read_file` (or use live MCP `look` if connected).
   - Headless: `scripts/review_shots.py -- --objects ... --mode random` (one color per object, which makes detached pieces obvious), then `--mode wire` for topology. Open the returned PNG.
4. Report: tris per object, issues fixed, and remaining accepted warnings.

## What each finding means → fix
| Finding | Cause | Fix |
|---|---|---|
| `zfighting` A<->B | two surfaces facing the same way within `--eps` (1 mm) that overlap | delete the hidden duplicate, or offset ≥ 2–5 mm along the normal, or boolean/merge them |
| `back_to_back` | faces touching with opposite normals (boxes glued face-to-face) | delete the hidden faces (wasted tris, bake artifacts) |
| `floating` | island/object not touching any other part within `--tol` | move it to make contact (snap), bridge it, or join and merge. If floating is intended (sparks, UI), check it separately |
| `enclosed` | part fully inside another, not touching (eyes, internal mechanics) | usually fine. Confirm it's intended |
| `inside_out_islands` | closed part with normals pointing in | `mesh.normals_make_consistent(inside=False)` on that part |
| `inconsistent_normals_edges` | neighbouring faces wound in opposite directions | recalc normals; if it persists, look for non-manifold seams |
| `nonmanifold_edges` / `wire_edges` | >2 faces per edge, or stray edges | dissolve/delete the extra faces; `delete_loose` |
| `boundary_edges` | open holes (bad for print/Roblox/bakes) | fill (`fill_holes`/`edge_face_add`) or cap |
| `degenerate_faces` / `zero_length_edges` | collapsed geometry | `dissolve_degenerate(threshold=1e-4)` |
| `duplicate_verts` | unwelded seams | `remove_doubles(threshold=1e-4)` (Merge by Distance); check UV seams after |
| `ngons` | faces with >4 sides | triangulate/quadrangulate locally; n-gons are fine only on flat hard-surface faces that never deform |
| unapplied/negative scale | object transform | `transform_apply(rotation=True, scale=True)`; negative scale flips normals on export |
| `uv_maps: 0` / zero-area UV / overlap | missing or bad unwrap | `blender-retopology-uv` |
| unweighted / >4 influences | skinning | `blender-character-rigging` (`rig_check.py`) |
| `ground_z` ≠ 0 | asset floats or sinks | move the origin to the bottom and set z = 0 (props) |
| faces on empty/missing slot | material removed or index out of range | assign a material; engines show grey/magenta |
| `feeds [...] but is sRGB` | normal/roughness/metal/AO map tagged as color | `image.colorspace_settings.is_data = True` (Non-Color) |
| missing texture file | broken path, unpacked | relink (`blender-scene-setup` path cleanup) or pack |
| unused slot / Non-Color base color | leftovers, wrong tag | remove the slot; base color and emission are sRGB |

## Manual checks the script can't fully judge
- **Silhouette and proportions** at the target camera distance. Compare with references and real-world size (`ob.dimensions`).
- **Shading artifacts**: smoothing on hard edges (needs sharp edges/weighted normals), and pinching at poles on curved surfaces.
- **Intersections that look wrong** (a leg clipping a seat), even though they're "attached".
- **Interior/hidden geometry** that wastes tris (use `xray`).
- **Deformation**: pose the rig at extremes (elbow 140°, knee 150°, shoulder raised) and look for collapsing volume.
- **Material assignment**: slots and color spaces are checked automatically. Still look at whether each part got the *intended* material.

## Tuning
- `--eps` is the z-fight distance. Raise it to 0.005 for large environment scenes, and lower it to 0.0002 for tiny jewelry.
- `--tol` is the contact tolerance for detached parts. Raise it for chunky kitbash.
- `--no-modifiers` checks the base mesh. By default the evaluated (modifier) result is checked, which is what gets exported.
- Above `--max-tris` (300k), the z-fight and floating checks are skipped. Check high-poly sources per part instead.

## Shark Empire (`D:\SharkEmpire`) Mandatory Gate Note
For Shark Empire creatures, Pets, Bosses, and Eggs, run `qa_check.py --profile roblox` **plus** `D:\SharkEmpire\scripts\blender\mesh_topology_qa.py` (enforcing tier budgets `1,200-12,000` tris, symmetry `p95 < 0.5%`, and single-material `<Species>__<Joint>__<Zone>` pieces) and `render_creature_qa_views.py` (clay + `#FF00FF` magenta backface check).


---
## Reference Module: `blender-export-pipelines`

# Export Pipelines

The execution model is in `blender-core`. Run `blender-asset-qa` (and `blender-game-optimization` for budgets) **before** exporting.

## One call
```
scripts/export_asset.py -- --preset unreal_skeletal --objects SK_Hero --out //export/SK_Hero.fbx
scripts/export_asset.py -- --preset web --collection Export --out //export/scene.glb
scripts/export_asset.py -- --preset unity --objects SM_A SM_B SM_C --batch --out //export/x.fbx   # one file each, at origin
```
Presets: `roblox`, `roblox_gltf`, `unity`, `unity_skeletal`, `unreal`, `unreal_skeletal`, `godot`, `web`, `gltf`, `usd`. Pass any exporter kwarg with `--set key=value`. Every preset is tested with a round-trip that keeps scale and avoids a 100× armature scale.

## Engine reference (load only the one you need)
- [references/roblox.md](references/roblox.md): MeshParts, avatar bodies (R15), accessories, layered clothing cages, SurfaceAppearance, limits
- [references/unity.md](references/unity.md): FBX settings, Humanoid rigs, URP/HDRP maps, animation clips
- [references/unreal.md](references/unreal.md): static/skeletal FBX, root bone, collision UCX, LODs, Nanite, ORM/DirectX
- [references/godot-web.md](references/godot-web.md): glTF/GLB, import suffixes, three.js/Babylon, compression, KHR extensions

## Universal pre-export checklist
1. **Scale**: scene unit scale 1.0, objects at scale 1, rotation applied (except intentional object transforms). The presets handle unit conversion.
2. **Pivot/origin** where the engine expects it: props at the bottom-center, characters at the world origin between the feet, facing **-Y** (Blender front). Every preset converts that to the engine's forward.
3. **Modifiers**: the presets export the evaluated mesh. Mirror, bevel and weighted normals are kept; booleans become real geometry.
4. **Normals**: custom/weighted normals export. Smooth shading, plus hard edges marked sharp.
5. **Triangulation**: FBX presets triangulate (`use_triangles`) so the bake and engine tangents match. glTF always triangulates.
6. **Materials**: image-texture → Principled chains only, with names `M_*` and textures `T_*`. Procedural nodes don't export, so bake them first.
7. **Armature**: deform bones only, no leaf bones, rest pose = bind pose, 4 weights per vertex max, and the root at the origin.
8. **Animation**: one action per clip, named `Rig_Clip`. Bake constraints/IK to keys (`blender-animation`). FBX exports the active/NLA action per preset settings; glTF `ACTIONS` mode exports every action that has a slot for the armature.
9. **Naming**: unique, ASCII, no spaces. Engines key materials/meshes by name across reimports.

## Format choice
| Need | Format |
|---|---|
| Unity, Unreal (most stable for skeletal) | FBX |
| Godot, web, Roblox (supported), Unreal 5.x Interchange, Blender↔Blender | glTF 2.0 (`.glb`) |
| Film/VFX, Omniverse, Apple AR (`.usdz`), layout interchange | USD |
| Static geometry for printing/CAD | OBJ / STL (`wm.obj_export`, `wm.stl_export`) |
| Point caches / deforming sims | Alembic (`wm.alembic_export`) |

## Verify after export (required)
- The script returns `ok`, the file size, and for `.glb` a parsed summary (meshes, materials, images, animations, skins, tris, extensions). Compare it with what you expected.
- For FBX/USD: re-import into an empty scene (`import_scene.fbx` / `wm.usd_import`) and check `dimensions`, the armature scale (must be 1, not 100) and the action count.
- In the engine: scale against a reference (UE mannequin 180 cm, Unity capsule 2 m, Roblox character 5 studs), normals/smoothing, the normal map's green channel, and animation root motion.

## Collection exporters (re-export in one click, 4.2+)
See `blender-scene-setup`: `collection.exporters` stores the format + settings per collection, and `bpy.ops.wm.collection_export_all()` re-exports everything.

## Gotchas
- FBX `use_tspace` fails silently on n-gons. Triangulate first (the presets do).
- `bake_space_transform` (Apply Transform) is experimental. Use it for Unity static meshes only, never with armatures.
- glTF exports **actions** linked through slots/NLA. An action with no user on the armature is skipped (`export_animation_mode` options: `ACTIONS`, `ACTIVE_ACTIONS`, `NLA_TRACKS`, `SCENE`, `BROADCAST`).
- glTF needs image textures in PNG/JPEG/WebP. EXR/TIFF get converted (`export_image_format`).
- 5.3 glTF: `export_image_add_webp`/`export_image_webp_fallback` became `export_image_add_compressed_images` + `export_compressed_images_type` (`WEBP`/`KTX2`) + `export_compressed_images_fallback`. `at_collection_center` became `collection_center_mode`. Point clouds export (`export_pointclouds`).
- Linked library data exports fine, but make it local or override it if you need to modify it first.
- Shape keys: FBX exports them as blendshapes, glTF as morph targets (`export_morph`). Modifiers before the Armature modifier can block shape-key export in FBX (apply them first).

## Shark Empire (`D:\SharkEmpire`) Export Override
- Prefer `.glb` (`--preset roblox_gltf`) at `30 FPS` in Rest Pose with `1 glTF unit = 1 Roblox stud` (`-Z` forward in Roblox).
- Keep `ClassicStuddedHide` hide zones **untextured** (`TextureID = ""`, single material slot 0 per `<Species>__<Joint>__<Zone>` MeshPart) because Roblox disables `MaterialVariant` whenever `MeshPart.TextureID` is non-empty!


---
## Reference Module: `blender-environment-kits`

# Environment kits

The execution model is in `blender-core`. Custom GN tools are in `blender-geometry-nodes`, materials in `blender-texturing` (trims, vertex blends), and mood/weather in `blender-time-of-day`/`blender-weather-fx`.

## One call each
```
scripts/terrain.py -- --size 400 --res 513 --height 60 --type ridged --erosion 30 --flatten 0 0 40 --material
scripts/terrain.py -- --heightmap //hm.png --size 1000 --res 1009 --height 120 --export-splat //T_Splat.png
scripts/scatter.py -- --target Terrain --collection Trees --density 0.02 --min-distance 5 --max-slope 25 --height-max 45
scripts/scatter.py -- --target Terrain --collection Rocks --density 0.05 --max-slope 70 --align 0.8 --name ENV_Rocks
scripts/kit_check.py -- --objects SM_Wall_4m SM_Floor_4m SM_Door_4m --grid 0.5 --fix
```

## Terrain (terrain.py)
- Grid of `--res`² verts over `--size` m. Use **2^n + 1** for Unity (513/1025/2049, `.raw` 16-bit LE) and UE Landscape's recommended sizes (505/1009/2017/4033, 16-bit PNG). Above 1025, tile it.
- `--type fbm` (rolling), `ridged` (mountains), `hills` (hetero terrain). `--scale` = feature size m. `--erosion N` = thermal erosion steps (talus 33°): slopes relax and debris fills valleys. `--terrace` m = stepped flats. `--flatten X Y R` = a level play/build area blended back with a smoothstep.
- Writes `ENV_Slope` (deg/90) and `ENV_Height` (0–1) point attributes. `--material` builds grass/rock/snow from them: rock above 35°, snow above 75% height on slopes below ~40°, with noise-broken edges.
- Engines: `--export-heightmap` (PNG = 16-bit gray, `.raw` = 16-bit little-endian, row 0 = −Y edge; flip vertically in Unity if mirrored) plus `heightmap_z_scale_m` for the import Z scale. `--export-splat` = 16-bit RGBA weights (R grass, G rock, B snow, sum 1) for terrain layers. Both are written Raw (no display transform): measured round-trip error < 0.001.

## Scatter (scatter.py)
- One GN modifier per layer: Poisson disk (`--density` per m² max, `--min-distance` m), kept where the **interpolated surface normal** is within `--max-slope` and Z is inside `--height-min/max` (object space). `--mask` = vertex group or float attribute as density factor (paint it, or use `ENV_Height`).
- Collection children are instanced at their own origins with random yaw, `--scale` range, and `--align` (0 = upright trees, 0.6–1 = rocks hugging the slope). The source collection is excluded from the view layer.
- The result checks every instance against the real surface (`slope_max_deg`, `height_range`) and counts per source. Instances stay instances. `--realize` only when an exporter or boolean needs real mesh.
- Densities: forest trees 0.01–0.05/m² (min distance 4–8 m), bushes 0.05–0.2, rocks 0.01–0.1, grass clumps 2–20/m² (near camera only). Layer big → small: trees, then bushes masked away from trunks, then grass.
- Engines: glTF `export_gpu_instances=True` (EXT_mesh_gpu_instancing), or `--export-points file.json` (world transforms, Z-up m, wxyz quats) for UE foliage/PCG or Unity instancing scripts. FBX needs realized geometry or one object per instance.

## Modular kits (kit_check.py)
- **Metrics first**: pick a grid (0.5 m snap, 1/2/4 m modules) and keep it everywhere. Walls 3–4 m tall interior (player ~1.8 m eye 1.6 m, doors ≥ 1 × 2.2 m), floors 4 × 4 m, stairs 0.18 m rise / 0.28 m run. UE works in cm (×100 on import), Unity in m.
- **Pivot** convention (`--pivot corner` default, `bottom-center`, `center`) so pieces snap by increments. Footprint lengths are multiples of the grid. Thinner-than-a-cell dims (wall thickness, trims) may be off-grid.
- Open edges only on the piece's outer faces (seams); holes inside are errors. Seam verts must be on the grid so neighbours weld visually. Texel density within 25% of the kit median (`--texture` px). `SM_` names (`--prefix`).
- `--fix` applies rotation/scale and moves each origin to the pivot without moving geometry. Linked duplicates share mesh data, so fix the source once.
- Break repetition with trims and decals (`blender-texturing`), vertex-color blends, and rotated/mirrored variants (mirrors flip normals, so check with `blender-asset-qa`). Hide seams with trim pieces over joints.

## Gotchas
- Apply terrain/kit scale before scattering. Densities and slopes are world-based.
- Scatter height is in the target's object space. Keep terrains at the origin or offset `--height-*`.
- Huge Poisson counts are slow. Scatter per tile/area, or lower the density in the viewport and raise it for renders.
- Validate terrain + scatter with `blender-asset-qa` (floating instances on cliffs, z-fighting decals) and `blender-game-optimization` (instances, LODs, draw calls).


---
## Reference Module: `blender-geometry-nodes`

# Geometry Nodes

The execution model is in `blender-core`. Build trees with `scripts/gn_builder.py`, a compact JSON spec that's far cheaper than raw bpy. Look up exact socket names first, because they change between versions:
```
scripts/gn_builder.py -- --describe GeometryNodeDistributePointsOnFaces GeometryNodeInstanceOnPoints
scripts/gn_builder.py -- --spec scatter.json --apply Ground --set Density=20 Seed=3 Mask=@paint_mask
```
`--set Name=@attr` feeds a modifier input from a named attribute. The result reports evaluated vert/face counts and node warnings. The spec format is in the script docstring; full examples are in [references/recipes.md](references/recipes.md).

## Core concepts (get these right or nothing works)
- **Geometry** flows left→right through sockets with **circle** shapes. **Fields** (diamond sockets) are functions evaluated per element **on the node that consumes them**, in that node's domain/context.
- **Domains**: Point, Edge, Face, Face Corner, Spline, Instance, Layer. `Capture Attribute` freezes a field at a point in the graph (before topology changes), and `Evaluate on Domain` converts between domains.
- **Attributes**: built-ins (`position`, `normal`, `sharp_face`, `material_index`, `UVMap`...) plus named ones via `Store Named Attribute`. Named attributes persist after the modifier. That's how GN data reaches shaders (Attribute node) and exporters (glTF `export_attributes`, which exports names starting with `_`).
- **Instances** are cheap (one mesh, many transforms). **Realize Instances** only when you must edit per-instance geometry or export a single mesh. Realize as late as possible.
- Inputs exposed on the group interface become **modifier inputs** (5.2: `mod.properties.inputs.<identifier>.value`). Panels group them, menu sockets give enums.

## Zones and advanced types
| Feature | Nodes | Use |
|---|---|---|
| Simulation zone | `GeometryNodeSimulationInput/Output` (paired) | per-frame state: growth, particles, erosion; bake to keep |
| Repeat zone | `GeometryNodeRepeatInput/Output` | iterate N times (L-systems, relaxation, recursive subdivision) |
| For Each Element | `GeometryNodeForeachGeometryElementInput/Output` | run a sub-graph per element (per building lot, per island) |
| Closures / Bundles (5.0+) | `NodeClosureInput/Output`, `NodeCombineBundle`/`NodeSeparateBundle`, Evaluate Closure | pass functions/structured data around; reusable "strategy" node groups |
| Lists (5.2) | `GeometryNodeFieldToList`, `ListGetItem`, `ListLength`, `SortList`, `FilterList` | real arrays, not fields |
| Grids/SDF (4.x–5.x) | `MeshToSDFGrid`, `SDFGridBoolean`, `SDFGridFillet`, `SDFGridOffset`, `GridToMesh` | smooth booleans, remeshing, fillets, voxel effects |
| Grids/lists/curves (5.3) | `GridSolvePoisson`, `RasterizePoints`, `GridTopologyBoolean`, `GridDeactivateVoxels`, `GetGridNames`, `CombineList`, `ConstructCurves`, `GeometryMaterials`, `FunctionNodeGetVectorComponent` | fluid-like/voxel effects, fixed small lists, curves from position lists |
| Physics (5.2, experimental) | `GeometryNodeXPBDSolver` + bundles | node-based cloth/hair, see `blender-simulation` |
| Gizmos | `GizmoLinear/Dial/Transform` | viewport handles for inputs |
Zones need `input.pair_with_output(output)` (spec key `pairs`), plus items on the output node (`repeat_items`, `state_items`, ...; spec 4th node field).

## Procedure
1. Sketch the data flow: source geometry → selection/masks (fields) → generate/instance → transform/randomize → realize/merge → set materials/shading → output.
2. `--describe` every node type you'll use, then write the spec and build. Check `node_warnings` and the evaluated counts.
3. Expose only meaningful inputs (density, seed, scale range, materials), with min/max set.
4. Look at it (`look`), check `blender-asset-qa` if the result will be exported (realized geometry), and check `blender-game-optimization` for instance counts and tris.
5. Ship: either keep it procedural (the .blend/asset library), or apply the modifier / `visual_geometry_to_objects` for exporters.

## Rules
- Randomness: always expose a `Seed`, and use `Random Value` with the ID/Index field so results stay stable when counts change.
- Scale-independent setups use `Object Info` (Relative) and real units. Apply the object scale or read it explicitly.
- Materials: `Set Material` inside the tree. The material must exist in the file, and instances keep their own materials.
- Shading: GN output loses auto-smooth unless you add `Set Shade Smooth` + (5.x) the `Smooth by Angle` essentials group, or store `sharp_edge`.
- UVs: primitives output `UVMap` via their UV output. Store it with `Store Named Attribute` (Face Corner, 2D Vector, name `UVMap`) or it's dropped.
- Performance: avoid realizing millions of instances, prefer Points + instances for scatter, use `Merge by Distance` sparingly, and simulation zones need baking for playback/export (`object.geometry_node_bake_single` or modifier `bakes`).
- Node tools (`ng.is_tool = True`, `is_mode_edit` etc.) turn a group into an operator in the 3D View menus, for editing workflows.

## Gotchas
- 5.2: `mod["Socket_2"]` no longer works. Use `getattr(mod.properties.inputs, ident).value`, and `.type = "ATTRIBUTE"` + `.attribute_name` for attribute inputs. Compare and Random Value **sockets changed**: Random Value now has single dynamic `Min`/`Max`/`Value` sockets typed by `data_type`. Link by name, and `--describe` when unsure.
- 5.3: Import PLY's output is `Geometry` (was `Mesh`) and is a point cloud for Gaussian-splat files. Curve to Mesh adds `Miter Scale`; Realize Instances adds `Preserve Normals` (negative-scale instances).
- Sockets that are disabled for the current mode/data type are still in `node.inputs` with the same name. The builder picks the **enabled** one. Set `data_type`/`mode` props first (the builder sets props before links).
- `nt.interface.new_socket(...)` is the 4.0+ API (`ng.inputs.new` is gone).
- Exporters see the **evaluated** mesh. Instances become glTF instancing (`export_gpu_instances`) or are realized on export.


---
## Reference Module: `blender-clothing`

# Clothing

The execution model is in `blender-core`. The rig and weights are in `blender-character-rigging`, classic cloth settings in `blender-simulation`, and Roblox layered clothing cages in `blender-export-pipelines` (references/roblox.md).

## One call each
```
scripts/garment.py -- --body Body --group Torso --name Shirt --hide-body
scripts/garment.py -- --body Body --zmin 0.45 --zmax 1.05 --name Pants --offset 0.01 --drape 40 --morphs
scripts/garment.py -- --body Body --group Torso --name Armor --offset 0.02 --thickness 0.008
scripts/garment.py -- --check Shirt --body Body          # pose the rig first: checks the current pose
```

## How pros build game clothing
1. **Shape**: start from the body (extract + offset) for fitted clothes, or from flat patterns sewn by cloth sim (Marvelous Designer or Blender cloth with sewing springs) for loose ones. Simulate on the body in its **rest pose** (A/T).
2. **Game mesh**: retopo the high/sim result to clean, even quads with loops at the joints (elbows, knees, shoulders get 3 loops), then UV it. Bake folds into normal maps (`blender-texture-baking`) so the low mesh stays light.
3. **Skin**: copy weights from the body (same bones, same influences), clean them (limit 4, normalize, drop < 0.001), then blend toward smoother weights only on loose parts (skirts, coats) and add extra bones for those.
4. **Hide what's covered**: delete body faces under the garment (save tris, stop poke-through) or mask them per outfit. Keep one ring of skin under cuffs and collars.
5. **Verify in motion**: stress poses (`blender-character-rigging` `stress_poses.py`), then `--check` in each. Fix by easing (offset), smoothing the body there, weight tweaks, or hiding.

## garment.py
- Region: `--group` (body vertex group, weight > 0.5) or a world `--zmin/--zmax` band. The faces are copied in world space and pushed out along the vertex normals by `--offset` (ease: 5–10 mm fitted cotton, 10–20 mm jackets, 15–30 mm armor). Then `Solidify` adds `--thickness` (2–4 mm fabric, 5–10 mm leather/armor), growing outward. UVs carry over from the body.
- Weights: Data Transfer (`POLYINTERP_NEAREST`, all groups by name), applied, limited to `--max-influences`, normalized and cleaned. The body's Armature modifier is added and parented to the rig.
- `--hide-body`: `Hidden_<name>` vertex group (the region shrunk by one ring) + an inverted Mask modifier on the body. Swappable outfits toggle masks. For export, delete those faces on a body copy instead.
- `--drape N`: classic cloth (cotton-ish: mass 0.15, tension 15, bending 0.5, quality 8). The top 8% is pinned, the body collides at 3 mm, it settles N frames, then the result is applied. That gives gravity folds on loose areas. Use 30–60 frames.
- `--morphs`: for each body shape key, a same-named garment shape key, via Surface Deform bound in the rest pose and applied as a shape key per morph. Engines drive body and garment keys together (fat/thin, muscle, breathing). Measured: a 30% body morph pokes through 346 verts. With the matching garment key, 0.
- **Poke check** (also run at the end of every build): casts along each body vertex normal. If the garment is hit inward before outward (or sits < 0.5 mm away), it's poke-through. Verts that hit no garment within 0.1 m aren't covered and are ignored. It reports `covered_verts`, `poke_verts` and `poke_max_m`, uses the **evaluated** pose, and respects the body masks.

## Layered clothing
- Order from the skin out: underwear/base → shirt → vest → jacket → armor. Each layer offsets from the one below (run `garment.py --body Shirt` for a vest over the shirt) and copies weights from the body, not from the layer below.
- Interpenetration between layers in motion usually comes from mismatched weights. Copying all layers from the same body keeps them moving together.
- Roblox layered clothing needs `<Name>_InnerCage` + `<Name>_OuterCage` built from Roblox's template cages (same vert order/UVs). Other engines (UE Mutable/Unity) blend shape keys or use body-hiding masks. Same principle.

## Gotchas
- `shape_key_add()` creates keys at value 1.0 (measured). Set `.value = 0` when authoring morphs from Python.
- Surface Deform for **morphs only**: if left live together with an Armature modifier, the pose is applied twice. `--morphs` removes it after baking the keys.
- Apply the body's scale before building. Offsets and thickness are in meters.
- Cloth sims need the body's collision mesh at a modest resolution. Decimate a proxy for the collision if the body is > 50k verts.
- Run `blender-asset-qa` on the final garment (z-fighting with the body, floating parts, normals) and check its tris against `blender-game-optimization` budgets.


---
## Reference Module: `blender-hair-grooming`

# Hair grooming

The execution model is in `blender-core`. Hair physics details are in `blender-simulation`, and look-dev in `blender-lighting-lookdev`.

## One call each
```
scripts/groom.py -- --surface Head --mask Scalp --length 0.15 --children 150000 --clump 0.5
scripts/groom.py -- --surface Head --mask Beard --length 0.02 --droop 0.2 --curl 0.004 --melanin 0.9 --name Beard
scripts/groom.py -- --surface Body --length 0.025 --droop 0.3 --clump 0.3 --name Fur
scripts/groom.py -- --cards Hair --card-count 150 --atlas-res 2048 --out //textures      # game hair cards
```

## How pros groom
1. **Surface first**: the scalp is a mesh (or the head itself) with **UVs** (hair attaches by UV) and a **vertex group** painted where hair grows. That group becomes the density mask, so soft edges give a natural hairline.
2. **Guides → children**: a few hundred to a few thousand guides carry the shape, and thousands of interpolated children give the volume. Style the guides, never the children.
3. **Shape in layers**: length, then clump (strands gather into locks), then curl/wave, then frizz/noise, then profile (thin tips). Keep each a separate modifier you can toggle.
4. **Comb by hand** for anything hero: Curves Sculpt mode brushes (`Comb`, `Add`, `Puff`, `Pinch`, `Grow/Shrink`, `Smooth`, `Slide`, `Density`, `Delete`, `Pull Tips`). Procedural droop gives a believable base, not a hairstyle.
5. Look-dev under the final lights. Hair reads mostly from **specular** and depth (clumps catch highlights), not albedo.

## groom.py
- Runs 5.2's Add Empty Hair (`object.curves_empty_hair_add`). It parents to the surface, sets `surface`/`surface_uv_map`, adds **Capture Rest Geometry** to the surface, and adds the node **Hair Dynamics** modifier (pinned last, experimental). Then it stacks the bundled assets: Generate (`--density` guides/m²) → Interpolate (`--children`/m², `--viewport` fraction in the viewport) → Clump → Curl → Displace + Shrinkwrap (`--droop` × length down, kept 2 mm above the surface) → Noise → Set Hair Curve Profile (`--radius`, tip taper).
- **Clump/curl guide distance = 10% of `--length`.** The asset's default 0.1 m collapses a whole head into a few tufts.
- Each asset stays a modifier with live inputs, so tweak there. Inputs by name: `getattr(md.properties.inputs, identifier).value`; vertex-group masks use `.type = "ATTRIBUTE"`, `.attribute_name`.
- It reports curves, mean length, the max root gap to the surface (must be ~0) and the modifier stacks. Evaluated counts in background mode use the viewport amount.

## Numbers
| | Value |
|---|---|
| Human scalp | ~100–150k hairs, ~200/cm². CG: 30k–150k rendered strands, 300–3000 guides |
| Strand radius | real 0.03–0.05 mm. Use 0.05 mm (`--radius 0.00005`), thicker with fewer strands |
| Melanin (Principled Hair, Chiang) | black 1.0 · dark brown 0.8 · brown 0.65 · light brown 0.45 · blond 0.25 · platinum 0.1. Red: 0.5 + redness 0.9. Grey: 0 + tint |
| Roughness | 0.25–0.35 (glossy) … 0.5 (dry). Radial roughness 0.3 |
| Fur | length 1–5 cm, density 200k–2M/m², little clump |
`HUANG` (4.0+) models elliptical cross-sections and is better for close-ups. `CHIANG` is the reference default.

## Game hair cards (`--cards HAIR`)
- Picks `--card-count` well-spread strands (farthest-point sampling) of the evaluated groom and builds a ribbon along each: `--card-width` m, tapering to 30% at the tip, lying flat on the surface (side = tangent × surface normal). UV v runs root 0 → tip 1, one atlas column per card (`--atlas-columns`).
- Renders the atlas with Cycles from flat strand clumps: `T_<name>_BC` (darker roots, coverage in alpha, Standard view), plus `T_<name>_RootTip` and `T_<name>_ID` (Raw, linear data). The card material uses Dithered alpha with no backface culling.
- Pros layer cards from the scalp outward: dense, wide, opaque cards on the scalp to hide skin; mid layers; then thin flyaway cards on top. Budgets: hero 20k–60k tris, NPC 5k–15k. Bend cards in S/C shapes, never flat planes, and check from every angle. Engines use alpha test/dither + depth prepass, root-tip for darkening/AO and ID for per-strand variation. Add a tangent (flow) map along V for anisotropic specular.

## Export grooms
Strand hair for UE Groom/Houdini: Alembic (`wm.alembic_export`) or USD (`wm.usd_export(export_curves=True)`). Both write the evaluated curves (measured: 246/246 curves round-trip). Bake the modifier stack first if the target needs guides only.

## Gotchas
- No UVs on the surface means `Generate` has nothing to attach to. Add UVs before grooming.
- Changing the surface topology after grooming breaks attachment. Groom last, or re-run.
- Scale: apply the head's scale. Lengths and densities are world meters.
- Viewport: keep `--viewport` ≤ 0.2 on full heads. Final strand counts only appear in renders.
- Hair Dynamics simulates on playback. For stills on frame 1 it's a pass-through. Bake it (`blender-simulation`) before animated renders.


---
## Reference Module: `blender-simulation`

# Simulation

The execution model is in `blender-core`. Procedural sim zones are in `blender-geometry-nodes`.

## One call
```
scripts/sim_setup.py -- --rigid --active Crate1 Crate2 --passive Floor --density 500 --frames 1 120 --bake --to-keys
scripts/sim_setup.py -- --cloth Flag --preset cotton --pin Pin --colliders Pole --bake
scripts/sim_setup.py -- --gn-cloth Sheet --colliders Table --set Bendiness=0.5 Stretchiness=0.1 --bake
```
`--bake` steps through every frame in order (this works headless for point caches **and** GN simulation zones) and reports final positions and `min_z`, so you can verify contact. `--to-keys` turns rigid-body motion into keyframes for engines.

## Choose the solver
| Need | Use |
|---|---|
| Falling/stacking/destruction | Rigid Body (Bullet). Pre-fracture with Cell Fracture (extension) or GN Voronoi |
| Clothing, flags, drapes (production-proven) | Classic **Cloth** modifier + Collision modifiers |
| New node-based cloth/hair, custom forces, procedural setups | **Cloth Dynamics (Experimental)** / **Hair Dynamics** assets (5.2, XPBD) |
| Liquids, smoke, fire | Mantaflow fluid domain + flow/effector (`fluid.bake_all`) |
| Hair grooms | Curves objects + hair node assets (`procedural_hair_node_assets`), Hair Dynamics for motion |
| Growth, trails, custom per-frame logic | GN Simulation zone |
| Soft jiggle for games | bones with spring/jiggle in-engine, or Wiggle-style constraints baked to keys |

## Rigid bodies
- Real scale and real mass matter: mass = volume × density (wood 500–700, concrete 2400, steel 7850, plastic 950 kg/m³). The script computes it.
- Collision shape: `CONVEX_HULL` for dynamic objects (fast, stable), `MESH` only for **passive** concave colliders, and primitives (`BOX`, `SPHERE`, `CAPSULE`) when they fit.
- Stability: substeps 10 and iterations 10 (set by the script). Use a small collision margin (1 mm). Avoid objects starting interpenetrated.
- Export: bake to keyframes (`--to-keys`; the built-in `rigidbody.bake_to_keyframes` needs a UI, so the script samples `matrix_world` itself), then export the actions (`blender-export-pipelines`).

## Classic cloth
- Presets (from Blender's): cotton, denim, leather, rubber, silk. The mesh needs even quad density (2–5 cm edges for clothing). Use a subdivided plane or retopologized garment, never ngons.
- **Pinning**: vertex group with weight 1 = pinned (`settings.vertex_group_mass`). Animate pinned verts with hooks/armature.
- Collisions: colliders get a `COLLISION` modifier (thickness 1–5 mm), plus self-collision for folds. Raise `quality` (steps) for fast motion.
- Apply cloth as a shape (`modifier_apply_as_shapekey`) or bake to an Alembic/point cache for render. Games: bake to bones, or apply a static drape.

## Node-based dynamics (5.2, experimental)
- Assets live in `datafiles/assets/nodes/geometry_nodes_dynamics_assets.blend`: `Cloth Dynamics (Experimental)`, `Hair Dynamics`, `Collider`, `Set Effector`, `Custom Force`, `Custom Effector`. The script appends them.
- Cloth inputs include `Pin Group` (attribute), `Stretchiness`, `Bendiness`, `Substeps` (5), `Constraint Steps` (15), `Mass`, `Friction`, `Collision Radius`, `Linear Damping`, `Gravity`, `Tearing` (+ mode/threshold), `Effectors Collection`, `Effectors` (bundle).
- Colliders: put a `Collider` modifier on each collider object and add those objects to the collection fed into `Effectors Collection` (the script does both).
- Hair: Add → Empty Hair sets up the surface + `Capture Rest Geometry`. Hair Dynamics reads the rest/deformed surface through geometry bundles.
- Limits (5.2): no self-collision yet, no built-in wind/turbulence (build a `Custom Force`). Interfaces may change, so pin the Blender version in production.
- The solver itself (`GeometryNodeXPBDSolver`) takes a `World` bundle, `Delta Time`, `Substeps`, `Constraint Iterations`. Building directly on it is advanced; start from the assets.

## Fluids (Mantaflow) quick setup
Domain object (`FLUID` modifier `fluid_type="DOMAIN"`, `domain_type="LIQUID"|"GAS"`), resolution 64 preview / 128–256 final, cache directory set and `cache_type="ALL"` for headless; flow objects `fluid_type="FLOW"` (`flow_type` LIQUID/SMOKE/FIRE, `flow_behavior` INFLOW/GEOMETRY); obstacles `EFFECTOR`. Bake with `bpy.ops.fluid.bake_all()` under a context override with the domain active. This is slow. Test at low resolution first.

## Rules
- Simulations are frame-rate and scale dependent. Set `scene.render.fps` and the scale before tuning.
- Always bake before rendering/exporting, and never rely on viewport playback order.
- GN simulation zones: bake per modifier (`mod.bakes`, `object.geometry_node_bake_single`), or step frames sequentially (script) in background.
- Point caches in background: stepping frames from `frame_start` fills the cache. `ptcache.bake_all(bake=True)` needs a valid context.
- Verify with `look(mode="frames")` plus the numbers (`min_z` ≈ the collider top = contact, no tunnelling).

## Gotchas
- Objects tunnelling through colliders: thin colliders, too few substeps, or too-fast motion. Thicken, raise substeps/quality, or use a bigger collision distance.
- Exploding cloth at frame 1: starting interpenetration or a zero-area face. Run `blender-asset-qa`, offset the start.
- Rigid body world cache ranges are separate from the scene range (the script syncs them).
- Changing anything (frame range, settings) invalidates caches. Re-bake.


---
## Reference Module: `blender-stylized-npr`

# Stylized / NPR

The execution model is in `blender-core`. Base colors still come from `blender-pbr-materials`/`blender-texturing`. This skill replaces how they're lit.

## One call each
```
scripts/toon_setup.py -- --objects Hero Sword --bands 2 --rim 0.4 --outline 0.004
scripts/toon_setup.py -- --objects Hero --bands 3 --spec 0.3 --smooth-normals      # + engine outline data
scripts/toon_setup.py -- --objects Hero --lighting scene                           # EEVEE: all lights + cast shadows
scripts/toon_setup.py -- --line-art --outline 0                                    # scene-wide Line Art
scripts/toon_setup.py -- --objects Hero Sword --remove --line-art                  # exact restore
```

## toon_setup.py
- Inserts an `NPR_Toon` emission group between each material's Principled base color and the output, and records the original surface link for `--remove`. Re-running updates values in place.
- **`--lighting key`** (default, Cycles + EEVEE): shading = N·L against one sun (`--light`; `NPR_Key` is created if there's none). Drivers follow the sun's rotation, so rotate the sun to art-direct the shadow shape. This is how engine toon shaders work, and the look matches after export.
- **`--lighting scene`**: Shader to RGB on a white diffuse, so every light and cast shadow shapes the bands. **EEVEE only.** Measured: in Cycles, Shader to RGB returns a constant regardless of light (identical render at 0, 3 and 10 W/m² sun).
- Bands: 2 (lit/shadow, classic anime) or 3 (adds a mid band 0.45 above `--threshold`). `--softness` (0.02) is the half-width of the band edge, so 0 aliases. `--shadow-tint` multiplies the base color: use cool and saturated (0.6, 0.55, 0.75), never grey/black, because grey shadows read as dirty.
- `--rim` (0–1) adds a lit-side rim, and `--spec` (0–1) a hard Blinn highlight disc (0.2–0.4 for hair/metal, 0 for skin).
- Sets **view transform Standard**: AgX/Filmic desaturate and compress flat colors, so the albedo you pick is the pixel you get only under Standard. The original is restored on `--remove`.

## Outlines (pros use several at once)
| Method | Where it works | Notes |
|---|---|---|
| Inverted hull (`--outline`, m) | Cycles, EEVEE, engines | Solidify outward, flipped normals, outline slot, Backfacing→transparent. Width 2–6 mm on a 1.75 m character. `--outline-group` = vertex group for width (taper toward tips, 0 inside the mouth) |
| `--smooth-normals` | engine outline shaders | `NPR_OutlineNormal` corner color = position-welded normal in tangent space (0.5 + 0.5n). Hard edges/UV splits no longer open gaps. Decode `n = TBN·(c·2−1)` |
| Line Art (`--line-art`, Grease Pencil) | renders | contour + crease + intersection from the camera. Needs a scene camera. `--line-radius` (m) |
| Freestyle | renders | `scene.render.use_freestyle = True`, `line_thickness` px. Slowest, most options |
Known hull limits: lines at intersections and inner creases are missing (use Line Art for those in renders), and hard-edged meshes split the hull. In Blender, merge by distance before the Solidify. In engines, use `--smooth-normals`.

## Anime faces and hair
- Face shadows from real normals look blotchy. Transfer **custom normals** from a simple ellipsoid proxy: a Data Transfer modifier with `use_loop_data=True`, `data_types_loops={'CUSTOM_NORMAL'}`, `loop_mapping='POLYINTERP_NEAREST'` (no auto smooth needed since 4.1), masked by a face vertex group. Engines import the custom normals (FBX/glTF export normals).
- For a stylized nose/cheek shadow, many games use an SDF face shadow texture sampled with the light angle in-engine. Author it as a grayscale threshold map, not in the node tree.
- Hair: a strong `--spec` plus a hand-painted highlight band ("angel ring") in the base color texture.

## Grease Pencil (5.x API)
```python
gp = bpy.data.grease_pencils.new("Ink"); ob = bpy.data.objects.new("Ink", gp); scene.collection.objects.link(ob)
mat = bpy.data.materials.new("Ink"); bpy.data.materials.create_gpencil_data(mat); gp.materials.append(mat)
drawing = gp.layers.new("Lines").frames.new(1).drawing
drawing.add_strokes([3]); s = drawing.strokes[0]
for i, p in enumerate(s.points): p.position, p.radius = (i * 0.5, 0, 0), 0.01   # radius in m
```
Strokes expose `cyclic`, `material_index`, `fill_id`, `hide_stroke`. Raw attributes: `drawing.attributes` (`position`, `radius`). `GreasePencilv3`/`grease_pencils_v3` are gone (5.0). 5.2 Line Art can emit fill strokes (`fill_strokes`).

## To game engines
Node toon shading doesn't export. Export the base color textures and rebuild the toon ramp in the engine (UE material/post-process, Unity URP toon shader, Godot `ShaderMaterial`), driven by the same sun direction. Ship the hull as a second material slot (apply the modifier), or as `NPR_OutlineNormal` for a shader outline pass.
For flat, unlit assets in glTF, use a **Background** shader, or Light Path *Is Camera Ray* mixing Transparent→Background: both export as `KHR_materials_unlit`. Emission exports as emissive on a black base, not unlit (measured).

## Gotchas
- Apply scale before `--outline`: Solidify thickness is in object space.
- Bloom and AO fight the flat look. Keep the world dim and uniform, and use one key light plus maybe a rim light.
- `--lighting scene` bands shift with light energy (luminance 0.3 ≈ threshold 0). Raise/lower `--threshold` instead of the light power.


---
## Reference Module: `blender-scene-setup`

# Scene Setup & Hygiene

The execution model and verification steps are in `blender-core`.

## Procedure
1. Run `scripts/scene_audit.py` (add `--fix purge scale paths` only on files you own). It reports units, unapplied/negative scale, default names, objects in the scene root, missing images, orphans and far-off origins.
2. Set units: Metric, Unit Scale **1.0**, Length meters. Keep 1.0 even for Unreal/Roblox, because exporters handle the conversion (see `blender-export-pipelines`).
3. Build the collection layout (below). Every object must be in a named collection, never the scene root.
4. Name everything with the conventions below. Rename after every duplicate or join so no `.001` suffixes remain.
5. Set origins: props at the bottom-center (they sit on the ground at Z=0), characters at world origin between the feet, doors/hinges at the pivot.
6. Apply rotation and scale on meshes (Ctrl+A). Keep location unless the asset should export at the origin.
7. Re-run the audit. It's done when `issues` is empty or every remaining issue is intentional and explained.

## Collection layout (one asset per .blend, or one collection per asset)
```
ASSET_Crate
├── Crate_high      # sculpt / subdiv source (exclude from export)
├── Crate_low       # game mesh(es) SM_Crate, SM_Crate_LOD1..
├── Crate_bake      # cages, bake helpers
├── Crate_collision # UCX_SM_Crate_00 (UE) / Crate-col (Godot)
└── Crate_ref       # reference images/blockout (hide_render)
```
Use **Collection Exporters** (4.2+) to define the export once per collection, then re-export with one call:
```python
with bpy.context.temp_override(collection=col):
    bpy.ops.collection.exporter_add(name="IO_FH_gltf2")
ex = col.exporters[-1]; ex.export_properties.filepath = "//export/SM_Crate.glb"
with bpy.context.temp_override(collection=col):
    bpy.ops.collection.exporter_export(index=len(col.exporters) - 1)
```
`bpy.ops.wm.collection_export_all()` re-runs every collection exporter. 5.3: glTF exporters set the origin with `collection_center_mode` (`WORLD_ORIGIN`, `CENTER_MASS`, `OBJECT_POSITION`, `INSTANCE_OFFSET`). Collections also get one **importer** (USD only, `collection.importer_add` / `importer_import`) whose settings are saved in the .blend.

## Naming conventions (Unreal-style, accepted by all engines)
| Type | Pattern | Example |
|---|---|---|
| Static mesh | `SM_<Name>[_LOD#]` | `SM_Crate_LOD1` |
| Skeletal mesh / rig | `SK_<Name>` / `RIG_<Name>` (armature object `Armature` or `root`) | `SK_Hero` |
| Material | `M_<Name>` / instance `MI_<Name>` | `M_Wood_Oak` |
| Texture | `T_<Name>_<Suffix>`: `_BC` base color, `_N` normal, `_ORM` (R=AO G=Rough B=Metal), `_E` emissive, `_M` mask | `T_Crate_ORM` |
| Collision | UE `UCX_<Mesh>_##`, Godot suffix `-col`/`-colonly`/`-convcolonly` | `UCX_SM_Crate_00` |
| Bones/sides | `.L`/`.R` suffix (Blender mirror tools depend on it) | `upper_arm.L` |
| Actions | `<Rig>_<Clip>` | `Hero_Run` |
Use ASCII only, no spaces, and PascalCase or snake_case consistently across the project.

## Real-world scale reference (meters)
Door 2.0–2.1 × 0.9 · ceiling 2.4–2.7 · table 0.75 · chair seat 0.45 · counter 0.9 · stair rise 0.18 / tread 0.28 · adult human 1.7–1.8 (eyes 1.6) · car 4.5 × 1.8 × 1.5. Roblox: 1 stud ≈ 0.28 m; default character ≈ 5 studs tall. Wrong scale breaks physics, lighting falloff, DOF and texel density, so check `ob.dimensions` first.

## Linking, appending, overrides
- **Append** (`libraries.load(link=False)`) makes a local copy. Use it for one-off reuse.
- **Link** (`link=True`) is read-only, updates from the source and is what pipelines use. To edit a linked collection, add a library override: `ob.override_hierarchy_create(scene, view_layer, do_fully_editable=False)`. Only overridable properties (transforms, pose, and anything marked overridable) can change.
- Keep library paths relative (`//`). Check `bpy.data.libraries` for broken paths.

## Asset libraries
- Mark: `ob.asset_mark(); ob.asset_generate_preview()`. Metadata goes in `ob.asset_data` (`author`, `description`, `license`, `tags.new("wood")`, `catalog_id`).
- Catalogs live in `blender_assets.cats.txt` at the library root, one line per catalog: `UUID:Path/Sub:Simple Name`.
- Register a library with `prefs.filepaths.asset_libraries.new(name=..., directory=...)`. 5.2+: remote libraries via `use_remote_url` + `remote_url`. In 5.2 `active_asset_library` indices are offset by 2 ("All", "Essentials").
- Import method per library: `LINK`, `APPEND`, `APPEND_REUSE` (default; reuses already-appended data).

## Hygiene rules
- Purge orphans before shipping (`bpy.data.orphans_purge(do_recursive=True)`). Use fake users only on purpose.
- Image paths: relative (`file.make_paths_relative`), or pack for single-file delivery (`file.pack_all`).
- Never ship multi-user mesh data that has an unapplied per-object scale. Instances are fine, but bake scale before export.
- Hide helpers with `hide_render=True` **and** exclude them from export collections; viewport hiding alone isn't enough.
- One active scene per file for delivery. Extra scenes confuse exporters (`use_active_scene`).


---
## Reference Module: `blender-pipeline-automation`

# Pipeline Automation

The execution model is in `blender-core` (`run_in_blender.py` finds Blender and prints only the JSON results).

## Batch one-liners
```
blender -b -P scripts/batch_process.py -- --in "assets/**/*.fbx" --op convert --to glb --out export/
blender -b -P scripts/batch_process.py -- --in library/ --op report                      # inventory JSON lines
blender -b -P scripts/batch_process.py -- --in "src/*.blend" --op script \
    --script ../blender-asset-qa/scripts/qa_check.py --kwargs '{"profile":"game"}'       # QA a whole library
blender -b -P scripts/batch_process.py -- --in src/ --op script --script ../blender-game-optimization/scripts/make_lods.py \
    --kwargs '{"rename":true}' --save-to processed/                                      # LODs for every file
```
Each file is streamed as one JSON line with `ok`, timing and results. Failures don't stop the batch, and the summary lists them. **Parallel**: start N processes with `--shard 0/N` … `--shard N-1/N` (Blender uses one core for Python, so processes scale with CPU/GPU count).

## Headless CLI essentials
| Flag | Meaning |
|---|---|
| `-b` | background, no UI. Put it **first** |
| `file.blend` | open before running scripts. Order matters: args run left to right |
| `-P script.py` / `--python-expr "..."` | run Python |
| `--python-exit-code 1` | non-zero exit if the script raises (CI) |
| `--factory-startup` | ignore user prefs/add-ons (reproducible). Bundled add-ons still load |
| `--addons rigify,io_scene_fbx` | enable specific add-ons |
| `-E CYCLES -o //out/#### -F PNG -s 1 -e 10 -a` / `-f 5` | render (`blender-rendering`) |
| `--command extension build/validate/install-file` | extension tooling (`blender-addon-development`) |
| `-- --my args` | everything after `--` goes to the script (`sys.argv[sys.argv.index("--")+1:]`) |
| `--log "*"`, `--debug-python` | debugging. 5.0 changed the log format, so don't regex progress lines |
Environment variables: `BLENDER_USER_SCRIPTS`, `BLENDER_USER_EXTENSIONS`, `BLENDER_SYSTEM_PYTHON`. Use `OCIO` for custom color configs.

## bpy as a Python module
`pip install bpy==5.3.*` (or `5.2.*` for the LTS) (Python 3.13, matching the Blender release) gives `import bpy` in plain Python, which is handy for pytest/CI/web services. It has no UI and no GPU module by default, and it's large (~300 MB). Version-lock it with the Blender you target. The `bpy` wheel and the CLI behave the same for data API work.

## Library patterns
- **Append/link**: `bpy.data.libraries.load(path, link=...)` (see `blender-core/references/bpy-patterns.md`). 5.2: `data_from.libraries` exposes nested library paths when loading.
- **Write a subset**: `bpy.data.libraries.write(path, {datablocks}, fake_user=True, path_remap="RELATIVE_ALL")` builds asset/library files from a session.
- **Find files**: `bpy.data.file_path_foreach(...)` (5.2 flags: `EXPAND_TOKENS` for UDIMs, `EXPAND_SEQUENCES`, `EXPAND_CACHES`), and `bpy.utils.blend_paths(absolute=True)` lists every external path.
- **Remap/relocate**: `bpy.ops.file.find_missing_files(directory=...)`, `make_paths_relative`, `pack_all`. Libraries: `lib.filepath = new; lib.reload()`.
- **Iterate every ID**: `bpy.data.all_ids` (5.2; order isn't stable in 5.3, so sort by name if output must be deterministic), and `bpy.data.orphans_purge(do_recursive=True)` for cleanup.

## Robustness rules
- One task per process where possible. Long Blender sessions leak (images, undo). `batch_process.py` reuses the process but resets with `read_factory_settings(use_empty=True)` / `open_mainfile`.
- Never write into the source folder by default. Use separate `--out`/`--save-to`, and write with `copy=True`.
- Make scripts idempotent: re-running replaces their own outputs (named prefixes, `exist_ok`).
- Log JSON, not prose: one object per file/job, so agents and CI can parse it cheaply.
- Pin the Blender version (5.2 LTS, or 5.3) for a project. Record `bpy.app.version_string` + hash (`bpy.app.build_hash`) in the outputs.
- Paths: `bpy.path.abspath("//x")` is relative to the **opened** .blend. In headless batches use absolute paths, or set them after `open_mainfile`.
- GPU in containers: Cycles CUDA/OptiX needs the NVIDIA container runtime. Otherwise use CPU. EEVEE needs a GPU/EGL even headless.

## CI recipe (GitHub Actions)
Download the Linux tarball (`https://download.blender.org/release/Blender5.3/blender-5.3.0-linux-x64.tar.xz`), cache it, then `blender -b --factory-startup --python-exit-code 1 -P tests/run_all.py`. This repo's `.github/workflows/ci.yml` is a working example.


---
## Reference Module: `blender-addon-development`

# Add-on (Extension) Development

The execution model is in `blender-core`. Start from `assets/addon_template/` (validated, built, and registered in CI): `blender_manifest.toml`, `__init__.py`, `operators.py`, `ui.py`.

## Procedure
1. Copy the template, then set `id` (lowercase_underscores, permanent), `name`, `tagline` (no trailing period, ≤ 64 chars), `maintainer`, `version` (semver), `license` (SPDX, GPL-3.0-or-later for code using bpy), and `blender_version_min = "4.2.0"` or higher if you use newer APIs (e.g. `"5.2.0"` for the GN `properties.inputs` API).
2. Write classes with the prefix convention `MYTOOL_OT_x` (operator), `_PT_` (panel), `_MT_` (menu), `_PG_` (property group), `_AP_` (preferences), `_UL_` (UI list). `bl_idname` for operators is `my_tool.verb_noun`.
3. Validate and build:
   ```
   blender --command extension validate ./my_tool
   blender --command extension build --source-dir ./my_tool --output-dir ./dist
   blender --command extension install-file -r user_default -e ./dist/my_tool-1.0.0.zip
   ```
4. Test headless: register the package in-process, call operators with `temp_override`, and assert on data (see `tests/test_addon.py` in this repo).

## Rules (extension-era, 5.x)
- **Relative imports only** (`from . import ops`). The package name is decided by Blender, so preferences use `bl_idname = __package__`.
- No `bl_info` (it's ignored for extensions). Everything goes in the manifest.
- **No network or file access at import/register time.** Declare `[permissions]` (`files`, `network`, `clipboard`, `camera`, `microphone`) with a reason. Check `bpy.app.online_access` before any network call.
- **Third-party Python packages**: ship `.whl` files in `./wheels/` and list them under `wheels = [...]`. Never `pip install` at runtime. Platform-specific wheels require `platforms = [...]`.
- **Properties (5.0+)**: `bpy.props` values are attributes, not dict entries (`scene["my_prop"]` no longer reaches them). For read-only props use `options={'READ_ONLY'}`. `get_transform`/`set_transform` adapt values while keeping storage. Register with `PointerProperty(type=PG)` on an ID type, and `del` it on unregister.
- **Operators**: `bl_options={"REGISTER","UNDO"}` for undo plus a redo panel. `poll()` guards the context. Return `{"FINISHED"}`/`{"CANCELLED"}`. `self.report({"WARNING"}, msg)` for user feedback. Don't call other operators in loops if a data API exists.
- **UI**: `layout.use_property_split = True` gives modern alignment. Panels in the N-panel use `bl_region_type="UI"` + `bl_category`. Append menu entries with `VIEW3D_MT_*.append(func)` and remove them on unregister.
- **Unregister** everything in reverse order (classes, props, menus, handlers, timers, keymaps, draw handlers). Leaks break reloading.
- **Drawing** (overlays): `gpu` module + `gpu_extras.batch`. `bgl` was removed in 5.0. Textures come from `gpu.texture.from_image(img)`. For scene-linear images use `draw_texture_2d(..., is_scene_linear_with_rec709_srgb_target=True)`.
- **Long tasks**: a modal operator with a timer (`wm.event_timer_add`), or `bpy.app.timers.register` with chunked work. Never block the UI for seconds.
- **Handlers**: decorate persistent ones with `@bpy.app.handlers.persistent`. Keep them cheap (they run every frame/depsgraph update).
- **Keymaps**: add them to `wm.keyconfigs.addon`, store `(km, kmi)` pairs, and remove them on unregister.
- **Translations / i18n**: `bpy.app.translations.register(__package__, dict)`.

## Publishing (extensions.blender.org)
The Blender ID account uploads the built zip. Requirements: a valid manifest, a GPL-compatible license, no obfuscated code, no bundled binaries without source, and permissions declared. Screenshots/README go on the website listing. Update with a higher `version`.

## Gotchas
- `context.scene` inside a draw function can be `None` in some editors. Guard it.
- Storing Blender data references (`bpy.types.ID`) in Python globals crashes after undo or file load. Store names or `session_uid`, and look them up again.
- `bpy.utils.register_class` fails if annotations use `=` instead of `:` for properties.
- 5.0 made several bundled modules private (`rna_info`, `bl_ui_utils`...). Don't import them.
- 5.1 no longer loads the user site-packages by default. Bundle wheels instead of relying on user installs.
- 5.2: `PreferencesFilePaths.active_asset_library` indices are offset (the "All"/"Essentials" entries come first). `UILayout.template_palette(color=)` is removed. New: `UILayout.link`, `UILayout.textbox`, `bpy.data.all_ids`, `Window.screenshot`.
- 5.3: `bpy.data.all_ids` order is an implementation detail. New: `UILayout.label_multiline()`, `auto_keymap=` on `invoke_popup`/`popover`, `window_manager.undo_stack` (read-only), `constraints.new(type, name=)`, `KDTree(n, dimensions=2)`, `gpu.types.GPUStorageBuf`, and bundled `OpenEXR`/`opentimelineio` modules. Vulkan is the default GPU backend on Windows/Linux, so test `gpu` drawing there.


---
## Reference Module: `blender-video-editing`

# Video editing and tracking

The execution model is in `blender-core`. Rendering the 3D shots and the compositor (5.0 API) are in `blender-rendering`.

## One call each
```
scripts/vse_edit.py -- --clips //renders/sh010/ //renders/sh020/ //logo.png --crossfade 12 --title "Project" --audio //music.wav --out //edit.mp4 --render
scripts/vse_edit.py -- --clips a.mp4 b.mp4 c.mp4 --crossfade 0 --fps 24 --out //review/f_#### --render   # hard cuts to PNG
```
```python
import track_camera; print(track_camera.run(clip="C:/shots/sh010.mp4", focal=35, sensor=36))  # live/MCP only
```

## vse_edit.py
- Builds into its own `Edit` scene (`--scene`), so 3D scenes stay untouched. Clips go on alternating channels 1/2, crossfades (`CROSS`) on 3, the title on 4, clip audio on 6/7 (movies get their sound strip), and music on 8 (trimmed to the edit with a `--audio-fade` volume fade-out).
- A clip may be a movie, a still (`--still-seconds`), a folder of frames, or a `####` pattern. Each crossfade overlaps the previous clip by `--crossfade` frames, so the edit gets shorter by that much per cut. Re-running replaces the previous edit.
- Sets **view transform Standard**: footage must pass through untouched (measured: AgX turned pure red into 0.86/0.23/0.13). Grade on purpose with strip modifiers instead.
- Output: `.mp4/.mov/.mkv` = H.264 (CRF high, preset good) + AAC 192k stereo. Any other path = PNG frames. 5.0+ needs `image_settings.media_type = "VIDEO"` **before** `file_format = "FFMPEG"`. It reports the file size, and the test decodes it back (frame count, size).

## Editing rules pros follow
- **Match the frame rate first** (`--fps` = the footage/render rate). Mixed rates drift audio. Re-render or retime (`SPEED` effect) instead.
- Heavy footage: build proxies (`strip.use_proxy = True`, 25/50%, `sequencer.rebuild_proxy`). 5.2 builds only proxies (no `.blen_tc` timecode files anymore).
- Per-strip color: `strip.colorspace_settings.name` (sRGB for 8-bit video, Linear Rec.709 for EXR renders). A dedicated edit scene keeps 3D color settings out of the edit.
- 5.2 API: `strips.new_movie(..., stream=N)` / `new_sound(stream=N)` pick a stream from multi-track files. `strip.connections` lists connected strips. New effect type `COMPOSITOR` (a node-tree effect). Text strips have Subtitles / Main Title / Corner Title presets in the UI. Timing uses `left_handle`/`right_handle`/`duration` (5.1 names). Strip keyframes live on the **scene's** action.
- 5.3: overlap mode `EXPAND` → `RIPPLE` (`tool_settings.sequencer_tool_settings.overlap_mode`). Strips are no longer clamped to their content by default (`preferences.edit.clamp_strips_by_default`). Scene strips follow their scene's frame range. OpenTimelineIO: `wm.otio_import` / `wm.otio_export`.

## Motion tracking (track_camera.py, live session)
- The Clip Editor operators need a window, so this borrows the largest area, runs, and restores it. In `-b` it raises. It detects features at the first and last frame, tracks both ways, deletes tracks shorter than `min_frames`, solves (auto keyframes, refines focal only if unknown), deletes tracks above `max_error` px and re-solves, then runs `setup_tracking_scene` (camera + Camera Solver constraint, background footage, frame range).
- Measured on a synthetic 40-frame dolly at 960×540: 56 tracks, **0.19 px** solve error, 35 mm focal kept exactly. Quality bar: < 0.3 px great, < 0.5 good, > 1 px slides.
- Give `focal`/`sensor` whenever known. The solver is far more stable than when refining the focal. Set the sensor before the focal (focal is stored in px).
- Nodal pans (camera only rotates): `tripod=True`. A normal solve fails without parallax.
- Orient the scene after solving (UI, Clip Editor context): select 3 floor tracks → `clip.set_plane(plane="FLOOR")`, 1 track → `clip.set_origin()`, 2 tracks a known distance apart → `clip.set_scale(distance=…)`. Otherwise scale and up are arbitrary.
- Other jobs: screen/sign replacement → `clip.create_plane_track()` on 4+ tracks of a planar surface. Shaky footage → 2D stabilization (`tracking.stabilization.use_2d_stabilization`, add tracks). Points for modeling → `clip.bundles_to_mesh()`.

## Shooting/footage tips that make solves work
Fast shutter (little motion blur), real parallax (move the camera, don't just pan), textured static surfaces at several depths, no rolling-shutter whip pans, and a lens grid shot to calibrate distortion when using wide lenses.

## Gotchas
- `bpy.ops.render.render(animation=True)` renders the sequencer only when `scene.render.use_sequencer` is on and the strips are in the **scene being rendered**. The script renders its own edit scene.
- Removing a clip also removes its effect strips. Collect names before deleting in loops.
- Image sequences must be contiguous. Missing frames show as black.


---
## Reference Module: `blender-workflow-recipes`

# Workflow Recipes

In Antigravity, run any script headless via `python "D:/SharkEmpire/.agents/skills/blender-core/scripts/run_in_blender.py" [--blend F.blend | --import M.glb] <script.py> -- ...` (auto-resolves `<script.py>` across all `blender-*` skills; inspect rendered PNGs with `read_file`). **Gate** = stop and fix before continuing. Save after every stage (`--save`).

## 1. Game prop, mid-poly (fast, no bake)
1. Blockout at real scale (`blender-hardsurface-modeling`). Gate: `ob.dimensions` vs reference.
2. UV the blockout **before** beveling (the Bevel/Boolean modifiers carry UVs): `uv_pack.py --objects SM_X --method seams --seams-from-sharp 60` → `texel_density.py --res 2048 --set 512`
3. `apply_stack.py --objects SM_X --preset midpoly [--cutters ...]` (keep it live; `--apply --triangulate` only on the export copy)
4. Materials: `build_pbr_material.py --preset ...` or tiling/trim textures.
5. Gate: `qa_check.py --objects SM_X --profile game` passes, plus `look` (angles, material + wireframe).
6. `mesh_stats.py --budget <platform>` → `make_lods.py --objects SM_X --rename`
7. `export_asset.py --preset <engine> --objects SM_X_LOD0 SM_X_LOD1 ...` Gate: re-import dims / GLB summary.

## 2. Game prop, high → low baked (hero quality)
1. High poly: hardsurface `--preset subd` or sculpt (`sculpt_ops.py`), named `X_high`.
2. Low: `auto_retopo.py --objects X_high --tris N --method planar|decimate|quadriflow`, or manual. Rename it `SM_X`.
3. `uv_pack.py --objects SM_X --method seams --seams-from-sharp 60 --margin-px 16`
4. Gate: `qa_check.py` on `SM_X` (game) **and** `X_high` (render profile, no inverted parts).
5. `bake_maps.py --low SM_X --high X_high --maps normal ao curvature id --pack-orm [--directx for Unreal]`
6. `build_pbr_material.py --name M_X --textures //textures --objects SM_X`. Wear/grime: `smart_material.py --curvature-map //textures/T_X_CURV.png --ao-map //textures/T_X_AO.png --wear 0.4 --grime 0.4`, then self-bake (`bake_maps.py --low SM_X --maps basecolor roughness metallic`) (`blender-texturing`).
7. Gate: `look` in material shading (no seams/waviness), then steps 6–7 of recipe 1.

## 3. Game character (sculpt or AI mesh → animated export)
1. Source mesh (sculpt / `generate_3d` / scan) at real height, facing -Y, feet on Z=0. Run `qa_check.py --profile render`.
2. `auto_retopo.py --method quadriflow --tris 20000` (or manual retopo for heroes, keeping the edge flow rules). `uv_pack.py --method min_stretch`.
3. `bake_maps.py --low Body --high Body_src --maps normal ao basecolor` (basecolor via emission override if the source has colors/materials).
4. `rigify_build.py --add basic_human --fit Body` → place joints (look xray) → `--metarig META_Body --generate`
5. `bind_mesh.py --armature RIG_Body --meshes Body` → `stress_poses.py --armature RIG_Body` → `look(mode="frames")`. Gate: no collapse at the elbows/knees/shoulders. Fix weights.
6. `rigify_build.py --rig RIG_Body --game-skeleton` → `rig_check.py --armature GAME_RIG_Body --profile unity|unreal`
6b. Clothes and hair: `garment.py --body Body --group Torso --name Shirt --hide-body --morphs` (`blender-clothing`), `groom.py --surface Head --mask Scalp` → `--cards Hair` for engines (`blender-hair-grooming`). Gate: `garment.py --check` in every stress pose.
7. Animate on RIG_Body, or retarget mocap: `retarget.py --source Mocap --target RIG_Body --show-map` → run (`blender-animation`). Then `bake_action.py --source RIG_Body --target GAME_RIG_Body [--root-motion xy --hips spine]` and `loop_check.py --fix` on cycles.
8. `export_asset.py --preset unity_skeletal|unreal_skeletal --objects GAME_RIG_Body` (meshes are included as children). Gate: GLB/FBX summary shows skins + all clips. Engine scale check.

## 4. Roblox
- **MeshPart prop**: recipe 1 with `--profile roblox` in QA (≤20k tris, watertight, no n-gons, single UV 0–1), separate grayscale maps (no ORM), `export_asset.py --preset roblox` (FBX) or `roblox_gltf`. Textures 1024² (PBR).
- **Rigid accessory**: ≤4k tris, an attachment point empty matching an R15 `_Att` name, `--preset roblox`.
- **Layered clothing**: start from Roblox's official cage templates. Build `<Name>_InnerCage`/`_OuterCage` (never change cage vertex count/order/UVs), skin to R15 bones, ≤4 influences, no weights on Root. Validate in Studio's Accessory Fitting Tool.
- **Avatar body**: 15 `_Geo` parts, R15 skeleton, attachments, outer cages, 10,742 tri budget. Read `blender-export-pipelines/references/roblox.md` first.
- Upload: Studio `AssetService:CreateAssetAsync` for batches.

## 5. Cleaning AI-generated / downloaded assets
1. Import (`import_asset` / `generate_3d` / file). Scale to real size (`world_bounding_box`), origin to the bottom, ground at z=0, `transform_apply`.
2. `scene_audit.py --fix purge scale` → `qa_check.py --profile game`. Typical findings: non-manifold, duplicate verts, inverted islands, floating debris, z-fighting shells.
3. Fix: `make_lods.py --cleanup` (merge/degenerate/loose), recalc normals, delete floating debris (or `remesh` via `sculpt_ops.py` for garbage topology), then `auto_retopo.py --method decimate` to budget.
4. Re-UV if the UVs are fragmented (`uv_pack.py`) and re-bake from the original (`bake_maps.py --high original`).
5. Gate: QA passes + `look`. Never ship generated meshes unreviewed.

## 6. Procedural environment
1. `terrain.py --size 400 --res 513 --type ridged --erosion 30 --material` (or `--heightmap`), then one `scatter.py` layer per biome element (trees by slope/height, rocks aligned, grass masked) (`blender-environment-kits`). Custom scatter logic: `gn_builder.py` (recipes in `blender-geometry-nodes/references/recipes.md`). Modular buildings: `kit_check.py --grid 0.5 --fix` on every kit piece.
2. Assets to scatter: optimized props with LODs (recipe 1). Keep instances (don't realize) for engines that support instancing (`export_gpu_instances`).
3. Gate: `mesh_stats.py` on the evaluated result, plus `look` from the gameplay camera height.

## 7. Web / AR asset
Recipe 1 or 2 with budgets `--budget web` (≤30k tris, 1–2 materials, 2k textures) → `export_asset.py --preset web` (meshopt + WebP) → optional `gltf-transform optimize --texture-compress ktx2`. USDZ for iOS AR: `--preset usd --out x.usdz`. Gate: GLB summary (size < 5 MB) and Khronos PBR Neutral look-dev match.

## 8. Product shot / turntable
1. Materials with measured values (`build_pbr_material.py --preset`), and QA for z-fighting/floating parts (very visible in close-ups).
2. Set the render resolution, then `turntable.py --objects Product --rig studio --backdrop --frames 120 --lens 85`
3. `render_batch.py --preset preview --frames 1` → review → `--preset product --frames 1-120 --format PNG` → encode, or `--format MP4`.
4. Gate: no fireflies or clipped highlights (AgX / Khronos PBR Neutral), and the product sits on the backdrop (contact shadow).

## 9. Mood / weather shot (rainy night, snowy morning, foggy dawn)
1. Scene at real scale with a camera. QA the hero assets first (wet reflections and snow expose z-fighting and gaps).
2. `scene_mood.py --time night --fog-visibility 250` (or `--mood cyberpunk|horror|underwater|desert`). Add practical lights (street, windows, neon) at real color temperatures.
3. Weather: `precipitation.py --type rain --intensity heavy --ground <ground/roofs>` → `surface_weather.py --objects <surfaces> --wetness 0.7 --puddles 0.4 --ripples 1 --streaks 0.5` → `lightning.py --flashes 2`. Snow: `--type snow` + `--snow 0.8 --snow-depth 0.06`.
4. Gate: `render_batch.py --preset preview --frames <mid>,<flash>` at the final aspect ratio. Rain must read (backlit), puddles must reflect a light, the night must keep contrast. Then render the full loop (frame range = the precipitation loop).


---
## Reference Module: `roblox-3d-model`

# Roblox 3D models, headless

> **KAGGLE IS OFF. Do not use it (2026-10-19).** Kaggle's Terms of Use allow only
> "internal, personal, non-commercial use", and its Acceptable Use Policy
> (kaggle.com/aup) bans using its resources for "server farming" or "activity
> unrelated to ML data science". Running this skill's batch stage on Kaggle got
> the author's account banned for "resource abuse". The Kaggle scripts now stop
> with this message instead of running. Do not route around that, and never make
> a second Kaggle account: the Terms ban that outright.
>
> Until a checked replacement is wired in: hard-surface props go through Kiln
> (`references/kiln-route.md`, runs locally, no GPU). Organic meshes come one at
> a time from the Hugging Face Space (`scripts/image_to_3d.py`). Read Hugging
> Face's terms for your use before relying on it: they have not been checked for
> this. With a 16GB NVIDIA GPU you could run Hi3DGen yourself, but this skill
> does not ship a script for that yet.

> **First time on this machine?** Read `LOCAL.md` in this folder. If it does not exist, run the
> `roblox-skills-setup` skill (or copy `LOCAL.template.md` to `LOCAL.md` and fill it in).
> `LOCAL.md` holds your paths and tool locations; it is yours and is never shared.

Text prompt in, a game-ready MeshPart in Studio out. Six stages, one gate.

```
prompt -> 2D concept image -> [VERIFY] -> Hi3DGen (600k faces) -> Blender (decimate, UV, bake) -> Open Cloud upload -> Studio wire
```

The pipeline is your own toolchain, not Roblox's `generate_mesh`. Cube 3D is the
Tier 1 fallback if a stage fails on the day, nothing more.

**Read the shape-class fork below before starting.** This pipeline is the wrong
tool for hard-surface props and the cost of finding that out at stage 4 is real.

## STATUS: geometry works, texturing works as of 2026-08-26

Proven end to end on 2026-08-24 against real assets (a cow and a pig), on Kaggle. Stage 4b was broken on that run and was **rebuilt and verified
on 2026-08-26** against the same two assets. Read this before trusting any stage.

| Stage | State |
|---|---|
| 1-2 concept image + gate | **works.** 16/16 generated, and the gate rejected 2 of them on sight |
| 3 Hi3DGen | **works** (measured on Kaggle, which is now OFF). ~102 GPU-seconds per asset, ~600k faces out |
| 4 Blender weld/decimate/UV/normal bake | **works.** 74:1 and 104:1 reductions, 6,000 tris, maps baked |
| 4b colour | **works. PAINT it** (`paint_texture.py`), do not project. Projection was rebuilt on 2026-08-26 and still smears; painting is exact. See below |
| 5 upload | **works**, run end to end 2026-08-26. Free: Open Cloud key costs nothing and Model/Image uploads cost no Robux. Needed only for a PERMANENT asset; stage 6 iterates with no upload at all |
| 6 Studio wiring | **works**, verified 2026-08-26 in Studio 0.735.639: 5,998 tris + a 1024 texture rebuilt in 0.05s with zero credentials. See below |

### Stage 4b was broken, and how it was fixed

The first version ran, reported healthy numbers, and produced a map that was
**visually wrong**: a cow with its face smeared across its flank, a pig dark grey
over most of its body. Its own report said `looks_projected: true`, colour
variation 2.95, alignment IoU 0.62, `alignment_trustworthy: true`.

**Those statistics measured that SOMETHING was projected, not that it landed in
the right place.** That is the lesson worth carrying; the four defects behind it
are worth carrying too, because three of them are shaped like bugs you will write
again.

| # | Defect | How it showed up |
|---|---|---|
| 1 | the subject mask covered **90.4%** of the concept and its bbox was the whole frame | a concept has a **vignette**, so a corner-sampled background colour with a global threshold reads the lighter centre as subject. Every silhouette score was then the mesh compared to **a filled square**, which is why all eight views tied within 0.02 |
| 2 | nothing ever checked the mask | the failure was silent and confident |
| 3 | the projector was framed on the **mesh** (`radius * 2.2`) and not on the concept | about 0.10 frame off in x, hanging 0.055 below the pig, so **31% of the pig's front-facing surface sampled background**. That is the grey |
| 4 | one camera cannot texture an animal | a surface edge-on to the projector gets a colour stretched along the view axis. All eight single-camera trials put a snout across the flank |

**Defect 3 is the one to remember.** The old code already knew framing was the
problem: `_normalise()` crops both silhouettes to their bounding boxes before
comparing, with a docstring explaining exactly why. **The fix had been applied to
the measurement and never to the thing being measured.**

The fixes, in `scripts/texture_bake.py`:

- **border flood fill with a local tolerance** for the mask, so it follows a
  gradient instead of fighting it. Pig: fill 0.275, correct bbox
- **`check_mask()`**, which refuses a mask over 60% or under 3%, or one whose
  bbox spans the frame. Six lines, and it converts a silent wrong answer into a
  loud failure
- **`fit_projector()`**, which moves and zooms the camera in a measured loop
  until the mesh silhouette bbox sits on the concept subject bbox. Measured in a
  loop rather than solved in one step, because the sign conventions for an ortho
  shift are easy to get backwards and a wrong sign is invisible in the output
- **a second projector**, camera A spun 180 degrees about the object's vertical
  axis, sampling the concept **mirrored in u**, blended by which way each surface
  faces. On a bilaterally symmetric animal that is the correct far side for free.
  **The mirror is load-bearing**: without it the second projector paints the face
  onto the rump. Camera B is **derived** from camera A rather than fitted
  separately, because two independent fits both scored 0.992 and still disagreed
  about which end was the head
- **a confidence fade**: where `|normal . view axis|` is near zero neither
  projector knows anything, so the shader falls back to the subject's median
  colour instead of painting a stretched sample
- **view selection scored AFTER fitting.** Unfitted silhouette IoU is dominated
  by framing: the pig spread only 0.066 across all eight candidates. Fitting
  first takes the cow's spread from 0.11 to 0.25

**Measured after the rebuild:**

| | pig | cow |
|---|---|---|
| subject mask fill (was 0.904) | 0.275 | 0.235 |
| projector bbox IoU | 0.988 | 0.810 |
| surface landing on the subject (was 69%) | 81% | 76% |

**What still cannot be done here.** A silhouette cannot tell a mirror pair apart:
the pig's top two candidates scored 0.7523 and 0.7515, and `+X` and `-X` produce
byte-identical bounding boxes. Do not try to solve that statistically. The run
sets `ambiguous_view` and prints the command to render the pair; **look at it.**
That is this stage's version of the 2D gate, applied to the one decision no
number in it can make.

```bash
"$BLENDER" --background \
  --python scripts/pair_sheet.py -- --mesh work/out/low.glb \
  --color work/out/color.png --concept work/concept.png --view=-X+Y --out pair.png
```

The report no longer carries a boolean claiming the texture is good. It carries
`pct_landing_on_subject`, which measures whether the colour landed in the right
place, and `requires_visual_check: true`, which is always true.

**Thresholds are provisional.** They rest on two assets and **no measured
failure**: pig 0.988 and cow 0.810 both look right, so the hard fail sits at 0.70
with a warning band above it. Do not tighten either number without a measured bad
case, and never tighten one to make a run go green.

**Still baked in, and not fixed:** the concept's specular highlights. The maps
carry the concept's shine, which is wrong for a `SurfaceAppearance ColorMap` and
reads as a light streak along the back. Acceptable at Roblox scale, worth fixing
if these ever get used close up.

### Measured, on real assets

| | cow | pig |
|---|---|---|
| Hi3DGen faces | 443,726 | 622,668 |
| GPU seconds | 103.4 | 101.1 |
| GLB size | 10.65 MB | 14.95 MB |
| after decimation | 6,000 tris | 6,000 tris |
| reduction | 73.8:1 | 103.6:1 |
| UV coverage | 0.39 | 0.53 |
| longest axis | 6.01 studs | 4.0 studs |

**~102 GPU-seconds per asset** is the number to budget a batch with. Sixteen
animals is about 27 minutes of a 30-hour weekly Kaggle allowance, not a fortnight.

A third asset (**sheep**) failed with **CUDA out of memory** in the same run: VRAM
is not released between assets in the loop. Unfixed.

## First decide the shape class. This pipeline is for ORGANIC

Route by what the object **is**, before touching a single stage.

| Object | Route |
|---|---|
| animals, creatures, plants, cloth, anything whose silhouette you would call *grown* | **this pipeline** |
| guns, crates, lockers, vehicles, machinery, buildings, furniture, anything with flat faces and hard edges | **Kiln** (code-authored GLB), see `references/kiln-route.md`. Not this pipeline. |

The fork is structural, not a preference:

- **The 60:1 reduction only pays for itself on organic shapes.** Hi3DGen gives
  600k faces of detail and stage 4 throws almost all of it away, which is correct
  on a cow because it comes back as a normal map. On a gun there was no organic
  detail to bake in the first place, so you pay the GPU, the decimation and the
  UV unwrap and receive a rounded-off version of a shape that code could have
  drawn crisp, cheap and already inside budget.
- **Decimation actively fights hard surface.** `--decimate-mode collapse` rounds
  off exactly the edges a gun needs to keep. `planar` mitigates it. Neither fixes
  having generated the shape the wrong way.
- **Colour is broken here and is not broken there.** Stage 4b produces unusable
  maps (see above). Parametric geometry carries colour per part in its material
  names, so it arrives correct.
- **Hard surface is where variants live.** Skins, attachments, compact vs long
  barrel. Parametric geometry regenerates a variant in one turn; this pipeline
  reruns the full ~102-GPU-second chain per variant.

**Where this pipeline wins and nothing else does:** organic shapes, turning an
existing reference image into a mesh, and volume. Sixteen assets headless is
about 27 minutes of GPU. Nobody hand-downloads sixteen GLBs.

## The one idea this skill is built on

**Verification is cheap at 2D and expensive at 3D.** A vision model can reliably
answer "is this a revolver, is it one object, is it facing the right way" from a
PNG. It cannot reliably answer that from a screenshot of a raw mesh. So the gate
goes at stage 2, where a bad result costs seconds and nothing else.

Everything downstream of the gate is deterministic. If the image is right and the
mesh comes back wrong, that is a seed problem, not a judgement problem: rerun.

**Never skip the gate to save time.** Skipping it moves the failure to the
expensive end, which is the difference between a thirty-second regenerate and a
dead hour.

## Read this first: five things that will bite

**0. A GLB imports as a triangle soup, and it poisons everything downstream.**
Measured while building this skill: glTF stores normals per corner, so Blender
splits every vertex on import. The test shape came in at **245,680 vertices and
welded back down to 40,962**. Nothing looks wrong, and then:

- `Decimate/Collapse` cannot collapse across disconnected faces, so it
  under-reduces while reporting success
- `Smart UV Project` gives every triangle its own island, the islands land
  sub-pixel, and the bake rasterises **nothing** - producing a valid, perfectly
  **flat** normal map

Every step exits 0. `mesh_pipeline.py` welds immediately after import (clear
custom split normals, then merge by distance) and the verifier asserts the weld
happened. If you ever write a second importer, do this first. Full account, and
the three wrong diagnoses that came before it, in `references/traps.md`.

**1. Hi3DGen returns geometry ONLY. No colour, no UVs, no texture.** Confirmed by
reading the Space's `app.py`: TRELLIS is called with `formats=["mesh"]` and is fed
the *normal* image, not the colour image. So:

- there is nothing to bake a base colour from, and a base-colour bake produces a
  flat grey PNG that looks like a bug and is not one
- `Smart UV Project` is mandatory, not optional cleanup
- **the colour has to come from somewhere else**: the concept image projected on,
  the `roblox-texture-gen` skill, or Studio's `generate_material`

Advice to "bake base colour too if there is anything to capture" does not apply
here: there is definitively nothing. Plan the colour stage separately.

**2. The ratio is 60:1, and decimation alone cannot do it.** Hi3DGen gives about
600,000 faces. Roblox's hard cap is **20,000 triangles per MeshPart**, enforced at
upload, and the number that actually governs is **under 10,000**, because 20k is a
moderation ceiling and not a performance budget, and most of Roblox is mobile.
Collapsing 600k to 10k destroys exactly the detail that made the model good.
**Bake, do not discard**: decimate to 8-10k, then bake the 600k mesh's detail into
a tangent-space normal map and let lighting carry the geometry.

**3. The upload is `assetType: Model`, never `Mesh`.** The Assets API `Mesh` type
takes Roblox-native content only; `Model` accepts .fbx/.gltf/.glb. Getting it
backwards **presents as a permissions error**, so it burns time looking like an API
key problem. `scripts/upload_asset.py` refuses `Mesh` with that explanation.

**4. 1024 is the texture cap.** `SurfaceAppearance` maps are capped at 1024x1024
and larger source art is downscaled on upload. Bake at 1024. Baking at 2048 and
hoping costs bake time and buys nothing.

## Before the first run

| Variable | Needed by | Notes |
|---|---|---|
| `HF_TOKEN` | stages 1 and 3 | Raises the ZeroGPU quota above the signed-out floor and buys queue priority. Effectively required. |
| `CF_ACCOUNT_ID`, `CF_API_TOKEN` | stage 1 only | Cloudflare Workers AI. Preferred for images because it costs **no** ZeroGPU quota, leaving all of it for the mesh. |
| `ROBLOX_API_KEY` | stage 5 | Open Cloud key with Assets write. |
| `ROBLOX_USER_ID` or `ROBLOX_GROUP_ID` | stage 5 | Who the asset is created under. |

`gradio_client` must be installed (`pip install gradio_client`). The Blender
commands below use `"$BLENDER"`: set the `BLENDER` environment variable to your
Blender 4.x executable (or put `blender` on PATH and use that). `batch.py` finds
Blender itself from `BLENDER`, then PATH, then the standard install folders.
Your value goes in `LOCAL.md`.

## Stage by stage

### 1-2. Concept image, then verify

```bash
python scripts/concept_image.py --prompt "a weathered brass steampunk revolver" --out work/concept.png
python scripts/concept_image.py --preset creature --prompt "a Holstein dairy cow" --out cow.png
```

Default backend is **FLUX.1-schnell on the official HuggingFace Space**, which
needs no credentials and is Apache-2.0, so its output is clean for a commercial
game. Two measured things decide this stage:

- **Pollinations' anonymous tier now serves only `sana`.** `/models` returns
  exactly `["sana"]`, and asking for `flux` silently gets the small model with no
  error. That is why an early batch of sixteen came back malformed. It is the
  fallback of last resort now, not the default.
- **Anonymous FLUX is queue-limited.** First request 12s, the very next one
  refused with "No GPU was available after 60s". The backend retries with
  backoff; `HF_TOKEN` (free account) buys priority, and the old
  Kaggle image route is OFF (see the notice at the top).

The `--preset creature` framing is not cosmetic, and **a prettier picture can
make a worse mesh**. Hi3DGen reads an estimated *normal map*, not colour, so flat
vector-style art carries almost no shading to infer geometry from. The creature
preset asks for a shaded 3D toy render precisely to give the estimator gradients,
and pins the two failures that wasted a whole batch: all legs planted (the duck
and goose each generated standing on one leg) and no ground plane or scenery (the
pig generated on grass under a pink sky).

**Then read the PNG yourself and answer four questions:**

1. Is it the object that was asked for?
2. Is it **one** object, with nothing else in frame?
3. Is the **whole** object visible, uncropped?
4. Is the background plain and separable from the subject?

Any "no" means regenerate with a corrected prompt or a new seed. This costs
seconds. Do not proceed on a "close enough".

### 3. Image to 3D on Hi3DGen

Hosted, not local: Hi3DGen needs a 16GB NVIDIA GPU, and without one (for example a card with
less VRAM, or no CUDA) local generation is impossible rather than merely slow. Kaggle is
OFF (see the notice at the top), so that leaves the Space:

**Kaggle: OFF. Do not use it.** See the notice at the top. `kaggle_run.py` now
stops with that message instead of running.

**A HuggingFace Space (one-offs only).** `python scripts/image_to_3d.py --image
work/concept.png --out work/high.glb`. Free ZeroGPU is **300 GPU-seconds per
day** against a generation of minutes, which is one or two meshes. Fine for a
single test, useless for a set of sixteen.

Expect a GLB of roughly 600k faces and tens of MB. Both paths also save the
normal-bridge image the model produced internally, which is the best diagnostic
when a mesh comes back wrong: if the bridge is wrong, the concept was the
problem and no reseed will fix it.

### 4. Blender: decimate, unwrap, bake

One command, runs headless, no live connection:

```bash
"$BLENDER" --background \
  --python scripts/mesh_pipeline.py -- \
  --input work/high.glb --outdir work/out --target-tris 9000 --texture-size 1024 \
  --decimate-mode collapse --target-studs 4.0
```

It writes `low.glb`, `normal.png` and `report.json` with the real triangle counts.

- **`--decimate-mode` matters.** `collapse` for organic shapes, `planar` for hard
  surface. On a gun or a crate, `collapse` rounds off exactly the edges that should
  stay crisp.
- **The UV unwrap is the weak link**, not the decimation, and the dial is
  `--uv-margin`. It is charged **per island** and a generated mesh has many, so a
  margin that looks small eats the texture. Measured on the test shape at 1024px:
  margin 0.02 used **29%** of the UV square, 0.003 used **49%**, 0.001 used 51%.
  Default is 0.003. Raise it only if islands visibly bleed into each other; lower
  it and you gain almost nothing. `report.json` carries `uv_coverage`, and under
  0.25 means the padding is the problem, not the decimation.
- **The cage matters.** Too small and the bake misses geometry (black patches), too
  large and it picks up the wrong surface (smeared detail). `--cage-extrusion`
  auto-scales from the model size; only override it if the bake is visibly wrong.

### 4b. Colour. Paint it, do not project it

Hi3DGen returns no colour, so colour has to come from somewhere. There are two
routes here and **the painter is the default**.

#### The painter (default)

```bash
# once per mesh: which way does it face in object space
"$BLENDER" --background \
  --python scripts/axes_probe.py -- --mesh work/out/low.glb --out axes.png

# read landmarks and the concept's real palette
"$BLENDER" --background \
  --python scripts/paint_texture.py -- --mesh work/out/low.glb \
  --concept work/concept.png --describe

# paint
"$BLENDER" --background \
  --python scripts/paint_texture.py -- --mesh work/out/low.glb \
  --spec work/pig.paint.json --outdir work/out
```

Every texel of the mesh's own UV layout is rasterised back to the 3D point it
belongs to, normalised into the bounding box, and coloured by a short stack of
stamps. **There is no camera anywhere in it**, so there is nothing to align,
nothing to smear, and no mirror-pair view to choose. Working example in
`references/example-pig.paint.json`.

- **`--describe` first, always.** It prints the bounding box, a ten-slice Y
  profile with the z and x extent of each slice, the nose-most vertex, the
  footprint of the lowest 5% of Z, and a six-colour k-means palette of the
  concept. That is enough to place a snout, eyes, ears and hooves without
  guessing, and it takes seconds.
- **`axes_probe.py` before that**, once per mesh. Three markers at known
  normalised positions, four views. It answers "which end is the head" from a
  picture rather than from a guess. On the pig: head at **y=0**, tail at y=1,
  z up, x across.
- **`mirror: "x"`** gives two eyes, two ears and two of anything from one entry.
- **`facing`** restricts a stamp to surfaces pointing a given way, which is how
  eyes stay on the sides of the head instead of wrapping around it.
- **The palette must come from `--describe`, not from looking at the concept.**
  A chroma test is not enough to drop the background: the pig concept's grey
  backdrop carries a pink cast off the subject, so a saturation threshold kept
  85% of it and the palette came back as three greys. The flood-fill mask fixes
  it (subject 29.4% of frame).
- **Colours are pure albedo.** They carry no baked light, so they read flatter
  and darker in a dim preview than the projected maps did, which had the
  concept's highlights baked in. Verified: `#F2A8C4` in, `#F1A6C2` back out of
  the atlas. Do not brighten the palette to compensate for preview lighting;
  brighten the preview.
- `uv_coverage` in the report should match `report.json` from stage 4. On the
  pig both read 0.525, which is the cheap proof that the rasteriser and Blender
  agree about the layout.

**It took three passes on the pig**, each about two minutes: colours too dark
under a dim preview, then the snout too small and the pupils sitting outboard of
the whites, then the brow landing on the ear. That loop is the method, not a
failure of it: paint, render six views, look, adjust three numbers.

#### Projection (`texture_bake.py`, kept, not the default)

Camera-projects the concept onto the mesh. Rebuilt once and it works far better
than it did, but **it still smears** and the failure is structural, not a bug:

- a photograph has to be wrapped around geometry it was never taken of, so
  surfaces edge-on to the projector get colour stretched along the view axis
- only 81% of the pig and 76% of the cow land on the subject at all
- a silhouette cannot tell a view from its mirror, so the last call is always
  yours

Use it when the asset needs the concept's actual markings and a flat palette
would lose them - a specific cow's patches, a decal, a logo. For anything
stylised, paint.

### 5b. The permanent route, verified end to end

Run once when an asset is worth keeping. **Everything here is free**: the Open
Cloud key costs nothing, and Model and Image uploads cost no Robux.

```bash
python scripts/upload_asset.py --file work/out/low.glb   --name Pig_Mesh --asset-type Model
python scripts/upload_asset.py --file work/out/color.png --name Pig_Tex  --asset-type Image
```

Both returned `moderationState: Approved` immediately on a first run.

**THE TRAP THAT COSTS THE MOST TIME HERE: upload the texture as `Image`, NOT
`Decal`.** Both succeed. Both come back Approved. Only one works. A Decal asset
**wraps** an image and has a **different id** from the image inside it, so
assigning a Decal id to `MeshPart.TextureID` **silently does nothing** and the
model renders grey. There is no error anywhere. Measured: the Decal id
left the pig grey; the Image id, from the same PNG,
textured it correctly.

**A .glb uploads as a `Model`, which means there is no bare mesh id to assign.**
The Model wraps a MeshPart. To get a permanent `MeshId` you insert the Model
once and take the MeshPart out of it:

```lua
local m = game:GetObjects("rbxassetid://MODEL_ID")[1]
local p = m:IsA("MeshPart") and m or m:FindFirstChildWhichIsA("MeshPart", true)
p.Parent = workspace
p.TextureID = "rbxassetid://IMAGE_ID"
if m ~= p then m:Destroy() end
```

After this the part carries a real `MeshId` and a real `TextureID`, and survives
saving and publishing.

**IF THE MCP BRIDGE IS WEDGED, USE STUDIO'S COMMAND BAR.** It needs no plugin
and no bridge, and it takes the same Luau. Two things about it:

- **Ctrl+Enter runs it. Plain Enter inserts a newline.**
- Anything touching `CurrentCamera` raises a **"Dangerous Command Detected"**
  dialog that must be cleared before the command runs. Avoid camera calls in an
  automated path, or expect to clear the prompt.

### 5 and 6. Into Studio, with no upload

**This is the finding that unblocked both stages.** The Open Cloud upload needs
`ROBLOX_API_KEY` and the Studio MCP's `upload_decal` needs that or a
`ROBLOSECURITY` cookie. With **neither set**, there is still a complete path:
`AssetService` builds an `EditableMesh` and an `EditableImage` from raw data in
process and hands back a real `MeshPart`.

```bash
# 1. pack the mesh and texture as binary blobs
"$BLENDER" --background \
  --python scripts/export_for_studio.py -- \
  --mesh work/out/low.glb --color work/out/color.png \
  --outdir work/serve --name pig

# 2. serve them to localhost only
python scripts/serve_assets.py --dir work/serve
```

Then run `references/studio_import.lua` through the MCP's `execute_luau`, in
**edit mode**. Measured on the pig: **0.05s** for 5,378 verts, 5,378 UVs, 5,998
triangles and a 1024x1024 texture.

**Three things that were unknown and are now measured:**

- **`HttpService:GetAsync` works from plugin context with
  `HttpService.HttpEnabled = false`.** That setting governs game scripts, not
  plugins. This is what makes the whole route possible.
- **`GetAsync` is byte-exact on a binary body.** A 251,532-byte blob arrived
  intact, so `buffer.fromstring(body)` reads it directly: no base64, no JSON,
  and no giant literal pasted into a script.
- **`CreateMeshPartAsync` is permitted from plugin context in edit mode.** That
  had been an open question here for weeks. It is not.

**THE LIMIT, and it is real.** `MeshContent` and `TextureContent` both come back
as `Enum.ContentSourceType.Object` with a **nil `Uri`**. They are session-local
objects, not asset URIs, so **they will not survive saving or publishing the
place.** This route is for building, iterating and looking at the thing in
engine. Making an asset permanent still needs an upload, or Studio's own
right-click **Save to Roblox** on the resulting MeshPart.

**Two traps, both of which produce a confidently wrong model:**

- **Do not flip the winding when converting axes.** Blender Z-up to Roblox Y-up
  is `(x, y, z) -> (x, z, -y)`, whose determinant is **+1**, so it is a rotation
  and preserves winding. Flipping it "because an axis was negated" renders every
  face backwards: the model looks **hollow and see-through with dark patches**,
  which reads as a texture alpha bug and is not one.
- **Do not flip the texture rows.** Blender's row 0 is the bottom of the image
  and Roblox's buffer row 0 is the top, **but Roblox's UV v also runs from the
  top while Blender's runs from the bottom**. The two conventions cancel, so the
  array is written as-is. Flipping it sends UV islands into the atlas gutter and
  the model comes back **covered in black blotches**. That one cost two wrong
  diagnoses first: texture resolution, then the UV dedupe. Both were fine.

**Diagnosing this class of bug:** the same mesh and the same texture render
correctly in Blender, so when Studio disagrees, the export is wrong, not the
asset. `paint_texture.py`'s `uv_coverage` matching stage 4's `report.json` is the
cheap proof that the UVs themselves are sound.

## Run a whole set

One manifest, eight stages, all resumable: an asset whose output exists is
skipped unless `--force`.

```bash
python scripts/batch.py concepts --outdir work/farm   # 1-2  text -> concept png
python scripts/batch.py sheet    --outdir work/farm   #      LOOK at the gate sheet
# 3  Kaggle is OFF: image_to_3d.py per asset (the Space), or Kiln for hard surface
python scripts/batch.py meshes   --outdir work/farm   # 4    -> low.glb + normal
python scripts/batch.py orient   --outdir work/farm   #      LOOK once, whole set
python scripts/batch.py paint    --outdir work/farm   # 4b   spec + colour map
python scripts/batch.py publish  --outdir work/farm   # 5    Open Cloud upload
python scripts/batch.py studio   --outdir work/farm   # 6    emits _studio_wire.lua
```

Then run `_studio_wire.lua` through the Studio MCP's `execute_luau` in edit mode.

**Proven end to end on 2026-08-26** with a cow and a pig, and again on
2026-08-31 with a coin and a trophy: painted, uploaded, inserted, textured,
standing in a place, permanent.

### THERE ARE TWO IDS PER ASSET AND THEY ARE NOT INTERCHANGEABLE

Open Cloud cannot upload a raw **Mesh**, so stage 5 uploads a **Model**, and that
model *wraps* a MeshPart whose `MeshId` points at an inner Mesh asset Roblox
mints on ingest. `_assets.json` records the **model** id. Measured 2026-08-31:

```
AssetService:CreateMeshPartAsync(model_id) -> "Failed to load mesh asset"
AssetService:CreateMeshPartAsync(mesh_id)  -> OK, exact size
```

Two consequences, and the first one costs an hour if you meet it cold:

**A MeshPart cannot be expressed in a Rojo `.model.json`.** `MeshId` is not
settable by property assignment. Rojo will build the part, apply `TextureID`,
`Size` and `CFrame`, and leave the geometry blank - and the only symptom is the
plugin saying *"Synced, but 1 change failed to apply"* next to a part that looks
like an untextured cube. Do not try to ship meshes through Rojo.

**So there are two real routes, and they suit different jobs:**

| Route | Needs | Use it for |
|---|---|---|
| `game:GetObjects(model_id)` | Studio (plugin/`execute_luau`) | **shipping.** Bakes the mesh into the place, so the running game needs no network and no moderation round trip. This is what `_studio_wire.lua` does. |
| `AssetService:CreateMeshPartAsync(mesh_id)` | the INNER mesh id | runtime creation in a live server. Yields. |

The inner `mesh_id` is only discoverable by inserting the model once and reading
`.MeshId` off the result, so **record it** alongside the model id rather than
rediscovering it. In a game project that belongs in a `MeshBank.luau` next to the
`SoundBank`, with a `work/meshes/install.lua` doing the insert - the same shape
as the sfx stage, for the same reason: the ids live on disk, the instances live
in the place.

**And re-check orientation when a mesh replaces a primitive.** A Roblox
`Cylinder`'s flat faces are on its LOCAL X and need a 90 degree roll to read as a
coin; a generated coin mesh is already upright on Z, so the same roll lays it
flat on the floor. Carry the corrective CFrame with the part, not in the caller.

**Uploading was never the fragile part.** The pig, the cow, the coin and the
trophy all uploaded first time. Everything above is about getting an uploaded
asset *into the tree*.

### The two stages that need eyes, and why that is not a human clicking

`sheet` and `orient` both produce ONE image for the WHOLE set. The agent reads
them. Nobody has to click anything, and neither is skippable:

- **`sheet`** is the 2D concept gate. It has already caught a bee that generated
  as three bees and a chicken that generated as a grid of seven.
- **`orient`** answers which end of each body axis is the head. **Geometry
  cannot decide this.** The cross-section heuristic is right on a pig (11.3x)
  and **wrong on a cow** (2.3x), because a cow's rump out-bulks its head. Width
  contradicts too, in the opposite direction: the pig's head region is wider
  than its rump, the cow's is narrower. Two animals, two contradictions.
  `make_paint_spec.py` therefore **refuses** to guess below 5x and `batch.py
  paint` **skips** any asset still marked `UNKNOWN` in `_orientation.json`.

Read the orient sheet like this: a **green sphere marks the MAX end** of the
body axis. Head opposite it means `min`; head on the same side means `max`.

### Speed: what is worth optimising, measured

Timed on a desktop CPU with the pig, 2026-08-26. Optimise what is
actually slow, not what feels slow.

| Step | Cost | Verdict |
|---|---|---|
| `mesh_pipeline` (600k -> 6k + normal bake) | **14.7 s** | the local floor. Cost is welding and decimating 600k faces |
| the same with a **512** bake instead of 1024 | 13.4 s | **not worth it.** Saves 1.3 s and costs texture quality |
| `make_paint_spec` + `paint_texture` | **3.7 s** | painting is nearly free |
| `render_check`, 6 views, **Cycles** | **16.8 s** | was costing 4x the actual work |
| `render_check`, 6 views, **EEVEE** | **6.5 s** | **now the default.** Reads identically for judging placement |
| `render_check`, 6 views, **Workbench** | 3.9 s | fastest, flatter. `--engine WORKBENCH` when you only need placement |

**Two changes came out of this, both real:**

- **EEVEE is the default render engine.** The sheet exists to answer "did the
  colour land in the right place", and EEVEE answers it identically 2.6x faster.
  Cycles is still there with `--engine CYCLES` for a presentable render.
- **`batch.py --jobs N` runs per-asset work in parallel** for `meshes` and
  `paint`. The jobs are genuinely independent. Default is `cores // 3`, because
  Blender is itself multi-threaded and more than that thrashes. Measured on two
  assets: 15.4 s serial, 9.4 s at `--jobs 4`; the gain scales with set size.

**What NOT to touch:**

- **Hi3DGen sampler steps.** That is the quality knob, not a speed knob.
- **Bake resolution.** Measured above: 1.3 s.
- On a real sixteen-asset run the **Kaggle round trip dominates everything
  local** - ~102 GPU-seconds per asset plus kernel boot and dependency install.
  Local Blender work is minutes; the GPU stage is tens of minutes. Push all
  sixteen in ONE kernel run and do the local stages while it is queued.

### The spec generator

`make_paint_spec.py` writes a first-pass paint spec from measured landmarks plus
the concept's palette, so a set of sixteen is not sixteen hand-authored specs.
It reproduced the hand-tuned pig closely enough to be indistinguishable at
gameplay distance.

- **Patterned animals get a patch scatter.** If the palette holds a second
  common colour far from the base in luminance, a deterministic set of patch
  blobs is added. Without it the cow came out **entirely white** - a clean model
  of the wrong animal.
- The scatter is fixed, not random, so a set regenerates identically.
- The generated spec is plain JSON. Move a stamp, change a colour, delete the
  patches - then rerun `paint` with `--force`.

**Always render after painting.** `scripts/render_check.py` gives six views on a
plain ground. The spec generator is a first pass, not an oracle.

## Verify before believing

```bash
"$BLENDER" --background --python scripts/verify.py
"$BLENDER" --background --python scripts/verify_texture.py
```

`verify.py` builds an 82k-triangle high-poly, runs the whole geometry stage on it,
and asserts on the outputs: the split import was detected and welded, triangle
count under budget, UVs exist, lie in range and cover enough of the texture, the
normal map is neither empty nor flat, the exported GLB re-imports at the reported
count. **19 checks.**

`verify_texture.py` uses **Suzanne**, because the test has to be able to fail: a
sphere looks the same from every side, so a view picker would score 100% while
being wrong. It renders her from a known direction as a fake concept and asks the
stage to recover that direction from silhouettes alone, then checks the colour
bake landed. **9 checks.**

**Both suites pass as of 2026-08-24.** They fail loudly rather than exiting 0 on a
broken artifact, which they have already done twice: the flat-normal-map bug in
trap 0 was found by `verify.py` on its first run, and the left/right silhouette
ambiguity by `verify_texture.py` on its first run.

**And then look at the PNG.** The verifier checks that a normal map has variation;
it cannot tell you the seams are ugly. Code exiting 0 is not the artifact being
correct.

## References

- `references/traps.md` - every failure mode found so far, symptom first
- `references/licences.md` - the licence audit, what was read and when
- `scripts/export_for_studio.py` + `scripts/serve_assets.py` + `references/studio_import.lua` - the no-upload route into Studio
- `scripts/make_paint_spec.py` - measured landmarks + palette -> a first-pass spec
- `scripts/orient_sheet.py` - the head-end gate for a whole set in one image
- `scripts/render_check.py` - six views of a textured mesh, for judging by eye
- `scripts/paint_texture.py` - the painter, and `axes_probe.py` for object-space orientation
- `references/example-pig.paint.json` - a hand-tuned spec (solid colour)
- `references/example-manifest.json` - a batch manifest to copy (`--manifest`); names, studs, prompts, optional per-asset `tris`
- `references/example-cow.paint.json` - a GENERATED spec (patterned, patch scatter)
- `scripts/pair_sheet.py` - concept next to the mesh from both sides, the 4b eye check
- `references/kiln-route.md` - HOW: the hard-surface route with Kiln, run end to end to a Roblox-ready GLB
- `scripts/kiln_to_roblox.mjs` - Kiln GLB -> Roblox: -Z front, studs, one mesh per hex-named colour, 20k tri gate
- `references/example-rifle.kiln.js` - a worked hard-surface program
- `references/hard-surface-route.md` - WHY hard surface forks off this pipeline (its Claude Design route is superseded by Kiln)
- `references/studio-wire.lua` - insert, SurfaceAppearance, CollisionFidelity

## Fallback ladder

| Tier | Route | When |
|---|---|---|
| T3 | Kiln program -> `kiln_to_roblox.mjs` -> Studio Import 3D | **Hard-surface objects.** First choice for them, not a fallback |
| T2 | This pipeline | Default for organic, and for any batch |
| T1 | Studio MCP `generate_mesh` (Cube 3D) | Space down, quota gone, or the clock beat you |
| T0 | Primitive parts assembled in code | Always works, never impressive |

Decide which tier you will drop to before you start a long batch. Deciding mid-run wastes the run.

## Quadrupeds: rig, animate, and export as a SKINNED mesh

Promoted from a real build 2026-09-09. Four-legged creatures are not covered by
the R15 rig, so this chain exists to fit one:

| Script | Does |
|---|---|
| `probe_rig.py` | Report what is actually inside a rigged blend before building on it |
| `quadruped_rig.py` | Fit a 19-bone armature by MEASURING the mesh, then skin it explicitly - Blender's `ARMATURE_AUTO` binds ZERO vertex groups on these meshes, silently, with no error |
| `quadruped_anim.py` | Gaits from footfall phases: walk LATERAL, run DIAGONAL, lunge BOUND |
| `export_skinned.py` | Export a Roblox-ready skinned GLB, and emit each bone's swing axis expressed in its OWN rest basis |

**Export as a skinned mesh, not as one rigid box per bone.** A previous build did
the latter and argued for it - a skinned MeshPart must be uploaded before Roblox
accepts bones, and the run could not verify that round trip. The upload works,
and the performance law it was really defending (no Humanoid, no Animator, one
bulk write per frame) is BETTER served by the mesh: `Bone.Transform` is a plain
property set, and a skinned creature puts ONE part into a `BulkMoveTo` where
nineteen boxes put nineteen.

`export_skinned.py` refuses to ship a mesh Roblox will render wrong: more than 4
influences on any vertex (Roblox silently drops the rest, which reads as a limb
tearing on one animation frame), or any vertex bound to no bone at all. It emits
the swing axis per bone because `Bone.Transform` is expressed in the bone's own
rest frame - a hardcoded X rotation is right for some bones and quietly wrong for
others, which reads as "the walk looks a bit odd" rather than as a bug.

## Mesh verification scripts

| Script | Answers |
|---|---|
| `check_colours.py` | Does the colour map's ACTUAL pixels match the spec hexes? This is the gate for the linear/sRGB trap - a paint pass once shipped every map at half brightness, asking `#969BA0` and writing `#4E545A`, with no metric noticing. Sample the file, never trust the lighting |
| `check_prop.py` | What fraction of a built prop's VISIBLE surface is the thing you meant it to be |
| `landmarks.py` | Dump a mesh's landmarks with the head end STATED, not inferred |
| `zprofile.py` | Per-height slice - how wide is the mesh at each point along its length. Print the whole profile BEFORE writing a rule about its shape; three verifier rewrites came from picking an extreme instead of a landmark |
| `finish_creature.py` | Centre a creature on its own mass, export, and MEASURE the result |


---
## Reference Module: `roblox-texture-gen`

# Roblox Texture Gen

> **First time on this machine?** Read `LOCAL.md` in this folder. If it does not exist, run the
> `roblox-skills-setup` skill (or copy `LOCAL.template.md` to `LOCAL.md` and fill it in).
> `LOCAL.md` holds your paths and tool locations; it is yours and is never shared.

This skill is a scriptable texture pipeline: generate a tileable image with a free
API, upload it as an image asset, and write it onto the target part from code. It
works on any part or mesh and batches across a whole model.

The official Studio MCP also has `generate_texture`, which re-textures one MeshPart
or Model in place from a text prompt using Roblox's own AI. Use that when the user
wants a mesh-conforming texture on a single mesh; use this pipeline for tileable
materials, decals, many parts at once, or a texture you want as a reusable file.

## Why this sequence

1. **Image generation happens outside Roblox entirely.** [Pollinations.ai](https://gen.pollinations.ai)
   is a free, keyless image API — a plain HTTP GET returns a PNG. No Studio plugin, no
   paid tier, no signup required (registering is optional and only raises the rate
   limit / drops the watermark).
2. **Roblox only accepts assets it has ingested**, so the generated image has to be
   uploaded as an image asset before anything in Studio can reference it. That's what
   the MCP's `upload_image` is for.
3. **Applying it is just a property write**, done with `execute_luau` (one part or a
   loop over every part of a model).

## Step-by-step

### 0. Check the Studio connection

The tools come from the official Roblox Studio MCP (`list_roblox_studios`,
`get_studio_state`, `search_game_tree`, `inspect_instance`, `execute_luau`,
`upload_image`, `screen_capture`). If they are deferred, load them in one ToolSearch
call. Call `list_roblox_studios` to get the `studio_id` every other call needs, then
`get_studio_state`. If either fails, **stop and tell the user plainly**: the Studio MCP
isn't connected or Studio isn't open. Don't fabricate a result; this pipeline is dead
without a live Studio session.

### 1. Nail down what to generate

Ask (or infer from context) two things if they're not already clear:
- **Style** — e.g. "digital camo", "gold plated brushed metal", "carbon fiber weave",
  "battle-worn rust". Vague requests like "make it cool" are worth a quick clarifying
  question since the result is hard to undo once applied.
- **Target** — the exact part/mesh/model name in the place (e.g. `Handle`, `GunBody`,
  a whole `Model` with multiple parts). Use `search_game_tree` or `inspect_instance` to confirm the name
  exists before generating anything — don't guess a part name and find out it's wrong
  after the image is already made.

Build the generation prompt yourself: append `, seamless tileable texture, flat lighting,
no watermark, high detail` to whatever style the user described — this consistently
produces something closer to a usable game texture than the bare style words alone,
since generic prompts tend to come back as an illustration rather than a tileable
material.

### 2. Generate the image

Run the bundled script rather than hand-rolling the HTTP call — it handles URL encoding,
retries on Pollinations' rate limit (1 req/15s anonymously), and validates the response
isn't an error page masquerading as an image:

```bash
python "<skill_dir>/scripts/generate_texture.py" "camo military texture, seamless tileable texture, flat lighting, no watermark, high detail" ./textures/gun_camo.png --width 1024 --height 1024
```

Save into a scratch/textures folder, not directly into the user's project tree, unless
they've told you where assets belong. Pick a filename that says what it is
(`gun_gold_plated.png`, not `output.png`) — you'll likely generate a few variants before
landing on one the user likes.

**Show the generated image to the user before uploading it to Roblox.** Generation is
fast and free; asset upload and moderation are not instant, and re-uploading a rejected
or disliked texture wastes a Studio round trip. Get a thumbs-up first unless the user
explicitly says to skip preview and just apply it.

### 3. Upload as an image asset

`upload_image` takes image URLs, not file paths, so serve the textures folder on
localhost for the upload, then stop the server:

```bash
python -m http.server 8765 --bind 127.0.0.1 --directory ./textures
```

```
upload_image(imagePaths=["http://localhost:8765/gun_camo.png"], studio_id=...)
```

It returns a map of URL to `rbxassetid://<id>`. (No Studio? The `roblox-3d-model`
skill's `upload_asset.py` uploads an Image through Open Cloud with your own
`ROBLOX_API_KEY`.) **Uploads go through asset moderation** and can take a while
before they render; a freshly uploaded image sometimes shows grey even though the
property is set correctly. If `screen_capture` shows a grey or missing texture right
after upload, that's the likely cause; tell the user rather than assuming the
pipeline failed.

### 4. Apply it to the target

For a single part with a `Texture`/`Decal` child, or a `MeshPart` with a texture
property:

```lua
workspace:FindFirstChild("<target>", true).TextureID = "rbxassetid://<id>"
```

For a `Model` with multiple textured parts (e.g. a gun made of several `MeshPart`s that
should all share the skin), loop over descendants in one `execute_luau` call:

```lua
local model = game.Workspace:FindFirstChild("GunModel", true)
for _, part in ipairs(model:GetDescendants()) do
    if part:IsA("MeshPart") then
        part.TextureID = "rbxassetid://<id>"
    end
end
```

Use `inspect_instance` first if you're not sure whether the target exposes
`TextureID`, `Texture`, or a `SurfaceAppearance` child (SurfaceAppearance/MeshParts with
PBR materials are wired differently than a plain decal) — setting the wrong property
silently does nothing, so it's worth the extra read.

### 5. Verify

Call `screen_capture` and look at the result before telling the user it's done. A
property write succeeding doesn't mean the texture rendered correctly — mismatched UV
mapping, moderation delay, or the wrong property target can all leave the mesh looking
unchanged or wrong even though every tool call returned success.

## Iterating on style

If the user wants variations ("try it more worn", "less shiny"), regenerate with a
tweaked prompt rather than trying to edit the existing image — Pollinations has no
edit/inpaint endpoint in this flow, only text-to-image. Keep the `--seed` fixed across
variants of the *same* concept if you want family resemblance between attempts, and drop
it (or change it) for a genuinely different direction.

## What this skill does not do

- It doesn't replace Roblox's own mesh-aware texturing (the MCP's `generate_texture`,
  or the Texture Generator in Studio), which produces better UV-fitted results on
  complex meshes because it reasons about the geometry. This pipeline's advantage is
  that it's scriptable, tileable and batchable, not that it's higher quality.
- It doesn't manage Roblox asset moderation — uploads can be rejected (e.g. for content
  policy) and that's outside this skill's control. If `upload_image` reports a rejection,
  relay it to the user rather than retrying blindly.


---
## Reference Module: `scenario-roblox-assets`

# Roblox Asset Pipeline and UGC

Target: Roblox Studio (October 2026 build) on macOS, driven through the scenario-roblox-expert
toolkit.

Expert level here means every mesh arrives in Studio already at its size in studs, facing -Z, under
its triangle budget, closed when it must be, with maps sized and split for Roblox, and with numbers
that prove it. Fix in Blender, preview and audit in Studio without uploading, validate locally to
green, and stop exactly where Roblox needs an uploaded asset.

unattended, proceed from tool schemas and flag the gap.

**REQUIRED BACKGROUND:** scenario-roblox-expert (channels, review loop, toolkit, current-Roblox
traps).

## Stance (the expert delta)

1. **Treat an AI GLB as raw input with known defects.** Image-to-3D output arrives about 0.95 units
   across, front facing +Z, every material `doubleSided`, `metallicFactor` 1.0 with painted partial
   metalness, 2048 px JPEG maps and pinholes [added, measured on two generator outputs]. Raw meshes
   need remesh, pivot and scale work (CallMeDogey).
2. **Decide size in studs in Blender, not in Studio.** One Blender unit is one stud; glTF then needs
   no Importer scale (Creator Docs, Importer; KatsBits [00:02:56]). Props pivot at the bottom center
   (Common Sense Machines [00:02:39]); accessories at the mesh center (validation #173).
3. **Turn the front to -Z before export.** glTF fronts face +Z; Roblox's LookVector is -Z. A 180
   degree yaw in Blender fixes it for good [added].
4. **An accessory is its bounding box, and a hat is its crown.** Bounds are per AccessoryType,
   measured around the attachment, and rotation grows the box (KatsBits [00:10:34]). The box follows
   `AvatarPartScaleType`: none or Classic gives the `GetValidationRules()` box (Hat 3 x 4 x 3),
   ProportionsNormal the docs row (1.87 x 2.5 x 1.87) [added, live]. Scale a hat so its crown clears
   the head, then check the box: filled to the Normal box by its brim, the test hat's crown was
   narrower than the default head [added].
5. **Measure watertightness; do not trust a fill operator.** `bmesh.ops.holes_fill` capped 2 of 9
   pinholes on the test hat, and decimation then created edges with three faces [added]. Cap each
   loop, repair after decimation, count boundary edges again. Never use Make Double Sided to hide
   holes (Creator Docs, Importer).
6. **Preview without uploading.** EditableMesh plus EditableImage rebuild the prepared mesh and its
   PBR maps in the place for audits, wear tests and captures [added]. That content is session-only
   and empty in a playtest copy [added]; ship through the Importer with Upload to Roblox off while
   iterating (Creator Docs; Templates [00:02:31]).
7. **Validate locally to green, then stop.** `ValidateUGCAccessoryAsync` runs Roblox's validator
   inside a playtest. Fix every string about geometry, schema, materials or bounds; ownership and
   moderation strings need an uploaded asset and end the agent's part (Creator Docs, validation
   system).
8. **Textures follow density, not the source.** 256 px per 2 x 2 x 2 studs, power of two; OpenGL
   normals; metalness 0 or 1 unless satin by design; opaque ColorMap on accessories (Creator Docs,
   texture specifications and SurfaceAppearance).

## Establish first

- Destination: in-experience prop, or Marketplace avatar item. Only the second must pass validation
  and be watertight.
- Size in studs per asset (an R15 character is about 5 to 6 studs tall), and for accessories the
  AccessoryType and the `AvatarPartScaleType` it will declare (Classic, ProportionsNormal,
  ProportionsSlender).
- Budget class: hero prop, clutter, or accessory (4,000 triangles).
- Source: GLB from local Blender (preferred), FBX (needs FBX Unit Scale), or OBJ (mesh only).
- Rigged or skinned input goes to scenario-roblox-animation after import.
- Defaults when unanswered: prop, bottom pivot, longest side from the concept's scale, texture side
  from `texture_side`, hat crown opening 1.35 studs, no scale type (Classic box).

## Procedure

Full code and recorded results: [procedures.md](references/procedures.md). Setup:
`import rbx_assets as ra` (it finds the lead toolkit). Every snippet ran in Studio 0.743 or Blender
5.2 on 2026-10-19, except those marked not yet run; Edit and playtest captures confirmed the fit (a
covered window returns dark frames: judge on numbers then).

1. **Triage.** Goal: know the defects. How: `ra.glb_info(path)` offline. GATE: triangles, size, map
   sizes, `doubleSided`, skins and extensions written down per asset.
2. **Fix in Blender.** Goal: size, facing, pivot, budget, closed mesh, Roblox maps. How:
   `ra.blender_prep({**ra.PROP_PREP or ra.ACCESSORY_PREP, "input", "out_dir", "yaw": 180, "scale": ...})`,
   with `{"opening": 1.35, "band": [0.08, 0.2], "cap": [3, 4, 3]}` for hats; it waits for the
   machine guard, runs `blender -b`, writes a report and four Workbench views. GATE:
   `ra.gates(report["after"], kind, type)` all pass, and the front view shows the front.
3. **Read live rules.** Goal: today's limits. How:
   `ra.run(studio, "return AssetAudit.rules()", kit=["AssetAudit"])`. GATE: `AccessoryMaxTriangles`,
   `MaxTextureSize` and the type's attachment `Size` and `Offset` recorded; the offline gates use
   them.
4. **Preview and audit in Studio.** Goal: the asset in the place, measured. How: `ra.stage` the
   packed mesh and maps, then `MeshBuild.build` and `AssetAudit.prop`. GATE: `Size` equals the
   Blender size within 0.01 stud, the triangle count matches, no audit error, the front capture
   shows the front.
5. **Build the accessory.** Goal: Accessory, Handle, one attachment named for the type. How:
   `MeshBuild.accessory`, then `AssetAudit.accessory(acc, rules)`. GATE: zero errors;
   `AvatarPartScaleType` is the only warning (the Accessory Fitting Tool adds it).
6. **Wear test.** Goal: it sits right. How: `UGCCheck.rig` and `UGCCheck.wear` in Edit, then
   captures front and side. GATE: a joint exists, attachment error under 0.01 stud, `opening.clears`
   (crown at least head-wide at the head top), and the brim rests on the head in the captures.
7. **Validate locally.** Goal: only upload-bound strings left. How: in a `Playtest`,
   `ra.stage(..., dm="Server")` and `UGCCheck.validate(acc, Enum.AccessoryType.Hat)`; run
   single-fault copies as negative controls, at most 10 calls per 60 seconds. GATE: the item returns
   valid with no string; every fault copy fails.
8. **Hand off the import.** Goal: the shipping path. How: the human or a computer-use agent imports
   `<name>_roblox.glb` with the settings in [gui-paths.md](references/gui-paths.md); the Accessory
   Fitting Tool generates the final accessory. GATE: the imported MeshPart's Size equals the
   preview's; P7 audits it again.

## Numbers

| Value                             | Relative to                                                                           | Source                                             |
| --------------------------------- | ------------------------------------------------------------------------------------- | -------------------------------------------------- |
| 20,000 triangles                  | One mesh in a place                                                                   | Creator Docs                                       |
| 4,000 triangles                   | Rigid or layered accessory                                                            | Creator Docs; live `AccessoryMaxTriangles`         |
| 60,000 vertices, 20,000 triangles | One EditableMesh; a quad counts as 2                                                  | EditableMesh reference                             |
| 256 px per 2 x 2 x 2 studs        | Texture side, next power of two                                                       | Texture specifications                             |
| 4096 px                           | Place textures (since 2026-01-30)                                                     | DevForum                                           |
| 1024 px                           | Avatar ColorMap, live `MaxTextureSize`; other avatar maps 256                         | Validation system; live                            |
| 1024 px                           | EditableImage side                                                                    | AssetService reference                             |
| Hat 3 x 4 x 3 studs               | No `AvatarPartScaleType` or Classic; ProportionsNormal 1.87 x 2.5 x 1.87              | Live rules and validator; accessory specifications |
| 10 pieces                         | Disconnected components per accessory MeshPart                                        | Validation #187                                    |
| 0.05 to 4.0 studs                 | Per-axis MeshPart size for avatar parts                                               | Validation #176, #177                              |
| 0.02                              | Lowest `MeshPart.Transparency` for soft alpha with AlphaMode Transparency             | SurfaceAppearance                                  |
| 0 to 40                           | `EmissiveStrength` on Marketplace items                                               | SurfaceAppearance                                  |
| 1.35 studs                        | Hat crown opening, for a 1.16-stud default R15 head                                   | [added, wear test]                                 |
| 0.3 stud                          | Hat attachment above the mesh bottom: brim a quarter of the head height below its top | [added, wear test and fit render]                  |
| 10 calls per 60 s                 | `ValidateUGCAccessoryAsync` rate limit                                                | Live error string                                  |

## Quality gates

Measurable:

- Blender report: every `ra.gates` entry passes; the raw input fails what it should (negative
  control).
- Studio: `AssetAudit` returns no error; `Size` and triangle count equal the report.
- Wear: joint present, attachment error under 0.01 stud.
- Validator: no string left that is fixable without an upload.

Visual (one contact sheet, 1,600 px at most, opened and read):

- Front of each asset faces the camera from -Z; props stand on the ground; nothing black or inside
  out.
- The hat sits on the head from the front and the side, neither floating nor sunk past the brim.
- Textures read like the concept: details in place, no smeared atlas.

Score the result with [critique.md](references/critique.md) before calling it done.

## Common mistakes

| Mistake                                                        | Symptom                                           | Fix                                                                                                                            |
| -------------------------------------------------------------- | ------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| Importing the unit-sized GLB as is                             | Prop the size of a brick                          | Scale in Blender to studs; Scale Unit Studs                                                                                    |
| No yaw on glTF input                                           | Lock or face on the back side                     | `yaw: 180` before export                                                                                                       |
| Make Double Sided to hide holes                                | Validation boundary-edge error; double triangles  | Close holes in Blender                                                                                                         |
| Trusting `holes_fill`                                          | "Not watertight" after the fix                    | Cap loops, repair after decimation, recount                                                                                    |
| Decimating in Studio's head                                    | Over 4,000 triangles at upload                    | Decimate in Blender to 3,800                                                                                                   |
| Packed metallic-roughness used as one map                      | Metal everywhere or nowhere                       | Split G and B to grayscale maps                                                                                                |
| Partial metalness kept                                         | Tinted, plastic-looking metal                     | Snap to 0 or 1 after reading the mask                                                                                          |
| ColorMap with alpha on an accessory                            | Validation #145, see-through spots                | `opaque_color`                                                                                                                 |
| TextureID and SurfaceAppearance both set                       | Validation #146                                   | One of them                                                                                                                    |
| Attributes or tags left on the accessory                       | Validation #191                                   | Strip before validating                                                                                                        |
| Pivot at the feet for an accessory                             | "Mesh data is not centered"                       | Center pivot                                                                                                                   |
| Rotating the hat inside the fitting box                        | Box red although the mesh looks inside            | Re-center and orient in Blender                                                                                                |
| Sizing a hat by its brim                                       | Head pokes through the crown                      | `scale.opening`, then `opening.clears`                                                                                         |
| `Massless` true on the Handle                                  | Validator: "Expected to be = false"               | Leave the default                                                                                                              |
| `AddAccessory` from the client on your own character           | No joint; the hat falls                           | Attach on the server; seat a local preview by CFrame                                                                           |
| Hat mesh and texture built from Editable content on the server | Clients draw a small checkered cube at the Handle | Keep the joint on the server; on each client, apply a locally built mesh (`ApplyMesh`) and `SurfaceAppearance` (procedures P8) |
| Expecting an EditableMesh preview to save                      | Part empty after reopening                        | Session only; import for real                                                                                                  |
| Expecting the Edit preview in a playtest                       | Copied parts keep Size but have no mesh           | Stage and build in that data model                                                                                             |

## Handoffs

- Receives from local Blender: GLB or FBX meshes with PBR maps (image-to-3D, remesh, retexture,
  rigging). Ask for a remesh run when decimation damages the silhouette.
- Receives from scenario-textures: PBR sets for one mesh, which become SurfaceAppearance here.
  Tileable sets go to scenario-roblox-environment as MaterialVariants.
- Receives from scenario-game-assets: the concept image that local Blender turns into a mesh (one
  centered subject, plain background, front view). Icons, sprites and UI art go to
  scenario-roblox-ui, decals to scenario-roblox-environment.
- Delivers to scenario-roblox-environment: MeshParts at true size with a bottom pivot, a proposed
  CollisionFidelity and the gate report; it places, sets final fidelity and LevelOfDetail, and
  lights.
- Delivers to scenario-roblox-animation: rigged or skinned imports, checked for scale and facing.
- Delivers to scenario-roblox-performance: each import batch, for its memory and batching audit
  (`references/memory-and-crowds.md`, `PerfAudit.assets`), which this skill does not repeat.

## Current Roblox notes

- `EditableMesh` and `EditableImage` are not creatable with `Instance.new`; use
  `AssetService:CreateEditableMesh()`, `CreateEditableImage()` and `Content.fromObject`. Published
  experiences need the Mesh and Image APIs setting.
- `CreateSurfaceAppearanceAsync` takes EditableImage content only; maps cannot be swapped afterward.
- The Avatar Joint Upgrade joins rigid accessories with `RigidConstraint`, not a weld. Find
  attachments with `FindFirstChild(name, true)`.
- `GenerateMeshAsync` is scheduled for deprecation; `GenerationService:GenerateModelAsync` with
  schema `Car5` or `Body1` replaces it.
- Places take 4096 px textures since 2026-01-30; avatar limits come from `GetValidationRules()`.
- Studio MCP runs with plugin rights: in Edit it wrote `SurfaceAppearance.ColorMap`,
  `ColorMapContent` and `MeshPart.CollisionFidelity` without error. Game scripts have fewer rights;
  test a snippet in a Script before shipping it in one.
- `generate_mesh` (Studio MCP) returns only `{generationName, tag}` and inserts a Model of segmented
  MeshParts with asset IDs and a TextureID; pass `size`, `maxTriangles` and `segmentation`.

## References

- [references/expert-notes.md](references/expert-notes.md): principles by source, disagreements, and
  what the live runs added.
- [references/procedures.md](references/procedures.md): full code for P1 to P11 with test ids and
  results.
- [references/avatar-item-checks.md](references/avatar-item-checks.md): engine calls behind each
  wrapper, motion on several bodies, six-view opacity, tilt, Fitting Tool leftovers (Unknown type,
  TexturePack, MeshSize).
- [references/critique.md](references/critique.md): blocking and quality checks for your own output.
- [references/gui-paths.md](references/gui-paths.md): Importer, Accessory Fitting Tool, validation
  plugin and Blender paths.
- [references/sources.md](references/sources.md): every doc and video with credentials and
  timestamps.
- [scripts/rbx_assets.py](scripts/rbx_assets.py): GLB triage, Blender runner with the machine guard,
  gates, texture sizing, payloads, kit runner.
- [scripts/blender_roblox_prep.py](scripts/blender_roblox_prep.py): the headless Blender inspect and
  prep pass.
- [scripts/agentkit/assets/](scripts/agentkit/assets/): `Payload`, `MeshBuild`, `AssetAudit`,
  `UGCCheck`.
