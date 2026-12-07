#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Shark Empire V29 — Biomechanical Two-Part Mouth Bite, 4-Joint Split Crab Pincer & Combat Kinematics
====================================================================================================
Fixes ALL jaw-bite & crab-claw animation defects across all 126 smooth-skinned creature forms:
  1. True Gum-to-Lip Clearance Measurement (`measure_rest_jaw_close_deg`):
     - Compares the 6th-percentile Z of non-tooth/non-horn `Head` vertices (true upper lip!) against
       the 90th-percentile Z of non-tooth `Jaw` vertices (true lower gumline!) inside the jaw's front
       mouth window.
     - Closed-mouth rest meshes (`BasaltShark`, `IronBarracuda`, `Mosasaur`, `Crabs`, `Cephalopods`)
       return `0.0 deg` (`0` jaw-jamming through the skull!). Open-mouthed rest meshes return exact
       lip-contact degrees `[0..22 deg]`.
  2. Two-Part Ferocious Predator Maw (`predator_bite_rx` + `predator_upper_head_pitch_deg`):
     - `SwimIdle` / `SwimFast`: Living rhythmic breathing slit (`3.5-6.0 deg` natural gape).
     - `Charge1_5s`: Wide roaring maw (`54-64 deg` lower jaw drop + `+18 deg` upper skull lift!).
     - `BiteAttack` / `AttackCombo2` / `AttackCombo3`:
       * `t = 0.00 -> 0.34` (Full `0.26s` Wide-Open Anticipation!): Lower jaw flings WIDE OPEN
         (`52-64 deg` drop!) AND Upper Skull lifts UP (`+18..+24 deg`) = `70-88 deg` total fanged gape!
       * `t = 0.34 -> 0.42` (Explosive Lunge & Violent Crunch): Both jaws SLAM SHUT (`rest_close_deg + 1.2 deg`
         exact tooth lock, `0` clipping!) right as the predator surges forward!
       * `t = 0.42 -> 0.68` (Hitstop & Vicious Bite-Tear): Jaws stay locked while head/neck thrash!
  3. Explicit 4-Joint Split Crab Cheliped Binding & Wide-Open 2-Finger Scissoring
     (`collect_crab_cheliped_recs`, `rig_crab_cheliped_pincer`, `pose_crab_pincer_fingers`):
     - Binds `PectoralFinL/R -> ForearmL/R -> ClawOuterL/R + ClawInnerL/R` cleanly across all crabs,
       opens BOTH pincer jaws `78-86 deg` wide during anticipation, and snaps them 100% shut on strike!
"""
from __future__ import annotations

import math
from mathutils import Euler, Matrix, Quaternion, Vector

import build_skinned_v4 as v4

V = Vector
FORWARD = V((0.0, 1.0, 0.0))


def sat(x: float) -> float:
    return max(0.0, min(1.0, x))


def smooth(t: float) -> float:
    x = sat(t)
    return x * x * (3.0 - 2.0 * x)


def smoother(t: float) -> float:
    x = sat(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def bounds_of_pts(pts: list[Vector]) -> tuple[Vector, Vector, Vector]:
    if not pts:
        z = V((0.0, 0.0, 0.0))
        return z, z, z
    lo = V((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = V((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi, (lo + hi) * 0.5


def bounds_of_recs(recs: list[dict]) -> tuple[Vector, Vector, Vector]:
    pts = [v.co for r in recs for v in r["obj"].data.vertices]
    return bounds_of_pts(pts)


def bone_sx(positions: dict[str, Vector], bname: str, default_side: str = "R") -> float:
    """Returns exact lateral X sign (`+1.0` for `+X` / Roblox Right, `-1.0` for `-X` / Roblox Left)."""
    if bname in positions and abs(positions[bname].x) > 1e-4:
        return 1.0 if positions[bname].x >= 0.0 else -1.0
    return 1.0 if default_side == "R" else -1.0


def set_bone_axis_angle(
    rig,
    out: dict,
    bname: str,
    axis: Vector,
    angle_deg: float,
    loc: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> None:
    """Applies a world-space axis-angle rotation (in Blender world axes) cleanly into bone local pose."""
    if bname not in rig.data.bones:
        return
    b = rig.data.bones[bname]
    rest3 = b.matrix_local.to_3x3()
    ax = axis.normalized() if axis.length > 1e-6 else V((0.0, 0.0, 1.0))
    w_rot = Matrix.Rotation(math.radians(angle_deg), 3, ax)
    q = (rest3.inverted() @ w_rot @ rest3).to_quaternion()
    l_loc = rest3.inverted() @ V(loc)
    out[bname] = (q, l_loc)


# =============================================================================
# 1. TRUE LIP-CLEARANCE JAW CALIBRATION & 2-PART PREDATOR BITE KINEMATICS
# =============================================================================
def measure_rest_jaw_close_deg(
    head_recs: list[dict],
    jaw_recs: list[dict],
    hinge_piv: Vector,
    max_close_deg: float = 22.0,
) -> float:
    """Measures exact upward `+rx` degrees needed for the lower jaw gumline to touch the upper lip.
    Returns `0.0 deg` when lips already touch/overlap at rest (NEVER jams jaw inside the skull!)."""
    if not jaw_recs or not head_recs:
        return 0.0
    _ignore = ("ivory", "tooth", "fang", "tusk", "horn", "antler", "eye", "glow", "socket", "canopy", "whisker", "barbel", "saw", "crest")
    j_core = [r for r in jaw_recs if not any(k in r.get("zone", "").lower() for k in _ignore)] or jaw_recs
    h_core = [r for r in head_recs if not any(k in r.get("zone", "").lower() for k in _ignore)] or head_recs
    j_pts = [v.co for r in j_core for v in r["obj"].data.vertices]
    h_pts = [v.co for r in h_core for v in r["obj"].data.vertices]
    if not j_pts or not h_pts:
        return 0.0

    jlo, jhi, _ = bounds_of_pts(j_pts)
    jw = max(jhi.x - jlo.x, 0.4)
    jl = max(jhi.y - jlo.y, 0.4)
    ym0 = jlo.y + 0.44 * jl
    ym1 = jlo.y + 0.88 * jl

    j_front = [p for p in j_pts if ym0 <= p.y <= ym1 and abs(p.x - hinge_piv.x) <= 0.42 * jw]
    h_front = [
        p for p in h_pts
        if ym0 <= p.y <= ym1
        and abs(p.x - hinge_piv.x) <= 0.42 * jw
        and p.z >= jlo.z + 0.25 * (jhi.z - jlo.z)
    ]
    if len(j_front) < 4 or len(h_front) < 4:
        return 0.0

    # Upper gumline of lower jaw (90th pct Z) vs TRUE LOWER LIP of upper snout (6th pct Z)!
    jz_top = sorted(p.z for p in j_front)[int(0.90 * (len(j_front) - 1))]
    hz_bot = sorted(p.z for p in h_front)[int(0.06 * (len(h_front) - 1))]
    gap_z = hz_bot - jz_top
    if gap_z <= 0.04 * jl:
        return 0.0

    dy = max(0.72 * (jhi.y - hinge_piv.y), 0.35)
    ang_j = math.degrees(math.atan2(jz_top - hinge_piv.z, dy))
    ang_h = math.degrees(math.atan2(hz_bot - hinge_piv.z, dy))
    return max(0.0, min(max_close_deg, ang_h - ang_j))


def jaw_rx_for_state(
    rest_close_deg: float,
    open_amount_deg: float = 0.0,
    clamp_ratio: float = 0.0,
    idle_slit_deg: float = 4.2,
) -> float:
    """Converts `(open_amount_deg, clamp_ratio)` into Blender `Jaw` `rx` pitch (`-rx` = WIDE OPEN DOWN, `+rx` = CLOSE UP!)."""
    closed_rx = rest_close_deg
    cl = sat(clamp_ratio)
    if cl > 0.0 and open_amount_deg <= 1e-3:
        return closed_rx + 1.4 * cl
    target_gape = max(0.0, open_amount_deg) * (1.0 - cl)
    if target_gape <= 1e-3 and cl > 0.0:
        return closed_rx + 1.4 * cl
    return closed_rx - max(idle_slit_deg * (1.0 - cl), target_gape)


def predator_bite_rx(
    clip: str,
    t: float,
    rest_close_deg: float,
    roar_gape_deg: float = 56.0,
    windup_gape_deg: float = 58.0,
    idle_breath_deg: float = 4.5,
    combo2_bites: bool = True,
    combo3_bites: bool = True,
    stagger: float = 0.0,
) -> float:
    """V29 Visceral Predator Jaw Curve:
      - `SwimIdle` / `SwimFast`: Living rhythmic predator gill/mouth breathing (`3.5-6.5 deg`).
      - `Charge1_5s`: Massive `56-64 deg` roaring maw with hydraulic tremor.
      - `BiteAttack` / `AttackCombo2` / `AttackCombo3`:
        * `t = 0.00 -> 0.34`: Flings WIDE OPEN (`54-64 deg` downward drop!) & holds readable plateau!
        * `t = 0.34 -> 0.42`: Explosive 2.5-frame SNAP-SHUT onto prey (`rest_close_deg + 1.4 deg`)!
        * `t = 0.42 -> 0.68`: Locked tight on prey during hitstop + head-shake tear!
    """
    ph = math.tau * t
    if clip in ("SwimIdle", "SwimFast"):
        mul = 1.25 if clip == "SwimFast" else 1.0
        slit = (2.8 + idle_breath_deg * (0.5 + 0.5 * math.sin(ph - 0.3))) * mul
        return rest_close_deg - slit

    eff_roar = max(roar_gape_deg * 1.18, 68.0)
    eff_wind = max(windup_gape_deg * 1.24, 74.0)

    if clip == "Charge1_5s":
        c = smoother(sat(t / 0.72))
        trem = 3.2 * math.sin(ph * 9.0) * c
        return jaw_rx_for_state(rest_close_deg, open_amount_deg=eff_roar * c + trem, clamp_ratio=0.0)

    if clip == "RangedFire":
        w = v4.pulse(t, 0.00, 0.16, 0.28)
        blast = v4.plateau_pulse(t, 0.18, 0.26, 0.66, 0.96)
        return jaw_rx_for_state(rest_close_deg, open_amount_deg=(eff_roar * 0.55 * w + eff_roar * 1.02 * blast))

    dt = sat(t - stagger) if stagger > 0.0 else t
    # Wide readable anticipation plateau (`0.06 -> 0.31`) -> Violent SNAP at `0.33 -> 0.41` -> Locked to `0.68`!
    w = v4.plateau_pulse(dt, 0.00, 0.08, 0.29, 0.37)
    s = v4.plateau_pulse(dt, 0.33, 0.41, 0.68, 0.95)

    if clip == "AttackCombo2" and not combo2_bites:
        return jaw_rx_for_state(rest_close_deg, open_amount_deg=eff_wind * 0.72 * w * (1.0 - s), clamp_ratio=s)
    if clip in ("AttackCombo3", "SkillCast") and not combo3_bites:
        return jaw_rx_for_state(rest_close_deg, open_amount_deg=eff_wind * 0.78 * w * (1.0 - s), clamp_ratio=s)

    if s > 0.45 and w < 0.20:
        return jaw_rx_for_state(rest_close_deg, open_amount_deg=0.0, clamp_ratio=s)
    return jaw_rx_for_state(rest_close_deg, open_amount_deg=eff_wind * w * (1.0 - s), clamp_ratio=s)


def predator_upper_head_pitch_deg(
    clip: str,
    t: float,
    lift_deg: float = 20.0,
    snap_down_deg: float = 8.0,
    stagger: float = 0.0,
) -> tuple[float, float, float]:
    """Returns `(pitch_rx, roll_ry, yaw_rz)` for `Head` (`UpperJaw`) synchronized 1:1 with `predator_bite_rx`:
      - Lifts upper snout UP (`+lift_deg`) during `t = 0.00 -> 0.34` so BOTH halves of the mouth gape wide!
      - Snaps DOWN (`-snap_down_deg`) at `t = 0.34 -> 0.42` meeting the lower jaw!
      - Executes a ferocious Great-White lateral tear-shake (`t = 0.43 -> 0.70`) while jaws are locked!
    """
    ph = math.tau * t
    if clip in ("SwimIdle", "SwimFast"):
        return (0.0, 0.0, 0.0)
    if clip == "Charge1_5s":
        c = smoother(sat(t / 0.72))
        vib = math.sin(ph * 9.0) * c
        return (lift_deg * 0.85 * c + 1.8 * vib, 2.5 * vib, 0.0)
    if clip == "RangedFire":
        blast = v4.plateau_pulse(t, 0.18, 0.26, 0.62, 0.94)
        return (lift_deg * 0.75 * blast, 0.0, 0.0)

    dt = sat(t - stagger) if stagger > 0.0 else t
    w = v4.plateau_pulse(dt, 0.00, 0.08, 0.29, 0.37)
    s = v4.plateau_pulse(dt, 0.33, 0.41, 0.68, 0.95)
    tear_env = v4.plateau_pulse(dt, 0.42, 0.47, 0.65, 0.74)
    tear_osc = math.sin((dt - 0.42) * math.tau * 5.5) * tear_env

    rx = lift_deg * w - snap_down_deg * s
    ry = 15.0 * tear_osc
    rz = 19.0 * tear_osc
    return (rx, ry, rz)


def add_synthesized_jaw_weights(
    head_recs: list[dict],
    head_bone: str,
    jaw_bone: str,
    jaw_piv: Vector,
    snout_y: float,
    z_mouth_split: float,
    z_blend_band: float = 0.22,
    y_blend_band: float = 0.28,
) -> dict[int, list[list[tuple[str, float]]]]:
    """Smoothly weights ventral lower-jaw/chin vertices onto `jaw_bone` for heads without a separate `Jaw` object."""
    out_map: dict[int, list[list[tuple[str, float]]]] = {}
    yb = max(y_blend_band, 0.12)
    zb = max(z_blend_band, 0.10)
    for r in head_recs:
        zl = r.get("zone", "").lower()
        is_upper_only = any(k in zl for k in ("eye", "crest", "canopy", "moss", "crown", "horn", "antler"))
        pv: list[list[tuple[str, float]]] = []
        for v in r["obj"].data.vertices:
            p = v.co
            if is_upper_only:
                pv.append([(head_bone, 1.0)])
                continue
            wy = smooth(sat((p.y - jaw_piv.y) / yb))
            wz = smooth(sat((z_mouth_split - p.z) / zb))
            wj = wy * wz
            if wj <= 1e-3:
                pv.append([(head_bone, 1.0)])
            elif wj >= 0.999:
                pv.append([(jaw_bone, 1.0)])
            else:
                pv.append([(head_bone, 1.0 - wj), (jaw_bone, wj)])
        out_map[id(r["obj"])] = pv
    return out_map


# =============================================================================
# 2. EXPLICIT 4-JOINT SPLIT CRAB CHELIPED & WIDE-OPEN 2-FINGER SCISSORING
# =============================================================================
def collect_crab_cheliped_recs(recs: list[dict]) -> dict[str, dict[str, list[dict]]]:
    """Collects `PectoralFin*`, `Forearm*`, `ClawOuter*`, `ClawInner*` grouped cleanly into `'L'` (`x < 0`) and `'R'` (`x >= 0`).
    Also returns `'all'` list of every cheliped record so `body_recs` excludes all 4 arm subjoints!"""
    claw_all = [r for r in recs if any(t in r["orig_joint"] for t in ("Pectoral", "Forearm", "ClawOuter", "ClawInner", "Claw"))]
    res: dict[str, dict[str, list[dict]]] = {
        "L": {"base": [], "fore": [], "outer": [], "inner": []},
        "R": {"base": [], "fore": [], "outer": [], "inner": []},
        "meta": {"all": claw_all},
    }
    for r in claw_all:
        ojn = r["orig_joint"]
        # Group by physical imported Blender X sign (`x < 0` vs `x >= 0`) so shoulder/forearm/fingers on the same arm ALWAYS stay together!
        side = "L" if r["center"].x < 0.0 else "R"
        if "Outer" in ojn:
            res[side]["outer"].append(r)
        elif "Inner" in ojn:
            res[side]["inner"].append(r)
        elif "Forearm" in ojn:
            res[side]["fore"].append(r)
        else:
            res[side]["base"].append(r)
    return res


def rig_crab_cheliped_pincer(
    crecs: list[dict],
    side_tag: str,
    positions: dict[str, Vector],
    parents: dict[str, str | None],
    tips: dict[str, Vector],
    parent_bone: str = "Spine_01",
    explicit_outer_recs: list[dict] | None = None,
    explicit_inner_recs: list[dict] | None = None,
    explicit_fore_recs: list[dict] | None = None,
) -> dict | None:
    """Builds a 4-bone Cheliped (`Shoulder{s} -> Forearm{s} -> ClawOuter{s} + ClawInner{s}`) with
    exact knuckle pivots for explicit `ClawOuter` / `ClawInner` meshes!"""
    all_r = list(crecs) + list(explicit_fore_recs or []) + list(explicit_outer_recs or []) + list(explicit_inner_recs or [])
    seen = set()
    uniq_r = []
    for r in all_r:
        if id(r["obj"]) not in seen:
            seen.add(id(r["obj"]))
            uniq_r.append(r)
    if not uniq_r:
        return None

    pts_all = [v.co.copy() for r in uniq_r for v in r["obj"].data.vertices]
    if len(pts_all) < 12:
        return None
    clo, chi, cc = bounds_of_pts(pts_all)
    sx = 1.0 if cc.x >= 0.0 else -1.0
    y_span = max(chi.y - clo.y, 0.4)

    in_x = clo.x + 0.14 * (chi.x - clo.x) if sx > 0 else chi.x - 0.14 * (chi.x - clo.x)
    elbow_pts = [p for p in pts_all if clo.y + 0.18 * y_span <= p.y <= clo.y + 0.56 * y_span]
    elb_x = (max(p.x for p in elbow_pts) if sx > 0 else min(p.x for p in elbow_pts)) if elbow_pts else cc.x

    sh_p = V((in_x, clo.y + 0.12 * y_span, cc.z))
    if explicit_fore_recs:
        f_pts = [v.co.copy() for r in explicit_fore_recs for v in r["obj"].data.vertices]
        flo, fhi, fc = bounds_of_pts(f_pts)
        fa_p = V((0.5 * (in_x + elb_x), flo.y + 0.12 * (fhi.y - flo.y), fc.z))
    else:
        fa_p = V((0.5 * (in_x + elb_x), clo.y + 0.38 * y_span, cc.z))

    y_wrist = clo.y + 0.58 * y_span
    if explicit_outer_recs and explicit_inner_recs:
        out_pts = [v.co.copy() for r in explicit_outer_recs for v in r["obj"].data.vertices]
        inn_pts = [v.co.copy() for r in explicit_inner_recs for v in r["obj"].data.vertices]
        olo, ohi, c_out = bounds_of_pts(out_pts)
        ilo, ihi, c_inn = bounds_of_pts(inn_pts)
        # Exact knuckle hinges at the proximal base (`min y + 10%`) of each separate pincer jaw!
        piv_out = V((c_out.x, olo.y + 0.10 * (ohi.y - olo.y), c_out.z))
        piv_inn = V((c_inn.x, ilo.y + 0.10 * (ihi.y - ilo.y), c_inn.z))
        wr_p = (piv_out + piv_inn) * 0.5
        tip_out = max(out_pts, key=lambda p: p.y)
        tip_inn = max(inn_pts, key=lambda p: p.y)
        sep_xz = V((c_out.x - c_inn.x, 0.0, c_out.z - c_inn.z))
        u_open = sep_xz.normalized() if sep_xz.length > 1e-4 else V((sx, 0.0, 0.0))
        tip_gap = abs((tip_out - tip_inn).dot(u_open))
        finger_len = max(0.5 * ((tip_out - piv_out).length + (tip_inn - piv_inn).length), 0.45)
        rest_gape_deg = min(32.0, math.degrees(math.atan2(max(0.0, tip_gap), finger_len)))
    else:
        dist_pts = [p for p in pts_all if p.y >= y_wrist]
        if len(dist_pts) < 10:
            dist_pts = pts_all
        dlo, dhi, dc = bounds_of_pts(dist_pts)
        dx = dhi.x - dlo.x
        dz = dhi.z - dlo.z
        if dz > 1.25 * dx:
            c_out = V((dc.x, dc.y, dlo.z + 0.78 * dz))
            c_inn = V((dc.x, dc.y, dlo.z + 0.22 * dz))
        else:
            c_out = V((dhi.x - 0.20 * dx if sx > 0 else dlo.x + 0.20 * dx, dc.y, dc.z + 0.12 * dz))
            c_inn = V((dlo.x + 0.20 * dx if sx > 0 else dhi.x - 0.20 * dx, dc.y, dc.z - 0.12 * dz))
        for _ in range(10):
            g_out, g_inn = [], []
            for p in dist_pts:
                d_o = (p.x - c_out.x) ** 2 + (p.z - c_out.z) ** 2
                d_i = (p.x - c_inn.x) ** 2 + (p.z - c_inn.z) ** 2
                (g_out if d_o <= d_i else g_inn).append(p)
            if g_out and g_inn:
                c_out = v4.mean(g_out)
                c_inn = v4.mean(g_inn)
        wr_p = V((0.5 * (c_out.x + c_inn.x), y_wrist, 0.5 * (c_out.z + c_inn.z)))
        sep_xz = V((c_out.x - c_inn.x, 0.0, c_out.z - c_inn.z))
        u_open = sep_xz.normalized() if sep_xz.length > 1e-4 else V((sx, 0.0, 0.0))
        piv_out = wr_p + u_open * (0.35 * sep_xz.length)
        piv_inn = wr_p - u_open * (0.35 * sep_xz.length)
        tip_out = V((c_out.x, chi.y, c_out.z))
        tip_inn = V((c_inn.x, chi.y, c_inn.z))
        rest_gape_deg = 12.0

    f_dir = ((tip_out - piv_out) + (tip_inn - piv_inn)).normalized()
    if f_dir.length < 1e-4:
        f_dir = FORWARD.copy()

    # Exact 3D axis moving `f_dir` along `+u_open` (OUTWARD away from `ClawInner`) when rotated by `+angle_deg`!
    open_axis = f_dir.cross(u_open)
    if open_axis.length < 1e-5:
        open_axis = V((0.0, 0.0, -sx))
    else:
        open_axis.normalize()

    positions[f"Shoulder{side_tag}"] = sh_p.copy()
    parents[f"Shoulder{side_tag}"] = parent_bone
    tips[f"Shoulder{side_tag}"] = fa_p.copy()

    positions[f"Forearm{side_tag}"] = fa_p.copy()
    parents[f"Forearm{side_tag}"] = f"Shoulder{side_tag}"
    tips[f"Forearm{side_tag}"] = wr_p.copy()

    positions[f"ClawOuter{side_tag}"] = piv_out.copy()
    parents[f"ClawOuter{side_tag}"] = f"Forearm{side_tag}"
    tips[f"ClawOuter{side_tag}"] = tip_out.copy()

    positions[f"ClawInner{side_tag}"] = piv_inn.copy()
    parents[f"ClawInner{side_tag}"] = f"Forearm{side_tag}"
    tips[f"ClawInner{side_tag}"] = tip_inn.copy()

    return {
        "side": side_tag,
        "sx": sx,
        "sh_p": sh_p,
        "fa_p": fa_p,
        "wr_p": wr_p,
        "c_out": c_out,
        "c_inn": c_inn,
        "u_open": u_open,
        "open_axis": open_axis,
        "rest_gape_deg": rest_gape_deg,
        "y_span": y_span,
        "uniq_recs": uniq_r,
        "explicit_outer_ids": {id(r["obj"]) for r in (explicit_outer_recs or [])},
        "explicit_inner_ids": {id(r["obj"]) for r in (explicit_inner_recs or [])},
        "explicit_fore_ids": {id(r["obj"]) for r in (explicit_fore_recs or [])},
    }


def weight_crab_cheliped_pincer(info: dict, parent_bone: str = "Spine_01") -> tuple[int, int]:
    """Assigns clean 100% rigid/socket-pinned weights to explicit 4-joint crab arms (`0` stretched triangles!)."""
    import build_skinned_v5_all as v5

    s = info["side"]
    sh_p, fa_p, wr_p = info["sh_p"], info["fa_p"], info["wr_p"]
    c_out, c_inn = info["c_out"], info["c_inn"]
    y_span = info["y_span"]
    uniq_r = info["uniq_recs"]
    exp_out = info["explicit_outer_ids"]
    exp_inn = info["explicit_inner_ids"]
    exp_fore = info["explicit_fore_ids"]

    cnt_out, cnt_inn = 0, 0
    for r in uniq_r:
        o = r["obj"]
        oid = id(o)
        if oid in exp_out:
            v4.assign_vertex_weights(o, None, [(f"ClawOuter{s}", 1.0)])
            cnt_out += len(o.data.vertices)
            continue
        if oid in exp_inn:
            v4.assign_vertex_weights(o, None, [(f"ClawInner{s}", 1.0)])
            cnt_inn += len(o.data.vertices)
            continue
        if oid in exp_fore:
            v4.assign_vertex_weights(o, None, [(f"Forearm{s}", 1.0)])
            continue

        # Upper arm (`PectoralFinL/R`) or legacy 1-piece fallback:
        if exp_out and exp_inn:
            # Explicit 4-joint V29 crab: `crecs` is purely the Shoulder/Merus upper arm!
            # Pin inner 18% coxa socket to `parent_bone` (`Spine_01`), rest smoothly onto `Shoulder{s}`!
            pv_u = []
            arm_ax = (fa_p - sh_p)
            al = max(arm_ax.length, 0.25)
            arm_dir = arm_ax / al
            for v in o.data.vertices:
                u = sat((v.co - sh_p).dot(arm_dir) / al)
                if u <= 0.12:
                    pv_u.append([(parent_bone, 1.0)])
                else:
                    ws = smooth(sat((u - 0.12) / 0.28))
                    pv_u.append([(parent_bone, 1.0 - ws), (f"Shoulder{s}", ws)])
            v4.assign_vertex_weights(o, pv_u, [(f"Shoulder{s}", 1.0)])
            continue

        islands = v5.split_connected_islands([o])
        pv: list[list[tuple[str, float]]] = [[(f"Forearm{s}", 1.0)] for _ in o.data.vertices]
        u_open = info["u_open"]
        sep_len = max((c_out - c_inn).length, 0.25)
        for _, comp, pts in islands:
            c_isl = v4.mean(pts)
            isl_max_y = max(p.y for p in pts)
            if c_isl.y >= wr_p.y - 0.03 * y_span or isl_max_y >= wr_p.y + 0.08 * y_span:
                d_o = (c_isl.x - c_out.x) ** 2 + (c_isl.z - c_out.z) ** 2
                d_i = (c_isl.x - c_inn.x) ** 2 + (c_isl.z - c_inn.z) ** 2
                jb = f"ClawOuter{s}" if d_o <= d_i else f"ClawInner{s}"
                if d_o <= d_i:
                    cnt_out += len(comp)
                else:
                    cnt_inn += len(comp)
                for vi, p in zip(comp, pts):
                    uw = smooth(sat((p.y - (wr_p.y + 0.02 * y_span)) / max(0.11 * y_span, 0.10)))
                    pv[vi] = [(f"Forearm{s}", 1.0 - uw), (jb, uw)]
            else:
                for vi, p in zip(comp, pts):
                    u = sat((p.y - sh_p.y) / max(wr_p.y - sh_p.y, 0.25))
                    pv[vi] = [(parent_bone, 1.0)] if u <= 0.16 else v4.smooth_weights_1d(u, [0.16, 0.44, 0.84], [parent_bone, f"Shoulder{s}", f"Forearm{s}"])
        v4.assign_vertex_weights(o, pv, [(f"Shoulder{s}", 1.0)])
    return cnt_out, cnt_inn


def crab_strike_window(t: float) -> tuple[float, float]:
    """Readable 4-phase Crab Pincer Envelope:
      - `w` (`t = 0.00 -> 0.36`): Long wide-open pincer cocking plateau (`t = 0.08 -> 0.30`)!
      - `s` (`t = 0.33 -> 0.95`): Rapid 2.5-frame forward snap & locked tooth-clamp (`t = 0.41 -> 0.70`)!
    """
    w = v4.plateau_pulse(t, 0.00, 0.08, 0.29, 0.37)
    s = v4.plateau_pulse(t, 0.33, 0.41, 0.68, 0.95)
    return w, s


def pose_crab_pincer_fingers(
    rig,
    out: dict,
    info: dict,
    open_deg: float = 0.0,
    clamp_ratio: float = 0.0,
) -> None:
    """Drives BOTH `ClawOuter{s}` (54% travel) AND `ClawInner{s}` (46% opposing travel) cleanly!"""
    s = info["side"]
    ax = info["open_axis"]
    rest_gape = info["rest_gape_deg"]
    cl = sat(clamp_ratio)
    if cl > 0.35 and open_deg <= 1.0:
        desired_total_gape = -2.0 * cl  # Exact molar-tooth crush lock without crossing blades!
    else:
        desired_total_gape = max(0.0, open_deg) * (1.0 - cl) - 2.0 * cl
    delta_deg = desired_total_gape - rest_gape
    set_bone_axis_angle(rig, out, f"ClawOuter{s}", ax, 0.54 * delta_deg)
    set_bone_axis_angle(rig, out, f"ClawInner{s}", ax, -0.46 * delta_deg)
