# 04 — Roblox `SurfaceAppearance` Export, Look-Dev & Automated Pixel QA

> **Never Upload Blindly:** Every baked PBR asset MUST pass both **automated numpy pixel/geometry QA** AND **visual Khronos PBR Neutral Look-Dev Contact Sheet inspection** before entering Roblox Open Cloud.

---

## 1. Automated Pixel & Geometry Sanity Gate (`qa_check_roblox_asset` + `qa_check.py`)

Before exporting `.glb`, verify ALL numeric checks pass:

| Check | Requirement | What It Catches |
| :--- | :--- | :--- |
| **Geometry** | `tris <= 20,000` (`< 14,000` target), `non_manifold = 0`, `n_gons = 0`, applied scale `(1,1,1)` | Un-triangulated quads, inverted normals, Roblox MeshPart import rejections |
| **UV Set** | Exactly `1` UV set (`UVMap`) with islands inside `[0, 1]` | Missing `TEXCOORD_0`, out-of-bounds UVs |
| **`ColorMap` (sRGB)** | Dielectric mean luminance ∈ **`[35, 225]`** | Crushed black bakes (`< 20`) or blown-out overexposed white (`> 245`) |
| **`RoughnessMap`** | Pixel standard deviation **`std >= 0.02`** | Flat uniform plastic bake where roughness noise failed to wire |
| **`NormalMap` (OpenGL)** | Blue channel mean **`>= 200`** (`~235–254`) | Inverted/black normal bake, wrong color space (`sRGB` instead of `Non-Color`), or DirectX `-Y` flip |

---

## 2. Visual Look-Dev Contact Sheet (`Khronos PBR Neutral`)
Render a 4-panel Look-Dev Contact Sheet (`render_pbr_lookdev_sheet` / `turntable.py` / `review_shots.py`) using **Khronos PBR Neutral** view transform + 3-point studio lighting:
1. `[Beauty 3/4 Hero]` — verifies specular rim, material contrast, overall appeal.
2. `[Beauty Rear / Tight Detail Closeup]` — exposes UV seams, stretch, edge-wear precision.
3. `[Flat Albedo + Wireframe]` — verifies clean sRGB values without lighting hiding mistakes.
4. `[Baked 4-Map Grid: Color | Roughness | Metallic | Normal]` — instant visual proof that every map baked cleanly with zero black islands or empty channels!

Inspect the rendered Contact Sheet via `read_file` and fix **100%** of flaws before exporting.

---

## 3. Roblox GLB → `SurfaceAppearance` Rules
1. **Export Convention:** `1 Blender unit = 1 Roblox stud`, glTF `.glb` with embedded PNGs (`export_asset.py --preset roblox_gltf` or `pbr_map_bake_kit.export_roblox_glb`).
2. **Roblox `MeshPart` + `SurfaceAppearance` Setup:**
   - Roblox auto-creates a `SurfaceAppearance` child with `ColorMap`, `MetalnessMap`, `RoughnessMap`, and `NormalMap`.
   - Set `MeshPart.Material = Enum.Material.SmoothPlastic`, `MeshPart.Color = Color3.new(1, 1, 1)`, and `SurfaceAppearance.AlphaMode = Enum.AlphaMode.Overlay` (so underlying color tints cleanly when needed, or `Transparency` for cutout foliage).
3. **Diagnosing Blank / Gray `SurfaceAppearance` in Studio:**
   - **Rule:** If **even 1** of the 4 uploaded map IDs is still pending moderation or failed moderation, Roblox **blanks the ENTIRE `SurfaceAppearance`** and caches the failed fetch per ID!
   - **Fast Diagnosis:** Place 4 temporary `Decal`s on a flat board using the 4 `rbxassetid://` URLs — whichever decal stays blank is the rejected/pending map; re-upload that map cleanly under a new ID!
4. **Environment Reflections:** Always keep `Lighting.EnvironmentDiffuseScale >= 0.6` and `Lighting.EnvironmentSpecularScale >= 0.7` in Roblox Studio so metallic PBR maps reflect sky/arena light instead of turning black!
