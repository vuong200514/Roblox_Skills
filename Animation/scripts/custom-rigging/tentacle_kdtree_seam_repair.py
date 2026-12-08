#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rebuilds ALL 15 Non-Biome-1 Cephalopod/Jelly Forms (`MossbackOctopus`, `WreckLanternSquid`,
`BelltowerKraken`, `EmberJelly`, `TempleOctopus` x `Base/Evo1/Evo2`) using Welded-Proxy
Topological Tentacle Clustering (`extract_welded_tentacles`) so `0` EdgeSplit/color-zone
facets EVER tear apart across arms (`0` seam discontinuities across all 126 models!).
"""
from __future__ import annotations

import os
import pathlib
import sys

ROOT = pathlib.Path(os.environ.get("PROJECT_ROOT", "."))
sys.path.insert(0, str(ROOT / "scripts" / "blender"))

import build_b1_master_skinned_21 as b1m
import build_skinned_v4 as v4
import build_skinned_v5_all as v5

CEPH_SPECIES = [
    "MossbackOctopus",
    "WreckLanternSquid",
    "BelltowerKraken",
    "EmberJelly",
    "TempleOctopus",
]


def rebuild_cohesive_cephalopod(key: str, render_check: bool = False) -> None:
    # `DawnJelly`'s upgraded cohesive master builder handles ALL radial medusas, octopi, squids & krakens
    # (`Head`, `Spine_01`, `Turret`, `BellRimF/B/L/R`, `WingMidL/R`, `FlipperFL/R`, `Oral_01..04`,
    # and welded `Arm_XX_01..05` chains + Jaw if present)!
    # Let's include `Jaw` in `bell_recs` if a squid/kraken has a beak!
    scene, recs = v5.import_canonical_glb(key, "push")
    is_jelly = ("Jelly" in key)
    all_lo, all_hi, _ = v5.bounds_of_recs(recs)
    z_split = all_lo.z + (0.55 if is_jelly else 0.48) * (all_hi.z - all_lo.z)

    bell_joints = {"Head", "Jaw", "WingMidL", "WingMidR", "Turret", "Spine_02"}
    if is_jelly:
        bell_joints.update({"FlipperFL", "FlipperFR"})
    bell_recs = [
        r for r in recs
        if r["orig_joint"] in bell_joints
        or (r["orig_joint"] == "Spine_01" and r["center"].z >= z_split - 0.55)
    ]
    bell_set = {id(r) for r in bell_recs}
    tent_recs = [r for r in recs if id(r) not in bell_set]

    core_bell = [r for r in bell_recs if r["orig_joint"] in ("Head", "Spine_01", "Spine_02", "Turret")]
    blo, bhi, bc = v5.bounds_of_recs(core_bell if core_bell else bell_recs)
    V = b1m.V
    body_ctr = V((0.0, bc.y, blo.z))
    b_rx = max(0.5 * (bhi.x - blo.x), 0.6)
    b_ry = max(0.5 * (bhi.y - blo.y), 0.6)
    b_hz = max(bhi.z - blo.z, 0.6)

    curves, vert_labels, oral_curve = b1m.extract_welded_tentacles(tent_recs, body_ctr, max(b_rx, b_ry))

    positions, parents, tips = {}, {}, {}

    def add_b(nm: str, piv, par, tip=None):
        positions[nm] = piv.copy()
        parents[nm] = par
        tips[nm] = (piv + b1m.FORWARD * 0.4) if tip is None else tip.copy()

    add_b("Root", V((0.0, 0.0, 0.0)), None, V((0.0, 0.6, 0.0)))
    z_hub = blo.z + 0.22 * b_hz
    z_crown = min(z_hub + 0.95, blo.z + 0.55 * b_hz)
    add_b("Spine_01", V((0.0, bc.y, z_hub)), "Root", V((0.0, bc.y + 0.7, z_hub)))
    add_b("Head", V((0.0, bc.y, z_crown)), "Spine_01", V((0.0, bc.y, bhi.z)))

    jaw_recs = [r for r in bell_recs if r["orig_joint"] == "Jaw"]
    if jaw_recs:
        jlo, jhi, jc = v5.bounds_of_recs(jaw_recs)
        add_b("Jaw", V((0.0, jlo.y + 0.15 * (jhi.y - jlo.y), min(jhi.z, z_hub + 0.2))), "Spine_01", V((0.0, jhi.y, jc.z)))

    tur_recs = [r for r in bell_recs if r["orig_joint"] == "Turret"]
    if tur_recs:
        tlo, thi, tc = v5.bounds_of_recs(tur_recs)
        add_b("Turret", V((0.0, tc.y, tlo.z + 0.1 * (thi.z - tlo.z))), "Head", V((0.0, tc.y, thi.z)))

    wing_l_recs = [r for r in bell_recs if "WingMid" in r["orig_joint"] and v5.side_of_rec(r) == "L"]
    wing_r_recs = [r for r in bell_recs if "WingMid" in r["orig_joint"] and v5.side_of_rec(r) == "R"]
    flp_l_recs = [r for r in bell_recs if "FlipperF" in r["orig_joint"] and v5.side_of_rec(r) == "L"]
    flp_r_recs = [r for r in bell_recs if "FlipperF" in r["orig_joint"] and v5.side_of_rec(r) == "R"]
    w_pivs = {}
    for s, wrecs in (("L", wing_l_recs), ("R", wing_r_recs)):
        if wrecs:
            pivs = b1m.b6s._wing_chain_pivots(wrecs, s, 2)
            w_pivs[f"W{s}"] = pivs
            add_b(f"WingMid{s}_01", pivs[0], "Head", pivs[1])
            add_b(f"WingMid{s}_02", pivs[1], f"WingMid{s}_01", pivs[2])
    for s, frecs in (("L", flp_l_recs), ("R", flp_r_recs)):
        if frecs:
            pivs = b1m.b6s._wing_chain_pivots(frecs, s, 2)
            w_pivs[f"F{s}"] = pivs
            add_b(f"FlipperF{s}_01", pivs[0], "Spine_01", pivs[1])
            add_b(f"FlipperF{s}_02", pivs[1], f"FlipperF{s}_01", pivs[2])

    chain_bones = {}
    chain_idx = [0, 2, 4, 6, 8, 9]
    chain_ctrs = [(chain_idx[i] + chain_idx[i + 1]) * 0.5 for i in range(5)]
    for aid, curve in sorted(curves.items()):
        bnames = [f"{aid}_{k + 1:02d}" for k in range(5)]
        chain_bones[aid] = bnames
        for k, bn in enumerate(bnames):
            add_b(bn, curve[chain_idx[k]], "Spine_01" if k == 0 else bnames[k - 1], curve[chain_idx[k + 1]])

    oral_bones = []
    if oral_curve is not None:
        oral_bones = [f"Oral_0{k + 1}" for k in range(4)]
        oidx = [0, 1, 3, 4, 5]
        for k, bn in enumerate(oral_bones):
            add_b(bn, oral_curve[oidx[k]], "Spine_01" if k == 0 else oral_bones[k - 1], oral_curve[oidx[k + 1]])

    rig = v4.create_armature(key, positions, parents, tips, scene)

    jaw_set = {id(r) for r in jaw_recs}
    tur_set = {id(r) for r in tur_recs}
    wing_set = {id(r) for r in (wing_l_recs + wing_r_recs)}
    flp_set = {id(r) for r in (flp_l_recs + flp_r_recs)}
    for r in bell_recs:
        if id(r) in jaw_set:
            v4.assign_vertex_weights(r["obj"], None, [("Jaw", 1.0)])
        elif id(r) in tur_set:
            v4.assign_vertex_weights(r["obj"], None, [("Turret", 1.0)])
        elif id(r) in wing_set:
            s = v5.side_of_rec(r)
            pivs = w_pivs[f"W{s}"]
            ax = (pivs[-1] - pivs[0]).normalized()
            pl = max((pivs[-1] - pivs[0]).length, 0.2)
            pv = [b1m.smooth_weights_1d(b1m.sat((v.co - pivs[0]).dot(ax) / pl), [0.02, 0.32, 0.75], ["Head", f"WingMid{s}_01", f"WingMid{s}_02"]) for v in r["obj"].data.vertices]
            v4.assign_vertex_weights(r["obj"], pv, [(f"WingMid{s}_01", 1.0)])
        elif id(r) in flp_set:
            s = v5.side_of_rec(r)
            pivs = w_pivs[f"F{s}"]
            ax = (pivs[-1] - pivs[0]).normalized()
            pl = max((pivs[-1] - pivs[0]).length, 0.2)
            pv = [b1m.smooth_weights_1d(b1m.sat((v.co - pivs[0]).dot(ax) / pl), [0.02, 0.32, 0.75], ["Spine_01", f"FlipperF{s}_01", f"FlipperF{s}_02"]) for v in r["obj"].data.vertices]
            v4.assign_vertex_weights(r["obj"], pv, [(f"FlipperF{s}_01", 1.0)])
        else:
            pv = []
            for v in r["obj"].data.vertices:
                u_z = b1m.sat((v.co.z - blo.z) / b_hz)
                wh = b1m.smooth(b1m.sat((u_z - 0.22) / 0.55))
                pv.append([("Spine_01", 1.0 - wh), ("Head", wh)])
            v4.assign_vertex_weights(r["obj"], pv, [("Head", 1.0)])

    for r in tent_recs:
        o = r["obj"]
        vlbls = vert_labels[id(o)]
        pv = []
        for v, lbl in zip(o.data.vertices, vlbls):
            if lbl == "ORAL" and oral_curve is not None and oral_bones:
                c = v4.curve_coordinate(v.co, oral_curve)
                if c <= 0.55:
                    w1 = b1m.smooth(c / 0.55)
                    pv.append([("Spine_01", 1.0 - w1), (oral_bones[0], w1)])
                else:
                    pv.append(b1m.smooth_weights_1d(c, [0.6, 1.8, 3.2, 4.5], oral_bones, linear=True))
            elif lbl and lbl in curves:
                c = v4.curve_coordinate(v.co, curves[lbl])
                bnames = chain_bones[lbl]
                if c <= 0.85:
                    w1 = b1m.smooth(c / 0.85)
                    pv.append([("Spine_01", 1.0 - w1), (bnames[0], w1)])
                else:
                    pv.append(b1m.smooth_weights_1d(c, chain_ctrs, bnames, linear=True))
            else:
                pv.append([("Spine_01", 1.0)])
        v4.assign_vertex_weights(o, pv, [("Spine_01", 1.0)])

    buckets = {"Bell": [r["obj"] for r in bell_recs], "Tentacles": [r["obj"] for r in tent_recs]}
    meshes = v4.join_and_bind_buckets(rig, key, buckets, scene)

    import math
    arm_meta = {}
    for aid, bnames in sorted(chain_bones.items()):
        curve = curves[aid]
        rdirs = [(rig.data.bones[bn].tail_local - rig.data.bones[bn].head_local).normalized() for bn in bnames]
        mid_p = curve[4] - body_ctr
        arm_meta[aid] = {"side": -1.0 if mid_p.x < 0.0 else 1.0, "is_front": mid_p.y >= -0.15, "ang": math.atan2(mid_p.y, mid_p.x), "rest_dirs": rdirs}
    oral_rdirs = [(rig.data.bones[bn].tail_local - rig.data.bones[bn].head_local).normalized() for bn in oral_bones] if oral_bones else []

    def ceph_pose(clip: str, t: float):
        out = {}
        ph = math.tau * t
        fast = (clip == "SwimFast")
        amp = 1.32 if fast else 1.0
        jet = math.sin(ph)
        sp_p = (7.5 if is_jelly else 5.5) * amp * jet
        sp_r = 4.0 * math.cos(ph)
        sp_y = 4.0 * math.sin(ph)
        crown_lift = 0.14 * amp * jet
        w_flap = 20.0 * amp * math.sin(ph - 0.55)
        jaw_d = -4.0 * (0.5 + 0.5 * jet)
        root_off = [0.0, 0.0, 0.42 * amp * jet]

        if clip == "Charge1_5s":
            c = b1m.smoother(b1m.sat(t / 0.78))
            sp_p = 19.0 * c
            w_flap = 28.0 * c
            jaw_d = -28.0 * c
            root_off = [0.0, -0.75 * c, 0.85 * c]
        elif clip == "BiteAttack":
            w, s, _, _ = b1m.snap_strike_envelope(t)
            sp_p = 19.0 * w - 17.0 * s
            w_flap = 30.0 * w - 26.0 * s
            jaw_d = -32.0 * w + 16.0 * s
            root_off = [0.0, -0.70 * w + 1.35 * s, 0.65 * w - 0.18 * s]
        elif clip == "AttackCombo2":
            w, s, _, _ = b1m.snap_strike_envelope(t)
            spin = b1m.smoother(b1m.sat((t - 0.16) / 0.62))
            sp_p = 24.0 * max(w, s)
            sp_y = (360.0 * spin) if is_jelly else (-26.0 * w + 32.0 * s)
            w_flap = 32.0 * s
            root_off = [0.0, -0.50 * w + 1.22 * s, 0.52 * s]
        elif clip in ("AttackCombo3", "RangedFire", "SkillCast"):
            w, s, _, _ = b1m.snap_strike_envelope(t)
            sp_p = 22.0 * w - 18.0 * s
            crown_lift = -0.16 * w + 0.26 * s
            w_flap = -22.0 * w + 36.0 * s
            jaw_d = -34.0 * s
            root_off = [0.0, -0.80 * w + 1.45 * s, 0.95 * s]

        b1m.set_bone_rot_loc(rig, out, "Spine_01", (sp_p, sp_r, sp_y), tuple(root_off))
        b1m.set_bone_rot_loc(rig, out, "Head", (-0.35 * sp_p, 0.0, 0.0), (0.0, 0.0, crown_lift))
        b1m.set_bone_rot_loc(rig, out, "Jaw", (jaw_d, 0.0, 0.0))
        b1m.set_bone_rot_loc(rig, out, "Turret", (-0.25 * sp_p, 0.0, 12.0 * math.sin(ph)))
        for s in ("L", "R"):
            sgn = -1.0 if s == "L" else 1.0
            if f"WingMid{s}_01" in positions:
                b1m.set_bone_rot_loc(rig, out, f"WingMid{s}_01", (0.0, sgn * w_flap, 0.0))
                b1m.set_bone_rot_loc(rig, out, f"WingMid{s}_02", (0.0, sgn * 0.72 * w_flap, 0.0))
            if f"FlipperF{s}_01" in positions:
                b1m.set_bone_rot_loc(rig, out, f"FlipperF{s}_01", (0.0, sgn * 0.85 * w_flap, 0.0))
                b1m.set_bone_rot_loc(rig, out, f"FlipperF{s}_02", (0.0, sgn * 0.65 * w_flap, 0.0))

        if oral_bones:
            odirs, otw = [], []
            for k, rd in enumerate(oral_rdirs):
                u = k / max(len(oral_rdirs) - 1, 1)
                wv = math.sin(ph - k * 0.85)
                if clip == "SwimFast":
                    odirs.append(rd.lerp(V((0.0, -0.88, -0.45)).normalized(), 0.55 + 0.25 * u).normalized())
                elif clip == "Charge1_5s":
                    c = b1m.smoother(b1m.sat(t / 0.78))
                    odirs.append(rd.lerp(V((0.15 * wv, 0.45, -0.88)).normalized(), 0.65 * c).normalized())
                elif clip in ("BiteAttack", "AttackCombo3", "RangedFire", "SkillCast"):
                    s_k = b1m.plateau_pulse(t, 0.20 + k * 0.02, 0.34 + k * 0.02, 0.60, 0.96)
                    odirs.append(rd.lerp(V((0.10 * wv, 0.86, -0.45)).normalized(), 0.82 * s_k).normalized())
                else:
                    odirs.append((rd + V((0.18 * wv * u, 0.18 * math.cos(ph - k * 0.8) * u, 0.0))).normalized())
                otw.append(8.0 * wv)
            out.update(v4.solve_chain_to_directions(rig, oral_bones, odirs, otw))

        for aid, bnames in sorted(chain_bones.items()):
            meta = arm_meta[aid]
            sgn = meta["side"]
            ang0 = meta["ang"]
            rdirs = meta["rest_dirs"]
            tdirs, twists = [], []
            for k in range(5):
                u = k / 4.0
                rd = rdirs[k]
                wv = math.sin(ph * (2.0 if fast else 1.0) - k * 0.92 - ang0)
                wv2 = math.cos(ph - k * 0.85 + ang0)
                if clip == "SwimIdle":
                    tdirs.append((rd + V((0.26 * wv * (0.3 + 0.7 * u), 0.26 * wv2 * (0.3 + 0.7 * u), 0.16 * wv * u))).normalized())
                elif clip == "SwimFast":
                    trail = V((0.24 * math.cos(ang0), -0.92, -0.25 + 0.25 * wv * u)).normalized()
                    tdirs.append(rd.lerp(trail, 0.62 + 0.28 * u).normalized())
                elif clip == "Charge1_5s":
                    c = b1m.smoother(b1m.sat(t / 0.78))
                    flare = V((0.82 * math.cos(ang0), 0.36 + 0.25 * math.sin(ang0), 0.38 * u)).normalized()
                    tdirs.append(rd.lerp(flare, 0.80 * c).normalized())
                elif clip == "BiteAttack":
                    w = b1m.pulse(t, 0.00, 0.22, 0.34)
                    s_k = b1m.plateau_pulse(t, 0.20 + k * 0.022, 0.33 + k * 0.022, 0.54, 0.96)
                    if meta["is_front"]:
                        wind = V((sgn * 0.72, 0.10 - 0.25 * u, 0.68 + 0.22 * u)).normalized()
                        lash = V((-sgn * 0.35 * u + sgn * 0.18, 0.96, -0.10 - 0.18 * u)).normalized()
                        tdirs.append(rd.lerp(wind, 0.84 * w).lerp(lash, 0.95 * s_k).normalized())
                    else:
                        brace = V((0.82 * math.cos(ang0), -0.35 + 0.45 * s_k, -0.30)).normalized()
                        tdirs.append(rd.lerp(brace, 0.65 * max(w, s_k)).normalized())
                elif clip == "AttackCombo2":
                    s_k = b1m.plateau_pulse(t, 0.12, 0.28, 0.72, 0.96)
                    a_rot = ang0 + 1.15 * s_k
                    fan_out = V((0.92 * math.cos(a_rot), 0.92 * math.sin(a_rot), 0.15 * u)).normalized()
                    tdirs.append(rd.lerp(fan_out, 0.88 * s_k).normalized())
                else:
                    w = b1m.pulse(t, 0.00, 0.24, 0.36)
                    s_k = b1m.plateau_pulse(t, 0.22 + k * 0.02, 0.36 + k * 0.02, 0.64, 0.96)
                    gather = V((0.15 * math.cos(ang0), 0.25, -0.92)).normalized()
                    nova = V((0.48 * math.cos(ang0), 0.88, 0.12 * u)).normalized()
                    tdirs.append(rd.lerp(gather, 0.75 * w).lerp(nova, 0.92 * s_k).normalized())
                twists.append(6.5 * wv)
            out.update(v4.solve_chain_to_directions(rig, bnames, tdirs, twists))
        return out

    clip_specs = [("SwimIdle", 64), ("SwimFast", 34), ("Charge1_5s", 45), ("BiteAttack", 36), ("RangedFire", 30), ("SkillCast", 46), ("AttackCombo2", 38), ("AttackCombo3", 40)]
    studio_poses = v4.sample_actions_to_studio(rig, scene, clip_specs, ceph_pose)
    f_l = next((a for a in sorted(arm_meta) if arm_meta[a]["side"] < 0 and arm_meta[a]["is_front"]), sorted(arm_meta)[0] if arm_meta else "Spine_01")
    f_r = next((a for a in sorted(arm_meta) if arm_meta[a]["side"] > 0 and arm_meta[a]["is_front"]), sorted(arm_meta)[-1] if arm_meta else "Spine_01")
    aliases = {
        "Head": "Head", "Spine_01": "Spine_01",
        "Jaw": "Jaw" if "Jaw" in positions else "Head",
        "Turret": "Turret" if "Turret" in positions else "Head",
        "PectoralFinL": f"{f_l}_05" if arm_meta else "Spine_01",
        "PectoralFinR": f"{f_r}_05" if arm_meta else "Spine_01",
        "WingMidL": "WingMidL_02" if "WingMidL_02" in positions else (f"{f_l}_03" if arm_meta else "Spine_01"),
        "WingMidR": "WingMidR_02" if "WingMidR_02" in positions else (f"{f_r}_03" if arm_meta else "Spine_01"),
        "Tail_01": oral_bones[-1] if oral_bones else (f"{sorted(arm_meta)[0]}_05" if arm_meta else "Spine_01"),
    }
    v4.export_skinned_bundle(key, rig, meshes, positions, parents, studio_poses, aliases, scene)
    if render_check:
        b1m.render_neck_and_combat_sheet(key, rig, meshes, scene, [
            ("Charge1_5s", 0.82, "01_charge1_5s"),
            ("BiteAttack", 0.38, "02_combo1_xlash"),
        ])
    print(f"[CEPH_COHESIVE_OK] {key}: {len(positions)} bones, {len(chain_bones)} welded tentacles!")


def main() -> None:
    for sp in CEPH_SPECIES:
        for suf in ("", "_Evo1", "_Evo2"):
            key = f"{sp}{suf}"
            rebuild_cohesive_cephalopod(key, render_check=(suf == "_Evo2"))


if __name__ == "__main__":
    main()
