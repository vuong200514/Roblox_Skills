"""
GOALBREAK — Smooth-Skinned Blocky 38-Bone Blue Lock Wave 3 Suite (8 Clips @ 30 FPS)
===================================================================================
Modular companion to `scripts/blender/build_smooth_blocky_rig.py` (38-bone rig + 6 Loco)
and `scripts/blender/build_smooth_blocky_actions.py` (7 Core Shots/Skills).
Zero mesh/skeleton duplication — imports the Single Source of Truth rig & helpers directly!

Authors 8 Iconic Blue Lock Wave 3 Clips on the exact 38-bone Smooth-Blocky rig:
  1. Trap_NagiChest     (42f = 1.40s) — Nagi Seishiro Mid-Air Jumping Chest Cushion Trap (Ref 15, Ch.83)
  2. Trap_NagiAirFoot   (46f = 1.53s) — Nagi Seishiro Floating Mid-Air Instep Dead-Stop Trap (Ref 14 + 16)
  3. Shot_JumpingHeader (40f = 1.33s) — Explosive Mid-Air Bow-to-Whip Power Header (Ref ms04 + ms20)
  4. Skill_HeelFlick    (34f = 1.13s) — Barou / Nagi Jumping Back-Heel Rainbow Flick (Ref 21)
  5. GK_DiveSave        (48f = 1.60s) — Gagamaru Full-Extension Horizontal Dive Save + Tuck Roll (Ref 24 + 25)
  6. GK_HighCatch       (42f = 1.40s) — Commanding Vertical High-Cross W-Catch + Protective Knee (Ref ms21 + ms07)
  7. GK_AcrobaticSave   (46f = 1.53s) — Gagamaru Beast Hand-Plant Inverted Scorpion Kick Save (Ref 26)
  8. Emote_FlowAwakening(64f = 2.13s) — Blue Lock Egoist Flow State Awakening & Goal Celebration

Exports:
  - assets/characters/smooth_blocky/smooth_blocky_complete.glb     (38-bone rig + ALL 21 CLIPS!)
  - assets/characters/smooth_blocky/smooth_blocky_wave3.blend      (Full editable Blender scene)
  - assets/characters/smooth_blocky/wave3_audit.json               (Turf clearance, apex & quat continuity)
  - assets/characters/smooth_blocky/qa_w3_*.png                    (8 multi-angle 3x6 QA contact sheets)
  - assets/characters/smooth_blocky/preview_smooth_blocky_wave3.mp4 (30-FPS H.264 8-clip showcase!)

Run headless via Blender 5.2 LTS:
  D:\\Blender\\blender.exe -b --factory-startup --python d:\\GoalBreak\\scripts\\blender\\build_smooth_blocky_wave3.py
"""
from __future__ import annotations

import json
import math
import os
import sys
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import bpy
from mathutils import Euler, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import build_smooth_blocky_rig as rig
import build_smooth_blocky_actions as act_mod

OUT_DIR = rig.OUT_DIR
COMPLETE_GLB_OUT = os.path.join(OUT_DIR, "smooth_blocky_complete.glb")
WAVE3_BLEND_OUT = os.path.join(OUT_DIR, "smooth_blocky_wave3.blend")
WAVE3_AUDIT_OUT = os.path.join(OUT_DIR, "wave3_audit.json")

BallTrajFn = Callable[[int], Tuple[Optional[Vector], Euler]]

eval_keys = act_mod.eval_keys
enforce_quaternion_continuity = act_mod.enforce_quaternion_continuity
set_pelvis_and_spine_aerial = act_mod.set_pelvis_and_spine_aerial


# =====================================================================
# 1. TRAP_NAGICHEST (42f = 1.40s) — Nagi Mid-Air Jumping Chest Trap (Ref 15)
#    Opposite spine physics to Header: open sternum leans BACK (+38°) at apex,
#    then EXHALES/HOLLOWS softly backward on contact (f17-21) to dead-stop ball!
# =====================================================================
def build_trap_nagi_chest(
    arm_obj: bpy.types.Object,
    spec: Dict[str, Tuple[Vector, Vector, Optional[str]]],
) -> Tuple[bpy.types.Action, int, BallTrajFn]:
    n_frames = 42
    act = rig.create_action(arm_obj, "Trap_NagiChest")

    py_k = [(1, -0.06, "io"), (6, -0.44, "io"), (11, 0.88, "out"), (16, 1.56, "out"),
            (20, 1.38, "io"), (24, 1.02, "in"), (29, 0.14, "in"), (32, -0.30, "io"), (37, -0.12, "out"), (42, -0.06, "io")]
    pz_k = [(1, 0.0, "io"), (8, 0.08, "io"), (16, 0.20, "out"), (21, -0.06, "io"),
            (31, -0.10, "io"), (42, 0.0, "io")]

    # Spine opens UP-BACKWARD (+pitch) into sternum cushion, then yields softer (+4°) at f20!
    pp_k = [(1, -6, "io"), (6, -16, "io"), (12, 8, "out"), (16, 13, "io"), (20, 16, "io"),
            (26, -2, "io"), (31, -14, "io"), (42, -6, "io")]
    s1p_k = [(1, -3, "io"), (6, -9, "io"), (12, 6, "out"), (16, 10, "io"), (20, 12, "io"),
             (26, -3, "io"), (31, -8, "io"), (42, -3, "io")]
    s2p_k = [(1, -2, "io"), (6, -7, "io"), (12, 7, "out"), (16, 11, "io"), (20, 13, "io"),
             (26, -4, "io"), (31, -6, "io"), (42, -2, "io")]
    s3p_k = [(1, -2, "io"), (6, -5, "io"), (12, 5, "out"), (16, 8, "io"), (20, 10, "io"),
             (26, -4, "io"), (31, -4, "io"), (42, -2, "io")]
    pyw_k = [(1, -4, "io"), (16, 10, "io"), (22, 6, "io"), (32, -4, "io"), (42, -4, "io")]
    syw_k = [(1, 2, "io"), (16, 6, "io"), (24, 0, "io"), (42, 2, "io")]
    prl_k = [(1, 0, "io"), (16, -6, "io"), (22, -4, "io"), (32, 0, "io"), (42, 0, "io")]
    # Head tucked forward watching the dead-stopped ball right on the sternum!
    nkp_k = [(1, -4, "io"), (6, 8, "io"), (16, -22, "io"), (21, -28, "io"),
             (28, -24, "io"), (33, -14, "io"), (42, -4, "io")]

    # Mid-air tucked legs matching manga Ref 15 (lead knee high, trail knee tucked tight under)
    rthx_k = [(9, 10, "io"), (16, 68, "out"), (21, 60, "io"), (27, 26, "io"), (31, 10, "io")]
    rk_k   = [(9, 28, "io"), (16, 98, "out"), (21, 92, "io"), (27, 46, "io"), (31, 38, "io")]
    rft_k  = [(9, -24, "io"), (16, -28, "io"), (21, -24, "io"), (27, -14, "io"), (31, 6, "io")]
    lthx_k = [(9, 4, "io"), (16, 40, "out"), (21, 34, "io"), (27, 16, "io"), (31, 6, "io")]
    lk_k   = [(9, 26, "io"), (16, 104, "out"), (21, 96, "io"), (27, 44, "io"), (31, 36, "io")]
    lft_k  = [(9, -26, "io"), (16, -32, "io"), (21, -26, "io"), (27, -14, "io"), (31, 6, "io")]

    # Arms sweep WIDE BACK-OUT opening the sternum wall (exact Ref 15 silhouette!)
    ashf_k = [(1, 8, "io"), (6, -38, "io"), (11, 24, "out"), (16, -40, "out"),
              (21, -46, "io"), (28, -16, "io"), (32, 16, "io"), (42, 8, "io")]
    asho_k = [(1, 14, "io"), (6, 22, "io"), (11, 26, "out"), (16, 48, "out"),
              (21, 56, "io"), (28, 30, "io"), (32, 24, "io"), (42, 14, "io")]
    ael_k  = [(1, 28, "io"), (6, 46, "io"), (11, 36, "out"), (16, 38, "io"),
              (21, 44, "io"), (28, 38, "io"), (32, 46, "io"), (42, 28, "io")]

    for f in range(1, n_frames + 1):
        py = eval_keys(f, py_k)
        pz = eval_keys(f, pz_k)
        world_rots, pelv_pos, pelv_delta = set_pelvis_and_spine_aerial(
            arm_obj, spec, Vector((0.0, pz, py)),
            eval_keys(f, pp_k), eval_keys(f, prl_k), eval_keys(f, pyw_k),
            eval_keys(f, s1p_k), eval_keys(f, prl_k) * 0.25, eval_keys(f, syw_k) * 0.35,
            eval_keys(f, s2p_k), eval_keys(f, prl_k) * 0.25, eval_keys(f, syw_k) * 0.35,
            eval_keys(f, s3p_k), eval_keys(f, prl_k) * 0.25, eval_keys(f, syw_k) * 0.30,
            eval_keys(f, nkp_k), 0.0, -eval_keys(f, pyw_k) * 0.45,
            f,
        )
        if f <= 9 or f >= 30:
            toe_lift = 0.0 if (f <= 6 or f >= 32) else 0.14
            rig.apply_leg_pose_ik(arm_obj, world_rots, spec, "L", pelv_pos, pelv_delta,
                                  Vector((-0.56, 0.10 + pz * 0.5, 0.16 + toe_lift)), 0.0, 4.0, -8.0, -0.05, f)
            rig.apply_leg_pose_ik(arm_obj, world_rots, spec, "R", pelv_pos, pelv_delta,
                                  Vector((0.56, -0.08 + pz * 0.5, 0.16 + toe_lift)), 0.0, 4.0, 8.0, 0.05, f)
        else:
            rig.apply_leg_pose_fk(arm_obj, world_rots, "R",
                                  eval_keys(f, rthx_k), -8.0, -6.0, eval_keys(f, rk_k), eval_keys(f, rft_k), 4.0, f)
            rig.apply_leg_pose_fk(arm_obj, world_rots, "L",
                                  eval_keys(f, lthx_k), 8.0, 6.0, eval_keys(f, lk_k), eval_keys(f, lft_k), 4.0, f)

        shf = eval_keys(f, ashf_k)
        sho = eval_keys(f, asho_k)
        elb = eval_keys(f, ael_k)
        rig.apply_arm_pose(arm_obj, world_rots, -1, "L", 6.0, -6.0, shf + 4.0, sho, elb, -8.0, 14.0, 18.0, f, sh_inward=-10.0)
        rig.apply_arm_pose(arm_obj, world_rots,  1, "R", 6.0, -6.0, shf - 4.0, sho + 4.0, elb + 4.0, -8.0, 14.0, 18.0, f, sh_inward=-10.0)

    def ball_fn(fr: int) -> Tuple[Optional[Vector], Euler]:
        if fr <= 17:
            t = (fr - 1) / 16.0
            by = 8.4 * (1.0 - t) + 1.05 * t
            bz = 4.6 + 3.2 * (1.0 - t) * (1.0 - 0.3 * t)
            return Vector((0.05 * (1.0 - t), by, bz)), Euler((fr * 0.25, 0.0, 0.0), "XYZ")
        elif fr <= 22:
            # DEAD-STOPPED right on Nagi's cushioned sternum!
            t = (fr - 17) / 5.0
            return Vector((0.0, 1.05 - 0.14 * t, 4.55 - 0.35 * t)), Euler((4.25 + t * 0.2, 0.0, 0.0), "XYZ")
        elif fr <= 33:
            # Soft gravity drop straight to Nagi's front toe!
            t = (fr - 22) / 11.0
            bz = 4.20 * (1.0 - t * t) + 0.56 * (t * t)
            by = 0.91 + 0.42 * t
            return Vector((0.12 * t, by, max(0.56, bz))), Euler((4.45 + t * 0.5, 0.0, 0.0), "XYZ")
        else:
            t = (fr - 33) / 9.0
            bounce = abs(math.sin(t * math.pi)) * 0.18 * (1.0 - t)
            return Vector((0.12, 1.33, 0.56 + bounce)), Euler((4.95, 0.0, 0.0), "XYZ")

    return act, n_frames, ball_fn


# =====================================================================
# 2. TRAP_NAGIAIRFOOT (46f = 1.53s) — Nagi Floating Mid-Air Foot Trap (Ref 14 + 16)
#    Diagonal takeoff -> hunched forward-sideways hover over dead-stopped ball
#    on dorsiflexed/softened Right instep, Left leg draped under, wide wing arms!
# =====================================================================
def build_trap_nagi_air_foot(
    arm_obj: bpy.types.Object,
    spec: Dict[str, Tuple[Vector, Vector, Optional[str]]],
) -> Tuple[bpy.types.Action, int, BallTrajFn]:
    n_frames = 46
    act = rig.create_action(arm_obj, "Trap_NagiAirFoot")

    py_k = [(1, -0.06, "io"), (7, -0.40, "io"), (13, 1.15, "out"), (18, 1.66, "out"),
            (23, 1.38, "io"), (28, 0.78, "in"), (32, 0.14, "in"), (35, -0.26, "io"), (40, -0.10, "out"), (46, -0.06, "io")]
    px_k = [(1, 0.0, "io"), (8, -0.10, "io"), (18, -0.28, "io"), (24, -0.20, "io"), (34, 0.0, "io"), (46, 0.0, "io")]
    pz_k = [(1, 0.0, "io"), (8, 0.12, "io"), (18, 0.30, "out"), (25, 0.24, "io"), (35, 0.10, "io"), (46, 0.0, "io")]

    # Hunched intensely FORWARD & SIDEWAYS over the trapped ball (exact manga Ref 16!)
    pp_k  = [(1, -6, "io"), (7, -14, "io"), (13, -4, "out"), (18, -14, "io"), (23, -18, "io"),
             (29, -12, "io"), (35, -14, "io"), (46, -6, "io")]
    s1p_k = [(1, -3, "io"), (7, -7, "io"), (13, -3, "out"), (18, -9, "io"), (23, -11, "io"),
             (29, -6, "io"), (35, -7, "io"), (46, -3, "io")]
    s2p_k = [(1, -2, "io"), (7, -5, "io"), (13, -2, "out"), (18, -8, "io"), (23, -10, "io"),
             (29, -5, "io"), (35, -5, "io"), (46, -2, "io")]
    s3p_k = [(1, -2, "io"), (7, -4, "io"), (13, -2, "out"), (18, -6, "io"), (23, -8, "io"),
             (29, -4, "io"), (35, -4, "io"), (46, -2, "io")]

    prl_k = [(1, 0, "io"), (7, -4, "io"), (14, -18, "out"), (19, -20, "io"), (25, -14, "io"),
             (34, -2, "io"), (46, 0, "io")]
    srl_k = [(1, 0, "io"), (14, -12, "out"), (19, -14, "io"), (25, -8, "io"), (34, 0, "io"), (46, 0, "io")]
    pyw_k = [(1, -4, "io"), (14, -20, "io"), (20, -26, "io"), (28, -14, "io"), (36, -4, "io"), (46, -4, "io")]
    syw_k = [(1, 2, "io"), (14, -12, "io"), (20, -16, "io"), (28, -6, "io"), (36, 2, "io"), (46, 2, "io")]
    nkp_k = [(1, -4, "io"), (13, -10, "io"), (19, -26, "io"), (24, -24, "io"), (34, -12, "io"), (46, -4, "io")]

    # Right trapping leg lifted HIGH forward-inward, cradling ball on flat upper instep!
    rthx_k = [(8, 22, "io"), (14, 72, "out"), (18, 86, "io"), (23, 74, "io"), (29, 32, "io"), (34, 10, "io")]
    rthy_k = [(8, 0, "io"), (14, 14, "out"), (18, 22, "io"), (23, 18, "io"), (29, 6, "io"), (34, 0, "io")]
    rk_k   = [(8, 34, "io"), (14, 58, "out"), (18, 72, "io"), (23, 86, "io"), (29, 44, "io"), (34, 30, "io")]
    # Foot cushions downward from -14° to -38° on contact (f18->f23) absorbing 100% ball energy!
    rft_k  = [(8, -10, "io"), (14, -12, "out"), (18, -14, "io"), (23, -38, "io"), (29, -16, "io"), (34, 4, "io")]

    # Left support leg draped underneath with athletic knee bend (Ref 16 silhouette)
    lthx_k = [(8, -10, "io"), (14, 18, "out"), (18, 26, "io"), (23, 16, "io"), (29, 8, "io"), (33, 6, "io")]
    lk_k   = [(8, 20, "io"), (14, 68, "out"), (18, 76, "io"), (23, 62, "io"), (29, 26, "io"), (33, 30, "io")]
    lft_k  = [(8, -32, "io"), (14, -36, "out"), (18, -34, "io"), (23, -24, "io"), (29, -8, "io"), (33, 4, "io")]

    # Right arm flung DIAGONAL BACK-OUT counterweight (Ref 16!), Left arm swept back-down
    rshf_k = [(1, 8, "io"), (7, -34, "io"), (14, -26, "out"), (19, -32, "io"), (25, -22, "io"), (35, 12, "io"), (46, 8, "io")]
    rsho_k = [(1, 14, "io"), (7, 22, "io"), (14, 56, "out"), (19, 64, "io"), (25, 48, "io"), (35, 24, "io"), (46, 14, "io")]
    rel_k  = [(1, 28, "io"), (7, 42, "io"), (14, 20, "out"), (19, 18, "io"), (25, 26, "io"), (35, 38, "io"), (46, 28, "io")]

    lshf_k = [(1, 8, "io"), (7, -26, "io"), (14, -36, "out"), (19, -42, "io"), (25, -24, "io"), (35, 12, "io"), (46, 8, "io")]
    lsho_k = [(1, 14, "io"), (7, 20, "io"), (14, 46, "out"), (19, 54, "io"), (25, 36, "io"), (35, 22, "io"), (46, 14, "io")]
    lel_k  = [(1, 28, "io"), (7, 38, "io"), (14, 24, "out"), (19, 22, "io"), (25, 30, "io"), (35, 36, "io"), (46, 28, "io")]

    for f in range(1, n_frames + 1):
        px = eval_keys(f, px_k)
        py = eval_keys(f, py_k)
        pz = eval_keys(f, pz_k)
        srl = eval_keys(f, srl_k)
        syw = eval_keys(f, syw_k)
        world_rots, pelv_pos, pelv_delta = set_pelvis_and_spine_aerial(
            arm_obj, spec, Vector((px, pz, py)),
            eval_keys(f, pp_k), eval_keys(f, prl_k), eval_keys(f, pyw_k),
            eval_keys(f, s1p_k), srl * 0.35, syw * 0.35,
            eval_keys(f, s2p_k), srl * 0.35, syw * 0.35,
            eval_keys(f, s3p_k), srl * 0.30, syw * 0.30,
            eval_keys(f, nkp_k), -eval_keys(f, prl_k) * 0.45, 16.0 if 14 <= f <= 26 else 0.0,
            f,
        )
        if f <= 8 or f >= 33:
            rig.apply_leg_pose_ik(arm_obj, world_rots, spec, "L", pelv_pos, pelv_delta,
                                  Vector((-0.56, 0.14 + pz * 0.5, 0.16)), 0.0, 4.0, -8.0, -0.06, f)
            rig.apply_leg_pose_ik(arm_obj, world_rots, spec, "R", pelv_pos, pelv_delta,
                                  Vector((0.56, -0.06 + pz * 0.5, 0.16)), 0.0, 4.0, 8.0, 0.06, f)
        else:
            rig.apply_leg_pose_fk(arm_obj, world_rots, "R",
                                  eval_keys(f, rthx_k), eval_keys(f, rthy_k), -14.0,
                                  eval_keys(f, rk_k), eval_keys(f, rft_k), 6.0, f)
            rig.apply_leg_pose_fk(arm_obj, world_rots, "L",
                                  eval_keys(f, lthx_k), -6.0, 8.0,
                                  eval_keys(f, lk_k), eval_keys(f, lft_k), 4.0, f)

        rig.apply_arm_pose(arm_obj, world_rots, 1, "R", 12.0, -6.0,
                           eval_keys(f, rshf_k), eval_keys(f, rsho_k), eval_keys(f, rel_k), -10.0, -18.0, 8.0, f, sh_inward=-12.0)
        rig.apply_arm_pose(arm_obj, world_rots, -1, "L", 4.0, -6.0,
                           eval_keys(f, lshf_k), eval_keys(f, lsho_k), eval_keys(f, lel_k), -8.0, -12.0, 12.0, f, sh_inward=-8.0)

    def ball_fn(fr: int) -> Tuple[Optional[Vector], Euler]:
        if fr <= 18:
            t = (fr - 1) / 17.0
            bx = 3.2 * (1.0 - t) + 0.30 * t
            by = 7.6 * (1.0 - t) + 1.62 * t
            bz = 3.55 + 4.0 * (1.0 - t) * (1.0 - 0.25 * t)
            return Vector((bx, by, bz)), Euler((fr * 0.22, -fr * 0.12, 0.0), "XYZ")
        elif fr <= 24:
            # DEAD-STOPPED gliding softly downward glued cleanly ON TOP of Nagi's right instep!
            t = (fr - 18) / 6.0
            return Vector((0.30, 1.62 + 0.06 * t, 3.55 - 0.60 * t)), Euler((3.96 + 0.1 * t, -2.16, 0.0), "XYZ")
        elif fr <= 35:
            t = (fr - 24) / 11.0
            bz = 2.95 * (1.0 - t * t) + 0.56 * (t * t)
            return Vector((0.30, 1.68 + 0.12 * t, max(0.56, bz))), Euler((4.06 + 0.3 * t, -2.16, 0.0), "XYZ")
        else:
            t = (fr - 35) / 11.0
            bounce = abs(math.sin(t * math.pi)) * 0.14 * (1.0 - t)
            return Vector((0.30, 1.80, 0.56 + bounce)), Euler((4.36, -2.16, 0.0), "XYZ")

    return act, n_frames, ball_fn


# =====================================================================
# 3. SHOT_JUMPINGHEADER (40f = 1.33s) — Explosive Jumping Power Header (ms04 + ms20)
#    Deep dip -> sky-high leap (py=+2.22) + +48° archer's bow cock ->
#    VIOLENT 4-frame 90° jackknife forehead slam @ f19 -> athletic landing!
# =====================================================================
def build_shot_jumping_header(
    arm_obj: bpy.types.Object,
    spec: Dict[str, Tuple[Vector, Vector, Optional[str]]],
) -> Tuple[bpy.types.Action, int, BallTrajFn]:
    n_frames = 40
    act = rig.create_action(arm_obj, "Shot_JumpingHeader")

    py_k = [(1, -0.06, "io"), (7, -0.50, "io"), (12, 1.35, "out"), (16, 2.22, "out"),
            (19, 2.18, "io"), (24, 1.55, "in"), (29, 0.20, "in"), (32, -0.32, "io"), (36, -0.14, "out"), (40, -0.06, "io")]
    pz_k = [(1, -0.10, "io"), (7, -0.04, "io"), (15, 0.10, "out"), (19, 0.42, "out"),
            (25, 0.52, "io"), (31, 0.36, "io"), (40, 0.0, "io")]

    # Archer's bow (+48° back arch @ f15) -> VIOLENT 4f whip to -42° forward crunch @ f19!
    pp_k  = [(1, -8, "io"), (7, -18, "io"), (15, 14, "out"), (19, -16, "out"),
             (23, -18, "io"), (31, -14, "io"), (40, -8, "io")]
    s1p_k = [(1, -3, "io"), (7, -9, "io"), (15, 11, "out"), (19, -10, "out"),
             (23, -11, "io"), (31, -8, "io"), (40, -3, "io")]
    s2p_k = [(1, -2, "io"), (7, -7, "io"), (15, 13, "out"), (19, -10, "out"),
             (23, -10, "io"), (31, -6, "io"), (40, -2, "io")]
    s3p_k = [(1, -2, "io"), (7, -5, "io"), (15, 11, "out"), (19, -8, "out"),
             (23, -8, "io"), (31, -4, "io"), (40, -2, "io")]
    # Slight right-to-left glance yaw for corner-aimed power header!
    syw_k = [(1, 0, "io"), (15, -18, "out"), (19, 14, "out"), (25, 16, "io"), (34, 0, "io"), (40, 0, "io")]
    nkp_k = [(1, -4, "io"), (7, 12, "io"), (15, 18, "out"), (19, -18, "out"),
             (24, -14, "io"), (32, -8, "io"), (40, -4, "io")]

    # Trailing bowstring legs @ f15 -> explosive counter-jackknife drive @ f19 (exact ms04!)
    rthx_k = [(8, -10, "io"), (15, -26, "out"), (19, 58, "out"), (24, 42, "io"), (30, 12, "io")]
    rk_k   = [(8, 22, "io"), (15, 76, "out"), (19, 92, "out"), (24, 62, "io"), (30, 32, "io")]
    lthx_k = [(8, -12, "io"), (15, -30, "out"), (19, 26, "out"), (24, 18, "io"), (30, 8, "io")]
    lk_k   = [(8, 24, "io"), (15, 68, "out"), (19, 52, "out"), (24, 34, "io"), (30, 28, "io")]

    # Arms rip upward on takeoff (f11), wide bow-open @ f15, then RIP DOWN-BACK @ f19 (ms04!)
    rshf_k = [(1, 8, "io"), (7, -46, "io"), (11, 48, "out"), (15, 22, "out"),
              (19, -38, "out"), (24, -30, "io"), (31, 18, "io"), (40, 8, "io")]
    rsho_k = [(1, 14, "io"), (7, 18, "io"), (11, 30, "out"), (15, 58, "out"),
              (19, 34, "out"), (24, 28, "io"), (31, 22, "io"), (40, 14, "io")]
    rel_k  = [(1, 28, "io"), (7, 40, "io"), (11, 54, "out"), (15, 66, "out"),
              (19, 82, "out"), (24, 66, "io"), (31, 46, "io"), (40, 28, "io")]

    lshf_k = [(1, 8, "io"), (7, -46, "io"), (11, 44, "out"), (15, 18, "out"),
              (19, 36, "out"), (24, 26, "io"), (31, 16, "io"), (40, 8, "io")]
    lsho_k = [(1, 14, "io"), (7, 18, "io"), (11, 28, "out"), (15, 54, "out"),
              (19, 26, "out"), (24, 24, "io"), (31, 20, "io"), (40, 14, "io")]
    lel_k  = [(1, 28, "io"), (7, 40, "io"), (11, 52, "out"), (15, 62, "out"),
              (19, 98, "out"), (24, 72, "io"), (31, 44, "io"), (40, 28, "io")]

    for f in range(1, n_frames + 1):
        py = eval_keys(f, py_k)
        pz = eval_keys(f, pz_k)
        syw = eval_keys(f, syw_k)
        world_rots, pelv_pos, pelv_delta = set_pelvis_and_spine_aerial(
            arm_obj, spec, Vector((0.0, pz, py)),
            eval_keys(f, pp_k), 0.0, syw * 0.35,
            eval_keys(f, s1p_k), 0.0, syw * 0.25,
            eval_keys(f, s2p_k), 0.0, syw * 0.25,
            eval_keys(f, s3p_k), 0.0, syw * 0.25,
            eval_keys(f, nkp_k), 0.0, syw * 0.30,
            f,
        )
        if f <= 8 or f >= 30:
            rig.apply_leg_pose_ik(arm_obj, world_rots, spec, "L", pelv_pos, pelv_delta,
                                  Vector((-0.58, 0.14 + pz * 0.85, 0.16)), 0.0, 4.0, -8.0, -0.06, f)
            rig.apply_leg_pose_ik(arm_obj, world_rots, spec, "R", pelv_pos, pelv_delta,
                                  Vector((0.58, -0.10 + pz * 0.85, 0.16)), 0.0, 4.0, 8.0, 0.06, f)
        else:
            rig.apply_leg_pose_fk(arm_obj, world_rots, "R",
                                  eval_keys(f, rthx_k), -6.0, -6.0, eval_keys(f, rk_k), -28.0, 4.0, f)
            rig.apply_leg_pose_fk(arm_obj, world_rots, "L",
                                  eval_keys(f, lthx_k), 6.0, 6.0, eval_keys(f, lk_k), -30.0, 4.0, f)

        rig.apply_arm_pose(arm_obj, world_rots, 1, "R", 10.0, 2.0,
                           eval_keys(f, rshf_k), eval_keys(f, rsho_k), eval_keys(f, rel_k), -6.0, 12.0, 38.0, f, sh_inward=-8.0)
        rig.apply_arm_pose(arm_obj, world_rots, -1, "L", 10.0, 4.0,
                           eval_keys(f, lshf_k), eval_keys(f, lsho_k), eval_keys(f, lel_k), -6.0, 14.0, 40.0, f, sh_inward=14.0)

    def ball_fn(fr: int) -> Tuple[Optional[Vector], Euler]:
        if fr <= 19:
            t = (fr - 1) / 18.0
            bx = -4.2 * (1.0 - t)
            by = 4.2 * (1.0 - t) + 2.02 * t
            bz = 7.08 + 1.8 * math.sin(t * math.pi)
            return Vector((bx, by, bz)), Euler((fr * 0.25, fr * 0.18, 0.0), "XYZ")
        else:
            # Downward-driven power header bullet toward bottom corner!
            dt = (fr - 19) / 30.0
            bx = 1.6 * dt * 2.4
            by = 2.02 + 16.5 * dt
            bz = max(0.56, 7.08 - 7.8 * dt - 3.5 * dt * dt)
            return Vector((bx, by, bz)), Euler((4.75 + dt * 22.0, 3.42, 0.0), "XYZ")

    return act, n_frames, ball_fn


# =====================================================================
# 4. SKILL_HEELFLICK (34f = 1.13s) — Barou / Nagi Jumping Heel Flick (Ref 21)
#    Mid-stride hop -> right heel whips backward-upward flicking ball up over
#    defender's head, torso leaned forward-countertwisted, cool killer poise!
# =====================================================================
def build_skill_heel_flick(
    arm_obj: bpy.types.Object,
    spec: Dict[str, Tuple[Vector, Vector, Optional[str]]],
) -> Tuple[bpy.types.Action, int, BallTrajFn]:
    n_frames = 34
    act = rig.create_action(arm_obj, "Skill_HeelFlick")

    py_k = [(1, -0.06, "io"), (6, -0.28, "io"), (11, 0.72, "out"), (15, 0.96, "io"),
            (20, 0.56, "in"), (23, 0.14, "in"), (26, -0.22, "io"), (30, -0.08, "out"), (34, -0.06, "io")]
    pz_k = [(1, -0.10, "io"), (10, 0.18, "out"), (16, 0.42, "out"), (25, 0.48, "io"), (34, 0.0, "io")]

    # Forward sprint-hop tilt + arrogant twist glancing back over shoulder at flicked ball (Ref 21!)
    pp_k  = [(1, -8, "io"), (6, -16, "io"), (14, -14, "io"), (20, -10, "io"), (26, -12, "io"), (34, -8, "io")]
    s1p_k = [(1, -4, "io"), (14, -8, "io"), (24, -6, "io"), (34, -4, "io")]
    s2p_k = [(1, -2, "io"), (14, -6, "io"), (24, -4, "io"), (34, -2, "io")]
    s3p_k = [(1, -2, "io"), (14, -4, "io"), (24, -3, "io"), (34, -2, "io")]
    pyw_k = [(1, -4, "io"), (8, 12, "io"), (15, -24, "out"), (22, -16, "io"), (34, -4, "io")]
    syw_k = [(1, 2, "io"), (15, -18, "out"), (24, -6, "io"), (34, 2, "io")]
    prl_k = [(1, 0, "io"), (15, -14, "out"), (24, -4, "io"), (34, 0, "io")]
    nkp_k = [(1, -4, "io"), (15, -10, "io"), (24, -6, "io"), (34, -4, "io")]

    # Right heel whips BACK-UPWARD behind glute (thigh_x -18°, knee_bend +118°, toes dorsiflexed!)
    rthx_k = [(7, 16, "io"), (11, -6, "io"), (15, -26, "out"), (18, -16, "io"), (24, 18, "io")]
    rthy_k = [(7, 0, "io"), (15, 22, "out"), (24, 0, "io")]
    rk_k   = [(7, 36, "io"), (11, 76, "io"), (15, 118, "out"), (18, 92, "io"), (24, 34, "io")]
    rft_k  = [(7, 0, "io"), (15, 22, "out"), (24, 4, "io")]

    # Left takeoff leg tucked cleanly forward-down in mid-air hop (Ref 21!)
    lthx_k = [(7, 12, "io"), (15, 42, "out"), (20, 26, "io"), (24, 10, "io")]
    lk_k   = [(7, 28, "io"), (15, 72, "out"), (20, 44, "io"), (24, 26, "io")]

    # Ref 21 arms: Right arm clenched tight forward-bent (el 92°), Left arm flung straight back-out!
    rshf_k = [(1, 8, "io"), (8, -12, "io"), (15, 42, "out"), (22, 24, "io"), (34, 8, "io")]
    rsho_k = [(1, 14, "io"), (15, 22, "io"), (34, 14, "io")]
    rel_k  = [(1, 28, "io"), (15, 96, "out"), (24, 52, "io"), (34, 28, "io")]

    lshf_k = [(1, 8, "io"), (8, 18, "io"), (15, -40, "out"), (22, -22, "io"), (34, 8, "io")]
    lsho_k = [(1, 14, "io"), (15, 58, "out"), (24, 28, "io"), (34, 14, "io")]
    lel_k  = [(1, 28, "io"), (15, 20, "out"), (24, 32, "io"), (34, 28, "io")]

    for f in range(1, n_frames + 1):
        py = eval_keys(f, py_k)
        pz = eval_keys(f, pz_k)
        syw = eval_keys(f, syw_k)
        world_rots, pelv_pos, pelv_delta = set_pelvis_and_spine_aerial(
            arm_obj, spec, Vector((0.0, pz, py)),
            eval_keys(f, pp_k), eval_keys(f, prl_k), eval_keys(f, pyw_k),
            eval_keys(f, s1p_k), eval_keys(f, prl_k) * 0.2, syw * 0.35,
            eval_keys(f, s2p_k), eval_keys(f, prl_k) * 0.2, syw * 0.35,
            eval_keys(f, s3p_k), eval_keys(f, prl_k) * 0.2, syw * 0.30,
            eval_keys(f, nkp_k), 0.0, 26.0 if 11 <= f <= 22 else 0.0,
            f,
        )
        if f <= 7 or f >= 24:
            rig.apply_leg_pose_ik(arm_obj, world_rots, spec, "L", pelv_pos, pelv_delta,
                                  Vector((-0.56, 0.14 + pz * 0.85, 0.16)), 0.0, 4.0, -8.0, -0.05, f)
            rig.apply_leg_pose_ik(arm_obj, world_rots, spec, "R", pelv_pos, pelv_delta,
                                  Vector((0.56, -0.10 + pz * 0.85, 0.16)), 0.0, 4.0, 8.0, 0.05, f)
        else:
            rig.apply_leg_pose_fk(arm_obj, world_rots, "R",
                                  eval_keys(f, rthx_k), eval_keys(f, rthy_k), -10.0,
                                  eval_keys(f, rk_k), eval_keys(f, rft_k), 12.0, f)
            rig.apply_leg_pose_fk(arm_obj, world_rots, "L",
                                  eval_keys(f, lthx_k), 6.0, 6.0, eval_keys(f, lk_k), -26.0, 4.0, f)

        rig.apply_arm_pose(arm_obj, world_rots, 1, "R", 6.0, 6.0,
                           eval_keys(f, rshf_k), eval_keys(f, rsho_k), eval_keys(f, rel_k), -6.0, 18.0, 34.0, f, sh_inward=18.0)
        rig.apply_arm_pose(arm_obj, world_rots, -1, "L", 8.0, -4.0,
                           eval_keys(f, lshf_k), eval_keys(f, lsho_k), eval_keys(f, lel_k), -8.0, -14.0, 12.0, f, sh_inward=-10.0)

    def ball_fn(fr: int) -> Tuple[Optional[Vector], Euler]:
        if fr <= 15:
            t = (fr - 1) / 14.0
            return Vector((0.30, -0.82 - 0.12 * t, 0.56 + 1.25 * t * t)), Euler((-fr * 0.2, 0.0, 0.0), "XYZ")
        else:
            # High rainbow arc flicked cleanly up & over the player's head with zero clipping!
            t = (fr - 15) / 19.0
            by = -0.94 + 5.6 * t
            bz = 1.81 + 4.9 * math.sin(min(1.0, t * 1.04) * math.pi)
            return Vector((0.30 * (1.0 - t), by, max(0.56, bz))), Euler((-3.0 - t * 14.0, 0.0, 0.0), "XYZ")

    return act, n_frames, ball_fn


# =====================================================================
# 5. GK_DIVESAVE (48f = 1.60s) — Gagamaru Horizontal Dive Save (Ref 24 + 25)
#    Explosive lateral dive to +X -> full horizontal Superman stretch @ f18-22
#    catching/parrying top-corner missile with BOTH stretched arms -> clean side
#    tuck landing on grass (min_vert_z >= 0.0!) -> athletic spring recovery!
# =====================================================================
def build_gk_dive_save(
    arm_obj: bpy.types.Object,
    spec: Dict[str, Tuple[Vector, Vector, Optional[str]]],
) -> Tuple[bpy.types.Action, int, BallTrajFn]:
    n_frames = 48
    act = rig.create_action(arm_obj, "GK_DiveSave")

    # Dive RIGHT (+X): Pelvis stays safely above grass during horizontal slide (py=-0.62 => world Z=1.62!)
    px_k = [(1, 0.0, "io"), (6, 0.25, "io"), (12, 1.55, "out"), (18, 2.70, "out"),
            (23, 3.15, "io"), (29, 3.55, "out"), (36, 3.65, "io"), (43, 3.45, "io"), (48, 3.30, "io")]
    py_k = [(1, -0.30, "io"), (6, -0.52, "io"), (12, 0.62, "out"), (18, 1.02, "out"),
            (23, 0.52, "in"), (28, -0.62, "in"), (34, -0.60, "io"), (40, -0.38, "out"), (48, -0.22, "io")]
    pz_k = [(1, 0.0, "io"), (12, 0.24, "out"), (18, 0.36, "io"), (28, 0.22, "io"), (48, 0.15, "io")]

    # Roll RIGHT (+84° full horizontal Superman extension @ f18-22!), then roll upright smoothly f35->48
    prl_k = [(1, 0, "io"), (6, 16, "io"), (12, 62, "out"), (18, 84, "out"), (23, 86, "io"),
             (29, 82, "io"), (35, 66, "io"), (41, 20, "out"), (48, 0, "io")]
    srl_k = [(1, 0, "io"), (6, 8, "io"), (12, 10, "out"), (18, -8, "io"), (23, -6, "io"),
             (29, -8, "io"), (36, -14, "io"), (43, 0, "io"), (48, 0, "io")]
    pp_k  = [(1, -14, "io"), (6, -20, "io"), (12, -8, "out"), (18, -4, "io"), (24, -10, "io"),
             (29, -12, "io"), (37, -22, "io"), (43, -16, "io"), (48, -12, "io")]
    s1p_k = [(1, -6, "io"), (6, -8, "io"), (18, -2, "io"), (29, -6, "io"), (37, -10, "io"), (48, -5, "io")]
    s2p_k = [(1, -4, "io"), (6, -6, "io"), (18, -2, "io"), (29, -5, "io"), (37, -8, "io"), (48, -4, "io")]
    s3p_k = [(1, -3, "io"), (6, -4, "io"), (18, -2, "io"), (29, -4, "io"), (37, -6, "io"), (48, -3, "io")]
    pyw_k = [(1, 0, "io"), (6, -12, "io"), (18, -14, "io"), (28, -10, "io"), (38, -6, "io"), (48, 0, "io")]
    syw_k = [(1, 0, "io"), (18, -8, "io"), (29, -4, "io"), (48, 0, "io")]
    nkp_k = [(1, 10, "io"), (12, 16, "io"), (18, 18, "io"), (28, -10, "io"), (38, 6, "io"), (48, 10, "io")]
    nkr_k = [(1, 0, "io"), (18, -14, "io"), (29, -22, "io"), (38, -8, "io"), (48, 0, "io")]

    # Legs: full stretched trailing flight @ f14-24 (upper knee slight athletic bend), clean turf glide @ f28-35
    rthx_k = [(7, 16, "io"), (13, -10, "out"), (18, -8, "io"), (24, 14, "io"), (29, 24, "io"), (36, 48, "io"), (41, 32, "io")]
    rk_k   = [(7, 46, "io"), (13, 18, "out"), (18, 16, "io"), (24, 34, "io"), (29, 44, "io"), (36, 86, "io"), (41, 56, "io")]
    lthx_k = [(7, 10, "io"), (13, 8, "out"), (18, 16, "io"), (24, 28, "io"), (29, 36, "io"), (36, 54, "io"), (41, 24, "io")]
    lk_k   = [(7, 36, "io"), (13, 28, "out"), (18, 34, "io"), (24, 52, "io"), (29, 62, "io"), (36, 88, "io"), (41, 48, "io")]

    # BOTH ARMS stretch razor-straight parallel (+172° chest space => straight +X horizontal!) @ f17-22,
    # then HUG the caught ball tightly IN FRONT of chest with rsho=2° so right arm NEVER dips into grass!
    rshf_k = [(1, 42, "io"), (6, 36, "io"), (12, 146, "out"), (18, 172, "out"), (22, 168, "io"),
              (27, 74, "io"), (34, 68, "io"), (41, 48, "io"), (48, 42, "io")]
    rsho_k = [(1, 18, "io"), (6, 20, "io"), (12, 6, "out"), (18, 2, "out"), (22, 2, "io"),
              (27, 2, "io"), (34, 4, "io"), (41, 16, "io"), (48, 18, "io")]
    rel_k  = [(1, 68, "io"), (6, 72, "io"), (12, 14, "out"), (18, 6, "out"), (22, 12, "io"),
              (27, 104, "io"), (34, 100, "io"), (41, 76, "io"), (48, 68, "io")]
    rinw_k = [(1, 18, "io"), (18, 16, "io"), (27, 54, "io"), (34, 52, "io"), (48, 18, "io")]

    lshf_k = [(1, 42, "io"), (6, 44, "io"), (12, 148, "out"), (18, 172, "out"), (22, 168, "io"),
              (27, 74, "io"), (34, 68, "io"), (41, 48, "io"), (48, 42, "io")]
    lsho_k = [(1, 18, "io"), (6, 18, "io"), (12, 6, "out"), (18, 4, "out"), (22, 4, "io"),
              (27, 12, "io"), (34, 14, "io"), (41, 18, "io"), (48, 18, "io")]
    lel_k  = [(1, 68, "io"), (6, 70, "io"), (12, 14, "out"), (18, 6, "out"), (22, 12, "io"),
              (27, 104, "io"), (34, 100, "io"), (41, 76, "io"), (48, 68, "io")]
    linw_k = [(1, 18, "io"), (18, 16, "io"), (27, 50, "io"), (34, 48, "io"), (48, 18, "io")]

    clav_k = [(1, 4, "io"), (12, 22, "out"), (18, 28, "io"), (27, 6, "io"), (48, 4, "io")]

    for f in range(1, n_frames + 1):
        px = eval_keys(f, px_k)
        py = eval_keys(f, py_k)
        pz = eval_keys(f, pz_k)
        srl = eval_keys(f, srl_k)
        syw = eval_keys(f, syw_k)
        world_rots, pelv_pos, pelv_delta = set_pelvis_and_spine_aerial(
            arm_obj, spec, Vector((px, pz, py)),
            eval_keys(f, pp_k), eval_keys(f, prl_k), eval_keys(f, pyw_k),
            eval_keys(f, s1p_k), srl * 0.35, syw * 0.35,
            eval_keys(f, s2p_k), srl * 0.35, syw * 0.35,
            eval_keys(f, s3p_k), srl * 0.30, syw * 0.30,
            eval_keys(f, nkp_k), eval_keys(f, nkr_k), 0.0,
            f,
        )
        if f <= 7 or f >= 41:
            bx = 0.0 if f <= 7 else 3.30
            rig.apply_leg_pose_ik(arm_obj, world_rots, spec, "L", pelv_pos, pelv_delta,
                                  Vector((bx - 0.72, 0.08 + pz * 0.5, 0.16)), 0.0, 4.0, -14.0, -0.10, f)
            rig.apply_leg_pose_ik(arm_obj, world_rots, spec, "R", pelv_pos, pelv_delta,
                                  Vector((bx + 0.72, 0.08 + pz * 0.5, 0.16)), 0.0, 4.0, 14.0, 0.10, f)
        else:
            # Slight upward thigh_y lift on bottom (Right) leg during slide so right cleat NEVER dips under Z=0!
            rthy_slide = 10.0 if 24 <= f <= 36 else 0.0
            lthy_slide = 14.0 if 24 <= f <= 36 else -6.0
            rig.apply_leg_pose_fk(arm_obj, world_rots, "R",
                                  eval_keys(f, rthx_k), rthy_slide, -6.0, eval_keys(f, rk_k), -22.0, 4.0, f)
            rig.apply_leg_pose_fk(arm_obj, world_rots, "L",
                                  eval_keys(f, lthx_k), lthy_slide, 6.0, eval_keys(f, lk_k), -20.0, 4.0, f)

        cu = eval_keys(f, clav_k)
        fg = 4.0 if 13 <= f <= 23 else 24.0
        rig.apply_arm_pose(arm_obj, world_rots, 1, "R", cu, 8.0,
                           eval_keys(f, rshf_k), eval_keys(f, rsho_k), eval_keys(f, rel_k), -10.0, 8.0, fg, f,
                           sh_inward=eval_keys(f, rinw_k))
        rig.apply_arm_pose(arm_obj, world_rots, -1, "L", cu, 8.0,
                           eval_keys(f, lshf_k), eval_keys(f, lsho_k), eval_keys(f, lel_k), -10.0, 8.0, fg, f,
                           sh_inward=eval_keys(f, linw_k))

    def ball_fn(fr: int) -> Tuple[Optional[Vector], Euler]:
        if fr <= 18:
            t = (fr - 1) / 17.0
            bx = 6.25 + 2.0 * (1.0 - t)
            by = 11.5 * (1.0 - t) + 1.15 * t
            bz = 3.55 + 1.0 * (1.0 - t)
            return Vector((bx, by, bz)), Euler((fr * 0.35, -fr * 0.25, 0.0), "XYZ")
        elif fr <= 27:
            # Caught squarely between BOTH stretched gloves and yanked tightly into sternum!
            t = (fr - 18) / 9.0
            bx = 6.25 * (1.0 - t) + 4.45 * t
            by = 1.15 * (1.0 - t) + 1.30 * t
            bz = 3.55 * (1.0 - t) + 1.75 * t
            return Vector((bx, by, bz)), Euler((6.30, -4.50, 0.0), "XYZ")
        elif fr <= 37:
            # Secured tightly against chest during clean grass glide!
            t = (fr - 27) / 10.0
            return Vector((4.45 + 0.15 * t, 1.30, 1.75 + 0.25 * t)), Euler((6.30, -4.50, 0.0), "XYZ")
        else:
            # Rising cleanly with GK back into upright chest-cradle stance!
            t = (fr - 37) / 11.0
            return Vector((4.60 * (1.0 - t) + 3.30 * t, 1.30 * (1.0 - t) + 1.10 * t, 2.00 * (1.0 - t) + 3.25 * t)), Euler((6.30, -4.50, 0.0), "XYZ")

    return act, n_frames, ball_fn


# =====================================================================
# 6. GK_HIGHCATCH (42f = 1.40s) — Pro Aerial Cross High Catch (Ref ms21 + ms07)
#    Single-leg explosive vertical jump -> Right PROTECTIVE KNEE driven high
#    (+82°) while BOTH arms snatch ball sky-high in W-grip (Z ≈ 7.7) ->
#    snap-pull ball tight to sternum on dominant 2-foot landing!
# =====================================================================
def build_gk_high_catch(
    arm_obj: bpy.types.Object,
    spec: Dict[str, Tuple[Vector, Vector, Optional[str]]],
) -> Tuple[bpy.types.Action, int, BallTrajFn]:
    n_frames = 42
    act = rig.create_action(arm_obj, "GK_HighCatch")

    py_k = [(1, -0.14, "io"), (7, -0.44, "io"), (13, 1.38, "out"), (18, 2.02, "out"),
            (23, 1.50, "in"), (28, 0.16, "in"), (31, -0.32, "io"), (36, -0.14, "out"), (42, -0.10, "io")]
    pz_k = [(1, -0.12, "io"), (7, 0.0, "io"), (18, 0.34, "out"), (30, 0.38, "io"), (42, 0.22, "io")]

    # Slight proud back-arch reaching highest point (ms21!), then curls forward cradling ball!
    pp_k  = [(1, -10, "io"), (7, -18, "io"), (14, 6, "out"), (18, 8, "io"), (24, -10, "io"),
             (30, -14, "io"), (42, -6, "io")]
    s1p_k = [(1, -4, "io"), (7, -8, "io"), (18, 5, "io"), (24, -6, "io"), (30, -8, "io"), (42, -3, "io")]
    s2p_k = [(1, -3, "io"), (7, -6, "io"), (18, 6, "io"), (24, -6, "io"), (30, -6, "io"), (42, -2, "io")]
    s3p_k = [(1, -2, "io"), (7, -4, "io"), (18, 4, "io"), (24, -5, "io"), (30, -4, "io"), (42, -2, "io")]
    nkp_k = [(1, 6, "io"), (14, 24, "out"), (18, 26, "io"), (25, -10, "io"), (34, -4, "io"), (42, 4, "io")]

    # Exact ms21 silhouette: Right PROTECTIVE KNEE rockets high (+84°, knee +100°), Left trail leg straight down!
    rthx_k = [(8, 24, "io"), (14, 78, "out"), (18, 86, "io"), (23, 68, "io"), (29, 14, "io")]
    rk_k   = [(8, 46, "io"), (14, 98, "out"), (18, 102, "io"), (23, 84, "io"), (29, 32, "io")]
    lthx_k = [(8, -8, "io"), (14, -14, "out"), (18, -12, "io"), (23, -4, "io"), (29, 8, "io")]
    lk_k   = [(8, 18, "io"), (14, 16, "out"), (18, 14, "io"), (23, 20, "io"), (29, 30, "io")]

    # Both arms rocket STRAIGHT OVERHEAD (sh_fwd=+166°, sh_out=4° W-grip!) -> snap down into chest cradle!
    ashf_k = [(1, 36, "io"), (7, -28, "io"), (13, 152, "out"), (18, 166, "out"), (21, 154, "io"),
              (26, 56, "out"), (32, 48, "io"), (42, 44, "io")]
    asho_k = [(1, 18, "io"), (7, 22, "io"), (13, 8, "out"), (18, 4, "out"), (21, 8, "io"),
              (26, 22, "io"), (32, 22, "io"), (42, 20, "io")]
    ael_k  = [(1, 64, "io"), (7, 48, "io"), (13, 16, "out"), (18, 10, "out"), (21, 24, "io"),
              (26, 98, "out"), (32, 96, "io"), (42, 90, "io")]
    ainw_k = [(1, 16, "io"), (13, 20, "out"), (18, 24, "io"), (26, 44, "io"), (32, 44, "io"), (42, 42, "io")]
    clav_k = [(1, 4, "io"), (13, 24, "out"), (18, 28, "io"), (26, 6, "io"), (42, 4, "io")]

    for f in range(1, n_frames + 1):
        py = eval_keys(f, py_k)
        pz = eval_keys(f, pz_k)
        world_rots, pelv_pos, pelv_delta = set_pelvis_and_spine_aerial(
            arm_obj, spec, Vector((0.0, pz, py)),
            eval_keys(f, pp_k), 0.0, 0.0,
            eval_keys(f, s1p_k), 0.0, 0.0,
            eval_keys(f, s2p_k), 0.0, 0.0,
            eval_keys(f, s3p_k), 0.0, 0.0,
            eval_keys(f, nkp_k), 0.0, 0.0,
            f,
        )
        if f <= 8 or f >= 29:
            rig.apply_leg_pose_ik(arm_obj, world_rots, spec, "L", pelv_pos, pelv_delta,
                                  Vector((-0.60, 0.10 + pz * 0.6, 0.16)), 0.0, 4.0, -10.0, -0.06, f)
            rig.apply_leg_pose_ik(arm_obj, world_rots, spec, "R", pelv_pos, pelv_delta,
                                  Vector((0.60, -0.06 + pz * 0.6, 0.16)), 0.0, 4.0, 10.0, 0.06, f)
        else:
            rig.apply_leg_pose_fk(arm_obj, world_rots, "R",
                                  eval_keys(f, rthx_k), -6.0, -6.0, eval_keys(f, rk_k), -28.0, 4.0, f)
            rig.apply_leg_pose_fk(arm_obj, world_rots, "L",
                                  eval_keys(f, lthx_k), 4.0, 4.0, eval_keys(f, lk_k), -34.0, 4.0, f)

        shf = eval_keys(f, ashf_k)
        sho = eval_keys(f, asho_k)
        elb = eval_keys(f, ael_k)
        inw = eval_keys(f, ainw_k)
        cu = eval_keys(f, clav_k)
        fg = 4.0 if 13 <= f <= 21 else 26.0
        rig.apply_arm_pose(arm_obj, world_rots, -1, "L", cu, 8.0, shf, sho, elb, -12.0, 10.0, fg, f, sh_inward=inw)
        rig.apply_arm_pose(arm_obj, world_rots,  1, "R", cu, 8.0, shf, sho, elb, -12.0, 10.0, fg, f, sh_inward=inw)

    def ball_fn(fr: int) -> Tuple[Optional[Vector], Euler]:
        if fr <= 18:
            t = (fr - 1) / 17.0
            bx = -4.6 * (1.0 - t)
            by = 4.0 * (1.0 - t) + 0.56 * t
            bz = 7.45 + 1.5 * math.sin(t * math.pi)
            return Vector((bx, by, bz)), Euler((fr * 0.25, fr * 0.15, 0.0), "XYZ")
        elif fr <= 26:
            # Snatched sky-high between BOTH palms and yanked down into chest cradle!
            t = (fr - 18) / 8.0
            by = 0.56 + 0.58 * t
            bz = 7.45 * (1.0 - t) + 4.55 * t
            return Vector((0.0, by, bz)), Euler((4.5, 2.7, 0.0), "XYZ")
        elif fr <= 32:
            t = (fr - 26) / 6.0
            bz = 4.55 * (1.0 - t) + 3.15 * t
            return Vector((0.0, 1.15, bz)), Euler((4.5, 2.7, 0.0), "XYZ")
        else:
            t = (fr - 32) / 10.0
            return Vector((0.0, 1.15 - 0.12 * t, 3.15 + 0.30 * t)), Euler((4.5, 2.7, 0.0), "XYZ")

    return act, n_frames, ball_fn


# =====================================================================
# 7. GK_ACROBATICSAVE (46f = 1.53s) — Gagamaru Hand-Plant Scorpion Save (Ref 26)
#    Beast-reflex hand-plant inverted sideways arch: Right palm plants cleanly
#    near turf while torso vaults inverted-diagonal (+122° roll) and BOTH legs
#    whip high overhead like a scorpion tail deflecting top-corner bullet @ f20!
# =====================================================================
def build_gk_acrobatic_save(
    arm_obj: bpy.types.Object,
    spec: Dict[str, Tuple[Vector, Vector, Optional[str]]],
) -> Tuple[bpy.types.Action, int, BallTrajFn]:
    n_frames = 46
    act = rig.create_action(arm_obj, "GK_AcrobaticSave")

    # Pelvis lifts high enough during hand-plant peak (+1.52 => world Z=3.76!) so planted palm touches Z=+0.02 cleanly!
    px_k = [(1, 0.0, "io"), (7, 0.35, "io"), (14, 1.15, "out"), (20, 1.60, "io"),
            (27, 2.00, "io"), (35, 2.15, "out"), (46, 2.10, "io")]
    py_k = [(1, -0.22, "io"), (7, -0.44, "io"), (14, 1.24, "out"), (20, 1.52, "io"),
            (26, 1.08, "in"), (31, 0.18, "in"), (34, -0.28, "io"), (39, -0.18, "out"), (46, -0.16, "io")]
    pz_k = [(1, 0.0, "io"), (14, 0.18, "io"), (20, 0.25, "io"), (32, 0.15, "io"), (46, 0.10, "io")]

    # Roll past horizontal to +122° (head down-right, hips sky-left — exact Gagamaru Ref 26!) then spring back!
    prl_k = [(1, 0, "io"), (7, 22, "io"), (14, 96, "out"), (20, 122, "io"),
             (26, 86, "io"), (32, 18, "out"), (39, 4, "io"), (46, 0, "io")]
    srl_k = [(1, 0, "io"), (14, 14, "out"), (20, 18, "io"), (26, 8, "io"), (34, 0, "io"), (46, 0, "io")]
    pp_k  = [(1, -12, "io"), (7, -20, "io"), (14, 8, "out"), (20, 18, "io"),
             (27, -6, "io"), (33, -18, "io"), (46, -10, "io")]
    s1p_k = [(1, -4, "io"), (14, 6, "out"), (20, 12, "io"), (28, -4, "io"), (46, -4, "io")]
    s2p_k = [(1, -3, "io"), (14, 6, "out"), (20, 12, "io"), (28, -4, "io"), (46, -3, "io")]
    s3p_k = [(1, -2, "io"), (14, 5, "out"), (20, 10, "io"), (28, -3, "io"), (46, -2, "io")]
    pyw_k = [(1, 0, "io"), (14, -18, "io"), (20, -24, "io"), (32, -6, "io"), (46, 0, "io")]
    nkp_k = [(1, 8, "io"), (14, 16, "io"), (20, 22, "io"), (32, 6, "io"), (46, 8, "io")]

    # SCORPION WHIP LEGS (Ref 26!): Upper (Left) leg rockets straight skyward hitting ball at Z ≈ 5.8!
    # Lower (Right) leg arched behind like a feral beast!
    lthx_k = [(8, 12, "io"), (14, -10, "out"), (20, -18, "out"), (25, 22, "io"), (31, 14, "io")]
    lthy_k = [(8, 0, "io"), (14, -16, "out"), (20, -28, "out"), (25, -4, "io"), (31, 0, "io")]
    lk_k   = [(8, 34, "io"), (14, 52, "out"), (20, 22, "out"), (25, 58, "io"), (31, 36, "io")]

    rthx_k = [(8, 22, "io"), (14, -16, "out"), (20, -34, "out"), (25, 26, "io"), (31, 12, "io")]
    rthy_k = [(8, 0, "io"), (14, -8, "out"), (20, -14, "out"), (25, 0, "io"), (31, 0, "io")]
    rk_k   = [(8, 42, "io"), (14, 78, "out"), (20, 82, "out"), (25, 64, "io"), (31, 34, "io")]

    # Right arm extends straight down-overhead (+148°) planting hand cleanly near turf (Z ≈ +0.25!)
    # Left arm sweeps wide-back for feral aerial balance (exact Ref 26!)
    rshf_k = [(1, 36, "io"), (7, 48, "io"), (14, 134, "out"), (20, 148, "io"),
              (27, 94, "io"), (34, 46, "io"), (46, 36, "io")]
    rsho_k = [(1, 18, "io"), (14, 24, "out"), (20, 22, "io"), (32, 20, "io"), (46, 18, "io")]
    rel_k  = [(1, 60, "io"), (14, 16, "out"), (20, 14, "io"), (28, 48, "io"), (46, 60, "io")]

    lshf_k = [(1, 36, "io"), (7, -22, "io"), (14, -26, "out"), (20, -32, "io"),
              (28, 22, "io"), (35, 42, "io"), (46, 36, "io")]
    lsho_k = [(1, 18, "io"), (14, 68, "out"), (20, 78, "io"), (32, 24, "io"), (46, 18, "io")]
    lel_k  = [(1, 60, "io"), (14, 24, "out"), (20, 22, "io"), (32, 56, "io"), (46, 60, "io")]

    for f in range(1, n_frames + 1):
        px = eval_keys(f, px_k)
        py = eval_keys(f, py_k)
        pz = eval_keys(f, pz_k)
        srl = eval_keys(f, srl_k)
        world_rots, pelv_pos, pelv_delta = set_pelvis_and_spine_aerial(
            arm_obj, spec, Vector((px, pz, py)),
            eval_keys(f, pp_k), eval_keys(f, prl_k), eval_keys(f, pyw_k),
            eval_keys(f, s1p_k), srl * 0.35, 0.0,
            eval_keys(f, s2p_k), srl * 0.35, 0.0,
            eval_keys(f, s3p_k), srl * 0.30, 0.0,
            eval_keys(f, nkp_k), -16.0 if 13 <= f <= 25 else 0.0, 0.0,
            f,
        )
        if f <= 8 or f >= 32:
            bx = 0.0 if f <= 7 else 2.10
            rig.apply_leg_pose_ik(arm_obj, world_rots, spec, "L", pelv_pos, pelv_delta,
                                  Vector((bx - 0.66, 0.08 + pz * 0.5, 0.16)), 0.0, 4.0, -12.0, -0.08, f)
            rig.apply_leg_pose_ik(arm_obj, world_rots, spec, "R", pelv_pos, pelv_delta,
                                  Vector((bx + 0.66, 0.08 + pz * 0.5, 0.16)), 0.0, 4.0, 12.0, 0.08, f)
        else:
            rig.apply_leg_pose_fk(arm_obj, world_rots, "L",
                                  eval_keys(f, lthx_k), eval_keys(f, lthy_k), 10.0, eval_keys(f, lk_k), -28.0, 6.0, f)
            rig.apply_leg_pose_fk(arm_obj, world_rots, "R",
                                  eval_keys(f, rthx_k), eval_keys(f, rthy_k), -10.0, eval_keys(f, rk_k), -30.0, 6.0, f)

        cu = 24.0 if 13 <= f <= 24 else 4.0
        rig.apply_arm_pose(arm_obj, world_rots, 1, "R", cu, 6.0,
                           eval_keys(f, rshf_k), eval_keys(f, rsho_k), eval_keys(f, rel_k), -28.0 if 14 <= f <= 23 else -8.0, 6.0, 6.0, f, sh_inward=8.0)
        rig.apply_arm_pose(arm_obj, world_rots, -1, "L", 8.0, -4.0,
                           eval_keys(f, lshf_k), eval_keys(f, lsho_k), eval_keys(f, lel_k), -8.0, -14.0, 10.0, f, sh_inward=-10.0)

    def ball_fn(fr: int) -> Tuple[Optional[Vector], Euler]:
        if fr <= 20:
            t = (fr - 1) / 19.0
            bx = -0.05 - 1.4 * (1.0 - t)
            by = 11.2 * (1.0 - t) + 0.35 * t
            bz = 5.75 + 0.9 * (1.0 - t)
            return Vector((bx, by, bz)), Euler((fr * 0.35, 0.0, 0.0), "XYZ")
        else:
            # Deflected violently UP-OUTWARD off Gagamaru's scorpion cleat!
            dt = (fr - 20) / 26.0
            return Vector((-0.05 - 5.5 * dt, 0.35 + 8.5 * dt, 5.75 + 4.8 * dt - 4.0 * dt * dt)), Euler((7.0 - dt * 18.0, dt * 10.0, 0.0), "XYZ")

    return act, n_frames, ball_fn


# =====================================================================
# 8. EMOTE_FLOWAWAKENING (64f = 2.13s) — Blue Lock Egoist Flow State Celebration
#    Phase 1 (f1-16): Intense coiled ego crouch, arms crossed in front of chest, head bowed
#    Phase 2 (f17-27): EXPLOSIVE FLOW BURST — power hop + wide stomp, chest rips +28° open,
#                      arms tear wide outward-back, head snaps skyward in primal roar!
#    Phase 3 (f28-46): EGOIST CLAIM — commanding wide stance, Right arm sweeps cleanly forward-up
#                      pointing straight at the target/crowd ("I am the striker!"), Left hand on hip!
#    Phase 4 (f47-64): Calm breathing Aura Hold & confident swagger settle!
# =====================================================================
def build_emote_flow_awakening(
    arm_obj: bpy.types.Object,
    spec: Dict[str, Tuple[Vector, Vector, Optional[str]]],
) -> Tuple[bpy.types.Action, int, BallTrajFn]:
    n_frames = 64
    act = rig.create_action(arm_obj, "Emote_FlowAwakening")

    py_k = [(1, -0.06, "io"), (10, -0.44, "io"), (16, -0.48, "io"), (18, 0.05, "out"),
            (20, 0.44, "out"), (22, 0.12, "in"), (24, -0.26, "in"), (29, -0.10, "out"),
            (38, -0.08, "io"), (50, -0.12, "io"), (58, -0.08, "io"), (64, -0.06, "io")]

    # Hunched coiled ego (-32°) -> Explosive sky-arch (+28°!) -> Proud Egoist poise (+10°)
    pp_k  = [(1, -4, "io"), (12, -16, "io"), (16, -18, "io"), (22, 10, "out"), (26, 12, "io"),
             (34, 4, "io"), (48, 5, "io"), (64, 3, "io")]
    s1p_k = [(1, -2, "io"), (12, -9, "io"), (16, -10, "io"), (22, 8, "out"), (26, 9, "io"),
             (34, 3, "io"), (48, 4, "io"), (64, 2, "io")]
    s2p_k = [(1, -1, "io"), (12, -8, "io"), (16, -9, "io"), (22, 8, "out"), (26, 9, "io"),
             (34, 4, "io"), (48, 4, "io"), (64, 2, "io")]
    s3p_k = [(1, 0, "io"), (12, -6, "io"), (16, -7, "io"), (22, 6, "out"), (26, 7, "io"),
             (34, 3, "io"), (48, 3, "io"), (64, 2, "io")]

    pyw_k = [(1, 0, "io"), (14, -8, "io"), (23, 0, "out"), (34, -22, "io"), (52, -20, "io"), (64, -14, "io")]
    syw_k = [(1, 0, "io"), (14, -6, "io"), (23, 0, "out"), (34, 14, "io"), (52, 12, "io"), (64, 8, "io")]
    prl_k = [(1, 0, "io"), (14, 0, "io"), (23, 0, "io"), (34, 6, "io"), (52, 5, "io"), (64, 3, "io")]
    nkp_k = [(1, 0, "io"), (12, -26, "io"), (16, -28, "io"), (22, 24, "out"), (26, 22, "io"),
             (35, -6, "io"), (50, -5, "io"), (64, -3, "io")]
    nky_k = [(1, 0, "io"), (14, 6, "io"), (23, 0, "io"), (35, 10, "io"), (52, 8, "io"), (64, 6, "io")]

    # Right Arm: crossed tight across chest (f12-16) -> RIP WIDE BACK (f22-26) -> HEROIC STRIKER POINT FORWARD-DIAGONAL (f34-56)!
    rshf_k = [(1, 10, "io"), (12, 52, "io"), (16, 56, "io"), (22, -28, "out"), (26, -32, "io"),
              (34, 96, "out"), (46, 100, "io"), (56, 94, "io"), (64, 18, "io")]
    rsho_k = [(1, 14, "io"), (12, 10, "io"), (16, 10, "io"), (22, 76, "out"), (26, 82, "io"),
              (34, 26, "out"), (46, 24, "io"), (56, 26, "io"), (64, 16, "io")]
    rel_k  = [(1, 24, "io"), (12, 114, "io"), (16, 118, "io"), (22, 42, "out"), (26, 38, "io"),
              (34, 12, "out"), (46, 10, "io"), (56, 16, "io"), (64, 24, "io")]
    rinw_k = [(1, 6, "io"), (12, 56, "io"), (16, 58, "io"), (22, -16, "out"), (26, -18, "io"),
              (34, 14, "out"), (52, 12, "io"), (64, 6, "io")]

    # Left Arm: crossed tight across chest (f12-16) -> RIP WIDE BACK (f22-26) -> EGOIST AKIMBO / CLENCHED SIDE (f34-64)!
    lshf_k = [(1, 10, "io"), (12, 46, "io"), (16, 50, "io"), (22, -28, "out"), (26, -32, "io"),
              (34, -8, "out"), (48, -10, "io"), (64, 6, "io")]
    lsho_k = [(1, 14, "io"), (12, 10, "io"), (16, 10, "io"), (22, 76, "out"), (26, 82, "io"),
              (34, 34, "out"), (48, 36, "io"), (64, 22, "io")]
    lel_k  = [(1, 24, "io"), (12, 112, "io"), (16, 116, "io"), (22, 42, "out"), (26, 38, "io"),
              (34, 88, "out"), (48, 90, "io"), (64, 40, "io")]
    linw_k = [(1, 6, "io"), (12, 54, "io"), (16, 56, "io"), (22, -16, "out"), (26, -18, "io"),
              (34, 52, "out"), (48, 54, "io"), (64, 18, "io")]

    # Wide foot stance transitions smoothly from narrow gather -> wide explosion stomp -> swagger egoist base!
    st_x_k = [(1, 0.56, "io"), (14, 0.62, "io"), (24, 0.86, "out"), (36, 0.78, "io"), (64, 0.64, "io")]

    for f in range(1, n_frames + 1):
        py = eval_keys(f, py_k)
        syw = eval_keys(f, syw_k)
        prl = eval_keys(f, prl_k)
        # Subtle high-frequency aura tremor during intense charge (f11-16)!
        tremor = math.sin(f * 2.8) * 1.4 if 11 <= f <= 16 else 0.0
        # Gentle chest breath during final Flow hold (f38-62)
        breath = math.sin((f - 38) * 0.25) * 1.8 if 38 <= f <= 62 else 0.0

        world_rots, pelv_pos, pelv_delta = set_pelvis_and_spine_aerial(
            arm_obj, spec, Vector((0.0, 0.0, py)),
            eval_keys(f, pp_k), prl, eval_keys(f, pyw_k),
            eval_keys(f, s1p_k) + breath * 0.3, -prl * 0.3, syw * 0.35 + tremor,
            eval_keys(f, s2p_k) + breath * 0.4, -prl * 0.3, syw * 0.35 - tremor,
            eval_keys(f, s3p_k) + breath * 0.5, -prl * 0.2, syw * 0.30 + tremor * 0.6,
            eval_keys(f, nkp_k) + breath * 0.3, 0.0, eval_keys(f, nky_k),
            f,
        )
        sx = eval_keys(f, st_x_k)
        if 19 <= f <= 21:
            # Brief explosive power hop before stomp!
            rig.apply_leg_pose_fk(arm_obj, world_rots, "L", 16.0, 10.0, 8.0, 34.0, -18.0, 4.0, f)
            rig.apply_leg_pose_fk(arm_obj, world_rots, "R", 16.0, -10.0, -8.0, 34.0, -18.0, 4.0, f)
        else:
            rig.apply_leg_pose_ik(arm_obj, world_rots, spec, "L", pelv_pos, pelv_delta,
                                  Vector((-sx, -0.06, 0.16)), 0.0, 4.0, -14.0, -0.10, f)
            rig.apply_leg_pose_ik(arm_obj, world_rots, spec, "R", pelv_pos, pelv_delta,
                                  Vector((sx, 0.16, 0.16)), 0.0, 4.0, 14.0, 0.10, f)

        cu_r = 16.0 if 31 <= f <= 58 else (10.0 if 20 <= f <= 27 else 2.0)
        cu_l = 10.0 if 20 <= f <= 27 else 2.0
        fg_r = 12.0 if 32 <= f <= 56 else 44.0
        rig.apply_arm_pose(arm_obj, world_rots, 1, "R", cu_r, 6.0,
                           eval_keys(f, rshf_k), eval_keys(f, rsho_k), eval_keys(f, rel_k),
                           -6.0, 10.0, fg_r, f, sh_inward=eval_keys(f, rinw_k))
        rig.apply_arm_pose(arm_obj, world_rots, -1, "L", cu_l, 4.0,
                           eval_keys(f, lshf_k), eval_keys(f, lsho_k), eval_keys(f, lel_k),
                           -8.0, 14.0, 42.0, f, sh_inward=eval_keys(f, linw_k))

    def ball_fn(fr: int) -> Tuple[Optional[Vector], Euler]:
        # Pure character Flow Awakening cutscene — no ball obstructing the dramatic silhouette!
        return None, Euler((0.0, 0.0, 0.0), "XYZ")

    return act, n_frames, ball_fn


# =====================================================================
# 9. QA CONTACT SHEET & SHOWCASE MP4 RENDERERS (Supports Lateral Camera Centering + Optional Ball)
# =====================================================================
def render_wave3_sheet(
    scene: bpy.types.Scene,
    cam_obj: bpy.types.Object,
    arm_obj: bpy.types.Object,
    ball_obj: bpy.types.Object,
    act: bpy.types.Action,
    ball_fn: BallTrajFn,
    frames: List[int],
    out_png: str,
    cam_dist: float = 11.8,
    cam_tgt_x: float = 0.0,
    cam_tgt_z: float = 2.85,
) -> None:
    tmp = os.path.join(OUT_DIR, "_tmp_w3")
    os.makedirs(tmp, exist_ok=True)
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_x = 360
    scene.render.resolution_y = 360

    arm_obj.animation_data.action = act
    arm_obj.hide_render = True
    d = cam_dist
    tx = cam_tgt_x
    angles = [
        ("side",    (tx + d,        0.4,       cam_tgt_z + 0.35), (tx, 0.35, cam_tgt_z)),
        ("front34", (tx + d * 0.72, d * 0.72,  cam_tgt_z + 0.75), (tx, 0.35, cam_tgt_z)),
        ("rear34",  (tx + d * 0.72, -d * 0.72, cam_tgt_z + 0.75), (tx, 0.35, cam_tgt_z)),
    ]
    paths: List[str] = []
    for aname, cloc, ctgt in angles:
        rig.aim_cam(cam_obj, cloc, ctgt)
        for fi, fr in enumerate(frames):
            scene.frame_set(fr)
            bpos, brot = ball_fn(fr)
            if bpos is None:
                ball_obj.hide_render = True
            else:
                ball_obj.hide_render = False
                ball_obj.location = bpos
                ball_obj.rotation_euler = brot
            p = os.path.join(tmp, f"{act.name}_{aname}_{fi}.png")
            scene.render.filepath = p
            bpy.ops.render.render(write_still=True)
            paths.append(p)

    rig.composite_grid(paths, cols=len(frames), rows=3, out_path=out_png)
    print(f"[QA SAVED] {out_png}")


def render_wave3_showcase_mp4(
    scene: bpy.types.Scene,
    cam_obj: bpy.types.Object,
    arm_obj: bpy.types.Object,
    ball_obj: bpy.types.Object,
    items: List[Tuple[str, bpy.types.Action, int, BallTrajFn, float, float, float, float, float]],
) -> None:
    """Render smooth 30-FPS 960x540 H.264 showcase MP4 featuring all 8 Wave 3 Blue Lock clips!"""
    mp4_out = os.path.join(OUT_DIR, "preview_smooth_blocky_wave3.mp4")
    tmp = os.path.join(OUT_DIR, "_tmp_w3_vid")
    os.makedirs(tmp, exist_ok=True)
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_x = 960
    scene.render.resolution_y = 540
    arm_obj.hide_render = True

    idx = 0
    for name, act, n_fr, bfn, dist, tx, tgt_z, a0, a1 in items:
        arm_obj.animation_data.action = act
        for fr in range(1, n_fr + 1):
            scene.frame_set(fr)
            bpos, brot = bfn(fr)
            if bpos is None:
                ball_obj.hide_render = True
            else:
                ball_obj.hide_render = False
                ball_obj.location = bpos
                ball_obj.rotation_euler = brot
            t = (fr - 1) / max(1, n_fr - 1)
            ang = rig.lerp(a0, a1, t)
            rig.aim_cam(
                cam_obj,
                (tx + math.sin(ang) * dist, math.cos(ang) * dist, tgt_z + 1.05),
                (tx, 0.35, tgt_z),
            )
            scene.render.filepath = os.path.join(tmp, f"f_{idx:04d}.png")
            bpy.ops.render.render(write_still=True)
            idx += 1

    # Encode via Blender VSE -> H.264 MP4 (Blender 5.2 uses media_type = "VIDEO"!)
    vscene = bpy.data.scenes.new("Wave3VidEncode")
    vscene.render.resolution_x = 960
    vscene.render.resolution_y = 540
    vscene.render.fps = 30
    vscene.frame_start = 1
    vscene.frame_end = idx
    if hasattr(vscene.render.image_settings, "media_type"):
        vscene.render.image_settings.media_type = "VIDEO"
    else:
        vscene.render.image_settings.file_format = "FFMPEG"
    vscene.render.ffmpeg.format = "MPEG4"
    vscene.render.ffmpeg.codec = "H264"
    vscene.render.ffmpeg.constant_rate_factor = "MEDIUM"
    vscene.render.filepath = mp4_out
    vscene.sequence_editor_create()
    seq_list = vscene.sequence_editor.strips if hasattr(vscene.sequence_editor, "strips") else vscene.sequence_editor.sequences
    strip = seq_list.new_image("W3Seq", os.path.join(tmp, "f_0000.png"), 1, 1)
    for j in range(1, idx):
        strip.elements.append(f"f_{j:04d}.png")
    bpy.context.window.scene = vscene
    bpy.ops.render.render(animation=True)
    bpy.context.window.scene = scene
    bpy.data.scenes.remove(vscene)
    print(f"[MP4 SAVED] {mp4_out} ({idx} frames @ 30fps)")


# =====================================================================
# 10. MAIN — Build 38-Bone Rig + ALL 21 Clips (6 Loco + 7 W2 + 8 W3), Export & QA!
# =====================================================================
def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # 1. Build EXACT 38-Bone Smooth-Blocky Rig from Single Source of Truth!
    spec = rig.build_bone_spec()
    mesh_obj = rig.build_smooth_blocky_mesh(spec)
    arm_obj = rig.build_armature(spec)
    rig_audit = rig.assign_smooth_weights(mesh_obj, arm_obj, spec)

    # 2. Bundle ALL 6 Locomotion + ALL 7 Wave 2 Actions so `smooth_blocky_complete.glb` has ALL 21 CLIPS!
    base_acts = [
        rig.build_idle_action(arm_obj, spec),
        rig.build_idle_egoist_action(arm_obj, spec),
        rig.build_walk_action(arm_obj, spec),
        rig.build_run_action(arm_obj, spec),
        rig.build_run_flowdash_action(arm_obj, spec),
        rig.build_run_dribble_action(arm_obj, spec),
        act_mod.build_shot_power_kick(arm_obj, spec)[0],
        act_mod.build_shot_low_drive(arm_obj, spec)[0],
        act_mod.build_shot_mid_volley(arm_obj, spec)[0],
        act_mod.build_shot_high_bicycle_360(arm_obj, spec)[0],
        act_mod.build_shot_curve_shot(arm_obj, spec)[0],
        act_mod.build_skill_dribble_cut(arm_obj, spec)[0],
        act_mod.build_skill_slide_tackle(arm_obj, spec)[0],
    ]
    for a in base_acts:
        a.use_fake_user = True
        enforce_quaternion_continuity(a)

    # 3. Build ALL 8 Wave 3 Blue Lock Clips!
    act_chest, n_chest, bf_chest = build_trap_nagi_chest(arm_obj, spec)
    act_foot,  n_foot,  bf_foot  = build_trap_nagi_air_foot(arm_obj, spec)
    act_head,  n_head,  bf_head  = build_shot_jumping_header(arm_obj, spec)
    act_heel,  n_heel,  bf_heel  = build_skill_heel_flick(arm_obj, spec)
    act_dive,  n_dive,  bf_dive  = build_gk_dive_save(arm_obj, spec)
    act_catch, n_catch, bf_catch = build_gk_high_catch(arm_obj, spec)
    act_acro,  n_acro,  bf_acro  = build_gk_acrobatic_save(arm_obj, spec)
    act_flow,  n_flow,  bf_flow  = build_emote_flow_awakening(arm_obj, spec)

    # (name, act, n_frames, ball_fn, qa_frames, png_name, cam_dist, cam_tgt_x, cam_tgt_z, a0, a1)
    w3_specs = [
        ("Trap_NagiChest",      act_chest, n_chest, bf_chest, [6, 12, 16, 20, 27, 34], "qa_w3_nagi_chest.png",      12.4, 0.0,  3.30, 1.35, 2.35),
        ("Trap_NagiAirFoot",    act_foot,  n_foot,  bf_foot,  [7, 14, 18, 23, 30, 38], "qa_w3_nagi_airfoot.png",    12.4, 0.0,  3.35, 0.65, 2.15),
        ("Shot_JumpingHeader",  act_head,  n_head,  bf_head,  [7, 15, 18, 19, 24, 32], "qa_w3_jumping_header.png",  13.2, 0.0,  3.75, 1.25, 2.45),
        ("Skill_HeelFlick",     act_heel,  n_heel,  bf_heel,  [6, 11, 15, 19, 25, 31], "qa_w3_heel_flick.png",      11.8, 0.0,  2.95, 1.15, 2.55),
        ("GK_DiveSave",         act_dive,  n_dive,  bf_dive,  [6, 13, 18, 24, 30, 41], "qa_w3_gk_dive_save.png",    14.0, 2.1,  2.40, 0.25, 1.25),
        ("GK_HighCatch",        act_catch, n_catch, bf_catch, [7, 14, 18, 22, 27, 34], "qa_w3_gk_high_catch.png",   13.6, 0.0,  4.00, 0.45, 1.65),
        ("GK_AcrobaticSave",    act_acro,  n_acro,  bf_acro,  [7, 14, 20, 26, 33, 41], "qa_w3_gk_acrobatic.png",    13.8, 1.0,  2.90, 0.35, 1.55),
        ("Emote_FlowAwakening", act_flow,  n_flow,  bf_flow,  [1, 14, 22, 27, 38, 54], "qa_w3_flow_awakening.png",  11.4, 0.0,  2.85, 0.45, 2.15),
    ]

    audit: Dict[str, object] = {"rig": rig_audit, "total_clips": len(base_acts) + len(w3_specs), "wave3": {}}
    scene, cam_obj = rig.setup_studio_scene()
    for name, act, n_fr, *_ in w3_specs:
        act.use_fake_user = True
        flips = enforce_quaternion_continuity(act)
        clr = act_mod.audit_action_clearance(scene, arm_obj, mesh_obj, act, n_fr)
        clr["quat_flips_smoothed"] = flips
        audit["wave3"][name] = clr  # type: ignore[index]

    with open(WAVE3_AUDIT_OUT, "w", encoding="utf-8") as fp:
        json.dump(audit, fp, indent=2)
    print("[WAVE3 AUDIT]", json.dumps(audit))

    # 4. Export Clean COMPLETE GLB (38-bone rig + ALL 21 CLIPS, NO preview football!)
    arm_obj.animation_data.action = base_acts[0]
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.export_scene.gltf(
        filepath=COMPLETE_GLB_OUT,
        export_format="GLB",
        use_selection=True,
        export_animations=True,
        export_skins=True,
        export_yup=True,
    )
    print(f"[GLB SAVED] {COMPLETE_GLB_OUT}")

    # 5. Add Preview Football & Render ALL 8 Multi-Angle QA Contact Sheets + Showcase MP4!
    ball_obj = act_mod.create_preview_football()
    mp4_items = []
    for name, act, n_fr, bfn, qframes, png_name, cdist, ctx, ctz, a0, a1 in w3_specs:
        out_png = os.path.join(OUT_DIR, png_name)
        render_wave3_sheet(scene, cam_obj, arm_obj, ball_obj, act, bfn, qframes, out_png,
                           cam_dist=cdist, cam_tgt_x=ctx, cam_tgt_z=ctz)
        mp4_items.append((name, act, n_fr, bfn, cdist - 1.0, ctx, ctz, a0, a1))

    render_wave3_showcase_mp4(scene, cam_obj, arm_obj, ball_obj, mp4_items)

    # Clean up temp PNG folders
    for td in ("_tmp_w3", "_tmp_w3_vid"):
        tmp = os.path.join(OUT_DIR, td)
        if os.path.isdir(tmp):
            for fn in os.listdir(tmp):
                try:
                    os.remove(os.path.join(tmp, fn))
                except OSError:
                    pass
            try:
                os.rmdir(tmp)
            except OSError:
                pass

    bpy.ops.wm.save_as_mainfile(filepath=WAVE3_BLEND_OUT)
    print(f"[BLEND SAVED] {WAVE3_BLEND_OUT}")


if __name__ == "__main__":
    main()
