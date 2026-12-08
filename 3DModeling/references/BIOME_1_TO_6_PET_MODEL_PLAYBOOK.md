# Shark Empire — Biome 1–6 Pet & Creature 3D Modeling Playbook (`V26 / V29 / B6 Divine`)

> Authoritative reference manual extracted verbatim from live production builders (`D:\SharkEmpire\scripts\blender\`). Keep [`../SKILL.md`](../SKILL.md) open for the step-by-step runbook; use this playbook when creating a new species, matching Biome 1–6 style/palettes, or fixing existing models in-place.

---

## 1. Biome 1–6 Visual Identity & Material Grammar

| Biome | Theme & Lore | Signature Material Palette (`60–30–10` Rule) | Prohibited Clichés |
|---|---|---|---|
| **1 — Coral Bay** (`#01..#07`) | Sunlit Reef + Tactical Hydro-Tech + Sacred Xuanwu | Cerulean/teal hide, coral rose/amber accents, tactical navy armor (`#01`, `#06`, `#07`), clean recessed cyan reactor louvers (`SocketDark` + cyan core). | No muddy dark shadows; no plastic torus halos around `#06`/`#07`. |
| **2 — Kelp Forest** (`#08..#14`) | Emerald Living Canopy, Alchemist Moss, Leaf-Dragon | Deep forest emerald, jade leaf venation, mossy timber/bark plates, bioluminescent chartreuse/amber spore pockets. | **0** forced gold trim or generic dorsal halo rings (`#08` follows `#12` organic leaf-dragon craft). |
| **3 — Shipwreck Graveyard** (`#15..#21`) | Sunken Ironclad Galleon, Naval Dreadnought, Gothic Belfry | Oxidized iron/gunmetal, verdigris copper, storm-slate hide, bleached whalebone, spectral teal/violet ghost-lantern glow. | **0** yellow/gold fin borders; avoid pitch-black unreadable mud (keep steel/slate mid-values readable). |
| **4 — Volcanic Abyss** (`#22..#28`) | Pure Tectonic / Magmatic Biology & Hephaestus Forge | Basalt charcoal, obsidian slabs, stepped hexagonal volcanic columns, recessed glowing magma/ember fissure seams, sulfur-ochre vents. | **0** artificial gun/jet/turret spam (`100%` biological/volcanic anatomy; `#28` uses natural volcanic craters & anvil fists); **0** needle spike spam. |
| **5 — Sunken Sun Temple** (`#29..#35`) | Atlantean Marble, Orichalcum Relics, Celestial Astrolabe | Royal Abyssal Blue + White Parian Marble + Orichalcum Gold + Cyan Crystal (`◇` rhombus runes, `sun_compass_medallion_core`, Doric columns). | **0** gun/cannon spam; `#34/#35` MUST have `0%` silhouette overlap with `#06 SunprismNarwhal` (no cobalt-navy nose-spear delta wings). |
| **6 — Glacial Trench** (`#36..#42`) | Polar Divine-Beast (`Shan Hai Jing` Kunpeng × *Avatar* Tulkun × Boreal Cathedral) | Deep Boreal Midnight Sapphire, Cerulean Glacier Steel, Platinum-Silver Frost, Snow-Pearl belly, Aurora Amethyst/Emerald cores (`<= 10%` glow). | **0** bare low-poly flat faces on whales/walruses (require rorqual throat pleats / joint collars / imbricated scales). |

---

## 2. Master 42-Species Biome 1–6 Catalog & Authoritative Builder Map

> When upgrading an existing species, **edit its latest authoritative builder in-place** (never create `*_v45.py` version clones!). Every species exports `Base` (`<Key>`), `Evo1` (`<Key>_Evo1`), and `Evo2` (`<Key>_Evo2`) = **126 total playable forms**.

| # | Biome | SpeciesId | Rarity | Body Family / Evolution Line (`Base -> Evo1 -> Evo2`) | Authoritative Model Builder(s) | Master Rigger (`27–50+` Bones) |
|---|---|---|---|---|---|---|
| 01 | B1 | `ReefHunter` | Common | Hydro-Tech Apex Shark (`Reef Shark -> Tactical Shark -> Hydro-Tech Sovereign`) | Canonical V3.4 / `v9_mastercraft_exporter.py` | `build_b1_master_skinned_21.py` (`28b`) |
| 02 | B1 | `SpinebloomPuffer` | Uncommon | Armored Pressurized Puffer (`Coral Puffer -> Thorned Balloon -> Floral Siege-Orb`) | Canonical V6 (`assets/inbox/SpinebloomPuffer*`) | `build_b1_master_skinned_21.py` (`27b`) |
| 03 | B1 | `DawnJelly` | Rare | Seraphic Medusa (`Moon-Medusa -> Crowned Chandelier -> Double-Bell Seraph Empress`) | `build_v26_02_dawnjelly_master.py` (+ `batch1`) | `build_b1_master_skinned_21.py` (`42–48b`) |
| 04 | B1 | `CoralCrusherCrab` | Epic | Reef Siege-Crab (Split 4-Joint Pincers + 6–8 3-Joint Legs) | `build_v29_part1_crabs_5x3.py` | `build_b1_master_skinned_21.py` (`36–38b`) |
| 05 | B1 | `AzureManta` | Legendary | Pelagic Manta Glider (`Reef Manta -> Solar Glider -> Cathedral Manta`) | Canonical V9 / `inbox` | `build_b1_master_skinned_21.py` (`31–33b`) |
| 06 | B1 | `SunprismNarwhal` | Mythic | Solar Prism Cetacean (`Narwhal -> Prism Lancer -> Sanctuary Ark-Narwhal`) | `build_v26_06_sunprismnarwhal.py` | `build_b1_master_skinned_21.py` (`33–36b`) |
| 07 | B1 | `AtollChronosLeviathan` | Secret | Sacred Xuanwu World-Turtle (3-Joint War-Limbs + Astrolabe Sanctuary + Dual Howitzers) | `build_v26_07_atollchronosleviathan.py` | `build_b1_master_skinned_21.py` (`34–38b`) |
| 08 | B2 | `KelpFangEel` | Common | Forest Kelp-Viper (`S-Viper -> Hooded Cobra-Moray -> 5-Pinion Leaf Sea-Dragon Wyrm`) | `build_v26_master_groupA_08_16_21.py` | `build_b2_master_skinned_21.py` (`30–34b`) |
| 09 | B2 | `SeaSpiderCrab` | Uncommon | Stilt Moss-Crab (`Slim Stilt-Crab -> Moss Stalker -> Treant Lantern Citadel Crab`) | `build_v29_part1_crabs_5x3.py` (+ `batch1`) | `build_b2_master_skinned_21.py` (`34b`) |
| 10 | B2 | `LeopardHunter` | Rare | Panther Apex Shark (3-Joint Claw-Pectorals + Dual Dorsals) | Canonical V4.1 (`assets/inbox/LeopardHunter*`) | `build_b2_master_skinned_21.py` (`28b`) |
| 11 | B2 | `MossbackOctopus` | Epic | Alchemist Octopus (`Reef Octopus -> Runic Moss-Golem -> Twin-Mortar Kraken`) | `build_v29_part2_cephalopods_predators_7x3.py` | `build_b2_master_skinned_21.py` (`45–48b`) |
| 12 | B2 | `LeafSeadrake` | Legendary | Imperial Jade Leaf-Dragon (Arched S-Neck + Leaf-Wings + Coiling Tail) | Canonical + `fix_missing_limbs_v34.py` (`Evo1`) | `build_b2_master_skinned_21.py` (`30b`) |
| 13 | B2 | `EmeraldMantisStriker` | Mythic | Raptorial Boxer Mantis-Shrimp (Uncut Solid Boxing Gloves + Shrimp Fan) | Canonical V4 (`build_skinned_v4.py` source) | `build_b2_master_skinned_21.py` (`29–31b`) |
| 14 | B2 | `SylvanHydraWyrm` | Secret | Multi-Head World-Tree Hydra (`2` heads Base / `3` heads Evo1–2 + Hind Legs) | Canonical + `fix_missing_limbs_v34.py` | `build_b2_master_skinned_21.py` (`30–34b`) |
| 15 | B3 | `RustshellCrab` | Common | Naval Dreadnought Crab (`Naval-Mine Scout -> Casemate -> Twin-Turret Dreadnought`) | `build_v29_part1_crabs_5x3.py` (+ `batch2`) | `build_b3_master_skinned_21.py` (`34b`) |
| 16 | B3 | `IronBarracuda` | Uncommon | Supersonic Iron Barracuda (`Saw-Sword -> Bayonet Interceptor -> Twin-Jet Broadsword`) | `build_v29_part2_cephalopods_predators_7x3.py` (+ `groupA`) | `build_b3_master_skinned_21.py` (`28b`) |
| 17 | B3 | `AbyssMoray` | Rare | Split-Jaw Void Moray (`Gulper -> Reared Split-Jaw -> Angler-Lure Hooded Void-Wyrm`) | `build_v29_part2_cephalopods_predators_7x3.py` (+ `batch2`) | `build_b3_master_skinned_21.py` (`32–38b`) |
| 18 | B3 | `WreckLanternSquid` | Epic | Galleon Lantern Arch-Squid (`Arrow Squid -> Timber Lantern -> Galleon-Sail Admiral`) | `build_v29_part2_cephalopods_predators_7x3.py` (+ `batch2`) | `build_b3_master_skinned_21.py` (`41–43b`) |
| 19 | B3 | `VoltRay` | Legendary | Submarine Tesla-Coil Manta (Twin `CephalicL/R` Prongs + Storm Wings + Whip-Tail) | Canonical V9 / `push` | `build_b3_master_skinned_21.py` (`30b`) |
| 20 | B3 | `PhantomAnchorSawshark` | Mythic | Ghost-Galleon Sawshark (Revving `RostrumSaw` + Hull-Wing Pectorals + Rudder Flukes) | Canonical V16+ / `push` | `build_b3_master_skinned_21.py` (`29b`) |
| 21 | B3 | `BelltowerKraken` | Secret | Gothic Cathedral Kraken (`Horizontal Prowler -> Belfry -> 3-Spire Cathedral Sovereign`) | `build_v29_part2_cephalopods_predators_7x3.py` (+ `groupA`) | `build_b3_master_skinned_21.py` (`50b`) |
| 22 | B4 | `LavaShellCrab` | Common | Caldera Basalt Crab (`Obsidian Pebble -> Caldera Magma -> Giant's Causeway Fortress`) | `build_v29_part1_crabs_5x3.py` (+ `groupB`) | `build_b4_master_skinned_21.py` (`36b`) |
| 23 | B4 | `VentEel` | Uncommon | Hydrothermal Chimney Eel (`Sulfur Eel -> Black-Smoker -> High-Coiled Vent-Wyrm`) | `build_v26_master_groupB_b4_22to28.py` (+ `batch3`) | `build_b4_master_skinned_21.py` (`36b`) |
| 24 | B4 | `EmberJelly` | Rare | Molten Lantern Medusa (`Ember Cup -> Pinched Lantern -> Double-Bell Fire-Veil`) | `build_v26_master_groupB_b4_22to28.py` (+ `batch3`) | `build_b4_master_skinned_21.py` (`36–50b`) |
| 25 | B4 | `BasaltShark` | Epic | Siege-Ram Hex-Basalt Shark (`Volcanic Reef -> Hex-Basalt Ram -> Ankylosaur Tail-Club`) | `build_v29_part2_cephalopods_predators_7x3.py` (+ `groupB`) | `build_b4_master_skinned_21.py` (`29b`) |
| 26 | B4 | `FangmawLeviathan` | Legendary | Split-Jaw Dunkleosteus (`Placoderm -> Split 4-Tusk Jaw -> Crowned Tectonic Maw`) | `build_v26_master_groupB_b4_22to28.py` (+ `batch3`) | `build_b4_master_skinned_21.py` (`34b`) |
| 27 | B4 | `MagmaCrownMosasaur` | Mythic | Caldera Mosasaur (`Ambush Mosasaur -> Volcanic Drake -> S-Coiled Caldera Sovereign`) | `build_v26_27_magmacrownmosasaur.py` (+ `groupB`) | `build_b4_master_skinned_21.py` (`34b`) |
| 28 | B4 | `IgnisForgeBehemoth` | Secret | Volcanic Forgemaster Kaiju (`Brute -> Anvil-Back -> Crucible Titan w/ Forge Hammer Tail`) | `build_v26_master_groupB_b4_22to28.py` (+ `batch3`) | `build_b4_master_skinned_21.py` (`34–36b`) |
| 29 | B5 | `AncientSentinelCrab` | Common | Doric Marble Temple Crab (`Marble Crab -> Doric Pillar-Claw -> Acropolis Gate Sentinel`) | `build_v29_part1_crabs_5x3.py` (+ `groupCD`) | `build_b5_master_skinned_21.py` (`30b`) |
| 30 | B5 | `RoyalLionfish` | Uncommon | Imperial Peacock Lionfish (`Striped -> Plumed Fan -> 4-Wing Empress Butterfly`) | `build_v26_master_groupCD_b5_29to35.py` (+ `batch4`) | `build_b5_master_skinned_21.py` (`31b`) |
| 31 | B5 | `TempleOctopus` | Rare | Oracle Priestess Octopus (`Pearl Reef -> Runic Mitre -> Crowned Oracle Veil + Scroll Shrines`) | `build_v29_part2_cephalopods_predators_7x3.py` (+ `groupCD`) | `build_b5_master_skinned_21.py` (`46–50b`) |
| 32 | B5 | `RelicManta` | Epic | Cathedral Sun-Mosaic Manta (`Alabaster -> Sun-Mosaic Atlantean -> Bi-Winged Cathedral`) | `build_v26_master_groupCD_b5_29to35.py` (+ `batch4`) | `build_b5_master_skinned_21.py` (`30–34b`) |
| 33 | B5 | `CrownHammerhead` | Legendary | Sovereign Battle-Axe Hammerhead (`T-Bar -> Scalloped Armor -> Crowned Crescent Sovereign`) | `build_v26_master_groupCD_b5_29to35.py` (+ `batch4`) | `build_b5_master_skinned_21.py` (`30b`) |
| 34 | B5 | `AstralOrichalcumPlesiosaur` | Mythic | Astrolabe Swan-Dragon (`Parian Plesiosaur -> Zodiac Elasmosaur -> 70° Double-S Astrolabe`) | `build_v26_master_groupCD_b5_29to35.py` (+ `batch5`) | `build_b5_master_skinned_21.py` (`32b`) |
| 35 | B5 | `SovereignLeviathan` | Secret | Rearing Poseidon Sea-Dragon (`Crimson Sea-Drake -> 4-Limb Wyvern -> 48°–55° Dragon-Emperor`) | `build_v26_master_groupCD_b5_29to35.py` (+ `batch5`) | `build_b5_master_skinned_21.py` (`33–45b`) |
| 36 | B6 | `CryoClione` | Common | Pelagic Ice-Angel Seraph (Buccal `CrownL/R` + Crystal-Heart + 4–6 Seraph Wings) | `build_b6_36_cryoclione.py` | `build_b6_master_skinned_21.py` (`27–39b`) |
| 37 | B6 | `FrosttuskWalrus` | Uncommon | Arctic Bull Pinniped (Twin Glacier Tusks + 4 × 3-Joint Clawed/Webbed Flippers) | `build_b6_37_frosttuskwalrus.py` | `build_b6_master_skinned_21.py` (`29–30b`) |
| 38 | B6 | `GlacierDunkleosteus` | Rare | Devonian Armored Placoderm (4-Bar Cranial Guillotine Jaw + Scythe Heterocercal Tail) | `build_b6_38_glacierdunkleosteus.py` | `build_b6_master_skinned_21.py` (`28–30b`) |
| 39 | B6 | `BorealEmperorPenguin` | Epic | Valkyrie Lancer Penguin (Hydrofoil Battle-Wings + Rudder-Feet + Cryo-Lance Cannons) | `build_b6_39_borealemperorpenguin.py` | `build_b6_master_skinned_21.py` (`28–34b`) |
| 40 | B6 | `AuroraHumpbackWhale` | Legendary | Kunpeng × Tulkun Whale (11 Rorqual Throat Pleats + 24-Stud Canopy Wings + Cathedral Organ) | `build_b6_40_aurorahumpbackwhale.py` | `build_b6_master_skinned_21.py` (`29–35b`) |
| 41 | B6 | `BorealSovereignOrca` | Mythic | Warlord Glacial Killer-Whale (Towering Dorsal Sword + Glacial-Scythe Wings + Flukes) | `build_b6_41_borealsovereignorca.py` | `build_b6_master_skinned_21.py` (`29–37b`) |
| 42 | B6 | `CryoLivyatanTitan` | Secret | Kaiju Livyatan Citadel (26-Tusk Jaw + Glacier-Citadel Spire + Twin Cryo Cannons + Star-Mace Flukes) | `build_b6_42_cryolivyatantitan.py` | `build_b6_master_skinned_21.py` (`32–42b`) |

---

## 3. Core Blender Modeling API Cheat Sheet

### A. Conformal Parametric Surfaces (`se_conformal_mastercraft_kit.py` — `V26Builder`)
- **`ParametricLoftHull(stations)`:** `u ∈ [0, 1]` front→rear; `θ = 0` dorsal `+Z`, `+π/2` right `+X`, `π` ventral `-Z`. Station tuple: `(center_xyz, half_width, upper_h, lower_h, muscle_swell=0.0, keel_pinch=0.14, belly_flat=0.12)`.
- **`build_parametric_hull(..., n_u=16, n_ring=14, dorsal_mat, upper_flank_mat, lower_flank_mat, belly_mat, collar_u_bands)`:** Clean edge-loop zone split + topological flush collar bands.
- **Conformal Surface Decor (ZERO corner protrusion / ZERO z-fighting):**
  - `conformal_hull_armor_patch(...)` — subdivided `(Nu × Nv)` curved plate at `S(u, θ) + h·N` (`h = 0.020–0.046`).
  - `conformal_hull_seam_line(...)` — dark recessed channel (`SocketDark`) + glowing inlaid fissure strip.
  - `conformal_nested_diamond_rune(...)` — concentric `◇` Atlantean/mystic runes hugging hull curvature.
  - `conformal_recessed_reactor_gills(...)` — recessed 3-slit tactical Hydro-Tech louvers.
  - `conformal_dome_scute(...)` — hexagonal/terraced scutes on `ParametricTortoiseDome`.
- **Signature Relief & Limbs:**
  - `fierce_recessed_predator_eye(...)` — `18°–25°` overhanging brow ridge + dark orbital pit + slanted glowing slit.
  - `socketed_prism_gem(...)` · `socketed_staghorn_coral_cluster(...)`
  - `articulated_3joint_sea_turtle_flipper(...)` · `articulated_3joint_turtle_war_limb(...)`
  - **Mandatory Rig Handoff Hooks:** Always call `builder.record_limb_chain(limb_tag, [p_shoulder, p_elbow, p_wrist, p_tip])` and `builder.set_muzzle(pos_blender)` BEFORE `pack_v26_species(...)`!

### B. Species-Family & V29 Articulated Helpers (`se_v26_species_families.py` + `se_v29_kaiju_helpers.py`)
- **`V26MasterBuilder(V26Builder)`:**
  - Medusa: `ParametricMedusaBell`, `build_medusa_bell_dome`, `conformal_bell_meridian_rib`, `conformal_bell_band`, `conformal_dome_fissure`.
  - Crustacean: `articulated_3joint_crustacean_leg`, `articulated_3joint_crustacean_cheliped` (`mode="doric_pillar_ram"` / `"hoplon_shield_claw"`).
  - Cephalopod / Kaiju / Dragon / Wing: `articulated_cephalopod_arm`, `articulated_3joint_titan_gauntlet_arm`, `articulated_5joint_kaiju_hindleg`, `build_solid_articulated_wing`, `multi_pinion_feathered_wing`, `build_decomposed_predator_head`, `conformal_shingled_armor_belts`, `gyroscopic_astrolabe_rings`.
- **`se_v29_kaiju_helpers.py` (Use for Crabs & Cephalopods so Rigs Open/Snap Cleanly):**
  - `build_4joint_split_crab_cheliped(...)` — builds separate `ClawOuter` (fixed dactyl) & `ClawInner` (hinged pollex) geometry so `se_combat_rig_kinematics.rig_crab_cheliped_pincer` opens/snaps pincers `74°` without tearing!
  - `build_crab_mouth_mandibles(...)`
  - `build_vertical_cephalopod_collar_and_beak(...)` · `build_socketed_cephalopod_tentacle(...)` (deeply socketed into collar + continuous cross-section for 0-seam-tear 5-bone KDTree skinning).

### C. Biome 6 Divine-Craft Kit (`b6_divine_craft_kit.py` + `b6_reef_qa_render.py`)
- `s_curve_chiseled_spine`, `add_articulated_joint_collars`, `add_rorqual_throat_pleats`, `cambered_ribbed_canopy_wing`, `branching_crest_horn`, `sculpted_ridge_horn`.
- `export_and_stage_species(...)` enforces `inspect_geometry()` (0 open edges, 0 degenerate faces, 0 floaters), underside `-70°` magenta backface audit, and renders the 6-Panel `2400×1600` Reef-Standard Master Review Sheet (`Base | Evo1 | Evo2` 1:1 ortho scale on Row 1; Side Profile | Head/Joint Closeup | Pure Matte Clay on Row 2).

### D. Standard Material Zone Naming Convention
| Zone Name | Typical Role | `studded` | `emissive` | Roblox Result |
|---|---|---|---|---|
| `DorsalDark` / `FlankMid` / `BellyLight` / `Armor*` / `Carapace*` | Primary 3-value hide, scales, armor shell | `True` | `False` | `Plastic` + `ClassicStuddedHide` |
| `ScaleTrim` / `AccentCrown` / `TrimGold` / `Fangs` / `BeakIvory` / `Claws` / `Gums` | Contrast bevels, horns, teeth, talons, metal | `False` | `False` | `SmoothPlastic` |
| `SocketDark` | Eye pits, recessed joint drums, gill louver pits, fissure beds | `False` | `False` | `SmoothPlastic` (very dark) |
| `EyeGlow` / `AuraGlow` / `CoreGlow` / `RuneGlow` / `OpticCyan` | Eye slits, recessed rune fissures, energy cores (`<= 10–15%` area) | `False` | `True` | `Neon` (`CastShadow = false`) |

---

## 4. Common Modeling Failure Modes & Proven In-Place Fixers

1. **Missing Hind Limbs / Unbalanced Silhouette on Multi-Limb Creatures:** Always verify underside + 3/4 rear views in Contact Sheet (reference fixer: `scripts/blender/fix_missing_limbs_v34.py` for `SylvanHydraWyrm` hind legs & `LeafSeadrake_Evo1`).
2. **Coincident Seam Split on Multi-Material Tentacles/Claws:** Never cap two separate zone pieces flush on a bending joint without extending sockets inside the parent collar; always run `audit_all_126_posed_seams.py` after rigging (reference fixer: `scripts/blender/fix_all_cephalopod_seams_15.py`).
3. **Washed-Out Gray / Broken Colors in Studio After Upload:** Roblox's glTF importer attaches an empty `SurfaceAppearance (ColorMap == "")` that overrides `MeshPart.Color` and suppresses `ClassicStuddedHide`! Always push static models via `scripts/upload_and_swap_creatures.py` (which strips `PackageLink`, deletes empty `SurfaceAppearance`, clears `TextureID`, and bakes `Color`/`Material`/`MaterialVariant`).
4. **Eggs Look Like Mini-Monsters:** Relic Eggs (`build_all_50_noble_eggs_v6.py`) MUST NEVER include eyes, mouths, fangs, or faces — express species identity strictly through terraced shell geometry, dorsal sails, coral crowns, runes, spires, and palette.
5. **Companion Pet Scale Drift:** `scripts/build_cloud_pet_glbs.py` locks `TEMPLATE_SCALE = 3.20` so `PetCatalog.GetPetVisualScale (0.28..0.38)` renders ~`2.6–3.6` stud pets in-world and clean `7–9` stud framing in `ViewportFrame`.
