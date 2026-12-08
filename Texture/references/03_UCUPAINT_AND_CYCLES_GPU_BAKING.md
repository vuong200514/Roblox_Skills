# 03 — Multi-Layer Weathering, Ucupaint 3.0.2 & Cycles CUDA GPU Baking

> **Master Engine:** [`scripts/pbr_map_bake_kit.py`](../scripts/pbr_map_bake_kit.py) provides BOTH fast headless procedural Cycles GPU baking (`2–4s`/asset) AND non-destructive **Ucupaint 3.0.2** layer stacks for hero artist-editable `.blend` assets!

---

## 1. The 7-Layer Geometry-Aware PBR Weathering Stack
Never paint flat 2D UV noise — drive masks directly from **real 3D mesh geometry**:

```text
Layer 1: Calibrated Base PBR (multi-scale procedural stone/metal/wood/fabric + micro-bump)
   ↓
Layer 2: Convex Curvature Edge Wear & Scratches (`Curvature > 0.56` + high-freq Voronoi/Noise chip mask)
   ↓
Layer 3: Oxidation / Rust / Patina / Mineral Veins (dielectric transition over worn edges & seams)
   ↓
Layer 4: Concave Cycles Ambient Occlusion Crevice Grime (`ShaderNodeAmbientOcclusion` tinted warm/cool)
   ↓
Layer 5: World `+Z` Top-Facing Deposit (`Geometry.Normal.Z` + noise -> dust, sand, moss, ash, snow)
   ↓
Layer 6: Stylized Vertical Value Gradient (`0.78×` grounded base -> `1.12×` sunlit crown)
   ↓
Layer 7: OpenGL Tangent-Space Bevel & Micro-Detail Normal (`ShaderNodeBevel` + multi-scale height bump)
```

---

## 2. Ucupaint 3.0.2 Pipeline (Non-Destructive Hero Layer Stack)

When an artist needs an editable `.blend` with live Substance-style paintable masks & layers:
1. **Setup:** `wm.y_quick_ypaint_node_setup(type='BSDF_PRINCIPLED')` creates unified `Color / Metallic / Roughness / Height / Normal` channels.
2. **GPU-Baked Mesh Masks:** `wm.y_bake_to_layer(type=...)` bakes geometry masks directly into layer masks:
   - **`AO`**, **`POINTINESS`**, **`CURVATURE`**, **`CAVITY`**, **`DUST`**, **`BEVEL_NORMAL`**, **`BEVEL_MASK`**, **`THICKNESS`**, **`FLOW`**.
3. **CRITICAL Headless Rule (Blender 5.2 `--background`):**
   - Ucupaint's `bake_common.py` checks `bpy.context.space_data.type == 'VIEW_3D'`, which throws `AttributeError` in headless CLI runs unless overridden!
   - **ALWAYS** wrap Ucupaint bake operators inside `pbr_map_bake_kit.view3d_override()`:
     ```python
     with pbr_map_bake_kit.view3d_override():
         bpy.ops.wm.y_bake_to_layer(type="AO")
         bpy.ops.wm.y_bake_all_targets()
     ```

---

## 3. Cycles CUDA GPU 4-Map Self-Baking (`bake_roblox_pbr_set`)

1. **Baking Settings:**
   - Engine: `CYCLES` on `CUDA` GPU (automatic `CPU` fallback if headless machine lacks GPU).
   - Resolution: `512²` (medium props / VFX) or `1024²` (hero assets / landmarks / Trim Sheets).
   - Samples: `32` with denoising for `AO` / `Diffuse`, `16` for `Roughness` / `Metallic` / `Normal`.
   - Margin: **`16 px`** (`EXTEND` / `ADJACENT_FACES` dilation).
   - Normal Space: **Tangent Space, OpenGL (`+X, +Y, +Z`)** — Roblox uses OpenGL normals (NOT DirectX `-Y`!).
2. **Clean Final Export Material:**
   - Assign the 4 baked PNGs directly to a clean `Principled BSDF` (`Base Color` = `sRGB`, `Metallic` = `Non-Color`, `Roughness` = `Non-Color`, `Normal` -> `ShaderNodeNormalMap` = `Non-Color`).
3. **CRITICAL Blender glTF Export Trap (Edited / Re-Imported PNGs):**
   - Blender's glTF exporter embeds a re-imported image datablock's **original disk bytes**, ignoring in-memory pixel edits!
   - **Fix:** Always save the baked/edited PNG cleanly to disk, load it as a **fresh `bpy.data.images.load(filepath, check_existing=False)`**, connect it to the Principled BSDF, pack if needed, and THEN export `.glb`!
