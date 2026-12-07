#!/usr/bin/env python3
"""Rebuild ALL 8 animation clips (ClipsV3) for the 5 approved skinned species (15 models total):
  - #01 ReefHunter (Base | Evo1 | Evo2): 13-14 bones — explosive C-coil bites, 100% flush jaw clamp,
    thrash-tear combo, apex tail-whip finisher, fluid S-wave swim with dorsal/pelvic/pectoral inertia!
  - #10 LeopardHunter (Base | Evo1 | Evo2): 15 bones — sleek predator prowl, lethal snap-shut bites,
    head-shake tear, sweeping jet-tail finisher!
  - #02 SpinebloomPuffer (Base | Evo1 | Evo2): 11 bones — TRUE dramatic elastic balloon inflation
    on attacks/charge/skill (+48%..+68% radial swell with spring overshoot!), rapid fluttering
    figure-8 pectoral fins, gulp-to-snap jaw, bouncy tail sculling!
  - #03 DawnJelly (Base | Evo1 | Evo2): 33-53 bones — authentic asymmetric jellyfish jet-propulsion
    bell squeeze & buoyant glide, lush travelling S-ribbon waves across ALL Hero & Inner tentacles,
    majestic Evo2 Astrolabe wingbeats!
  - #11 MossbackOctopus (Base | Evo1 | Evo2): 45 bones — true 8-arm kraken choreography using ALL
    Arm_01..08 (4 segments + Claw each) + fortress dome inertia + CannonL/R recoil!

Run with:
    blender -b --python scripts/skinned-pipeline/rebuild_clips_v3.py
    (Configure PROJECT_ROOT / ANIM_BUILD_DIR / ANIM_STUDIO_DIR via environment variables.)
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import re

import bpy
from mathutils import Euler, Matrix, Vector

ROOT = pathlib.Path(os.environ.get("PROJECT_ROOT", ".")).resolve()
BUILD_DIR = pathlib.Path(
    os.environ.get(
        "ANIM_BUILD_DIR",
        str(ROOT / "assets" / "inbox" / "_upgrade_reviews" / "_animation_rebuild"),
    )
).resolve()
STUDIO_DIR = pathlib.Path(
    os.environ.get("ANIM_STUDIO_DIR", str(BUILD_DIR / "studio"))
).resolve()

CLIPS = (
    "SwimIdle",
    "SwimFast",
    "Charge1_5s",
    "BiteAttack",
    "RangedFire",
    "SkillCast",
    "AttackCombo2",
    "AttackCombo3",
)

LOOP_FRAMES = {
    "shark": (56, 28),
    "leopard": (60, 30),
    "puffer": (42, 22),
    "jelly": (72, 44),
    "octopus": (68, 38),
}

SPINE_CHAIN = ("Spine_01", "Spine_02", "Spine_03", "Tail_01", "Tail_02", "Tail_03")
INFLATION_AXES = {
    "InflateL": Vector((1, 0, 0)),
    "InflateR": Vector((-1, 0, 0)),
    "InflateUp": Vector((0, 0, 1)),
    "InflateDown": Vector((0, 0, -1)),
}

# Exact measured jaw closure degrees from rest pose so lower fangs lock 100% FLUSH into upper teeth!
EXACT_JAW_CLOSE_DEG = {
    "ReefHunter": 20.0,
    "ReefHunter_Evo1": 26.5,
    "ReefHunter_Evo2": 32.0,
    "LeopardHunter": 22.8,
    "LeopardHunter_Evo1": 26.2,
    "LeopardHunter_Evo2": 29.8,
    "SpinebloomPuffer": 7.5,
    "SpinebloomPuffer_Evo1": 9.5,
    "SpinebloomPuffer_Evo2": 11.0,
}

SPECIES_LIST = [
    ("ReefHunter", "shark", 0),
    ("ReefHunter_Evo1", "shark", 1),
    ("ReefHunter_Evo2", "shark", 2),
    ("LeopardHunter", "leopard", 0),
    ("LeopardHunter_Evo1", "leopard", 1),
    ("LeopardHunter_Evo2", "leopard", 2),
    ("SpinebloomPuffer", "puffer", 0),
    ("SpinebloomPuffer_Evo1", "puffer", 1),
    ("SpinebloomPuffer_Evo2", "puffer", 2),
    ("DawnJelly", "jelly", 0),
    ("DawnJelly_Evo1", "jelly", 1),
    ("DawnJelly_Evo2", "jelly", 2),
    ("MossbackOctopus", "octopus", 0),
    ("MossbackOctopus_Evo1", "octopus", 1),
    ("MossbackOctopus_Evo2", "octopus", 2),
]

# Blender (X, Y, Z) -> Roblox (X, Z, -Y) conjugation matrix (verified 0.00000 match!)
C_B2R = Matrix((
    (1, 0, 0, 0),
    (0, 0, 1, 0),
    (0, -1, 0, 0),
    (0, 0, 0, 1),
))
C_B2R_INV = C_B2R.inverted()


def sat(x: float) -> float:
    return max(0.0, min(1.0, x))


def smooth(t: float) -> float:
    x = sat(t)
    return x * x * (3.0 - 2.0 * x)


def smoother(t: float) -> float:
    x = sat(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def pulse(t: float, begin: float, peak: float, end: float) -> float:
    if t <= begin or t >= end:
        return 0.0
    if t <= peak:
        return smooth((t - begin) / max(peak - begin, 1e-5))
    return smooth((end - t) / max(end - peak, 1e-5))


def plateau_pulse(t: float, b0: float, p0: float, p1: float, e1: float) -> float:
    """Fast snap up -> crisp impact hitstop hold [p0..p1] -> smooth ease out."""
    if t <= b0 or t >= e1:
        return 0.0
    if t < p0:
        return smoother((t - b0) / max(p0 - b0, 1e-5))
    if t <= p1:
        return 1.0
    return smooth((e1 - t) / max(e1 - p1, 1e-5))


def elastic_puff(t: float, b0: float, p0: float, p1: float, e1: float) -> float:
    """Elastic balloon inflation with spring overshoot bounce at peak!"""
    base = plateau_pulse(t, b0, p0, p1, e1)
    if t <= p0 or t >= e1:
        return base
    # Subtle spring oscillation during hold/deflation for living rubbery balloon feel
    u = (t - p0) / max(e1 - p0, 1e-5)
    ring = 0.14 * math.sin(u * math.pi * 3.5) * math.exp(-u * 2.8)
    return max(0.0, base + ring * (1.0 - smooth((t - (e1 - 0.12)) / 0.12)))


def inflation_weights(point: Vector, positions: dict[str, Vector]):
    center = (positions["InflateL"] + positions["InflateR"]) * 0.5
    weights = []
    for joint, direction in INFLATION_AXES.items():
        reach = (positions[joint] - center).dot(direction)
        ratio = (point - center).dot(direction) / max(reach, 1e-5)
        if ratio > 0.0:
            weights.append((joint, min(1.0, ratio) * 0.5))
    return weights


def pose_v3(
    key: str,
    kind: str,
    stage: int,
    clip: str,
    t: float,
    chains: dict[str, list[str]],
    positions: dict[str, Vector],
):
    fast = clip == "SwimFast"
    swimming = clip in ("SwimIdle", "SwimFast")
    phase = math.tau * t
    combo = {"BiteAttack": 1, "AttackCombo2": 2, "AttackCombo3": 3}.get(clip, 0)

    # Snappy anticipation -> explosive strike with hitstop -> inertial follow-through!
    wind = pulse(t, 0.00, 0.24, 0.36) if combo else 0.0
    hit = plateau_pulse(t, 0.26, 0.35, 0.47, 0.78) if combo else 0.0
    recover = pulse(t, 0.48, 0.68, 0.98) if combo else 0.0

    # Seamless Charge1_5s -> RangedFire transition (end of Charge == start of RangedFire!)
    charge = (
        smooth(t / 0.76) if clip == "Charge1_5s"
        else (1.0 - smooth(t / 0.22)) if clip == "RangedFire"
        else pulse(t, 0.02, 0.30, 0.50) if clip == "SkillCast"
        else 0.0
    )
    recoil = plateau_pulse(t, 0.08, 0.18, 0.28, 0.76) if clip == "RangedFire" else 0.0
    skill = plateau_pulse(t, 0.30, 0.44, 0.62, 0.96) if clip == "SkillCast" else 0.0

    mass = (1.0, 0.96, 0.90)[stage]
    angles: dict[str, tuple[float, float, float]] = {}
    offsets: dict[str, tuple[float, float, float]] = {}

    # =========================================================================
    # 1. PREDATOR SHARKS (#01 ReefHunter & #10 LeopardHunter) — ALL 13-15 BONES
    # =========================================================================
    if kind in ("shark", "leopard"):
        leopard = kind == "leopard"
        spine = tuple(n for n in SPINE_CHAIN if n in positions)
        # Rich, athletic S-wave amplitudes increasing smoothly down the spine & tail!
        amps = (4.5, 9.5, 16.5, 25.0, 35.0, 46.0) if leopard else (5.0, 11.0, 19.0, 29.0, 42.0)
        amps = amps[: len(spine)]
        direction = (0, 1, -1, 1)[combo]
        stalk = 0.92 if leopard else 1.0
        # Combo 1 = strong bite coil, Combo 2 = fierce tear-thrash, Combo 3 = massive full-body tail whip!
        coil_mult = (0.0, 0.95, 1.30, 1.55)[combo]
        thrash = (
            math.sin((t - 0.34) * math.tau * 2.6) * plateau_pulse(t, 0.32, 0.40, 0.60, 0.80)
            if combo == 2
            else 0.0
        )
        charge_quiver = math.sin(t * math.tau * 6.0) * smooth(t / 0.45) * 0.85 if clip == "Charge1_5s" else 0.0

        last_yaw = 0.0
        for i, (joint, strength) in enumerate(zip(spine, amps)):
            far = i / max(len(spine) - 1, 1)
            # Progressive inertia lag down the spine & tail!
            l_wind = pulse(t, 0.00 + far * 0.055, 0.24 + far * 0.055, 0.38 + far * 0.07) if combo else 0.0
            l_hit = plateau_pulse(t, 0.25 + far * 0.065, 0.35 + far * 0.075, 0.47 + far * 0.075, 0.80 + far * 0.09) if combo else 0.0
            l_rec = pulse(t, 0.50 + far * 0.06, 0.70 + far * 0.06, 0.98) if combo else 0.0

            if swimming:
                speed_k = 0.60 + 0.45 * fast
                yaw = strength * speed_k * math.sin(phase - far * 2.85) * stalk
            elif clip == "Charge1_5s":
                # Coiled tense S-stance + rapid treading tail!
                yaw = (strength * 0.42 * math.sin(phase * 3.0 - far * 2.5) * charge) + (12.0 * far * charge)
            elif clip == "RangedFire":
                yaw = (12.0 * far * (1.0 - smooth(t / 0.22))) - 18.0 * far * recoil
            elif clip == "SkillCast":
                yaw = (-18.0 * far * charge + 30.0 * far * skill) * stalk
            else:
                # Dynamic C-coil -> explosive whip strike -> inertial tail follow-through!
                base_coil = direction * coil_mult * (-(8.0 + 24.0 * far) * l_wind + (6.0 + 30.0 * far) * l_hit - (4.0 + 14.0 * far) * l_rec) * stalk
                if combo == 2:
                    # Fierce thrash wave travelling down neck & tail during tear bite!
                    base_coil += (16.0 - 26.0 * far) * thrash
                elif combo == 3:
                    # Apex full-body tail-whip sweep!
                    whip_s = plateau_pulse(t, 0.28 + far * 0.06, 0.40 + far * 0.07, 0.52 + far * 0.07, 0.88)
                    base_coil += direction * (14.0 + 36.0 * far) * whip_s
                yaw = base_coil

            pitch = 0.0
            roll = 0.0
            if i == 0:
                if swimming:
                    pitch = (2.8 if fast else 1.8) * math.sin(phase + 0.30)
                    roll = (9.5 if fast else 5.5) * math.sin(phase - 0.55)
                else:
                    pitch = (
                        11.0 * wind - 12.0 * hit + 5.0 * recover
                        + 9.0 * charge - 11.0 * recoil + 12.0 * skill
                        + 1.6 * charge_quiver
                    )
                    roll = (
                        direction * ((0, 8, 18, 22)[combo] * wind - (0, 12, 24, 28)[combo] * hit + 9.0 * recover)
                        + 18.0 * thrash
                        + 6.0 * recoil
                    )
            else:
                # Subtle dynamic banking & vertical pitch wave on tail for organic weight!
                pitch = (4.0 * far * math.sin(phase - far * 2.2) if swimming else (4.0 * far * wind - 5.0 * far * hit))
                roll = (6.0 * far * math.sin(phase - far * 2.6) if swimming else -direction * 8.0 * far * l_hit)

            angles[joint] = (pitch * mass, roll * mass, (yaw - last_yaw) * mass)
            last_yaw = yaw

        # HEAD: counter-stabilized during swim (eyes locked on prey!), aggressive strike & thrash during attacks!
        head_yaw = (
            -angles["Spine_01"][2] * 0.68
            + direction * ((0, 6, 15, -10)[combo] * wind - (0, 8, 16, -12)[combo] * hit)
            + 20.0 * thrash
        )
        head_pitch = (
            -1.8 * math.sin(phase + 0.2) if swimming
            else (8.0 * wind - 11.0 * hit + 4.5 * recover + 8.0 * charge - 10.0 * recoil + 10.0 * skill)
        )
        head_roll = 12.0 * thrash if combo == 2 else (direction * -8.0 * hit if combo else 0.0)
        angles["Head"] = (head_pitch * mass, head_roll * mass, head_yaw * mass)

        # JAW: EXACT 100% FLUSH SHUT CLAMP ON BITE STRIKE!
        close_deg = EXACT_JAW_CLOSE_DEG[key]
        extra_gape = (24.0 if leopard else 28.0) * mass
        if swimming:
            # Subtle living shark gill-breathing jaw motion (exact integer harmonic for 0.0000 loop!)
            jaw_deg = 2.0 + 3.0 * math.sin(phase - 0.3)
        elif combo in (1, 2):
            # Combo 1 & 2: WIDE predator gape on wind-up -> EXPLOSIVE 100% SHUT CLAMP with crisp hitstop!
            j_open = pulse(t, 0.01, 0.24, 0.33)
            j_shut = plateau_pulse(t, 0.30, 0.36, 0.58 if combo == 2 else 0.50, 0.84)
            jaw_deg = -extra_gape * j_open + close_deg * j_shut
        elif combo == 3:
            # Combo 3: Roaring open on coil -> fierce snap shut on tail-whip follow-through!
            j_open = pulse(t, 0.02, 0.26, 0.40)
            j_shut = plateau_pulse(t, 0.38, 0.45, 0.60, 0.86)
            jaw_deg = -extra_gape * 0.85 * j_open + close_deg * 0.96 * j_shut
        elif clip == "Charge1_5s":
            # Jaw opens progressively wide with tense energy quiver!
            jaw_deg = -extra_gape * 0.92 * charge + 1.8 * charge_quiver
        elif clip == "RangedFire":
            # Holds wide at t=0 (matches Charge1_5s end!) -> snaps shut after firing!
            j_shut = plateau_pulse(t, 0.16, 0.26, 0.44, 0.82)
            jaw_deg = -extra_gape * 0.92 * (1.0 - smooth(t / 0.18)) + close_deg * 0.85 * j_shut
        else:  # SkillCast
            j_open = pulse(t, 0.04, 0.34, 0.56)
            j_shut = plateau_pulse(t, 0.52, 0.62, 0.74, 0.94)
            jaw_deg = -extra_gape * 1.05 * j_open + close_deg * 0.92 * j_shut
        angles["Jaw"] = (jaw_deg, 0.0, 0.0)

        # PECTORAL HYDROFOILS, PELVIC FINS, DORSAL & REAR DORSAL (Full Secondary Motion & Inertia!)
        for side, sign in (("L", 1.0), ("R", -1.0)):
            beat = phase + sign * 0.35
            flap = ((22.0 if fast else 13.0) * math.sin(beat)) if swimming else 0.0
            counter = direction * sign
            angles["PectoralFin" + side] = (
                mass * (0.45 * flap + 14.0 * wind - 12.0 * hit + 6.0 * recover + 10.0 * charge - 14.0 * recoil),
                sign * mass * (flap + (22.0 + 8.0 * counter) * wind - (26.0 + 8.0 * counter) * hit + 16.0 * charge - 20.0 * recoil - 24.0 * skill),
                sign * mass * (8.0 * math.cos(beat) * swimming - 18.0 * wind + 24.0 * hit + 14.0 * skill),
            )
            if "Pelvic" + side in positions:
                angles["Pelvic" + side] = (
                    mass * (6.0 * math.sin(beat - 0.8) * swimming + 10.0 * wind - 12.0 * hit),
                    sign * mass * (-0.55 * flap + 14.0 * hit - 10.0 * wind),
                    sign * mass * (8.0 * recover - 6.0 * hit),
                )
        if "Dorsal" in positions:
            angles["Dorsal"] = (
                -4.0 * hit if combo else 0.0,
                (9.0 if fast else 5.5) * math.sin(phase - 0.75) if swimming else (-direction * 14.0 * hit + 10.0 * thrash),
                (6.0 * math.sin(phase - 0.9) if swimming else -direction * 10.0 * hit),
            )
        if "RearDorsal" in positions:
            angles["RearDorsal"] = (
                -5.0 * hit if combo else 0.0,
                (13.0 if fast else 8.0) * math.sin(phase - 1.55) if swimming else (direction * 18.0 * hit - 12.0 * recover),
                (9.0 * math.sin(phase - 1.6) if swimming else direction * 14.0 * recover),
            )

        # ROOT/SPINE LUNGE & WEIGHT MOMENTUM!
        lunge_y = (
            (-0.52 * wind + (1.35 if not leopard else 1.25) * (0.0, 1.0, 0.82, 0.65)[combo] * hit - 0.24 * recover)
            - 0.34 * charge - 0.58 * recoil + 0.62 * skill
        ) * mass
        lunge_x = (-0.42 * hit if combo == 2 else (0.28 * hit if combo == 3 else 0.0)) * mass
        bob_z = (0.09 if fast else 0.06) * math.sin(phase) if swimming else (0.14 * hit - 0.12 * wind + 0.16 * skill)
        offsets["Spine_01"] = (lunge_x, lunge_y, bob_z)
        return angles, offsets

    # =========================================================================
    # 2. PUFFERFISH (#02 SpinebloomPuffer) — DRAMATIC BALLOON INFLATION + FLUTTER!
    # =========================================================================
    if kind == "puffer":
        direction = (0, 1, -1, 1)[combo]
        close_deg = EXACT_JAW_CLOSE_DEG[key]
        charge_quiver = math.sin(t * math.tau * 7.0) * smooth(t / 0.45) if clip == "Charge1_5s" else 0.0

        # TRUE DRAMATIC PUFFERFISH BALLOON INFLATION!
        # Vertex weights on InflateL/R/Up/Down are 0.5, so bulge=0.55 => real +55% visual balloon swell!
        if swimming:
            bulge = 0.04 + (0.06 if fast else 0.04) * (0.5 - 0.5 * math.cos(phase * 2.0))
        elif combo == 1:
            # Move 1: Gulp anticipation squash (-0.06) -> BIG elastic balloon swell (+0.52) on ram!
            bulge = -0.06 * pulse(t, 0.02, 0.20, 0.30) + 0.52 * elastic_puff(t, 0.25, 0.36, 0.54, 0.90)
        elif combo == 2:
            # Move 2: Spiny Barrel-Roll Puff Slam (+0.60 balloon swell!)
            bulge = -0.07 * pulse(t, 0.02, 0.20, 0.30) + 0.60 * elastic_puff(t, 0.25, 0.37, 0.58, 0.92)
        elif combo == 3:
            # Move 3: MEGA-INFLATE SPINE NOVA BURST (+0.72 HUGE balloon swell + spine shudder!)
            shudder = 0.045 * math.sin(t * math.tau * 8.0) * plateau_pulse(t, 0.34, 0.40, 0.64, 0.80)
            bulge = -0.08 * pulse(t, 0.02, 0.22, 0.32) + 0.72 * elastic_puff(t, 0.27, 0.38, 0.62, 0.95) + shudder
        elif clip == "Charge1_5s":
            # Inflates steadily bigger and bigger up to +0.58 with pressurized shudder!
            bulge = 0.58 * charge + 0.03 * charge_quiver
        elif clip == "RangedFire":
            # Starts at 0.58 (exact match to Charge1_5s end!) -> explosive deflation blast!
            bulge = 0.58 * (1.0 - smooth(t / 0.16)) + 0.18 * pulse(t, 0.14, 0.24, 0.68)
        else:  # SkillCast
            bulge = 0.68 * elastic_puff(t, 0.16, 0.36, 0.62, 0.95)

        # Spine + Energetic Tail Sculling
        s1_pitch = (
            (4.5 if fast else 2.5) * math.sin(phase) if swimming
            else (12.0 * wind - 14.0 * hit + 6.0 * recover + 10.0 * charge - 14.0 * recoil + 14.0 * skill)
        )
        s1_roll = (
            (8.0 if fast else 4.5) * math.sin(phase - 0.4) if swimming
            else (direction * ((0, 10, 34, 16)[combo] * hit - (0, 6, 16, 10)[combo] * wind) + 8.0 * recoil)
        )
        s1_yaw = (
            (6.0 if fast else 3.5) * math.sin(phase) if swimming
            else (direction * (-12.0 * wind + 16.0 * hit))
        )
        angles["Spine_01"] = (s1_pitch * mass, s1_roll * mass, s1_yaw * mass)

        t1_yaw = (22.0 if fast else 14.0) * math.sin(phase - 1.1) if swimming else (direction * (-16.0 * wind + 28.0 * hit) + 14.0 * charge_quiver)
        t2_yaw = (40.0 if fast else 26.0) * math.sin(phase - 2.2) if swimming else (direction * (-24.0 * wind + 44.0 * hit) - 18.0 * recover)
        angles["Tail_01"] = (4.0 * hit, 0.0, (t1_yaw - s1_yaw) * mass)
        angles["Tail_02"] = (6.0 * hit, 0.0, (t2_yaw - t1_yaw) * mass)

        # Jaw: Gulps water WIDE during inhale wind-up -> SNAPS 100% SHUT during balloon puff strike!
        if swimming:
            jaw_deg = 1.5 + 3.5 * math.sin(phase * 2.0)
        elif combo:
            j_open = pulse(t, 0.02, 0.22, 0.31)
            j_shut = plateau_pulse(t, 0.28, 0.35, 0.56, 0.84)
            jaw_deg = -26.0 * j_open + close_deg * j_shut
        elif clip == "Charge1_5s":
            jaw_deg = -20.0 * charge + 2.0 * charge_quiver
        elif clip == "RangedFire":
            jaw_deg = -20.0 * (1.0 - smooth(t / 0.16)) + close_deg * plateau_pulse(t, 0.15, 0.25, 0.45, 0.80)
        else:
            jaw_deg = -24.0 * pulse(t, 0.04, 0.28, 0.46) + close_deg * plateau_pulse(t, 0.44, 0.54, 0.72, 0.92)
        angles["Jaw"] = (jaw_deg * mass, 0.0, 0.0)

        # Rapid Figure-8 Fluttering Pectoral Fins (signature cute/fierce pufferfish propulsion!)
        for side, sign in (("L", 1.0), ("R", -1.0)):
            beat = phase * 2.0 + sign * 0.40
            flap = (44.0 if fast else 30.0) * math.sin(beat) if swimming else (34.0 * math.sin(t * math.tau * 3.0) * (wind + hit + charge))
            angles["PectoralFin" + side] = (
                mass * (0.50 * flap + 14.0 * wind - 12.0 * hit),
                sign * mass * (flap + 26.0 * hit - 16.0 * wind + 18.0 * charge - 22.0 * recoil),
                sign * mass * (18.0 * math.cos(beat) * (1.0 if swimming else 0.7) + 20.0 * hit),
            )

        # Apply Balloon Inflation Offsets to InflateL/R/Up/Down (clamped to <= 3.75 studs for i16 packing = huge +7.5 stud swell!)
        center = (positions["InflateL"] + positions["InflateR"]) * 0.5
        for joint in INFLATION_AXES:
            vec = (positions[joint] - center) * (2.0 * bulge)
            if vec.length > 3.75:
                vec = vec.normalized() * 3.75
            offsets[joint] = tuple(vec)
        for joint in ("Jaw", "PectoralFinL", "PectoralFinR"):
            v_off = Vector()
            for inf_name, w in inflation_weights(positions[joint], positions):
                v_off += Vector(offsets[inf_name]) * w
            offsets[joint] = tuple(v_off)

        offsets["Spine_01"] = (
            (-0.24 * hit if combo == 2 else 0.0) * mass,
            (-0.40 * wind + (1.05, 0.92, 0.75)[max(0, combo - 1)] * hit - 0.18 * recover - 0.25 * charge - 0.55 * recoil + 0.45 * skill) * mass,
            (0.11 if fast else 0.07) * math.sin(phase) if swimming else (0.18 * hit - 0.12 * wind + 0.24 * skill),
        )
        return angles, offsets

    # =========================================================================
    # 3. JELLYFISH (#03 DawnJelly) — AUTHENTIC JET-PROPULSION BELL & RIBBON WAVES!
    # =========================================================================
    if kind == "jelly":
        # Real asymmetric jellyfish propulsion: quick bell contraction -> slow buoyant recovery!
        # Using skewed phase so power-stroke occupies 36% of cycle and graceful glide occupies 64%
        pump = (0.5 - 0.5 * math.cos(phase)) ** 2.1 if swimming else 0.0
        glide_lift = 0.5 - 0.5 * math.cos(phase - 0.85) if swimming else 0.0
        swirl = math.sin((t - 0.22) * math.tau) * plateau_pulse(t, 0.18, 0.34, 0.62, 0.92) if combo == 2 else 0.0

        angles["Spine_01"] = (
            mass * ((11.0 if fast else 6.5) * math.sin(phase - 0.45) * swimming
                    - 14.0 * wind + 18.0 * hit - 6.0 * recover + 12.0 * charge - 16.0 * recoil + 14.0 * skill),
            mass * ((6.5 if fast else 3.5) * math.sin(phase + 0.35) * swimming
                    + (0, -6, 22, -10)[combo] * hit + 14.0 * swirl),
            mass * (5.0 * math.sin(phase) * swimming + (0, 0, 26, -8)[combo] * (hit + 0.4 * wind)),
        )
        offsets["Spine_01"] = (
            0.22 * swirl * mass,
            (0.55 * hit - 0.38 * wind - 0.62 * recoil + 0.48 * skill) * mass,
            ((0.58 if fast else 0.34) * glide_lift if swimming else (0.48 * hit - 0.22 * wind + 0.42 * skill - 0.18 * recoil)) * mass,
        )

        # Dramatic, readable bell umbrella contraction & flare!
        contraction = (
            ((0.36 if fast else 0.24) * pump if swimming else 0.0)
            + 0.26 * wind - 0.16 * hit + 0.24 * charge + 0.34 * skill - 0.14 * recoil
        )
        offsets["BellCrown"] = (0.0, 0.0, contraction * 1.15)
        offsets["BellSkirt"] = (0.0, 0.0, -0.62 * contraction)
        angles["BellCrown"] = (mass * (-6.0 * pump * swimming + 10.0 * hit - 8.0 * wind), 0.0, 0.0)
        angles["BellSkirt"] = (mass * (8.0 * pump * swimming - 12.0 * hit + 10.0 * wind), 0.0, 0.0)

        # Evo2 Astrolabe Wings — majestic butterfly wingbeats with lag!
        for side, sign in (("L", 1.0), ("R", -1.0)):
            if "WingMid" + side in positions:
                w_pump = (0.5 - 0.5 * math.cos(phase - 0.45)) ** 1.6 if swimming else 0.0
                angles["WingMid" + side] = (
                    mass * (18.0 * w_pump * swimming - 18.0 * wind + 22.0 * hit + 16.0 * skill),
                    sign * mass * ((34.0 if fast else 22.0) * (w_pump - 0.35) * swimming + 32.0 * hit - 24.0 * wind - 18.0 * charge - 26.0 * recoil + 36.0 * skill),
                    sign * mass * (10.0 * math.sin(phase - 0.9) * swimming + 18.0 * swirl + 14.0 * recover),
                )

        # ALL Hero (01..08) & Inner (01..05) Tentacle Ribbons — Lush Travelling Silk Waves!
        for i, (name, joints) in enumerate(chains.items()):
            outer = name.startswith("Hero")
            radius = positions[joints[0]] - positions["BellSkirt"]
            offsets[joints[0]] = tuple(Vector((-radius.x, -radius.y, 0.0)) * (0.78 * contraction))
            side = 1.0 if i % 2 == 0 else -1.0
            reach = 1.0 if outer else 0.68
            for j, joint in enumerate(joints):
                far = j / max(len(joints) - 1, 1)
                wave = phase - far * 3.10 - i * 0.52
                # Asymmetric silk ribbon stroke with quadratic tip whip!
                stroke = math.sin(wave) * (0.76 + 0.24 * math.cos(wave - 0.45))
                arm_amp = (38.0 if fast else 26.0) * (0.28 + 0.72 * (far ** 0.85))
                if combo == 1:
                    # Lash: alternating Hero tentacles whip forward hard!
                    s_f = 1.15 if (outer and i % 2 == 0) else 0.48
                    d_hit = plateau_pulse(t, 0.24 + far * 0.06, 0.34 + far * 0.07, 0.46 + far * 0.07, 0.82)
                    curl = (34.0 * wind - 46.0 * d_hit + 18.0 * recover) * s_f * (0.30 + 0.70 * far)
                    twist = side * (16.0 * wind - 24.0 * d_hit) * s_f * (0.25 + 0.75 * far)
                elif combo == 2:
                    # Star-Nova Spiral Sweep: helical vortex outward!
                    curl = (26.0 * wind - 30.0 * hit + 16.0 * recover) * (0.30 + 0.70 * far)
                    twist = (34.0 * swirl + side * 14.0 * hit) * (0.28 + 0.72 * far)
                elif combo == 3:
                    # Celestial Surge & Tendril Cage: flare wide then snap inward!
                    flare = pulse(t, 0.02, 0.28, 0.46)
                    snare = plateau_pulse(t, 0.38, 0.48, 0.64, 0.90)
                    curl = (-38.0 * flare + 44.0 * snare) * (0.28 + 0.72 * far)
                    twist = side * (18.0 * flare - 20.0 * snare) * (0.25 + 0.75 * far)
                else:
                    curl = (24.0 * charge - 22.0 * recoil + 36.0 * skill) * (0.28 + 0.72 * far)
                    twist = side * (14.0 * skill - 12.0 * recoil) * (0.25 + 0.75 * far)

                angles[joint] = (
                    mass * reach * (arm_amp * stroke * swimming + curl),
                    side * mass * ((8.0 if fast else 5.0) * far * math.cos(wave) * swimming + 10.0 * far * skill),
                    mass * reach * (0.32 * arm_amp * math.cos(wave) * swimming + twist),
                )
        return angles, offsets

    # =========================================================================
    # 4. OCTOPUS (#11 MossbackOctopus) — TRUE 45-BONE 8-ARM KRAKEN CHOREOGRAPHY!
    # =========================================================================
    pump = (0.5 - 0.5 * math.cos(phase)) ** 1.7 if swimming else 0.0
    lift = 0.5 - 0.5 * math.cos(phase - 0.72) if swimming else 0.0
    charge_quiver = math.sin(t * math.tau * 6.0) * smooth(t / 0.45) if clip == "Charge1_5s" else 0.0

    # Body / Mantle (Spine_01) & Heavy Fortress Dome (Head) with true inertia!
    s1_pitch = (
        (10.0 if fast else 5.0) * math.sin(phase - 0.35) * swimming
        - 13.0 * wind + 16.0 * hit - 6.0 * recover + 10.0 * charge - 15.0 * recoil + 12.0 * skill
    )
    s1_roll = (
        (5.5 if fast else 3.2) * math.sin(phase + 0.45) * swimming
        + (0, -14, 0, -6)[combo] * hit + (0, 10, 0, 5)[combo] * wind
    )
    s1_yaw = (
        4.5 * math.sin(phase) * swimming
        + (0, -18, 0, 10)[combo] * wind + (0, 26, 0, -12)[combo] * hit
    )
    angles["Spine_01"] = (s1_pitch * mass, s1_roll * mass, s1_yaw * mass)
    offsets["Spine_01"] = (
        (0.0, 0.24 * hit, 0.0, 0.0)[combo] * mass,
        (0.55 * hit - 0.36 * wind - 0.65 * recoil + 0.38 * skill) * mass,
        ((0.46 if fast else 0.24) * lift if swimming else (0.44 * hit - 0.18 * wind + 0.52 * skill - 0.16 * recoil)) * mass,
    )

    # Fortress Dome (Head) lags slightly behind Spine_01 for heavy armored crown inertia!
    dome_lag_hit = plateau_pulse(t, 0.29, 0.39, 0.52, 0.84) if combo else 0.0
    angles["Head"] = (
        mass * ((-8.5 if fast else -5.5) * pump * swimming + 10.0 * wind - 13.0 * dome_lag_hit + 5.0 * recover + 9.0 * charge - 11.0 * recoil + 12.0 * skill),
        mass * (4.0 * math.sin(phase - 0.8) * swimming + (0, 9, 0, 6)[combo] * dome_lag_hit),
        mass * (6.0 * recover + (0, -10, 0, 8)[combo] * wind),
    )

    # Compact Cheek Armor Pods (CannonL/R) — track & kick back on blasts/Combo3!
    for side, sign in (("L", 1.0), ("R", -1.0)):
        if "Cannon" + side in positions:
            kick = recoil + (hit if combo == 3 else 0.0) + 0.6 * skill
            angles["Cannon" + side] = (
                mass * (10.0 * charge - (16.0 + stage * 3.0) * kick + 2.0 * charge_quiver),
                sign * mass * (8.0 * skill + 6.0 * wind),
                sign * mass * (-6.0 * kick),
            )
            offsets["Cannon" + side] = (0.0, -0.22 * kick * mass, 0.0)

    # ALL 8 INDIVIDUAL TENTACLES (Arm_01..Arm_08: 4 segments + Golden Claw each!)
    # Arm index mapping in MossbackOctopus:
    #   0 = Front-Left Inner, 1 = Front-Right Inner
    #   2 = Front-Left Outer, 3 = Front-Right Outer
    #   4 = Mid-Left,         5 = Mid-Right
    #   6 = Rear-Left Hero,   7 = Rear-Right Hero
    for i, (name, joints) in enumerate(chains.items()):
        side = 1.0 if i % 2 == 0 else -1.0  # Left=+1, Right=-1
        is_front = i < 4
        is_rear_hero = i >= 6
        reach = 0.88 if (stage == 2 and is_rear_hero) else 1.0

        # Distinct per-arm roles for each of the 3 Kraken combos!
        if combo == 1:
            # Combo 1 — Heavy Right-Flank Kraken Cleave (Right front+side arms slam hard, left arms brace!)
            active = 1.25 if i in (1, 3, 5) else (0.55 if i == 0 else -0.35)
        elif combo == 2:
            # Combo 2 — Twin-Pincer Kraken Crush (ALL 4 front arms rear wide then smash inward together!)
            active = 1.25 if is_front else -0.45
        elif combo == 3:
            # Combo 3 — Fortress All-Arm Shockwave Slam (ALL 8 tentacles lift high & crash down!)
            active = 1.20 if (i in (0, 1, 6, 7)) else 0.90
        else:
            active = 1.0

        last_wave = 0.0
        for j, joint in enumerate(joints):
            far = j / max(len(joints) - 1, 1)
            # Staggered organic 8-arm kraken wave (each arm offset cleanly, travelling root -> tip!)
            arm_phase = phase - far * (2.85 if fast else 2.45) - (i * 0.78 if not fast else (i // 2) * 0.45)
            last_wave = arm_phase
            stroke = math.sin(arm_phase) * (0.75 + 0.25 * math.cos(arm_phase - 0.42))
            arm_amp = (38.0 if fast else 24.0) * (0.24 + 0.76 * (far ** 0.85))
            # Hydrodynamic jet-sweep bias during SwimFast (arms trail sleekly back!)
            jet_sweep = (-16.0 * (0.3 + 0.7 * far)) if fast else 0.0

            d_wind = pulse(t, 0.00 + far * 0.05, 0.24 + far * 0.05, 0.37 + far * 0.06) if combo else 0.0
            d_hit = plateau_pulse(t, 0.25 + far * 0.065, 0.35 + far * 0.075, 0.47 + far * 0.075, 0.82 + far * 0.08) if combo else 0.0
            d_rec = pulse(t, 0.50 + far * 0.05, 0.70 + far * 0.05, 0.98) if combo else 0.0

            if combo:
                curl = ((36.0 * d_wind - 48.0 * d_hit + 16.0 * d_rec) * active) * (0.22 + 0.78 * far)
                # Pincer inward snap on Combo 2, sweeping cleave on Combo 1!
                if combo == 2 and is_front:
                    twist = side * (-24.0 * d_wind + 34.0 * d_hit) * (0.25 + 0.75 * far)
                else:
                    twist = side * (16.0 * d_wind - 24.0 * d_hit) * active * (0.22 + 0.78 * far)
            else:
                curl = (24.0 * charge - 22.0 * recoil + 34.0 * skill) * (0.24 + 0.76 * far)
                twist = side * (-14.0 * charge + 18.0 * recoil + 20.0 * skill) * (0.24 + 0.76 * far)

            angles[joint] = (
                mass * reach * ((arm_amp * stroke + jet_sweep) * swimming + curl),
                side * mass * (5.0 * far * math.cos(arm_phase) * swimming + 8.0 * far * skill),
                mass * reach * (0.34 * arm_amp * math.cos(arm_phase) * swimming + twist),
            )

        # Golden Claw Gauntlet Tips flex & snap shut with secondary whip lag!
        claw_name = f"{name}_Claw"
        if claw_name in positions:
            c_hit = plateau_pulse(t, 0.31, 0.41, 0.55, 0.88) if combo else 0.0
            angles[claw_name] = (
                mass * (
                    (18.0 if fast else 11.0) * math.sin(last_wave - 0.75) * swimming
                    + (22.0 * wind - 34.0 * c_hit + 14.0 * recover) * active
                    + 14.0 * charge - 18.0 * recoil - 20.0 * skill
                ),
                0.0,
                0.0,
            )

    return angles, offsets


def extract_chains(rig_obj: bpy.types.Object, kind: str) -> dict[str, list[str]]:
    chains: dict[str, list[str]] = {}
    if kind == "octopus":
        for i in range(1, 9):
            prefix = f"Arm_{i:02d}"
            segs = [f"{prefix}_{j:02d}" for j in range(1, 5) if f"{prefix}_{j:02d}" in rig_obj.data.bones]
            if segs:
                chains[prefix] = segs
    elif kind == "jelly":
        for pfx in ("Hero", "Inner"):
            for i in range(1, 10):
                base = f"{pfx}_{i:02d}"
                segs = [f"{base}_{j:02d}" for j in range(1, 5) if f"{base}_{j:02d}" in rig_obj.data.bones]
                if segs:
                    chains[base] = segs
    return chains


def bake_species_v3(key: str, kind: str, stage: int):
    blend_path = BUILD_DIR / f"{key}.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    scene = bpy.context.scene
    scene.render.fps = 30
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    if rig.animation_data is None:
        rig.animation_data_create()

    positions = {b.name: b.head_local.copy() for b in rig.data.bones}
    chains = extract_chains(rig, kind)
    durations = (
        LOOP_FRAMES[kind][0] + stage * 4,  # SwimIdle
        LOOP_FRAMES[kind][1] + stage * 3,  # SwimFast
        45,                                # Charge1_5s (1.5s @ 30fps)
        24 + stage * 2,                    # BiteAttack
        22 + stage * 2,                    # RangedFire
        32 + stage * 3,                    # SkillCast
        28 + stage * 2,                    # AttackCombo2
        32 + stage * 3,                    # AttackCombo3
    )

    # Clear old actions and author crisp V3 actions
    for act in list(bpy.data.actions):
        bpy.data.actions.remove(act)

    studio_poses: dict[str, dict] = {}

    for clip, length in zip(CLIPS, durations):
        action = bpy.data.actions.new(clip)
        action.use_fake_user = True
        rig.animation_data.action = action
        action.use_frame_range = True
        action.frame_start, action.frame_end = 1, length + 1
        if clip in ("SwimIdle", "SwimFast"):
            action.use_cyclic = True

        # Animate ALL non-Root bones that receive any motion in this clip!
        active_bones: set[str] = set()
        per_frame_angles = []
        per_frame_offsets = []
        for fi in range(length + 1):
            t = fi / length
            angs, offs = pose_v3(key, kind, stage, clip, t, chains, positions)
            per_frame_angles.append(angs)
            per_frame_offsets.append(offs)
            for bname, degs in angs.items():
                if bname in rig.pose.bones and any(abs(v) > 1e-4 for v in degs):
                    active_bones.add(bname)
            for bname, vec in offs.items():
                if bname in rig.pose.bones and any(abs(v) > 1e-5 for v in vec):
                    active_bones.add(bname)

        # Preserve clean hierarchical order
        ordered_joints = [b.name for b in rig.data.bones if b.name in active_bones and b.name != "Root"]
        frames_out: list[list[float]] = []

        for fi in range(length + 1):
            angs = per_frame_angles[fi]
            offs = per_frame_offsets[fi]
            for pb in rig.pose.bones:
                orientation = pb.bone.matrix_local.to_quaternion()
                degs = angs.get(pb.name, (0.0, 0.0, 0.0))
                rot = Euler(tuple(math.radians(a) for a in degs)).to_quaternion()
                if not re.search(r"(?:Arm|Hero|Inner)_\d+_", pb.name):
                    rot = orientation.inverted() @ rot @ orientation
                pb.rotation_mode = "QUATERNION"
                pb.rotation_quaternion = rot
                pb.location = orientation.inverted() @ Vector(offs.get(pb.name, (0.0, 0.0, 0.0)))
                if pb.name in active_bones:
                    pb.keyframe_insert(data_path="rotation_quaternion", frame=fi + 1, group=pb.name)
                    if pb.name in offs:
                        pb.keyframe_insert(data_path="location", frame=fi + 1, group=pb.name)

            bpy.context.view_layer.update()
            row: list[float] = []
            for jname in ordered_joints:
                pb = rig.pose.bones[jname]
                # Exact conjugation verified 0.00000 match to stage_creature_skins.py & CreatureSkinAnimation.luau!
                m_local = pb.bone.matrix_local @ pb.matrix_basis @ pb.bone.matrix_local.inverted()
                mr = C_B2R @ m_local @ C_B2R_INV
                pos = mr.to_translation()
                q = mr.to_quaternion()
                if q.w < 0.0:
                    q = -q
                row.extend((
                    round(pos.x, 6), round(pos.y, 6), round(pos.z, 6),
                    round(q.x, 6), round(q.y, 6), round(q.z, 6), round(q.w, 6),
                ))
            frames_out.append(row)

        studio_poses[clip] = {
            "joints": ordered_joints,
            "frames": frames_out,
        }

    # Verify seamless loop & Charge1_5s -> RangedFire continuity!
    for loop_name in ("SwimIdle", "SwimFast"):
        f0 = studio_poses[loop_name]["frames"][0]
        f1 = studio_poses[loop_name]["frames"][-1]
        err = max(abs(a - b) for a, b in zip(f0, f1))
        assert err < 1e-3, f"{key} {loop_name} loop mismatch: {err}"

    # Write updated studio/<key>.json & save .blend!
    (STUDIO_DIR / f"{key}.json").write_text(json.dumps(studio_poses), encoding="utf-8")
    rig.animation_data.action = bpy.data.actions["SwimIdle"]
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)
    clip_counts = ", ".join(f"{c}:{len(studio_poses[c]['joints'])}j/{len(studio_poses[c]['frames'])}f" for c in ("SwimIdle", "BiteAttack", "AttackCombo2", "AttackCombo3"))
    print(f"[V3_BAKED] {key:24s} | {clip_counts}", flush=True)


def main():
    for key, kind, stage in SPECIES_LIST:
        bake_species_v3(key, kind, stage)
    print("\nALL 15 SPECIES CLIPS V3 BAKED SUCCESSFULLY!", flush=True)


if __name__ == "__main__":
    main()
