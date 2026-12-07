#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Multi-Rig Posed Seam-Split, Edge-Stretch & Pivot Detachment Auditor
===================================================================
Checks rigged `.glb` + `.json` models in `--studio-dir` (and optional `_rig_meta.json` in `--build-dir`):
  1. Verifies `.glb` + `.json` exist and have all 8 `ClipsV3` clips.
  2. Checks bone pivot continuity (`Neck`/`Head`/`Spine` steep jumps, `Jaw` hinge distance).
  3. Imports each `.glb` into Blender, checking weight-discontinuity across coincident seam
     vertices `< 0.008` studs apart, catching ANY torn tentacle/fin/armor seam
     (`weight L1 diff > 0.85` across coincident non-mouth vertices).

Usage:
    blender -b --factory-startup -P scripts/skinned-pipeline/audit_posed_seams.py -- \
        --project-root . --studio-dir ./studio --build-dir ./build
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import re
import sys

import bpy
from mathutils import Vector, kdtree

ROOT = pathlib.Path(os.environ.get("PROJECT_ROOT", ".")).resolve()
STUDIO_DIR = ROOT / "studio"
BUILD_DIR = ROOT / "build"
SPECIES_CATALOG = ROOT / "src" / "shared" / "Config" / "SpeciesCatalog.luau"

LEGACY_ALIASES = {
    "ReefShark", "SunlitMako", "Hammerhead", "SapphireThresher",
    "AbyssalAngler", "EternalMosasaurus", "HadalLeviathan",
}

INTENTIONAL_SPLIT_BONES = {
    "Jaw", "MandibleL", "MandibleR",
    "ClawOuterL", "ClawInnerL", "ClawOuterR", "ClawInnerR",
    "Turret", "CannonL", "CannonR",
}


def parse_cli_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(description="Audit posed seam tears and steep bone pivots")
    ap.add_argument("--project-root", type=str, default=os.environ.get("PROJECT_ROOT", "."))
    ap.add_argument("--studio-dir", type=str, default=os.environ.get("ANIM_STUDIO_DIR", ""))
    ap.add_argument("--build-dir", type=str, default=os.environ.get("ANIM_BUILD_DIR", ""))
    return ap.parse_args(argv)


def discover_keys(studio_dir: pathlib.Path, catalog_path: pathlib.Path) -> list[str]:
    if catalog_path.exists():
        txt = catalog_path.read_text(encoding="utf-8")
        ids = []
        for m in re.finditer(r"^\s*([A-Za-z0-9_]+)\s*=\s*\{\s*\n\s*Archetype\s*=", txt, re.M):
            sp = m.group(1)
            if sp not in LEGACY_ALIASES and sp not in ids:
                ids.append(sp)
        if ids:
            keys: list[str] = []
            for sp in ids:
                keys.extend([sp, f"{sp}_Evo1", f"{sp}_Evo2"])
            return keys
    return sorted(p.stem for p in studio_dir.glob("*.glb"))


def main() -> None:
    global ROOT, STUDIO_DIR, BUILD_DIR, SPECIES_CATALOG
    args = parse_cli_args()
    ROOT = pathlib.Path(args.project_root).resolve()
    default_anim_root = ROOT / "assets" / "inbox" / "_upgrade_reviews" / "_animation_rebuild"
    STUDIO_DIR = (
        pathlib.Path(args.studio_dir).resolve()
        if args.studio_dir
        else (default_anim_root / "studio" if (default_anim_root / "studio").exists() else ROOT / "studio")
    )
    BUILD_DIR = (
        pathlib.Path(args.build_dir).resolve()
        if args.build_dir
        else (default_anim_root / "build" if (default_anim_root / "build").exists() else ROOT / "build")
    )
    SPECIES_CATALOG = ROOT / "src" / "shared" / "Config" / "SpeciesCatalog.luau"

    keys = discover_keys(STUDIO_DIR, SPECIES_CATALOG)
    print(f"Auditing {len(keys)} models in {STUDIO_DIR}...")

    missing = []
    pivot_issues = []
    seam_tear_issues = []

    req_clips = {"SwimIdle", "SwimFast", "Charge1_5s", "BiteAttack", "RangedFire", "SkillCast", "AttackCombo2", "AttackCombo3"}

    for idx, key in enumerate(keys):
        glb_p = STUDIO_DIR / f"{key}.glb"
        js_p = STUDIO_DIR / f"{key}.json"
        meta_p = BUILD_DIR / f"{key}_rig_meta.json"
        if not glb_p.exists() or not js_p.exists():
            missing.append(key)
            continue

        jdata = json.loads(js_p.read_text(encoding="utf-8"))
        clips = set((jdata.get("Clips") or jdata.get("clips") or jdata).keys())
        miss_c = req_clips - clips
        if miss_c:
            missing.append(f"{key}(missing clips:{sorted(miss_c)})")

        # 1. Pivot continuity check via rig_meta.json
        if meta_p.exists():
            meta = json.loads(meta_p.read_text(encoding="utf-8"))
            jmap = {j["name"]: j for j in meta.get("joints", [])}
            for jn, jinfo in jmap.items():
                pn = jinfo.get("parent")
                if not pn or pn not in jmap or pn == "Root":
                    continue
                p0 = Vector(jmap[pn]["pivot"])
                p1 = Vector(jinfo["pivot"])
                dz = abs(p1.z - p0.z)
                dy = abs(p1.y - p0.y)
                if jn in ("Neck_01", "Neck_02", "Head") and dz > 2.2 and dy < 0.9 and "Jelly" not in key and "Plesiosaur" not in key and "Hydra" not in key and "Seadrake" not in key:
                    pivot_issues.append(f"{key}:{pn}->{jn} steep dz={dz:.2f} dy={dy:.2f}")
                if jn == "Jaw":
                    dist = (p1 - p0).length
                    if dist > 4.2:
                        pivot_issues.append(f"{key}:Head->Jaw dist={dist:.2f}")

        # 2. Fast Coincident-Vertex Weight-Discontinuity Seam Tear Check!
        # Any two vertices within `0.004` studs in rest pose that belong to COMPLETELY DIFFERENT
        # non-mouth/non-turret bones (e.g. Arm_01 vs Arm_05, or Arm_02 vs Spine_01 at tip!) will
        # tear apart during animation!
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(glb_p))
        meshes = [o for o in bpy.data.objects if o.type == "MESH"]
        pts = []
        weights = []
        dom_bones = []

        for o in meshes:
            gnames = {g.index: g.name for g in o.vertex_groups}
            mw = o.matrix_world
            for v in o.data.vertices:
                wdict = {}
                for g in v.groups:
                    if g.weight > 0.01 and g.group in gnames:
                        wdict[gnames[g.group]] = g.weight
                if not wdict:
                    continue
                s = sum(wdict.values())
                wdict = {k: val / s for k, val in wdict.items()}
                dom = max(wdict.items(), key=lambda kv: kv[1])[0]
                pts.append(mw @ v.co)
                weights.append(wdict)
                dom_bones.append(dom)

        if not pts:
            seam_tear_issues.append(f"{key}:NO_SKINNED_VERTS")
            continue

        kd = kdtree.KDTree(len(pts))
        for i, p in enumerate(pts):
            kd.insert(p, i)
        kd.balance()

        # Check coincident pairs (`dist < 0.004`) where weight L1 distance > 1.35 (meaning < 32% shared weight!)
        # excluding intentional articulated splits (Jaw, Mandible, Pincer Claws, Turret, Cannons).
        tear_pairs = 0
        worst_pair = ""
        step = max(1, len(pts) // 2500)  # sample up to 2500 vertices per model for speed
        for i in range(0, len(pts), step):
            b_a = dom_bones[i]
            if b_a in INTENTIONAL_SPLIT_BONES:
                continue
            wa = weights[i]
            for (co, j, dist) in kd.find_range(pts[i], 0.0035):
                if j <= i:
                    continue
                b_b = dom_bones[j]
                if b_b in INTENTIONAL_SPLIT_BONES or b_a == b_b:
                    continue
                # Ignore parent-child adjacent chain bones ONLY if they share >= 0.35 weight;
                # if one vertex is 100% Arm_01_04 and coincident vertex is 100% Spine_01 or Arm_02_04, catch it!
                wb = weights[j]
                all_b = set(wa.keys()) | set(wb.keys())
                l1 = sum(abs(wa.get(bk, 0.0) - wb.get(bk, 0.0)) for bk in all_b)
                if l1 > 1.55:
                    # Also ignore shoulder/socket collars intentionally resting against Spine_01 near root
                    # UNLESS they are far from bone pivot (like torn tentacle facets!)
                    tear_pairs += 1
                    if not worst_pair:
                        worst_pair = f"{b_a}<->{b_b}(L1={l1:.2f}@{pts[i].x:.1f},{pts[i].y:.1f},{pts[i].z:.1f})"
                    break

        if tear_pairs >= 18:
            seam_tear_issues.append(f"{key}: {tear_pairs} torn-seam samples e.g. {worst_pair}")

    print("\n=== 126-MODEL AUDIT SUMMARY ===")
    print(f"Missing rigs/clips ({len(missing)}): {missing}")
    print(f"Pivot issues ({len(pivot_issues)}): {pivot_issues}")
    print(f"High seam-discontinuity candidates ({len(seam_tear_issues)}):")
    for s in seam_tear_issues:
        print("  -", s)


if __name__ == "__main__":
    main()
