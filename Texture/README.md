# 🎨 Master PBR Texture, Ucupaint 3.0.2, Cycles GPU Baking & SurfaceAppearance Skill Package

> **100% Standalone • Paid-SaaS-Free • Blender 4.x/5.x + Ucupaint 3.0.2 + Cycles GPU + Roblox `SurfaceAppearance`**  
> Đóng gói đầy đủ bộ skill làm **Texture PBR phi low-poly**, **UV Unwrapping & Texel Density**, **Trim Sheets & Decals**, **Weathering đa lớp bằng Ucupaint 3.0.2 (hỗ trợ chạy headless)**, **Cycles CUDA GPU Bake 4 map (`Color`, `Metallic`, `Roughness`, `Normal`)**, **Stylized PBR/NPR**, và **kiểm định pixel tự động + Look-Dev Contact Sheet trước khi xuất Roblox**.

---

## ✨ Tính năng chính của gói Skill

1. **Chuẩn PBR Vật Lý + Stylized High-Craft:**
   - Bảng giá trị sRGB Albedo (`30–240` dielectric, `F0 >= 180` metal), Binary Metallic (`0.0` vs `1.0`), mẹo chống vàng bóng bị xanh rêu dưới trời Roblox, phân biệt rõ `SurfaceAppearance` (PBR 4 map) vs `MaterialVariant` (Studs) và `Neon` thật vs Emissive map.
2. **UV Unwrapping, Texel Density & Trim Sheets:**
   - Hard edges = UV seams (`>= 50°–66°`), `1` UVMap trong `[0, 1]` kèm lề `8–16 px`, đồng nhất Texel Density (`256/512/1024 px`), triangulate trước khi bake, thiết kế Trim Sheets (`64/128/256 px` strip) và Decal shrinkwrap không Z-fighting.
3. **Weathering 7 Lớp + Ucupaint 3.0.2 + Cycles CUDA GPU Bake (`scripts/pbr_map_bake_kit.py`):**
   - Stack 7 lớp dựa theo hình học 3D thật: `Base PBR → Convex Curvature Edge Wear → Oxidation/Patina → Concave Cycles AO Crevice Grime → World +Z Deposit → Vertical Value Gradient → OpenGL Bevel/Detail Normal`.
   - Hỗ trợ **Ucupaint 3.0.2 non-destructive layer stack** chạy được cả chế độ headless Blender 5.2 (`view3d_override()`), bake GPU `AO`, `POINTINESS`, `CURVATURE`, `CAVITY`, `DUST`, `BEVEL_NORMAL`, `THICKNESS`, `FLOW`.
   - Vá sẵn bẫy `Blender glTF exporter` nhúng bytes ảnh gốc thay vì pixel mới sửa.
4. **Kiểm định Pixel Tự Động & Look-Dev Khronos PBR Neutral:**
   - Tự động kiểm tra bằng `numpy`: `ColorMap` mean `[35, 225]`, `RoughnessMap std >= 0.02`, `NormalMap.B >= 200` (OpenGL `+Y`), `non_manifold = 0`, `n_gons = 0`.
   - Tự động xuất Contact Sheet 4 ô (`Beauty 3/4 | Rear/Closeup | Albedo+Wire | 4 Baked Maps Grid`) dưới đèn chuẩn **Khronos PBR Neutral**.

---

## 🗺️ Pipeline Sản Xuất Texture & PBR

```mermaid
flowchart LR
    A["1. Beveled High-Craft Mesh\n(2-3 Seg Bevel + EdgeSplit 34-42°)"] --> B["2. Clean UV & Texel Density\n(Hard Edges = Seams, 1 UVMap, Triangulate)"]
    B --> C1["3A. Smart Procedural Weathering\n(7-Layer Curvature + AO + +Z Deposit)"]
    B --> C2["3B. Ucupaint 3.0.2 Stack\n(view3d_override Headless + Editable .blend)"]
    C1 --> D["4. Cycles CUDA GPU 4-Map Bake\n(Color, Metallic, Roughness, OpenGL Normal)"]
    C2 --> D
    D --> E["5. Automated Pixel QA + Look-Dev Sheet\n(Khronos PBR Neutral + Numpy Sanity Check)"]
    E --> F["6. Roblox GLB -> SurfaceAppearance\n(SmoothPlastic, Color=1,1,1, AlphaMode=Overlay)"]
```

---

## 📁 Cấu trúc thư mục

```text
Texture/
├── SKILL.md                                         # Entry point chuẩn Agent Skill (Antigravity / Claude / Cursor / Codex)
├── README.md                                        # Tài liệu hướng dẫn & kiến trúc tổng quan
├── .gitignore                                       # Quy chuẩn Git sạch
├── references/
│   ├── 01_PBR_CALIBRATION_AND_MATERIAL_VALUES.md    # Bảng chuẩn Albedo, F0 Metallic, Roughness, Studs vs PBR, bẫy Neon/Eye
│   ├── 02_UV_UNWRAPPING_TEXEL_DENSITY_AND_TRIMS.md  # Luật UV Seams, Texel Density, Triangulate, Trim Sheets & Decals
│   ├── 03_UCUPAINT_AND_CYCLES_GPU_BAKING.md         # Stack Weathering 7 lớp, Ucupaint 3.0.2 headless & Cycles GPU Bake
│   ├── 04_ROBLOX_SURFACE_APPEARANCE_AND_QA.md       # Xuất GLB -> SurfaceAppearance, chẩn đoán map pending & Look-Dev QA
│   ├── blender-pbr-materials/                       # pbr-values.md + MODULE_GUIDE.md
│   ├── blender-texturing/                           # trims-tiling-painting.md + MODULE_GUIDE.md
│   ├── blender-export-pipelines/                    # roblox.md, unity.md, unreal.md, godot-web.md + MODULE_GUIDE.md
│   └── blender-{texture-baking,retopology-uv,stylized-npr,lighting-lookdev,asset-qa,roblox-texture-gen}/
└── scripts/
    ├── pbr_map_bake_kit.py                          # ⭐ Master Toolkit: Smart Weathering + Ucupaint 3.0.2 + Cycles GPU Bake + Pixel QA + GLB Export
    ├── blender-texturing/                           # smart_material.py, decal.py, _bpyx.py
    ├── blender-pbr-materials/                       # build_pbr_material.py, _bpyx.py
    ├── blender-texture-baking/                      # bake_maps.py, _bpyx.py
    ├── blender-retopology-uv/                       # auto_retopo.py, texel_density.py, uv_pack.py, _bpyx.py
    ├── blender-stylized-npr/                        # toon_setup.py, _bpyx.py
    ├── blender-lighting-lookdev/                    # turntable.py, _bpyx.py
    ├── blender-export-pipelines/                    # export_asset.py, _bpyx.py
    ├── blender-asset-qa/                            # qa_check.py, review_shots.py, _bpyx.py
    └── roblox-texture-gen/                          # generate_texture.py
```

---

## 🚀 Cài đặt vào dự án AI Agent

```bash
# Antigravity / Universal Agent
cp -r Texture /path/to/your-project/.agents/skills/pbr-texture-and-baking

# Claude Code
cp -r Texture /path/to/your-project/.claude/skills/pbr-texture-and-baking
```
