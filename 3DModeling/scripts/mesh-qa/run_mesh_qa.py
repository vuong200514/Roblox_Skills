"""Measured Quality Gate for Shark Empire 3D Assets (0CE4NS mesh-qa + SyphoDev finish_creature + roblox-brain).

Runs headless inside Blender:
    D:\Blender\blender.exe -b --python D:\SharkEmpire\.agents\skills\mesh-qa\scripts\run_mesh_qa.py -- \
        --glb <model.glb> --outdir <qa_dir> --budget 10000

Measures and writes `qa_report.json`, `qa_summary.md`, `magenta_backface_26views.png` (flat unlit with
every visible back-face painted bright #FF00FF magenta — exactly what Roblox back-face culling turns
see-through!), and `ingame_3angles.png` (usual 28-stud / carry 10-stud / reveal 8-stud shots alongside
a 5-stud Roblox reference avatar block).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

V = Vector


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--glb", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--budget", type=int, default=10000)
    ap.add_argument("--tile", type=int, default=256)
    return ap.parse_args(argv)


def load_glb(glb_path: Path) -> list[bpy.types.Object]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    if meshes:
        bpy.context.view_layer.objects.active = meshes[0]
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return meshes


def analyze_topology(meshes: list[bpy.types.Object], budget: int) -> dict:
    """Welded topology, symmetry p95, bbox vs centroid, floaters, non-manifold, slivers, per-piece breakdown."""
    all_verts = []
    per_piece = []
    total_tris = 0
    total_nonmanifold = 0
    total_open_edges = 0
    sliver_area = 0.0
    total_area = 0.0
    inverted_faces = 0
    total_faces = 0

    for obj in meshes:
        me = obj.data
        me.calc_loop_triangles()
        tris = len(me.loop_triangles)
        total_tris += tris

        bm = bmesh.new()
        bm.from_mesh(me)
        bm.transform(obj.matrix_world)
        # Measure size for weld threshold (1e-5 * size)
        xs = [v.co.x for v in bm.verts]
        ys = [v.co.y for v in bm.verts]
        zs = [v.co.z for v in bm.verts]
        if not xs:
            bm.free()
            continue
        all_verts.extend(v.co.copy() for v in bm.verts)
        sz = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs), 1e-3)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=max(1e-5 * sz, 1e-5))
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()

        open_e = sum(1 for e in bm.edges if len(e.link_faces) == 1)
        nonm_e = sum(1 for e in bm.edges if len(e.link_faces) > 2)
        total_open_edges += open_e
        total_nonmanifold += nonm_e

        # Sliver check (< 3 deg) & area
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        for f in bm.faces:
            a = f.calc_area()
            total_area += a
            total_faces += 1
            if a > 1e-10:
                vs = [v.co for v in f.verts]
                e0 = (vs[1] - vs[0]).normalized()
                e1 = (vs[2] - vs[1]).normalized()
                e2 = (vs[0] - vs[2]).normalized()
                ang0 = math.degrees(math.acos(max(-1.0, min(1.0, (-e2).dot(e0)))))
                ang1 = math.degrees(math.acos(max(-1.0, min(1.0, (-e0).dot(e1)))))
                ang2 = math.degrees(math.acos(max(-1.0, min(1.0, (-e1).dot(e2)))))
                if min(ang0, ang1, ang2) < 3.0:
                    sliver_area += a

        per_piece.append({
            "name": obj.name,
            "tris": tris,
            "open_edges": open_e,
            "nonmanifold_edges": nonm_e,
        })
        bm.free()

    # Global bounding box, centroid drift (SyphoDev finish_creature metric), and X-symmetry p95%
    xs = [v.x for v in all_verts]
    ys = [v.y for v in all_verts]
    zs = [v.z for v in all_verts]
    bbox_min = V((min(xs), min(ys), min(zs)))
    bbox_max = V((max(xs), max(ys), max(zs)))
    dims = bbox_max - bbox_min
    size_max = max(dims.x, dims.y, dims.z, 1e-4)
    bbox_center = (bbox_min + bbox_max) * 0.5
    centroid = sum(all_verts, V((0, 0, 0))) / max(1, len(all_verts))
    centroid_drift = centroid - bbox_center

    # Symmetry p95 across X = bbox_center.x
    kd = KDTree(len(all_verts))
    for i, v in enumerate(all_verts):
        kd.insert(v, i)
    kd.balance()
    dists = []
    step = max(1, len(all_verts) // 4000)
    for i in range(0, len(all_verts), step):
        v = all_verts[i]
        mv = V((2.0 * bbox_center.x - v.x, v.y, v.z))
        _, _, d = kd.find(mv)
        dists.append(d / size_max * 100.0)
    sym_p95_pct = float(np.percentile(dists, 95)) if dists else 0.0

    # Check connected piece distance (simple floater check: piece bbox gap > 1.5% size from any other piece)
    p_boxes = []
    for obj in meshes:
        ws = [obj.matrix_world @ V(c) for c in obj.bound_box]
        p_boxes.append((
            obj.name,
            V((min(p.x for p in ws), min(p.y for p in ws), min(p.z for p in ws))),
            V((max(p.x for p in ws), max(p.y for p in ws), max(p.z for p in ws))),
        ))
    floaters = []
    for i, (nm, bmin, bmax) in enumerate(p_boxes):
        best_gap = 1e9
        for j, (_, omin, omax) in enumerate(p_boxes):
            if i == j:
                continue
            dx = max(0.0, bmin.x - omax.x, omin.x - bmax.x)
            dy = max(0.0, bmin.y - omax.y, omin.y - bmax.y)
            dz = max(0.0, bmin.z - omax.z, omin.z - bmax.z)
            gap = math.sqrt(dx * dx + dy * dy + dz * dz)
            if gap < best_gap:
                best_gap = gap
        if len(p_boxes) > 1 and (best_gap / size_max) > 0.015:
            floaters.append({"piece": nm, "gap_pct": round(best_gap / size_max * 100.0, 2)})

    sliver_pct = (sliver_area / max(total_area, 1e-8)) * 100.0
    max_piece = max((p["tris"] for p in per_piece), default=0)

    return {
        "total_pieces": len(per_piece),
        "total_tris": total_tris,
        "max_piece_tris": max_piece,
        "budget_tris": budget,
        "budget_pass": total_tris <= budget and max_piece <= 20000,
        "dims_blender_xyz": [round(dims.x, 3), round(dims.y, 3), round(dims.z, 3)],
        "bbox_center": [round(bbox_center.x, 3), round(bbox_center.y, 3), round(bbox_center.z, 3)],
        "centroid_drift": [round(centroid_drift.x, 3), round(centroid_drift.y, 3), round(centroid_drift.z, 3)],
        "open_edges": total_open_edges,
        "nonmanifold_edges": total_nonmanifold,
        "sliver_area_pct": round(sliver_pct, 3),
        "symmetry_p95_pct": round(sym_p95_pct, 4),
        "floaters": floaters,
        "per_piece_top5": sorted(per_piece, key=lambda x: x["tris"], reverse=True)[:5],
    }


def apply_flat_magenta_backface_shaders(meshes: list[bpy.types.Object]):
    """Replace materials with flat unlit base color on FRONT faces and #FF00FF MAGENTA on BACK faces!"""
    seen = set()
    for obj in meshes:
        for mat in obj.data.materials:
            if not mat or mat.name in seen:
                continue
            seen.add(mat.name)
            base_col = (0.5, 0.5, 0.5, 1.0)
            if mat.use_nodes and mat.node_tree:
                for n in mat.node_tree.nodes:
                    if n.type == "BSDF_PRINCIPLED":
                        base_col = tuple(n.inputs["Base Color"].default_value)
                        break
            mat.use_nodes = True
            nt = mat.node_tree
            nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            geom = nt.nodes.new("ShaderNodeNewGeometry")
            em_front = nt.nodes.new("ShaderNodeEmission")
            em_front.inputs["Color"].default_value = base_col
            em_front.inputs["Strength"].default_value = 1.0
            em_back = nt.nodes.new("ShaderNodeEmission")
            em_back.inputs["Color"].default_value = (1.0, 0.0, 1.0, 1.0)  # BRIGHT MAGENTA = Roblox see-through!
            em_back.inputs["Strength"].default_value = 1.0
            mix = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(geom.outputs["Backfacing"], mix.inputs["Fac"])
            nt.links.new(em_front.outputs["Emission"], mix.inputs[1])
            nt.links.new(em_back.outputs["Emission"], mix.inputs[2])
            nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])


def _load_rgba_np(path: Path) -> np.ndarray:
    img = bpy.data.images.load(str(path))
    w, h = img.size[0], img.size[1]
    arr = np.array(img.pixels[:], dtype=np.float32).reshape((h, w, 4))
    bpy.data.images.remove(img)
    return arr


def _save_rgba_np(arr: np.ndarray, path: Path) -> None:
    h, w, _ = arr.shape
    img = bpy.data.images.new("_qa_out", width=w, height=h, alpha=True)
    img.pixels.foreach_set(arr.astype(np.float32).ravel())
    img.filepath_raw = str(path)
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def render_magenta_26views(meshes: list[bpy.types.Object], outdir: Path, tile: int) -> dict:
    """Render 26 orthographic views (all faces, corners, edges — top & underside included!) and count magenta pixels."""
    ws = [o.matrix_world @ V(c) for o in meshes for c in o.bound_box]
    bmin = V((min(p.x for p in ws), min(p.y for p in ws), min(p.z for p in ws)))
    bmax = V((max(p.x for p in ws), max(p.y for p in ws), max(p.z for p in ws)))
    center = (bmin + bmax) * 0.5
    radius = (bmax - bmin).length * 0.52

    apply_flat_magenta_backface_shaders(meshes)

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = tile
    scene.render.resolution_y = tile
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("QAWorld")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.08, 0.10, 0.14, 1.0)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

    cam_data = bpy.data.cameras.new("QACam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = radius * 2.15
    cam_data.clip_end = radius * 20.0
    cam_obj = bpy.data.objects.new("QACam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    dirs = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if dx == 0 and dy == 0 and dz == 0:
                    continue
                dirs.append(V((dx, dy, dz)).normalized())

    cols, rows = 6, 5
    sheet = np.zeros((rows * tile, cols * tile, 4), dtype=np.float32)
    sheet[:, :, 0:3] = (0.07, 0.09, 0.12)
    sheet[:, :, 3] = 1.0
    max_magenta_px = 0
    views_with_magenta = 0
    tmp_png = outdir / "_tmp_qa_view.png"

    for idx, d in enumerate(dirs):
        cam_obj.location = center + d * (radius * 4.0)
        up = "Y" if abs(d.z) > 0.92 else "Z"
        cam_obj.rotation_euler = (-d).to_track_quat("-Z", up).to_euler()
        scene.render.filepath = str(tmp_png)
        bpy.ops.render.render(write_still=True)
        arr = _load_rgba_np(tmp_png)
        # Detect bright magenta (#FF00FF): high R, low G, high B
        mag_mask = (arr[:, :, 0] > 0.78) & (arr[:, :, 1] < 0.18) & (arr[:, :, 2] > 0.78)
        mag_px = int(mag_mask.sum())
        if mag_px >= 6:
            views_with_magenta += 1
        if mag_px > max_magenta_px:
            max_magenta_px = mag_px
        r_i, c_i = divmod(idx, cols)
        y0 = (rows - 1 - r_i) * tile
        x0 = c_i * tile
        sheet[y0:y0 + tile, x0:x0 + tile, :] = arr

    if tmp_png.exists():
        tmp_png.unlink()
    sheet_path = outdir / "magenta_backface_26views.png"
    _save_rgba_np(sheet, sheet_path)
    return {
        "views_checked": len(dirs),
        "views_with_magenta_ge6px": views_with_magenta,
        "max_magenta_px": max_magenta_px,
        "see_through_pass": views_with_magenta == 0,
        "sheet": str(sheet_path),
    }


def render_ingame_3angles(glb_path: Path, outdir: Path) -> str:
    """0CE4NS mesh-qa §4b: Usual (28 studs, 27 deg down), Carry/Follow (10 studs), Reveal (8 studs) + 5-stud Roblox avatar block!"""
    meshes = load_glb(glb_path)
    ws = [o.matrix_world @ V(c) for o in meshes for c in o.bound_box]
    bmin = V((min(p.x for p in ws), min(p.y for p in ws), min(p.z for p in ws)))
    bmax = V((max(p.x for p in ws), max(p.y for p in ws), max(p.z for p in ws)))
    center = (bmin + bmax) * 0.5
    dims = bmax - bmin

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bmax.x + 3.2, center.y, bmin.z + 2.5))
    av = bpy.context.active_object
    av.name = "RobloxAvatar5StudRef"
    av.scale = (2.0, 1.0, 5.0)
    av_mat = bpy.data.materials.new("AvatarRefMat")
    av_mat.use_nodes = True
    av_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.58, 0.62, 1.0)
    av.data.materials.append(av_mat)

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 640
    scene.render.resolution_y = 480
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    scene.world = bpy.data.worlds.new("OceanDayWorld")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.14, 0.28, 0.44, 1.0)
    bg.inputs["Strength"].default_value = 1.35

    for lname, loc, energy in [
        ("SunKey", center + V((18.0, -22.0, 26.0)), 4.5),
        ("OceanFill", center + V((-20.0, -10.0, 10.0)), 2.0),
        ("RimBack", center + V((0.0, 24.0, 14.0)), 2.5),
    ]:
        ldata = bpy.data.lights.new(lname, type="SUN" if lname == "SunKey" else "AREA")
        ldata.energy = energy if lname == "SunKey" else energy * 180.0
        lobj = bpy.data.objects.new(lname, ldata)
        lobj.location = loc
        lobj.rotation_euler = (center - loc).normalized().to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(lobj)

    cam_data = bpy.data.cameras.new("GameCam")
    cam_data.lens = 35.0
    cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new("GameCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    sc = max(1.0, max(dims.x, dims.y, dims.z) / 14.0)
    shots = [
        ("Usual_28studs", center + V((18.0 * sc, -24.0 * sc, 15.0 * sc))),
        ("Follow_Rear",   center + V((8.0 * sc,   20.0 * sc, 10.0 * sc))),
        ("Reveal_Hero",   center + V((12.0 * sc, -15.0 * sc,  4.0 * sc))),
    ]
    strip = np.zeros((480, 640 * 3, 4), dtype=np.float32)
    tmp_p = outdir / "_tmp_game_shot.png"
    for i, (_, loc) in enumerate(shots):
        cam_obj.location = loc
        cam_obj.rotation_euler = (center - loc).normalized().to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(tmp_p)
        bpy.ops.render.render(write_still=True)
        strip[:, i * 640:(i + 1) * 640, :] = _load_rgba_np(tmp_p)
    if tmp_p.exists():
        tmp_p.unlink()
    out_png = outdir / "ingame_3angles.png"
    _save_rgba_np(strip, out_png)
    return str(out_png)


def main():
    args = parse_args()
    glb = Path(args.glb).resolve()
    outdir = Path(args.outdir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)

    meshes = load_glb(glb)
    topo = analyze_topology(meshes, args.budget)
    mag = render_magenta_26views(meshes, outdir, args.tile)
    game_png = render_ingame_3angles(glb, outdir)

    verdict_budget = "PASS" if topo["budget_pass"] else "FAIL"
    verdict_holes = "PASS" if mag["see_through_pass"] else "FAIL"
    verdict_sym = "PASS" if topo["symmetry_p95_pct"] < 0.5 else "WARN"
    verdict_float = "PASS" if len(topo["floaters"]) == 0 else "WARN"
    verdict_sliver = "PASS" if topo["sliver_area_pct"] < 2.0 else "WARN"
    overall = "PASS" if (verdict_budget == "PASS" and verdict_holes == "PASS") else "FAIL"

    report = {
        "glb": str(glb),
        "overall": overall,
        "verdicts": {
            "triangles": verdict_budget,
            "see_through_magenta": verdict_holes,
            "symmetry_p95": verdict_sym,
            "floaters": verdict_float,
            "slivers": verdict_sliver,
        },
        "topology": topo,
        "magenta_26views": mag,
        "ingame_3angles": game_png,
    }
    (outdir / "qa_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    md = f"""# mesh-qa Measured Report — `{glb.name}`

**OVERALL VERDICT:** **{overall}**

| Check | Measured | Threshold | Verdict |
|---|---|---|---|
| Triangles (total / max piece) | {topo['total_tris']} / {topo['max_piece_tris']} | <= {topo['budget_tris']} / <= 20000 | **{verdict_budget}** |
| See-through backfaces (26 views) | {mag['views_with_magenta_ge6px']} views ({mag['max_magenta_px']} max px) | 0 views >= 6px | **{verdict_holes}** |
| Symmetry p95% | {topo['symmetry_p95_pct']}% | < 0.5% | **{verdict_sym}** |
| Detached piece floaters | {len(topo['floaters'])} | 0 | **{verdict_float}** |
| Sliver faces (<3 deg) | {topo['sliver_area_pct']}% area | < 2.0% | **{verdict_sliver}** |
| Open edges / Non-manifold | {topo['open_edges']} / {topo['nonmanifold_edges']} | info | INFO |
| BBox dims (Blender XYZ) | {topo['dims_blender_xyz']} | - | INFO |
| Centroid drift from BBox center | {topo['centroid_drift']} | - | INFO |
"""
    (outdir / "qa_summary.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
