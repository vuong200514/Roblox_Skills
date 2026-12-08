"""
GOALBREAK — Smooth-Blocky 38-Bone Roblox Export & 21-Clip ClipsV3 Baker
========================================================================
Single-command headless Blender pipeline that:
  1. Builds the verified 38-bone Smooth-Blocky rig from `build_smooth_blocky_rig.py`.
  2. Collapses the 10 stylized materials into ONE single PBR UV-palette material (1 draw call,
     1 single MeshPart with all 38 Bones directly inside!) and exports `smooth_blocky_roblox.glb`
     (mesh + skin only, zero animation bloat -> fast clean Open Cloud import!).
  3. Also generates Blue / Red / GK Gold team palette albedo PNGs for instant jersey swaps.
  4. Bakes ALL 21 verified 30-FPS animations (6 Loco + 7 Core Actions + 8 Wave 3) across ALL 37
     animated bones using exact Blender -> Roblox conjugation (`C_B2R @ R_bld @ M_b @ R_bld^-1 @ C_B2R^-1`)
     into 3 ultra-compact int16-quantized Base64 Luau ModuleScripts:
       - src/shared/Animations/SmoothBlockyLocoClips.luau   (6 clips)
       - src/shared/Animations/SmoothBlockyActionClips.luau (7 clips)
       - src/shared/Animations/SmoothBlockyWave3Clips.luau  (8 clips)

Run headless via Blender 5.2 LTS:
  D:\\Blender\\blender.exe -b --factory-startup --python d:\\GoalBreak\\scripts\\blender\\export_smooth_blocky_roblox.py
"""
from __future__ import annotations

import base64
import json
import math
import os
import struct
import sys
from typing import Dict, List, Sequence, Tuple

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import build_smooth_blocky_rig as rig
import build_smooth_blocky_actions as act_mod
import build_smooth_blocky_wave3 as w3_mod

ROOT_DIR = rig.ROOT_DIR
OUT_DIR = rig.OUT_DIR
ANIM_LUAU_DIR = os.path.join(ROOT_DIR, "src", "shared", "Animations")

ROBLOX_GLB_OUT = os.path.join(OUT_DIR, "smooth_blocky_roblox.glb")
EXPORT_AUDIT_OUT = os.path.join(OUT_DIR, "roblox_export_audit.json")

# Exact Blender (X Right, Y Forward, Z Up) -> Roblox (X Right, Y Up, -Z Forward) basis matrix
C_B2R = Matrix((
    (1.0,  0.0,  0.0, 0.0),
    (0.0,  0.0,  1.0, 0.0),
    (0.0, -1.0,  0.0, 0.0),
    (0.0,  0.0,  0.0, 1.0),
))
C_B2R_INV = C_B2R.inverted()

POS_SCALE = 2048.0   # int16 range +-15.999 studs, precision 0.00049 studs
QUAT_SCALE = 32767.0 # int16 range +-1.0, precision 0.0017 deg

# 10 stylized materials matching build_smooth_blocky_rig.py indices 0..9:
# 0:Skin, 1:JerseyBlue, 2:TrimNavy, 3:WhiteSock, 4:VoltAccent,
# 5:WhiteNum, 6:BootBlack, 7:BootL_Orange, 8:BootR_Lime, 9:VisorCyan
TEAM_PALETTES: Dict[str, List[Tuple[str, float, float]]] = {
    "Blue": [
        ("#F2BE94", 0.56, 0.00),  # 0: Skin
        ("#1454DF", 0.46, 0.02),  # 1: Blue Lock Cobalt Jersey
        ("#0E1A33", 0.54, 0.02),  # 2: Trim Navy Shorts/Collar
        ("#F3F6FA", 0.50, 0.00),  # 3: White Pro Socks
        ("#0AD9FF", 0.25, 0.10),  # 4: Electric Cyan Accent
        ("#FFFFFF", 0.44, 0.00),  # 5: White Back Stripe
        ("#141720", 0.34, 0.08),  # 6: Boot Black
        ("#FF6E1A", 0.28, 0.12),  # 7: Left Cleat Sole Orange
        ("#22EE7A", 0.28, 0.12),  # 8: Right Cleat Sole Lime
        ("#35EAFF", 0.16, 0.10),  # 9: Glowing Visor Cyan
    ],
    "Red": [
        ("#F2BE94", 0.56, 0.00),  # 0: Skin
        ("#DC2626", 0.46, 0.02),  # 1: Crimson Striker Jersey
        ("#1E1218", 0.54, 0.02),  # 2: Charcoal Shorts/Collar
        ("#F8FAFC", 0.50, 0.00),  # 3: White Socks
        ("#FF8A1F", 0.25, 0.10),  # 4: Solar Orange Accent
        ("#FFFFFF", 0.44, 0.00),  # 5: White Back Stripe
        ("#141720", 0.34, 0.08),  # 6: Boot Black
        ("#FF6E1A", 0.28, 0.12),  # 7: Left Cleat Sole
        ("#FACC15", 0.28, 0.12),  # 8: Right Cleat Sole
        ("#FF6B2B", 0.16, 0.10),  # 9: Visor Flame Orange
    ],
    "GKGold": [
        ("#F2BE94", 0.56, 0.00),  # 0: Skin
        ("#EAB308", 0.44, 0.04),  # 1: Gagamaru Beast Gold GK Jersey
        ("#11141C", 0.52, 0.02),  # 2: Jet Black Shorts/Sleeves
        ("#F3F6FA", 0.50, 0.00),  # 3: White Socks
        ("#38BDF8", 0.24, 0.10),  # 4: Electric Ice Accent
        ("#11141C", 0.44, 0.00),  # 5: Dark Back Stripe
        ("#141720", 0.34, 0.08),  # 6: Boot Black
        ("#FACC15", 0.28, 0.12),  # 7: Left Sole Gold
        ("#22EE7A", 0.28, 0.12),  # 8: Right Sole Lime
        ("#FDE047", 0.16, 0.10),  # 9: Visor Beast Gold
    ],
}


def hex_to_srgb_rgba(hex_color: str) -> Tuple[float, float, float, float]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, 1.0)


def create_palette_image(
    name: str,
    palette: Sequence[Tuple[str, float, float]],
    mode: str,
    save_path: str,
) -> bpy.types.Image:
    """Create a 1024x128 16-slot palette strip (each slot 64x128) with crisp padding and zero bleed."""
    w, h = 1024, 128
    img = bpy.data.images.new(name=name, width=w, height=h, alpha=(mode == "albedo"))
    if mode != "albedo":
        img.colorspace_settings.name = "Non-Color"
    pixels = [0.0] * (w * h * 4)
    slot_w = w // 16  # 64px per material slot (10 used, 6 spare)

    for idx in range(16):
        hex_c, rough, metal = palette[idx] if idx < len(palette) else palette[0]
        if mode == "albedo":
            r, g, b, a = hex_to_srgb_rgba(hex_c)
        elif mode == "orm":
            # glTF metallicRoughnessTexture: G = Roughness, B = Metallic, R = 1.0 (AO)
            r, g, b, a = (1.0, rough, metal, 1.0)
        else:
            r, g, b, a = (rough, rough, rough, 1.0)

        x0 = idx * slot_w
        x1 = x0 + slot_w
        for y in range(h):
            row_off = y * w * 4
            for x in range(x0, x1):
                o = row_off + x * 4
                pixels[o] = r
                pixels[o + 1] = g
                pixels[o + 2] = b
                pixels[o + 3] = a

    img.pixels.foreach_set(pixels)
    img.filepath_raw = save_path
    img.file_format = "PNG"
    img.save()
    img.pack()
    return img


def collapse_to_single_pbr_uv_atlas(mesh_obj: bpy.types.Object) -> None:
    """Assign each face UV to the exact safe center of its material palette tile & collapse to 1 material!"""
    # Generate Blue (primary embedded), Red, and GKGold albedo textures + shared ORM map
    albedo_blue_path = os.path.join(OUT_DIR, "SmoothBlocky_Albedo_Blue.png")
    albedo_red_path = os.path.join(OUT_DIR, "SmoothBlocky_Albedo_Red.png")
    albedo_gk_path = os.path.join(OUT_DIR, "SmoothBlocky_Albedo_GKGold.png")
    orm_path = os.path.join(OUT_DIR, "SmoothBlocky_ORM.png")

    img_blue = create_palette_image("SmoothBlocky_Albedo_Blue", TEAM_PALETTES["Blue"], "albedo", albedo_blue_path)
    create_palette_image("SmoothBlocky_Albedo_Red", TEAM_PALETTES["Red"], "albedo", albedo_red_path)
    create_palette_image("SmoothBlocky_Albedo_GKGold", TEAM_PALETTES["GKGold"], "albedo", albedo_gk_path)
    img_orm = create_palette_image("SmoothBlocky_ORM", TEAM_PALETTES["Blue"], "orm", orm_path)

    me = mesh_obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uv_layer = bm.loops.layers.uv.verify()

    for face in bm.faces:
        midx = max(0, min(15, face.material_index))
        u0 = (midx + 0.25) / 16.0
        u1 = (midx + 0.75) / 16.0
        v0, v1 = 0.25, 0.75
        n_loops = len(face.loops)
        for li, loop in enumerate(face.loops):
            ang = (li / max(1, n_loops)) * math.tau
            u = 0.5 * (u0 + u1) + 0.20 * (u1 - u0) * math.cos(ang)
            v = 0.5 * (v0 + v1) + 0.20 * (v1 - v0) * math.sin(ang)
            loop[uv_layer].uv = (u, v)
        face.material_index = 0

    bm.to_mesh(me)
    bm.free()

    # Build single clean glTF-compatible PBR material
    mat = bpy.data.materials.new("SmoothBlockyPBR")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out_node = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex_col = nt.nodes.new("ShaderNodeTexImage")
    tex_col.image = img_blue
    tex_col.interpolation = "Closest"

    tex_orm = nt.nodes.new("ShaderNodeTexImage")
    tex_orm.image = img_orm
    tex_orm.interpolation = "Closest"
    sep = nt.nodes.new("ShaderNodeSeparateColor")

    nt.links.new(tex_col.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex_orm.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    nt.links.new(bsdf.outputs["BSDF"], out_node.inputs["Surface"])

    me.materials.clear()
    me.materials.append(mat)


def clamp_i16(val: float) -> int:
    iv = int(round(val))
    return -32767 if iv < -32767 else (32767 if iv > 32767 else iv)


def bake_clip_int16_b64(
    scene: bpy.types.Scene,
    arm_obj: bpy.types.Object,
    act: bpy.types.Action,
    n_frames: int,
    ordered_joints: List[str],
    looped: bool,
) -> Tuple[str, int, float, float]:
    """Sample all 37 animated bones at 30 FPS -> exact Roblox root-space delta (int16 packed Base64)."""
    arm_obj.animation_data.action = act
    deps = bpy.context.evaluated_depsgraph_get()

    # Precompute pure 3x3 rest rotations (ZERO rest translation -> zero lever-arm distortion!)
    rest_rot4: Dict[str, Matrix] = {}
    rest_rot4_inv: Dict[str, Matrix] = {}
    for jn in ordered_joints:
        b = arm_obj.data.bones[jn]
        r4 = b.matrix_local.to_3x3().to_4x4()
        rest_rot4[jn] = r4
        rest_rot4_inv[jn] = r4.inverted()

    prev_quats: Dict[str, Quaternion] = {}
    raw = bytearray()
    max_pelvis_mag = 0.0

    # For cyclic clips, include closing frame (frame 1 .. n_frames+1) so f[0] == f[-1] seamlessly!
    frame_indices = list(range(1, n_frames + 2)) if looped else list(range(1, n_frames + 1))

    for fr in frame_indices:
        scene.frame_set(fr)
        deps.update()

        # 1. Pelvis root-space displacement in Roblox coordinates (3 x int16 = 6 bytes)
        pb_pelv = arm_obj.pose.bones["Pelvis"]
        m_pelv = rest_rot4["Pelvis"] @ pb_pelv.matrix_basis @ rest_rot4_inv["Pelvis"]
        mr_pelv = C_B2R @ m_pelv @ C_B2R_INV
        p_pos = mr_pelv.to_translation()
        max_pelvis_mag = max(max_pelvis_mag, p_pos.length)
        raw.extend(struct.pack(
            "<hhh",
            clamp_i16(p_pos.x * POS_SCALE),
            clamp_i16(p_pos.y * POS_SCALE),
            clamp_i16(p_pos.z * POS_SCALE),
        ))

        # 2. All 37 bone root-space rotations in Roblox coordinates (4 x int16 = 8 bytes each)
        for jn in ordered_joints:
            pb = arm_obj.pose.bones[jn]
            m_rot = rest_rot4[jn] @ pb.matrix_basis.to_3x3().to_4x4() @ rest_rot4_inv[jn]
            mr = C_B2R @ m_rot @ C_B2R_INV
            q = mr.to_quaternion()
            q.normalize()
            if jn in prev_quats:
                if q.dot(prev_quats[jn]) < 0.0:
                    q = -q
            elif q.w < 0.0:
                q = -q
            prev_quats[jn] = q.copy()
            raw.extend(struct.pack(
                "<hhhh",
                clamp_i16(q.x * QUAT_SCALE),
                clamp_i16(q.y * QUAT_SCALE),
                clamp_i16(q.z * QUAT_SCALE),
                clamp_i16(q.w * QUAT_SCALE),
            ))

    b64 = base64.b64encode(bytes(raw)).decode("ascii")
    duration = round((len(frame_indices) - 1) / 30.0, 4)
    return b64, len(frame_indices), duration, round(max_pelvis_mag, 4)


def write_luau_clip_pack(
    out_path: str,
    module_name: str,
    joints: List[str],
    entries: List[Tuple[str, str, int, float, bool]],
) -> int:
    """Write a clean --!strict Luau ModuleScript containing int16-packed Base64 Smooth-Blocky clips."""
    lines: List[str] = [
        "--!strict",
        f"-- Auto-generated by scripts/blender/export_smooth_blocky_roblox.py ({module_name})",
        "-- Format: int16 quantized 30-FPS Smooth-Blocky 38-Bone ClipsV3 (6B Pelvis pos + 37x8B bone quats/frame).",
        "",
        "local JOINTS: { string } = {",
    ]
    for j in joints:
        lines.append(f'\t"{j}",')
    lines.append("}")
    lines.append("")
    lines.append("return {")
    lines.append("\tJoints = JOINTS,")
    lines.append("\tPosScale = 2048,")
    lines.append("\tQuatScale = 32767,")
    lines.append("\tClips = {")
    for name, b64, count, dur, looped in entries:
        loop_str = "true" if looped else "false"
        lines.append(f"\t\t{name} = {{")
        lines.append(f"\t\t\tCount = {count},")
        lines.append(f"\t\t\tDuration = {dur},")
        lines.append(f"\t\t\tLooped = {loop_str},")
        lines.append(f'\t\t\tData = "{b64}",')
        lines.append("\t\t},")
    lines.append("\t},")
    lines.append("}")
    content = "\n".join(lines) + "\n"
    with open(out_path, "w", encoding="utf-8", newline="\n") as fp:
        fp.write(content)
    return len(content)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(ANIM_LUAU_DIR, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # 1. Build EXACT 38-bone Smooth-Blocky Rig
    spec = rig.build_bone_spec()
    mesh_obj = rig.build_smooth_blocky_mesh(spec)
    arm_obj = rig.build_armature(spec)
    rig_audit = rig.assign_smooth_weights(mesh_obj, arm_obj, spec)

    # 2. Collapse 10 materials -> 1 crisp UV-palette PBR material (1 MeshPart + 1 draw call in Roblox!)
    collapse_to_single_pbr_uv_atlas(mesh_obj)

    # 3. Export clean Rig-Only GLB (Zero animation bloat -> ultra-fast clean Roblox Open Cloud upload!)
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.export_scene.gltf(
        filepath=ROBLOX_GLB_OUT,
        export_format="GLB",
        use_selection=True,
        export_animations=False,
        export_skins=True,
        export_yup=True,
        export_materials="EXPORT",
    )
    glb_bytes = os.path.getsize(ROBLOX_GLB_OUT)
    print(f"[ROBLOX GLB SAVED] {ROBLOX_GLB_OUT} ({glb_bytes} bytes)")

    # 4. Build ALL 21 verified 30-FPS Animations on the exact same 38-bone armature!
    ordered_joints = [b.name for b in arm_obj.data.bones if b.name != "Root"]
    assert ordered_joints[0] == "Pelvis", f"Expected Pelvis first, got {ordered_joints[0]}"
    assert len(ordered_joints) == 37, f"Expected 37 animated bones, got {len(ordered_joints)}"

    loco_defs = [
        (rig.build_idle_action(arm_obj, spec),          72, True),
        (rig.build_idle_egoist_action(arm_obj, spec),   90, True),
        (rig.build_walk_action(arm_obj, spec),          30, True),
        (rig.build_run_action(arm_obj, spec),           16, True),
        (rig.build_run_flowdash_action(arm_obj, spec),  14, True),
        (rig.build_run_dribble_action(arm_obj, spec),   18, True),
    ]
    w2_defs = [
        (act_mod.build_shot_power_kick(arm_obj, spec),       False),
        (act_mod.build_shot_low_drive(arm_obj, spec),        False),
        (act_mod.build_shot_mid_volley(arm_obj, spec),       False),
        (act_mod.build_shot_high_bicycle_360(arm_obj, spec), False),
        (act_mod.build_shot_curve_shot(arm_obj, spec),       False),
        (act_mod.build_skill_dribble_cut(arm_obj, spec),     False),
        (act_mod.build_skill_slide_tackle(arm_obj, spec),    False),
    ]
    w3_defs = [
        (w3_mod.build_trap_nagi_chest(arm_obj, spec),       False),
        (w3_mod.build_trap_nagi_air_foot(arm_obj, spec),    False),
        (w3_mod.build_shot_jumping_header(arm_obj, spec),   False),
        (w3_mod.build_skill_heel_flick(arm_obj, spec),      False),
        (w3_mod.build_gk_dive_save(arm_obj, spec),          False),
        (w3_mod.build_gk_high_catch(arm_obj, spec),         False),
        (w3_mod.build_gk_acrobatic_save(arm_obj, spec),     False),
        (w3_mod.build_emote_flow_awakening(arm_obj, spec),  False),
    ]

    scene = bpy.context.scene
    scene.render.fps = 30

    audit: Dict[str, object] = {
        "rig": rig_audit,
        "roblox_glb_bytes": glb_bytes,
        "animated_bones": len(ordered_joints),
        "packs": {},
        "clips": {},
    }

    def bake_pack(
        pack_file: str,
        mod_name: str,
        items: List[Tuple[bpy.types.Action, int, bool]],
    ) -> None:
        entries = []
        for act, n_fr, looped in items:
            act_mod.enforce_quaternion_continuity(act)
            b64, count, dur, max_p = bake_clip_int16_b64(scene, arm_obj, act, n_fr, ordered_joints, looped)
            entries.append((act.name, b64, count, dur, looped))
            audit["clips"][act.name] = {  # type: ignore[index]
                "frames": count,
                "duration": dur,
                "looped": looped,
                "max_pelvis_delta": max_p,
                "b64_chars": len(b64),
            }
        out_p = os.path.join(ANIM_LUAU_DIR, pack_file)
        sz = write_luau_clip_pack(out_p, mod_name, ordered_joints, entries)
        audit["packs"][mod_name] = {"path": pack_file, "bytes": sz, "clips": len(entries)}  # type: ignore[index]
        print(f"[PACK SAVED] {pack_file} ({sz} bytes, {len(entries)} clips)")

    bake_pack("SmoothBlockyLocoClips.luau", "SmoothBlockyLocoClips", loco_defs)
    bake_pack(
        "SmoothBlockyActionClips.luau",
        "SmoothBlockyActionClips",
        [(res[0], res[1], lp) for res, lp in w2_defs],
    )
    bake_pack(
        "SmoothBlockyWave3Clips.luau",
        "SmoothBlockyWave3Clips",
        [(res[0], res[1], lp) for res, lp in w3_defs],
    )

    with open(EXPORT_AUDIT_OUT, "w", encoding="utf-8") as fp:
        json.dump(audit, fp, indent=2)
    print("[ROBLOX EXPORT AUDIT]", json.dumps(audit))


if __name__ == "__main__":
    main()
