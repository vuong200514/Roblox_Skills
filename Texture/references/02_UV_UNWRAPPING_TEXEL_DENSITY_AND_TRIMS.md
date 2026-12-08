# 02 — UV Unwrapping, Texel Density, Trim Sheets & Decals Manual

> **Why Good Geometry Looks Bad With Bad UVs:** Even a `2048²` texture looks blurry, stretched, or scarred with black edge seams if UV seams don't match hard edges or texel density varies wildly across a model.

---

## 1. Non-Negotiable UV Unwrapping Rules (`scripts/blender-retopology-uv/`)
1. **Hard Edges = UV Seams (Zero Dark Normal Bake Seams):**
   - Wherever two faces meet at a sharp shading split (`>= 50°–66°` / `EdgeSplit`), you **MUST** cut a UV seam along that edge!
   - Keeping a sharp shading break inside a continuous UV island causes conflicting tangent vectors and ugly black lines along the edge when normal-baked.
2. **1 UV Set (`UVMap`), Strictly Inside `[0, 1]`:**
   - Roblox `MeshPart` reads ONE UV channel (`UVMap`). Ensure all unique-asset UV islands lie strictly inside `[0.0, 1.0]` (never overlapping unless intentionally mirrored for symmetrical armor/limbs).
3. **Mipmap Gutter / Margin Padding:**
   - Leave **`island_margin >= 0.015–0.025`** (`>= 8 px` at `512²`, `>= 16 px` at `1024²`) between UV islands AND bake with **`margin = 16 px` dilation** so distant mipmaps never bleed background color across UV seams!
4. **Triangulate BEFORE Baking & Exporting:**
   - Tangent-space Normal Maps depend on exact triangle diagonal orientation! Always triangulate (matching glTF triangulation) BEFORE running Cycles normal baking so Blender and Roblox share identical triangle diagonals (`0` X-shaped shading artifacts on quads!).

---

## 2. Target Texel Density Standards (`texel_density.py` + `uv_pack.py`)

| Asset Class | Target Map Resolution | Target Texel Density | Notes |
| :--- | :---: | :---: | :--- |
| **Small Prop / Weapon / Projectile** | `256²` – `512²` | `256 px` per `2×2` – `5×5` studs | Prioritize grip/blade/muzzle islands |
| **Hero Character / Creature / VFX `_Main`** | `512²` – `1024²` | `512 px` per `10×10` studs | Give face/eyes `1.3×–1.6×` bonus UV space! |
| **Architecture Hero Landmark / Trim Sheet** | `1024²` – `2048²` | `1024 px` per `20×20` studs | Keep modular kit pieces within **`±15%`** density variance! |

---

## 3. Trim Sheets (`references/blender-texturing/trims-tiling-painting.md`)
Instead of baking 50 separate `1024²` unique maps for walls, columns, arches, bleachers, and railings (which wrecks mobile VRAM!):
1. Author **1 shared `1024²` or `2048²` horizontally tiling PBR Trim Sheet** per architectural theme:
   - Horizontal power-of-two strip heights (`64 px`, `128 px`, `256 px`, `512 px`) with `4–8 px` clean bevel gutters between bands:
     - Band 1 (`256 px`): Base plinth / heavy masonry block
     - Band 2 (`256 px`): Primary wall / fluted column shaft
     - Band 3 (`128 px`): Beveled cornice / metallic rim with rivets/bolts
     - Band 4 (`128 px`): Ornamental rune / stencil / painted stripe strip
     - Band 5 (`256 px`): Weathered cap / roof / grime border
2. Unwrap modular architectural props straight horizontally onto those bands -> **dozens of MeshParts share ONE cached `SurfaceAppearance` texture** = razor-sharp texel density at `120 FPS` and tiny memory footprint!

---

## 4. Shrinkwrapped Surface Decals (`scripts/blender-texturing/decal.py`)
- Add sculpted cracks, runes, sponsor/team emblems, bolt plates, or moss clusters onto curved environment geometry using dedicated decal planes shrinkwrapped onto the surface with a **`0.02–0.04` stud normal offset** (zero Z-fighting, zero topology destruction!).
