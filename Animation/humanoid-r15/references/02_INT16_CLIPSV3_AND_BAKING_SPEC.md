# int16 `ClipsV3` Binary Format & Blender 5.x Baking Specification

This document specifies the compact `int16`-quantized `ClipsV3` format used to ship 20–100+ humanoid animations from Blender 5.2+ directly into Roblox Luau with **zero Roblox Asset-ID upload delays** and **zero per-frame table allocations**.

---

## 1. Binary Layout (`6 + J × 8` Bytes / Frame)

For a humanoid rig with `J` baked bones (e.g. `J = 21` core body/limb bones from a 38-bone Blender rig):

- **Header:** Stored in the Luau `ModuleScript` dictionary per clip:
  ```luau
  return {
      PosScale = 2048,    -- 0.00049 stud precision (±16 studs range)
      QuatScale = 32767,  -- 0.0017° angular precision
      Bones = { "Pelvis", "Spine", "Chest", "Neck", "Head", ... }, -- ordered list of J bones
      Clips = {
          Run_Sprint = {
              fps = 30,
              frames = 17,
              duration = 0.5333,
              loop = true,
              data = "<BASE64_INT16_BUFFER>",
          },
      },
  }
  ```
- **Per-Frame Stride (`6 + J * 8` bytes, little-endian signed `int16`):**
  1. **Pelvis Offset (`6 bytes`):** `px, py, pz` (`3 × int16`), scaled by `PosScale = 2048` (Roblox coordinates: `X_r = X_b, Y_r = Z_b, Z_r = -Y_b`).
  2. **Bone Quaternions (`J × 8 bytes`):** For each bone `j = 0..J-1`, `qx, qy, qz, qw` (`4 × int16`), scaled by `QuatScale = 32767` (normalized unit quaternion in Roblox basis).
- **Size Efficiency:** `~65%` smaller than `float32`, decodable once at startup via `EncodingService:Base64Decode(buffer.fromstring(b64))` into a flat Luau `buffer` and read via `buffer.readi16` inside `--!native` loops.

---

## 2. Mandatory Blender Baking Math

1. **Pure 3×3 Rest Rotation Only (Zero Pivot Corruption):**
   - Never use full `bone.matrix_local` (which includes `head_local` translation) when conjugating a pose bone's local transform into world/root delta space!
   - Always extract pure 3×3 rotation:
     ```python
     r4 = bone.matrix_local.to_3x3().to_4x4()
     delta = r4 @ pb.matrix_basis @ r4.inverted()
     ```
   - Including `head_local` causes phantom orbiting translations whenever a limb rotates.
2. **Quaternion Hemisphere Continuity:**
   - Before quantizing frame `t`, check dot product against frame `t - 1`:
     ```python
     if prev_q is not None and q.dot(prev_q) < 0.0:
         q = -q
     ```
   - Prevents sudden `360°` SLERP flips between consecutive frames.
3. **Loop Closure Gate (Cyclic Locomotion):**
   - Every looping clip (`Idle_*`, `Walk_*`, `Run_*`, `Dribble_*`) MUST satisfy `frame[0] == frame[N-1]` within `< 2e-3` position/rotation delta so seamless playback has zero hitch.

---

## 3. Blender 5.x Action Slots & Headless MP4 Preview

- **Layered Action Slots (`Channelbags`):** In Blender 5.0+, `Action.fcurves` lives inside `action.layers[0].strips[0].channelbag(slot)`. See [`../scripts/blender/export_smooth_blocky_roblox.py`](../scripts/blender/export_smooth_blocky_roblox.py) for the verified Blender 5.2 extraction loop.
- **Headless MP4 Previews in Blender 5.2+:**
  - `file_format = "FFMPEG"` was removed; set `scene.render.image_settings.media_type = "VIDEO"`.
  - Empty `sequence_editor.strips` is falsy; check `hasattr(seq_ed, "strips")` rather than `seq_ed.strips or seq_ed.sequences`.
