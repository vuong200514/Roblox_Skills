# 02 — 30-FPS Animation Authoring, 4-Phase Combat Feel & `ClipsV3` Specification

> **Goal:** Author crisp, readable, weighty animations in Blender (`4.x` / `5.x`) and deliver them cleanly into Roblox via either **Custom 30-FPS `ClipsV3` Native Buffers (`120 FPS` interpolated)** OR **Standard Roblox `Animator` / `KeyframeSequence` / R15 `AnimationConstraint`**.

---

## 1. The Standard 8-Clip Action Roster (`ClipsV3`)

Every combat-capable character/creature exports **8 distinct clips** at **30 FPS** (stored compactly as base64 Float32 quaternion/Euler buffers or Roblox `KeyframeSequence`s):

| # | Clip Name | Cyclic? | Typical Duration | Purpose & Anatomical Requirements |
| :-: | :--- | :-: | :-: | :--- |
| 1 | `SwimIdle` / `Idle` | **YES** | `2.0s–2.6s` | Breathing/buoyancy sway; subtle fin/tail travelling S-wave (`~1.15` wavelengths snout-to-fluke); living weight without jitter. |
| 2 | `SwimFast` / `Run` | **YES** | `0.85s–1.25s` | High-energy propulsion: deep sinusoidal spine/tail whip, cetacean dorso-ventral fluke drive, figure-8 wing feathering, medusa bell pump + tentacle drag lag, or tripod leg gait. |
| 3 | `Charge1_5s` | No (Hold) | `1.50s` | Escalating anticipation tension from `0.0s -> 1.5s`: coil spine, widen jaws/mandibles, draw back weapon limbs, add high-frequency muscular tremor above `75%` charge. |
| 4 | `BiteAttack` (`Combo1`) | No | `0.48s–0.58s` | Primary signature strike (e.g. lunging jaw snap, forward pincer clamp, beak crunch). Distinct silhouette #1. |
| 5 | `AttackCombo2` | No | `0.52s–0.64s` | Secondary sweeping strike (e.g. pectoral flipper sweep, opposing scythe slash, tail whip cross). Distinct silhouette #2. |
| 6 | `AttackCombo3` | No | `0.62s–0.76s` | Heavy finisher (e.g. twin-claw guillotine slam, spinning breach bite, shield bash / spear thrust). Distinct silhouette #3. |
| 7 | `RangedFire` | No | `0.55s–0.70s` | Aiming brace + sharp muzzle/cannon/jaw recoil kickback + damped recovery settle. |
| 8 | `SkillCast` | No | `0.85s–1.40s` | Signature ultimate pose (roar/rear-up/orbit-spin/volley brace) synchronized to multi-stage skill VFX. |

> **Procedural Overlays (Layered cleanly on top of base clips at runtime):**
> - **Variant 5 (`EatMeat` / Interact):** Keep natural locomotion posture (zero weapon/sword swings!), curl frontal limbs/tentacles gently inward, and drive multi-chomp jaw cycles.
> - **Hurt Flinch:** Short additive damped torso/head recoil without cancelling active locomotion state.
> - **Tripod Multi-Leg Gait (`Leg1..4L/R`):** Procedural cosine/sine lift-plant-sweep wave overlaid onto crustacean/arachnid legs scaled by ground/swim contact factor.

---

## 2. The 4-Phase Game-Feel Strike Envelope (`ComputeAttackEnvelope`)

Great melee combat feels snappy and impactful because **timing is asymmetric**, never linear sine waves! Every melee attack (`BiteAttack`, `AttackCombo2`, `AttackCombo3`) follows this exact normalized progress curve `a ∈ [0.0, 1.0]`:

```text
Progress a:   0.00 ────── 0.24 ─── 0.35 ───────────── 0.56 ─────────────── 1.00
Phase:        [1. ANTICIPATION] [2. SNAP] [3. HITSTOP LOCK] [4. FOLLOW-THROUGH]
Wind curve:    0.0 ────► 1.0 ──► 0.0
Strike curve:             0.0 ──► 1.0 ──────────────► 0.92 ──────────────► 0.0
Follow curve:                          0.0 ──────────► 1.0 ──────────────► 0.0
VFX Cue:      Trail ON + Glint   ▲ Impact VFX Climax   Freeze/Shudder     Wake/Fade
```

### Exact Reference Implementation (Luau & Python Parity)

```luau
--!strict
-- Returns (wind, strike, follow) in [0, 1] for normalized attack alpha `a` in [0, 1].
-- Negative alpha (-1..0) drives continuous Hold-Charge anticipation wind-up!
local function computeAttackEnvelope(alpha: number): (number, number, number)
    if alpha < -0.001 then
        local c = math.clamp(-alpha, 0, 1)
        return c * c * (3.0 - 2.0 * c), 0.0, 0.0
    end
    local a = math.clamp(alpha, 0, 1)
    if a <= 0.001 then
        return 0.0, 0.0, 0.0
    end

    -- Phase 1: Asymmetric Anticipation Coil (0.00 -> 0.24 peak, snaps down by 0.34)
    local wind = 0.0
    if a < 0.24 then
        local u = a / 0.24
        wind = u * u * (3.0 - 2.0 * u)
    elseif a < 0.34 then
        local u = (a - 0.24) / 0.10
        wind = 1.0 - (u * u * (3.0 - 2.0 * u))
    end

    -- Phase 2 & 3: Explosive Snap Lunge (0.22 -> 0.35) + Hitstop Impact Lock (0.35 -> 0.56)
    -- Phase 4: Damped Recovery (0.56 -> 1.00)
    local strike = 0.0
    if a > 0.22 then
        if a < 0.35 then
            local u = (a - 0.22) / 0.13
            strike = u * u * (3.0 - 2.0 * u)
        elseif a < 0.56 then
            local u = (a - 0.35) / 0.21
            strike = 1.0 - 0.08 * (u * u * (3.0 - 2.0 * u))
        else
            local u = (a - 0.56) / 0.44
            strike = 0.92 * 0.5 * (1.0 + math.cos(u * math.pi))
        end
    end

    -- Secondary Follow-Through & Recoil (0.36 -> 1.00)
    local follow = if a > 0.36
        then 0.5 * (1.0 - math.cos(((a - 0.36) / 0.64) * math.pi * 2.0))
        else 0.0

    return wind, strike, follow
end
```

### Jaw & Claw Clamping Discipline
- **Anticipation (`wind > 0`):** Open lower jaw wide downward (`-jawOpenDeg * wind`) and flare mandibles/claws outward to build silhouette tension.
- **Strike & Hitstop (`strike > 0`):** Snap jaw upward to exact **`+jawCloseDeg * strike`** so lower teeth lock **flush** into upper teeth without clipping/inverting through the skull!

---

## 3. `ClipsV3` Binary Base64 Format Specification

Why `ClipsV3` instead of uploading 1,000+ separate Roblox `Animation` asset IDs?
- **Zero asset-upload moderation delays & zero per-clip cloud failures** for huge multi-species rosters.
- **Ultra-compact & `--!native` fast:** Decoded once via `EncodingService:Base64Decode(buffer.fromstring(b64))` into a flat Luau `buffer`, sampled at `120 FPS` with zero table allocations per frame!
- **Exact Sync Control:** You own the exact normalized `progress` (`0..1`) and `timeScale` (`0.14` during hitstop), guaranteeing `1:1` synchronization with VFX & `SkinAnchor` bone-proxies.

### ModuleScript Layout (`ClipsV3/<SpeciesKey>.luau`)
Each `ModuleScript` returns a dictionary mapping clip names to a 4-element tuple:
```luau
return {
    SwimIdle = {
        { "Spine_01", "Spine_02", "Head", "Jaw", "Tail_01", "Tail_02" }, -- [1] Ordered joint names (J joints)
        "<BASE64_FLOAT32_BUFFER>",                                        -- [2] Packed samples: Count * J * 6 float32s (px,py,pz, rx,ry,rz) or 7 (px,py,pz, qx,qy,qz,qw)
        61,                                                               -- [3] Frame count (e.g. 61 frames @ 30 FPS = 2.0s)
        2.00,                                                             -- [4] Exact duration in seconds
    },
    -- SwimFast, Charge1_5s, BiteAttack, AttackCombo2, AttackCombo3, RangedFire, SkillCast ...
}
```

### Basis Conversion Math (Blender Local -> Roblox `Bone.Transform`)
When applying sampled poses in Roblox:
1. At `Bind()` time, capture each bone's rest rotation relative to `Root`:
   ```luau
   local relCf = root.CFrame:ToObjectSpace(bone.WorldCFrame)
   basis[bone.Name] = relCf.Rotation
   basisInv[bone.Name] = relCf.Rotation:Inverse()
   ```
2. At `Step()` time, conjugate the sampled root-space pose into bone-local transform space and guard against NaN/explosion:
   ```luau
   pose = axisInv * pose * axis
   local target = if blend >= 0.999 then pose else prev:Lerp(pose, blend)
   local p = target.Position
   if p.X == p.X and p.Y == p.Y and p.Z == p.Z and p.Magnitude < 200 then
       lastTransforms[joint] = target
       bone.Transform = target
   end
   ```

---

## 4. Standard Roblox `Animator`, R15 `AnimationConstraint` & Blender 5.x Notes

### When to Use Standard Roblox `Animator` / `AnimationTrack`
Use Roblox's native `Animator` (inside `Humanoid` or `AnimationController`) for:
- Player R15 / R6 avatars (dry-land walking, emotes, tools, sword combos).
- Any animation authored via Roblox Animation Editor or uploaded via `scripts/roblox-headless/to_roblox.py` + `upload_animation.py`.

Key rules (see `templates/luau/AnimatorTrackController.luau` & `references/roblox-animation-vfx/full.md`):
- Always load tracks on `Animator`, never deprecated `Humanoid:LoadAnimation()`.
- Set `track.Priority` explicitly (`Idle`, `Movement`, `Action`, `Action2`, `Action3`, `Action4`).
- Author named **`KeyframeMarker`** cues (`HitStart`, `TrailOn`, `TrailOff`, `Impact`, `MuzzleFire`, `Footstep`) and listen via `track:GetMarkerReachedSignal(name)`.
- For modern **R15 `AnimationConstraint`** rigs (replacing legacy `Motor6D`), drive procedural offsets by writing `joint.Transform` inside `RunService.PreSimulation`, never read-only `C0`/`C1`.

### Blender 5.x Action Data Model Warning
In Blender 5.0+, `Action.fcurves` moved into **Layered Action Slots (`Channelbags`)**:
- Always inspect `action.layers[0].strips[0].channelbag(slot)` (handled automatically by `scripts/blender-animation/_bpyx.py`).
- Before exporting or baking, bake control rigs cleanly onto the deform/export skeleton using `scripts/blender-animation/bake_action.py` and verify cyclic loops using `scripts/blender-animation/loop_check.py` (`max delta < 2e-3`).
