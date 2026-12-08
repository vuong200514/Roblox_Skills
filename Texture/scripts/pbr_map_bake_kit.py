"""
Shark Empire — High-Detail PBR Texture, Ucupaint 3.0.2, Cycles GPU Baking & Non-Lowpoly Map Kit
================================================================================================
Synthesizes the texture/PBR/baking/UV/stylized/look-dev/Roblox-export/QA workflows from
EL4CTEO/blender-skills + ucupumar/ucupaint (v3.0.2) tailored for Blender 5.2.3 LTS + Roblox Studio.

Key capabilities (importable by any VFX or Biome Map builder, or runnable via CLI --demo):
  1. prepare_non_lowpoly_mesh()  — Smooth + EdgeSplit + optional Bevel + clean triangulation.
  2. smart_uv_unwrap()           — Seams from sharp angles, margin-padded [0,1] pack, texel density report.
  3. compute_mesh_curvature()    — True 3D bmesh convex/concave curvature attribute (SE_Curvature).
  4. build_smart_pbr_material()  — Calibrated 6-layer Cycles weathering material (Base + Stylized
                                   Z-gradient + Convex Edge Wear + Rust/Patina + Cycles AO Grime +
                                   World +Z Top Deposit + Bevel & Multi-Scale Normal).
  5. build_ucupaint_pbr_stack()  — Headless-safe Ucupaint 3.0.2 non-destructive layer stack with
                                   GPU-baked AO / Pointiness / Dust layers (editable in Blender UI!).
  6. bake_roblox_pbr_set()       — Cycles CUDA GPU self-bake or High->Low bake into Roblox 4-map
                                   SurfaceAppearance PNGs (Color, Metalness, Roughness, OpenGL Normal)
                                   with 16px margin dilation + automated pixel sanity validation.
  7. qa_check_roblox_asset()     — Roblox MeshPart + PBR histogram QA gate (JSON report).
  8. render_pbr_lookdev_sheet()  — 2x2 Khronos PBR Neutral Look-Dev Contact Sheet (Hero 3/4,
                                   Detail Close-Up, Clay/Wire, and 4-Map Baked Texture Grid).
  9. export_roblox_glb()         — Clean glTF .glb export with embedded PBR maps for Roblox Studio.

CLI Example:
  "D:\\Blender\\blender.exe" -b -P "D:\\SharkEmpire\\scripts\\blender\\se_pbr_map_bake_kit.py" -- \
      --demo --biome biome5_citadel --res 512 --out "D:\\SharkEmpire\\assets\\inbox\\_pbr_kit_demo"
"""

from __future__ import annotations

import argparse
import contextlib
import json
import math
import os
import sys
from pathlib import Path
from typing import Any

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector


# ============================================================================
# 1. CALIBRATED 6-BIOME PBR MATERIAL PRESETS (sRGB 0..1 tuples -> linear auto)
# ============================================================================
BIOME_PRESETS: dict[str, dict[str, Any]] = {
    "biome1_coral": {
        "base_color": (0.76, 0.72, 0.63),      # Sun-bleached reef limestone
        "base_color2": (0.86, 0.45, 0.48),     # Living pink-coral vein accent
        "base_metallic": 0.0,
        "base_roughness": 0.68,
        "wear_color": (0.90, 0.87, 0.78),      # Sunlit bleached shell/chalk edge
        "wear_metallic": 0.0,
        "wear_roughness": 0.42,
        "wear_amount": 0.58,
        "patina_color": (0.22, 0.66, 0.64),    # Turquoise reef mineral algae
        "patina_roughness": 0.55,
        "patina_amount": 0.38,
        "grime_color": (0.20, 0.27, 0.30),     # Deep sea-shadow crevice
        "grime_amount": 0.62,
        "top_color": (0.86, 0.81, 0.66),       # Warm coral sand top deposit
        "top_roughness": 0.85,
        "top_amount": 0.42,
        "noise_scale": 6.5,
        "bump_strength": 0.32,
        "bevel_radius": 0.035,
    },
    "biome2_kelp": {
        "base_color": (0.24, 0.32, 0.30),      # Wet dark sea-slate stone
        "base_color2": (0.18, 0.42, 0.33),     # Deep kelp-moss mineral band
        "base_metallic": 0.0,
        "base_roughness": 0.44,
        "wear_color": (0.52, 0.60, 0.56),      # Eroded wet slate ridges
        "wear_metallic": 0.0,
        "wear_roughness": 0.28,
        "wear_amount": 0.52,
        "patina_color": (0.19, 0.54, 0.32),    # Lush emerald sea-moss
        "patina_roughness": 0.62,
        "patina_amount": 0.55,
        "grime_color": (0.09, 0.16, 0.14),     # Deep kelp silt
        "grime_amount": 0.68,
        "top_color": (0.26, 0.58, 0.36),       # Top mossy canopy blanket
        "top_roughness": 0.76,
        "top_amount": 0.58,
        "noise_scale": 7.0,
        "bump_strength": 0.38,
        "bevel_radius": 0.03,
    },
    "biome3_shipwreck": {
        "base_color": (0.34, 0.24, 0.17),      # Waterlogged sunken oak/iron hull
        "base_color2": (0.26, 0.20, 0.16),     # Dark tarred plank variation
        "base_metallic": 0.0,
        "base_roughness": 0.72,
        "wear_color": (0.80, 0.72, 0.58),      # Exposed scraped wood / steel rivets
        "wear_metallic": 0.85,
        "wear_roughness": 0.34,
        "wear_amount": 0.62,
        "patina_color": (0.28, 0.58, 0.49),    # Verdigris oxidized bronze / rust
        "patina_roughness": 0.78,
        "patina_amount": 0.52,
        "grime_color": (0.14, 0.11, 0.09),     # Deep bilge rot & iron soot
        "grime_amount": 0.72,
        "top_color": (0.56, 0.32, 0.18),       # Heavy flaky rust & silt top
        "top_roughness": 0.86,
        "top_amount": 0.45,
        "noise_scale": 8.5,
        "bump_strength": 0.44,
        "bevel_radius": 0.03,
    },
    "biome4_volcanic": {
        "base_color": (0.21, 0.20, 0.22),      # Fractured obsidian basalt
        "base_color2": (0.32, 0.25, 0.22),     # Scorched iron-rich tuff
        "base_metallic": 0.0,
        "base_roughness": 0.66,
        "wear_color": (0.88, 0.70, 0.44),      # Forged bronze / heated mineral edge
        "wear_metallic": 0.90,
        "wear_roughness": 0.30,
        "wear_amount": 0.58,
        "patina_color": (0.78, 0.28, 0.10),    # Cooling ember-rust iron crust
        "patina_roughness": 0.72,
        "patina_amount": 0.44,
        "grime_color": (0.10, 0.09, 0.11),     # Sooty volcanic fissure
        "grime_amount": 0.74,
        "top_color": (0.44, 0.42, 0.40),       # Volcanic pumice ash top deposit
        "top_roughness": 0.90,
        "top_amount": 0.40,
        "noise_scale": 9.0,
        "bump_strength": 0.46,
        "bevel_radius": 0.03,
    },
    "biome5_citadel": {
        "base_color": (0.76, 0.80, 0.85),      # Sun-temple white/azure marble
        "base_color2": (0.20, 0.38, 0.66),     # Royal Atlantean lapis inlay
        "base_metallic": 0.0,
        "base_roughness": 0.46,
        "wear_color": (0.96, 0.80, 0.44),      # Polished Orichalcum Gold bevel trim
        "wear_metallic": 1.0,
        "wear_roughness": 0.24,
        "wear_amount": 0.66,
        "patina_color": (0.18, 0.64, 0.68),    # Luminous cyan temple patina
        "patina_roughness": 0.52,
        "patina_amount": 0.42,
        "grime_color": (0.14, 0.21, 0.32),     # Deep submerged indigo crevice
        "grime_amount": 0.68,
        "top_color": (0.64, 0.72, 0.76),       # Fine seabed mineral silt
        "top_roughness": 0.82,
        "top_amount": 0.34,
        "noise_scale": 7.5,
        "bump_strength": 0.34,
        "bevel_radius": 0.035,
    },
    "biome6_glacial": {
        "base_color": (0.28, 0.42, 0.56),      # Deep ancient glacier slate/ice
        "base_color2": (0.44, 0.70, 0.86),     # Crystalline blue ice veins
        "base_metallic": 0.0,
        "base_roughness": 0.26,
        "wear_color": (0.84, 0.93, 0.98),      # Frosted chipped ice-crystal ridge
        "wear_metallic": 0.0,
        "wear_roughness": 0.16,
        "wear_amount": 0.68,
        "patina_color": (0.58, 0.82, 0.94),    # Rime frost crystallization
        "patina_roughness": 0.44,
        "patina_amount": 0.46,
        "grime_color": (0.11, 0.20, 0.34),     # Abyssal glacial shadow
        "grime_amount": 0.64,
        "top_color": (0.88, 0.92, 0.95),       # Packed snow cap (+Z surfaces)
        "top_roughness": 0.76,
        "top_amount": 0.56,
        "noise_scale": 8.0,
        "bump_strength": 0.36,
        "bevel_radius": 0.035,
    },
}


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb_lin(rgb: tuple[float, float, float]) -> tuple[float, float, float, float]:
    return (srgb_to_linear(rgb[0]), srgb_to_linear(rgb[1]), srgb_to_linear(rgb[2]), 1.0)


# ============================================================================
# 2. CYCLES GPU AUTO-SETUP & HEADLESS VIEW3D CONTEXT OVERRIDE
# ============================================================================
def configure_cycles_gpu(samples: int = 32, prefer_gpu: bool = True) -> str:
    """Configure Cycles for fast CUDA/OptiX GPU baking on GTX 1650 Ti with safe CPU fallback."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.use_denoising = False  # Keep crisp baked texture edges

    if prefer_gpu:
        try:
            cprefs = bpy.context.preferences.addons["cycles"].preferences
            # CUDA is rock-solid on GTX 1650 Ti (Turing without RT cores -> faster than OptiX on 1650 Ti)
            for backend in ("CUDA", "OPTIX", "HIP", "ONEAPI"):
                try:
                    cprefs.compute_device_type = backend
                    cprefs.get_devices()
                    gpu_devs = [d for d in cprefs.devices if d.type == backend]
                    if gpu_devs:
                        for d in cprefs.devices:
                            d.use = (d.type == backend)
                        scene.cycles.device = "GPU"
                        return f"GPU:{backend}({gpu_devs[0].name})"
                except Exception:
                    continue
        except Exception:
            pass

    scene.cycles.device = "CPU"
    return "CPU"


@contextlib.contextmanager
def view3d_override():
    """Headless-safe context override providing VIEW_3D space_data for Ucupaint & viewport ops."""
    win = bpy.context.window
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), None) if win else None
    region = next((r for r in area.regions if r.type == "WINDOW"), None) if area else None
    if win and area and region:
        with bpy.context.temp_override(window=win, area=area, region=region):
            yield True
    else:
        yield False


# ============================================================================
# 3. NON-LOWPOLY MESH PREP, UV UNWRAP & TEXEL DENSITY
# ============================================================================
def prepare_non_lowpoly_mesh(
    obj: bpy.types.Object,
    bevel_width: float = 0.0,
    bevel_segs: int = 2,
    edge_split_deg: float = 38.0,
    triangulate: bool = True,
) -> dict[str, Any]:
    """Apply transforms, smooth-shade with EdgeSplit (and optional bevel), and triangulate cleanly."""
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Smooth shade all polygons first
    mesh = obj.data
    if hasattr(mesh, "polygons") and len(mesh.polygons) > 0:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))

    if bevel_width > 0.0:
        bev = obj.modifiers.new("SE_Bevel", "BEVEL")
        bev.width = bevel_width
        bev.segments = bevel_segs
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(32.0)
        bev.harden_normals = False
        bpy.ops.object.modifier_apply(modifier=bev.name)

    if edge_split_deg > 0.0:
        es = obj.modifiers.new("SE_EdgeSplit", "EDGE_SPLIT")
        es.use_edge_angle = True
        es.split_angle = math.radians(edge_split_deg)
        es.use_edge_sharp = True
        bpy.ops.object.modifier_apply(modifier=es.name)

    if triangulate:
        tri = obj.modifiers.new("SE_Triangulate", "TRIANGULATE")
        tri.quad_method = "BEAUTY"
        tri.ngon_method = "BEAUTY"
        bpy.ops.object.modifier_apply(modifier=tri.name)

    # Ensure outward consistent normals
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()

    return {
        "verts": len(obj.data.vertices),
        "tris": sum(len(p.vertices) - 2 for p in obj.data.polygons),
    }


def smart_uv_unwrap(
    obj: bpy.types.Object,
    uv_name: str = "UVMap",
    angle_deg: float = 62.0,
    island_margin: float = 0.02,
    res: int = 512,
) -> dict[str, Any]:
    """Generate distortion-free, margin-padded [0,1] UVs and report area-weighted texel density."""
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    mesh = obj.data
    while len(mesh.uv_layers) > 1:
        mesh.uv_layers.remove(mesh.uv_layers[-1])
    if len(mesh.uv_layers) == 0:
        uv_layer = mesh.uv_layers.new(name=uv_name)
    else:
        uv_layer = mesh.uv_layers[0]
        uv_layer.name = uv_name
    mesh.uv_layers.active = uv_layer
    uv_layer.active_render = True

    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(
        angle_limit=math.radians(angle_deg),
        island_margin=island_margin,
        area_weight=0.0,
        correct_aspect=True,
        scale_to_bounds=False,
    )
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(margin=island_margin, rotate=True)
    bpy.ops.object.mode_set(mode="OBJECT")

    # Measure UV coverage, bounds, and texel density (px / stud)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv_lay = bm.loops.layers.uv.active
    total_3d_area = 0.0
    total_uv_area = 0.0
    oob_loops = 0
    td_samples: list[tuple[float, float]] = []

    for f in bm.faces:
        a3 = f.calc_area()
        if a3 < 1e-8:
            continue
        uvs = [l[uv_lay].uv for l in f.loops]
        for u in uvs:
            if u.x < -1e-4 or u.x > 1.0001 or u.y < -1e-4 or u.y > 1.0001:
                oob_loops += 1
        # Shoelace 2D UV polygon area
        auv = 0.0
        n = len(uvs)
        for i in range(n):
            p1, p2 = uvs[i], uvs[(i + 1) % n]
            auv += p1.x * p2.y - p2.x * p1.y
        auv = abs(auv) * 0.5
        total_3d_area += a3
        total_uv_area += auv
        if auv > 1e-10:
            td = math.sqrt(auv * (res * res) / a3)
            td_samples.append((td, a3))
    bm.free()

    mean_td = (
        sum(td * w for td, w in td_samples) / max(1e-8, sum(w for _, w in td_samples))
        if td_samples else 0.0
    )
    return {
        "uv_layer": uv_name,
        "uv_coverage": round(total_uv_area, 4),
        "oob_loops": oob_loops,
        "texel_density_px_per_stud": round(mean_td, 1),
    }


# ============================================================================
# 4. TRUE 3D MESH CURVATURE ATTRIBUTE (CONVEX EDGES > 0.5, CONCAVE < 0.5)
# ============================================================================
def compute_mesh_curvature(obj: bpy.types.Object, attr_name: str = "SE_Curvature", smooth_iters: int = 2) -> str:
    """Compute true 3D convex/concave vertex curvature into a color attribute for edge wear & grime."""
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bm.normal_update()

    # Weld proximity lookup so EdgeSplit boundaries still detect true geometric convexity!
    from mathutils.kdtree import KDTree
    kd = KDTree(len(bm.verts))
    for i, v in enumerate(bm.verts):
        kd.insert(v.co, i)
    kd.balance()

    # Group coincident vertices (across EdgeSplit seams) to compute averaged geometric normal + neighbor curvature
    n_verts = len(bm.verts)
    raw_curv = np.zeros(n_verts, dtype=np.float32)

    # First compute per-vertex weighted smooth normal across coincident split verts
    smooth_norms = [Vector((0.0, 0.0, 0.0)) for _ in range(n_verts)]
    coinc_groups: list[list[int]] = [[] for _ in range(n_verts)]
    for i, v in enumerate(bm.verts):
        near = kd.find_range(v.co, 1e-4)
        avg_n = Vector((0.0, 0.0, 0.0))
        grp = []
        for _, idx, _ in near:
            avg_n += bm.verts[idx].normal
            grp.append(idx)
        if avg_n.length > 1e-6:
            avg_n.normalize()
        else:
            avg_n = v.normal.copy()
        smooth_norms[i] = avg_n
        coinc_groups[i] = grp

    # Compute convexity: dot(avg_neighbor_offset, -smooth_normal) -> positive on convex ridges, negative in cavities
    for i, v in enumerate(bm.verts):
        nbr_sum = Vector((0.0, 0.0, 0.0))
        cnt = 0
        for gi in coinc_groups[i]:
            gv = bm.verts[gi]
            for e in gv.link_edges:
                ov = e.other_vert(gv)
                d = ov.co - v.co
                l = d.length
                if l > 1e-5:
                    nbr_sum += d / l
                    cnt += 1
        if cnt > 0:
            mean_dir = nbr_sum / cnt
            # If neighbors lean opposite the vertex normal -> vertex protrudes outward (convex!)
            val = -mean_dir.dot(smooth_norms[i])
            raw_curv[i] = val

    # Smooth across connected edges for painterly wear continuity
    for _ in range(smooth_iters):
        nxt = raw_curv.copy()
        for i, v in enumerate(bm.verts):
            acc = raw_curv[i] * 2.0
            w = 2.0
            for e in v.link_edges:
                acc += raw_curv[e.other_vert(v).index]
                w += 1.0
            nxt[i] = acc / w
        raw_curv = nxt

    # Normalize robustly around 0.5 (0.0 = deep concave, 0.5 = flat, 1.0 = sharp convex edge)
    std = float(np.std(raw_curv))
    scale = 0.24 / max(std, 0.05)
    norm_curv = np.clip(0.5 + raw_curv * scale, 0.0, 1.0)
    bm.free()

    if attr_name in mesh.color_attributes:
        mesh.color_attributes.remove(mesh.color_attributes[attr_name])
    col_attr = mesh.color_attributes.new(name=attr_name, type="BYTE_COLOR", domain="POINT")
    rgba = np.ones((n_verts, 4), dtype=np.float32)
    rgba[:, 0] = norm_curv
    rgba[:, 1] = norm_curv
    rgba[:, 2] = norm_curv
    col_attr.data.foreach_set("color", rgba.ravel())
    mesh.update()
    return attr_name


# ============================================================================
# 5. MULTI-LAYER SMART PBR WEATHERING SHADER (CYCLES BLENDER 5.2 NATIVE)
# ============================================================================
def build_smart_pbr_material(
    name: str,
    preset_key: str = "biome5_citadel",
    overrides: dict[str, Any] | None = None,
    obj_height: float = 4.0,
    obj_z_min: float = 0.0,
    curv_attr: str = "SE_Curvature",
) -> bpy.types.Material:
    """Build a 6-layer calibrated Cycles weathering material (Base + Z-Grad + Wear + Patina + AO + Top + BevelNormal)."""
    cfg = dict(BIOME_PRESETS.get(preset_key, BIOME_PRESETS["biome5_citadel"]))
    if overrides:
        cfg.update(overrides)

    mat = bpy.data.materials.new(name=name)
    if not mat.use_nodes:
        mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (1300, 0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (980, 0)
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Shared coordinates & geometry
    texcoord = nodes.new("ShaderNodeTexCoord")
    texcoord.location = (-1350, 200)
    geom = nodes.new("ShaderNodeNewGeometry")
    geom.location = (-1350, -160)

    # Curvature attribute (SE_Curvature)
    attr_curv = nodes.new("ShaderNodeAttribute")
    attr_curv.attribute_name = curv_attr
    attr_curv.location = (-1350, -420)

    # Cycles true Ambient Occlusion
    ao_node = nodes.new("ShaderNodeAmbientOcclusion")
    ao_node.samples = 16
    ao_node.only_local = True
    ao_node.inputs["Distance"].default_value = max(0.35, obj_height * 0.22)
    ao_node.location = (-1350, -640)

    # Multi-scale 3D procedural textures (Object space -> seamless across UV seams!)
    # Anisotropic mineral veining (subtle distorted strata -> eliminates blotchy noise spots!)
    n_macro = nodes.new("ShaderNodeTexNoise")
    n_macro.inputs["Scale"].default_value = cfg["noise_scale"] * 0.65
    n_macro.inputs["Detail"].default_value = 9.0
    n_macro.inputs["Roughness"].default_value = 0.62
    n_macro.inputs["Distortion"].default_value = 1.45
    n_macro.location = (-1050, 380)
    links.new(texcoord.outputs["Object"], n_macro.inputs["Vector"])

    n_micro = nodes.new("ShaderNodeTexNoise")
    n_micro.inputs["Scale"].default_value = cfg["noise_scale"] * 3.4
    n_micro.inputs["Detail"].default_value = 11.0
    n_micro.inputs["Roughness"].default_value = 0.68
    n_micro.inputs["Distortion"].default_value = 0.35
    n_micro.location = (-1050, 120)
    links.new(texcoord.outputs["Object"], n_micro.inputs["Vector"])

    v_chips = nodes.new("ShaderNodeTexVoronoi")
    v_chips.feature = "DISTANCE_TO_EDGE"
    v_chips.inputs["Scale"].default_value = cfg["noise_scale"] * 1.4
    v_chips.location = (-1050, -140)
    links.new(texcoord.outputs["Object"], v_chips.inputs["Vector"])

    # ---- LAYER 1: Base calibrated material + subtle stylized vertical value gradient ----
    mix_base = nodes.new("ShaderNodeMix")
    mix_base.data_type = "RGBA"
    mix_base.inputs["A"].default_value = rgb_lin(cfg["base_color"])
    mix_base.inputs["B"].default_value = rgb_lin(cfg["base_color2"])
    mix_base.location = (-720, 420)
    mr_base = nodes.new("ShaderNodeMapRange")
    mr_base.inputs["From Min"].default_value = 0.42
    mr_base.inputs["From Max"].default_value = 0.72
    mr_base.inputs["To Min"].default_value = 0.0
    mr_base.inputs["To Max"].default_value = 0.65
    mr_base.location = (-880, 420)
    links.new(n_macro.outputs["Fac"], mr_base.inputs["Value"])
    links.new(mr_base.outputs["Result"], mix_base.inputs["Factor"])

    # Stylized vertical Z gradient (0.82 at bottom -> 1.08 at top crown, subtle Roblox-safe pop)
    sep_pos = nodes.new("ShaderNodeSeparateXYZ")
    sep_pos.location = (-1050, 620)
    links.new(geom.outputs["Position"], sep_pos.inputs["Vector"])
    mr_z = nodes.new("ShaderNodeMapRange")
    mr_z.inputs["From Min"].default_value = obj_z_min
    mr_z.inputs["From Max"].default_value = obj_z_min + max(0.5, obj_height)
    mr_z.inputs["To Min"].default_value = 0.82
    mr_z.inputs["To Max"].default_value = 1.10
    mr_z.location = (-860, 620)
    links.new(sep_pos.outputs["Z"], mr_z.inputs["Value"])

    mul_z = nodes.new("ShaderNodeMix")
    mul_z.data_type = "RGBA"
    mul_z.blend_type = "MULTIPLY"
    mul_z.inputs["Factor"].default_value = 0.85
    mul_z.location = (-520, 460)
    links.new(mix_base.outputs["Result"], mul_z.inputs["A"])
    links.new(mr_z.outputs["Result"], mul_z.inputs["B"])

    cur_col = mul_z.outputs["Result"]

    # Base roughness with ±0.14 micro-variation (never flat!)
    mr_rough_base = nodes.new("ShaderNodeMapRange")
    mr_rough_base.inputs["From Min"].default_value = 0.25
    mr_rough_base.inputs["From Max"].default_value = 0.78
    mr_rough_base.inputs["To Min"].default_value = max(0.08, cfg["base_roughness"] - 0.14)
    mr_rough_base.inputs["To Max"].default_value = min(0.95, cfg["base_roughness"] + 0.14)
    mr_rough_base.location = (-520, 180)
    links.new(n_micro.outputs["Fac"], mr_rough_base.inputs["Value"])
    cur_rough = mr_rough_base.outputs["Result"]

    val_metal = nodes.new("ShaderNodeValue")
    val_metal.outputs[0].default_value = cfg["base_metallic"]
    val_metal.location = (-520, -40)
    cur_metal = val_metal.outputs[0]

    # ---- LAYER 2: Patina / Rust / Mineral Vein Patches ----
    mr_pat = nodes.new("ShaderNodeMapRange")
    mr_pat.inputs["From Min"].default_value = 0.56 - cfg["patina_amount"] * 0.28
    mr_pat.inputs["From Max"].default_value = 0.76 - cfg["patina_amount"] * 0.15
    mr_pat.location = (-520, -240)
    links.new(n_micro.outputs["Fac"], mr_pat.inputs["Value"])

    mul_pat = nodes.new("ShaderNodeMath")
    mul_pat.operation = "MULTIPLY"
    mul_pat.inputs[1].default_value = cfg["patina_amount"]
    mul_pat.location = (-340, -240)
    links.new(mr_pat.outputs["Result"], mul_pat.inputs[0])

    mix_pat_col = nodes.new("ShaderNodeMix")
    mix_pat_col.data_type = "RGBA"
    mix_pat_col.inputs["B"].default_value = rgb_lin(cfg["patina_color"])
    mix_pat_col.location = (-140, 440)
    links.new(mul_pat.outputs["Value"], mix_pat_col.inputs["Factor"])
    links.new(cur_col, mix_pat_col.inputs["A"])
    cur_col = mix_pat_col.outputs["Result"]

    mix_pat_r = nodes.new("ShaderNodeMix")
    mix_pat_r.data_type = "FLOAT"
    mix_pat_r.inputs["B"].default_value = cfg["patina_roughness"]
    mix_pat_r.location = (-140, 180)
    links.new(mul_pat.outputs["Value"], mix_pat_r.inputs["Factor"])
    links.new(cur_rough, mix_pat_r.inputs["A"])
    cur_rough = mix_pat_r.outputs["Result"]

    # ---- LAYER 3: Convex Curvature Edge Wear & Scratches ----
    # Convexity (>0.54) modulated by chip noise
    mr_conv = nodes.new("ShaderNodeMapRange")
    mr_conv.inputs["From Min"].default_value = 0.52
    mr_conv.inputs["From Max"].default_value = 0.78
    mr_conv.location = (-860, -420)
    links.new(attr_curv.outputs["Fac"], mr_conv.inputs["Value"])

    mr_chip = nodes.new("ShaderNodeMapRange")
    mr_chip.inputs["From Min"].default_value = 0.25
    mr_chip.inputs["From Max"].default_value = 0.72
    mr_chip.inputs["To Min"].default_value = 0.45
    mr_chip.inputs["To Max"].default_value = 1.0
    mr_chip.location = (-860, -220)
    links.new(n_micro.outputs["Fac"], mr_chip.inputs["Value"])

    mul_wear1 = nodes.new("ShaderNodeMath")
    mul_wear1.operation = "MULTIPLY"
    mul_wear1.location = (-640, -420)
    links.new(mr_conv.outputs["Result"], mul_wear1.inputs[0])
    links.new(mr_chip.outputs["Result"], mul_wear1.inputs[1])

    mul_wear2 = nodes.new("ShaderNodeMath")
    mul_wear2.operation = "MULTIPLY"
    mul_wear2.inputs[1].default_value = cfg["wear_amount"]
    mul_wear2.location = (-440, -420)
    links.new(mul_wear1.outputs["Value"], mul_wear2.inputs[0])

    # Crisp edge mask for metallic transitions (binary-leaning)
    mix_wear_col = nodes.new("ShaderNodeMix")
    mix_wear_col.data_type = "RGBA"
    mix_wear_col.inputs["B"].default_value = rgb_lin(cfg["wear_color"])
    mix_wear_col.location = (120, 440)
    links.new(mul_wear2.outputs["Value"], mix_wear_col.inputs["Factor"])
    links.new(cur_col, mix_wear_col.inputs["A"])
    cur_col = mix_wear_col.outputs["Result"]

    mix_wear_r = nodes.new("ShaderNodeMix")
    mix_wear_r.data_type = "FLOAT"
    mix_wear_r.inputs["B"].default_value = cfg["wear_roughness"]
    mix_wear_r.location = (120, 180)
    links.new(mul_wear2.outputs["Value"], mix_wear_r.inputs["Factor"])
    links.new(cur_rough, mix_wear_r.inputs["A"])
    cur_rough = mix_wear_r.outputs["Result"]

    # Sharpen metallic mask so metallic pixels stay near binary 0 or 1
    mr_m_sharp = nodes.new("ShaderNodeMapRange")
    mr_m_sharp.inputs["From Min"].default_value = 0.28
    mr_m_sharp.inputs["From Max"].default_value = 0.45
    mr_m_sharp.location = (-140, -420)
    links.new(mul_wear2.outputs["Value"], mr_m_sharp.inputs["Value"])

    mix_wear_m = nodes.new("ShaderNodeMix")
    mix_wear_m.data_type = "FLOAT"
    mix_wear_m.inputs["B"].default_value = cfg["wear_metallic"]
    mix_wear_m.location = (120, -40)
    links.new(mr_m_sharp.outputs["Result"], mix_wear_m.inputs["Factor"])
    links.new(cur_metal, mix_wear_m.inputs["A"])
    cur_metal = mix_wear_m.outputs["Result"]

    # ---- LAYER 4: Concave Cycles AO Crevice Grime ----
    inv_ao = nodes.new("ShaderNodeMapRange")
    inv_ao.inputs["From Min"].default_value = 0.22
    inv_ao.inputs["From Max"].default_value = 0.88
    inv_ao.inputs["To Min"].default_value = 1.0
    inv_ao.inputs["To Max"].default_value = 0.0
    inv_ao.location = (-860, -640)
    links.new(ao_node.outputs["AO"], inv_ao.inputs["Value"])

    mr_conc = nodes.new("ShaderNodeMapRange")
    mr_conc.inputs["From Min"].default_value = 0.18
    mr_conc.inputs["From Max"].default_value = 0.47
    mr_conc.inputs["To Min"].default_value = 1.0
    mr_conc.inputs["To Max"].default_value = 0.0
    mr_conc.location = (-860, -820)
    links.new(attr_curv.outputs["Fac"], mr_conc.inputs["Value"])

    max_grime = nodes.new("ShaderNodeMath")
    max_grime.operation = "MAXIMUM"
    max_grime.location = (-600, -680)
    links.new(inv_ao.outputs["Result"], max_grime.inputs[0])
    links.new(mr_conc.outputs["Result"], max_grime.inputs[1])

    mul_grime = nodes.new("ShaderNodeMath")
    mul_grime.operation = "MULTIPLY"
    mul_grime.inputs[1].default_value = cfg["grime_amount"]
    mul_grime.location = (-380, -680)
    links.new(max_grime.outputs["Value"], mul_grime.inputs[0])

    mix_grime_col = nodes.new("ShaderNodeMix")
    mix_grime_col.data_type = "RGBA"
    mix_grime_col.inputs["B"].default_value = rgb_lin(cfg["grime_color"])
    mix_grime_col.location = (380, 440)
    links.new(mul_grime.outputs["Value"], mix_grime_col.inputs["Factor"])
    links.new(cur_col, mix_grime_col.inputs["A"])
    cur_col = mix_grime_col.outputs["Result"]

    mix_grime_r = nodes.new("ShaderNodeMix")
    mix_grime_r.data_type = "FLOAT"
    mix_grime_r.inputs["B"].default_value = 0.92
    mix_grime_r.location = (380, 180)
    links.new(mul_grime.outputs["Value"], mix_grime_r.inputs["Factor"])
    links.new(cur_rough, mix_grime_r.inputs["A"])
    cur_rough = mix_grime_r.outputs["Result"]

    # Grime covers metal -> drops metallic to 0 in dirty crevices
    mix_grime_m = nodes.new("ShaderNodeMix")
    mix_grime_m.data_type = "FLOAT"
    mix_grime_m.inputs["B"].default_value = 0.0
    mix_grime_m.location = (380, -40)
    links.new(mul_grime.outputs["Value"], mix_grime_m.inputs["Factor"])
    links.new(cur_metal, mix_grime_m.inputs["A"])
    cur_metal = mix_grime_m.outputs["Result"]

    # ---- LAYER 5: World +Z Top Deposit (Sand / Moss / Ash / Snow) ----
    sep_n = nodes.new("ShaderNodeSeparateXYZ")
    sep_n.location = (-860, -1040)
    links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])

    mr_top = nodes.new("ShaderNodeMapRange")
    mr_top.inputs["From Min"].default_value = 0.52
    mr_top.inputs["From Max"].default_value = 0.88
    mr_top.location = (-640, -1040)
    links.new(sep_n.outputs["Z"], mr_top.inputs["Value"])

    mul_top1 = nodes.new("ShaderNodeMath")
    mul_top1.operation = "MULTIPLY"
    mul_top1.location = (-440, -1040)
    links.new(mr_top.outputs["Result"], mul_top1.inputs[0])
    links.new(n_macro.outputs["Fac"], mul_top1.inputs[1])

    mul_top2 = nodes.new("ShaderNodeMath")
    mul_top2.operation = "MULTIPLY"
    mul_top2.inputs[1].default_value = cfg["top_amount"] * 1.4
    mul_top2.use_clamp = True
    mul_top2.location = (-240, -1040)
    links.new(mul_top1.outputs["Value"], mul_top2.inputs[0])

    mix_top_col = nodes.new("ShaderNodeMix")
    mix_top_col.data_type = "RGBA"
    mix_top_col.inputs["B"].default_value = rgb_lin(cfg["top_color"])
    mix_top_col.location = (660, 440)
    links.new(mul_top2.outputs["Value"], mix_top_col.inputs["Factor"])
    links.new(cur_col, mix_top_col.inputs["A"])
    cur_col = mix_top_col.outputs["Result"]

    mix_top_r = nodes.new("ShaderNodeMix")
    mix_top_r.data_type = "FLOAT"
    mix_top_r.inputs["B"].default_value = cfg["top_roughness"]
    mix_top_r.location = (660, 180)
    links.new(mul_top2.outputs["Value"], mix_top_r.inputs["Factor"])
    links.new(cur_rough, mix_top_r.inputs["A"])
    cur_rough = mix_top_r.outputs["Result"]

    mix_top_m = nodes.new("ShaderNodeMix")
    mix_top_m.data_type = "FLOAT"
    mix_top_m.inputs["B"].default_value = 0.0
    mix_top_m.location = (660, -40)
    links.new(mul_top2.outputs["Value"], mix_top_m.inputs["Factor"])
    links.new(cur_metal, mix_top_m.inputs["A"])
    cur_metal = mix_top_m.outputs["Result"]

    # ---- LAYER 6: Cycles Bevel Normal + Multi-Scale Micro-Detail Bump ----
    bevel_node = nodes.new("ShaderNodeBevel")
    bevel_node.samples = 4
    bevel_node.inputs["Radius"].default_value = cfg["bevel_radius"]
    bevel_node.location = (120, -440)

    # Combine micro-grain + subtle Voronoi cracks for tactile normal detail
    mr_crack = nodes.new("ShaderNodeMapRange")
    mr_crack.inputs["From Min"].default_value = 0.0
    mr_crack.inputs["From Max"].default_value = 0.08
    mr_crack.inputs["To Min"].default_value = 0.0
    mr_crack.inputs["To Max"].default_value = 1.0
    mr_crack.location = (120, -640)
    links.new(v_chips.outputs["Distance"], mr_crack.inputs["Value"])

    mix_h = nodes.new("ShaderNodeMix")
    mix_h.data_type = "FLOAT"
    mix_h.inputs["Factor"].default_value = 0.28
    mix_h.location = (380, -560)
    links.new(n_micro.outputs["Fac"], mix_h.inputs["A"])
    links.new(mr_crack.outputs["Result"], mix_h.inputs["B"])

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = cfg["bump_strength"]
    bump.inputs["Distance"].default_value = 0.03
    bump.location = (660, -440)
    links.new(mix_h.outputs["Result"], bump.inputs["Height"])
    links.new(bevel_node.outputs["Normal"], bump.inputs["Normal"])

    # Connect final calibrated PBR outputs
    links.new(cur_col, bsdf.inputs["Base Color"])
    links.new(cur_metal, bsdf.inputs["Metallic"])
    links.new(cur_rough, bsdf.inputs["Roughness"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


# ============================================================================
# 6. UCUPAINT 3.0.2 NON-DESTRUCTIVE LAYER STACK (HEADLESS & UI READY)
# ============================================================================
def build_ucupaint_pbr_stack(
    obj: bpy.types.Object,
    mat_name: str,
    preset_key: str = "biome5_citadel",
    bake_res: int = 256,
    samples: int = 8,
    uv_map: str = "UVMap",
) -> dict[str, Any]:
    """Create a live Ucupaint 3.0.2 multi-layer PBR material with GPU-baked AO, Pointiness & Dust."""
    if "ucupaint" not in bpy.context.preferences.addons:
        try:
            bpy.ops.preferences.addon_enable(module="ucupaint")
        except Exception as e:
            return {"ok": False, "error": f"ucupaint unavailable: {e}"}

    cfg = BIOME_PRESETS.get(preset_key, BIOME_PRESETS["biome5_citadel"])
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    mat = bpy.data.materials.new(name=mat_name)
    mat.use_nodes = True
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    obj.active_material_index = 0

    with view3d_override() as has_v3d:
        if not has_v3d:
            return {"ok": False, "error": "No VIEW_3D area for Ucupaint override"}
        bpy.ops.wm.y_quick_ypaint_node_setup(type="BSDF_PRINCIPLED")
        yp = next(
            n.node_tree.yp
            for n in mat.node_tree.nodes
            if n.type == "GROUP"
            and n.node_tree
            and getattr(n.node_tree, "yp", None)
            and n.node_tree.yp.is_ypaint_node
        )
        # 1. Base solid PBR layer
        bpy.ops.wm.y_new_layer(name="01_BaseMaterial", type="COLOR", uv_map=uv_map)
        base_l = yp.layers[yp.active_layer_index]
        # Set layer color via source node
        src_n = mat.node_tree.nodes[yp.id_data.name] if yp.id_data.name in mat.node_tree.nodes else None
        if base_l.source and base_l.source in yp.id_data.nodes:
            sn = yp.id_data.nodes[base_l.source]
            if hasattr(sn, "outputs") and sn.outputs:
                sn.outputs[0].default_value = rgb_lin(cfg["base_color"])

        # 2. Procedural Noise detail layer
        bpy.ops.wm.y_new_layer(name="02_SurfaceGrain", type="NOISE", uv_map=uv_map)

        # 3. GPU-baked Cycles AO Crevice layer
        bpy.ops.wm.y_bake_to_layer(
            name="03_BakedCreviceAO",
            type="AO",
            width=bake_res,
            height=bake_res,
            samples=samples,
            margin=max(8, bake_res // 32),
            uv_map=uv_map,
        )

        # 4. GPU-baked Pointiness Edge Wear layer
        bpy.ops.wm.y_bake_to_layer(
            name="04_BakedEdgeCurvature",
            type="POINTINESS",
            width=bake_res,
            height=bake_res,
            samples=samples,
            margin=max(8, bake_res // 32),
            uv_map=uv_map,
        )

        # 5. GPU-baked Top Dust/Deposit layer
        bpy.ops.wm.y_bake_to_layer(
            name="05_BakedTopDeposit",
            type="DUST",
            width=bake_res,
            height=bake_res,
            samples=samples,
            margin=max(8, bake_res // 32),
            uv_map=uv_map,
        )

        return {
            "ok": True,
            "material": mat.name,
            "channels": [c.name for c in yp.channels],
            "layers": [l.name for l in yp.layers],
        }


# ============================================================================
# 7. CYCLES GPU BAKE -> ROBLOX 4-MAP SURFACEAPPEARANCE + PIXEL SANITY CHECK
# ============================================================================
def _bake_scalar_or_color_channel(
    obj: bpy.types.Object,
    src_mat: bpy.types.Material,
    bsdf: bpy.types.ShaderNodeBsdfPrincipled,
    input_name: str,
    img: bpy.types.Image,
    margin_px: int,
    high_objs: list[bpy.types.Object] | None = None,
    extrusion: float = 0.05,
):
    """Bake any Principled BSDF input (Base Color, Metallic, Roughness) lighting-free via EMIT."""
    nt = src_mat.node_tree
    nodes = nt.nodes
    links = nt.links

    out_node = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
    orig_surf_links = list(out_node.inputs["Surface"].links)
    orig_from = orig_surf_links[0].from_socket if orig_surf_links else None

    emit = nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = 1.0
    inp = bsdf.inputs[input_name]
    if inp.is_linked:
        links.new(inp.links[0].from_socket, emit.inputs["Color"])
    else:
        val = inp.default_value
        if isinstance(val, (int, float)):
            emit.inputs["Color"].default_value = (float(val), float(val), float(val), 1.0)
        else:
            emit.inputs["Color"].default_value = tuple(val)

    links.new(emit.outputs["Emission"], out_node.inputs["Surface"])

    # Target image texture node (must be active & selected in material)
    tex_node = nodes.new("ShaderNodeTexImage")
    tex_node.image = img
    for n in nodes:
        n.select = False
    tex_node.select = True
    nodes.active = tex_node

    bpy.ops.object.select_all(action="DESELECT")
    if high_objs:
        for h in high_objs:
            h.select_set(True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    bpy.ops.object.bake(
        type="EMIT",
        margin=margin_px,
        margin_type="EXTEND",
        use_selected_to_active=bool(high_objs),
        cage_extrusion=extrusion,
        use_clear=True,
    )

    # Restore original shader output cleanly
    nodes.remove(tex_node)
    nodes.remove(emit)
    if orig_from:
        links.new(orig_from, out_node.inputs["Surface"])


def bake_roblox_pbr_set(
    obj: bpy.types.Object,
    out_dir: Path | str,
    prefix: str,
    res: int = 512,
    samples: int = 32,
    margin_px: int = 16,
    high_objs: list[bpy.types.Object] | None = None,
    extrusion: float = 0.05,
    apply_baked_material: bool = True,
) -> dict[str, Any]:
    """Bake 4 Roblox SurfaceAppearance maps (Color, Metalness, Roughness, OpenGL Normal) on GPU."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    device_str = configure_cycles_gpu(samples=samples, prefer_gpu=True)

    # Hide other unrelated objects during bake so AO doesn't pick up stray scene props
    hidden_prev = []
    keep_set = {obj} | set(high_objs or [])
    for o in bpy.data.objects:
        if o not in keep_set and not o.hide_render:
            o.hide_render = True
            hidden_prev.append(o)

    src_mat = obj.data.materials[0]
    nt = src_mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def make_img(suffix: str, is_data: bool) -> bpy.types.Image:
        iname = f"T_{prefix}_{suffix}"
        if iname in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[iname])
        im = bpy.data.images.new(iname, width=res, height=res, alpha=False, float_buffer=False)
        im.colorspace_settings.name = "Non-Color" if is_data else "sRGB"
        return im

    img_col = make_img("Color", False)
    img_met = make_img("Metalness", True)
    img_rgh = make_img("Roughness", True)
    img_nrm = make_img("Normal", True)

    try:
        # 1. ColorMap (sRGB Albedo)
        _bake_scalar_or_color_channel(obj, src_mat, bsdf, "Base Color", img_col, margin_px, high_objs, extrusion)
        # 2. MetalnessMap (Linear Grayscale)
        _bake_scalar_or_color_channel(obj, src_mat, bsdf, "Metallic", img_met, margin_px, high_objs, extrusion)
        # 3. RoughnessMap (Linear Grayscale)
        _bake_scalar_or_color_channel(obj, src_mat, bsdf, "Roughness", img_rgh, margin_px, high_objs, extrusion)

        # 4. NormalMap (OpenGL +X, +Y, +Z Tangent Space)
        tex_n = nt.nodes.new("ShaderNodeTexImage")
        tex_n.image = img_nrm
        for n in nt.nodes:
            n.select = False
        tex_n.select = True
        nt.nodes.active = tex_n

        bpy.ops.object.select_all(action="DESELECT")
        if high_objs:
            for h in high_objs:
                h.select_set(True)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj

        bpy.ops.object.bake(
            type="NORMAL",
            normal_space="TANGENT",
            normal_r="POS_X",
            normal_g="POS_Y",
            normal_b="POS_Z",
            margin=margin_px,
            margin_type="EXTEND",
            use_selected_to_active=bool(high_objs),
            cage_extrusion=extrusion,
            use_clear=True,
        )
        nt.nodes.remove(tex_n)
    finally:
        for o in hidden_prev:
            o.hide_render = False

    # Save PNG files cleanly with correct view transform (Raw / Standard, no Filmic crush!)
    scene = bpy.context.scene
    old_vt = scene.view_settings.view_transform
    scene.view_settings.view_transform = "Standard"
    paths: dict[str, Path] = {}
    for key, im in (("color", img_col), ("metalness", img_met), ("roughness", img_rgh), ("normal", img_nrm)):
        p = out_dir / f"T_{prefix}_{key.capitalize()}.png"
        im.filepath_raw = str(p)
        im.file_format = "PNG"
        im.save()
        paths[key] = p
    scene.view_settings.view_transform = old_vt

    # Automated PBR pixel sanity stats (EL4CTEO pbr-values.md laws)
    def stats_rgb(im: bpy.types.Image) -> np.ndarray:
        arr = np.empty(im.size[0] * im.size[1] * 4, dtype=np.float32)
        im.pixels.foreach_get(arr)
        return arr.reshape(-1, 4)[:, :3]

    c_px = stats_rgb(img_col)
    r_px = stats_rgb(img_rgh)[:, 0]
    m_px = stats_rgb(img_met)[:, 0]
    n_px = stats_rgb(img_nrm)

    # ColorMap stored in sRGB -> convert to 0..255 sRGB luminance
    c_srgb = np.where(c_px <= 0.0031308, c_px * 12.92, 1.055 * np.power(np.clip(c_px, 0.0, 1.0), 1.0 / 2.4) - 0.055)
    c_luma = (0.2126 * c_srgb[:, 0] + 0.7152 * c_srgb[:, 1] + 0.0722 * c_srgb[:, 2]) * 255.0

    pbr_stats = {
        "device": device_str,
        "res": res,
        "albedo_luma_mean_srgb": round(float(np.mean(c_luma)), 1),
        "roughness_mean": round(float(np.mean(r_px)), 3),
        "roughness_std": round(float(np.std(r_px)), 4),
        "metallic_mean": round(float(np.mean(m_px)), 3),
        "normal_blue_mean_255": round(float(np.mean(n_px[:, 2]) * 255.0), 1),
        "sanity_warnings": [],
    }
    if pbr_stats["albedo_luma_mean_srgb"] < 30 or pbr_stats["albedo_luma_mean_srgb"] > 235:
        pbr_stats["sanity_warnings"].append("Albedo mean out of PBR range [30..235]")
    if pbr_stats["roughness_std"] < 0.015:
        pbr_stats["sanity_warnings"].append("Roughness too uniform (std < 0.015)")
    if pbr_stats["normal_blue_mean_255"] < 200.0:
        pbr_stats["sanity_warnings"].append("Normal blue channel < 200 (check tangent space / Non-Color)")

    # Build clean baked Roblox Export Material (disk-backed & packed for .glb)
    if apply_baked_material:
        baked_mat = build_baked_roblox_material(f"M_{prefix}_BakedPBR", paths)
        obj.data.materials.clear()
        obj.data.materials.append(baked_mat)

    return {
        "paths": {k: str(v) for k, v in paths.items()},
        "pbr_stats": pbr_stats,
    }


def build_baked_roblox_material(mat_name: str, map_paths: dict[str, Path]) -> bpy.types.Material:
    """Wire disk-backed PBR maps using glTF-native packed ORM (G=Roughness, B=Metallic) for zero-warning Roblox .glb."""
    # Pack R=255, G=Roughness, B=Metalness into a single ORM PNG alongside the 4 separate PNGs
    r_u8 = _load_png_rgb_u8(map_paths["roughness"])[:, :, 0]
    m_u8 = _load_png_rgb_u8(map_paths["metalness"])[:, :, 0]
    orm_u8 = np.stack([np.full_like(r_u8, 255), r_u8, m_u8], axis=-1)
    orm_path = map_paths["roughness"].with_name(map_paths["roughness"].name.replace("_Roughness.png", "_ORM.png"))
    _write_png_u8(orm_path, orm_u8)

    mat = bpy.data.materials.new(name=mat_name)
    if not mat.use_nodes:
        mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (560, 0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (220, 0)
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    def load_tex(path: Path, cs: str, loc: tuple[int, int]) -> bpy.types.ShaderNodeTexImage:
        im = bpy.data.images.load(str(path), check_existing=False)
        im.colorspace_settings.name = cs
        im.pack()
        t = nodes.new("ShaderNodeTexImage")
        t.image = im
        t.location = loc
        return t

    t_col = load_tex(map_paths["color"], "sRGB", (-340, 300))
    t_orm = load_tex(orm_path, "Non-Color", (-460, 0))
    sep_orm = nodes.new("ShaderNodeSeparateColor")
    sep_orm.location = (-120, 0)
    t_nrm = load_tex(map_paths["normal"], "Non-Color", (-460, -340))

    nrm_node = nodes.new("ShaderNodeNormalMap")
    nrm_node.space = "TANGENT"
    nrm_node.inputs["Strength"].default_value = 1.0
    nrm_node.location = (-100, -340)

    links.new(t_col.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(t_orm.outputs["Color"], sep_orm.inputs["Color"])
    links.new(sep_orm.outputs["Green"], bsdf.inputs["Roughness"])
    links.new(sep_orm.outputs["Blue"], bsdf.inputs["Metallic"])
    links.new(t_nrm.outputs["Color"], nrm_node.inputs["Color"])
    links.new(nrm_node.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


# ============================================================================
# 8. ROBLOX QA GATE + 2x2 LOOK-DEV CONTACT SHEET + GLB EXPORT
# ============================================================================
def qa_check_roblox_asset(obj: bpy.types.Object, pbr_stats: dict[str, Any] | None = None) -> dict[str, Any]:
    """Automated Roblox MeshPart + PBR QA check (<=20k tris, no n-gons, 1 UV in [0,1], applied scale)."""
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
    non_man = sum(1 for e in bm.edges if not e.is_manifold and len(e.link_faces) > 2)
    uv_lay = bm.loops.layers.uv.active
    oob = 0
    if uv_lay:
        for f in bm.faces:
            for l in f.loops:
                u = l[uv_lay].uv
                if u.x < -1e-4 or u.x > 1.0001 or u.y < -1e-4 or u.y > 1.0001:
                    oob += 1
    bm.free()

    errors: list[str] = []
    warnings: list[str] = []
    if tris > 20000:
        errors.append(f"Tris {tris} exceeds Roblox hard cap 20,000")
    elif tris > 14000:
        warnings.append(f"Tris {tris} exceeds Shark Empire soft cap 14,000")
    if ngons > 0:
        errors.append(f"{ngons} n-gons found")
    if non_man > 0:
        errors.append(f"{non_man} non-manifold edges")
    if len(mesh.uv_layers) != 1:
        errors.append(f"Expected 1 UV set, got {len(mesh.uv_layers)}")
    if oob > 0:
        errors.append(f"{oob} UV loops outside [0,1]")
    if any(abs(s - 1.0) > 1e-3 for s in obj.scale):
        errors.append(f"Unapplied scale {tuple(round(s, 3) for s in obj.scale)}")
    if pbr_stats and pbr_stats.get("sanity_warnings"):
        warnings.extend(pbr_stats["sanity_warnings"])

    return {
        "object": obj.name,
        "pass": len(errors) == 0,
        "tris": tris,
        "verts": len(mesh.vertices),
        "ngons": ngons,
        "non_manifold": non_man,
        "uv_sets": len(mesh.uv_layers),
        "uv_oob": oob,
        "errors": errors,
        "warnings": warnings,
        "pbr_stats": pbr_stats or {},
    }


def _load_png_rgb_u8(path: Path) -> np.ndarray:
    im = bpy.data.images.load(str(path), check_existing=False)
    w, h = im.size[0], im.size[1]
    buf = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(buf)
    bpy.data.images.remove(im)
    arr = buf.reshape(h, w, 4)[::-1, :, :3]  # Flip Y so top-left is [0,0]
    return np.clip(arr * 255.0 + 0.5, 0, 255).astype(np.uint8)


def _resize_nn(img: np.ndarray, out_h: int, out_w: int) -> np.ndarray:
    in_h, in_w = img.shape[:2]
    ys = (np.arange(out_h) * in_h // out_h).clip(0, in_h - 1)
    xs = (np.arange(out_w) * in_w // out_w).clip(0, in_w - 1)
    return img[np.ix_(ys, xs)]


def _write_png_u8(path: Path, rgb: np.ndarray):
    import struct, zlib
    h, w, _ = rgb.shape
    raw = b"".join(b"\x00" + rgb[y].tobytes() for y in range(h))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack("!IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    path.write_bytes(png)


def render_pbr_lookdev_sheet(
    objects: list[bpy.types.Object],
    map_paths: dict[str, Path],
    out_png: Path | str,
    tile_size: int = 512,
) -> Path:
    """Render a 2x2 Khronos PBR Neutral Look-Dev Contact Sheet:
    [TL: Hero 3/4 Beauty]  [TR: Close-Up / Rear Beauty]
    [BL: Clay + AO Check]  [BR: 4-Tile Baked Maps (Color/Rough/Metal/Normal)]
    """
    out_png = Path(out_png)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir = out_png.parent / "_lookdev_tmp"
    tmp_dir.mkdir(exist_ok=True)

    # Bounding sphere of target objects
    pts = [o.matrix_world @ Vector(c) for o in objects for c in o.bound_box]
    bmin = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    bmax = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    center = (bmin + bmax) * 0.5
    radius = max(0.5, (bmax - bmin).length * 0.5)

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = tile_size
    scene.render.resolution_y = tile_size
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    try:
        scene.view_settings.view_transform = "Khronos PBR Neutral"
    except Exception:
        scene.view_settings.view_transform = "AgX"

    # Neutral dark-ocean look-dev backdrop world
    world = bpy.data.worlds.new("SE_LookdevWorld")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.045, 0.065, 0.095, 1.0)
        bg.inputs["Strength"].default_value = 0.85
    old_world = scene.world
    scene.world = world

    # 3-Point Studio Rig scaled to object radius
    ld_objs = []
    cam_data = bpy.data.cameras.new("SE_LookdevCam")
    cam_data.lens = 55.0
    cam = bpy.data.objects.new("SE_LookdevCam", cam_data)
    scene.collection.objects.link(cam)
    ld_objs.append(cam)
    scene.camera = cam

    def add_area(name: str, pos: Vector, energy: float, color: tuple[float, float, float], size: float):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy * (radius * radius)
        ld.color = color
        ld.size = size * radius
        lo = bpy.data.objects.new(name, ld)
        lo.location = center + pos * radius
        lo.rotation_euler = (center - lo.location).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(lo)
        ld_objs.append(lo)

    add_area("Key", Vector((2.2, -2.4, 2.2)), 110.0, (1.0, 0.96, 0.90), 2.2)
    add_area("Fill", Vector((-2.6, -1.8, 1.0)), 42.0, (0.68, 0.84, 1.0), 3.0)
    add_area("Rim", Vector((-1.0, 2.8, 2.0)), 95.0, (0.76, 0.92, 1.0), 2.0)

    def shoot(name: str, offset_dir: Vector, dist_mult: float, look_pt: Vector) -> np.ndarray:
        cam.location = look_pt + offset_dir.normalized() * (radius * dist_mult)
        cam.rotation_euler = (look_pt - cam.location).to_track_quat("-Z", "Y").to_euler()
        fp = tmp_dir / f"{name}.png"
        scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
        return _load_png_rgb_u8(fp)

    # Tile 1: Hero 3/4 Beauty
    t1 = shoot("hero_34", Vector((1.15, -1.35, 0.52)), 2.55, center)
    # Tile 2: Close-Up Detail / Opposite 3/4
    upper_center = center + Vector((0.0, 0.0, radius * 0.22))
    t2 = shoot("closeup", Vector((-1.05, -1.25, 0.42)), 1.65, upper_center)

    # Tile 3: Neutral Clay Silhouette Check (0% texture/VFX readability gate!)
    clay = bpy.data.materials.new("SE_ClayCheck")
    clay.use_nodes = True
    c_bsdf = clay.node_tree.nodes.get("Principled BSDF")
    if c_bsdf:
        c_bsdf.inputs["Base Color"].default_value = (0.48, 0.50, 0.54, 1.0)
        c_bsdf.inputs["Roughness"].default_value = 0.55
    saved_mats = [(o, list(o.data.materials)) for o in objects]
    for o in objects:
        o.data.materials.clear()
        o.data.materials.append(clay)
    t3 = shoot("clay", Vector((1.15, -1.35, 0.52)), 2.55, center)
    for o, ms in saved_mats:
        o.data.materials.clear()
        for m in ms:
            o.data.materials.append(m)
    bpy.data.materials.remove(clay)

    # Tile 4: 4-Map Baked Texture Grid (TL=Color, TR=Roughness, BL=Metalness, BR=Normal)
    half = tile_size // 2
    t4 = np.zeros((tile_size, tile_size, 3), dtype=np.uint8)
    for (r0, c0), key in (((0, 0), "color"), ((0, half), "roughness"), ((half, 0), "metalness"), ((half, half), "normal")):
        if key in map_paths and Path(map_paths[key]).exists():
            m_img = _resize_nn(_load_png_rgb_u8(Path(map_paths[key])), half, half)
            t4[r0 : r0 + half, c0 : c0 + half] = m_img

    # Assemble 2x2 contact sheet with 4px dark divider borders
    pad = 4
    W = tile_size * 2 + pad
    H = tile_size * 2 + pad
    sheet = np.full((H, W, 3), 18, dtype=np.uint8)
    sheet[0:tile_size, 0:tile_size] = t1
    sheet[0:tile_size, tile_size + pad : W] = t2
    sheet[tile_size + pad : H, 0:tile_size] = t3
    sheet[tile_size + pad : H, tile_size + pad : W] = t4
    _write_png_u8(out_png, sheet)

    # Cleanup lookdev rig
    scene.world = old_world
    bpy.data.worlds.remove(world)
    for o in ld_objs:
        bpy.data.objects.remove(o, do_unlink=True)
    for f in tmp_dir.glob("*.png"):
        f.unlink(missing_ok=True)
    try:
        tmp_dir.rmdir()
    except OSError:
        pass
    return out_png


def export_roblox_glb(objects: list[bpy.types.Object], out_glb: Path | str) -> Path:
    """Export selected MeshParts to a Roblox-ready glTF .glb with embedded 4-map PBR textures."""
    out_glb = Path(out_glb)
    out_glb.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(
        filepath=str(out_glb),
        export_format="GLB",
        use_selection=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
        export_yup=True,
        export_apply=True,
    )
    return out_glb


# ============================================================================
# 9. BUILT-IN HIGH-DETAIL NON-LOWPOLY DEMO BUILDER (CLI --demo)
# ============================================================================
def _build_demo_citadel_pillar(name: str = "SM_CitadelHeroPillar") -> bpy.types.Object:
    """Build a sculpted non-lowpoly Sunken Citadel Temple Pillar (~4,200 tris, beveled flutes & carved bands)."""
    bm = bmesh.new()

    def add_lathe_profile(profile: list[tuple[float, float]], segs: int = 32, flute_amp: float = 0.0, flute_n: int = 12):
        rings = []
        for r, z in profile:
            ring = []
            for i in range(segs):
                th = (2.0 * math.pi * i) / segs
                fl = flute_amp * math.cos(flute_n * th) if flute_amp > 0.0 else 0.0
                rad = max(0.05, r + fl)
                ring.append(bm.verts.new((rad * math.cos(th), rad * math.sin(th), z)))
            rings.append(ring)
        for j in range(len(rings) - 1):
            a, b = rings[j], rings[j + 1]
            for i in range(segs):
                ni = (i + 1) % segs
                bm.faces.new((a[i], a[ni], b[ni], b[i]))
        # Cap bottom & top cleanly (watertight!)
        c_bot = bm.verts.new((0.0, 0.0, profile[0][1]))
        c_top = bm.verts.new((0.0, 0.0, profile[-1][1]))
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((rings[0][ni], rings[0][i], c_bot))
            bm.faces.new((rings[-1][i], rings[-1][ni], c_top))

    # 1. Stepped octagonal chamfered plinth (grounded at Z=0)
    add_lathe_profile(
        [
            (1.42, 0.00), (1.42, 0.22), (1.34, 0.28),
            (1.18, 0.28), (1.18, 0.56), (1.08, 0.64),
            (0.96, 0.68), (0.92, 0.80),
        ],
        segs=16,
    )
    # 2. Fluted monumental temple shaft (high-seg smooth ribs, zero lowpoly faceting!)
    add_lathe_profile(
        [
            (0.84, 0.78), (0.88, 0.92), (0.82, 1.05),
            (0.80, 1.65), (0.78, 2.35), (0.75, 3.05),
            (0.73, 3.65), (0.78, 3.82), (0.84, 3.92),
        ],
        segs=48,
        flute_amp=0.055,
        flute_n=12,
    )
    # 3. Sculpted capital crown + beveled cornice slab
    add_lathe_profile(
        [
            (0.76, 3.88), (0.94, 4.02), (1.14, 4.18),
            (1.22, 4.30), (1.28, 4.36), (1.28, 4.58),
            (1.18, 4.66), (0.92, 4.66), (0.72, 4.78),
        ],
        segs=24,
    )

    # 4. 4 Sculpted Sun-Compass Rhombus Medallion Bosses around upper collar + 4 diagonal buttress ribs
    for k in range(4):
        ang = k * (math.pi * 0.5)
        ca, sa = math.cos(ang), math.sin(ang)
        # Beveled rhombus rune crest at Z=3.45
        mat_r = Matrix.Translation((ca * 0.80, sa * 0.80, 3.35)) @ Matrix.Rotation(ang, 4, "Z")
        pts = [
            Vector((0.0, 0.0, 0.34)), Vector((0.0, 0.22, 0.0)),
            Vector((0.0, 0.0, -0.34)), Vector((0.0, -0.22, 0.0)),
        ]
        back = [bm.verts.new(mat_r @ (p + Vector((-0.08, 0.0, 0.0)))) for p in pts]
        mid = [bm.verts.new(mat_r @ (p * 0.86 + Vector((0.08, 0.0, 0.0)))) for p in pts]
        front = [bm.verts.new(mat_r @ (p * 0.55 + Vector((0.15, 0.0, 0.0)))) for p in pts]
        for i in range(4):
            ni = (i + 1) % 4
            bm.faces.new((back[i], back[ni], mid[ni], mid[i]))
            bm.faces.new((mid[i], mid[ni], front[ni], front[i]))
        bm.faces.new(front)
        bm.faces.new(list(reversed(back)))

        # Diagonal architectural buttress fin at base (angle + 45 deg)
        bang = ang + math.pi * 0.25
        mat_b = Matrix.Translation((math.cos(bang) * 0.96, math.sin(bang) * 0.96, 0.72)) @ Matrix.Rotation(bang, 4, "Z")
        bmesh.ops.create_cube(
            bm,
            size=1.0,
            matrix=mat_b @ Matrix.Diagonal((0.42, 0.24, 1.15, 1.0)),
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def run_demo(biome: str, res: int, out_dir: Path):
    """End-to-end live verification proof: Non-Lowpoly Pillar + Cycles GPU Bake + Ucupaint .blend + Lookdev + GLB."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Build sculpted non-lowpoly hero pillar
    pillar = _build_demo_citadel_pillar("SM_DemoCitadelPillar")
    mesh_info = prepare_non_lowpoly_mesh(pillar, bevel_width=0.0, edge_split_deg=38.0, triangulate=True)
    uv_info = smart_uv_unwrap(pillar, res=res, island_margin=0.02)
    curv_attr = compute_mesh_curvature(pillar)

    # 2. Build calibrated 6-layer Cycles weathering material & bake on CUDA GPU
    z_vals = [v.co.z for v in pillar.data.vertices]
    mat = build_smart_pbr_material(
        f"M_{biome}_Smart",
        preset_key=biome,
        obj_height=max(z_vals) - min(z_vals),
        obj_z_min=min(z_vals),
        curv_attr=curv_attr,
    )
    pillar.data.materials.append(mat)

    bake_info = bake_roblox_pbr_set(
        pillar,
        out_dir=out_dir / "textures",
        prefix=f"Demo_{biome}",
        res=res,
        samples=24,
        margin_px=16,
        apply_baked_material=True,
    )

    # 3. Roblox Automated QA Gate
    qa = qa_check_roblox_asset(pillar, pbr_stats=bake_info["pbr_stats"])

    # 4. Export Roblox .glb (with embedded 4-map PBR SurfaceAppearance!)
    glb_path = export_roblox_glb([pillar], out_dir / f"Demo_{biome}.glb")

    # 5. Render 2x2 Khronos PBR Neutral Look-Dev Contact Sheet
    sheet_path = render_pbr_lookdev_sheet(
        [pillar],
        map_paths={k: Path(v) for k, v in bake_info["paths"].items()},
        out_png=out_dir / f"Demo_{biome}_Lookdev_ContactSheet.png",
        tile_size=512,
    )

    # 6. Also build an editable Ucupaint 3.0.2 layered duplicate & save .blend!
    ucu_copy = pillar.copy()
    ucu_copy.data = pillar.data.copy()
    ucu_copy.name = "SM_DemoUcupaintEditable"
    ucu_copy.location.x = 4.0
    bpy.context.scene.collection.objects.link(ucu_copy)
    ucu_info = build_ucupaint_pbr_stack(ucu_copy, f"M_{biome}_Ucupaint", preset_key=biome, bake_res=256, samples=8)
    blend_path = out_dir / f"Demo_{biome}_UcupaintEditable.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    report = {
        "biome": biome,
        "mesh": mesh_info,
        "uv": uv_info,
        "bake": bake_info,
        "qa": qa,
        "ucupaint": ucu_info,
        "glb": str(glb_path),
        "glb_bytes": glb_path.stat().st_size,
        "lookdev_sheet": str(sheet_path),
        "editable_blend": str(blend_path),
    }
    (out_dir / f"Demo_{biome}_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("SE_PBR_KIT_DEMO_OK:", json.dumps({
        "pass": qa["pass"],
        "tris": qa["tris"],
        "device": bake_info["pbr_stats"]["device"],
        "albedo_luma": bake_info["pbr_stats"]["albedo_luma_mean_srgb"],
        "rough_std": bake_info["pbr_stats"]["roughness_std"],
        "nrm_blue": bake_info["pbr_stats"]["normal_blue_mean_255"],
        "texel_px_stud": uv_info["texel_density_px_per_stud"],
        "glb_kb": round(glb_path.stat().st_size / 1024, 1),
        "ucupaint_layers": ucu_info.get("layers", []),
        "warnings": qa["warnings"],
        "errors": qa["errors"],
    }))


def _parse_cli():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description="Shark Empire High-Detail PBR + Ucupaint + Map Kit")
    p.add_argument("--demo", action="store_true", help="Run full end-to-end GPU bake + Ucupaint + Lookdev proof")
    p.add_argument("--biome", default="biome5_citadel", choices=sorted(BIOME_PRESETS.keys()))
    p.add_argument("--res", type=int, default=512)
    p.add_argument("--out", default=r"assets/inbox/_pbr_kit_demo")
    return p.parse_args(argv)


if __name__ == "__main__":
    args = _parse_cli()
    if args.demo:
        run_demo(args.biome, args.res, Path(args.out))
