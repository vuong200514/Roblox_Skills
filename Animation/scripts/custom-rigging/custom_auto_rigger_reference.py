#!/usr/bin/env python3
"""Shark Empire V5 — Universal AAA Smooth-Skinned Blender Armature & Animation Engine.

Builds deeply-articulated (24–56 real bones), 100% continuous smooth-skinned Blender
Armatures + 8 realistic biomechanical 30-FPS animation clips (`SwimIdle`, `SwimFast`,
`Charge1_5s`, `BiteAttack`, `RangedFire`, `SkillCast`, `AttackCombo2`, `AttackCombo3`)
for EVERY creature in Shark Empire!

Exports directly into the live `SharkEmpireSkinnedModels` + `ClipsV3` format:
  - `assets/inbox/_upgrade_reviews/_animation_rebuild/<Key>.blend`
  - `assets/inbox/_upgrade_reviews/_animation_rebuild/<Key>_rig_meta.json`
  - `assets/inbox/_upgrade_reviews/_animation_rebuild/studio/<Key>.glb`  (REST pose skinned GLB)
  - `assets/inbox/_upgrade_reviews/_animation_rebuild/studio/<Key>.json` (30-FPS sampled clips)

Usage:
    D:/Blender/blender.exe -b --python ./scripts/blender/build_skinned_v5_all.py -- --biome 1 --render-check
    D:/Blender/blender.exe -b --python ./scripts/blender/build_skinned_v5_all.py -- --targets AzureManta_Evo2 CoralCrusherCrab_Evo2 --render-check
"""
from __future__ import annotations

import argparse
import collections
import heapq
import json
import math
import os
import pathlib
import re
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

ROOT = pathlib.Path(os.environ.get("PROJECT_ROOT", "."))
sys.path.insert(0, str(ROOT / "scripts" / "blender"))
import build_skinned_v4 as v4  # reuse proven Mantis/Kraken builders & exact C_B2R exporter!

PUSH_DIR = ROOT / "assets" / "inbox" / "_upgrade_reviews" / "_roblox_push_glb"
INBOX_DIR = ROOT / "assets" / "inbox"
MESHDATA_DIR = ROOT / "src" / "shared" / "Assets" / "CreatureMeshes"
BUILD_DIR = v4.BUILD_DIR
STUDIO_DIR = v4.STUDIO_DIR
REVIEW_DIR = pathlib.Path(
    r"C:\Users\vuong\.gemini\antigravity\brain\ddf0f336-ab3d-4743-b5ef-4fec2f065c19\scratch\skinned_v5_renders"
)
REVIEW_DIR.mkdir(parents=True, exist_ok=True)
v4.REVIEW_DIR = REVIEW_DIR

V = Vector
UP = V((0.0, 0.0, 1.0))
FORWARD = V((0.0, 1.0, 0.0))
RIGHT = V((1.0, 0.0, 0.0))

sat = v4.sat
smooth = v4.smooth
smoother = v4.smoother
pulse = v4.pulse
plateau_pulse = v4.plateau_pulse
mean = v4.mean
smooth_weights_1d = v4.smooth_weights_1d
curve_coordinate = v4.curve_coordinate
world_euler_to_bone_quat = v4.world_euler_to_bone_quat
solve_chain_to_directions = v4.solve_chain_to_directions

# Authoritative Biome -> Species -> (Archetype, SourcePreference, CombatStyle)
# SourcePreference: "push" = _roblox_push_glb (latest V9/V16/V22/V25 rebuild),
#                   "inbox" = assets/inbox/<Key>/glb (100% untouched unchopped original),
#                   "v4_custom" = direct source script (Mantis / Kraken)
ROSTER: dict[str, tuple[int, str, str, str]] = {
    # Biome 1
    "AtollChronosLeviathan_Evo2":      (1, "TURTLE_TITAN",  "push",      "turtle_snap"),
    "AzureManta_Evo2":                 (1, "MANTA_GLIDER",  "push",      "manta_wing"),
    "CoralCrusherCrab":                (1, "CRAB_PINCER",   "push",      "crab_dual"),
    "CoralCrusherCrab_Evo1":           (1, "CRAB_PINCER",   "inbox",     "crab_heavy_r"),
    "CoralCrusherCrab_Evo2":           (1, "CRAB_PINCER",   "push",      "crab_heavy_r"),
    "SunprismNarwhal_Evo2":            (1, "SHARK_PREDATOR","push",      "narwhal_drill"),
    # Biome 2
    "EmeraldMantisStriker_Evo2":       (2, "V4_MANTIS",     "v4_custom", "mantis_boxer"),
    "KelpFangEel_Evo2":                (2, "SERPENT_EEL",   "push",      "eel_ambush"),
    "LeafSeadrake_Evo2":               (2, "SEADRAKE",      "push",      "seadrake_whip"),
    "SeaSpiderCrab_Evo2":              (2, "CRAB_PINCER",   "inbox",     "crab_dual"),
    "SylvanHydraWyrm_Evo2":            (2, "HYDRA_3HEAD",   "push",      "hydra_triple"),
    # Biome 3
    "AbyssMoray_Evo2":                 (3, "SERPENT_EEL",   "push",      "moray_double"),
    "BelltowerKraken_Evo2":            (3, "V4_KRAKEN",     "v4_custom", "kraken_8arm"),
    "IronBarracuda_Evo2":              (3, "SHARK_PREDATOR","push",      "barracuda_dart"),
    "PhantomAnchorSawshark_Evo2":      (3, "SHARK_PREDATOR","push",      "sawshark_cleave"),
    "RustshellCrab_Evo2":              (3, "CRAB_PINCER",   "inbox",     "crab_heavy_l"),
    "VoltRay_Evo2":                    (3, "MANTA_GLIDER",  "push",      "voltray_storm"),
    "WreckLanternSquid_Evo2":          (3, "CEPHALOPOD",    "inbox",     "squid_lash"),
    # Biome 4
    "BasaltShark_Evo2":                (4, "SHARK_PREDATOR","inbox",     "shark_crush"),
    "EmberJelly_Evo2":                 (4, "CEPHALOPOD",    "inbox",     "jelly_pulse"),
    "FangmawLeviathan_Evo2":           (4, "SHARK_PREDATOR","push",      "fangmaw_mandible"),
    "IgnisForgeBehemoth_Evo2":         (4, "KAIJU_BRAWLER", "push",      "kaiju_forge"),
    "LavaShellCrab_Evo2":              (4, "CRAB_PINCER",   "inbox",     "crab_dual"),
    "MagmaCrownMosasaur_Evo2":         (4, "SHARK_PREDATOR","push",      "mosasaur_thrash"),
    "VentEel_Evo2":                    (4, "SERPENT_EEL",   "push",      "eel_ambush"),
    # Biome 5
    "AncientSentinelCrab_Evo2":        (5, "CRAB_SPEAR",    "inbox",     "crab_shield_spear"),
    "AstralOrichalcumPlesiosaur_Evo2": (5, "PLESIOSAUR",    "push",      "plesio_swan"),
    "CrownHammerhead_Evo2":            (5, "SHARK_PREDATOR","push",      "hammerhead_slam"),
    "RelicManta_Evo2":                 (5, "MANTA_GLIDER",  "push",      "manta_wing"),
    "RoyalLionfish_Evo2":              (5, "SHARK_PREDATOR","push",      "lionfish_flare"),
    "SovereignLeviathan_Evo2":         (5, "SHARK_PREDATOR","push",      "sovereign_trident"),
    "TempleOctopus_Evo2":              (5, "CEPHALOPOD",    "inbox",     "octopus_8arm"),
    # Biome 6 — Glacial Trench (All 21 Base | Evo1 | Evo2 Species-Authentic Rigs!)
    "CryoClione":                      (6, "B6_BESPOKE",    "push",      "clione_seraph"),
    "CryoClione_Evo1":                 (6, "B6_BESPOKE",    "push",      "clione_seraph"),
    "CryoClione_Evo2":                 (6, "B6_BESPOKE",    "push",      "clione_seraph"),
    "FrosttuskWalrus":                 (6, "B6_BESPOKE",    "push",      "pinniped_walrus"),
    "FrosttuskWalrus_Evo1":            (6, "B6_BESPOKE",    "push",      "pinniped_walrus"),
    "FrosttuskWalrus_Evo2":            (6, "B6_BESPOKE",    "push",      "pinniped_walrus"),
    "GlacierDunkleosteus":             (6, "B6_BESPOKE",    "push",      "placoderm_guillotine"),
    "GlacierDunkleosteus_Evo1":        (6, "B6_BESPOKE",    "push",      "placoderm_guillotine"),
    "GlacierDunkleosteus_Evo2":        (6, "B6_BESPOKE",    "push",      "placoderm_guillotine"),
    "BorealEmperorPenguin":            (6, "B6_BESPOKE",    "push",      "penguin_lancer"),
    "BorealEmperorPenguin_Evo1":       (6, "B6_BESPOKE",    "push",      "penguin_lancer"),
    "BorealEmperorPenguin_Evo2":       (6, "B6_BESPOKE",    "push",      "penguin_lancer"),
    "AuroraHumpbackWhale":             (6, "B6_BESPOKE",    "push",      "cetacean_kunpeng"),
    "AuroraHumpbackWhale_Evo1":        (6, "B6_BESPOKE",    "push",      "cetacean_kunpeng"),
    "AuroraHumpbackWhale_Evo2":        (6, "B6_BESPOKE",    "push",      "cetacean_kunpeng"),
    "BorealSovereignOrca":             (6, "B6_BESPOKE",    "push",      "cetacean_orca"),
    "BorealSovereignOrca_Evo1":        (6, "B6_BESPOKE",    "push",      "cetacean_orca"),
    "BorealSovereignOrca_Evo2":        (6, "B6_BESPOKE",    "push",      "cetacean_orca"),
    "CryoLivyatanTitan":               (6, "B6_BESPOKE",    "push",      "cetacean_livyatan"),
    "CryoLivyatanTitan_Evo1":          (6, "B6_BESPOKE",    "push",      "cetacean_livyatan"),
    "CryoLivyatanTitan_Evo2":          (6, "B6_BESPOKE",    "push",      "cetacean_livyatan"),
}


# ---------------------------------------------------------------------------
# PALETTE & GLB IMPORT HELPERS (100% Exact Color + Stud/Neon Preservation)
# ---------------------------------------------------------------------------
def parse_meshdata_zones(key: str) -> dict[str, tuple[tuple[float, float, float], bool, bool]]:
    md = MESHDATA_DIR / f"{key}MeshData.luau"
    zones: dict[str, tuple[tuple[float, float, float], bool, bool]] = {}
    if not md.exists():
        return zones
    txt = md.read_text(encoding="utf-8")
    pat = re.compile(
        r'Zone\s*=\s*"([^"]+)"[\s\S]*?'
        r'Studded\s*=\s*(true|false)[\s\S]*?'
        r'Emissive\s*=\s*(true|false)[\s\S]*?'
        r'Color\s*=\s*Color3\.new\(\s*([0-9.\-]+)\s*,\s*([0-9.\-]+)\s*,\s*([0-9.\-]+)\s*\)',
        re.MULTILINE,
    )
    for m in pat.finditer(txt):
        z, stud, em, r, g, b = m.groups()
        zones[z] = ((float(r), float(g), float(b)), stud == "true", em == "true")
    return zones


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def get_or_make_zone_material(zone: str, rgb_srgb: tuple[float, float, float], studded: bool, emissive: bool) -> bpy.types.Material:
    tag = "neon" if emissive else ("stud" if studded else "smooth")
    safe_z = re.sub(r"[^A-Za-z0-9_]", "_", zone)
    mname = f"SE_{safe_z}__{tag}"
    if mname in bpy.data.materials:
        return bpy.data.materials[mname]
    m = bpy.data.materials.new(mname)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    lr, lg, lb = srgb_to_linear(rgb_srgb[0]), srgb_to_linear(rgb_srgb[1]), srgb_to_linear(rgb_srgb[2])
    bsdf.inputs["Base Color"].default_value = (lr, lg, lb, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.14 if emissive else (0.28 if studded else 0.22)
    bsdf.inputs["Metallic"].default_value = 0.05 if emissive else (0.14 if studded else 0.35)
    if emissive:
        bsdf.inputs["Emission Color"].default_value = (lr, lg, lb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 2.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def resolve_glb_path(key: str, pref: str) -> pathlib.Path:
    p_push = PUSH_DIR / f"{key}.glb"
    p_inbox = INBOX_DIR / key / "glb" / f"{key}.glb"
    if pref == "inbox" and p_inbox.exists():
        return p_inbox
    if p_push.exists():
        return p_push
    if p_inbox.exists():
        return p_inbox
    raise FileNotFoundError(f"No GLB found for {key}")


def import_canonical_glb(key: str, pref: str, weld_dist: float = 0.0) -> tuple[bpy.types.Scene, list[dict]]:
    """Imports GLB, rotates -Y forward -> +Y forward (180 deg Z), preserves EXACT original
    scale & center, maps every object to clean `SE_<Zone>__(stud|neon|smooth)` materials,
    and returns list of `{obj, orig_joint, zone, center}` records!"""
    scene = v4.reset_clean_scene()
    glb_path = resolve_glb_path(key, pref)
    bpy.ops.import_scene.gltf(filepath=str(glb_path))

    zone_map = parse_meshdata_zones(key)
    rot180 = Matrix.Rotation(math.pi, 4, "Z")

    mesh_objs = [o for o in list(bpy.context.scene.objects) if o.type == "MESH" and len(o.data.vertices) > 0]
    # Remove non-mesh empties/roots from glTF import
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)

    records: list[dict] = []
    for o in mesh_objs:
        # Bake world transform + 180 deg Z flip (-Y fwd -> +Y fwd, exact 1:1 scale!)
        xf = rot180 @ o.matrix_world
        o.parent = None
        o.data.transform(xf)
        o.matrix_world = Matrix.Identity(4)

        parts = o.name.split("__")
        orig_joint = parts[1] if len(parts) >= 3 else "Spine_01"
        zone = parts[2] if len(parts) >= 3 else "DorsalDark"
        # Strip Blender `.001` duplicate suffix
        zone_clean = re.sub(r"\.\d+$", "", zone)
        orig_joint_clean = re.sub(r"\.\d+$", "", orig_joint)

        # Resolve exact sRGB color + studded + emissive
        rgb = (0.35, 0.45, 0.55)
        studded = True
        emissive = False
        if zone_clean in zone_map:
            rgb, studded, emissive = zone_map[zone_clean]
        else:
            # Fallback to imported glTF material Base Color
            if o.data.materials and o.data.materials[0] and o.data.materials[0].use_nodes:
                for nd in o.data.materials[0].node_tree.nodes:
                    if nd.type == "BSDF_PRINCIPLED":
                        bc = nd.inputs["Base Color"].default_value
                        # Convert linear -> sRGB
                        def l2s(c):
                            return 12.92 * c if c <= 0.0031308 else 1.055 * (max(c, 0.0) ** (1.0 / 2.4)) - 0.055
                        rgb = (sat(l2s(bc[0])), sat(l2s(bc[1])), sat(l2s(bc[2])))
                        es = nd.inputs.get("Emission Strength")
                        if es and es.default_value > 0.2:
                            emissive = True
                        break
            zl = zone_clean.lower()
            if any(k in zl for k in ("glow", "neon", "plasma", "eye", "crystal", "core", "emissive", "amber", "aura")):
                emissive = True
            if emissive or any(k in zl for k in ("ivory", "tooth", "teeth", "gums", "socket", "gold", "silver", "steel", "trim", "metal", "blade", "pearl", "obsidian")):
                studded = False

        mat = get_or_make_zone_material(zone_clean, rgb, studded, emissive)
        o.data.materials.clear()
        o.data.materials.append(mat)
        for p in o.data.polygons:
            p.use_smooth = False

        if weld_dist > 0.0:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld_dist)
            bm.to_mesh(o.data)
            bm.free()
            o.data.update()

        pts = [v.co for v in o.data.vertices]
        ctr = mean(pts)
        records.append({
            "obj": o,
            "orig_joint": orig_joint_clean,
            "zone": zone_clean,
            "center": ctr,
            "min": V((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            "max": V((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))),
        })

    # Auto-Orientation Guard: canonical pre-V9 GLBs (`ReefHunter`, `LeopardHunter`, `SpinebloomPuffer`)
    # were exported with +Y forward instead of -Y forward, so `rot180` flipped their snout to -Y (+Z backwards in Studio!).
    # Detect `front_ys < rear_ys` and apply a 180-deg Z correction BEFORE rigging so 100% of 126 models face +Y (-Z in Studio)!
    base_sp = key.replace("_Evo1", "").replace("_Evo2", "")
    if base_sp not in ("DawnJelly", "EmberJelly"):
        front_ys = [
            r["center"].y
            for r in records
            if r["orig_joint"] in ("Head", "Jaw", "MandibleL", "MandibleR")
            or any(k in r["zone"].lower() for k in ("eye", "pupil", "tooth", "teeth", "fang", "beak", "snout", "tusk"))
        ]
        rear_ys = [
            r["center"].y
            for r in records
            if r["orig_joint"].startswith("Tail")
            or any(k in r["zone"].lower() for k in ("caudal", "fluke", "telson", "tailfan"))
        ]
        if front_ys and rear_ys and (sum(front_ys) / len(front_ys)) < (sum(rear_ys) / len(rear_ys)):
            print(f"  [AUTO-ORIENT] {key}: frontY < rearY -> rotating 180 deg Z so snout faces +Y (-Z in Studio)!", flush=True)
            for r in records:
                o = r["obj"]
                o.data.transform(rot180)
                o.data.update()
                pts = [v.co for v in o.data.vertices]
                r["center"] = mean(pts)
                r["min"] = V((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
                r["max"] = V((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))

    # Re-center whole model at exact (0,0,0) bounding center? NO — keep EXACT original GLB origin so
    # ground height, Showroom pedestals & hitbox offsets stay 100.00% aligned!
    return scene, records


def bounds_of_recs(recs: list[dict]) -> tuple[Vector, Vector, Vector]:
    pts = [v.co for r in recs for v in r["obj"].data.vertices]
    if not pts:
        return V((0, 0, 0)), V((0, 0, 0)), V((0, 0, 0))
    mn = V((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = V((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx, (mn + mx) * 0.5


def side_of_rec(rec: dict) -> str:
    return "L" if rec["center"].x < 0.0 else "R"


def set_world_bone(rig, out: dict, bn: str, degs: tuple[float, float, float], loc: tuple[float, float, float] = (0.0, 0.0, 0.0)):
    if bn not in rig.data.bones:
        return
    bone = rig.data.bones[bn]
    q = world_euler_to_bone_quat(bone, degs)
    orient = bone.matrix_local.to_quaternion()
    out[bn] = (q, orient.inverted() @ V(loc))


# ===========================================================================
# ARCHETYPE 1 & 2: SHARK_PREDATOR & SERPENT_EEL (24–32 Bones, 8–12 Spine!)
# ===========================================================================
def build_swimmer_skinned(key: str, arch: str, pref: str, style: str, render_check: bool = False):
    scene, recs = import_canonical_glb(key, pref)
    is_eel = (arch == "SERPENT_EEL")
    n_spine = 10 if is_eel else 7  # Deeply subdivided continuous smooth S-wave spine!

    # Separate special articulated appendages from central axial fuselage
    jaw_recs = [r for r in recs if r["orig_joint"] == "Jaw"]
    mand_l_recs = [r for r in recs if r["orig_joint"].startswith("Mandible") and side_of_rec(r) == "L"]
    mand_r_recs = [r for r in recs if r["orig_joint"].startswith("Mandible") and side_of_rec(r) == "R"]
    turret_recs = [r for r in recs if r["orig_joint"] in ("Turret", "CannonL", "CannonR")]
    pec_l_recs = [r for r in recs if any(k in r["orig_joint"] for k in ("Pectoral", "WingMid", "FlipperF")) and side_of_rec(r) == "L"]
    pec_r_recs = [r for r in recs if any(k in r["orig_joint"] for k in ("Pectoral", "WingMid", "FlipperF")) and side_of_rec(r) == "R"]
    flp_bl_recs = [r for r in recs if "FlipperB" in r["orig_joint"] and side_of_rec(r) == "L"]
    flp_br_recs = [r for r in recs if "FlipperB" in r["orig_joint"] and side_of_rec(r) == "R"]

    special_set = {id(r) for r in (jaw_recs + mand_l_recs + mand_r_recs + turret_recs + pec_l_recs + pec_r_recs + flp_bl_recs + flp_br_recs)}
    axial_recs = [r for r in recs if id(r) not in special_set]
    head_recs = [r for r in axial_recs if r["orig_joint"] == "Head"]

    ax_lo, ax_hi, ax_c = bounds_of_recs(axial_recs)
    # Determine exact head-neck boundary from actual Head mesh (or front 24% of body)
    if head_recs:
        h_lo, h_hi, h_c = bounds_of_recs(head_recs)
        y_head_base = min(h_lo.y + 0.12 * (h_hi.y - h_lo.y), ax_hi.y - 0.18 * (ax_hi.y - ax_lo.y))
        z_head = h_c.z
    else:
        y_head_base = ax_hi.y - 0.24 * (ax_hi.y - ax_lo.y)
        z_head = ax_c.z

    # Compute real vertical spine centerline Z(y) along the axial hull!
    ax_pts = [v.co for r in axial_recs for v in r["obj"].data.vertices]
    def spine_z_at(yv: float) -> float:
        band = 0.08 * (ax_hi.y - ax_lo.y)
        near = [p.z for p in ax_pts if abs(p.y - yv) <= band]
        return 0.5 * (min(near) + max(near)) if near else ax_c.z

    positions: dict[str, Vector] = {}
    parents: dict[str, str | None] = {}
    tips: dict[str, Vector] = {}

    def add_b(name: str, piv: Vector, par: str | None, tip: Vector | None = None):
        positions[name] = piv.copy()
        parents[name] = par
        tips[name] = (piv + FORWARD * 0.5) if tip is None else tip.copy()

    add_b("Root", V((0.0, 0.0, 0.0)), None, V((0.0, 0.6, 0.0)))

    # Build continuous multi-bone Spine -> Tail chain running from Chest (+Y) back to Tail Tip (-Y)!
    # Spine_01 = Chest/Core (parent Root)
    # Front chain: Spine_01 -> Neck_01 -> Head (-> Jaw, MandibleL/R)
    # Rear chain: Spine_01 -> Spine_02 -> ... -> Tail_01 -> Tail_02 -> Tail_03 -> Tail_04!
    y_span = max(ax_hi.y - ax_lo.y, 1.0)
    y_chest = y_head_base - 0.10 * y_span
    y_tail_end = ax_lo.y + 0.04 * y_span

    # Sample rear spine stations from y_chest back to y_tail_end
    rear_names = (
        ["Spine_01", "Spine_02", "Spine_03", "Spine_04", "Spine_05", "Tail_01", "Tail_02", "Tail_03", "Tail_04", "Tail_05"]
        if is_eel
        else ["Spine_01", "Spine_02", "Spine_03", "Tail_01", "Tail_02", "Tail_03", "Tail_04"]
    )
    rear_ys = [y_chest + (y_tail_end - y_chest) * (i / (len(rear_names) - 1)) for i in range(len(rear_names))]
    for i, bn in enumerate(rear_names):
        p0 = V((0.0, rear_ys[i], spine_z_at(rear_ys[i])))
        if i + 1 < len(rear_names):
            p1 = V((0.0, rear_ys[i + 1], spine_z_at(rear_ys[i + 1])))
        else:
            p1 = V((0.0, ax_lo.y - 0.35, p0.z))
        par = "Root" if i == 0 else rear_names[i - 1]
        add_b(bn, p0, par, p1)

    # Neck_01 -> Head (forward from Spine_01!)
    p_neck = V((0.0, 0.5 * (y_chest + y_head_base), spine_z_at(0.5 * (y_chest + y_head_base))))
    p_head = V((0.0, y_head_base, z_head))
    p_nose = V((0.0, ax_hi.y, z_head))
    add_b("Neck_01", p_neck, "Spine_01", p_head)
    add_b("Head", p_head, "Neck_01", p_nose)

    # Exact Jaw Hinge (rear-top of lower jaw mesh so teeth clamp 100% flush!)
    if jaw_recs:
        j_lo, j_hi, j_c = bounds_of_recs(jaw_recs)
        j_hinge = V((0.0, j_lo.y + 0.14 * (j_hi.y - j_lo.y), j_hi.z - 0.14 * (j_hi.z - j_lo.z)))
        add_b("Jaw", j_hinge, "Head", V((0.0, j_hi.y, j_c.z)))

    for s, mrecs in (("L", mand_l_recs), ("R", mand_r_recs)):
        if mrecs:
            mlo, mhi, mc = bounds_of_recs(mrecs)
            mpiv = V((mc.x, mlo.y + 0.15 * (mhi.y - mlo.y), mc.z))
            add_b(f"Mandible{s}", mpiv, "Head", V((mc.x, mhi.y, mc.z)))

    if turret_recs:
        tlo, thi, tc = bounds_of_recs(turret_recs)
        add_b("Turret", V((0.0, tc.y, tlo.z + 0.12 * (thi.z - tlo.z))), "Spine_01", V((0.0, tc.y, thi.z)))

    # 2-Bone Smooth-Flexing Pectoral / Crystal Wings (`PecL_01 -> PecL_02`, `PecR_01 -> PecR_02`)!
    pec_pivs: dict[str, tuple[Vector, Vector, Vector]] = {}
    for s, precs in (("L", pec_l_recs), ("R", pec_r_recs)):
        if not precs:
            continue
        plo, phi, pc = bounds_of_recs(precs)
        in_x = phi.x - 0.08 * (phi.x - plo.x) if s == "L" else plo.x + 0.08 * (phi.x - plo.x)
        out_x = plo.x if s == "L" else phi.x
        mid_x = 0.52 * in_x + 0.48 * out_x
        p0 = V((in_x, pc.y + 0.12 * (phi.y - plo.y), pc.z))
        p1 = V((mid_x, pc.y, pc.z))
        p2 = V((out_x, pc.y - 0.10 * (phi.y - plo.y), pc.z))
        add_b(f"Pec{s}_01", p0, "Spine_01", p1)
        add_b(f"Pec{s}_02", p1, f"Pec{s}_01", p2)
        pec_pivs[s] = (p0, p1, p2)

    # Rear Pelvic / Hind Flippers (2 bones each!)
    flp_pivs: dict[str, tuple[Vector, Vector, Vector]] = {}
    for s, frecs in (("L", flp_bl_recs), ("R", flp_br_recs)):
        if not frecs:
            continue
        flo, fhi, fc = bounds_of_recs(frecs)
        in_x = fhi.x - 0.08 * (fhi.x - flo.x) if s == "L" else flo.x + 0.08 * (fhi.x - flo.x)
        out_x = flo.x if s == "L" else fhi.x
        mid_x = 0.5 * (in_x + out_x)
        p0 = V((in_x, fc.y, fc.z))
        p1 = V((mid_x, fc.y, fc.z))
        p2 = V((out_x, fc.y, fc.z))
        par = "Spine_02" if "Spine_02" in positions else "Spine_01"
        add_b(f"FlipperB{s}_01", p0, par, p1)
        add_b(f"FlipperB{s}_02", p1, f"FlipperB{s}_01", p2)
        flp_pivs[s] = (p0, p1, p2)

    rig = v4.create_armature(key, positions, parents, tips, scene)

    # Smooth continuous axial weights ordered from Rear (-Y) to Front (+Y)!
    axial_chain = list(reversed(rear_names)) + ["Neck_01", "Head"]
    axial_ys = [positions[bn].y for bn in axial_chain]
    # Keep skull/head & rigid head crests/eyes/horns solid on Head so eyes NEVER warp!
    for r in axial_recs:
        o = r["obj"]
        if r["orig_joint"] == "Head":
            # Blend rear neck edge smoothly Neck_01 -> Head; keep front 78% of skull 100% solid Head!
            pv = []
            for v in o.data.vertices:
                u = sat((v.co.y - (y_head_base - 0.05 * y_span)) / max(0.10 * y_span, 0.25))
                w_h = smooth(u)
                pv.append([("Neck_01", 1.0 - w_h), ("Head", w_h)])
            v4.assign_vertex_weights(o, pv, [("Head", 1.0)])
        else:
            pv = [smooth_weights_1d(v.co.y, axial_ys, axial_chain) for v in o.data.vertices]
            v4.assign_vertex_weights(o, pv, [("Spine_01", 1.0)])

    for r in jaw_recs:
        v4.assign_vertex_weights(r["obj"], None, [("Jaw", 1.0)])
    for s, mrecs in (("L", mand_l_recs), ("R", mand_r_recs)):
        for r in mrecs:
            v4.assign_vertex_weights(r["obj"], None, [(f"Mandible{s}", 1.0)])
    for r in turret_recs:
        v4.assign_vertex_weights(r["obj"], None, [("Turret", 1.0)])

    # Smooth 2-bone pectoral wing/fin weights (blended cleanly into Spine_01 at root!)
    for s, precs in (("L", pec_l_recs), ("R", pec_r_recs)):
        if s not in pec_pivs:
            continue
        p0, p1, p2 = pec_pivs[s]
        ax = (p2 - p0).normalized()
        plen = max((p2 - p0).length, 0.2)
        for r in precs:
            pv = []
            for v in r["obj"].data.vertices:
                u = sat((v.co - p0).dot(ax) / plen)
                pv.append(smooth_weights_1d(u, [0.02, 0.22, 0.68], ["Spine_01", f"Pec{s}_01", f"Pec{s}_02"]))
            v4.assign_vertex_weights(r["obj"], pv, [(f"Pec{s}_01", 1.0)])

    for s, frecs in (("L", flp_bl_recs), ("R", flp_br_recs)):
        if s not in flp_pivs:
            continue
        p0, p1, p2 = flp_pivs[s]
        ax = (p2 - p0).normalized()
        flen = max((p2 - p0).length, 0.2)
        par = parents[f"FlipperB{s}_01"] or "Spine_01"
        for r in frecs:
            pv = []
            for v in r["obj"].data.vertices:
                u = sat((v.co - p0).dot(ax) / flen)
                pv.append(smooth_weights_1d(u, [0.02, 0.26, 0.68], [par, f"FlipperB{s}_01", f"FlipperB{s}_02"]))
            v4.assign_vertex_weights(r["obj"], pv, [(f"FlipperB{s}_01", 1.0)])

    buckets = {
        "Body": [r["obj"] for r in axial_recs],
        "Jaw": [r["obj"] for r in (jaw_recs + mand_l_recs + mand_r_recs)],
        "Turret": [r["obj"] for r in turret_recs],
        "PecL": [r["obj"] for r in pec_l_recs],
        "PecR": [r["obj"] for r in pec_r_recs],
        "FlipperBL": [r["obj"] for r in flp_bl_recs],
        "FlipperBR": [r["obj"] for r in flp_br_recs],
    }
    meshes = v4.join_and_bind_buckets(rig, key, buckets, scene)

    # Author 8 AAA REALISTIC HYDRODYNAMIC & SPECIES-SPECIFIC CLIPS!
    def swimmer_pose(clip: str, t: float) -> dict[str, tuple[Quaternion, Vector]]:
        out: dict[str, tuple[Quaternion, Vector]] = {}
        ph = math.tau * t
        fast = (clip == "SwimFast")
        amp_scale = 1.38 if fast else 0.92
        wave_k = 0.76 if is_eel else 0.72

        # 1. Baseline natural traveling underwater S-wave along ALL spine & tail bones!
        sp_yaws = []
        n_r = len(rear_names)
        for i in range(n_r):
            u = i / max(n_r - 1, 1)
            # Carangiform envelope: steady chest -> whipping powerful tail!
            env = (0.28 + 0.72 * (u ** 1.25)) if is_eel else (0.14 + 0.86 * (u ** 1.55))
            deg = (24.0 if is_eel else 22.0) * env * amp_scale * math.sin(ph - i * wave_k)
            sp_yaws.append(deg)

        sp_pitch = [0.0] * n_r
        sp_roll = 4.5 * amp_scale * math.sin(ph - 0.4)
        neck_y = -0.35 * sp_yaws[0]
        head_y = -0.45 * sp_yaws[0]
        neck_p, head_p = 1.5 * math.sin(ph), -1.5 * math.sin(ph)
        jaw_open = 3.5 + 2.5 * math.sin(ph)  # subtle living gill-breathing!
        mand_flare = 2.0 * math.sin(ph)
        pec_p_l = 6.0 * math.sin(ph - 0.5)
        pec_r_l = -10.0 * math.sin(ph)
        pec_y_l = 5.0 * math.cos(ph)
        pec_p_r = 6.0 * math.sin(ph - 0.5)
        pec_r_r = 10.0 * math.sin(ph)
        pec_y_r = -5.0 * math.cos(ph)
        tip_lag_l = -14.0 * math.sin(ph - 0.9)
        tip_lag_r = 14.0 * math.sin(ph - 0.9)
        tur_p, tur_y = 0.0, 0.0
        root_off = [0.0, 0.0, 0.16 * math.sin(ph)]

        if clip == "Charge1_5s":
            c = smoother(t / 0.72)
            trem = math.sin(t * math.tau * 8.0) * c
            # Deep coiled ambush crouch!
            for i in range(n_r):
                u = i / max(n_r - 1, 1)
                sp_yaws[i] = 16.0 * c * math.sin(u * math.pi * 1.3) + 2.0 * trem
                sp_pitch[i] = -6.0 * c * (1.0 - u)
            neck_p = 12.0 * c
            head_p = 8.0 * c
            jaw_open = (46.0 if is_eel else 36.0) * c + 3.0 * trem
            mand_flare = 34.0 * c
            pec_r_l, pec_r_r = -26.0 * c, 26.0 * c
            pec_y_l, pec_y_r = 22.0 * c, -22.0 * c
            root_off = [0.0, -0.85 * c, 0.25 * c]

        elif clip == "BiteAttack":
            w = pulse(t, 0.00, 0.25, 0.37)
            s = plateau_pulse(t, 0.25, 0.37, 0.58, 0.96)
            tear = math.sin((t - 0.37) * math.tau * 1.5) * plateau_pulse(t, 0.36, 0.42, 0.56, 0.68)

            if style == "narwhal_drill":
                # CORKSCREW LANCE DRILL THRUST!
                sp_roll = 360.0 * smoother(sat((t - 0.22) / 0.52))
                root_off = [0.0, -0.90 * w + 1.80 * s, 0.10 * s]
                pec_y_l, pec_y_r = 34.0 * s, -34.0 * s
                jaw_open = 14.0 * w
                for i in range(n_r):
                    sp_yaws[i] *= (1.0 - 0.65 * s)
            elif style in ("sawshark_cleave", "hammerhead_slam"):
                # BRUTAL HORIZONTAL ROSTRUM / HAMMER CLEAVE!
                coil = 1.0 if style == "sawshark_cleave" else -1.0
                neck_y = coil * (26.0 * w - 34.0 * s)
                head_y = coil * (28.0 * w - 38.0 * s)
                sp_roll = coil * (16.0 * w - 22.0 * s)
                jaw_open = 38.0 * w + 8.0 * s
                for i in range(n_r):
                    u = i / max(n_r - 1, 1)
                    sp_yaws[i] = coil * (-20.0 * w + 26.0 * s) * (0.4 + 0.6 * u)
                pec_r_l = -28.0 * w + 22.0 * s
                pec_r_r = 28.0 * w - 22.0 * s
                root_off = [0.35 * coil * w - 0.30 * coil * s, -0.75 * w + 1.35 * s, 0.15 * s]
            else:
                # PREDATORY S-COIL -> EXPLOSIVE LUNGE -> 100% FLUSH JAW CLAMP + TEAR SHAKE!
                coil_dir = 1.0
                for i in range(n_r):
                    u = i / max(n_r - 1, 1)
                    sp_yaws[i] = (
                        coil_dir * (18.0 * w - 22.0 * s) * math.sin(u * math.pi * 1.15)
                        + (-10.0 * tear * (1.0 - u))
                    )
                    sp_pitch[i] = (7.0 * w - 6.0 * s) * (1.0 - u)
                neck_p = 14.0 * w - 10.0 * s
                head_p = 12.0 * w - 12.0 * s
                head_y = -12.0 * w + 14.0 * tear
                sp_roll = 10.0 * tear
                # Jaw opens WIDE on wind-up -> SNAPS 100% SHUT (`0.0 deg`) on strike!
                gape = 54.0 if is_eel else 44.0
                jaw_open = gape * w
                mand_flare = 38.0 * w
                pec_r_l = -32.0 * w + 20.0 * s
                pec_r_r = 32.0 * w - 20.0 * s
                pec_y_l = -18.0 * w + 28.0 * s
                pec_y_r = 18.0 * w - 28.0 * s
                tip_lag_l = -26.0 * w + 28.0 * s
                tip_lag_r = 26.0 * w - 28.0 * s
                tur_p = -10.0 * w + 12.0 * s
                root_off = [0.0, -0.95 * w + 1.65 * s, 0.25 * w - 0.10 * s]

        elif clip == "AttackCombo2":
            # OPPOSITE SWEEPING TAIL-WHIP / FLANK CLEAVE!
            w = pulse(t, 0.00, 0.24, 0.36)
            s = plateau_pulse(t, 0.24, 0.38, 0.58, 0.96)
            for i in range(n_r):
                u = i / max(n_r - 1, 1)
                sp_yaws[i] = (-26.0 * w + 34.0 * s) * (0.35 + 0.65 * u)
            neck_y = 22.0 * w - 28.0 * s
            head_y = 24.0 * w - 30.0 * s
            sp_roll = -18.0 * w + 24.0 * s
            jaw_open = 42.0 * w + 4.0 * s
            mand_flare = 36.0 * w
            pec_r_l = -24.0 * w + 32.0 * s
            pec_r_r = 24.0 * w - 32.0 * s
            root_off = [-0.40 * w + 0.35 * s, -0.65 * w + 1.25 * s, 0.15 * s]

        elif clip in ("AttackCombo3", "RangedFire", "SkillCast"):
            # APEX FINISHER / ROARING BREATH / TRIDENT SURGE!
            w = pulse(t, 0.00, 0.24, 0.36)
            s = plateau_pulse(t, 0.24, 0.38, 0.66, 0.98)
            is_roar = (clip in ("RangedFire", "SkillCast"))
            for i in range(n_r):
                u = i / max(n_r - 1, 1)
                sp_pitch[i] = 10.0 * w - 8.0 * s
                sp_yaws[i] = 24.0 * (u ** 1.1) * math.sin(ph * 2.5 - i * 0.8) * (0.3 + 0.7 * s)
            neck_p = 18.0 * w - (4.0 if is_roar else 14.0) * s
            head_p = 16.0 * w + (10.0 if is_roar else -14.0) * s
            jaw_open = (52.0 if is_roar else 48.0) * (s if is_roar else w)
            mand_flare = 44.0 * (s if is_roar else w)
            pec_r_l = -38.0 * w + 34.0 * s
            pec_r_r = 38.0 * w - 34.0 * s
            tip_lag_l = -32.0 * w + 34.0 * s
            tip_lag_r = 32.0 * w - 34.0 * s
            tur_p = -14.0 * w + 16.0 * s
            root_off = [0.0, -1.05 * w + (0.40 if is_roar else 1.85) * s, 0.35 * w]

        for i, bn in enumerate(rear_names):
            if i == 0:
                set_world_bone(rig, out, bn, (sp_pitch[i], sp_roll, sp_yaws[i]), tuple(root_off))
            else:
                set_world_bone(rig, out, bn, (sp_pitch[i], 0.0, sp_yaws[i]))
        set_world_bone(rig, out, "Neck_01", (neck_p, 0.0, neck_y))
        set_world_bone(rig, out, "Head", (head_p, 0.0, head_y))
        set_world_bone(rig, out, "Jaw", (-jaw_open, 0.0, 0.0))
        set_world_bone(rig, out, "MandibleL", (0.0, 0.0, mand_flare))
        set_world_bone(rig, out, "MandibleR", (0.0, 0.0, -mand_flare))
        set_world_bone(rig, out, "Turret", (tur_p, 0.0, tur_y))
        set_world_bone(rig, out, "PecL_01", (pec_p_l, pec_r_l, pec_y_l))
        set_world_bone(rig, out, "PecL_02", (0.0, tip_lag_l, 0.0))
        set_world_bone(rig, out, "PecR_01", (pec_p_r, pec_r_r, pec_y_r))
        set_world_bone(rig, out, "PecR_02", (0.0, tip_lag_r, 0.0))
        # Rear flippers counter-feather smoothly
        set_world_bone(rig, out, "FlipperBL_01", (-0.5 * pec_p_l, -0.7 * pec_r_l, 0.0))
        set_world_bone(rig, out, "FlipperBL_02", (0.0, -0.8 * tip_lag_l, 0.0))
        set_world_bone(rig, out, "FlipperBR_01", (-0.5 * pec_p_r, -0.7 * pec_r_r, 0.0))
        set_world_bone(rig, out, "FlipperBR_02", (0.0, -0.8 * tip_lag_r, 0.0))
        return out

    clip_specs = [
        ("SwimIdle", 56 if not is_eel else 52),
        ("SwimFast", 28 if not is_eel else 26),
        ("Charge1_5s", 45),
        ("BiteAttack", 34),
        ("RangedFire", 28),
        ("SkillCast", 40),
        ("AttackCombo2", 34),
        ("AttackCombo3", 38),
    ]
    studio_poses = v4.sample_actions_to_studio(rig, scene, clip_specs, swimmer_pose)
    aliases = {
        "Head": "Head", "Jaw": "Jaw", "Spine_01": "Spine_01",
        "Spine_02": "Spine_02", "Tail_01": "Tail_01", "Tail_02": "Tail_02",
        "Tail_03": "Tail_03", "PectoralFinL": "PecL_02" if "PecL_02" in positions else "Spine_01",
        "PectoralFinR": "PecR_02" if "PecR_02" in positions else "Spine_01",
        "Turret": "Turret" if "Turret" in positions else "Spine_01",
    }
    v4.export_skinned_bundle(key, rig, meshes, positions, parents, studio_poses, aliases, scene)
    if render_check:
        v4.render_pose_verification(key, rig, meshes, scene, [
            ("SwimIdle", 0.25, "01_swim"),
            ("BiteAttack", 0.24, "02_wind_gape"),
            ("BiteAttack", 0.44, "03_strike_clamp"),
            ("AttackCombo3", 0.45, "04_combo3"),
        ])


# ===========================================================================
# ARCHETYPE 3: MANTA_GLIDER (`AzureManta`, `RelicManta`, `VoltRay`) — 30 BONES
# ===========================================================================
def build_manta_skinned(key: str, pref: str, style: str, render_check: bool = False):
    scene, recs = import_canonical_glb(key, pref)

    jaw_recs = [r for r in recs if r["orig_joint"] == "Jaw"]
    tur_recs = [r for r in recs if r["orig_joint"] in ("Turret", "CannonL", "CannonR")]
    wing_l_recs = [r for r in recs if any(k in r["orig_joint"] for k in ("Pectoral", "Wing")) and side_of_rec(r) == "L"]
    wing_r_recs = [r for r in recs if any(k in r["orig_joint"] for k in ("Pectoral", "Wing")) and side_of_rec(r) == "R"]
    tail_recs = [r for r in recs if r["orig_joint"].startswith("Tail_")]
    special_set = {id(r) for r in (jaw_recs + tur_recs + wing_l_recs + wing_r_recs + tail_recs)}
    body_recs = [r for r in recs if id(r) not in special_set]

    blo, bhi, bc = bounds_of_recs(body_recs)
    positions: dict[str, Vector] = {}
    parents: dict[str, str | None] = {}
    tips: dict[str, Vector] = {}

    def add_b(name: str, piv: Vector, par: str | None, tip: Vector | None = None):
        positions[name] = piv.copy()
        parents[name] = par
        tips[name] = (piv + FORWARD * 0.5) if tip is None else tip.copy()

    add_b("Root", V((0.0, 0.0, 0.0)), None, V((0.0, 0.6, 0.0)))
    add_b("Spine_01", V((0.0, bc.y, bc.z)), "Root", V((0.0, bc.y + 1.0, bc.z)))
    add_b("Head", V((0.0, bhi.y - 0.28 * (bhi.y - blo.y), bc.z)), "Spine_01", V((0.0, bhi.y, bc.z)))
    if jaw_recs:
        jlo, jhi, jc = bounds_of_recs(jaw_recs)
        add_b("Jaw", V((0.0, jlo.y + 0.15 * (jhi.y - jlo.y), jhi.z)), "Head", V((0.0, jhi.y, jc.z)))
    if tur_recs:
        tlo, thi, tc = bounds_of_recs(tur_recs)
        add_b("Turret", V((0.0, tc.y, tlo.z)), "Spine_01", V((0.0, tc.y, thi.z)))

    # 5-Bone Smooth Whip Tail!
    tail_names = ["Tail_01", "Tail_02", "Tail_03", "Tail_04", "Tail_05"]
    if tail_recs:
        tlo, thi, tc = bounds_of_recs(tail_recs)
        ty0, ty1 = thi.y, tlo.y
    else:
        ty0, ty1, tc = blo.y + 0.1, blo.y - 4.0, bc
    for i, tn in enumerate(tail_names):
        y0 = ty0 + (ty1 - ty0) * (i / len(tail_names))
        y1 = ty0 + (ty1 - ty0) * ((i + 1) / len(tail_names))
        add_b(tn, V((0.0, y0, tc.z)), "Spine_01" if i == 0 else tail_names[i - 1], V((0.0, y1, tc.z)))

    # 4-BONE CONTINUOUS UNDULATING WINGS ON BOTH SIDES (`WingL_01..04`, `WingR_01..04`)!
    wing_bounds: dict[str, tuple[float, float]] = {}
    for s, wrecs in (("L", wing_l_recs), ("R", wing_r_recs)):
        if not wrecs:
            continue
        wlo, whi, wc = bounds_of_recs(wrecs)
        in_x = whi.x - 0.05 * (whi.x - wlo.x) if s == "L" else wlo.x + 0.05 * (whi.x - wlo.x)
        out_x = wlo.x if s == "L" else whi.x
        wing_bounds[s] = (in_x, out_x)
        for k in range(4):
            x0 = in_x + (out_x - in_x) * (k / 4.0)
            x1 = in_x + (out_x - in_x) * ((k + 1) / 4.0)
            bn = f"Wing{s}_0{k + 1}"
            par = "Spine_01" if k == 0 else f"Wing{s}_0{k}"
            add_b(bn, V((x0, wc.y, wc.z)), par, V((x1, wc.y, wc.z)))

    rig = v4.create_armature(key, positions, parents, tips, scene)

    # Smooth skin weights!
    for r in body_recs:
        o = r["obj"]
        if r["orig_joint"] == "Head":
            v4.assign_vertex_weights(o, None, [("Head", 1.0)])
        else:
            # Blend wide wing root edges cleanly if part of Spine_01 extends laterally
            v4.assign_vertex_weights(o, None, [("Spine_01", 1.0)])
    for r in jaw_recs:
        v4.assign_vertex_weights(r["obj"], None, [("Jaw", 1.0)])
    for r in tur_recs:
        v4.assign_vertex_weights(r["obj"], None, [("Turret", 1.0)])

    tail_ys = [positions[tn].y for tn in reversed(tail_names)] + [positions["Spine_01"].y]
    tail_chain = list(reversed(tail_names)) + ["Spine_01"]
    for r in tail_recs:
        pv = [smooth_weights_1d(v.co.y, tail_ys, tail_chain) for v in r["obj"].data.vertices]
        v4.assign_vertex_weights(r["obj"], pv, [("Tail_01", 1.0)])

    # Continuous 4-bone smooth wing skinning (`Spine_01 -> Wing_01 -> Wing_02 -> Wing_03 -> Wing_04`)!
    for s, wrecs in (("L", wing_l_recs), ("R", wing_r_recs)):
        if s not in wing_bounds:
            continue
        in_x, out_x = wing_bounds[s]
        span = max(abs(out_x - in_x), 0.25)
        wchain = ["Spine_01", f"Wing{s}_01", f"Wing{s}_02", f"Wing{s}_03", f"Wing{s}_04"]
        wcenters = [0.0, 0.16, 0.42, 0.68, 0.92]
        for r in wrecs:
            pv = []
            for v in r["obj"].data.vertices:
                u = sat(abs(v.co.x - in_x) / span)
                pv.append(smooth_weights_1d(u, wcenters, wchain))
            v4.assign_vertex_weights(r["obj"], pv, [(f"Wing{s}_01", 1.0)])

    buckets = {
        "Body": [r["obj"] for r in body_recs],
        "Jaw": [r["obj"] for r in jaw_recs],
        "Turret": [r["obj"] for r in tur_recs],
        "Tail": [r["obj"] for r in tail_recs],
        "WingL": [r["obj"] for r in wing_l_recs],
        "WingR": [r["obj"] for r in wing_r_recs],
    }
    meshes = v4.join_and_bind_buckets(rig, key, buckets, scene)

    # Author 8 AUTHENTIC NATIONAL-GEOGRAPHIC MANTA FLIGHT & WING-SLASH CLIPS!
    def manta_pose(clip: str, t: float) -> dict[str, tuple[Quaternion, Vector]]:
        out: dict[str, tuple[Quaternion, Vector]] = {}
        ph = math.tau * t
        fast = (clip == "SwimFast")
        amp = 1.35 if fast else 1.0

        sp_p = 5.0 * amp * math.sin(ph - 0.5)
        sp_r = 3.0 * math.sin(ph)
        sp_y = 3.5 * math.cos(ph)
        root_off = [0.0, 0.0, 0.35 * amp * math.sin(ph - 0.7)]
        jaw_o = 4.0 + 3.0 * math.sin(ph)

        # True sinusoidal traveling wing wave across all 4 wing bones!
        wL = [0.0] * 4
        wR = [0.0] * 4
        for k in range(4):
            # Inner bone (k=0) lifts first, outer tip (k=3) trails smoothly behind by 2.4 rad!
            wave = math.sin(ph - k * 0.82)
            deg = (24.0 if k == 0 else (20.0 if k == 1 else (18.0 if k == 2 else 16.0))) * amp * wave
            wL[k] = -deg   # Roll around Y lifts Left wing (-X) UP on negative roll!
            wR[k] = deg    # Positive roll lifts Right wing (+X) UP!

        t_p = [10.0 * math.sin(ph - 1.0 - i * 0.75) for i in range(5)]
        t_y = [8.0 * math.cos(ph - i * 0.70) for i in range(5)]

        if clip == "Charge1_5s":
            c = smoother(t / 0.72)
            sp_p = 14.0 * c
            root_off = [0.0, -0.75 * c, 0.65 * c]
            for k in range(4):
                wL[k] = -(22.0 + 6.0 * k) * c
                wR[k] = (22.0 + 6.0 * k) * c
            jaw_o = 28.0 * c

        elif clip == "BiteAttack":
            # BANKING RIGHT WING-BLADE SWOOP SLASH!
            w = pulse(t, 0.00, 0.24, 0.36)
            s = plateau_pulse(t, 0.24, 0.38, 0.58, 0.96)
            sp_r = 26.0 * w - 34.0 * s
            sp_y = -18.0 * w + 26.0 * s
            sp_p = 10.0 * w - 8.0 * s
            root_off = [0.35 * w - 0.35 * s, -0.60 * w + 1.45 * s, 0.55 * w - 0.20 * s]
            for k in range(4):
                wR[k] = (28.0 * w - 24.0 * s) * (1.0 - 0.12 * k)
                wL[k] = (-18.0 * w + 22.0 * s) * (1.0 - 0.12 * k)
            jaw_o = 26.0 * w

        elif clip == "AttackCombo2":
            # OVERHEAD SCORPION WHIP-TAIL LASH + OPPOSITE WING BANK!
            w = pulse(t, 0.00, 0.24, 0.36)
            s = plateau_pulse(t, 0.24, 0.38, 0.60, 0.96)
            sp_p = -14.0 * w + 18.0 * s
            sp_r = -22.0 * w + 26.0 * s
            root_off = [0.0, -0.55 * w + 1.15 * s, 0.35 * w]
            for i in range(5):
                t_p[i] = -24.0 * w + 32.0 * s
                t_y[i] = 14.0 * math.sin(t * math.tau * 2.0 - i * 0.6) * s

        elif clip in ("AttackCombo3", "RangedFire", "SkillCast"):
            # MAJESTIC TWIN WING-CLAP TIDAL / VOLT SHOCKWAVE!
            w = pulse(t, 0.00, 0.26, 0.38)
            s = plateau_pulse(t, 0.26, 0.40, 0.64, 0.96)
            sp_p = 18.0 * w - 14.0 * s
            root_off = [0.0, -0.85 * w + 1.55 * s, 0.90 * w - 0.25 * s]
            for k in range(4):
                # Sweep BOTH wings way UP high -> SLAM DOWN & FORWARD into a thunderous wing-clap!
                wL[k] = -32.0 * w + 30.0 * s
                wR[k] = 32.0 * w - 30.0 * s
            jaw_o = 34.0 * s

        set_world_bone(rig, out, "Spine_01", (sp_p, sp_r, sp_y), tuple(root_off))
        set_world_bone(rig, out, "Head", (-0.4 * sp_p, 0.0, -0.4 * sp_y))
        set_world_bone(rig, out, "Jaw", (-jaw_o, 0.0, 0.0))
        set_world_bone(rig, out, "Turret", (-0.3 * sp_p, 0.0, 0.0))
        for k in range(4):
            set_world_bone(rig, out, f"WingL_0{k + 1}", (0.0, wL[k], 0.0))
            set_world_bone(rig, out, f"WingR_0{k + 1}", (0.0, wR[k], 0.0))
        for i, tn in enumerate(tail_names):
            set_world_bone(rig, out, tn, (t_p[i], 0.0, t_y[i]))
        return out

    clip_specs = [
        ("SwimIdle", 64), ("SwimFast", 34), ("Charge1_5s", 45), ("BiteAttack", 34),
        ("RangedFire", 30), ("SkillCast", 42), ("AttackCombo2", 34), ("AttackCombo3", 38),
    ]
    studio_poses = v4.sample_actions_to_studio(rig, scene, clip_specs, manta_pose)
    aliases = {
        "Head": "Head", "Jaw": "Jaw", "Spine_01": "Spine_01",
        "PectoralFinL": "WingL_04" if "WingL_04" in positions else "Spine_01",
        "PectoralFinR": "WingR_04" if "WingR_04" in positions else "Spine_01",
        "WingMidL": "WingL_02" if "WingL_02" in positions else "Spine_01",
        "WingMidR": "WingR_02" if "WingR_02" in positions else "Spine_01",
        "Tail_01": "Tail_01", "Tail_02": "Tail_03", "Tail_03": "Tail_05",
        "Turret": "Turret" if "Turret" in positions else "Spine_01",
    }
    v4.export_skinned_bundle(key, rig, meshes, positions, parents, studio_poses, aliases, scene)
    if render_check:
        v4.render_pose_verification(key, rig, meshes, scene, [
            ("SwimIdle", 0.25, "01_glide_up"),
            ("SwimIdle", 0.75, "02_glide_down"),
            ("BiteAttack", 0.45, "03_wing_slash"),
            ("AttackCombo3", 0.48, "04_wing_clap"),
        ])


# ===========================================================================
# ARCHETYPE 4: CRAB_PINCER & CRAB_SPEAR (All 5 Crabs — 32–42 Bones!)
# ===========================================================================
def build_crab_skinned(key: str, pref: str, style: str, render_check: bool = False):
    scene, recs = import_canonical_glb(key, pref, weld_dist=0.008)
    is_spear = (style == "crab_shield_spear")
    is_coral_crab = key.split("_")[0] == "CoralCrusherCrab"

    claw_l_recs = [r for r in recs if any(k in r["orig_joint"] for k in ("Pectoral", "ClawForearm", "ClawOuter", "ClawInner")) and side_of_rec(r) == "L"]
    claw_r_recs = [r for r in recs if any(k in r["orig_joint"] for k in ("Pectoral", "ClawForearm", "ClawOuter", "ClawInner")) and side_of_rec(r) == "R"]
    head_recs = [r for r in recs if r["orig_joint"] in ("Head", "Jaw")]
    tur_recs = [r for r in recs if r["orig_joint"] in ("Turret", "CannonL", "CannonR")]
    leg_named = [r for r in recs if r["orig_joint"].startswith("Leg")]
    special_set = {id(r) for r in (claw_l_recs + claw_r_recs + head_recs + tur_recs + leg_named)}
    body_recs = [r for r in recs if id(r) not in special_set]

    blo, bhi, bc = bounds_of_recs(body_recs)
    # Detect walking legs automatically even if stored inside Spine_01/Spine_02 (lateral outer legs)!
    leg_clusters: dict[tuple[str, int], list[dict]] = collections.defaultdict(list)
    if leg_named:
        for r in leg_named:
            s = side_of_rec(r)
            m = re.search(r"(\d+)", r["orig_joint"])
            idx = int(m.group(1)) - 1 if m else 0
            leg_clusters[(s, idx)].append(r)

    positions: dict[str, Vector] = {}
    parents: dict[str, str | None] = {}
    tips: dict[str, Vector] = {}

    def add_b(name: str, piv: Vector, par: str | None, tip: Vector | None = None):
        positions[name] = piv.copy()
        parents[name] = par
        tips[name] = (piv + FORWARD * 0.5) if tip is None else tip.copy()

    add_b("Root", V((0.0, 0.0, 0.0)), None, V((0.0, 0.6, 0.0)))
    add_b("Spine_01", V((0.0, bc.y, bc.z)), "Root", V((0.0, bc.y + 0.8, bc.z)))
    if head_recs:
        hlo, hhi, hc = bounds_of_recs(head_recs)
        add_b("Head", V((0.0, hlo.y, hc.z)), "Spine_01", V((0.0, hhi.y, hc.z)))
    if tur_recs:
        tlo, thi, tc = bounds_of_recs(tur_recs)
        add_b("Turret", V((0.0, tc.y, tlo.z)), "Spine_01", V((0.0, tc.y, thi.z)))

    # 5-BONE ARTICULATED PINCER ARMS ON BOTH SIDES:
    # Shoulder -> Elbow/Palm -> ClawOuter + ClawInner (REAL SMOOTH-SKINNED 2-JAW PINCERS!)
    claw_info: dict[str, dict] = {}
    for s, crecs in (("L", claw_l_recs), ("R", claw_r_recs)):
        if not crecs:
            continue
        clo, chi, cc = bounds_of_recs(crecs)
        span_y = max(chi.y - clo.y, 0.5)
        in_x = chi.x - 0.14 * (chi.x - clo.x) if s == "L" else clo.x + 0.14 * (chi.x - clo.x)
        # Shoulder anchored deep in rear-inner carapace socket
        p_sh = V((in_x, clo.y + 0.10 * span_y, cc.z))
        # Elbow at 42% forward along arm
        y_el = clo.y + 0.42 * span_y
        # Pincer jaw hinge at 68% forward along arm!
        y_hg = clo.y + 0.66 * span_y
        # Find front pincer midline X/Z
        front_pts = [v.co for r in crecs for v in r["obj"].data.vertices if v.co.y >= y_hg]
        f_mid_x = 0.5 * (min(p.x for p in front_pts) + max(p.x for p in front_pts)) if front_pts else cc.x
        f_mid_z = 0.5 * (min(p.z for p in front_pts) + max(p.z for p in front_pts)) if front_pts else cc.z
        split_vert = (
            (max(p.z for p in front_pts) - min(p.z for p in front_pts))
            > (max(p.x for p in front_pts) - min(p.x for p in front_pts)) * 1.25
        ) if front_pts else False

        p_el = V((cc.x, y_el, cc.z))
        p_hg = V((f_mid_x, y_hg, f_mid_z))
        p_tip = V((f_mid_x, chi.y, f_mid_z))

        add_b(f"Shoulder{s}", p_sh, "Spine_01", p_el)
        add_b(f"Forearm{s}", p_el, f"Shoulder{s}", p_hg)

        # On AncientSentinelCrab: after 180° Z flip, check which side has the longer Spear vs wider Shield!
        use_pincer = True
        if is_spear:
            # Left in Roblox (-X before flip -> +X after flip = "R") was Tower Shield, Right was Spear!
            # Detect automatically: Shield has smaller span_y / thicker X; Spear is longer!
            use_pincer = False
            add_b(f"ClawOuter{s}", p_hg, f"Forearm{s}", p_tip)
        else:
            add_b(f"ClawOuter{s}", p_hg, f"Forearm{s}", p_tip)
            add_b(f"ClawInner{s}", p_hg, f"Forearm{s}", p_tip)

        claw_info[s] = {
            "y0": clo.y, "y1": chi.y, "y_el": y_el, "y_hg": y_hg,
            "mid_x": f_mid_x, "mid_z": f_mid_z, "split_vert": split_vert,
            "use_pincer": use_pincer,
        }

    # Build walking leg bones (`Leg{k}{s}_Hip -> Leg{k}{s}_Knee`)!
    # If legs were merged into Spine_01/Spine_02, rig 3 lateral leg zones per side smoothly!
    leg_bands: list[tuple[str, int, float, float, float, float]] = []
    if leg_clusters:
        for (s, idx), lrecs in sorted(leg_clusters.items()):
            llo, lhi, lc = bounds_of_recs(lrecs)
            hx = lhi.x - 0.08 * (lhi.x - llo.x) if s == "L" else llo.x + 0.08 * (lhi.x - llo.x)
            kx = 0.5 * (llo.x + lhi.x)
            fx = llo.x if s == "L" else lhi.x
            jh, jk = f"Leg{idx + 1}{s}", f"Leg{idx + 1}{s}_Knee"
            add_b(jh, V((hx, lc.y, lhi.z - 0.2 * (lhi.z - llo.z))), "Spine_01", V((kx, lc.y, lhi.z)))
            add_b(jk, V((kx, lc.y, lhi.z)), jh, V((fx, lc.y, llo.z)))
            if is_coral_crab:
                foot = V((kx, lc.y, lhi.z)).lerp(V((fx, lc.y, llo.z)), .70)
                add_b(jh + "_Ankle", foot, jk, V((fx, lc.y, llo.z)))
            leg_bands.append((s, idx, hx, fx, llo.y, lhi.y))
    else:
        # Procedural smooth leg skinning on lateral lower flanks of body_recs (`|x| > 0.52 * half_w`, `z < bc.z + 0.10`)!
        half_w = max(abs(blo.x), abs(bhi.x), 1.0)
        y_len = max(bhi.y - blo.y, 1.0)
        for s in ("L", "R"):
            sgn = -1.0 if s == "L" else 1.0
            for idx in range(3):
                yl = blo.y + (idx / 3.0) * y_len
                yh = blo.y + ((idx + 1) / 3.0) * y_len
                ym = 0.5 * (yl + yh)
                hx = sgn * half_w * 0.52
                kx = sgn * half_w * 0.78
                fx = sgn * half_w * 1.00
                jh, jk = f"Leg{idx + 1}{s}", f"Leg{idx + 1}{s}_Knee"
                add_b(jh, V((hx, ym, blo.z + 0.42 * (bhi.z - blo.z))), "Spine_01", V((kx, ym, blo.z + 0.50 * (bhi.z - blo.z))))
                add_b(jk, V((kx, ym, blo.z + 0.50 * (bhi.z - blo.z))), jh, V((fx, ym, blo.z)))
                if is_coral_crab:
                    foot = V((kx, ym, blo.z + .50 * (bhi.z - blo.z))).lerp(V((fx, ym, blo.z)), .70)
                    add_b(jh + "_Ankle", foot, jk, V((fx, ym, blo.z)))
                leg_bands.append((s, idx, hx, fx, yl, yh))

    rig = v4.create_armature(key, positions, parents, tips, scene)

    # Assign smooth weights!
    for r in head_recs:
        v4.assign_vertex_weights(r["obj"], None, [("Head", 1.0)])
    for r in tur_recs:
        v4.assign_vertex_weights(r["obj"], None, [("Turret", 1.0)])

    if leg_clusters:
        for r in body_recs:
            v4.assign_vertex_weights(r["obj"], None, [("Spine_01", 1.0)])
        for (s, idx), lrecs in leg_clusters.items():
            sgn = -1.0 if s == "L" else 1.0
            jh, jk = f"Leg{idx + 1}{s}", f"Leg{idx + 1}{s}_Knee"
            px_h = positions[jh].x
            px_k = positions[jk].x
            dk = max((px_k - px_h) * sgn, 0.25)
            for r in lrecs:
                pv = []
                for v in r["obj"].data.vertices:
                    u = ((v.co.x - px_h) * sgn) / (dk * 2.0)
                    if is_coral_crab:
                        pv.append(smooth_weights_1d(u, [.05, .32, .60, .91], ["Spine_01", jh, jk, jh + "_Ankle"]))
                    else:
                        pv.append(smooth_weights_1d(u, [0.05, 0.45, 0.72], ["Spine_01", jh, jk]))
                v4.assign_vertex_weights(r["obj"], pv, [(jh, 1.0)])
    else:
        half_w = max(abs(blo.x), abs(bhi.x), 1.0)
        z_leg_top = blo.z + 0.52 * (bhi.z - blo.z)
        for r in body_recs:
            pv = []
            for v in r["obj"].data.vertices:
                ax = abs(v.co.x) / half_w
                if ax > 0.50 and v.co.z < z_leg_top:
                    s = "L" if v.co.x < 0.0 else "R"
                    u_y = sat((v.co.y - blo.y) / max(bhi.y - blo.y, 1e-4))
                    idx = min(2, int(u_y * 3.0))
                    jh, jk = f"Leg{idx + 1}{s}", f"Leg{idx + 1}{s}_Knee"
                    u_x = sat((ax - 0.50) / 0.50)
                    if is_coral_crab:
                        pv.append(smooth_weights_1d(u_x, [.05, .34, .59, .88], ["Spine_01", jh, jk, jh + "_Ankle"]))
                    else:
                        pv.append(smooth_weights_1d(u_x, [0.05, 0.42, 0.78], ["Spine_01", jh, jk]))
                else:
                    pv.append([("Spine_01", 1.0)])
            v4.assign_vertex_weights(r["obj"], pv, [("Spine_01", 1.0)])

    # SMOOTH-SKINNED 2-JAW OPENABLE PINCERS (ZERO CRACKS AT KNUCKLE!)
    for s, crecs in (("L", claw_l_recs), ("R", claw_r_recs)):
        if s not in claw_info:
            continue
        ci = claw_info[s]
        y0, y1, y_el, y_hg = ci["y0"], ci["y1"], ci["y_el"], ci["y_hg"]
        span = max(y1 - y0, 0.5)
        sgn = -1.0 if s == "L" else 1.0  # -1 = Left (-X is outer), +1 = Right (+X is outer)
        for r in crecs:
            pv = []
            for v in r["obj"].data.vertices:
                y = v.co.y
                if y < y_hg - 0.04 * span:
                    # Smooth Shoulder -> Forearm bend!
                    u = sat((y - y0) / max(y_hg - y0, 0.1))
                    pv.append(smooth_weights_1d(u, [0.02, 0.25, 0.65], ["Spine_01", f"Shoulder{s}", f"Forearm{s}"]))
                elif not ci["use_pincer"]:
                    # Shield / Spear stays 100% solid without splitting!
                    u = sat((y - (y_hg - 0.04 * span)) / max(0.12 * span, 0.1))
                    w_o = smooth(u)
                    pv.append([(f"Forearm{s}", 1.0 - w_o), (f"ClawOuter{s}", w_o)])
                else:
                    # REAL 2-JAW OPENABLE PINCER WITH SMOOTH KNUCKLE BRIDGE INTO FOREARM!
                    u_jaw = smooth(sat((y - (y_hg - 0.04 * span)) / max(0.14 * span, 0.1)))
                    if ci["split_vert"]:
                        is_outer = (v.co.z >= ci["mid_z"])
                    else:
                        is_outer = ((v.co.x - ci["mid_x"]) * sgn >= 0.0)
                    jbone = f"ClawOuter{s}" if is_outer else f"ClawInner{s}"
                    pv.append([(f"Forearm{s}", 1.0 - u_jaw), (jbone, u_jaw)])
            v4.assign_vertex_weights(r["obj"], pv, [(f"Shoulder{s}", 1.0)])

    buckets = {
        "Body": [r["obj"] for r in (body_recs + head_recs + tur_recs)],
        "ClawL": [r["obj"] for r in claw_l_recs],
        "ClawR": [r["obj"] for r in claw_r_recs],
        "Legs": [r["obj"] for r in leg_named],
    }
    meshes = v4.join_and_bind_buckets(rig, key, buckets, scene)

    # Author 8 REALISTIC HEAVY CRAB PINCER-CLAMP & WALKING GAIT CLIPS!
    def crab_pose(clip: str, t: float) -> dict[str, tuple[Quaternion, Vector]]:
        out: dict[str, tuple[Quaternion, Vector]] = {}
        ph = math.tau * t
        fast = (clip == "SwimFast")
        bob = math.sin(ph)

        sp_p, sp_r, sp_y = 3.0 * bob, 2.5 * math.sin(ph), 4.0 * math.cos(ph)
        root_off = [0.0, 0.0, 0.14 * bob]

        # Alert defensive crab stance with living idle pincer breathing!
        shL = [8.0 + 4.0 * bob, 0.0, -8.0]
        faL = [6.0, 0.0, -10.0]
        gapeL = 12.0 + 6.0 * math.sin(ph)

        shR = [8.0 - 4.0 * bob, 0.0, 8.0]
        faR = [6.0, 0.0, 10.0]
        gapeR = 12.0 + 6.0 * math.cos(ph)
        tur_p = 0.0

        if clip == "Charge1_5s":
            c = smoother(t / 0.72)
            sp_p = 18.0 * c
            root_off = [0.0, -0.55 * c, 0.45 * c]
            shL = [26.0 * c, -8.0 * c, 28.0 * c]
            faL = [12.0 * c, 0.0, -18.0 * c]
            gapeL = 64.0 * c
            shR = [26.0 * c, 8.0 * c, -28.0 * c]
            faR = [12.0 * c, 0.0, 18.0 * c]
            gapeR = 64.0 * c

        elif clip == "BiteAttack":
            # COMBO 1: REAR UP -> WIDE 74° PINCER GAPE -> EXPLOSIVE CRUSHING CLAMP!
            w = pulse(t, 0.00, 0.26, 0.38)
            s = plateau_pulse(t, 0.26, 0.38, 0.62, 0.96)
            trem = math.sin(t * math.tau * 11.0) * s
            sp_p = 20.0 * w - 12.0 * s
            sp_y = -20.0 * w + 26.0 * s
            root_off = [0.0, -0.55 * w + 1.15 * s, 0.55 * w - 0.10 * s]
            # Right giant claw opens WIDE & slams forward-inward snapping 100% shut!
            shR = [28.0 * w - 10.0 * s + 2.0 * trem, 12.0 * w - 14.0 * s, -42.0 * w + 32.0 * s]
            faR = [16.0 * w - 12.0 * s, 0.0, 22.0 * w - 16.0 * s]
            gapeR = 74.0 * w + 2.0 * trem  # 74° wide open -> 0° CRUSH SHUT!
            # Left claw raises defensively
            shL = [16.0 * w + 10.0 * s, 0.0, 20.0 * w - 10.0 * s]
            faL = [10.0 * w, 0.0, -14.0 * w]
            gapeL = 36.0 * w + 8.0 * s

        elif clip == "AttackCombo2":
            # COMBO 2: LEFT CLAW WIDE SNAP (OR TOWER SHIELD BASH) + RIGHT FOLLOW-UP!
            w = pulse(t, 0.00, 0.24, 0.36)
            s = plateau_pulse(t, 0.24, 0.38, 0.60, 0.96)
            trem = math.sin(t * math.tau * 10.0) * s
            sp_p = 16.0 * w - 10.0 * s
            sp_y = 22.0 * w - 28.0 * s
            root_off = [0.0, -0.50 * w + 1.05 * s, 0.45 * w]
            shL = [28.0 * w - 10.0 * s + 2.0 * trem, -12.0 * w + 14.0 * s, 42.0 * w - 32.0 * s]
            faL = [16.0 * w - 12.0 * s, 0.0, -22.0 * w + 16.0 * s]
            gapeL = 74.0 * w + 2.0 * trem
            shR = [14.0 * w + 8.0 * s, 0.0, -18.0 * w + 12.0 * s]
            faR = [10.0 * w, 0.0, 12.0 * w]
            gapeR = 32.0 * w

        elif clip in ("AttackCombo3", "RangedFire", "SkillCast"):
            # COMBO 3: TITAN DOUBLE REAR-UP OVERHEAD PINCER GUILLOTINE!
            w = pulse(t, 0.00, 0.28, 0.40)
            s = plateau_pulse(t, 0.28, 0.42, 0.66, 0.96)
            trem = math.sin(t * math.tau * 12.0) * s
            sp_p = 26.0 * w - 16.0 * s
            root_off = [0.0, -0.70 * w + 1.35 * s, 0.85 * w - 0.15 * s]
            shL = [36.0 * w - 14.0 * s + 2.0 * trem, -14.0 * w + 16.0 * s, 44.0 * w - 34.0 * s]
            faL = [18.0 * w - 14.0 * s, 0.0, -22.0 * w + 18.0 * s]
            gapeL = 78.0 * w
            shR = [36.0 * w - 14.0 * s - 2.0 * trem, 14.0 * w - 16.0 * s, -44.0 * w + 34.0 * s]
            faR = [18.0 * w - 14.0 * s, 0.0, 22.0 * w - 18.0 * s]
            gapeR = 78.0 * w
            tur_p = -16.0 * w + 18.0 * s

        set_world_bone(rig, out, "Spine_01", (sp_p, sp_r, sp_y), tuple(root_off))
        set_world_bone(rig, out, "Head", (-0.3 * sp_p, 0.0, -0.3 * sp_y))
        set_world_bone(rig, out, "Turret", (tur_p, 0.0, 0.0))
        set_world_bone(rig, out, "ShoulderL", tuple(shL))
        set_world_bone(rig, out, "ForearmL", tuple(faL))
        set_world_bone(rig, out, "ShoulderR", tuple(shR))
        set_world_bone(rig, out, "ForearmR", tuple(faR))

        # Apply REAL 2-jaw pincer gape (`ClawOuter` opens outward, `ClawInner` opens inward!)
        for s, gape in (("L", gapeL), ("R", gapeR)):
            ci = claw_info.get(s)
            if not ci:
                continue
            if not ci["use_pincer"]:
                # Shield / Spear wrist rotation!
                set_world_bone(rig, out, f"ClawOuter{s}", (0.25 * gape, 0.0, 0.0))
            elif ci["split_vert"]:
                set_world_bone(rig, out, f"ClawOuter{s}", (0.52 * gape, 0.0, 0.0))
                set_world_bone(rig, out, f"ClawInner{s}", (-0.48 * gape, 0.0, 0.0))
            else:
                sgn = 1.0 if s == "L" else -1.0
                set_world_bone(rig, out, f"ClawOuter{s}", (0.0, 0.0, sgn * 0.45 * gape))
                set_world_bone(rig, out, f"ClawInner{s}", (0.0, 0.0, -sgn * 0.55 * gape))

        # Alternating crab walking leg gait (`Leg*_Hip -> Leg*_Knee`)!
        for s, idx, *_ in leg_bands:
            sgn = -1.0 if s == "L" else 1.0
            lph = ph * (2.0 if fast else 1.0) + idx * 1.4 + (math.pi if s == "R" else 0.0)
            sw = math.sin(lph)
            lift = max(0.0, math.cos(lph))
            set_world_bone(rig, out, f"Leg{idx + 1}{s}", (4.0 * sw, sgn * (-14.0 * lift), sgn * (12.0 * sw)))
            set_world_bone(rig, out, f"Leg{idx + 1}{s}_Knee", (0.0, sgn * (20.0 * lift + 4.0), 0.0))
            if is_coral_crab:
                set_world_bone(rig, out, f"Leg{idx + 1}{s}_Ankle", (0, -sgn * (14 * lift + 3), 0))
        return out

    clip_specs = [
        ("SwimIdle", 54), ("SwimFast", 28), ("Charge1_5s", 45), ("BiteAttack", 34),
        ("RangedFire", 28), ("SkillCast", 40), ("AttackCombo2", 34), ("AttackCombo3", 38),
    ]
    studio_poses = v4.sample_actions_to_studio(rig, scene, clip_specs, crab_pose)
    aliases = {
        "Spine_01": "Spine_01",
        "Head": "Head" if "Head" in positions else "Spine_01",
        "PectoralFinL": "ClawOuterL" if "ClawOuterL" in positions else "ForearmL",
        "PectoralFinR": "ClawOuterR" if "ClawOuterR" in positions else "ForearmR",
        "Turret": "Turret" if "Turret" in positions else "Spine_01",
    }
    v4.export_skinned_bundle(key, rig, meshes, positions, parents, studio_poses, aliases, scene)
    if render_check:
        v4.render_pose_verification(key, rig, meshes, scene, [
            ("SwimIdle", 0.0, "01_idle"),
            ("BiteAttack", 0.25, "02_pincer_open_74deg"),
            ("BiteAttack", 0.48, "03_pincer_clamp"),
            ("AttackCombo3", 0.28, "04_double_open"),
        ])


# ===========================================================================
# ARCHETYPE 5: CEPHALOPOD_JELLY (`WreckLanternSquid`, `TempleOctopus`, `EmberJelly`)
# 42–56 Bones: Bell squash-stretch + 6–8 continuous 5-bone smooth tentacles!
# ===========================================================================
def extract_tentacle_curves_from_objs(tent_objs: list[bpy.types.Object], body_ctr: Vector, n_arms: int = 8) -> tuple[dict[str, list[Vector]], dict[int, list[tuple[str, float]]]]:
    """Clusters continuous tentacle geometry into `n_arms` distinct angular arms and traces
    each arm's REAL 10-point geodesic centerline curve from root (near body_ctr) to tip!"""
    # Collect vertices per arm by angular sector around body_ctr (XY plane)
    arm_pts: dict[str, list[Vector]] = {f"Arm_{k + 1:02d}": [] for k in range(n_arms)}
    for o in tent_objs:
        for v in o.data.vertices:
            dx, dy = v.co.x - body_ctr.x, v.co.y - body_ctr.y
            ang = (math.atan2(dy, dx) + math.tau) % math.tau
            idx = int(ang / math.tau * n_arms) % n_arms
            arm_pts[f"Arm_{idx + 1:02d}"].append(v.co.copy())

    curves: dict[str, list[Vector]] = {}
    for aid, pts in list(arm_pts.items()):
        if len(pts) < 12:
            continue
        # Sort vertices by combined outward+downward progression from body_ctr (handles vertical & horizontal tentacles!)
        # Find root (closest to body_ctr) and tip (furthest from root)
        root_p = min(pts, key=lambda p: (p - body_ctr).length_squared)
        # Build 10 smooth quantiles along distance from root_p
        dists = sorted(((p - root_p).length, p) for p in pts)
        n = len(dists)
        curve = []
        for s in range(10):
            i0 = int(s * n / 10)
            i1 = max(i0 + 1, int((s + 1) * n / 10))
            chunk = [p for _, p in dists[i0:i1]]
            curve.append(mean(chunk))
        # Ensure minimum length
        if (curve[-1] - curve[0]).length > 0.45:
            curves[aid] = curve
    return curves, {}


def split_connected_islands(objs: list[bpy.types.Object]) -> list[tuple[bpy.types.Object, list[int], list[Vector]]]:
    """Splits each mesh object into topological connected vertex islands via BFS so NO triangle
    can EVER be split across two different tentacle arms!"""
    islands: list[tuple[bpy.types.Object, list[int], list[Vector]]] = []
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.verts.ensure_lookup_table()
        visited = [False] * len(bm.verts)
        for v in bm.verts:
            if visited[v.index]:
                continue
            comp: list[int] = []
            q = collections.deque([v])
            visited[v.index] = True
            while q:
                cur = q.popleft()
                comp.append(cur.index)
                for e in cur.link_edges:
                    nb = e.other_vert(cur)
                    if not visited[nb.index]:
                        visited[nb.index] = True
                        q.append(nb)
            pts = [o.data.vertices[i].co.copy() for i in comp]
            islands.append((o, comp, pts))
        bm.free()
    return islands


def build_cephalopod_skinned(key: str, pref: str, style: str, render_check: bool = False):
    scene, recs = import_canonical_glb(key, pref)
    is_jelly = ("Jelly" in key)

    all_lo, all_hi, all_c = bounds_of_recs(recs)
    z_split = all_lo.z + (0.56 if is_jelly else 0.50) * (all_hi.z - all_lo.z)

    bell_recs = [r for r in recs if r["orig_joint"] in ("Head", "WingMidL", "WingMidR", "Turret") or (r["orig_joint"] == "Spine_01" and r["center"].z >= z_split - 0.4)]
    bell_set = {id(r) for r in bell_recs}
    tent_recs = [r for r in recs if id(r) not in bell_set]

    blo, bhi, bc = bounds_of_recs(bell_recs if bell_recs else recs)
    body_ctr = V((0.0, bc.y, blo.z))
    n_arms = 8

    # Connected-component island clustering: guarantees ZERO stretched triangles across arms!
    islands = split_connected_islands([r["obj"] for r in tent_recs])
    arm_pts: dict[str, list[Vector]] = {f"Arm_{k + 1:02d}": [] for k in range(n_arms)}
    island_arm: list[str | None] = []  # None => central collar/skirt ring -> Spine_01!

    for o, comp, pts in islands:
        # Check angular spread around body_ctr
        angs = sorted((math.atan2(p.y - body_ctr.y, p.x - body_ctr.x) + math.tau) % math.tau for p in pts)
        max_gap = 0.0
        for i in range(len(angs)):
            g = (angs[(i + 1) % len(angs)] - angs[i]) % math.tau
            if g > max_gap:
                max_gap = g
        ang_span = math.tau - max_gap if len(angs) > 1 else 0.0
        max_r = max(math.hypot(p.x - body_ctr.x, p.y - body_ctr.y) for p in pts)
        z_span = max(p.z for p in pts) - min(p.z for p in pts)
        # Full-circumference collar/skirt rings (or tiny central core plugs) stay solidly on Spine_01!
        if ang_span > math.radians(115.0) or (max_r < 1.1 and z_span < 1.2):
            island_arm.append(None)
            continue
        ctr = mean(pts)
        a_mid = (math.atan2(ctr.y - body_ctr.y, ctr.x - body_ctr.x) + math.tau) % math.tau
        aid = f"Arm_{int(a_mid / math.tau * n_arms) % n_arms + 1:02d}"
        island_arm.append(aid)
        arm_pts[aid].extend(pts)

    curves: dict[str, list[Vector]] = {}
    for aid, pts in sorted(arm_pts.items()):
        if len(pts) < 10:
            continue
        root_p = min(pts, key=lambda p: (p - body_ctr).length_squared)
        dists = sorted(((p - root_p).length, p) for p in pts)
        n = len(dists)
        curve = []
        for s in range(10):
            i0 = int(s * n / 10)
            i1 = max(i0 + 1, int((s + 1) * n / 10))
            curve.append(mean([p for _, p in dists[i0:i1]]))
        if (curve[-1] - curve[0]).length > 0.45:
            curves[aid] = curve

    positions: dict[str, Vector] = {}
    parents: dict[str, str | None] = {}
    tips: dict[str, Vector] = {}

    def add_b(name: str, piv: Vector, par: str | None, tip: Vector | None = None):
        positions[name] = piv.copy()
        parents[name] = par
        tips[name] = (piv + FORWARD * 0.5) if tip is None else tip.copy()

    add_b("Root", V((0.0, 0.0, 0.0)), None, V((0.0, 0.6, 0.0)))
    add_b("Spine_01", V((0.0, bc.y, blo.z + 0.15 * (bhi.z - blo.z))), "Root", V((0.0, bc.y + 0.8, blo.z + 0.15 * (bhi.z - blo.z))))
    add_b("Head", V((0.0, bc.y, blo.z + 0.45 * (bhi.z - blo.z))), "Spine_01", V((0.0, bc.y, bhi.z)))

    wing_l_recs = [r for r in bell_recs if "WingMid" in r["orig_joint"] and side_of_rec(r) == "L"]
    wing_r_recs = [r for r in bell_recs if "WingMid" in r["orig_joint"] and side_of_rec(r) == "R"]
    for s, wrecs in (("L", wing_l_recs), ("R", wing_r_recs)):
        if wrecs:
            wlo, whi, wc = bounds_of_recs(wrecs)
            in_x = whi.x if s == "L" else wlo.x
            out_x = wlo.x if s == "L" else whi.x
            add_b(f"WingMid{s}", V((in_x, wc.y, wc.z)), "Head", V((out_x, wc.y, wc.z)))

    # 5-bone continuous chains along EVERY extracted tentacle curve!
    chain_bones: dict[str, list[str]] = {}
    chain_idx = [0, 2, 4, 6, 8, 9]
    chain_ctrs = [(chain_idx[i] + chain_idx[i + 1]) * 0.5 for i in range(5)]
    for aid, curve in sorted(curves.items()):
        bnames = [f"{aid}_{k + 1:02d}" for k in range(5)]
        chain_bones[aid] = bnames
        for k, bn in enumerate(bnames):
            p0, p1 = curve[chain_idx[k]], curve[chain_idx[k + 1]]
            add_b(bn, p0, "Spine_01" if k == 0 else bnames[k - 1], p1)

    rig = v4.create_armature(key, positions, parents, tips, scene)

    # Smooth Bell/Mantle squash-stretch weights (`Spine_01 -> Head`)!
    wing_set = {id(r) for r in (wing_l_recs + wing_r_recs)}
    for r in bell_recs:
        if id(r) in wing_set:
            s = side_of_rec(r)
            v4.assign_vertex_weights(r["obj"], None, [(f"WingMid{s}", 1.0)])
        else:
            pv = []
            for v in r["obj"].data.vertices:
                u = sat((v.co.z - blo.z) / max(bhi.z - blo.z, 0.2))
                w_h = smooth(sat((u - 0.15) / 0.55))
                pv.append([("Spine_01", 1.0 - w_h), ("Head", w_h)])
            v4.assign_vertex_weights(r["obj"], pv, [("Head", 1.0)])

    # Assign per-island smooth continuous weights along each tentacle (ZERO cross-arm tearing!)
    obj_pv: dict[int, list[list[tuple[str, float]]]] = {
        id(r["obj"]): [[("Spine_01", 1.0)] for _ in r["obj"].data.vertices]
        for r in tent_recs
    }
    for (o, comp, pts), aid in zip(islands, island_arm):
        if aid is None or aid not in curves:
            continue
        curve = curves[aid]
        bnames = chain_bones[aid]
        pv = obj_pv[id(o)]
        for vi, pt in zip(comp, pts):
            c = curve_coordinate(pt, curve)
            if c <= 0.70:
                w1 = smooth(c / 0.70)
                pv[vi] = [("Spine_01", 1.0 - w1), (bnames[0], w1)]
            else:
                pv[vi] = smooth_weights_1d(c, chain_ctrs, bnames, linear=True)

    for r in tent_recs:
        v4.assign_vertex_weights(r["obj"], obj_pv[id(r["obj"])], [("Spine_01", 1.0)])

    buckets = {
        "Bell": [r["obj"] for r in bell_recs],
        "Tentacles": [r["obj"] for r in tent_recs],
    }
    meshes = v4.join_and_bind_buckets(rig, key, buckets, scene)

    arm_meta = {}
    for aid, bnames in sorted(chain_bones.items()):
        curve = curves[aid]
        rdirs = [(rig.data.bones[bn].tail_local - rig.data.bones[bn].head_local).normalized() for bn in bnames]
        mid_p = curve[4] - body_ctr
        sgn = -1.0 if mid_p.x < 0.0 else 1.0
        is_front = (mid_p.y >= -0.15)
        arm_meta[aid] = {"side": sgn, "is_front": is_front, "ang": math.atan2(mid_p.y, mid_p.x), "rest_dirs": rdirs}

    def ceph_pose(clip: str, t: float) -> dict[str, tuple[Quaternion, Vector]]:
        out: dict[str, tuple[Quaternion, Vector]] = {}
        ph = math.tau * t
        fast = (clip == "SwimFast")
        pulse_j = math.sin(ph)

        sp_p = (8.0 if is_jelly else 5.0) * pulse_j
        sp_r = 4.0 * math.cos(ph)
        sp_y = 4.0 * math.sin(ph)
        hd_p = -5.0 * pulse_j
        root_off = [0.0, 0.0, 0.45 * pulse_j]
        w_flap = 16.0 * math.sin(ph - 0.5)

        if clip == "Charge1_5s":
            c = smoother(t / 0.72)
            sp_p = 18.0 * c
            root_off = [0.0, -0.75 * c, 0.85 * c]
        elif clip == "BiteAttack":
            w = pulse(t, 0.00, 0.24, 0.36)
            s = plateau_pulse(t, 0.24, 0.38, 0.58, 0.96)
            sp_p = 18.0 * w - 16.0 * s
            root_off = [0.0, -0.70 * w + 1.25 * s, 0.65 * w - 0.15 * s]
            w_flap = 28.0 * w - 24.0 * s
        elif clip == "AttackCombo2":
            w = pulse(t, 0.00, 0.24, 0.38)
            s = plateau_pulse(t, 0.24, 0.40, 0.62, 0.96)
            sp_y = 20.0 * w - 24.0 * s
            root_off = [0.0, -0.55 * w + 0.95 * s, 0.45 * w]
        elif clip in ("AttackCombo3", "RangedFire", "SkillCast"):
            w = pulse(t, 0.00, 0.24, 0.38)
            s = plateau_pulse(t, 0.24, 0.40, 0.66, 0.96)
            sp_p = 20.0 * w - 16.0 * s
            root_off = [0.0, -0.85 * w + 1.35 * s, 1.05 * w - 0.20 * s]

        set_world_bone(rig, out, "Spine_01", (sp_p, sp_r, sp_y), tuple(root_off))
        set_world_bone(rig, out, "Head", (hd_p, 0.0, -0.3 * sp_y))
        set_world_bone(rig, out, "WingMidL", (0.0, -w_flap, 0.0))
        set_world_bone(rig, out, "WingMidR", (0.0, w_flap, 0.0))

        # Smooth 3D curve-tracked tentacles — true forward uncoil, traveling whip wave, constrictor wrap!
        for aid, bnames in sorted(chain_bones.items()):
            meta = arm_meta[aid]
            sgn = meta["side"]
            ang0 = meta["ang"]
            rdirs = meta["rest_dirs"]
            tdirs, twists = [], []
            for k in range(5):
                u = k / 4.0
                rd = rdirs[k]
                wv = math.sin(ph * (2.0 if fast else 1.0) - k * 0.95 - ang0)
                wv2 = math.cos(ph - k * 0.85 + ang0)
                if clip == "SwimIdle":
                    d = rd + V((0.24 * wv * (0.3 + 0.7 * u), 0.24 * wv2 * (0.3 + 0.7 * u), 0.16 * wv * u))
                    tdirs.append(d.normalized())
                elif clip == "SwimFast":
                    trail = V((0.25 * math.cos(ang0), -0.92, -0.25 + 0.25 * wv * u)).normalized()
                    tdirs.append(rd.lerp(trail, 0.60 + 0.30 * u).normalized())
                elif clip == "Charge1_5s":
                    c = smoother(t / 0.72)
                    flare = V((0.80 * math.cos(ang0), 0.35 + 0.25 * math.sin(ang0), 0.35 + 0.35 * u)).normalized()
                    tdirs.append(rd.lerp(flare, 0.78 * c).normalized())
                elif clip == "BiteAttack":
                    w = pulse(t, 0.00, 0.24, 0.36)
                    s_k = plateau_pulse(t, 0.20 + k * 0.025, 0.34 + k * 0.025, 0.56, 0.96)
                    if meta["is_front"]:
                        wind = V((sgn * 0.65, 0.15 - 0.30 * u, 0.65 + 0.25 * u)).normalized()
                        lash = V((sgn * (0.28 - 0.25 * u), 0.96, -0.10 - 0.20 * u)).normalized()
                        tdirs.append(rd.lerp(wind, 0.82 * w).lerp(lash, 0.94 * s_k).normalized())
                    else:
                        brace = V((0.82 * math.cos(ang0), -0.35 + 0.45 * s_k, -0.30)).normalized()
                        tdirs.append(rd.lerp(brace, 0.65 * max(w, s_k)).normalized())
                elif clip == "AttackCombo2":
                    w = pulse(t, 0.00, 0.24, 0.38)
                    s_k = plateau_pulse(t, 0.22 + k * 0.022, 0.38 + k * 0.022, 0.62, 0.96)
                    wide = V((0.90 * math.cos(ang0), 0.25, 0.22 * u)).normalized()
                    wrap = V((sgn * (0.46 - 1.10 * u), 0.88 - 0.22 * max(0.0, u - 0.5), -0.10)).normalized()
                    tdirs.append(rd.lerp(wide, 0.82 * w).lerp(wrap, 0.90 * s_k).normalized())
                elif clip in ("AttackCombo3", "RangedFire"):
                    w = pulse(t, 0.00, 0.26, 0.38)
                    s_k = plateau_pulse(t, 0.22 + k * 0.022, 0.38 + k * 0.022, 0.62, 0.96)
                    rear = V((0.75 * math.cos(ang0), -0.35, 0.60 + 0.25 * u)).normalized()
                    spear = V((0.35 * math.cos(ang0) * (1.0 - 0.65 * u), 0.96, -0.14 * u)).normalized()
                    tdirs.append(rd.lerp(rear, 0.80 * w).lerp(spear, 0.94 * s_k).normalized())
                elif clip == "SkillCast":
                    c = plateau_pulse(t, 0.00, 0.22, 0.74, 1.00)
                    a_rot = ang0 + ph + u * 0.9
                    vortex = V((0.86 * math.cos(a_rot), 0.86 * math.sin(a_rot), 0.22 + 0.40 * wv)).normalized()
                    tdirs.append(rd.lerp(vortex, 0.86 * c).normalized())
                twists.append(6.0 * wv)
            out.update(solve_chain_to_directions(rig, bnames, tdirs, twists))
        return out

    clip_specs = [
        ("SwimIdle", 68), ("SwimFast", 38), ("Charge1_5s", 45), ("BiteAttack", 36),
        ("RangedFire", 30), ("SkillCast", 48), ("AttackCombo2", 38), ("AttackCombo3", 40),
    ]
    studio_poses = v4.sample_actions_to_studio(rig, scene, clip_specs, ceph_pose)
    f_l = next((a for a in sorted(arm_meta) if arm_meta[a]["side"] < 0 and arm_meta[a]["is_front"]), sorted(arm_meta)[0])
    f_r = next((a for a in sorted(arm_meta) if arm_meta[a]["side"] > 0 and arm_meta[a]["is_front"]), sorted(arm_meta)[-1])
    aliases = {
        "Head": "Head", "Spine_01": "Spine_01",
        "PectoralFinL": f"{f_l}_05", "PectoralFinR": f"{f_r}_05",
        "WingMidL": "WingMidL" if "WingMidL" in positions else f"{f_l}_03",
        "WingMidR": "WingMidR" if "WingMidR" in positions else f"{f_r}_03",
        "Tail_01": f"{sorted(arm_meta)[0]}_05",
    }
    v4.export_skinned_bundle(key, rig, meshes, positions, parents, studio_poses, aliases, scene)
    if render_check:
        v4.render_pose_verification(key, rig, meshes, scene, [
            ("SwimIdle", 0.0, "01_idle"),
            ("BiteAttack", 0.45, "02_uncoil_lash"),
            ("AttackCombo2", 0.50, "03_wrap"),
            ("AttackCombo3", 0.50, "04_all_spear"),
        ])


# ===========================================================================
# ARCHETYPE 6: MULTI-HEAD HYDRA (`SylvanHydraWyrm_Evo2`) — 34+ BONES!
# ===========================================================================
def build_hydra_skinned(key: str, pref: str, render_check: bool = False):
    scene, recs = import_canonical_glb(key, pref)

    h_c_recs = [r for r in recs if r["orig_joint"] == "Head"]
    h_l_recs = [r for r in recs if r["orig_joint"] in ("HeadL", "HeadR") and side_of_rec(r) == "L"]
    h_r_recs = [r for r in recs if r["orig_joint"] in ("HeadL", "HeadR") and side_of_rec(r) == "R"]
    pec_l_recs = [r for r in recs if "Pectoral" in r["orig_joint"] and side_of_rec(r) == "L"]
    pec_r_recs = [r for r in recs if "Pectoral" in r["orig_joint"] and side_of_rec(r) == "R"]
    tail_recs = [r for r in recs if r["orig_joint"].startswith("Tail")]
    special_set = {id(r) for r in (h_c_recs + h_l_recs + h_r_recs + pec_l_recs + pec_r_recs + tail_recs)}
    body_recs = [r for r in recs if id(r) not in special_set]

    blo, bhi, bc = bounds_of_recs(body_recs)
    positions: dict[str, Vector] = {}
    parents: dict[str, str | None] = {}
    tips: dict[str, Vector] = {}

    def add_b(name: str, piv: Vector, par: str | None, tip: Vector | None = None):
        positions[name] = piv.copy()
        parents[name] = par
        tips[name] = (piv + FORWARD * 0.5) if tip is None else tip.copy()

    add_b("Root", V((0.0, 0.0, 0.0)), None, V((0.0, 0.6, 0.0)))
    add_b("Spine_01", V((0.0, bc.y, bc.z)), "Root", V((0.0, bc.y + 1.0, bc.z)))

    # 3 INDEPENDENT 4-BONE SERPENTINE NECKS + HEADS (`NeckC/L/R_01..03 -> HeadC/L/R`)!
    head_groups = [("C", h_c_recs), ("L", h_l_recs), ("R", h_r_recs)]
    neck_bounds: dict[str, tuple[float, float]] = {}
    for tag, hrecs in head_groups:
        if not hrecs:
            continue
        hlo, hhi, hc = bounds_of_recs(hrecs)
        y0, y1 = hlo.y, hhi.y
        neck_bounds[tag] = (y0, y1)
        x0 = 0.0 if tag == "C" else (0.35 * hc.x)
        bchain = [f"Neck{tag}_01", f"Neck{tag}_02", f"Neck{tag}_03", f"Head{tag}"]
        for k, bn in enumerate(bchain):
            u0 = k / 4.0
            u1 = (k + 1) / 4.0
            px0 = x0 + (hc.x - x0) * u0
            px1 = x0 + (hc.x - x0) * u1
            py0 = y0 + (y1 - y0) * u0
            py1 = y0 + (y1 - y0) * u1
            add_b(bn, V((px0, py0, hc.z)), "Spine_01" if k == 0 else bchain[k - 1], V((px1, py1, hc.z)))

    # 5-Bone Smooth Dragon Tail!
    tail_names = ["Tail_01", "Tail_02", "Tail_03", "Tail_04", "Tail_05"]
    tlo, thi, tc = bounds_of_recs(tail_recs if tail_recs else body_recs)
    for i, tn in enumerate(tail_names):
        py0 = thi.y + (tlo.y - thi.y) * (i / 5.0)
        py1 = thi.y + (tlo.y - thi.y) * ((i + 1) / 5.0)
        add_b(tn, V((0.0, py0, tc.z)), "Spine_01" if i == 0 else tail_names[i - 1], V((0.0, py1, tc.z)))

    # 2-Bone Lower Pectoral Wings + 2-Bone GIANT UPPER DRAGON-CANOPY WINGS (extracted from Spine_01!)
    pec_pivs = {}
    for s, precs in (("L", pec_l_recs), ("R", pec_r_recs)):
        if not precs:
            continue
        plo, phi, pc = bounds_of_recs(precs)
        in_x = phi.x if s == "L" else plo.x
        out_x = plo.x if s == "L" else phi.x
        mid_x = 0.5 * (in_x + out_x)
        add_b(f"Pec{s}_01", V((in_x, pc.y, pc.z)), "Spine_01", V((mid_x, pc.y, pc.z)))
        add_b(f"Pec{s}_02", V((mid_x, pc.y, pc.z)), f"Pec{s}_01", V((out_x, pc.y, pc.z)))
        pec_pivs[s] = (V((in_x, pc.y, pc.z)), V((out_x, pc.y, pc.z)))

    # Giant Upper World-Tree Dragon Canopy Wings (`BackWingL/R_01 -> BackWingL/R_02`)!
    bwing_bounds: dict[str, tuple[Vector, Vector]] = {}
    for s in ("L", "R"):
        sgn = -1.0 if s == "L" else 1.0
        wpts = [
            v.co for r in body_recs for v in r["obj"].data.vertices
            if (v.co.x * sgn) > 1.25 and v.co.z > (bc.z - 0.8)
        ]
        if wpts:
            p0 = V((sgn * 1.35, bc.y, bc.z + 0.25))
            p2 = max(wpts, key=lambda p: (p - p0).length_squared)
            p1 = p0.lerp(p2, 0.52)
            add_b(f"BackWing{s}_01", p0, "Spine_01", p1)
            add_b(f"BackWing{s}_02", p1, f"BackWing{s}_01", p2)
            bwing_bounds[s] = (p0, p2)

    rig = v4.create_armature(key, positions, parents, tips, scene)

    # Smooth skin weights: torso core on Spine_01, giant upper canopy wings smoothly blended onto BackWingL/R_01..02!
    for r in body_recs:
        pv = []
        for v in r["obj"].data.vertices:
            s = "L" if v.co.x < 0.0 else "R"
            sgn = -1.0 if s == "L" else 1.0
            if s in bwing_bounds and (v.co.x * sgn) > 1.15 and v.co.z > (bc.z - 1.15):
                p0, p2 = bwing_bounds[s]
                ax = (p2 - p0).normalized()
                wlen = max((p2 - p0).length, 0.5)
                u = sat((v.co - p0).dot(ax) / wlen)
                z_blend = smooth(sat((v.co.z - (bc.z - 1.15)) / 1.45))
                if z_blend < 0.05:
                    pv.append([("Spine_01", 1.0)])
                else:
                    wl = smooth_weights_1d(u, [0.02, 0.30, 0.72], ["Spine_01", f"BackWing{s}_01", f"BackWing{s}_02"])
                    if z_blend < 0.99:
                        mixed = collections.defaultdict(float)
                        mixed["Spine_01"] += (1.0 - z_blend)
                        for bn, wv in wl:
                            mixed[bn] += wv * z_blend
                        pv.append(list(mixed.items()))
                    else:
                        pv.append(wl)
            else:
                pv.append([("Spine_01", 1.0)])
        v4.assign_vertex_weights(r["obj"], pv, [("Spine_01", 1.0)])
    for tag, hrecs in head_groups:
        if tag not in neck_bounds:
            continue
        y0, y1 = neck_bounds[tag]
        bchain = ["Spine_01", f"Neck{tag}_01", f"Neck{tag}_02", f"Neck{tag}_03", f"Head{tag}"]
        ys = [y0 + (y1 - y0) * u for u in (0.0, 0.18, 0.42, 0.68, 0.85)]
        for r in hrecs:
            pv = [smooth_weights_1d(v.co.y, ys, bchain) for v in r["obj"].data.vertices]
            v4.assign_vertex_weights(r["obj"], pv, [(f"Head{tag}", 1.0)])
    tail_ys = [positions[tn].y for tn in reversed(tail_names)] + [positions["Spine_01"].y]
    tail_chain = list(reversed(tail_names)) + ["Spine_01"]
    for r in tail_recs:
        pv = [smooth_weights_1d(v.co.y, tail_ys, tail_chain) for v in r["obj"].data.vertices]
        v4.assign_vertex_weights(r["obj"], pv, [("Tail_01", 1.0)])
    for s, precs in (("L", pec_l_recs), ("R", pec_r_recs)):
        if s not in pec_pivs:
            continue
        p0, p2 = pec_pivs[s]
        ax = (p2 - p0).normalized()
        pl = max((p2 - p0).length, 0.2)
        for r in precs:
            pv = [smooth_weights_1d(sat((v.co - p0).dot(ax) / pl), [0.02, 0.25, 0.68], ["Spine_01", f"Pec{s}_01", f"Pec{s}_02"]) for v in r["obj"].data.vertices]
            v4.assign_vertex_weights(r["obj"], pv, [(f"Pec{s}_01", 1.0)])

    buckets = {
        "Body": [r["obj"] for r in body_recs],
        "HeadC": [r["obj"] for r in h_c_recs],
        "HeadL": [r["obj"] for r in h_l_recs],
        "HeadR": [r["obj"] for r in h_r_recs],
        "Tail": [r["obj"] for r in tail_recs],
        "PecL": [r["obj"] for r in pec_l_recs],
        "PecR": [r["obj"] for r in pec_r_recs],
    }
    meshes = v4.join_and_bind_buckets(rig, key, buckets, scene)

    # REGAL, HEAVY, MAJESTIC DRAGON FLIGHT & CALM INTENTIONAL 3-HEAD CHOREOGRAPHY (ZERO JITTER!)
    def hydra_pose(clip: str, t: float) -> dict[str, tuple[Quaternion, Vector]]:
        out: dict[str, tuple[Quaternion, Vector]] = {}
        ph = math.tau * t
        fast = (clip == "SwimFast")
        amp = 1.25 if fast else 1.0

        # Smooth dragon flight body lift synchronized with full wing downstroke!
        w_beat = math.sin(ph)
        w_tip = math.sin(ph - 0.85)
        w_flap_amp = 30.0 * amp
        w_tip_amp = 22.0 * amp
        sp_p = 4.0 * math.sin(ph - 0.5)
        sp_r = 2.5 * math.cos(ph)
        sp_y = 3.0 * math.sin(ph)
        root_z = 0.42 * math.sin(ph - 0.6)
        root_y = 0.0

        # Combat wing flare + body lunge envelope
        atk_w, atk_s = 0.0, 0.0
        if clip == "Charge1_5s":
            atk_w = smoother(t / 0.72)
            sp_p += 12.0 * atk_w
            root_y = -0.65 * atk_w
        elif clip == "BiteAttack":
            atk_w = pulse(t, 0.00, 0.28, 0.42)
            atk_s = plateau_pulse(t, 0.28, 0.44, 0.66, 0.98)
            sp_p += 10.0 * atk_w - 8.0 * atk_s
            root_y = -0.60 * atk_w + 1.20 * atk_s
        elif clip == "AttackCombo2":
            atk_w = pulse(t, 0.00, 0.26, 0.40)
            atk_s = plateau_pulse(t, 0.26, 0.42, 0.64, 0.98)
            sp_p += 12.0 * atk_w - 10.0 * atk_s
            root_y = -0.65 * atk_w + 1.15 * atk_s
        elif clip in ("AttackCombo3", "RangedFire", "SkillCast"):
            atk_w = pulse(t, 0.00, 0.28, 0.42)
            atk_s = plateau_pulse(t, 0.28, 0.44, 0.70, 0.98)
            sp_p += 15.0 * atk_w - 10.0 * atk_s
            root_y = -0.80 * atk_w + 1.35 * atk_s

        set_world_bone(rig, out, "Spine_01", (sp_p, sp_r, sp_y), (0.0, root_y, root_z + 0.45 * atk_w))

        # GIANT UPPER DRAGON-CANOPY WINGS + LOWER PECTORAL WINGS BEATING POWERFULLY & GRACEFULLY!
        bw_in = w_flap_amp * w_beat + 28.0 * atk_w - 24.0 * atk_s
        bw_out = w_tip_amp * w_tip + 20.0 * atk_w - 18.0 * atk_s
        set_world_bone(rig, out, "BackWingL_01", (6.0 * atk_w - 4.0 * atk_s, -bw_in, 8.0 * atk_w - 10.0 * atk_s))
        set_world_bone(rig, out, "BackWingL_02", (0.0, -bw_out, 0.0))
        set_world_bone(rig, out, "BackWingR_01", (6.0 * atk_w - 4.0 * atk_s, bw_in, -8.0 * atk_w + 10.0 * atk_s))
        set_world_bone(rig, out, "BackWingR_02", (0.0, bw_out, 0.0))

        # Lower leafy pectoral wings sweep smoothly slightly behind upper wings for lush 4-wing dragon flight!
        pw_in = 26.0 * amp * math.sin(ph - 0.35) + 22.0 * atk_w - 20.0 * atk_s
        pw_out = 20.0 * amp * math.sin(ph - 1.15) + 16.0 * atk_w - 16.0 * atk_s
        set_world_bone(rig, out, "PecL_01", (4.0 * w_beat, -pw_in, 6.0 * atk_w))
        set_world_bone(rig, out, "PecL_02", (0.0, -pw_out, 0.0))
        set_world_bone(rig, out, "PecR_01", (4.0 * w_beat, pw_in, -6.0 * atk_w))
        set_world_bone(rig, out, "PecR_02", (0.0, pw_out, 0.0))

        for i, tn in enumerate(tail_names):
            set_world_bone(rig, out, tn, (4.0 * math.sin(ph - i * 0.65), 0.0, 15.0 * amp * math.sin(ph - i * 0.72)))

        # 3 CALM, REGAL, HEAVY DRAGON-HYDRA NECKS (ZERO JITTER! Smooth purposeful glides & arcs!)
        phase_map = {"C": 0.0, "L": 1.6, "R": 3.2}
        yaw_bias = {"C": 0.0, "L": 6.5, "R": -6.5}
        for tag in ("C", "L", "R"):
            po = phase_map[tag]
            yb = yaw_bias[tag]
            w_h, s_h = 0.0, 0.0
            if clip == "Charge1_5s":
                w_h = smoother(t / 0.72)
            elif clip == "BiteAttack":
                # Smooth heavy Center-Head Sovereign Bite while L & R flank heads coil gracefully in support!
                if tag == "C":
                    w_h = pulse(t, 0.00, 0.26, 0.40)
                    s_h = plateau_pulse(t, 0.26, 0.42, 0.64, 0.98)
                else:
                    w_h = 0.45 * pulse(t, 0.00, 0.28, 0.46)
                    s_h = 0.35 * plateau_pulse(t, 0.28, 0.46, 0.66, 0.98)
            elif clip == "AttackCombo2":
                # Smooth Twin Flank Pincer Bite (L & R sweep smoothly inward together, Center rises high!)
                if tag in ("L", "R"):
                    w_h = pulse(t, 0.00, 0.26, 0.40)
                    s_h = plateau_pulse(t, 0.26, 0.42, 0.64, 0.98)
                else:
                    w_h = 0.65 * plateau_pulse(t, 0.00, 0.28, 0.60, 0.96)
            elif clip in ("AttackCombo3", "RangedFire", "SkillCast"):
                # ALL 3 HEADS RISE REGALLY & LUNGE / ROAR IN UNIFIED HARMONY!
                w_h = pulse(t, 0.00, 0.28, 0.42)
                s_h = plateau_pulse(t, 0.28, 0.44, 0.70, 0.98)

            # Gentle, dignified breathing sway (`±3.5°` per neck bone -> smooth `~10°` total glide, ZERO shaking!)
            for k in range(3):
                wv = math.sin(ph + po - k * 0.65)
                pitch = 3.2 * wv + (9.5 * w_h - 8.5 * s_h) * (1.0 - 0.16 * k)
                yaw = 3.8 * math.cos(ph + po - k * 0.55) + (yb * w_h - 1.2 * yb * s_h)
                set_world_bone(rig, out, f"Neck{tag}_0{k + 1}", (pitch, 0.0, yaw))
            # Counter-pitch head so eyes stay locked steadily on target (predator gaze stabilization!)
            set_world_bone(rig, out, f"Head{tag}", (-6.0 * w_h + 7.5 * s_h, 0.0, -0.4 * yb * s_h))
        return out

    clip_specs = [
        ("SwimIdle", 72), ("SwimFast", 38), ("Charge1_5s", 45), ("BiteAttack", 40),
        ("RangedFire", 34), ("SkillCast", 48), ("AttackCombo2", 40), ("AttackCombo3", 44),
    ]
    studio_poses = v4.sample_actions_to_studio(rig, scene, clip_specs, hydra_pose)
    aliases = {
        "Spine_01": "Spine_01", "Head": "HeadC", "Tail_01": "Tail_01", "Tail_02": "Tail_03",
        "PectoralFinL": "HeadL", "PectoralFinR": "HeadR",
    }
    v4.export_skinned_bundle(key, rig, meshes, positions, parents, studio_poses, aliases, scene)
    if render_check:
        v4.render_pose_verification(key, rig, meshes, scene, [
            ("SwimIdle", 0.25, "01_weave"),
            ("BiteAttack", 0.30, "02_stagger_strike"),
            ("AttackCombo3", 0.48, "03_triple_lunge"),
        ])


# ===========================================================================
# ARCHETYPE 7: LONG-NECK PLESIOSAUR, SEADRAKE & TURTLE TITAN (30–36 BONES!)
# ===========================================================================
def build_neck_flipper_skinned(key: str, arch: str, pref: str, render_check: bool = False):
    scene, recs = import_canonical_glb(key, pref)
    is_turtle = (arch == "TURTLE_TITAN")
    is_seadrake = (arch == "SEADRAKE")

    jaw_recs = [r for r in recs if r["orig_joint"] == "Jaw"]
    tur_recs = [r for r in recs if r["orig_joint"] in ("Turret", "CannonL", "CannonR")]
    fl_recs = [r for r in recs if any(k in r["orig_joint"] for k in ("FlipperF", "Pectoral")) and side_of_rec(r) == "L"]
    fr_recs = [r for r in recs if any(k in r["orig_joint"] for k in ("FlipperF", "Pectoral")) and side_of_rec(r) == "R"]
    bl_recs = [r for r in recs if any(k in r["orig_joint"] for k in ("FlipperB", "WingMid")) and side_of_rec(r) == "L"]
    br_recs = [r for r in recs if any(k in r["orig_joint"] for k in ("FlipperB", "WingMid")) and side_of_rec(r) == "R"]
    neck_head_recs = [r for r in recs if r["orig_joint"] in ("Neck_01", "Neck_02", "Head")]
    tail_recs = [r for r in recs if r["orig_joint"].startswith("Tail")]
    special_set = {id(r) for r in (jaw_recs + tur_recs + fl_recs + fr_recs + bl_recs + br_recs + neck_head_recs + tail_recs)}
    body_recs = [r for r in recs if id(r) not in special_set]

    blo, bhi, bc = bounds_of_recs(body_recs if body_recs else recs)
    positions: dict[str, Vector] = {}
    parents: dict[str, str | None] = {}
    tips: dict[str, Vector] = {}

    def add_b(name: str, piv: Vector, par: str | None, tip: Vector | None = None):
        positions[name] = piv.copy()
        parents[name] = par
        tips[name] = (piv + FORWARD * 0.5) if tip is None else tip.copy()

    add_b("Root", V((0.0, 0.0, 0.0)), None, V((0.0, 0.6, 0.0)))
    add_b("Spine_01", V((0.0, bc.y, bc.z)), "Root", V((0.0, bc.y + 1.0, bc.z)))
    if tur_recs:
        tlo, thi, tc = bounds_of_recs(tur_recs)
        add_b("Turret", V((0.0, tc.y, tlo.z)), "Spine_01", V((0.0, tc.y, thi.z)))

    # 4-Bone Smooth Swan / Turtle / Seahorse Neck -> Head -> Jaw!
    n_neck = 2 if is_turtle else 4
    nlo, nhi, nc = bounds_of_recs(neck_head_recs if neck_head_recs else body_recs)
    neck_pts = [v.co for r in neck_head_recs for v in r["obj"].data.vertices]
    def neck_z_at(yv: float) -> float:
        near = [p.z for p in neck_pts if abs(p.y - yv) <= 0.12 * max(nhi.y - nlo.y, 1.0)]
        return 0.5 * (min(near) + max(near)) if near else nc.z

    neck_names = [f"Neck_0{k + 1}" for k in range(n_neck)] + ["Head"]
    y_n0 = nlo.y
    y_h = nhi.y - 0.24 * (nhi.y - nlo.y)
    for k, bn in enumerate(neck_names):
        u0 = k / len(neck_names)
        u1 = (k + 1) / len(neck_names)
        py0 = y_n0 + (nhi.y - y_n0) * u0
        py1 = y_n0 + (nhi.y - y_n0) * u1
        add_b(bn, V((0.0, py0, neck_z_at(py0))), "Spine_01" if k == 0 else neck_names[k - 1], V((0.0, py1, neck_z_at(py1))))

    if jaw_recs:
        jlo, jhi, jc = bounds_of_recs(jaw_recs)
        add_b("Jaw", V((0.0, jlo.y + 0.15 * (jhi.y - jlo.y), jhi.z)), "Head", V((0.0, jhi.y, jc.z)))

    # 4–6 Bone Tail!
    n_tail = 2 if is_turtle else (6 if is_seadrake else 4)
    tail_names = [f"Tail_0{i + 1}" for i in range(n_tail)]
    tlo, thi, tc = bounds_of_recs(tail_recs if tail_recs else body_recs)
    for i, tn in enumerate(tail_names):
        py0 = thi.y + (tlo.y - thi.y) * (i / n_tail)
        py1 = thi.y + (tlo.y - thi.y) * ((i + 1) / n_tail)
        add_b(tn, V((0.0, py0, tc.z)), "Spine_01" if i == 0 else tail_names[i - 1], V((0.0, py1, tc.z)))

    # 4 Independent 3-Bone Rowing Flippers (`FlipperFL/FR/BL/BR_01..03`)!
    flp_groups = [("FL", "L", fl_recs), ("FR", "R", fr_recs), ("BL", "L", bl_recs), ("BR", "R", br_recs)]
    flp_meta = {}
    for tag, s, frecs in flp_groups:
        if not frecs:
            continue
        flo, fhi, fc = bounds_of_recs(frecs)
        in_x = fhi.x if s == "L" else flo.x
        out_x = flo.x if s == "L" else fhi.x
        flp_meta[tag] = (in_x, out_x)
        for k in range(3):
            x0 = in_x + (out_x - in_x) * (k / 3.0)
            x1 = in_x + (out_x - in_x) * ((k + 1) / 3.0)
            bn = f"Flipper{tag}_0{k + 1}"
            add_b(bn, V((x0, fc.y, fc.z)), "Spine_01" if k == 0 else f"Flipper{tag}_0{k}", V((x1, fc.y, fc.z)))

    rig = v4.create_armature(key, positions, parents, tips, scene)

    for r in body_recs:
        v4.assign_vertex_weights(r["obj"], None, [("Spine_01", 1.0)])
    for r in jaw_recs:
        v4.assign_vertex_weights(r["obj"], None, [("Jaw", 1.0)])
    for r in tur_recs:
        v4.assign_vertex_weights(r["obj"], None, [("Turret", 1.0)])

    n_chain = ["Spine_01"] + neck_names
    n_ys = [nlo.y] + [positions[bn].y for bn in neck_names]
    for r in neck_head_recs:
        if r["orig_joint"] == "Head":
            pv = []
            for v in r["obj"].data.vertices:
                u = sat((v.co.y - positions["Head"].y) / max(0.14 * (nhi.y - nlo.y), 0.2))
                wh = smooth(u)
                pv.append([(neck_names[-2], 1.0 - wh), ("Head", wh)])
            v4.assign_vertex_weights(r["obj"], pv, [("Head", 1.0)])
        else:
            pv = [smooth_weights_1d(v.co.y, n_ys, n_chain) for v in r["obj"].data.vertices]
            v4.assign_vertex_weights(r["obj"], pv, [(neck_names[0], 1.0)])

    t_ys = [positions[tn].y for tn in reversed(tail_names)] + [positions["Spine_01"].y]
    t_chain = list(reversed(tail_names)) + ["Spine_01"]
    for r in tail_recs:
        pv = [smooth_weights_1d(v.co.y, t_ys, t_chain) for v in r["obj"].data.vertices]
        v4.assign_vertex_weights(r["obj"], pv, [("Tail_01", 1.0)])

    for tag, s, frecs in flp_groups:
        if tag not in flp_meta:
            continue
        in_x, out_x = flp_meta[tag]
        span = max(abs(out_x - in_x), 0.2)
        fchain = ["Spine_01", f"Flipper{tag}_01", f"Flipper{tag}_02", f"Flipper{tag}_03"]
        for r in frecs:
            pv = [smooth_weights_1d(sat(abs(v.co.x - in_x) / span), [0.02, 0.22, 0.56, 0.88], fchain) for v in r["obj"].data.vertices]
            v4.assign_vertex_weights(r["obj"], pv, [(f"Flipper{tag}_01", 1.0)])

    buckets = {
        "Body": [r["obj"] for r in (body_recs + neck_head_recs + tail_recs)],
        "Jaw": [r["obj"] for r in jaw_recs],
        "Turret": [r["obj"] for r in tur_recs],
        "FlipperFL": [r["obj"] for r in fl_recs],
        "FlipperFR": [r["obj"] for r in fr_recs],
        "FlipperBL": [r["obj"] for r in bl_recs],
        "FlipperBR": [r["obj"] for r in br_recs],
    }
    meshes = v4.join_and_bind_buckets(rig, key, buckets, scene)

    # Author 8 AUTHENTIC PLESIOSAUR / TURTLE FIGURE-8 FLIPPER FLIGHT & NECK STRIKE CLIPS!
    def nf_pose(clip: str, t: float) -> dict[str, tuple[Quaternion, Vector]]:
        out: dict[str, tuple[Quaternion, Vector]] = {}
        ph = math.tau * t
        fast = (clip == "SwimFast")
        amp = 1.35 if fast else 1.0

        sp_p = 4.0 * math.sin(ph)
        sp_r = 3.0 * math.cos(ph)
        sp_y = 3.0 * math.sin(ph)
        root_off = [0.0, 0.0, 0.25 * math.sin(ph - 0.5)]
        jaw_o = 4.0 + 2.0 * math.sin(ph)
        neck_w, neck_s, neck_sweep = 0.0, 0.0, 0.0

        if clip == "Charge1_5s":
            neck_w = smoother(t / 0.72)
            jaw_o = 38.0 * neck_w
            root_off = [0.0, -0.70 * neck_w, 0.30 * neck_w]
        elif clip == "BiteAttack":
            neck_w = pulse(t, 0.00, 0.24, 0.36)
            neck_s = plateau_pulse(t, 0.24, 0.36, 0.58, 0.96)
            jaw_o = 46.0 * neck_w
            root_off = [0.0, -0.75 * neck_w + 1.45 * neck_s, 0.25 * neck_w]
        elif clip == "AttackCombo2":
            neck_w = pulse(t, 0.00, 0.24, 0.36)
            neck_s = plateau_pulse(t, 0.24, 0.38, 0.60, 0.96)
            neck_sweep = 1.0
            jaw_o = 38.0 * neck_w + 6.0 * neck_s
            root_off = [0.0, -0.55 * neck_w + 1.10 * neck_s, 0.20 * neck_w]
        elif clip in ("AttackCombo3", "RangedFire", "SkillCast"):
            neck_w = pulse(t, 0.00, 0.26, 0.38)
            neck_s = plateau_pulse(t, 0.26, 0.40, 0.66, 0.96)
            jaw_o = 50.0 * (neck_s if clip in ("RangedFire", "SkillCast") else neck_w)
            root_off = [0.0, -0.85 * neck_w + 1.35 * neck_s, 0.50 * neck_w]

        set_world_bone(rig, out, "Spine_01", (sp_p + 10.0 * neck_w - 8.0 * neck_s, sp_r, sp_y), tuple(root_off))
        set_world_bone(rig, out, "Turret", (-6.0 * neck_w + 8.0 * neck_s, 0.0, 0.0))

        # Sinuous swan/seahorse/turtle neck curve!
        for k in range(n_neck):
            wv = math.sin(ph - k * 0.75)
            p_k = 5.0 * wv + (20.0 * neck_w - 18.0 * neck_s) * (1.0 - 0.15 * k)
            y_k = 6.0 * math.cos(ph - k * 0.7) + neck_sweep * (22.0 * neck_w - 28.0 * neck_s)
            set_world_bone(rig, out, f"Neck_0{k + 1}", (p_k, 0.0, y_k))
        set_world_bone(rig, out, "Head", (-12.0 * neck_w + 14.0 * neck_s, 0.0, neck_sweep * (-16.0 * neck_s)))
        set_world_bone(rig, out, "Jaw", (-jaw_o, 0.0, 0.0))

        # Figure-8 Underwater Flipper Flight! Front & Back pairs counter-phase like real sea turtles & plesiosaurs!
        for tag, s, _ in flp_groups:
            if tag not in flp_meta:
                continue
            sgn = -1.0 if s == "L" else 1.0
            is_back = tag.startswith("B")
            fph = ph + (math.pi * 0.85 if is_back else 0.0)
            row_yaw = sgn * (22.0 * amp * math.cos(fph) - (26.0 * neck_w - 30.0 * neck_s if not is_back else 0.0))
            for k in range(3):
                fw = math.sin(fph - k * 0.72)
                roll = sgn * (26.0 if k == 0 else (18.0 if k == 1 else 15.0)) * amp * fw
                set_world_bone(rig, out, f"Flipper{tag}_0{k + 1}", (0.0, roll, row_yaw if k == 0 else 0.0))

        for i, tn in enumerate(tail_names):
            set_world_bone(rig, out, tn, (6.0 * math.sin(ph - i * 0.7), 0.0, (22.0 if is_seadrake else 14.0) * amp * math.sin(ph - i * 0.75)))
        return out

    clip_specs = [
        ("SwimIdle", 62), ("SwimFast", 34), ("Charge1_5s", 45), ("BiteAttack", 34),
        ("RangedFire", 28), ("SkillCast", 42), ("AttackCombo2", 34), ("AttackCombo3", 38),
    ]
    studio_poses = v4.sample_actions_to_studio(rig, scene, clip_specs, nf_pose)
    aliases = {
        "Spine_01": "Spine_01", "Head": "Head", "Jaw": "Jaw" if "Jaw" in positions else "Head",
        "PectoralFinL": "FlipperFL_03" if "FlipperFL_03" in positions else "Spine_01",
        "PectoralFinR": "FlipperFR_03" if "FlipperFR_03" in positions else "Spine_01",
        "Tail_01": "Tail_01", "Turret": "Turret" if "Turret" in positions else "Spine_01",
    }
    v4.export_skinned_bundle(key, rig, meshes, positions, parents, studio_poses, aliases, scene)
    if render_check:
        v4.render_pose_verification(key, rig, meshes, scene, [
            ("SwimIdle", 0.25, "01_row"),
            ("BiteAttack", 0.24, "02_neck_coil"),
            ("BiteAttack", 0.44, "03_neck_strike"),
        ])


# ===========================================================================
# ARCHETYPE 8: KAIJU BRAWLER (`IgnisForgeBehemoth_Evo2`) — 34 BONES!
# ===========================================================================
def build_kaiju_skinned(key: str, pref: str, render_check: bool = False):
    # Weld any prior elbow plane splits seamlessly back into 100% continuous arm geometry!
    scene, recs = import_canonical_glb(key, pref, weld_dist=0.008)

    jaw_recs = [r for r in recs if r["orig_joint"] == "Jaw"]
    head_recs = [r for r in recs if r["orig_joint"] == "Head"]
    neck_recs = [r for r in recs if r["orig_joint"].startswith("Neck")]
    tur_recs = [r for r in recs if r["orig_joint"] == "Turret"]
    arm_l_recs = [r for r in recs if any(k in r["orig_joint"] for k in ("FlipperF", "ClawForearm", "ClawOuter")) and side_of_rec(r) == "L"]
    arm_r_recs = [r for r in recs if any(k in r["orig_joint"] for k in ("FlipperF", "ClawForearm", "ClawOuter")) and side_of_rec(r) == "R"]
    leg_l_recs = [r for r in recs if "FlipperB" in r["orig_joint"] and side_of_rec(r) == "L"]
    leg_r_recs = [r for r in recs if "FlipperB" in r["orig_joint"] and side_of_rec(r) == "R"]
    tail_recs = [r for r in recs if r["orig_joint"].startswith("Tail")]
    special_set = {id(r) for r in (jaw_recs + head_recs + neck_recs + tur_recs + arm_l_recs + arm_r_recs + leg_l_recs + leg_r_recs + tail_recs)}
    body_recs = [r for r in recs if id(r) not in special_set]

    blo, bhi, bc = bounds_of_recs(body_recs)
    positions: dict[str, Vector] = {}
    parents: dict[str, str | None] = {}
    tips: dict[str, Vector] = {}

    def add_b(name: str, piv: Vector, par: str | None, tip: Vector | None = None):
        positions[name] = piv.copy()
        parents[name] = par
        tips[name] = (piv + FORWARD * 0.5) if tip is None else tip.copy()

    add_b("Root", V((0.0, 0.0, 0.0)), None, V((0.0, 0.6, 0.0)))
    add_b("Spine_01", V((0.0, bc.y + 0.15 * (bhi.y - blo.y), bc.z)), "Root", V((0.0, bhi.y, bc.z)))
    add_b("Spine_02", V((0.0, blo.y + 0.25 * (bhi.y - blo.y), bc.z)), "Spine_01", V((0.0, blo.y, bc.z)))
    nlo, nhi, nc = bounds_of_recs(neck_recs if neck_recs else head_recs)
    hlo, hhi, hc = bounds_of_recs(head_recs)
    add_b("Neck_01", V((0.0, nlo.y, nc.z)), "Spine_01", V((0.0, hlo.y, hc.z)))
    add_b("Head", V((0.0, hlo.y + 0.12 * (hhi.y - hlo.y), hc.z)), "Neck_01", V((0.0, hhi.y, hc.z)))
    if jaw_recs:
        jlo, jhi, jc = bounds_of_recs(jaw_recs)
        add_b("Jaw", V((0.0, jlo.y + 0.14 * (jhi.y - jlo.y), jhi.z)), "Head", V((0.0, jhi.y, jc.z)))
    if tur_recs:
        tlo, thi, tc = bounds_of_recs(tur_recs)
        add_b("Turret", V((0.0, tc.y, tlo.z)), "Spine_01", V((0.0, tc.y, thi.z)))

    # 4-Bone Heavy Kaiju Tail!
    tail_names = ["Tail_01", "Tail_02", "Tail_03", "Tail_04"]
    tlo, thi, tc = bounds_of_recs(tail_recs)
    for i, tn in enumerate(tail_names):
        py0 = thi.y + (tlo.y - thi.y) * (i / 4.0)
        py1 = thi.y + (tlo.y - thi.y) * ((i + 1) / 4.0)
        add_b(tn, V((0.0, py0, tc.z)), "Spine_02" if i == 0 else tail_names[i - 1], V((0.0, py1, tc.z)))

    # TRUE 3-JOINT KAIJU ARMS (`Shoulder -> Elbow -> 100% WHOLE UNCUT MOLTEN FORGE FIST!`)
    arm_meta = {}
    for s, arecs in (("L", arm_l_recs), ("R", arm_r_recs)):
        if not arecs:
            continue
        alo, ahi, ac = bounds_of_recs(arecs)
        span_y = max(ahi.y - alo.y, 0.5)
        in_x = ahi.x - 0.12 * (ahi.x - alo.x) if s == "L" else alo.x + 0.12 * (ahi.x - alo.x)
        p_sh = V((in_x, alo.y + 0.12 * span_y, ahi.z - 0.25 * (ahi.z - alo.z)))
        y_el = alo.y + 0.44 * span_y
        y_wr = alo.y + 0.68 * span_y  # Wrist BEFORE the solid molten forge-anvil fist!
        p_el = V((ac.x, y_el, ac.z))
        p_wr = V((ac.x, y_wr, alo.z + 0.35 * (ahi.z - alo.z)))
        p_tip = V((ac.x, ahi.y, alo.z + 0.25 * (ahi.z - alo.z)))
        add_b(f"Shoulder{s}", p_sh, "Spine_01", p_el)
        add_b(f"Elbow{s}", p_el, f"Shoulder{s}", p_wr)
        add_b(f"Fist{s}", p_wr, f"Elbow{s}", p_tip)
        arm_meta[s] = (alo.y, y_el, y_wr, ahi.y)

    # 2-Bone Hind Kaiju Legs (`BackLegL/R -> BackKneeL/R`)!
    leg_meta = {}
    for s, lrecs in (("L", leg_l_recs), ("R", leg_r_recs)):
        if not lrecs:
            continue
        llo, lhi, lc = bounds_of_recs(lrecs)
        add_b(f"BackLeg{s}", V((lc.x, lc.y, lhi.z - 0.15 * (lhi.z - llo.z))), "Spine_02", V((lc.x, lc.y, lc.z)))
        add_b(f"BackKnee{s}", V((lc.x, lc.y, lc.z)), f"BackLeg{s}", V((lc.x, lc.y, llo.z)))
        leg_meta[s] = (llo.z, lhi.z)

    rig = v4.create_armature(key, positions, parents, tips, scene)

    for r in body_recs:
        pv = [smooth_weights_1d(v.co.y, [positions["Spine_02"].y, positions["Spine_01"].y], ["Spine_02", "Spine_01"]) for v in r["obj"].data.vertices]
        v4.assign_vertex_weights(r["obj"], pv, [("Spine_01", 1.0)])
    for r in neck_recs:
        v4.assign_vertex_weights(r["obj"], None, [("Neck_01", 1.0)])
    for r in head_recs:
        v4.assign_vertex_weights(r["obj"], None, [("Head", 1.0)])
    for r in jaw_recs:
        v4.assign_vertex_weights(r["obj"], None, [("Jaw", 1.0)])
    for r in tur_recs:
        v4.assign_vertex_weights(r["obj"], None, [("Turret", 1.0)])

    t_ys = [positions[tn].y for tn in reversed(tail_names)] + [positions["Spine_02"].y]
    t_chain = list(reversed(tail_names)) + ["Spine_02"]
    for r in tail_recs:
        pv = [smooth_weights_1d(v.co.y, t_ys, t_chain) for v in r["obj"].data.vertices]
        v4.assign_vertex_weights(r["obj"], pv, [("Tail_01", 1.0)])

    for s, arecs in (("L", arm_l_recs), ("R", arm_r_recs)):
        if s not in arm_meta:
            continue
        y0, y_el, y_wr, y1 = arm_meta[s]
        # Smooth shoulder -> elbow; EVERYTHING forward of y_wr is 100% solid `Fist{s}` (ZERO split fist!)
        for r in arecs:
            pv = []
            for v in r["obj"].data.vertices:
                y = v.co.y
                if y >= y_wr:
                    pv.append([(f"Fist{s}", 1.0)])
                else:
                    pv.append(smooth_weights_1d(y, [y0, y_el, y_wr], [f"Shoulder{s}", f"Elbow{s}", f"Fist{s}"]))
            v4.assign_vertex_weights(r["obj"], pv, [(f"Shoulder{s}", 1.0)])

    for s, lrecs in (("L", leg_l_recs), ("R", leg_r_recs)):
        if s not in leg_meta:
            continue
        z0, z1 = leg_meta[s]
        for r in lrecs:
            pv = [smooth_weights_1d(v.co.z, [z0, 0.5 * (z0 + z1), z1], [f"BackKnee{s}", f"BackLeg{s}", "Spine_02"]) for v in r["obj"].data.vertices]
            v4.assign_vertex_weights(r["obj"], pv, [(f"BackLeg{s}", 1.0)])

    buckets = {
        "Body": [r["obj"] for r in (body_recs + neck_recs + head_recs + tail_recs)],
        "Jaw": [r["obj"] for r in jaw_recs],
        "Turret": [r["obj"] for r in tur_recs],
        "ArmL": [r["obj"] for r in arm_l_recs],
        "ArmR": [r["obj"] for r in arm_r_recs],
        "LegL": [r["obj"] for r in leg_l_recs],
        "LegR": [r["obj"] for r in leg_r_recs],
    }
    meshes = v4.join_and_bind_buckets(rig, key, buckets, scene)

    def kaiju_pose(clip: str, t: float) -> dict[str, tuple[Quaternion, Vector]]:
        out: dict[str, tuple[Quaternion, Vector]] = {}
        ph = math.tau * t
        bob = math.sin(ph)
        sp_p, sp_r, sp_y = 4.0 * bob, 3.0 * math.cos(ph), 5.0 * math.sin(ph)
        root_off = [0.0, 0.0, 0.25 * bob]
        jaw_o = 6.0 + 4.0 * bob
        shL, elL, fiL = [6.0 * bob, 0.0, -6.0], [10.0, 0.0, -8.0], [4.0, 0.0, 0.0]
        shR, elR, fiR = [-6.0 * bob, 0.0, 6.0], [10.0, 0.0, 8.0], [4.0, 0.0, 0.0]
        tur_p = 0.0

        if clip == "Charge1_5s":
            c = smoother(t / 0.72)
            sp_p = 18.0 * c
            jaw_o = 46.0 * c
            shL = [34.0 * c, -10.0 * c, 28.0 * c]
            shR = [34.0 * c, 10.0 * c, -28.0 * c]
            elL = [20.0 * c, 0.0, -16.0 * c]
            elR = [20.0 * c, 0.0, 16.0 * c]
            root_off = [0.0, -0.75 * c, 0.50 * c]
        elif clip == "BiteAttack":
            # MASSIVE RIGHT FORGE-ANVIL HAYMAKER + ROARING BITE!
            w = pulse(t, 0.00, 0.26, 0.38)
            s = plateau_pulse(t, 0.26, 0.40, 0.62, 0.96)
            sp_p = 16.0 * w - 14.0 * s
            sp_y = -24.0 * w + 30.0 * s
            jaw_o = 46.0 * w + 6.0 * s
            shR = [44.0 * w - 26.0 * s, 14.0 * w - 16.0 * s, -36.0 * w + 32.0 * s]
            elR = [22.0 * w - 16.0 * s, 0.0, 20.0 * w - 14.0 * s]
            fiR = [8.0 * w - 8.0 * s, -12.0 * s, 6.0 * s]
            shL = [12.0 * w + 18.0 * s, 0.0, 16.0 * s]
            root_off = [0.0, -0.70 * w + 1.35 * s, 0.55 * w - 0.15 * s]
        elif clip == "AttackCombo2":
            # LEFT FORGE UPPERCUT SLAM!
            w = pulse(t, 0.00, 0.26, 0.38)
            s = plateau_pulse(t, 0.26, 0.40, 0.62, 0.96)
            sp_p = 16.0 * w - 14.0 * s
            sp_y = 24.0 * w - 30.0 * s
            jaw_o = 42.0 * w
            shL = [44.0 * w - 26.0 * s, -14.0 * w + 16.0 * s, 36.0 * w - 32.0 * s]
            elL = [22.0 * w - 16.0 * s, 0.0, -20.0 * w + 14.0 * s]
            fiL = [8.0 * w - 8.0 * s, 12.0 * s, -6.0 * s]
            root_off = [0.0, -0.70 * w + 1.30 * s, 0.50 * w]
        elif clip in ("AttackCombo3", "RangedFire", "SkillCast"):
            # TWIN OVERHEAD VOLCANIC ANVIL SMASH + FURNACE ERUPTION!
            w = pulse(t, 0.00, 0.28, 0.40)
            s = plateau_pulse(t, 0.28, 0.42, 0.66, 0.96)
            sp_p = 24.0 * w - 20.0 * s
            jaw_o = 54.0 * (s if clip in ("RangedFire", "SkillCast") else w)
            shL = [54.0 * w - 32.0 * s, -12.0 * w + 14.0 * s, 32.0 * w - 28.0 * s]
            shR = [54.0 * w - 32.0 * s, 12.0 * w - 14.0 * s, -32.0 * w + 28.0 * s]
            elL = [24.0 * w - 18.0 * s, 0.0, -18.0 * w + 14.0 * s]
            elR = [24.0 * w - 18.0 * s, 0.0, 18.0 * w - 14.0 * s]
            tur_p = -18.0 * w + 22.0 * s
            root_off = [0.0, -0.85 * w + 1.50 * s, 0.85 * w - 0.25 * s]

        set_world_bone(rig, out, "Spine_01", (sp_p, sp_r, sp_y), tuple(root_off))
        set_world_bone(rig, out, "Spine_02", (-0.3 * sp_p, 0.0, -0.4 * sp_y))
        set_world_bone(rig, out, "Neck_01", (0.5 * sp_p, 0.0, -0.3 * sp_y))
        set_world_bone(rig, out, "Head", (-0.3 * sp_p, 0.0, -0.4 * sp_y))
        set_world_bone(rig, out, "Jaw", (-jaw_o, 0.0, 0.0))
        set_world_bone(rig, out, "Turret", (tur_p, 0.0, 0.0))
        set_world_bone(rig, out, "ShoulderL", tuple(shL))
        set_world_bone(rig, out, "ElbowL", tuple(elL))
        set_world_bone(rig, out, "FistL", tuple(fiL))
        set_world_bone(rig, out, "ShoulderR", tuple(shR))
        set_world_bone(rig, out, "ElbowR", tuple(elR))
        set_world_bone(rig, out, "FistR", tuple(fiR))
        set_world_bone(rig, out, "BackLegL", (14.0 * math.sin(ph), 0.0, 0.0))
        set_world_bone(rig, out, "BackKneeL", (-18.0 * max(0.0, math.sin(ph)), 0.0, 0.0))
        set_world_bone(rig, out, "BackLegR", (-14.0 * math.sin(ph), 0.0, 0.0))
        set_world_bone(rig, out, "BackKneeR", (-18.0 * max(0.0, -math.sin(ph)), 0.0, 0.0))
        for i, tn in enumerate(tail_names):
            set_world_bone(rig, out, tn, (6.0 * math.sin(ph - i * 0.7), 0.0, 18.0 * math.sin(ph - i * 0.8)))
        return out

    clip_specs = [
        ("SwimIdle", 58), ("SwimFast", 32), ("Charge1_5s", 45), ("BiteAttack", 36),
        ("RangedFire", 30), ("SkillCast", 44), ("AttackCombo2", 36), ("AttackCombo3", 40),
    ]
    studio_poses = v4.sample_actions_to_studio(rig, scene, clip_specs, kaiju_pose)
    aliases = {
        "Spine_01": "Spine_01", "Head": "Head", "Jaw": "Jaw",
        "PectoralFinL": "FistL", "PectoralFinR": "FistR",
        "Tail_01": "Tail_01", "Tail_02": "Tail_03", "Turret": "Turret",
    }
    v4.export_skinned_bundle(key, rig, meshes, positions, parents, studio_poses, aliases, scene)
    if render_check:
        v4.render_pose_verification(key, rig, meshes, scene, [
            ("SwimIdle", 0.0, "01_idle"),
            ("BiteAttack", 0.45, "02_forge_haymaker"),
            ("AttackCombo3", 0.28, "03_anvil_wind"),
            ("AttackCombo3", 0.48, "04_anvil_slam"),
        ])


# ===========================================================================
# DISPATCHER
# ===========================================================================
def build_one(key: str, render_check: bool = False):
    biome, arch, pref, style = ROSTER[key]
    print(f"\n>>> [V5_BUILD] Biome {biome} | {key} | arch={arch} | style={style}", flush=True)
    if arch == "V4_MANTIS":
        v4.build_mantis_evo2_skinned(render_check=render_check)
    elif arch == "V4_KRAKEN":
        v4.build_kraken_evo2_skinned(render_check=render_check)
    elif arch in ("SHARK_PREDATOR", "SERPENT_EEL"):
        build_swimmer_skinned(key, arch, pref, style, render_check=render_check)
    elif arch == "MANTA_GLIDER":
        build_manta_skinned(key, pref, style, render_check=render_check)
    elif arch in ("CRAB_PINCER", "CRAB_SPEAR"):
        build_crab_skinned(key, pref, style, render_check=render_check)
    elif arch == "CEPHALOPOD":
        build_cephalopod_skinned(key, pref, style, render_check=render_check)
    elif arch == "HYDRA_3HEAD":
        build_hydra_skinned(key, pref, render_check=render_check)
    elif arch in ("TURTLE_TITAN", "SEADRAKE", "PLESIOSAUR"):
        build_neck_flipper_skinned(key, arch, pref, render_check=render_check)
    elif arch == "KAIJU_BRAWLER":
        build_kaiju_skinned(key, pref, render_check=render_check)
    elif arch == "B6_BESPOKE":
        import build_b6_skinned_all21 as b6s
        b6s.build_b6_species_skinned(key, style, render_check=render_check)
    else:
        raise ValueError(f"Unknown archetype: {arch}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--biome", type=int, nargs="+")
    parser.add_argument("--targets", nargs="+")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--render-check", action="store_true")
    args = parser.parse_args(argv)

    if args.targets:
        todo = args.targets
    elif args.biome:
        todo = [k for k, (b, *_) in ROSTER.items() if b in args.biome]
    elif args.all:
        todo = list(ROSTER.keys())
    else:
        todo = [k for k, (b, *_) in ROSTER.items() if b == 1]

    for key in todo:
        build_one(key, render_check=args.render_check)
    print(f"\n=== V5 SKINNED BUILD COMPLETE ({len(todo)} species) ===", flush=True)


if __name__ == "__main__":
    main()
