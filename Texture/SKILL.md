---
name: pbr-texture-and-baking
description: >-
  Complete high-detail non-lowpoly PBR texturing, Ucupaint 3.0.2 multi-layer
  weathering, Cycles GPU 4-map texture baking, UV unwrapping & texel density,
  Trim Sheets, stylized PBR/NPR craft, Khronos PBR Neutral Look-Dev & Roblox
  SurfaceAppearance export/QA pipeline for Blender and Roblox Studio.
---

# Master PBR Texture, Ucupaint, Cycles GPU Baking & SurfaceAppearance Suite (`pbr-texture-and-baking`)

A complete, standalone, Git-ready skill package for **high-detail non-lowpoly PBR texturing, UV/texel-density engineering, Trim Sheets, Ucupaint 3.0.2 non-destructive weathering, Cycles CUDA GPU 4-map baking, Stylized PBR/NPR blending, and automated Roblox `SurfaceAppearance` QA**.

---

## Progressive-Disclosure Index (Load Only What You Need)

| Topic / Need | Reference / Script |
| :--- | :--- |
| **Physical PBR Calibration (Albedo sRGB, Metallic F0, Roughness, Studs vs PBR)** | [`references/01_PBR_CALIBRATION_AND_MATERIAL_VALUES.md`](references/01_PBR_CALIBRATION_AND_MATERIAL_VALUES.md), [`references/blender-pbr-materials/pbr-values.md`](references/blender-pbr-materials/pbr-values.md) |
| **UV Unwrapping, Hard-Edge Seams, Texel Density, Trim Sheets & Decals** | [`references/02_UV_UNWRAPPING_TEXEL_DENSITY_AND_TRIMS.md`](references/02_UV_UNWRAPPING_TEXEL_DENSITY_AND_TRIMS.md), [`references/blender-texturing/trims-tiling-painting.md`](references/blender-texturing/trims-tiling-painting.md) |
| **Multi-Layer Weathering, Ucupaint 3.0.2 Headless & Cycles CUDA GPU Baking** | [`references/03_UCUPAINT_AND_CYCLES_GPU_BAKING.md`](references/03_UCUPAINT_AND_CYCLES_GPU_BAKING.md), [`scripts/pbr_map_bake_kit.py`](scripts/pbr_map_bake_kit.py) |
| **Roblox `SurfaceAppearance` Export, Look-Dev Contact Sheet & Automated Pixel QA** | [`references/04_ROBLOX_SURFACE_APPEARANCE_AND_QA.md`](references/04_ROBLOX_SURFACE_APPEARANCE_AND_QA.md), [`references/blender-export-pipelines/roblox.md`](references/blender-export-pipelines/roblox.md) |
| **Master All-In-One Blender PBR/Ucupaint/Bake/QA Toolkit** | [`scripts/pbr_map_bake_kit.py`](scripts/pbr_map_bake_kit.py) |
| **Upstream Modular Blender Scripts** | [`scripts/blender-texturing/`](scripts/blender-texturing/), [`scripts/blender-pbr-materials/`](scripts/blender-pbr-materials/), [`scripts/blender-texture-baking/`](scripts/blender-texture-baking/), [`scripts/blender-retopology-uv/`](scripts/blender-retopology-uv/), [`scripts/blender-stylized-npr/`](scripts/blender-stylized-npr/), [`scripts/blender-lighting-lookdev/`](scripts/blender-lighting-lookdev/), [`scripts/blender-export-pipelines/`](scripts/blender-export-pipelines/), [`scripts/blender-asset-qa/`](scripts/blender-asset-qa/) |

---

## 1. Non-Negotiable Texture & PBR Laws

1. **Ban Flat Uniform Plastic — Stack True 3D Geometry-Aware Weathering:**
   - Every hero prop, 3D VFX mesh, and environment asset MUST combine beveled silhouettes (`2–3` segment bevels + `EdgeSplit 34°–42°`) with a **7-layer geometry-aware PBR stack**:
     `Calibrated Base PBR` → `Convex Curvature Edge Wear & Scratches` → `Oxidation / Patina / Veins` → `Concave Cycles AO Crevice Grime` → `World +Z Top Deposit (Dust/Moss/Snow/Ash)` → `Stylized Vertical Value Gradient (0.78× base → 1.12× crown)` → `OpenGL Bevel/Detail Normal`.
   - Require real surface breakup: **`RoughnessMap std >= 0.02–0.03`**!
2. **Physical PBR Value Discipline:**
   - **Binary Metallic:** `0.0` for dielectrics, `1.0` for bare metals (intermediate values ONLY at dust/rust borders; lower metalness `~0.15–0.35` for stylized cartoon gold if sky reflections turn it olive).
   - **Albedo Luminance Guard:** Dielectrics sRGB **`30–240`** (never `#000000` crushed shadows or `#FFFFFF` blown bloom); bare metals **`F0 >= 180`**.
   - **Warm Glow = Real `Neon` Sub-Mesh** (not Emissive map, which shifts toward washed-out yellow-white).
3. **UV & Texel Density Lock:**
   - **Hard Edges = UV Seams** (`>= 50°–66°`) so tangent-space normal bakes never suffer dark seam edges.
   - **1 UV Set (`UVMap`), strictly inside `[0, 1]`**, `island_margin >= 0.015–0.025` (`8–16 px` mipmap padding), consistent texel density (`256 px / 5×5 studs`, `512 px / 10×10 studs`, `1024 px / 20×20 studs`, `±15%` variance across modular kits).
   - **Triangulate BEFORE baking** so tangent-space normal diagonals match the engine's exact triangle split.
4. **Ucupaint 3.0.2 Headless Rule & glTF Re-Import Image Trap:**
   - In Blender 5.2 `--background`, ALWAYS wrap Ucupaint bakes (`y_bake_to_layer`, `y_bake_all_targets`) in `pbr_map_bake_kit.view3d_override()` (`bpy.context.temp_override(window, area='VIEW_3D', region='WINDOW')`).
   - **glTF Export Trap:** Blender's glTF exporter embeds a re-imported image's *original* disk bytes instead of in-memory edits — always save PNG to disk, load as a **fresh Blender image datablock**, assign to Principled BSDF, then export!
5. **Roblox `SurfaceAppearance` vs `MaterialVariant` Rules:**
   - `MeshPart.TextureID` disables `MaterialVariant` (e.g. Classic Studs): keep `TextureID = ""` on split untextured zones when Studs/MaterialVariants are needed; use embedded 4-map glTF → `SurfaceAppearance` (`AlphaMode = Overlay`, `Material = SmoothPlastic`, `Color = (1,1,1)`) for full PBR assets.
   - One unapproved/pending texture map blanks the ENTIRE `SurfaceAppearance` — diagnose on a Decal board and re-upload under fresh IDs if stuck.

---

## 2. Mandatory Automated Pixel & Look-Dev QA Gate

```powershell
# Full Cycles CUDA GPU Bake + Ucupaint + Khronos Look-Dev Contact Sheet + Automated Pixel QA + Roblox GLB
blender -b -P scripts/pbr_map_bake_kit.py -- --demo --res 512 --out qa/pbr_demo

# Modular Upstream Checks (Smart Material | UV Pack | Roblox Asset QA)
blender -b asset.blend -P scripts/blender-texturing/smart_material.py -- --objects HeroObj --wear 0.55 --grime 0.50 --dust 0.35
blender -b asset.blend -P scripts/blender-asset-qa/qa_check.py -- --objects HeroObj --profile roblox
```

**Pass Criteria (Zero Exceptions):**
- Dielectric `ColorMap` mean sRGB ∈ `[35, 225]`, `RoughnessMap std >= 0.02`, `NormalMap.B mean >= 200` (OpenGL `+Y` normal), `1` UV set inside `[0, 1]`, `non_manifold = 0`, `n_gons = 0`.
- Visual inspection of Khronos PBR Neutral Contact Sheet (`Beauty 3/4 | Rear/Closeup | Albedo/Wire | 4-Map Grid`) via `read_file` with `0` stretched UVs, `0` dark bake seams, and crisp surface material readability!
