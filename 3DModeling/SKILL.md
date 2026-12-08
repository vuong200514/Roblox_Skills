---
name: roblox-3d-modeling-and-creatures
description: >-
  Complete production-grade 3D Creature, Pet, Relic Egg, Projectile, and
  Architecture modeling runbook for Blender and Roblox Studio. Covers Biomes 1-6
  conformal mastercraft kits (V26/V29 + Biome 6 divine-craft), 3-stage
  Base/Evo1/Evo2 qualitative metamorphosis, Companion Pets, 50 Noble Relic Eggs,
  12 Quality Gates, Contact Sheet QA, and color-safe Roblox Open Cloud upload.
---

# Master 3D Creature, Pet & Asset Modeling Suite (`roblox-3d-modeling-and-creatures`)

A complete, standalone, zero-paid-SaaS engineering skill package covering **procedural & sculptural 3D modeling in Blender (4.x/5.x)** through **12-Gate Contact Sheet QA** and **color-safe Roblox Studio / Open Cloud staging**.

---

## Progressive-Disclosure Index (Load Only What You Need)

| Task / Need | Load This Reference / Script |
| :--- | :--- |
| **Biome 1–6 Complete 42-Species Pet & Creature Playbook (Catalog, V26/V29/B6 API, Palettes, Fixers)** | [`references/BIOME_1_TO_6_PET_MODEL_PLAYBOOK.md`](references/BIOME_1_TO_6_PET_MODEL_PLAYBOOK.md) |
| **Consolidated 3D Craft Manual (Blender 5.x, Sculpting, Topology, Export)** | [`references/CONSOLIDATED_CRAFT_MANUAL.md`](references/CONSOLIDATED_CRAFT_MANUAL.md) |
| **Iconic Creature Design (Land / Flying / Underwater / Bug 100 Patterns + Evolution Diversity)** | [`references/iconic-creature-design/`](references/iconic-creature-design/) |
| **Mesh Topology QA Checks, Anatomy Refs & Fix Recipes** | [`references/mesh-qa/`](references/mesh-qa/) + [`scripts/mesh-qa/`](scripts/mesh-qa/) |
| **Roblox 3D Model Pipeline, Hard-Surface / Kiln Route & Import Traps** | [`references/roblox-3d-model/`](references/roblox-3d-model/) + [`scripts/roblox-3d-model/`](scripts/roblox-3d-model/) |
| **Blender Core, Sculpting, Geometry Nodes, PBR, Texturing & Export Pipelines** | [`references/blender-core/`](references/blender-core/), [`blender-sculpting/`](references/blender-sculpting/), [`blender-geometry-nodes/`](references/blender-geometry-nodes/), [`blender-pbr-materials/`](references/blender-pbr-materials/), [`blender-texturing/`](references/blender-texturing/), [`blender-export-pipelines/`](references/blender-export-pipelines/) |
| **Scenario Roblox Asset Standards & Avatar/Prop QA** | [`references/scenario-roblox-assets/`](references/scenario-roblox-assets/) + [`scripts/scenario-roblox-assets/`](scripts/scenario-roblox-assets/) |
| **Blender Headless QA, Contact Sheet Renders & Modeling Automation Scripts** | [`scripts/blender-asset-qa/`](scripts/blender-asset-qa/), [`scripts/blender-core/`](scripts/blender-core/), [`scripts/blender-export-pipelines/`](scripts/blender-export-pipelines/), [`scripts/blender-sculpting/`](scripts/blender-sculpting/) |
| **Downstream V27 Smooth-Skinned Rigging & 30-FPS `ClipsV3` Sync** | [`../Animation/SKILL.md`](../Animation/SKILL.md) |
| **Downstream High-Detail PBR / Ucupaint / Cycles Map Craft** | [`../Texture/SKILL.md`](../Texture/SKILL.md) |

---

## 1. Mandatory Pre-Design & Style Lock Gate (Before Writing Any Mesh Code)

1. **Golden Rule (Flat Matte Clay Readability):** Every creature, pet, egg, or prop **MUST read as iconic, muscular, species-accurate, and powerful in flat matte clay with ALL textures and ALL VFX turned OFF**.
2. **Form (`Flat Shaded` Chiseled Facets):** Use `use_smooth = False` / `EdgeSplit 28°–34°` with `8–14`-sided organic loft cross-sections; **BAN** stacked primitive Roblox bricks or soft blobby vinyl clay.
3. **0% Cross-Species Reuse & Biological Fidelity:** Never force non-sharks into shark-torpedo silhouettes; never reuse hulls, crowns, ribbons, wings, or weapons between any 2 species; `Legendary/Mythic/Secret` trios per Biome must have wholly distinct body silhouettes.
4. **Authentic Biome Palettes (`NO FORCED GOLD TRIM`):** Use authentic biome/species materials (e.g., oxidized iron + storm-slate + spectral cyan in Shipwreck; basalt + obsidian + magma fissures in Volcanic). Reserve Orichalcum gold only for themes that earn it.
5. **Fierce Recessed Predator Eyes (`BAN` Googly Ovals):** Carve deep dark sockets (`SocketDark`) under an `18°–25°` overhanging scowl brow housing a narrow slanted glowing slit/diamond (`fierce_recessed_predator_eye`) + individually sculpted 3D conical fangs (`SmoothPlastic` `#F2F8FA`).
6. **Broad Hydrofoil Fins & Anti-Spike-Spam:** Fins/wings must have wide muscular chord (`chord/span >= 0.34–0.58`), beveled leading-edge guards, flush inlaid energy channels, and scalloped trailing edges — **0** thin needle-stick fins or random spike spam.
7. **Qualitative 3-Stage Metamorphosis (`Old Evo1 = New Base`):** `Base -> Evo1 (~1.35×) -> Evo2 (~1.75×)` MUST show true posture, armor, crest, and weapon metamorphosis (`Base != Evo1 != Evo2`), NOT uniform scaling.
8. **0% Plastic Aura Meshes:** Mythic & Secret auras are strictly real Roblox VFX (`Beam`/`Trail`/`ParticleEmitter`) — **NEVER** glue solid torus rings or plastic halos into creature `.glb` meshes.

---

## 2. Production Builder Architecture (Biomes 1–6, Companion Pets & Eggs)

| Asset Track | Authoritative Blender Architecture | Required Core Patterns |
| :--- | :--- | :--- |
| **Biomes 1–5 & New Species (Primary V26/V29 Standard)** | Conformal Loft Hull (`ParametricLoftHull`, `ParametricTortoiseDome`, `ParametricMedusaBell`) + Kaiju Limb Helpers | Evaluate all body plates, scales, seams, runes, visors, and scutes directly on `S(u, θ) + h·N(u, θ)` (`h = 0.020–0.046`). Decompose every limb into **3–4 articulated joints** (body socket collar → upper limb + pauldron → elbow/knee collar + forearm → wrist collar + multi-phalanx clawed palm/paddle). Record `limb_chains` + `muzzle` metadata. Use 4-joint split chelipeds for opening crab pincers and socketed tentacles for tear-free cephalopods. |
| **Biome 6 Glacial Divine-Craft** | Standalone per-species sculptural builders (`SculptedCreatureBuilder` + divine-craft kit) | 3 distinct 3D S-curve postures (`Base/Evo1/Evo2`), `s_curve_chiseled_spine`, `add_articulated_joint_collars`, `add_rorqual_throat_pleats`, `cambered_ribbed_canopy_wing`, `branching_crest_horn`. |
| **Companion Pets & Mechanical Collectors** | Template-scaled GLB builders (`TEMPLATE_SCALE = 3.20`) | Face `-Z` fwd / `+Y` up; group 1 MeshPart per animated joint (`Spine_01`, `PectoralFinL/R`, `Tail_01/02`, `FlipperFL..BR`, `Head`, `Leg1L..3R`) + emit joint pivot metadata JSON. |
| **Noble Relic Eggs** | Terraced relic egg generator | **STRICTLY ZERO faces, eyes, eyebrows, jaws, teeth, tusks, or beaks!** Stepped/terraced `ClassicStuddedHide` relic silhouette unique per species, flat nest base `minY = -1.50`, `450 <= tris <= 1,180`, `0` open edges, `1.0`-stud box UVs. |
| **Architectural Domes & Stations** | Cubic Bezier + Parametric Shell (`N = 44–56`) + `EdgeSplit 34°` | `< 14,000` tris/MeshPart, pillars anchored `+2.4` studs deep, separated floor layers (`Z_plinth <= -0.35`, `Z_floor = 0`). |

---

## 3. Exact Naming, Material Zone, Axis & 4-File Export Contract

1. **Piece & Mesh Hygiene:**
   - Split sub-objects cleanly by material and merge per `(Joint, Zone)` as **`<SpeciesKey>__<Joint>__<Zone>`**.
   - Enforce: `remove_doubles(1e-4)` → `dissolve_degenerate(1e-4)` → `triangulate` → delete faces `< 1e-7` area → `use_smooth = False`.
   - Cap every boundary loop explicitly (**NEVER** hide open holes with `DoubleSided` or naive `holes_fill`).
2. **3 Roblox Surface Tiers (Color-Safe Upload & Staging):**
   - `studded = True, emissive = False` → Roblox `Plastic` + `MaterialVariant = "ClassicStuddedHide"`, `TextureID = ""`, `CastShadow = true` (hide, carapace, armor plates).
   - `studded = False, emissive = False` → Roblox `SmoothPlastic`, `MaterialVariant = ""`, `CastShadow = true` (fangs, claws, `SocketDark`, metal trims, marble).
   - `emissive = True` → Roblox `Neon`, `CastShadow = false` (**keep total Neon `<= 10–15%` surface area** — eyes, rune fissures, reactor cores ONLY).
3. **Exact Coordinate Normalization (Blender → Roblox `-Z` Forward, `+Y` Up):**
   - Raw Blender build coords → Roblox space: `b2r(v) = (-v.x, v.z, v.y)`.
   - Center bounding box & scale so `primary_axis` matches `target_dim`: `to_norm_r(p) = (b2r(p) - center_raw) * norm_scale`.
   - Export-space Blender coords for glTF (`export_yup = True`): `r_to_exp_b(rv) = (-rv.x, rv.z, rv.y)` (snout faces `-Y` in glTF Blender space → `-Z` in Roblox).
   - Exact skinned-rigger coordinates saved in `_limb_meta.json`: `imported_blender_pts = [rv.x, -rv.z, rv.y]` (matches `import_canonical_glb` after `rot180_Z`).
4. **4 Mandatory Output Artifacts Per Form (`Base`, `_Evo1`, `_Evo2`):**
   1. Canonical `.glb` mesh for Open Cloud upload & rigging import
   2. Slim runtime `MeshData.luau` cloud metadata
   3. Full `MeshData.luau` (vertex/zone table consumed by smooth-skinned riggers & rig profile updaters)
   4. `<Key>_limb_meta.json` (`muzzle_roblox`, `total_tris`, `max_piece_tris`, `limb_chains` for 3-bone smooth skinning)

---

## 4. Triangle Budgets & Mandatory 12-Gate Contact Sheet QA

- **Hard Triangle Budgets (All Accessories Included):**
  - Projectile (`Proj_*`): `120–650` tris | Relic Egg (`Egg_*`): `450–1,180` tris (`<= 1,200`)
  - Small Fish / Companion Pet: `<= 2,500` tris
  - Standard Predator / Base: `<= 4,500–7,500` tris (`<= 10,500` Secret Base)
  - `Evo1`: `<= 7,500` tris | `Evo2` / Large Leviathan / Boss: `<= 8,500–12,000` tris | Single `MeshPart` cap: `< 14,000` target (`20,000` Roblox engine limit).
- **Mandatory 12-Gate Pipeline:** `01 Style & Vault Study` → `02 Anatomy & Egg Card` → `03 Blueprint` → `04 Blockout` → `05 Detailed Geometry` → `06 Topology QA` → `07 Studded Zones` → `08 Skinned Rig` → `09 8 ClipsV3` → `10 VFX & 1.5s Hold` → `11 Studio Scale/Lighting` → `12 120-FPS Appeal`.
- **One-Model-At-A-Time Contact Sheet Lock:** Render a combined contact sheet (`Base | Evo1 | Evo2` at shared 1:1 camera + tight head/joint closeups + pure matte clay + magenta backface check), visually inspect against concept art, and fix **100% of defects** before uploading.

```powershell
# Gate 06: Headless Blender Asset QA (Topology, Watertight, Backface, Scale, Budget)
blender -b --factory-startup -P scripts/blender-asset-qa/qa_check.py -- --input model.glb

# Gate 06/07: Multi-Angle Contact Sheet & Clay Review Renders
blender -b --factory-startup -P scripts/blender-asset-qa/review_shots.py -- --input model.glb --out-dir ./qa_views
```

> **Next Mandatory Step After Static Model Passes QA:** Proceed immediately to [`../Animation/SKILL.md`](../Animation/SKILL.md) for **V27 Smooth-Skinned Rigging (`27–50+` bones)**, **8-Clip 30-FPS `ClipsV3` Synchronized Animation**, seam auditing, and Studio staging.
