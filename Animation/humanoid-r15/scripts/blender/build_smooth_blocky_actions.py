"""
GOALBREAK — Smooth-Skinned Blocky 38-Bone Blue Lock Action Suite (7 Core Actions @ 30 FPS)
==========================================================================================
Modular companion to `scripts/blender/build_smooth_blocky_rig.py` (Single Source of Truth for the
38-bone seamless Smooth-Blocky rig — zero mesh/skeleton duplication!).

Authors 7 Blue Lock Anime / Manga / Blue Lock: Rivals Football Action Clips directly on the
exact 38-bone Smooth-Blocky rig (with quaternion hemisphere continuity for true 360-deg flips!):
  1. Shot_PowerKick       (42f = 1.40s) — Standing Power Shot (Blue Lock 01-03 Barou/Isagi)
  2. Shot_LowDrive        (36f = 1.20s) — Tier 1 Low-Ball Sub-Waist Driven Laser (04-05 + ms10)
  3. Shot_MidVolley       (36f = 1.20s) — Tier 2 Waist-Height Direct Shot Volley (07-09 Isagi)
  4. Shot_HighBicycle360  (48f = 1.60s) — Tier 3 High-Ball TRUE 360-deg Backflip Bicycle Kick (ms05-06, ms26-28 Shidou)
  5. Shot_CurveShot       (40f = 1.33s) — Inside-Curl Finesse Shot (10-11 Rin/Reo)
  6. Skill_DribbleCut     (28f = 0.93s) — Explosive Shoulder-Drop Feint & Lateral Cut (18-19 Bachira/Sae)
  7. Skill_SlideTackle    (42f = 1.40s) — Turf-Level Slide Tackle + Athletic Kip-Up (22-23 Rin/Hiori)

Exports:
  - assets/characters/smooth_blocky/smooth_blocky_full.glb         (38-bone rig + ALL 13 clips: 6 Loco + 7 Actions!)
  - assets/characters/smooth_blocky/smooth_blocky_actions.blend    (Full editable Blender scene)
  - assets/characters/smooth_blocky/actions_audit.json             (Turf clearance, flip continuity & frame audit)
  - assets/characters/smooth_blocky/qa_act_*.png                   (7 multi-angle 3x6 QA contact sheets with live ball!)
  - assets/characters/smooth_blocky/preview_smooth_blocky_actions.mp4 (30-FPS H.264 7-action showcase!)

Run headless via Blender 5.2 LTS:
  D:\\Blender\\blender.exe -b --factory-startup --python d:\\GoalBreak\\scripts\\blender\\build_smooth_blocky_actions.py
"""
from __future__ import annotations

import json
import math
import os
import sys
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import bmesh
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import build_smooth_blocky_rig as rig  # noqa: E402

OUT_DIR = rig.OUT_DIR
FULL_GLB_OUT = os.path.join(OUT_DIR, "smooth_blocky_full.glb")
ACTIONS_BLEND_OUT = os.path.join(OUT_DIR, "smooth_blocky_actions.blend")
ACTIONS_AUDIT_OUT = os.path.join(OUT_DIR, "actions_audit.json")


# =====================================================================
# 1. Piecewise Easing Engine & Quaternion Continuity Guards
# =====================================================================
def ease_curve(t: float, mode: str) -> float:
    t = rig.clamp(t, 0.0, 1.0)
    if mode == "linear":
        return t
    if mode == "in_quad":
        return t * t
    if mode == "out_quad":
        return 1.0 - (1.0 - t) * (1.0 - t)
    if mode == "in_cubic":
        return t * t * t
    if mode == "out_cubic":
        u = 1.0 - t
        return 1.0 - u * u * u
    if mode == "in_out_cubic":
        return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) * 0.5
    if mode == "smooth":
        return rig.smootherstep(t)
    return rig.smoothstep(t)


def eval_keys(frame_f: float, keys: Sequence[Tuple[float, float, str]]) -> float:
    """Evaluate piecewise eased scalar keyframe track [(frame, value, ease_into_this_key), ...]."""
    if frame_f <= keys[0][0]:
        return keys[0][1]
    if frame_f >= keys[-1][0]:
        return keys[-1][1]
    for i in range(len(keys) - 1):
        f0, v0, _ = keys[i]
        f1, v1, mode = keys[i + 1]
        if f0 <= frame_f <= f1:
            span = max(f1 - f0, 1e-6)
            return rig.lerp(v0, v1, ease_curve((frame_f - f0) / span, mode))
    return keys[-1][1]


def enforce_quaternion_continuity(act: bpy.types.Action) -> int:
    """Eliminate 180-deg quaternion double-cover sign pops across ALL bone curves (critical for 360-deg flips!)."""
    flips_fixed = 0
    # Blender 5.x Action API: collect FCurves from legacy action.fcurves OR layered channelbags!
    fcurves: List[bpy.types.FCurve] = []
    if hasattr(act, "fcurves") and len(act.fcurves) > 0:
        fcurves = list(act.fcurves)
    elif hasattr(act, "layers"):
        for layer in act.layers:
            for strip in layer.strips:
                for bag in getattr(strip, "channelbags", []):
                    fcurves.extend(bag.fcurves)

    by_path: Dict[str, Dict[int, bpy.types.FCurve]] = {}
    for fc in fcurves:
        if fc.data_path.endswith("rotation_quaternion"):
            by_path.setdefault(fc.data_path, {})[fc.array_index] = fc

    for _, comps in by_path.items():
        if len(comps) < 4:
            continue
        n_pts = min(len(comps[i].keyframe_points) for i in range(4))
        prev_q: Optional[Quaternion] = None
        for idx in range(n_pts):
            q = Quaternion((
                comps[0].keyframe_points[idx].co[1],
                comps[1].keyframe_points[idx].co[1],
                comps[2].keyframe_points[idx].co[1],
                comps[3].keyframe_points[idx].co[1],
            ))
            if prev_q is not None and q.dot(prev_q) < 0.0:
                q = -q
                for ci in range(4):
                    comps[ci].keyframe_points[idx].co[1] = q[ci]
                    comps[ci].keyframe_points[idx].handle_left[1] = q[ci]
                    comps[ci].keyframe_points[idx].handle_right[1] = q[ci]
                flips_fixed += 1
            prev_q = q
        for ci in range(4):
            comps[ci].update()
    return flips_fixed


def set_pelvis_and_spine_aerial(
    arm_obj: bpy.types.Object,
    spec: Dict[str, Tuple[Vector, Vector, Optional[str]]],
    pos_delta: Vector,
    p_pitch: float, p_roll: float, p_yaw: float,
    s1_pitch: float, s1_roll: float, s1_yaw: float,
    s2_pitch: float, s2_roll: float, s2_yaw: float,
    s3_pitch: float, s3_roll: float, s3_yaw: float,
    neck_pitch: float, neck_roll: float, neck_yaw: float,
    frame: int,
) -> Tuple[Dict[str, Matrix], Vector, Matrix]:
    """Full-360 Aerial / Inverted Spine Helper!
    Unlike world-stabilized gaze (which would snap neck at 180 deg inverted!), Neck_01/02 + Head
    rotate anatomically in Spine_03 local space — 100% safe through full 360-deg backflips & slides!
    """
    world_rots: Dict[str, Matrix] = {}
    root_pb = arm_obj.pose.bones["Root"]
    root_pb.rotation_mode = "QUATERNION"
    root_pb.location = Vector((0.0, 0.0, 0.0))
    root_pb.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
    root_pb.keyframe_insert(data_path="location", frame=frame)
    root_pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)
    world_rots["Root"] = root_pb.bone.matrix_local.to_3x3()

    pelv_pb = arm_obj.pose.bones["Pelvis"]
    pelv_pb.rotation_mode = "QUATERNION"
    rest_p = pelv_pb.bone.matrix_local.to_3x3()
    pelv_pb.location = rest_p.inverted() @ pos_delta
    pelv_pb.keyframe_insert(data_path="location", frame=frame)

    pelv_delta_m3 = Euler((math.radians(p_pitch), math.radians(p_roll), math.radians(p_yaw)), "ZXY").to_matrix()
    rig.set_world_rot_chain(arm_obj, world_rots, "Pelvis", pelv_delta_m3 @ rest_p, frame)

    rig.set_local_euler_deg(arm_obj, world_rots, "Spine_01", s1_pitch, s1_roll, s1_yaw, frame)
    rig.set_local_euler_deg(arm_obj, world_rots, "Spine_02", s2_pitch, s2_roll, s2_yaw, frame)
    rig.set_local_euler_deg(arm_obj, world_rots, "Spine_03", s3_pitch, s3_roll, s3_yaw, frame)

    # Smooth 3-segment anatomical neck + head pitch/roll/yaw relative to Spine_03!
    rig.set_local_euler_deg(arm_obj, world_rots, "Neck_01", neck_pitch * 0.30, neck_roll * 0.30, neck_yaw * 0.30, frame)
    rig.set_local_euler_deg(arm_obj, world_rots, "Neck_02", neck_pitch * 0.35, neck_roll * 0.35, neck_yaw * 0.35, frame)
    rig.set_local_euler_deg(arm_obj, world_rots, "Head",    neck_pitch * 0.35, neck_roll * 0.35, neck_yaw * 0.35, frame)

    return world_rots, spec["Pelvis"][0] + pos_delta, pelv_delta_m3


# =====================================================================
# 2. Preview Soccer Ball Prop (Hidden Before GLB Export!)
# =====================================================================
def create_preview_football() -> bpy.types.Object:
    """Crisp Blue Lock stylized preview soccer ball (R = 0.56 studs) for visual impact verification."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.56)
    mesh = bpy.data.meshes.new("PreviewFootballMesh")
    obj = bpy.data.objects.new("PreviewFootball", mesh)
    bpy.context.collection.objects.link(obj)

    m_white = rig.make_material("Ball_White", "#F0F5FF", roughness=0.25, metallic=0.08, coat=0.35)
    m_black = rig.make_material("Ball_Black", "#0B0E18", roughness=0.32, metallic=0.14, coat=0.25)
    m_volt = rig.make_material("Ball_Volt", "#0AD9FF", roughness=0.15, emission_hex="#0ADFFF", emission_strength=2.4)
    for m in (m_white, m_black, m_volt):
        obj.data.materials.append(m)

    # Pentagon-like stylized Blue Lock geometric panel coloring using icosahedron directions
    phi = (1.0 + math.sqrt(5.0)) * 0.5
    dirs = [
        Vector((0, 1, phi)).normalized(), Vector((0, -1, phi)).normalized(),
        Vector((0, 1, -phi)).normalized(), Vector((0, -1, -phi)).normalized(),
        Vector((1, phi, 0)).normalized(), Vector((-1, phi, 0)).normalized(),
        Vector((1, -phi, 0)).normalized(), Vector((-1, -phi, 0)).normalized(),
        Vector((phi, 0, 1)).normalized(), Vector((-phi, 0, 1)).normalized(),
        Vector((phi, 0, -1)).normalized(), Vector((-phi, 0, -1)).normalized(),
    ]
    for face in bm.faces:
        c = face.calc_center_median().normalized()
        best = max(c.dot(d) for d in dirs)
        if best > 0.905:
            face.material_index = 1
        elif best > 0.870:
            face.material_index = 2
        else:
            face.material_index = 0
        face.smooth = True

    bm.to_mesh(mesh)
    bm.free()
    obj.location = Vector((0.0, 2.0, 0.56))
    return obj


BallTrajFn = Callable[[int], Tuple[Vector, Euler]]


# =====================================================================
# 3. Seven Blue Lock Core Action Animations (30 FPS, 38-Bone Rig)
# =====================================================================
def build_shot_power_kick(arm_obj: bpy.types.Object, spec: Dict[str, Tuple[Vector, Vector, Optional[str]]]) -> Tuple[bpy.types.Action, int, BallTrajFn]:
    """1. Shot_PowerKick (42f = 1.40s) — Blue Lock 01-03 Barou/Isagi Standing Power Shot!
    Archer's-bow windup (-36 deg fwd, L-arm straight horizontal, R-knee folded 112 deg) ->
    4-frame explosive whip impact @ f16 -> Barou +55 deg corkscrew follow-through with high leg (+112 deg)!
    """
    act = rig.create_action(arm_obj, "Shot_PowerKick")
    n = 42

    py_k  = [(1, -0.26, "smooth"), (11, -0.38, "in_out_cubic"), (16, -0.24, "out_cubic"), (22, -0.14, "out_quad"), (30, -0.28, "smooth"), (42, -0.26, "smooth")]
    px_k  = [(1, -0.08, "smooth"), (11, -0.24, "in_out_cubic"), (16, -0.18, "out_cubic"), (22, -0.10, "out_quad"), (42, -0.08, "smooth")]
    pyw_k = [(1,  14.0, "smooth"), (11, -34.0, "in_out_cubic"), (16,  24.0, "in_cubic"),  (23,  38.0, "out_cubic"), (33, 20.0, "smooth"), (42, 14.0, "smooth")]
    pp_k  = [(1,  -9.0, "smooth"), (11, -22.0, "in_out_cubic"), (16,   8.0, "in_cubic"),  (23,  16.0, "out_cubic"), (33, -4.0, "smooth"), (42, -9.0, "smooth")]
    pr_k  = [(1,  -4.0, "smooth"), (11, -10.0, "in_out_cubic"), (16, -16.0, "out_cubic"), (23, -14.0, "out_quad"),  (42, -4.0, "smooth")]

    sp_k  = [(1,  -8.0, "smooth"), (11, -16.0, "in_out_cubic"), (16,  10.0, "in_cubic"),  (23,  14.0, "out_cubic"), (42, -8.0, "smooth")]
    syw_k = [(1, -12.0, "smooth"), (11, -18.0, "in_out_cubic"), (16,  16.0, "in_cubic"),  (23,  34.0, "out_cubic"), (34, 6.0, "smooth"), (42, -12.0, "smooth")]

    # Kicking Right Leg (FK for crisp whip speed!): deep cock back (-44, knee 112) -> SNAP straight (+56) -> HIGH across (+112)!
    rthx_k = [(1, -10.0, "smooth"), (11, -46.0, "in_out_cubic"), (14,  8.0, "in_cubic"), (16,  56.0, "out_quad"), (22, 112.0, "out_cubic"), (28, 72.0, "in_out_cubic"), (36, 12.0, "smooth"), (42, -10.0, "smooth")]
    rthy_k = [(1,  -4.0, "smooth"), (11, -14.0, "in_out_cubic"), (16, 14.0, "in_cubic"), (22,  26.0, "out_cubic"), (34, 4.0, "smooth"), (42, -4.0, "smooth")]
    rkn_k  = [(1,  34.0, "smooth"), (11, 114.0, "in_out_cubic"), (14, 72.0, "in_cubic"), (16,   5.0, "out_quad"), (22,   8.0, "smooth"), (30, 56.0, "smooth"), (42, 34.0, "smooth")]
    rft_k  = [(1,  -6.0, "smooth"), (11, -24.0, "smooth"),       (16, -48.0, "in_cubic"), (24, -40.0, "smooth"), (42, -6.0, "smooth")]

    # Arms: L archer's-bow straight horizontal forward (+88, el 12) -> Barou corkscrew whip behind back (-44, el 88)!
    lshf_k = [(1,  28.0, "smooth"), (11,  92.0, "in_out_cubic"), (16, -34.0, "in_cubic"), (22, -48.0, "out_cubic"), (34, 16.0, "smooth"), (42, 28.0, "smooth")]
    lsho_k = [(1,  14.0, "smooth"), (11,  26.0, "in_out_cubic"), (16,  28.0, "out_cubic"), (22,  22.0, "smooth"), (42, 14.0, "smooth")]
    lel_k  = [(1,  60.0, "smooth"), (11,  12.0, "in_out_cubic"), (16,  72.0, "in_cubic"), (22,  88.0, "out_cubic"), (42, 60.0, "smooth")]

    rshf_k = [(1, -14.0, "smooth"), (11, -40.0, "in_out_cubic"), (16,  42.0, "in_cubic"), (22,  68.0, "out_cubic"), (34,  4.0, "smooth"), (42, -14.0, "smooth")]
    rsho_k = [(1,  14.0, "smooth"), (11,  32.0, "in_out_cubic"), (16,  20.0, "out_cubic"), (22,  16.0, "smooth"), (42, 14.0, "smooth")]
    rel_k  = [(1,  56.0, "smooth"), (11,  72.0, "in_out_cubic"), (16,  86.0, "out_cubic"), (22,  94.0, "smooth"), (42, 56.0, "smooth")]

    for f in range(1, n + 1):
        sp = eval_keys(f, sp_k)
        syw = eval_keys(f, syw_k)
        pr = eval_keys(f, pr_k)
        wr, pp, pm = rig.set_pelvis_and_spine(
            arm_obj, spec, Vector((eval_keys(f, px_k), 0.12 * ease_curve((f - 1) / 15.0, "smooth") if f <= 16 else 0.12 * (1.0 - ease_curve((f - 16) / 26.0, "smooth")), eval_keys(f, py_k))),
            p_pitch=eval_keys(f, pp_k), p_roll=pr, p_yaw=eval_keys(f, pyw_k),
            s1_pitch=sp * 0.38, s1_roll=-pr * 0.25, s1_yaw=syw * 0.30,
            s2_pitch=sp * 0.34, s2_roll=-pr * 0.20, s2_yaw=syw * 0.36,
            s3_pitch=sp * 0.28, s3_roll=-pr * 0.15, s3_yaw=syw * 0.34,
            head_pitch=-4.0 if f < 16 else 4.0, head_yaw=-6.0, frame=f,
        )
        # Plant Left foot solidly beside ball!
        rig.apply_leg_pose_ik(arm_obj, wr, spec, "L", pp, pm, Vector((-0.60, 0.24, 0.262)), 0.0, 0.0, -14.0, -0.22, f)
        if f >= 30:
            # Smoothly land Right foot back onto turf (zero underground dip!)
            k = ease_curve((f - 30) / 10.0, "smooth")
            rig.apply_leg_pose_ik(arm_obj, wr, spec, "R", pp, pm, Vector((0.62, rig.lerp(0.55, -0.34, k), rig.lerp(0.86, 0.262, k))), rig.lerp(-16.0, 0.0, k), 0.0, 18.0, 0.24, f)
        else:
            rig.apply_leg_pose_fk(arm_obj, wr, "R", eval_keys(f, rthx_k), eval_keys(f, rthy_k), -10.0, eval_keys(f, rkn_k), eval_keys(f, rft_k), 0.0, f)

        rig.apply_arm_pose(arm_obj, wr, -1, "L", 2.0, 8.0 if f <= 12 else -10.0, eval_keys(f, lshf_k), eval_keys(f, lsho_k), eval_keys(f, lel_k), -4.0, 14.0, 26.0, f, sh_inward=8.0 if f < 14 else -6.0)
        rig.apply_arm_pose(arm_obj, wr,  1, "R", 0.0, -6.0 if f <= 12 else 10.0, eval_keys(f, rshf_k), eval_keys(f, rsho_k), eval_keys(f, rel_k), -4.0, 18.0, 28.0, f, sh_inward=24.0 if f >= 16 else -6.0)

    def ball_fn(fr: int) -> Tuple[Vector, Euler]:
        if fr < 16:
            return Vector((0.36, 1.38, 0.56)), Euler((0.0, 0.0, 0.0))
        dt = (fr - 16) / 30.0
        pos = Vector((0.36 - 0.8 * dt, 1.38 + 26.0 * dt, 0.56 + 6.2 * dt - 4.9 * dt * dt))
        return pos, Euler((-18.0 * dt, 6.0 * dt, 0.0))

    return act, n, ball_fn


def build_shot_low_drive(arm_obj: bpy.types.Object, spec: Dict[str, Tuple[Vector, Vector, Optional[str]]]) -> Tuple[bpy.types.Action, int, BallTrajFn]:
    """2. Shot_LowDrive (36f = 1.20s) — Tier 1 Low-Ball Sub-Waist Driven Railgun (Blue Lock 04-05 + ms10)!
    Low sprint dive (-40 deg fwd) with BOTH arms spread wide like wings (04 Isagi) -> razor-low sweeping
    half-volley smash skimming grass @ f14 -> lead arm whips high overhead-back (05) into burst recovery!
    """
    act = rig.create_action(arm_obj, "Shot_LowDrive")
    n = 36

    py_k  = [(1, -0.22, "smooth"), (9, -0.24, "in_out_cubic"), (14, -0.20, "out_quad"), (22, -0.14, "out_cubic"), (36, -0.22, "smooth")]
    pp_k  = [(1, -14.0, "smooth"), (9, -22.0, "in_out_cubic"), (14, -18.0, "smooth"),   (22, -10.0, "out_cubic"), (36, -12.0, "smooth")]
    pr_k  = [(1,  -4.0, "smooth"), (9, -16.0, "in_out_cubic"), (14, -22.0, "in_cubic"), (22, -12.0, "out_cubic"), (36,  -4.0, "smooth")]
    pyw_k = [(1,  10.0, "smooth"), (9, -30.0, "in_out_cubic"), (14,  22.0, "in_cubic"), (22,  34.0, "out_cubic"), (36,  14.0, "smooth")]
    sp_k  = [(1, -12.0, "smooth"), (9, -18.0, "in_out_cubic"), (14, -14.0, "smooth"),   (22,  -6.0, "out_cubic"), (36, -10.0, "smooth")]
    syw_k = [(1,  -8.0, "smooth"), (9, -14.0, "in_out_cubic"), (14,  18.0, "in_cubic"), (22,  28.0, "out_cubic"), (36, -10.0, "smooth")]

    # Running long-open rear trail leg (04: knee 56 deg!) -> violent low grass-skimming sweep across!
    rthx_k = [(1, -14.0, "smooth"), (9, -42.0, "in_out_cubic"), (12, 12.0, "in_cubic"), (14, 54.0, "out_quad"), (20, 82.0, "out_cubic"), (26, 48.0, "smooth"), (36, -10.0, "smooth")]
    rthy_k = [(1,  -6.0, "smooth"), (9, -18.0, "in_out_cubic"), (14, 22.0, "in_cubic"), (20, 32.0, "out_cubic"), (36, -4.0, "smooth")]
    rkn_k  = [(1,  36.0, "smooth"), (9,  66.0, "in_out_cubic"), (12, 50.0, "in_cubic"), (14, 24.0, "out_quad"), (20, 16.0, "smooth"), (26, 48.0, "smooth"), (36, 34.0, "smooth")]

    # Arms: BOTH spread wide like wings @ f9 (04 Isagi!) -> L-arm whips HIGH overhead-back (+130 @ f20, 05)!
    lshf_k = [(1,  20.0, "smooth"), (9,  34.0, "in_out_cubic"), (14,  88.0, "in_cubic"), (20, 134.0, "out_cubic"), (36, 28.0, "smooth")]
    lsho_k = [(1,  16.0, "smooth"), (9,  62.0, "in_out_cubic"), (14,  48.0, "out_cubic"), (20, 36.0, "smooth"),    (36, 14.0, "smooth")]
    lel_k  = [(1,  54.0, "smooth"), (9,  24.0, "in_out_cubic"), (14,  28.0, "smooth"),    (20, 22.0, "smooth"),    (36, 60.0, "smooth")]

    rshf_k = [(1, -16.0, "smooth"), (9, -28.0, "in_out_cubic"), (14,  38.0, "in_cubic"),  (20,  62.0, "out_cubic"), (36, -14.0, "smooth")]
    rsho_k = [(1,  16.0, "smooth"), (9,  60.0, "in_out_cubic"), (14,  26.0, "out_cubic"), (20,  18.0, "smooth"),    (36, 14.0, "smooth")]
    rel_k  = [(1,  52.0, "smooth"), (9,  26.0, "in_out_cubic"), (14,  76.0, "in_cubic"),  (20,  86.0, "out_cubic"), (36, 56.0, "smooth")]

    for f in range(1, n + 1):
        sp = eval_keys(f, sp_k)
        syw = eval_keys(f, syw_k)
        pr = eval_keys(f, pr_k)
        wr, pp, pm = rig.set_pelvis_and_spine(
            arm_obj, spec, Vector((-0.18 if f <= 16 else -0.10, 0.22 * math.sin(math.pi * (f - 1) / n), eval_keys(f, py_k))),
            p_pitch=eval_keys(f, pp_k), p_roll=pr, p_yaw=eval_keys(f, pyw_k),
            s1_pitch=sp * 0.40, s1_roll=-pr * 0.20, s1_yaw=syw * 0.30,
            s2_pitch=sp * 0.34, s2_roll=-pr * 0.16, s2_yaw=syw * 0.36,
            s3_pitch=sp * 0.26, s3_roll=-pr * 0.12, s3_yaw=syw * 0.34,
            head_pitch=-12.0 if f <= 14 else 2.0, head_yaw=-4.0, frame=f,
        )
        rig.apply_leg_pose_ik(arm_obj, wr, spec, "L", pp, pm, Vector((-0.66, 0.28, 0.262)), 0.0, 0.0, -16.0, -0.26, f)
        if f >= 26:
            k = ease_curve((f - 26) / 9.0, "smooth")
            rig.apply_leg_pose_ik(arm_obj, wr, spec, "R", pp, pm, Vector((0.60, rig.lerp(0.55, -0.34, k), rig.lerp(0.72, 0.262, k))), rig.lerp(-14.0, 0.0, k), 0.0, 18.0, 0.24, f)
        else:
            rig.apply_leg_pose_fk(arm_obj, wr, "R", eval_keys(f, rthx_k), eval_keys(f, rthy_k), -18.0, eval_keys(f, rkn_k), -30.0 if 12 <= f <= 20 else -14.0, 0.0, f)

        rig.apply_arm_pose(arm_obj, wr, -1, "L", 3.0 if f > 14 else -1.0, 6.0, eval_keys(f, lshf_k), eval_keys(f, lsho_k), eval_keys(f, lel_k), -6.0, 12.0, 20.0, f, sh_inward=6.0)
        rig.apply_arm_pose(arm_obj, wr,  1, "R", 0.0, 6.0 if f > 12 else -6.0, eval_keys(f, rshf_k), eval_keys(f, rsho_k), eval_keys(f, rel_k), -6.0, 16.0, 24.0, f, sh_inward=18.0 if f >= 14 else -10.0)

    def ball_fn(fr: int) -> Tuple[Vector, Euler]:
        if fr < 14:
            # Low bouncing half-volley ball dropping to shin/knee height (Z=0.82)!
            t = (fr - 1) / 13.0
            return Vector((0.40, rig.lerp(2.20, 1.32, t), rig.lerp(1.45, 0.78, t * t))), Euler((4.0 * t, 0.0, 0.0))
        dt = (fr - 14) / 30.0
        # Screaming low driven laser shot hugging the grass!
        return Vector((0.40 - 0.5 * dt, 1.32 + 30.0 * dt, 0.78 + 1.8 * dt - 1.2 * dt * dt)), Euler((-26.0 * dt, 0.0, 0.0))

    return act, n, ball_fn


def build_shot_mid_volley(arm_obj: bpy.types.Object, spec: Dict[str, Tuple[Vector, Vector, Optional[str]]]) -> Tuple[bpy.types.Action, int, BallTrajFn]:
    """3. Shot_MidVolley (36f = 1.20s) — Tier 2 Waist-Height Direct Shot Side-Whip Volley (Blue Lock 07-09 Isagi)!
    Wide split-lunge windup (07) -> violent diagonal waist-high whip with external hip turn + Left arm straight
    horizontal left (08) @ f15 -> towering +124 deg straight follow-through with BOTH arms swept back-down (09)!
    """
    act = rig.create_action(arm_obj, "Shot_MidVolley")
    n = 36

    py_k  = [(1, -0.26, "smooth"), (10, -0.44, "in_out_cubic"), (15, -0.26, "out_cubic"), (21, -0.14, "out_quad"), (30, -0.30, "smooth"), (36, -0.26, "smooth")]
    pp_k  = [(1, -10.0, "smooth"), (10, -14.0, "in_out_cubic"), (15,  14.0, "in_cubic"),  (21,  22.0, "out_cubic"), (36, -10.0, "smooth")]
    pr_k  = [(1,  -4.0, "smooth"), (10, -20.0, "in_out_cubic"), (15, -30.0, "in_cubic"),  (21, -24.0, "out_quad"),  (36,  -4.0, "smooth")]
    pyw_k = [(1,  12.0, "smooth"), (10, -44.0, "in_out_cubic"), (15,  28.0, "in_cubic"),  (21,  46.0, "out_cubic"), (36,  14.0, "smooth")]
    sp_k  = [(1,  -8.0, "smooth"), (10, -10.0, "in_out_cubic"), (15,  14.0, "in_cubic"),  (21,  18.0, "out_cubic"), (36,  -8.0, "smooth")]
    syw_k = [(1, -10.0, "smooth"), (10, -22.0, "in_out_cubic"), (15,  22.0, "in_cubic"),  (21,  32.0, "out_cubic"), (36, -10.0, "smooth")]

    # Kicking Right leg: side-cocked out-back (-34, y=-28) -> VIOLENT waist-high whip (+84, y=+24, ext z=-38!) -> +126 spire!
    rthx_k = [(1, -10.0, "smooth"), (10, -34.0, "in_out_cubic"), (13,  18.0, "in_cubic"), (15,  84.0, "out_quad"), (21, 126.0, "out_cubic"), (29, 64.0, "smooth"), (36, -10.0, "smooth")]
    rthy_k = [(1,  -4.0, "smooth"), (10, -28.0, "in_out_cubic"), (15,  26.0, "in_cubic"), (21,  34.0, "out_cubic"), (36, -4.0, "smooth")]
    rthz_k = [(1,   0.0, "smooth"), (10, -24.0, "smooth"),       (15, -44.0, "in_cubic"), (21, -32.0, "smooth"),    (36,  0.0, "smooth")]
    rkn_k  = [(1,  34.0, "smooth"), (10,  98.0, "in_out_cubic"), (13,  60.0, "in_cubic"), (15,   6.0, "out_quad"), (21,   8.0, "smooth"), (30, 54.0, "smooth"), (36, 34.0, "smooth")]

    # Arms (08 -> 09 Isagi!): L arm shoots STRAIGHT HORIZONTALLY LEFT (sh_out=86, el=8) @ f15 -> BOTH sweep down-behind @ f21!
    lshf_k = [(1,  24.0, "smooth"), (10,  46.0, "in_out_cubic"), (15,   6.0, "in_cubic"), (21, -46.0, "out_cubic"), (36,  28.0, "smooth")]
    lsho_k = [(1,  14.0, "smooth"), (10,  42.0, "in_out_cubic"), (15,  86.0, "in_cubic"), (21,  34.0, "out_cubic"), (36,  14.0, "smooth")]
    lel_k  = [(1,  56.0, "smooth"), (10,  34.0, "in_out_cubic"), (15,   8.0, "in_cubic"), (21,  28.0, "out_cubic"), (36,  60.0, "smooth")]

    rshf_k = [(1, -14.0, "smooth"), (10, -34.0, "in_out_cubic"), (15, -42.0, "in_cubic"), (21, -44.0, "out_cubic"), (36, -14.0, "smooth")]
    rsho_k = [(1,  14.0, "smooth"), (10,  34.0, "in_out_cubic"), (15,  48.0, "in_cubic"), (21,  30.0, "out_cubic"), (36,  14.0, "smooth")]
    rel_k  = [(1,  54.0, "smooth"), (10,  72.0, "in_out_cubic"), (15,  62.0, "smooth"),   (21,  26.0, "out_cubic"), (36,  56.0, "smooth")]

    for f in range(1, n + 1):
        sp = eval_keys(f, sp_k)
        syw = eval_keys(f, syw_k)
        pr = eval_keys(f, pr_k)
        wr, pp, pm = rig.set_pelvis_and_spine(
            arm_obj, spec, Vector((-0.24 if f <= 20 else -0.12, 0.14 * math.sin(math.pi * (f - 1) / n), eval_keys(f, py_k))),
            p_pitch=eval_keys(f, pp_k), p_roll=pr, p_yaw=eval_keys(f, pyw_k),
            s1_pitch=sp * 0.36, s1_roll=pr * 0.18, s1_yaw=syw * 0.30,
            s2_pitch=sp * 0.34, s2_roll=pr * 0.14, s2_yaw=syw * 0.36,
            s3_pitch=sp * 0.30, s3_roll=pr * 0.10, s3_yaw=syw * 0.34,
            head_pitch=2.0, head_yaw=-10.0 if 12 <= f <= 22 else 0.0, frame=f,
        )
        rig.apply_leg_pose_ik(arm_obj, wr, spec, "L", pp, pm, Vector((-0.72, 0.22, 0.262)), 0.0, 0.0, -22.0, -0.30, f)
        if f >= 30:
            k = ease_curve((f - 30) / 6.0, "smooth")
            rig.apply_leg_pose_ik(arm_obj, wr, spec, "R", pp, pm, Vector((0.62, rig.lerp(0.42, -0.34, k), rig.lerp(0.65, 0.262, k))), rig.lerp(-16.0, 0.0, k), 0.0, 18.0, 0.24, f)
        else:
            rig.apply_leg_pose_fk(arm_obj, wr, "R", eval_keys(f, rthx_k), eval_keys(f, rthy_k), eval_keys(f, rthz_k), eval_keys(f, rkn_k), -52.0 if 13 <= f <= 22 else -18.0, 0.0, f)

        rig.apply_arm_pose(arm_obj, wr, -1, "L", 6.0 if f == 15 else 0.0, -8.0 if f >= 15 else 6.0, eval_keys(f, lshf_k), eval_keys(f, lsho_k), eval_keys(f, lel_k), -4.0, 8.0, 12.0 if f == 15 else 24.0, f, sh_inward=-8.0 if f >= 14 else 6.0)
        rig.apply_arm_pose(arm_obj, wr,  1, "R", 4.0 if f == 15 else 0.0, -8.0, eval_keys(f, rshf_k), eval_keys(f, rsho_k), eval_keys(f, rel_k), -4.0, 12.0, 20.0, f, sh_inward=-10.0)

    def ball_fn(fr: int) -> Tuple[Vector, Euler]:
        if fr < 15:
            # Waist-high volley cross coming in cleanly at Z = 2.05!
            t = (fr - 1) / 14.0
            return Vector((rig.lerp(2.60, 0.38, t), rig.lerp(1.90, 1.48, t), rig.lerp(2.70, 2.05, t))), Euler((0.0, -6.0 * t, 0.0))
        dt = (fr - 15) / 30.0
        return Vector((0.38 - 1.2 * dt, 1.48 + 28.0 * dt, 2.05 + 3.6 * dt - 4.2 * dt * dt)), Euler((-22.0 * dt, 10.0 * dt, 0.0))

    return act, n, ball_fn


def build_shot_high_bicycle_360(arm_obj: bpy.types.Object, spec: Dict[str, Tuple[Vector, Vector, Optional[str]]]) -> Tuple[bpy.types.Action, int, BallTrajFn]:
    """4. Shot_HighBicycle360 (48f = 1.60s) — Tier 3 High-Ball TRUE 360-DEG BACKFLIP BICYCLE KICK!
    Grounded in Blue Lock Shidou Ch.103/130 (ms26-ms28) + Captain Tsubasa (ms05-ms06):
      f1-f7:   Deep coiled spring crouch -> explosive vertical jump!
      f8-f14:  Scissors Launch (ms05/ms27): Left knee whips UP (+94 deg, knee 112) initiating backflip torque!
      f15-f22: INVERTED 180-DEG OVERHEAD IMPACT @ f19 (ms06/ms28): Pelvis rotates cleanly through +125->+180 deg
               at py=+2.18 (head safely +1.0 above grass!), Right leg LOCKS 100% STRAIGHT TO 12 O'CLOCK SPIRE!
      f23-f36: Spire Hold (2f Big Bang Drive!) -> silky tucked 360-deg backflip completion (+180 -> +270 -> +360 deg)!
      f37-f48: Cushioned athletic superhero touchdown back onto both cleats on Z=0.000 turf!
    """
    act = rig.create_action(arm_obj, "Shot_HighBicycle360")
    n = 48

    # Pelvis Height (peaks at +2.18 studs so inverted head clears turf by ~1.0 stud, ZERO ground clip!)
    py_k = [
        (1, -0.26, "smooth"),
        (6, -0.48, "in_out_cubic"),
        (11, 1.15, "out_quad"),
        (19, 2.18, "out_cubic"),
        (25, 2.04, "smooth"),
        (33, 1.05, "in_quad"),
        (38, -0.36, "in_cubic"),
        (43, -0.30, "out_quad"),
        (48, -0.26, "smooth"),
    ]
    # TRUE CONTINUOUS 360-DEG BACKFLIP PITCH (+X rotation: 0 -> +90 supine -> +180 inverted -> +270 prone -> +360 upright!)
    pp_k = [
        (1,   -10.0, "smooth"),
        (6,   -20.0, "in_out_cubic"),
        (11,   52.0, "in_quad"),
        (16,  122.0, "linear"),
        (19,  156.0, "out_quad"),     # Exact inverted overhead strike sweet spot (Shidou ms28 + Tsubasa ms06!)
        (23,  196.0, "linear"),       # Dramatic vertical spire hold passing full 180!
        (29,  276.0, "linear"),       # Fast silky aerial tuck through 270!
        (35,  346.0, "out_quad"),     # Unfurling cleanly toward landing!
        (38,  350.0, "out_cubic"),    # = -10 deg forward athletic landing cushion!
        (48,  350.0, "smooth"),
    ]
    pr_k  = [(1, -3.0, "smooth"), (12, -10.0, "smooth"), (19, -16.0, "smooth"), (26, -8.0, "smooth"), (38, -3.0, "smooth"), (48, -3.0, "smooth")]
    pyw_k = [(1, 10.0, "smooth"), (12, -12.0, "smooth"), (19,  16.0, "smooth"), (28,  6.0, "smooth"), (38, 10.0, "smooth"), (48, 10.0, "smooth")]

    # Spine flex: arches gracefully open during overhead strike (+20) -> tucks cleanly forward (-30) during 360 spin!
    sp_k  = [(1, -8.0, "smooth"), (6, -16.0, "smooth"), (13, 12.0, "in_out_cubic"), (19, 22.0, "out_quad"), (24, 10.0, "in_quad"), (30, -32.0, "in_out_cubic"), (38, -18.0, "out_cubic"), (48, -8.0, "smooth")]
    syw_k = [(1, -8.0, "smooth"), (19, 24.0, "in_out_cubic"), (28, 0.0, "smooth"), (48, -8.0, "smooth")]
    # Local Neck pitch relative to Spine_03: cranes chin UP (+24) tracking overhead ball -> tucks chin (-18) during spin!
    nkp_k = [(1,  4.0, "smooth"), (13, 18.0, "smooth"), (19, 28.0, "out_quad"), (29, -18.0, "in_out_cubic"), (38, 8.0, "smooth"), (48, 4.0, "smooth")]

    # Non-kicking Left Leg (FK): Scissors Launch UP (+92, knee 112 @ f12) -> counter-tuck @ f19 -> tuck spin -> land!
    lthx_k = [(1, 14.0, "smooth"), (6, 46.0, "smooth"), (12, 96.0, "out_cubic"), (19, 24.0, "in_out_cubic"), (25, 62.0, "in_quad"), (31, 86.0, "out_quad"), (37, 44.0, "out_cubic"), (48, 14.0, "smooth")]
    lkn_k  = [(1, 32.0, "smooth"), (6, 78.0, "smooth"), (12, 114.0, "out_cubic"), (19, 108.0, "smooth"),      (28, 120.0, "smooth"), (37, 74.0, "out_cubic"), (48, 32.0, "smooth")]

    # Kicking Right Leg (FK): Takeoff push (-18 @ f11) -> EXPLOSIVE 12 O'CLOCK SPIRE WHIP (+48 -> +74 @ f19-22, knee 4!) -> tuck spin -> land!
    rthx_k = [(1, -8.0, "smooth"), (6, 38.0, "smooth"), (11, -22.0, "out_cubic"), (15, 6.0, "in_cubic"), (19, 58.0, "out_quad"), (22, 74.0, "out_cubic"), (29, 86.0, "in_out_cubic"), (37, 42.0, "out_cubic"), (48, -8.0, "smooth")]
    rthy_k = [(1, -4.0, "smooth"), (14, -12.0, "smooth"), (19, 14.0, "in_cubic"), (24, 18.0, "smooth"), (37, -4.0, "smooth"), (48, -4.0, "smooth")]
    rkn_k  = [(1, 32.0, "smooth"), (6, 76.0, "smooth"), (11,  12.0, "out_cubic"), (15, 58.0, "in_cubic"), (19,  4.0, "out_quad"), (22,  5.0, "smooth"), (29, 120.0, "in_out_cubic"), (37, 72.0, "out_cubic"), (48, 32.0, "smooth")]
    rft_k  = [(1, -4.0, "smooth"), (11, -36.0, "smooth"), (19, -52.0, "in_cubic"), (24, -44.0, "smooth"), (37, -6.0, "smooth"), (48, -4.0, "smooth")]

    # Arms: Whip upward-back on takeoff -> flare wide outward-down at inverted apex (ms06/ms28!) -> tuck tight for 360 spin -> brace landing!
    lshf_k = [(1, 24.0, "smooth"), (6, -34.0, "smooth"), (12, 126.0, "out_cubic"), (19, 44.0, "in_out_cubic"), (29, 68.0, "in_quad"), (38, 48.0, "out_cubic"), (48, 28.0, "smooth")]
    lsho_k = [(1, 14.0, "smooth"), (6,  18.0, "smooth"), (12,  38.0, "out_cubic"), (19, 76.0, "out_cubic"),    (29, 16.0, "in_quad"), (38, 32.0, "out_cubic"), (48, 14.0, "smooth")]
    lel_k  = [(1, 56.0, "smooth"), (6,  42.0, "smooth"), (12,  24.0, "out_cubic"), (19, 30.0, "smooth"),       (29, 108.0, "in_quad"), (38, 46.0, "out_cubic"), (48, 60.0, "smooth")]

    rshf_k = [(1, -14.0, "smooth"), (6, -36.0, "smooth"), (12, 118.0, "out_cubic"), (19, 26.0, "in_out_cubic"), (29, 66.0, "in_quad"), (38, 44.0, "out_cubic"), (48, -14.0, "smooth")]
    rsho_k = [(1,  14.0, "smooth"), (6,  18.0, "smooth"), (12,  34.0, "out_cubic"), (19, 74.0, "out_cubic"),    (29, 16.0, "in_quad"), (38, 30.0, "out_cubic"), (48,  14.0, "smooth")]
    rel_k  = [(1,  54.0, "smooth"), (6,  42.0, "smooth"), (12,  26.0, "out_cubic"), (19, 34.0, "smooth"),       (29, 108.0, "in_quad"), (38, 46.0, "out_cubic"), (48,  56.0, "smooth")]

    for f in range(1, n + 1):
        sp = eval_keys(f, sp_k)
        syw = eval_keys(f, syw_k)
        pr = eval_keys(f, pr_k)
        wr, pp, pm = set_pelvis_and_spine_aerial(
            arm_obj, spec, Vector((0.0, 0.35 * math.sin(math.pi * (f - 1) / n), eval_keys(f, py_k))),
            p_pitch=eval_keys(f, pp_k), p_roll=pr, p_yaw=eval_keys(f, pyw_k),
            s1_pitch=sp * 0.34, s1_roll=pr * 0.14, s1_yaw=syw * 0.30,
            s2_pitch=sp * 0.34, s2_roll=pr * 0.12, s2_yaw=syw * 0.36,
            s3_pitch=sp * 0.32, s3_roll=pr * 0.10, s3_yaw=syw * 0.34,
            neck_pitch=eval_keys(f, nkp_k), neck_roll=0.0, neck_yaw=-14.0 if 15 <= f <= 23 else 0.0,
            frame=f,
        )
        # Grounded IK on launch crouch (f1-7) & landing recovery (f38-48); pure aerial FK during full 360-deg flight (f8-37)!
        if f <= 7:
            rig.apply_leg_pose_ik(arm_obj, wr, spec, "L", pp, pm, Vector((-0.58,  0.28, 0.262)), 0.0, 0.0, -10.0, -0.22, f)
            rig.apply_leg_pose_ik(arm_obj, wr, spec, "R", pp, pm, Vector(( 0.58, -0.24, 0.262)), 0.0, 0.0,  14.0,  0.22, f)
        elif f >= 38:
            rig.apply_leg_pose_ik(arm_obj, wr, spec, "L", pp, pm, Vector((-0.60,  0.30, 0.262)), 0.0, 0.0, -10.0, -0.24, f)
            rig.apply_leg_pose_ik(arm_obj, wr, spec, "R", pp, pm, Vector(( 0.62, -0.28, 0.262)), 0.0, 0.0,  16.0,  0.24, f)
        else:
            rig.apply_leg_pose_fk(arm_obj, wr, "L", eval_keys(f, lthx_k), 6.0, 6.0, eval_keys(f, lkn_k), -18.0, 0.0, f)
            rig.apply_leg_pose_fk(arm_obj, wr, "R", eval_keys(f, rthx_k), eval_keys(f, rthy_k), -10.0, eval_keys(f, rkn_k), eval_keys(f, rft_k), 0.0, f)

        rig.apply_arm_pose(arm_obj, wr, -1, "L", 4.0 if 12 <= f <= 22 else 0.0, 6.0, eval_keys(f, lshf_k), eval_keys(f, lsho_k), eval_keys(f, lel_k), -4.0, 12.0, 16.0, f, sh_inward=14.0 if 26 <= f <= 34 else -6.0)
        rig.apply_arm_pose(arm_obj, wr,  1, "R", 4.0 if 12 <= f <= 22 else 0.0, 6.0, eval_keys(f, rshf_k), eval_keys(f, rsho_k), eval_keys(f, rel_k), -4.0, 12.0, 16.0, f, sh_inward=14.0 if 26 <= f <= 34 else -6.0)

    def ball_fn(fr: int) -> Tuple[Vector, Euler]:
        # High lofted aerial cross peaking right at the 12 o'clock inverted cleat spire (Z = 6.05) @ f19!
        if fr < 19:
            t = (fr - 1) / 18.0
            return Vector((rig.lerp(2.40, 0.28, t), rig.lerp(2.60, 0.15, t), rig.lerp(4.40, 6.05, math.sin(math.pi * 0.5 * t)))), Euler((0.0, -5.0 * t, 0.0))
        dt = (fr - 19) / 30.0
        # Blasted violently overhead toward goal (-Y in bicycle overhead arc) with vicious topspin!
        return Vector((0.28 - 0.9 * dt, 0.15 - 26.0 * dt, 6.05 - 3.8 * dt - 4.5 * dt * dt)), Euler((26.0 * dt, 0.0, 0.0))

    return act, n, ball_fn


def build_shot_curve_shot(arm_obj: bpy.types.Object, spec: Dict[str, Tuple[Vector, Vector, Optional[str]]]) -> Tuple[bpy.types.Action, int, BallTrajFn]:
    """5. Shot_CurveShot (40f = 1.33s) — Blue Lock 10-11 Rin/Reo Inside-Curl Finesse Shot!
    Wide plant foot + ENTIRE spine leans -28 deg laterally AWAY (10 Rin) -> horizontal wrap-around sweep
    across hip/chest midline with open instep (11 Reo) -> front hand splayed across chest, rear arm flung high!
    """
    act = rig.create_action(arm_obj, "Shot_CurveShot")
    n = 40

    py_k  = [(1, -0.26, "smooth"), (11, -0.36, "in_out_cubic"), (16, -0.30, "out_cubic"), (23, -0.20, "out_quad"), (40, -0.26, "smooth")]
    pr_k  = [(1,  -4.0, "smooth"), (11, -24.0, "in_out_cubic"), (16, -32.0, "in_cubic"),  (23, -24.0, "out_quad"), (40,  -4.0, "smooth")]
    pp_k  = [(1,  -9.0, "smooth"), (11, -12.0, "in_out_cubic"), (16,   6.0, "in_cubic"),  (23,  12.0, "out_quad"), (40,  -9.0, "smooth")]
    pyw_k = [(1,  12.0, "smooth"), (11, -38.0, "in_out_cubic"), (16,  30.0, "in_cubic"),  (23,  52.0, "out_cubic"), (40, 14.0, "smooth")]
    sr_k  = [(1,   2.0, "smooth"), (11, -12.0, "in_out_cubic"), (16, -10.0, "smooth"),    (23,  -4.0, "smooth"),   (40,   2.0, "smooth")]
    syw_k = [(1, -10.0, "smooth"), (11, -16.0, "in_out_cubic"), (16,  20.0, "in_cubic"),  (23,  34.0, "out_cubic"), (40, -10.0, "smooth")]

    # Right leg wraps HORIZONTALLY across hip/chest midline (thigh_y = +46 deg cross-body, z=-48 open instep!)
    rthx_k = [(1, -10.0, "smooth"), (11, -36.0, "in_out_cubic"), (16, 48.0, "in_cubic"), (23, 86.0, "out_cubic"), (32, 30.0, "smooth"), (40, -10.0, "smooth")]
    rthy_k = [(1,  -4.0, "smooth"), (11, -24.0, "in_out_cubic"), (16, 36.0, "in_cubic"), (23, 50.0, "out_cubic"), (32, 14.0, "smooth"), (40,  -4.0, "smooth")]
    rthz_k = [(1,   0.0, "smooth"), (11, -20.0, "smooth"),       (16, -50.0, "in_cubic"), (23, -40.0, "smooth"),  (40,  0.0, "smooth")]
    rkn_k  = [(1,  34.0, "smooth"), (11,  94.0, "in_out_cubic"), (16, 18.0, "in_cubic"), (23, 24.0, "smooth"),    (40, 34.0, "smooth")]

    # Arms (11 Reo): L arm flings wide-overhead-back balancing lateral lean; R arm sweeps wide across chest!
    lshf_k = [(1,  26.0, "smooth"), (11,  64.0, "in_out_cubic"), (16, -24.0, "in_cubic"), (23, -44.0, "out_cubic"), (40, 28.0, "smooth")]
    lsho_k = [(1,  14.0, "smooth"), (11,  64.0, "in_out_cubic"), (16,  72.0, "out_cubic"), (23, 52.0, "smooth"),    (40, 14.0, "smooth")]
    lel_k  = [(1,  56.0, "smooth"), (11,  24.0, "smooth"),       (16,  22.0, "smooth"),    (23, 36.0, "smooth"),    (40, 60.0, "smooth")]

    rshf_k = [(1, -14.0, "smooth"), (11, -32.0, "in_out_cubic"), (16,  54.0, "in_cubic"),  (23,  78.0, "out_cubic"), (40, -14.0, "smooth")]
    rsho_k = [(1,  14.0, "smooth"), (11,  34.0, "in_out_cubic"), (16,  18.0, "out_cubic"), (23,  14.0, "smooth"),    (40,  14.0, "smooth")]
    rel_k  = [(1,  54.0, "smooth"), (11,  62.0, "smooth"),       (16,  78.0, "in_cubic"),  (23,  88.0, "out_cubic"), (40,  56.0, "smooth")]

    for f in range(1, n + 1):
        sr = eval_keys(f, sr_k)
        syw = eval_keys(f, syw_k)
        wr, pp, pm = rig.set_pelvis_and_spine(
            arm_obj, spec, Vector((-0.26 if f <= 20 else -0.10, 0.10, eval_keys(f, py_k))),
            p_pitch=eval_keys(f, pp_k), p_roll=eval_keys(f, pr_k), p_yaw=eval_keys(f, pyw_k),
            s1_pitch=-2.0, s1_roll=sr * 0.36, s1_yaw=syw * 0.30,
            s2_pitch=-1.5, s2_roll=sr * 0.34, s2_yaw=syw * 0.36,
            s3_pitch=-1.0, s3_roll=sr * 0.30, s3_yaw=syw * 0.34,
            head_pitch=-2.0, head_yaw=-10.0, frame=f,
        )
        rig.apply_leg_pose_ik(arm_obj, wr, spec, "L", pp, pm, Vector((-0.78, 0.24, 0.262)), 0.0, 0.0, -24.0, -0.32, f)
        if f >= 30:
            k = ease_curve((f - 30) / 9.0, "smooth")
            rig.apply_leg_pose_ik(arm_obj, wr, spec, "R", pp, pm, Vector((0.62, rig.lerp(0.52, -0.34, k), rig.lerp(0.78, 0.262, k))), rig.lerp(-14.0, 0.0, k), 0.0, 18.0, 0.24, f)
        else:
            rig.apply_leg_pose_fk(arm_obj, wr, "R", eval_keys(f, rthx_k), eval_keys(f, rthy_k), eval_keys(f, rthz_k), eval_keys(f, rkn_k), -34.0 if 14 <= f <= 23 else -12.0, 0.0, f)

        rig.apply_arm_pose(arm_obj, wr, -1, "L", 4.0, -6.0 if f > 14 else 6.0, eval_keys(f, lshf_k), eval_keys(f, lsho_k), eval_keys(f, lel_k), -4.0, 10.0, 14.0, f, sh_inward=-6.0)
        rig.apply_arm_pose(arm_obj, wr,  1, "R", 0.0, 10.0 if f > 14 else -6.0, eval_keys(f, rshf_k), eval_keys(f, rsho_k), eval_keys(f, rel_k), -4.0, 18.0, 16.0, f, sh_inward=28.0 if f >= 16 else -6.0)

    def ball_fn(fr: int) -> Tuple[Vector, Euler]:
        if fr < 16:
            return Vector((0.46, 1.40, 0.56)), Euler((0.0, 0.0, 0.0))
        dt = (fr - 16) / 30.0
        # True banana-curve Magnus arc bending dramatically from right -> left!
        return Vector((0.46 + 5.0 * dt - 16.0 * dt * dt, 1.40 + 22.0 * dt, 0.56 + 7.2 * dt - 4.8 * dt * dt)), Euler((-12.0 * dt, 0.0, 28.0 * dt))

    return act, n, ball_fn


def build_skill_dribble_cut(arm_obj: bpy.types.Object, spec: Dict[str, Tuple[Vector, Vector, Optional[str]]]) -> Tuple[bpy.types.Action, int, BallTrajFn]:
    """6. Skill_DribbleCut (28f = 0.93s) — Blue Lock 18-19 Bachira Shoulder-Drop Feint -> Sae Lateral Cut Burst!
    Violent fake-left shoulder drop (-44 deg forward dive, front arm slashing down-across) @ f8 ->
    explosive wide split-lunge cut RIGHT with 100% locked Left triple-extension & stiff straight shield arm @ f15!
    """
    act = rig.create_action(arm_obj, "Skill_DribbleCut")
    n = 28

    px_k  = [(1,  0.00, "smooth"), (8, -0.52, "in_out_cubic"), (15,  0.64, "in_cubic"),  (22,  0.34, "out_cubic"), (28,  0.00, "smooth")]
    py_k  = [(1, -0.26, "smooth"), (8, -0.54, "in_out_cubic"), (15, -0.46, "in_cubic"),  (22, -0.20, "out_cubic"), (28, -0.26, "smooth")]
    pp_k  = [(1, -12.0, "smooth"), (8, -26.0, "in_out_cubic"), (15, -20.0, "out_cubic"), (22, -16.0, "smooth"),    (28, -12.0, "smooth")]
    pr_k  = [(1,  -4.0, "smooth"), (8, -22.0, "in_out_cubic"), (15,  24.0, "in_cubic"),  (22,  10.0, "out_cubic"), (28,  -4.0, "smooth")]
    pyw_k = [(1,  10.0, "smooth"), (8,  26.0, "in_out_cubic"), (15, -28.0, "in_cubic"),  (22, -14.0, "out_cubic"), (28,  10.0, "smooth")]
    sp_k  = [(1, -10.0, "smooth"), (8, -18.0, "in_out_cubic"), (15, -14.0, "smooth"),    (28, -10.0, "smooth")]

    # Left foot anchors wide-left on fake -> pushes 100% straight triple-extension on cut-right @ f15!
    lx_k  = [(1, -0.58, "smooth"), (8, -0.92, "in_out_cubic"), (15, -0.78, "smooth"),   (22, -0.20, "out_cubic"), (28, -0.58, "smooth")]
    ly_k  = [(1,  0.26, "smooth"), (8,  0.34, "smooth"),       (15, -0.52, "in_cubic"), (22,  0.32, "out_cubic"), (28,  0.26, "smooth")]
    lz_k  = [(1,  0.262, "smooth"), (15, 0.38, "smooth"),      (19,  0.74, "out_quad"), (24,  0.262, "smooth"),   (28,  0.262, "smooth")]

    # Right foot reaches wide-right tapping ball laterally @ f15!
    rx_k  = [(1,  0.60, "smooth"), (8,  0.14, "in_out_cubic"), (15,  1.22, "in_cubic"), (22,  0.78, "out_cubic"), (28,  0.60, "smooth")]
    ry_k  = [(1, -0.26, "smooth"), (8, -0.22, "smooth"),       (15,  0.54, "in_cubic"), (22,  0.18, "out_cubic"), (28, -0.26, "smooth")]
    rz_k  = [(1,  0.262, "smooth"), (11, 0.56, "out_quad"),    (15,  0.32, "in_quad"),  (28,  0.262, "smooth")]

    # Arms: Bachira slash-across @ f8 -> Sae STIFF STRAIGHT LEFT SHIELD ARM (+84 out, el=8) + R cocked high @ f15!
    lshf_k = [(1,  26.0, "smooth"), (8,  58.0, "in_out_cubic"), (15,  16.0, "in_cubic"), (28,  26.0, "smooth")]
    lsho_k = [(1,  14.0, "smooth"), (8,  28.0, "smooth"),       (15,  84.0, "in_cubic"), (28,  14.0, "smooth")]
    lel_k  = [(1,  56.0, "smooth"), (8,  34.0, "smooth"),       (15,   8.0, "in_cubic"), (28,  56.0, "smooth")]

    rshf_k = [(1, -14.0, "smooth"), (8, -46.0, "in_out_cubic"), (15, -36.0, "in_cubic"), (28, -14.0, "smooth")]
    rsho_k = [(1,  14.0, "smooth"), (8,  44.0, "in_out_cubic"), (15,  54.0, "in_cubic"), (28,  14.0, "smooth")]
    rel_k  = [(1,  54.0, "smooth"), (8,  26.0, "smooth"),       (15,  82.0, "in_cubic"), (28,  54.0, "smooth")]

    for f in range(1, n + 1):
        sp = eval_keys(f, sp_k)
        pr = eval_keys(f, pr_k)
        wr, pp, pm = rig.set_pelvis_and_spine(
            arm_obj, spec, Vector((eval_keys(f, px_k), 0.16 * math.sin(math.pi * (f - 1) / n), eval_keys(f, py_k))),
            p_pitch=eval_keys(f, pp_k), p_roll=pr, p_yaw=eval_keys(f, pyw_k),
            s1_pitch=sp * 0.38, s1_roll=pr * 0.22, s1_yaw=-eval_keys(f, pyw_k) * 0.18,
            s2_pitch=sp * 0.34, s2_roll=pr * 0.18, s2_yaw=-eval_keys(f, pyw_k) * 0.22,
            s3_pitch=sp * 0.28, s3_roll=pr * 0.14, s3_yaw=-eval_keys(f, pyw_k) * 0.20,
            head_pitch=-10.0, head_yaw=-18.0 if f >= 12 else 18.0, frame=f,
        )
        rig.apply_leg_pose_ik(arm_obj, wr, spec, "L", pp, pm, Vector((eval_keys(f, lx_k), eval_keys(f, ly_k), eval_keys(f, lz_k))), -28.0 if 13 <= f <= 18 else 0.0, 28.0 if 13 <= f <= 18 else 0.0, -14.0, -0.26, f)
        rig.apply_leg_pose_ik(arm_obj, wr, spec, "R", pp, pm, Vector((eval_keys(f, rx_k), eval_keys(f, ry_k), eval_keys(f, rz_k))), -10.0 if 13 <= f <= 17 else 0.0, 0.0, 26.0 if f >= 12 else 14.0, 0.32, f)

        rig.apply_arm_pose(arm_obj, wr, -1, "L", 4.0 if f == 15 else -1.0, 8.0, eval_keys(f, lshf_k), eval_keys(f, lsho_k), eval_keys(f, lel_k), -4.0, 10.0, 12.0 if f == 15 else 24.0, f, sh_inward=24.0 if f <= 9 else -8.0)
        rig.apply_arm_pose(arm_obj, wr,  1, "R", 2.0, -6.0, eval_keys(f, rshf_k), eval_keys(f, rsho_k), eval_keys(f, rel_k), -4.0, 14.0, 24.0, f, sh_inward=-8.0)

    def ball_fn(fr: int) -> Tuple[Vector, Euler]:
        if fr < 15:
            t = (fr - 1) / 14.0
            return Vector((rig.lerp(0.10, 0.60, t * t), rig.lerp(1.05, 1.15, t), 0.56)), Euler((-3.0 * t, 2.0 * t, 0.0))
        dt = (fr - 15) / 30.0
        # Snaps violently laterally RIGHT away from broken defender!
        return Vector((0.60 + 8.5 * dt, 1.15 + 6.5 * dt, 0.56)), Euler((-8.0 * dt, 10.0 * dt, 0.0))

    return act, n, ball_fn


def build_skill_slide_tackle(arm_obj: bpy.types.Object, spec: Dict[str, Tuple[Vector, Vector, Optional[str]]]) -> Tuple[bpy.types.Action, int, BallTrajFn]:
    """7. Skill_SlideTackle (42f = 1.40s) — Blue Lock 22-23 Rin/Hiori Aggressive Turf Slide Tackle + Kip-Up!
    Drops directly onto outer left hip right above grass (Pelvis Z=0.56), torso reclined +46 deg & rolled -28 deg,
    Right lead leg 100% LOCKED STRAIGHT along grass hooking ball (ankle dorsiflexed!), Left rear leg folded
    tightly underneath (knee 114 deg, studs back!), Left arm bracing cleanly on turf -> smooth kip-up!
    """
    act = rig.create_action(arm_obj, "Skill_SlideTackle")
    n = 42

    # Pelvis drops smoothly to Z=1.35 (py=-0.84) so folded Left knee & outer hip glide FLUSH ABOVE turf (zero clip!), then kips up!
    py_k  = [(1, -0.26, "smooth"), (8, -0.78, "in_cubic"), (16, -0.84, "smooth"), (24, -0.78, "smooth"), (33, -0.44, "out_cubic"), (42, -0.26, "smooth")]
    pfd_k = [(1, -0.20, "smooth"), (8,  0.30, "out_quad"), (24,  1.05, "out_cubic"), (34, 0.50, "smooth"), (42, 0.00, "smooth")]
    pp_k  = [(1, -14.0, "smooth"), (8,  28.0, "in_cubic"), (16,  40.0, "out_quad"), (24, 36.0, "smooth"), (33, -20.0, "in_out_cubic"), (42, -10.0, "smooth")]
    pr_k  = [(1,  -4.0, "smooth"), (8, -20.0, "in_cubic"), (16, -24.0, "smooth"),   (24, -20.0, "smooth"), (34, -8.0, "out_cubic"),    (42,  -4.0, "smooth")]
    pyw_k = [(1,   8.0, "smooth"), (16, 24.0, "in_out_cubic"), (24, 20.0, "smooth"), (42, 10.0, "smooth")]

    sp_k  = [(1, -10.0, "smooth"), (16, -20.0, "in_out_cubic"), (24, -22.0, "smooth"), (33, -18.0, "smooth"), (42, -8.0, "smooth")]
    nkp_k = [(1,   4.0, "smooth"), (16, -18.0, "in_out_cubic"), (24, -16.0, "smooth"), (42,   4.0, "smooth")]

    # Right lead leg: 100% LOCKED STRAIGHT skimming cleanly along turf, ankle dorsiflexed +26 hooking ball!
    rthx_k = [(1,  14.0, "smooth"), (8,  46.0, "out_cubic"), (16,  46.0, "smooth"), (24,  46.0, "smooth"), (33, 56.0, "in_out_cubic"), (42, -8.0, "smooth")]
    rthy_k = [(1,  -4.0, "smooth"), (16, -6.0, "smooth"),    (42,  -4.0, "smooth")]
    rkn_k  = [(1,  34.0, "smooth"), (8,   6.0, "out_cubic"), (16,   4.0, "smooth"), (24,   6.0, "smooth"), (33, 86.0, "in_out_cubic"), (42, 32.0, "smooth")]
    rft_k  = [(1,  -4.0, "smooth"), (16, 28.0, "out_cubic"), (24,  24.0, "smooth"), (42,  -4.0, "smooth")]

    # Left rear leg: FOLDED TIGHTLY HORIZONTALLY ABOVE GRASS (Rin 22! zero underground shin clip, studs pointing back!)
    lthx_k = [(1, -10.0, "smooth"), (8,  44.0, "out_cubic"), (16,  48.0, "smooth"), (24,  44.0, "smooth"), (33, 62.0, "in_out_cubic"), (42, 14.0, "smooth")]
    lthy_k = [(1,   4.0, "smooth"), (16, 20.0, "out_cubic"), (24,  18.0, "smooth"), (42,   4.0, "smooth")]
    lkn_k  = [(1,  32.0, "smooth"), (8, 102.0, "out_cubic"), (16, 106.0, "smooth"), (24, 102.0, "smooth"), (33, 92.0, "in_out_cubic"), (42, 32.0, "smooth")]

    # Arms: Left arm reaches DOWN-OUT bracing palm flush on turf (23 Hiori!); Right arm sweeps HIGH-BACK for balance (22 Rin!)
    lshf_k = [(1,  24.0, "smooth"), (8,   4.0, "out_cubic"), (16,   2.0, "smooth"), (24,   6.0, "smooth"), (33, 44.0, "in_out_cubic"), (42, 28.0, "smooth")]
    lsho_k = [(1,  14.0, "smooth"), (8,  34.0, "out_cubic"), (16,  38.0, "smooth"), (24,  34.0, "smooth"), (33, 24.0, "smooth"),       (42, 14.0, "smooth")]
    lel_k  = [(1,  56.0, "smooth"), (8,  34.0, "out_cubic"), (16,  36.0, "smooth"), (24,  34.0, "smooth"), (33, 48.0, "smooth"),       (42, 60.0, "smooth")]

    rshf_k = [(1, -14.0, "smooth"), (8, -32.0, "out_cubic"), (16, -42.0, "smooth"), (24, -34.0, "smooth"), (33, 32.0, "in_out_cubic"), (42, -14.0, "smooth")]
    rsho_k = [(1,  14.0, "smooth"), (8,  68.0, "out_cubic"), (16,  86.0, "smooth"), (24,  74.0, "smooth"), (33, 22.0, "smooth"),       (42,  14.0, "smooth")]
    rel_k  = [(1,  54.0, "smooth"), (8,  22.0, "out_cubic"), (16,  14.0, "smooth"), (24,  22.0, "smooth"), (33, 52.0, "smooth"),       (42,  56.0, "smooth")]

    for f in range(1, n + 1):
        sp = eval_keys(f, sp_k)
        pr = eval_keys(f, pr_k)
        wr, pp, pm = set_pelvis_and_spine_aerial(
            arm_obj, spec, Vector((0.0, eval_keys(f, pfd_k), eval_keys(f, py_k))),
            p_pitch=eval_keys(f, pp_k), p_roll=pr, p_yaw=eval_keys(f, pyw_k),
            s1_pitch=sp * 0.36, s1_roll=-pr * 0.22, s1_yaw=-6.0 if 8 <= f <= 26 else 0.0,
            s2_pitch=sp * 0.34, s2_roll=-pr * 0.20, s2_yaw=-8.0 if 8 <= f <= 26 else 0.0,
            s3_pitch=sp * 0.30, s3_roll=-pr * 0.16, s3_yaw=-8.0 if 8 <= f <= 26 else 0.0,
            neck_pitch=eval_keys(f, nkp_k), neck_roll=12.0 if 8 <= f <= 26 else 0.0, neck_yaw=-14.0 if 8 <= f <= 26 else 0.0,
            frame=f,
        )
        if f >= 36:
            rig.apply_leg_pose_ik(arm_obj, wr, spec, "L", pp, pm, Vector((-0.58,  0.30, 0.262)), 0.0, 0.0, -10.0, -0.22, f)
            rig.apply_leg_pose_ik(arm_obj, wr, spec, "R", pp, pm, Vector(( 0.60, -0.28, 0.262)), 0.0, 0.0,  16.0,  0.24, f)
        else:
            rig.apply_leg_pose_fk(arm_obj, wr, "L", eval_keys(f, lthx_k), eval_keys(f, lthy_k), 12.0, eval_keys(f, lkn_k), -24.0, 0.0, f)
            rig.apply_leg_pose_fk(arm_obj, wr, "R", eval_keys(f, rthx_k), eval_keys(f, rthy_k), -10.0, eval_keys(f, rkn_k), eval_keys(f, rft_k), 0.0, f)

        rig.apply_arm_pose(arm_obj, wr, -1, "L", 0.0, -4.0, eval_keys(f, lshf_k), eval_keys(f, lsho_k), eval_keys(f, lel_k), 18.0 if 8 <= f <= 24 else -4.0, 12.0, 14.0, f, sh_inward=-8.0)
        rig.apply_arm_pose(arm_obj, wr,  1, "R", 4.0 if 8 <= f <= 24 else 0.0, -6.0, eval_keys(f, rshf_k), eval_keys(f, rsho_k), eval_keys(f, rel_k), -4.0, 10.0, 12.0, f, sh_inward=-8.0)

    def ball_fn(fr: int) -> Tuple[Vector, Euler]:
        if fr < 15:
            return Vector((0.32, 2.70, 0.56)), Euler((0.0, 0.0, 0.0))
        dt = (fr - 15) / 30.0
        # Cleanly hooked & poked away along the turf by the straight tackling boot!
        return Vector((0.32 + 4.2 * dt, 2.70 + 16.0 * dt, 0.56 + 1.8 * dt - 3.6 * dt * dt if dt < 0.5 else 0.56)), Euler((-16.0 * dt, 6.0 * dt, 0.0))

    return act, n, ball_fn


# =====================================================================
# 4. Ground-Clearance Audit, Multi-Angle QA Sheets & 7-Action MP4
# =====================================================================
def audit_action_clearance(
    scene: bpy.types.Scene,
    arm_obj: bpy.types.Object,
    mesh_obj: bpy.types.Object,
    act: bpy.types.Action,
    n_frames: int,
) -> Dict[str, float]:
    """Evaluate deformed smooth-skinned mesh across every frame to audit min Z (turf clipping) & max Z apex!"""
    arm_obj.animation_data.action = act
    deps = bpy.context.evaluated_depsgraph_get()
    min_z = 999.0
    max_z = -999.0
    min_f = 1
    for fr in range(1, n_frames + 1):
        scene.frame_set(fr)
        deps.update()
        ev = mesh_obj.evaluated_get(deps)
        me = ev.to_mesh()
        m_w = ev.matrix_world
        for v in me.vertices:
            wz = (m_w @ v.co).z
            if wz < min_z:
                min_z = wz
                min_f = fr
            if wz > max_z:
                max_z = wz
        ev.to_mesh_clear()
    return {"frames": n_frames, "min_vert_z": round(min_z, 4), "min_z_frame": min_f, "max_vert_z": round(max_z, 4)}


def render_action_sheet_with_ball(
    scene: bpy.types.Scene,
    cam_obj: bpy.types.Object,
    arm_obj: bpy.types.Object,
    ball_obj: bpy.types.Object,
    act: bpy.types.Action,
    ball_fn: BallTrajFn,
    frames: List[int],
    out_png: str,
    cam_dist: float = 11.4,
    cam_tgt_z: float = 2.85,
) -> None:
    tmp = os.path.join(OUT_DIR, "_tmp_act")
    os.makedirs(tmp, exist_ok=True)
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_x = 360
    scene.render.resolution_y = 360

    arm_obj.animation_data.action = act
    arm_obj.hide_render = True
    ball_obj.hide_render = False
    d = cam_dist
    angles = [
        ("side",    (d,        0.4,       cam_tgt_z + 0.35), (0.0, 0.35, cam_tgt_z)),
        ("front34", (d * 0.72, d * 0.72,  cam_tgt_z + 0.75), (0.0, 0.35, cam_tgt_z)),
        ("rear34",  (d * 0.72, -d * 0.72, cam_tgt_z + 0.75), (0.0, 0.35, cam_tgt_z)),
    ]
    paths: List[str] = []
    for aname, cloc, ctgt in angles:
        rig.aim_cam(cam_obj, cloc, ctgt)
        for fi, fr in enumerate(frames):
            scene.frame_set(fr)
            bpos, brot = ball_fn(fr)
            ball_obj.location = bpos
            ball_obj.rotation_euler = brot
            p = os.path.join(tmp, f"{act.name}_{aname}_{fi}.png")
            scene.render.filepath = p
            bpy.ops.render.render(write_still=True)
            paths.append(p)
    rig.composite_grid(paths, len(frames), len(angles), out_png)


def render_actions_showcase_mp4(
    scene: bpy.types.Scene,
    cam_obj: bpy.types.Object,
    arm_obj: bpy.types.Object,
    ball_obj: bpy.types.Object,
    items: List[Tuple[str, bpy.types.Action, int, BallTrajFn, float, float, float, float]],
) -> None:
    """Render smooth 30-FPS MP4 Showcase across all 7 Blue Lock Action Clips with dynamic camera orbit & live ball!"""
    scene.render.resolution_x = 960
    scene.render.resolution_y = 540
    scene.render.fps = 30
    if hasattr(scene.render.image_settings, "media_type"):
        scene.render.image_settings.media_type = "VIDEO"
    else:
        scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
    ball_obj.hide_render = False

    samples = []
    out_f = 1
    for name, act, n_fr, ball_fn, ang0, ang1, rad, tz in items:
        arm_obj.animation_data.action = act
        # Play 360-deg Bicycle Kick TWICE (Side -> Front-3/4, then Rear-3/4 gameplay angle!) so Owner sees every degree!
        passes = 2 if name == "Shot_HighBicycle360" else 1
        for ps in range(passes):
            a0 = ang0 if ps == 0 else 2.45
            a1 = ang1 if ps == 0 else 1.25
            for k in range(n_fr):
                src_f = k + 1
                scene.frame_set(src_f)
                bpy.context.view_layer.update()
                pose_snap = {pb.name: (pb.location.copy(), pb.rotation_quaternion.copy()) for pb in arm_obj.pose.bones}
                bpos, brot = ball_fn(src_f)
                u = k / max(n_fr - 1, 1)
                ang = rig.lerp(a0, a1, u)
                cloc = (rad * math.sin(ang), rad * math.cos(ang), tz + 0.75)
                samples.append((out_f, pose_snap, bpos, brot, cloc, (0.0, 0.35, tz)))
                out_f += 1

    total_f = out_f - 1
    show_act = rig.create_action(arm_obj, "_ActionsShowcaseTimeline")
    for fr, pose_snap, bpos, brot, cloc, ctgt in samples:
        for bname, (loc, quat) in pose_snap.items():
            pb = arm_obj.pose.bones[bname]
            pb.rotation_mode = "QUATERNION"
            if bname in ("Root", "Pelvis"):
                pb.location = loc
                pb.keyframe_insert(data_path="location", frame=fr)
            pb.rotation_quaternion = quat
            pb.keyframe_insert(data_path="rotation_quaternion", frame=fr)
        ball_obj.location = bpos
        ball_obj.rotation_euler = brot
        ball_obj.keyframe_insert(data_path="location", frame=fr)
        ball_obj.keyframe_insert(data_path="rotation_euler", frame=fr)
        rig.aim_cam(cam_obj, cloc, ctgt)
        cam_obj.keyframe_insert(data_path="location", frame=fr)
        cam_obj.keyframe_insert(data_path="rotation_euler", frame=fr)

    enforce_quaternion_continuity(show_act)
    scene.frame_start = 1
    scene.frame_end = total_f
    mp4_path = os.path.join(OUT_DIR, "preview_smooth_blocky_actions.mp4")
    scene.render.filepath = mp4_path
    bpy.ops.render.render(animation=True)
    arm_obj.animation_data.action = items[0][1]
    bpy.data.actions.remove(show_act)
    print(f"[MP4 SAVED] {mp4_path} ({total_f} frames @ 30fps)")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # 1. Build EXACT 38-Bone Smooth-Blocky Rig from Single Source of Truth!
    spec = rig.build_bone_spec()
    mesh_obj = rig.build_smooth_blocky_mesh(spec)
    arm_obj = rig.build_armature(spec)
    rig_audit = rig.assign_smooth_weights(mesh_obj, arm_obj, spec)

    # 2. Also include ALL 6 Locomotion clips so `smooth_blocky_full.glb` carries all 13 animations!
    loco_acts = [
        rig.build_idle_action(arm_obj, spec),
        rig.build_idle_egoist_action(arm_obj, spec),
        rig.build_walk_action(arm_obj, spec),
        rig.build_run_action(arm_obj, spec),
        rig.build_run_flowdash_action(arm_obj, spec),
        rig.build_run_dribble_action(arm_obj, spec),
    ]

    # 3. Build ALL 7 Blue Lock Action Clips!
    act_power,  n_power,  bf_power  = build_shot_power_kick(arm_obj, spec)
    act_low,    n_low,    bf_low    = build_shot_low_drive(arm_obj, spec)
    act_mid,    n_mid,    bf_mid    = build_shot_mid_volley(arm_obj, spec)
    act_bike,   n_bike,   bf_bike   = build_shot_high_bicycle_360(arm_obj, spec)
    act_curve,  n_curve,  bf_curve  = build_shot_curve_shot(arm_obj, spec)
    act_cut,    n_cut,    bf_cut    = build_skill_dribble_cut(arm_obj, spec)
    act_slide,  n_slide,  bf_slide  = build_skill_slide_tackle(arm_obj, spec)

    action_specs = [
        ("Shot_PowerKick",      act_power, n_power, bf_power, [1, 11, 16, 22, 30, 38], "qa_act_power_kick.png",   11.6, 2.8,  1.20, 2.40),
        ("Shot_LowDrive",       act_low,   n_low,   bf_low,   [1,  9, 14, 20, 27, 34], "qa_act_low_drive.png",    11.4, 2.5,  1.10, 2.35),
        ("Shot_MidVolley",      act_mid,   n_mid,   bf_mid,   [1, 10, 15, 21, 28, 34], "qa_act_mid_volley.png",   11.8, 2.8,  0.85, 2.40),
        ("Shot_HighBicycle360", act_bike,  n_bike,  bf_bike,  [6, 12, 19, 25, 31, 38], "qa_act_bicycle_360.png",  13.8, 3.6,  1.35, 0.55),
        ("Shot_CurveShot",      act_curve, n_curve, bf_curve, [1, 11, 16, 23, 31, 38], "qa_act_curve_shot.png",   11.8, 2.7,  0.75, 2.30),
        ("Skill_DribbleCut",    act_cut,   n_cut,   bf_cut,   [1,  8, 13, 15, 21, 26], "qa_act_dribble_cut.png",  11.6, 2.5,  0.50, 2.25),
        ("Skill_SlideTackle",   act_slide, n_slide, bf_slide, [1,  8, 16, 24, 33, 40], "qa_act_slide_tackle.png", 12.2, 2.0,  1.30, 2.45),
    ]

    for a in loco_acts:
        a.use_fake_user = True
        enforce_quaternion_continuity(a)

    audit: Dict[str, object] = {"rig": rig_audit, "total_clips": len(loco_acts) + len(action_specs), "actions": {}}
    scene, cam_obj = rig.setup_studio_scene()
    for name, act, n_fr, *_ in action_specs:
        act.use_fake_user = True
        flips = enforce_quaternion_continuity(act)
        clr = audit_action_clearance(scene, arm_obj, mesh_obj, act, n_fr)
        clr["quat_flips_smoothed"] = flips
        audit["actions"][name] = clr  # type: ignore[index]

    with open(ACTIONS_AUDIT_OUT, "w", encoding="utf-8") as fp:
        json.dump(audit, fp, indent=2)
    print("[ACTIONS AUDIT]", json.dumps(audit))

    # 4. Export Clean Unified GLB (38-bone rig + ALL 13 clips, NO preview football!)
    arm_obj.animation_data.action = loco_acts[0]
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.export_scene.gltf(
        filepath=FULL_GLB_OUT,
        export_format="GLB",
        use_selection=True,
        export_animations=True,
        export_skins=True,
        export_yup=True,
    )
    print(f"[GLB SAVED] {FULL_GLB_OUT}")

    # 5. Add Preview Football & Render ALL 7 Multi-Angle QA Contact Sheets + Showcase MP4!
    ball_obj = create_preview_football()
    mp4_items = []
    for name, act, n_fr, bfn, qframes, png_name, cdist, ctgtz, a0, a1 in action_specs:
        out_png = os.path.join(OUT_DIR, png_name)
        render_action_sheet_with_ball(scene, cam_obj, arm_obj, ball_obj, act, bfn, qframes, out_png, cam_dist=cdist, cam_tgt_z=ctgtz)
        print(f"[QA] {png_name}")
        mp4_items.append((name, act, n_fr, bfn, a0, a1, cdist + 0.6, ctgtz))

    render_actions_showcase_mp4(scene, cam_obj, arm_obj, ball_obj, mp4_items)

    # Cleanup tmp frames
    tmp = os.path.join(OUT_DIR, "_tmp_act")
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

    bpy.ops.wm.save_as_mainfile(filepath=ACTIONS_BLEND_OUT)
    print(f"[BLEND SAVED] {ACTIONS_BLEND_OUT}")


if __name__ == "__main__":
    main()
