# 03 — Complete Animation ↔ VFX Synchronization Playbook

> **The Crown Jewel of Combat Feel:** An attack or skill only feels AAA when **the skeleton pose, weapon trail, muzzle charge, 3D phantom weapon, impact burst, hitstop freeze, and camera/body feedback are locked to the exact same frame and spatial joint**.
> This manual documents the complete **6-Pillar Production Sync Architecture** usable in both **Custom Smooth-Skinned `ClipsV3` rigs** and **Standard Roblox `Animator` / R15 / R6 rigs**.

---

## 0. Architecture Decision Matrix — Which Sync Pattern to Use?

| Scenario | Spatial Anchor Method | Timing Sync Method | Hitstop Method |
| :--- | :--- | :--- | :--- |
| **Smooth-Skinned Creature / Boss (`Bone` + `ClipsV3`)** | `SkinAnchor_<Joint>` `Motor6D` updated same-frame from `Bone.TransformedWorldCFrame` + `BulkMoveTo` | Shared `ComputeAttackEnvelope` + `impactDelay` (`0.06–0.08s`) + live `getAnchorCF()` callback | `LocalHitstopUntil` (`timeScale = 0.14` + shudder) + `EmitVFX` `handle:freeze()` |
| **R15 / R6 Humanoid Character (`Animator`)** | Direct `Attachment` on weapon/hand `BasePart` (or `RightGripAttachment` / `BladeTip`) | `track:GetMarkerReachedSignal("TrailOn" / "Impact" / "TrailOff")` | `track:AdjustSpeed(0.05)` + `EmitVFX` `handle:freeze(0.06)` |
| **Continuous Hold-to-Charge (`0.0s -> 1.5s`)** | Live `ResolveLiveWeaponCFrame` / `muzzle_offset` polled every `RenderStepped` | Single `chargeRatio ∈ [0, 1]` clock driving both `Charge1_5s` pose & 3-phase VFX | N/A (release triggers projectile or breaker nova) |
| **Server-Authoritative PvP / Rollback** | Replicated root + local bone evaluation | `RunService:BindToSimulation()` + reversible client VFX handles | Client-predicted visual hitstop (clamped `<= 0.10s`, never alters physics tick) |

---

## Pillar 1 — Bone-Proxy Spatial Binding (`SkinAnchor_*` & `BulkMoveTo`)

### The Problem With Smooth-Skinned `Bone` Rigs in Roblox
In Roblox, a `MeshPart` with `Bone` descendants deforms visually on the GPU, while the `MeshPart.CFrame` itself stays rigid. If you parent a `Trail`, `Beam`, or `ParticleEmitter` directly to the `MeshPart`, it will **not follow the moving jaw, claw, wingtip, or tail**!
Even parenting `Attachment` directly to a `Bone` works for simple emitters, **but** complex 3D VFX, `Trail`s requiring rigid tip-offset vectors, and hitbox/weapon queries perform cleanest and most reliably with **Bone-Proxy `SkinAnchor_<Joint>` Parts** updated in the exact same frame as `bone.Transform`.

### Step 1A: Update `SkinAnchor` Right After Writing `bone.Transform`
Inside your `RenderStepped` animation loop (immediately after setting `bone.Transform` on all bones — zero 1-frame lag!):

```luau
-- Inside SkinAnimationSampler.Step(), immediately after bone.Transform updates:
if not skipAnchors then
    local rootCf = rig.Root.CFrame
    for _, ab in rig.AnchorBindings do
        -- Maps Bone's live deformed WorldCFrame into Root object space, cancelling rest basis rotation!
        ab.Motor.C0 = rootCf:ToObjectSpace(ab.Bone.TransformedWorldCFrame) * ab.AxisInv
    end
end
```

### Step 1B: Strict Priority Joint Resolver (`ResolveJointCFrame`)
Every VFX module MUST resolve a live joint CFrame using this **4-tier fallback chain** (never hardcode root offsets when a real joint exists!):

```luau
-- Priority order:
-- 1. SkinAnchor_<Joint> (Attachment or BasePart synced to live Bone)
-- 2. Direct Bone (`Bone.TransformedWorldCFrame.Position`)
-- 3. Classic Motor6D / Joint BasePart (`part.Position`)
-- 4. Root-space fallback using `_rig_meta.json` / `GetTrueMeshBounds`
```

Look at how we orient the resolved joint cleanly with the creature's live facing vector (preventing wild roll spin on beams/phantom jaws):
```luau
if direct:IsA("Attachment") then
    return CFrame.lookAt(direct.WorldPosition, direct.WorldPosition + lookCF.LookVector, lookCF.UpVector)
elseif direct:IsA("Bone") then
    local pos = direct.TransformedWorldCFrame.Position
    return CFrame.lookAt(pos, pos + lookCF.LookVector, lookCF.UpVector)
elseif direct:IsA("BasePart") then
    return CFrame.lookAt(direct.Position, direct.Position + lookCF.LookVector, lookCF.UpVector)
end
```

### Step 1C: Coordinate Orientation & Wide-Wingspan Scale Guards
1. **Mandatory `CLOUD_YAW_FIX` for Blender 3D VFX Meshes:**
   Blender models exported with `-Y` forward (or legacy meshes) face backward relative to Roblox `-Z` `LookVector`. Apply:
   ```luau
   local CLOUD_YAW_FIX = CFrame.Angles(0, math.pi, 0)
   ```
   consistently on all staged `MeshPart` 3D VFX assets (`PhantomWeaponVFX`, `Proj_*`) so blades, jaws, tusks, and muzzle cones always point straight along `LookVector`.
2. **Wide-Wingspan Scale Clamp (`bodyDim`):**
   Never compute VFX scale from `math.max(ext.X, ext.Y, ext.Z)` alone! A wide-wingspan glider (e.g. Manta Ray, Dragon, Bird) has `ext.X = 2.5×` its body length, which would spawn gigantic `2.5×` oversized bite/slash VFX that blind the player. Always clamp:
   ```luau
   local maxDim = math.max(ext.X, ext.Y, ext.Z)
   local bodyDim = math.min(maxDim, (ext.X + ext.Y + ext.Z) * 0.46)
   ```
3. **120-FPS `BulkMoveTo` World Sync:**
   When updating dozens of world-space rig roots or detached follower VFX anchors each frame, batch them into **one** `workspace:BulkMoveTo(partsList, cframesList, Enum.BulkMoveMode.FireCFrameChanged)` call at the end of `RenderStepped` instead of setting `part.CFrame` individually in a loop!

---

## Pillar 2 — 4-Phase Strike Envelope & Live-Anchor VFX Timing

### Exact Timeline Alignment (Animation Frame ↔ VFX Event)

Assume a standard `0.50s` melee strike driven by `ComputeAttackEnvelope(a)`:

| Time (`s`) | Normalized `a` | Animation Pose | Synchronized VFX Actions |
| :---: | :---: | :--- | :--- |
| **`0.00s`** | `0.00` | **Anticipation Coil begins** (jaws open / claw draws back) | 1. Attach live **`Trail`** onto striking weapon `SkinAnchor` (with weapon-tip offset `tipOff`).<br>2. Spawn subtle telegraph glint / wind-up suction particles on the weapon joint.<br>3. Play swing-whoosh SFX. |
| **`0.06–0.08s`** | `0.15–0.22` | **Coil peak -> Explosive Snap begins** | Fire `ImpactDelaySec` callback -> Launch **3D Phantom Weapon apparition** (jaw snap / claw clamp / scythe cleave) bound to live `getAnchorCF()` callback! |
| **`0.15–0.18s`** | `0.30–0.36` | **Impact Climax Frame** (weapon reaches peak forward extension) | 1. Peak opacity & scale of 3D Phantom Weapon.<br>2. Emit **Weapon-Tip Shock Burst** (`SpawnImpactShockBurst`) + directional flipbook (`VelocityPerpendicular`) at **re-sampled live `ResolveLiveWeaponCFrame()`**.<br>3. If server/client confirms hit -> **Trigger Unified Hitstop** (Pillar 4)! |
| **`0.18–0.28s`** | `0.36–0.56` | **Hitstop Impact Lock** (jaws clamped / claw locked shut) | Hold 3D Phantom Weapon peak silhouette + micro-shudder; emit cavitation bubbles / sparks along cut line. |
| **`0.28–0.50s`** | `0.56–1.00` | **Follow-Through & Recovery** | 1. Disable `Trail.Enabled = false` (let existing ribbon tail fade smoothly over `Trail.Lifetime`).<br>2. Dissolve 3D Phantom Weapon alpha `0 -> 1` cleanly and destroy.<br>3. Residual wake / embers drift naturally. |

### Critical Rule: NEVER Freeze the Spawn CFrame at `t = 0`!
If a creature is dashing at `60 studs/s` and you capture `local hitCF = root.CFrame` at `t = 0.00s` and spawn impact VFX after `task.delay(0.08)`, the VFX will spawn **`4.8 studs` behind the creature's mouth**!

**Correct Pattern — Always Pass a Live Resolver Callback:**
```luau
-- 1. Re-sample live joint inside impact delay!
task.delay(impactDelay, function()
    if not rigModel.Parent or not root.Parent then
        return -- Rig died or despawned during wind-up: abort cleanly!
    end
    local liveCF = AnimationVFXSyncBridge.ResolveLiveWeaponCFrame(rigModel, jointMap, weaponJoint)
    spawnImpactBurst(liveCF)
end)

-- 2. For multi-frame 3D Phantom Weapons, poll `getAnchorCF()` inside RenderStepped!
PhantomWeaponVFX.SpawnStrike(rigModel, function()
    return AnimationVFXSyncBridge.ResolveLiveWeaponCFrame(rigModel, jointMap, weaponJoint)
end, duration, colors)
```

### Weapon-True Silhouette Parity (`1:1` Anatomy Match)
A 3D Phantom Weapon VFX MUST match the exact limb executing that combo step:
- `Combo 1` (Jaw / Beak / Pincer) -> Jaw / Beak / Cheliped phantom synced to `SkinAnchor_Jaw` / `SkinAnchor_MandibleL/R`.
- `Combo 2` (Flipper / Wing / Scythe) -> Sweeping arc / claw crescent synced to `SkinAnchor_PectoralFinL/R` or `SkinAnchor_FlipperFL/FR`.
- `Combo 3` (Heavy Finisher / Twin Cannons / Tail) -> Twin dorsal muzzle blast (`SkinAnchor_CannonL/R`) or heavy slam/tail crescent (`SkinAnchor_Tail_03`).
- **`EatMeat` (Variant 5):** NEVER fire weapon trails or phantom blades when eating/interacting! Only spawn subtle bite droplets at `SkinAnchor_Jaw`.

---

## Pillar 3 — Continuous `1.5s` 3-Phase Hold-to-Charge Synchronization

When a player holds attack (`0.0s -> 1.5s`), **one single scalar `chargeRatio = clamp(heldSec / 1.5, 0, 1)`** drives **both** the animation (`Charge1_5s` pose + progressive tremor) **and** the VFX (`StepChargeWindUp`) every frame in `RenderStepped`:

```text
chargeRatio:   0.00 ────────── 0.33 (0.50s) ───────────────── 0.95 (1.42s) ── 1.00 (1.50s)
Anim Pose:     Coil begins      Deep coil + jaw/claw flare     High-freq tremor Peak tension
VFX Layer:     [Phase 1]        [Phase 2]                      [Phase 3]
               Suction streaks  2-3 counter-rotating Helical   One-shot MaxReady
               + droplets into  Silk Beams + growing energy    Nova flash + bright
               live muzzle      crystal core at muzzle_offset  pulse ring
Audio:         Monophonic rising charge hum ──────────────────► ChargeReady2D chime
```

### Release Branching (`OnChargeRelease`)
- **Released at `chargeRatio < 0.95` (`< 1.5s`):** Tear down charge VFX immediately (`cleanupChargeState(rigModel)`), execute normal combo step (`1 -> 2 -> 3`).
- **Released at `chargeRatio >= 0.95` (`>= 1.5s`):**
  - **Ranged Species:** Play `RangedFire` clip + fire faceted 3D projectile (`Proj_*`) from **exact live `muzzle_offset`** (luminous palette `HSV V >= 0.88`, core + counter-spinning aura + trail) + muzzle recoil burst.
  - **Melee-Only Species:** Play heavy finisher clip + erupt **Charged Armor-Breaker Burst** (`x1.50` impact shockcone & prism shards) at live weapon joint.

### Zero-Leak Charge Safety Rules
- **NEVER** weld charge VFX with unanchored `Motor6D`s inside client visual folders (can destabilize physics or freeze rig roots). Use anchored invisible emitter parts positioned every frame via `BulkMoveTo` or `CFrame` in `StepChargeWindUp`.
- Always invoke `cleanupChargeState(rigModel)` whenever `chargeRatio <= 0.01`, on rig death, on stun/freeze, or on `rigModel.AncestryChanged`.

---

## Pillar 4 — Unified Hitstop, Slow-Motion & Micro-Shudder Sync

Hitstop (impact freeze) feels broken if the skeleton freezes while particles keep flying at full speed — OR if particles freeze while the jaw keeps swinging! **Both systems MUST obey one shared time-scale.**

### Pattern A: `ClipsV3` Native Rig + `EmitVFX` Unified Clock
1. **On Confirmed Hit (client visual attribute or direct signal):**
   ```luau
   local hitstopDuration = if isHeavy then 0.09 else 0.065
   local hitstopScale = 0.14 -- 14% speed (visceral heavy lock without feeling laggy/frozen)
   ```
2. **Animation Clock Scaling (inside `RenderStepped`):**
   ```luau
   local inHitstop = clkNow < localHitstopUntil
   local animTimeScale = if inHitstop then 0.14 else 1.0
   attackTimer -= dt * animTimeScale
   ```
3. **Tactile Micro-Shudder (Body Only — Zero Camera Roll!):**
   ```luau
   local hitstopShudder = if inHitstop
       then rootCf.RightVector * (math.sin(clkNow * 95.0) * 0.22)
       else Vector3.zero
   finalRootCf = rootCf + hitstopShudder
   ```
4. **VFX Clock Lockstep (`EmitVFX.luau`):**
   ```luau
   -- Freezes ParticleEmitter.TimeScale, stretches Trail.Lifetime, and pauses Mesh Tweens on ONE clock!
   vfxHandle:freeze(hitstopDuration)
   -- Or match exact 0.14 slow-mo:
   vfxHandle:setTimeScale(0.14)
   task.delay(hitstopDuration, function()
       vfxHandle:setTimeScale(1.0)
   end)
   ```

### Pattern B: Standard Roblox `Animator` Track + `EmitVFX`
```luau
track:AdjustSpeed(0.08)
vfxHandle:freeze(0.065)
task.delay(0.065, function()
    if track.IsPlaying then
        track:AdjustSpeed(1.0)
    end
end)
```

---

## Pillar 5 — Standard Roblox `Animator` Marker & Server Authority Sync

### 1. Authored `KeyframeMarker` Standard Names
When authoring R15/R6 or `KeyframeSequence` animations, embed standardized **`KeyframeMarker`** instances (NEVER rely on `Keyframe.Name` — `GetMarkerReachedSignal` ONLY fires for `KeyframeMarker`s!):

| Marker Name | Parameter (Optional) | Synced Action |
| :--- | :--- | :--- |
| `TrailOn` | `"RightBlade"` / `"Jaw"` | Enable weapon `Trail` on named attachment pair |
| `TrailOff` | `"RightBlade"` | Disable weapon `Trail` (preserve natural fadeout tail) |
| `HitStart` | `"Combo1"` | Activate hitbox window + spawn wind-up/slash arc VFX |
| `Impact` | `"Heavy"` / `"Light"` | Fire burst `ParticleEmitter:Emit(count)`, shockwave, and SFX at live joint |
| `MuzzleFire` | `"CannonR"` | Spawn muzzle flash + launch projectile from live muzzle attachment |
| `Footstep` | `"Left"` / `"Right"` | Emit dust/splash ring at foot attachment |

### 2. Bulletproof Track Cleanup (`Stopped` vs `Ended`)
- **`track.Stopped`** fires immediately when `track:Stop()` is called (e.g. player stunned, dodged, cancelled mid-swing). **ALWAYS disable weapon trails & cancel pending charge/telegraph VFX inside `Stopped`!**
- **`track.Ended`** fires after fade-out completes. Disconnect all `GetMarkerReachedSignal` connections and release pooled VFX handles here (guarding idempotently so double-cleanup is safe).

### 3. Server Authority (`RunService:BindToSimulation`)
When Roblox Server Authority (`Workspace.UseFixedSimulation`) is enabled:
- Evaluate deterministic gameplay/animation state inside `RunService:BindToSimulation()`.
- Query `animator:GetPlayingAnimationTracks()` rather than assuming cached track timestamps survive rollback.
- Tag predicted client VFX handles with a `castId` so if a rollback cancels an attack, you can call `handle:stop()` cleanly without leaving phantom particles.

---

## Pillar 6 — Visual Craft, Contrast & Live Studio QA Gate

1. **Zero Primitive Parts / Zero Fake Baked Auras:**
   - Never spawn raw `Part` cubes/spheres/cylinders as VFX. Use sculpted Cloud `MeshPart`s (`Zero EditableMesh quota in Play Mode`), `ParticleEmitter` flipbooks, `Beam` ribbons, and `Trail`s.
2. **Daylight vs Deep-Lighting Readability:**
   - Clamp bright daytime emitters/beams: `Brightness <= 1.38`, `LightEmission <= 0.42`, minimum `Transparency >= 0.22..0.34`, never pure `(255, 255, 255)` white (which blows out bloom into a white blob).
   - **Melee 3D Phantom Shells:** May use deeper outer shadow shell (`HSV V ∈ [0.18, 0.54]`) ONLY when paired with high-contrast bright ivory/neon fangs/edges.
   - **Ranged 3D Projectiles (`Proj_*`):** MUST stay luminous & high-saturation (`HSV V >= 0.88`, `Neon` core + counter-spinning `ForceField` spectral aura) — **never** muddy dark blobs!
3. **Anti-2D-Sticker & Zero Face/Camera Obstruction:**
   - Shockwave rings MUST use `ParticleOrientation.VelocityPerpendicular` (never giant `FacingCamera` quads blocking the player's view).
   - Never spawn opaque clouds over the character's head, eyes, or camera near-plane.
   - **Strict `0.000°` Camera Roll on Movement:** Never tilt or roll `CurrentCamera` during turns or swims (prevents motion sickness). Express velocity with slipstream ribbons, fin-tip vortices, and ambient plankton/sparks.
4. **Mandatory Slow-Motion (`0.1×`) & Live Viewport QA:**
   - Test every new synced move at `0.1×` speed (`handle:setTimeScale(0.1)` + animation speed `0.1`).
   - Confirm in real Roblox Studio viewport (not just Blender renders!):
     - Trail opens on the exact anticipation-to-snap transition and closes on recovery.
     - Impact burst & 3D phantom weapon align `1:1` with the weapon tip even while sprinting/dashing.
     - Hitstop freezes skeleton + particles + trails + mesh tweens simultaneously.
     - Rapidly spamming/cancelling attacks `100×` leaves **0** leaked Parts/Attachments/Connections and keeps frame time `< 0.5 ms`.
