# se-vfx-lighting — Consolidated Deep Craft Manual (100% Paid-SaaS-Free)


---
## Reference Module: `roblox-animation-vfx`

# roblox animation and vfx

## When to Load

Load when implementing character or creature animation, per-stage (`Base` / `Evo1` / `Evo2`) joint choreography, `1.5s`-hold ranged 3D projectile combat VFX, species-trait egg motion, particle/beam/trail effects, tweens, camera feedback, or visual cleanup.

## Shark Empire Mandatory Vault Grounding, Joint Choreography & Stylized VFX Rules

1. **Mandatory `CreatureDesignVault` Pre-Read & Visual Reference Check (`read_file`):**
   - Before authoring or tuning ANY creature animation, evolution ceremony, species egg effect, or combat VFX, **MUST read**:
     - `D:\SharkEmpire\CreatureDesignVault\knowledge\00_MASTER_CREATURE_DESIGN_BIBLE.md`
     - `D:\SharkEmpire\CreatureDesignVault\knowledge\05_ELEMENTAL_VFX_AND_DIVERSITY_SYSTEM.md`
   - **MUST visually inspect** 3–6 domain reference boards/chains in `D:\SharkEmpire\CreatureDesignVault\images\01_land_100\`, `02_flying_100\`, `03_bug_100\`, and `04_underwater_100\` via `read_file` alongside `vault/Style Bible.md` §4–5 and skill `iconic-creature-design` + `vfx-review`.
2. **Anatomy-Specific Per-Stage (`Base` / `Evo1` / `Evo2`) Joint Choreography:**
   - Never apply one generic rigid wiggle across all 3 evolution stages! Read each model's `<Asset>_rig_meta.json` (`joints` `{ parent, pivot }` + `muzzle_offset`) and drive stage-specific anatomy smoothly:
     - **Travelling Spine/Tail Wave (`Spine_01..N`, `Tail_01..M`):** Smooth sinusoidal S-wave with progressive phase lag; `Base` swims crisp & nimble, `Evo1` carries muscular predator drive, `Evo2` moves with heavy apex/kaiju momentum.
     - **Multi-Head Hydras (`Head`+`Jaw`, `HeadL`+`JawL`, `HeadR`+`JawR`):** Offset lateral head sway during idle/swim, wide synchronized 3-jaw anticipation gape on charge, and staggered/converging triple-fang snap on bite!
     - **Multi-Wing & Asymmetric Brawler Limbs (`PectoralFinL/R`, `WingMidL/R`, `FlipperBL/BR`):** Secondary wings (`WingMidL/R`) flap/glide at a `0.35–0.55 rad` phase lag behind `PectoralFinL/R`; asymmetric shogun/crustacean weapon arms (`PectoralFinR` sonic howitzer vs `PectoralFinL` twin scythe/tower-shield) aim forward on charge and recoil cleanly on fire/slash.
     - **Siege Ordnance, Split Mandibles & Halos (`Turret`, `CannonL/R`, `MandibleL/R`):** `Turret` (dorsal volcano forge-cannon, battleship turret, sunken cathedral belfry, or rotating armillary sphere) and `CannonL/R` track/kick back on `1.5s` ranged discharge; `MandibleL/R` flare outward during charge and slam shut with `Jaw` on impact.
3. **`1.5s`-Hold 3-Phase Charge, Ranged 3D Projectiles & Empowered Heavy-Breaker Melee (`V27`):**
   - Uncharged clicks (`< 1.5s`) execute 3 silhouette-distinct melee combo moves (`BiteAttack`, `AttackCombo2`, `AttackCombo3` — anticipation coil -> 2–3 frame snap -> hitstop hold -> damped follow-through); **ranged elemental projectiles fire ONLY on a full `1.5s` max-charge hold (or active skill cast)**, while melee-only species unleash an **`x1.50` Armor-Breaker Surge (`SpawnChargedBreakerBurst` + `PlayChargedBreaker`)** on a `1.5s` release!
   - During the `0.0s → 1.5s` hold, drive an **anchored CFrame-synced 3-phase charge engine (`WeaponFlipbookVFX.StepChargeWindUp`)** at the live anatomical `muzzle_offset` / jaw (`< 0.5s` suction droplets & streaks -> `0.5s–1.42s` dual helical `Beam`s + growing `ForceField` `VFX_PrismCrystalShard` core -> `>= 95%` one-shot `ChargeMaxReadyNova` flash) paired with monophonic rising `CreatureAudioManager.StepChargeHold` + `ChargeReady2D` chime (`0` unanchored Motor6Ds inside `ClientEntityVisuals`, `0` overlapping melee chomps!).
   - On `1.5s` ranged release, launch a **faceted 3D projectile mesh (`Proj_*`, `120–650` tris — `0` plain spheres!)** with dark undertow + saturated core + inner bright filament `Trail`s (`LightEmission = 0.28–0.44`), muzzle breaker burst, and sculpted shard impact shockwave. Keep faces/eyes unobstructed in both sunlit Layer 1 and deep Layers 2–6.
   - **Mandatory Seam & Detachment Gate:** Every `Base`/`Evo1`/`Evo2` form MUST have a deep Smooth-Skinned rig (`25–48` bones) passing `scripts/blender/audit_all_126_posed_seams.py` (`0` neck/limb detachment, `0` torn color-zone/tentacle seams).
4. **Bespoke Species-Trait Eggs (`Egg_<SpeciesId>`):**
   - Animate placed/world `Egg_<SpeciesId>` models with gentle buoyancy/incubating rock that showcases their parent species' sculpted 3D traits (fins, spines, horns, turrets, crowns), culminating in shell-crack glow and burst hatch reveal.
5. **Bone-Proxy Sync:** Use `BulkMoveTo` (`Bone.TransformedWorldCFrame` / joint Motor6D CFrames) for emitters riding moving creature joints, and validate complex effects through `vfx-review` (`effect_spec.md` + Goal Board + Blind Fresh Reviewer).

## Quick Reference

- To author a new R15 or R6 animation in Roqer, use the `animation` tool and load `references/character-animation.md` first: it has the pose format, how to animate a held weapon, and tested recipes to adapt (R15 wave, idle, walk, run, jump, sword slash and lunge; R6 walk and wave). Use `aimAt` to plant feet and put hands on things, and `grounded: true` for anything done standing. Check which rig the place's players use first. For an NPC, its NPCs section makes a stock body with `rig` and has the model's loader play its idle and walk.
- For a creature or any model that is not a stock body (a shark, leviathan, crab, mantis, hydra, kraken, dog, spider, snake, bird, octopus), also load `references/creature-animation.md`: `rig` joins its loose pieces into a rig or adopts the rig it has, `waves` sway tails, tentacles, multi-wings and spines, `gait` walks any number of legs, and it has tested recipes (idle, walk, trot, run, six-legged walk, slither, wing flap).
- To build any visual effect (a hit, bite, `1.5s` charged 3D projectile, slash, explosion, evolution ceremony, aura or egg hatch), load `references/vfx-design.md` and `references/vfx-craft.md` with the topics below that the effect needs: ask for them all in one call, and load in a second call whatever the first could not carry. The two cover what experienced Roblox VFX artists do, measured from their published effects (what the move is for, a fixed palette, dark layers and dim twins for value, brightness against the place's bloom, single-sprite layers, the intensity curve of timing); the emit module that plays effects from `EmitCount`/`EmitDelay`/`EmitDuration` attributes; layer skeletons and `build_instances` examples; and how to check an effect in slow motion. The topics:
  - `references/vfx-textures.md`: drawing the effect's own textures and flipbooks in Blender (hard-edged drawn shapes, and soft light such as flares and glows), previewing them in Studio and uploading them. Most effects should.
  - `references/vfx-generated-textures.md`: when the `image` tool is offered, generating a single drawn or lit shape (a ring, slash, puff, burst, glyph) with the user's image model instead of drawing it: the prompts for each family, reading what Roqer measured, iterating, previewing and uploading. Flipbooks and meshes stay in Blender.
  - `references/vfx-explosions.md`: any explosion, fireball, blast, burning or smoke. It covers the fire body as a mass of flipbooks (never one image scaling), how fire turns to smoke, smoke's value, lighting and opacity, and drawn fire-burst and burn-out sheets.
  - `references/vfx-motion.md`: anything that travels, sweeps or is held: 3D projectiles, volleys, trails, beams, slashes, dashes, teleports, orbs, sigils and auras.
  - `references/vfx-mesh-shapes.md`: mesh effects (3D ranged projectiles, crescent meshes, shockwave rings, swirls, domes, ground waves) and making their shapes in Blender. 20 of 48 studied files add glowing meshes beside their particles.
  - `references/vfx-camera-world.md`: camera shake, field of view, blur and impact frames, lights, craters and scorch marks, and a cast pose: the caster's weapon/jaw/turret aimed toward a target from code.
  - `references/vfx-rendered-flipbooks.md`: a flipbook rendered from a 3D scene rather than drawn.
  - `references/vfx-reference.md`: matching a reference clip the user attached (a video or animated picture): reading its frames and measurements, looking closer with `reference_clip`, and comparing with `capture_moments`.

  Roqer writes the emit module (`templates/vfx/emit.lua`) into the place itself, as `references/vfx-craft.md` explains, so load it only to change it.
- Load tracks through an `Animator` on a `Humanoid` or `AnimationController`; set `AnimationTrack.Priority` deliberately.
- Use `GetMarkerReachedSignal()` for named gameplay or presentation cues, then disconnect or replace the listener when the track ends. The `animation` tool writes the markers it listens for from a keyframe's `markers`; a keyframe's `name` is not a marker.
- Track lifecycle: `Ended` is post-fade cleanup; `Stopped` includes explicit stops. Same-priority tracks blend by weight; see full.md for control and loading guards.
- A burst `ParticleEmitter` usually has `Rate = 0` and uses `:Emit(count)` with a bounded lifetime; use pooling for frequent effects.
- Beams and trails need two attachments with a stable world-space relationship and a cleanup owner.
- Tween a bounded set of properties with `TweenService:Create`; cancel or destroy temporary effects when their owner ends, and use `Debris:AddItem` for simple lifetimes.
- In Server Authority projects, keep synchronized animation logic in `RunService:BindToSimulation()` (requires `Workspace.UseFixedSimulation` enabled in Studio), query current tracks instead of caching handles across rollback, and make predicted effects reversible.
- Profile particle counts, lights, post-processing, and per-frame camera work on the target device class.

**Need the details?** Load `references/character-animation.md` to author a character animation, `references/creature-animation.md` to rig and animate a creature, [VFX design](references/vfx-design.md) and [VFX craft](references/vfx-craft.md), with the topics above, to build a visual effect ([the emit module](templates/vfx/emit.lua) only to change it), and `references/full.md` for animation playback (track control, blending, loading guards) and runtime effect patterns.


---
## Reference Module: `roblox-brain-animation-vfx`

# Roblox Animation and VFX

## Scope

Animator playback, Animation Graphs, particles, beams, trails, `Highlight` and effect cleanup. Joints, `AnimationConstraint`, IK and ragdolls: `roblox-physics` (§1); effect budgets and quality tiers: `roblox-performance`; lighting and post effects: `roblox-building`.

"Field case" = seen in one of the owner's projects; verify on your content.

## Traps and review checklist (symptom -> cause -> fix)

**Animation**

- **Plays locally, nobody else sees it** -> replication depends on where the `Animator` lives. Under a player character's `Humanoid`/`AnimationController`, the owning client loads and plays and it replicates; any other Animator (NPC, prop) must load and play on the **server**. The `Animator` must be **created on the server**: tracks from a client-created Animator never replicate. `LoadAnimation` errors if the Animator isn't in `Workspace` yet.
- **Animation silently doesn't play** -> the game has no permission to the asset. Animations used in a group game must be published with the group as Creator, or the game granted use on the animation's Permissions page (Creator Dashboard > Development Items > Animations); Studio's Output shows a clickable permission error.
- **`AnimationTrack limit of 64 exceeded`, or an old track still bends the pose** -> `LoadAnimation` **always creates a new track**, and every loader shares one Animator's cap: the default `Animate` script, tools, emotes and ragdoll get-up code that reloads each recovery (field case). Load once per Animator, look tracks up with `Animator:GetTrackByAnimationId()`, `Destroy` what you stop for good.
- **Two animations look half-strength, or an attack doesn't fully override** -> per joint the highest `Priority` wins; equal priorities blend by the weighted average of `WeightCurrent` (default weight 1 each, so 50/50). Order: `Core < Idle < Movement < Action < Action2 < Action3 < Action4`; never compare the enum's numeric values (`Core` = 1000, `Idle` = 0). Weight moves to `WeightTarget` over the fade: check `WeightCurrent` within an epsilon, not equality.
- **Distant characters animate choppy** -> animation LOD throttles remotely simulated characters by distance, screen coverage and frame budget. Set `Animator.PreferLodEnabled = false` only on key NPCs (it costs); `Workspace.ClientAnimatorThrottlingMode` switches it for all. Procedural offsets skip frames where `Animator.EvaluationThrottled` is true.
- **Scripted dynamic-head expression never shows** -> default idle and walk animations write face controls every frame. Strip their face channels or apply the expression after the Animator each frame; check in Play, not Edit (field case).
- **Animator in a model with a `Humanoid` moves nothing** -> it was under an `AnimationController`; put it under the `Humanoid` (field case).
- **Procedural pose never applies after spawn** -> joints looked up once in `CharacterAdded`, before the parts streamed in. Look them up lazily each frame and accept `AnimationConstraint` and `Motor6D` (field case; joint math in `roblox-physics` §1).
- **Server Authority: track handle stale after rollback** -> store the animation id, query `GetTrackByAnimationId()`/`GetPlayingAnimationTracks()` when applying changes, don't cache tracks. Run synchronized animation logic in `RunService:BindToSimulation()` (needs `Workspace.UseFixedSimulation`). Key predicted effects by their event (`entityId .. ":" .. shotIndex`), play once per key, cancel on rollback.
- **Graph state machine flickers between states** -> several transitions true at the same `Priority` pick **at random**; give competing transitions distinct priorities (§1).

**Effects**

- **Stream thins out on phones** -> one `ParticleEmitter` makes at most **400 particles/s, 100/s on mobile**. A denser look needs more emitters, larger or longer-lived particles, not a higher `Rate`.
- **Smoke or aura cut off** -> `Lifetime` is capped at **20 s**; and destroying an emitter (or its parent) kills its live particles at once. Disable it, wait the longest lifetime, then destroy. Trails: `Enabled = false` lets segments fade, `Trail:Clear()` removes them now.
- **Flipbook stops animating on older phones** -> clients drop flipbooks under memory pressure. Fewer unique flipbooks, smaller textures, reuse one texture. `FlipbookStartRandom` with `FlipbookFramerate` 0 gives a random static frame per particle, not an animation.
- **`Brightness` does nothing** -> it scales emitted light only when `LightInfluence = 0`. Small additive accents (under ~2 studs) read only with `Brightness` about 4 (field case).
- **Pooled trail streaks across the map** -> it records the teleport. Set the new CFrame, then call `Trail:Clear()` (128 pooled pieces: no measurable cost, field case).
- **Some Highlights never show** -> **255 simultaneous** per client, extras silently ignored, and a **disabled `Highlight` still holds a slot**: delete ones you won't reuse. Adding/removing triggers a geometry rebuild (spikes): change properties to hide or restyle instead. Don't nest highlighted objects inside each other. `Adornee` set to a Folder drew nothing, no error (field case): use a Model or BasePart.
- **Effect fine in Studio, invisible live** -> `rbxasset://textures/vfxpreview/...` paths exist only in the local Studio install and are wiped by updates: upload every texture. One broken id made every instance of an effect invisible (field case).
- **Particles left behind as a welded model moves** -> with no `PrimaryPart`, a Model's pivot is `WorldPivot`, which freezes once `PivotTo`/`MoveTo` sets it (an equip does) and then ignores parts moving by welds or physics (Studio-verified 2026-11-29). Parent emitters to an `Attachment` on a welded part.
- **Effect missing or doubled on a streamed model** -> its arrival doesn't mean its parts or effect metadata arrived. Apply presentation idempotently when the parts exist, cancel on removal. One-off world bursts can live on an `Attachment` in `Workspace.Terrain` (no host part to stream out).
- **Tween sequence skips a phase or destroys a reused part** -> a new tween on the same property cancels the running one, and `Completed` fires with `PlaybackState.Cancelled`. `TweenInfo.DelayTime` is not a queue: start the next phase on real completion and check state before destroying shared targets.
- **Spring effect explodes at low FPS** -> semi-implicit Euler at 5 Hz, damping 0.75 grew 67x in one second at `dt = 1/30` (field-measured; unfocused Studio and slow phones run that slow). Integrate in fixed substeps (1/240 s) and clamp `dt` (0.1 s).
- **Scripted surface animation doesn't change** -> scripts can't set `SurfaceAppearance` maps (`ColorMap` is plugin-only); per-frame `TextureID` swaps are content loads. Scroll a `Texture` (`OffsetStudsU`/`OffsetStudsV`) and write properties only on change.

## Limits

| Item | Value |
|---|---|
| Particle `Rate` per emitter | 400/s; 100/s on mobile |
| Flipbook layouts | 2x2, 4x4, 8x8 or `Custom` (`FlipbookSizeX`/`Y`) |
| `Highlight` | 255 shown per client, disabled ones count; the first on screen costs up to 1 ms GPU on mobile, more with screen coverage there; off-screen or transparent ones cost nothing |
| Graph transition | `Priority` 0-65,535 (ties random); default `Duration` 0.15 s; `Curve` `Linear` or `CubicV2` |
| Animated props (field) | 12 props, 178 overlays: ~0.3 ms Luau/frame on screen, 0.014 ms off; cull small animated surfaces past ~90 studs |

## 1. Animation Graphs (2026-11)

<!-- temporal: 2026-11 -->
- A published `AnimationGraphDefinition` loads like any `Animation` (`LoadAnimation`, `Play()`); drive it with `track:SetParameter(name, value)`. Keep gameplay decisions (can attack?) in code and pass only results (`Grounded`, `Speed`) as parameters.
- `OneShotNode` combines its pose with the base by `Enum.AnimationNodeBlendMode`: `Over` replaces by weight, `Add` layers, `Subtract` removes.
- Transition `WaitFor = Finished` with `When = BeforeFinished` starts blending one `Duration` before the source ends. Only the active state's events pass through.
- Expressions are Luau-like but limited: no `math.frexp`, `math.noise` or `math.randomseed`; `math.modf` returns only the integer part; an `if` body may hold only a `return` or one expression.

## 2. Checking motion in Studio

Built-in Studio MCP (`roblox-studio-mcp`): `generate_animation` (R15, up to 10 s, or R6 -> R15), `screen_capture` for stills, `video_capture` (Client) for motion, stutter and timing. Screenshot latency (~1 s) misses short flashes: set `TimeScale = 0` to freeze particles (trails keep fading, so loop their source), and check under the game's real lighting in a live player view, since heavy atmosphere washes out effects that look fine in clear air.


---
## Reference Module: `roblox-vfx`

# roblox-vfx

**Main source:** https://create.roblox.com/docs/en-us/effects/particle-emitters + the Effects section of the docs and the ParticleEmitter class reference.

Tune particle lifetime, size, transparency, and rate together. Profile overlapping transparent effects on the lowest target device.

For marker-triggered bursts, read [roblox-animation](../roblox-animation/SKILL.md). For native beta or scripted UI particles, read [roblox-user-interfaces](../roblox-user-interfaces/SKILL.md); ParticleEmitters do not render inside ViewportFrame.

## Core creation and parenting

- Parent ParticleEmitter to a BasePart (emission fills bounds or chosen EmissionDirection face) **or** (strongly preferred for control) to an Attachment.
- Rotate the parent or the attachment to steer emission. EmissionDirection is ignored when parented to an Attachment; rotate the Attachment itself to aim particles.
- EmissionDirection only matters when parented to a part.

## Tune particle appearance

1. Texture (prefer .png with alpha; grayscale + LightEmission=1 to hide dark areas).
2. Color (use a constant color or a ColorSequence gradient over the particle lifetime).
3. Size (NumberSequence, often with envelope for natural variation). **Warning:** Large sizes = high GPU fill-rate cost.
4. Transparency (NumberSequence). Fade particles in or out to avoid popping.
5. Lifetime (or NumberRange for per-particle random).
6. Rate (particles per second; hard caps ~400 desktop / 100 mobile per emitter; keep low and achieve density with other properties).

Then motion (Speed at birth, SpreadAngle, Acceleration for gravity/wind, Drag + WindAffectsDrag when global wind is enabled, VelocityInheritance, LockedToPart, TimeScale).

## Emitter shapes

Shape = Box / Sphere / Cylinder / Disc.
- ShapeStyle = Volume (everywhere inside) or Surface (only the skin).
- ShapeInOut = Inward / Outward / InAndOut.
- ShapePartial further modulates the shape. Cylinder: radius on the emission side. Disc: inner-radius proportion (`0` = fully closed disc, `1` = emission only on the outer rim). Sphere: hemispherical angle (`1` = full sphere, `0.5` = half-dome, `0` = point).

Sphere/Cylinder shapes do **not** display correctly when the emitter is parented to an Attachment. Only use them with a BasePart parent (the part can be tiny and invisible).

## Flipbooks (animated textures over particle life)

Prepare a grid sheet (2x2, 4x4, 8x8, Custom) with transparent spacing between frames (to prevent mip filtering from sampling adjacent frames).
- FlipbookLayout, FlipbookSizeX/Y.
- FlipbookFramerate (or random range, max 30).
- FlipbookMode: Loop, OneShot (explosions; ignores `FlipbookFramerate` and plays exactly once over the particle Lifetime), PingPong, Random (with crossfade; great for organic variation).
- FlipbookBlendFrames: crossfade between adjacent frames in Loop/OneShot/PingPong for smoother animation.
- FlipbookStartRandom: each particle starts at a random frame (useful when framerate is 0 for static but varied look).

**Memory warning:** Flipbooks are heavier. Reuse textures, keep resolution reasonable, limit unique animated emitters on low-memory clients (older phones will auto-disable flipbooks).

## Lighting and rendering controls

- LightEmission: 0 normal, 1 additive/glow (works even in dark scenes).
- LightInfluence: 0 = ignore world light, 1 = fully affected.
- Brightness: scales the light the emitter contributes when `LightInfluence` is 0. No effect when `LightInfluence` is 1.
- Orientation: FacingCamera (classic billboard), FacingCameraWorldUp, VelocityParallel, VelocityPerpendicular.
- ZOffset: render layer offset in studs (layer multiple emitters without moving them in 3D).

## Performance across devices

- Fill rate (pixels covered by overlapping transparent layers) and overdraw are the main GPU costs.
- Rate × Size × average opacity × how many overlap on screen = cost.
- Always test at both lowest and highest Studio Editor Quality Level.
- Mobile rate is capped lower.
- Use .Enabled = false to pause (existing particles continue until they die or you call :Clear()).
- Many simultaneous high-rate/large/transparent emitters will cause the engine to throttle or drop effects on low-end clients.
- Measure overdraw in Studio with **View → Stats → GPU → Fill Rate** and **Render → Overdraw**. Reduce total opaque pixel area before lowering Rate.

## Replication and client-authoritative emission

- ParticleEmitter state replicates, but individual particles do not. A server-owned emitter will spawn the same particles on every client automatically.
- For one-shot bursts, prefer **client-authoritative emission**: the server signals an event, each affected client spawns the burst locally. This avoids network replication of per-burst timing and respects each client's quality settings.
- Use `RemoteEvent:FireClient` or a local signal so clients own transient visuals; keep gameplay logic authoritative on the server.

## LOD and distance culling

- Stop or reduce expensive emitters when the camera is far away. Common thresholds: disable at 100–300 studs, reduce Rate by half at half-distance.
- Use `workspace.CurrentCamera` distance checks or zone systems. Avoid per-frame `Magnitude` checks for many emitters; instead use a tagged culling heartbeat or spatial partition.
- For ambient weather/large crowds, spawn emitters only in the near-camera region rather than globally.

## Preloading textures

- Call `ContentProvider:PreloadAsync({texture})` for flipbook atlases and prominent effect textures before they are needed (e.g., during loading screens or before a combat sequence). This prevents mid-burst pop-in on lower-end devices.

## Patterns

- Continuous ambient (fire, smoke, rain): Rate + Lifetime + Size tuned so density looks right at normal camera distances.
- One-shot bursts (explosion, impact, muzzle flash): Set Rate low or 0, then call emitter:Emit(num) from an animation marker or event.
- Attached effects (foot dust, weapon trail, aura): Parent emitter or its attachment to the moving part/bone. Use LockedToPart or VelocityInheritance as appropriate.
- Wind-reactive: Enable global wind in the environment, set Drag > 0 and WindAffectsDrag = true on the emitter.
- Combined with animation: Marker "FootStep" → find foot Attachment → Emit or play a short one-shot emitter.

See the references/ folder (particle-emitter-properties.md, shapes-flipbooks-and-advanced.md) for the exhaustive property reference, visual examples, optimization checklists, and concrete code for common effects (integration covered in SKILL and cross-skill notes).

## Related effects (often used alongside particles)

- Beam: textured ribbon between two Attachments (lasers, energy, ropes). Key properties: `Texture`, `TextureMode`/`TextureLength`/`TextureSpeed`, `Color`, `Transparency` (NumberSequence along the beam), `Width0`/`Width1`, `CurveSize0`/`CurveSize1`, `FaceCamera`, `LightEmission`, `LightInfluence`, `ZOffset`.
- Trail: ribbon left behind two Attachments as their parent part moves (sword trails, projectile paths, after-images). Key properties: `Color`, `Transparency`, `Texture`, `TextureMode`, `TextureLength`, `MinLength`, `MaxLength`, `WidthScale`, `LightEmission`, `LightInfluence`, `FaceCamera`, `Lifetime`.
- Highlight: cheap, effective outlines (selection, targeting, "powered up"). Has both an outline and a solid interior fill (`FillColor`/`FillTransparency`, `OutlineColor`/`OutlineTransparency`). `DepthMode` controls whether the highlight is visible through walls (`AlwaysOnTop`) or only when not occluded (`Occluded`). There is a client-side cap of 255 simultaneous `Highlight` instances (disabled instances still count toward the cap).
- PointLight / SpotLight / SurfaceLight + Atmosphere + PostProcessing for overall mood that makes particles read correctly.

## Cleanup for transient emitters

- Always destroy cloned one-shot emitters after their maximum lifetime (`Debris:AddItem` or `task.delay`). Do not leave disabled emitter instances accumulating in the workspace.
- For attached continuous emitters, set `Enabled = false` and `:Clear()` before reparenting or destroying to avoid orphaned particles.
- When pooling emitters, reset Rate, Lifetime, Size, and Transparency to known defaults before reuse so stale state does not leak into the next burst.

## Scripts

- `scripts/EffectBurst.lua`: clone-and-destroy helper for one-shot particle bursts. Clones every ParticleEmitter under a template Attachment/BasePart, emits a burst locally, and schedules cleanup after the maximum lifetime. Safe for continuous emitters because the original emitters are never mutated.

<!-- catalog:references:start -->
## Reference index

- [particle-emitter-properties.md](references/particle-emitter-properties.md): Tune particle appearance, motion, emission, or rendering cost.
- [shapes-flipbooks-and-advanced.md](references/shapes-flipbooks-and-advanced.md): Configure emitter shapes, animated textures, bursts, or distance culling.
<!-- catalog:references:end -->


---
## Reference Module: `syphodev-roblox-vfx`

# Roblox VFX, headless

> **First time on this machine?** Read `LOCAL.md` in this folder. If it does not exist, run the
> `roblox-skills-setup` skill (or copy `LOCAL.template.md` to `LOCAL.md` and fill it in).
> `LOCAL.md` holds your paths and tool locations; it is yours and is never shared.

This skill has two routes:

1. **Author** (the normal case, and the one that looks professional). Design the effect, build it as a
   definition in the browser sim, judge it frame by frame, then export a Studio kit. Every texture and
   mesh is generated by the skill, so everything you ship is yours. Sections from *"The standard"* down
   to *"HIGH-QUALITY VFX, every time"*.
2. **Harvest** (fast prototypes and placeholders). Read every emitter out of a free pack you own, keep
   the recipes in your own library, emit a `VFXKit` module. From *"The harvester route"* down.

## First run: build the textures and meshes (once per machine)

The texture library and the meshes are GENERATED, so they are not in the download. Build them once
(about 250 MB of PNGs, a few minutes):

```bash
cd sim/tex && python make_textures.py && python make_magic_tex.py && python make_painted.py
cd lib && python build_library.py        # 2,000+ library textures, run it from this FILE, not stdin
cd ../../mesh
blender -b -P make_meshes.py             # use the full path to blender.exe from LOCAL.md if it is not on PATH
blender -b -P make_props.py
blender -b -P make_dragon.py
cd ../tex && python make_prop_tex.py     # skins for the prop meshes (needs meshes/props.json)
```

Python needs numpy, scipy and Pillow (`pip install numpy scipy pillow`). Then `python sim/serve.py` and open the printed address: the three
worked examples (Crimson Detonation, Eclipse Rend, Riptide Lance) should play.

---

## The standard (a 100-move anime-style showcase, verified in Studio 2026-10-29)

The bar this skill was tuned to: 20 characters and 100 moves, built with this skill, recorded and
verified in Studio. Judge every new effect against that level, never below it.

**What made it that standard. Do all of these:**
1. **Every element is the real thing** (RULE ZERO below). Weapons, creatures and a coffin are meshes, and
   a slam leaves a real crater with debris.
2. **Ultimates get the anime set-piece layer:** impact frames, an FOV punch, focus lines, letterbox and
   camera cuts (sim actions `fov`, `overlay`, `bloom`, below).
3. **Run the polish pass on every effect, last:** `sim/effects/fxpolish.py`, `polish(d)`.
   - An energy dome becomes a ForceField shell in the most saturated colour, around a Neon core at 0.6x
     size that goes out first.
   - Crater rims take the arena's stone colour.
   - Aura flames and sparks go on the Part, not an Attachment.
   - Coloured afterimages are at least 0.6 transparent.
   - Lingering smoke is smaller and see-through.
4. **Saturated colour, never a pale mix.** A pale dome draws as clear glass, and a pale core blooms to
   white. For a darkness move, make the world pale and let the darkness be the black, with no additive
   glow on the black.
5. **The target reacts like a body** (next section). A hit on a body that floats upright reads as
   broken, however good the particles are.
6. **The camera frames the whole action.** Check the first and last frame of every cut, keep end
   close-ups at 4-5 studs, and never put the lens inside the caster.

**The gate before a recording.** Every check must pass, judged on numbers, not by eye:

| Check | Pass |
|---|---|
| `python sim/tools/sa_parent_check.py` | 0 SurfaceAppearances off a MeshPart |
| `lune run sim/tools/lune/build_check.luau <kits/*.luau>` (run from a folder whose `aftman.toml` or `rokit.toml` lists Lune) | every kit OK |
| `lune run sim/tools/lune/compile_check.luau <scripts>` | every script OK |
| `node sim/tools/phys_audit.js [prefix]` | no gap, sink, hover or STILL DOWN line |
| A sim snap of every move at its beats (`sim/snap.js`), tiled into one sheet per character | looked at once |
| One full warm play of every move in Studio before the real take | without it, fresh MeshPart + SurfaceAppearance pairs show "being generated" |
| The take itself | 0 "being generated" warnings; 0 effect or caster touches on the target; the get-up's lowest point at least -0.05; worst frame about 40 ms |

## A target that reacts like a body (measured in Studio)

The proven module is `references/HitSystem.luau`. It drives a knock with a thrown, tumbling R6 body,
and every rule below fixed a defect seen in Studio:
- **Going limp takes three steps:** `PlatformStand = true`, then `ChangeState(Enum.HumanoidStateType.Physics)`,
  then `EvaluateStateMachine = false`. Disabling the state machine alone leaves the Humanoid balancing the
  body. That was the "pushed, then stands upright in the air" bug.
- **A lift VectorForce must include the HumanoidRootPart.** It is 2.8 of an R6's 12.6 mass, so without it
  every throw falls short.
- **Use collision groups.** Every effect part goes in an FX group: the kit folder, its `_Actors` model
  (hooked with DescendantAdded and workspace.ChildAdded) and the caster. The target goes in a target
  group, and the two groups do not collide. Kit debris was sapping the launch speed, and the caster's
  limbs were bumping the body.
- **A body resting upright is toppled.** It counts as resting below 2 studs/s for 0.25 s, or when upright
  (UpVector.Y > 0.35) below 5 studs/s for 0.4 s. An upright body gets a push plus an AngularVelocity at
  6 rad/s for 0.4 s, with a fallback get-up 1.2 s later.
- **The get-up is planted on the floor.** Raycast the floor (the arena first, then the terrain). Build
  the body's boxes from RootJoint and every Motor6D (C0 * C1:Inverse(), half Part1.Size). On every frame
  of the 0.5 s Quad Out rise, put the root where the lowest corner sits on the floor. Place the first
  frame at once, so there is no one-frame pop.
- **A stagger slide never takes the root below floor + 3.**
- **A ragdoll must be the last hit:** a later flinch re-anchors the body.
- **Between moves:** the director calls `HitSystem.recover(target)` and waits for `isStanding` (2 s cap),
  so the body gets up on screen, then holds max(0.3, 0.8 - elapsed) s before the next move.
- **The sim models the same body:** `w.foe` with modes stand, fly, down and getup. `phys_audit.js`
  checks it.

## Measured in Roblox Studio (2026-10-27): the sim is calibrated to these

The sim was compared against real Studio frames for three hard effects (a water-dragon spell, a
phoenix dive, Crimson Detonation) and fixed until it predicted Studio. Trust these over any earlier note:

- **ParticleEmitter Size = HALF the drawn width** (Size 4 draws 8 studs). The sim
  draws 2 x Size; builders author the width they want to SEE and
  `effects/roblox_units.py` halves Size on write (`sizeConvention: "roblox"`). A
  builder that writes JSON itself must call `to_roblox_units()`.
- **SurfaceAppearance emissive saturates and never blooms**: white-hot comes from
  Neon or LightEmission particles, never from mesh emissive. Emission colour is
  surface colour x EmissiveTint. Unlit surfaces go much darker at night, so give
  night smoke more emissive.
- **PointLights light surfaces in Roblox, not in the sim**: fade them out, or they
  paint bands on nearby meshes.
- **No solid-core texture on a huge plane** (it becomes a solid disc): `glow_falloff`.
- **Preload every template at join**, not right before play.
- **Mesh upload route: OBJ -> FBX turns meshes 180 deg about Y.** Open Cloud rejects
  .obj, and the obvious Blender conversion (import -Z forward / Y up, export -Z / Y)
  lands OBJ -Z on Roblox +Z, so every mesh came in backwards (the phoenix flew
  tail-first; the dragon led horns-first). Use `sim/mesh/obj_to_fbx.py`, which adds a
  half turn before export. Symmetric meshes hide this, so check orientation with an
  asymmetric one (red block at -Z, blue at +Z).
- **To verify a change in Studio**, export the same JSON as a kit (`sim/studio_kit.js`), capture Studio
  at the same times, and lay the frames side by side: old sim | sim | Studio.

## Learned building 100 anime-style moves (2026-10-27 to 10-29)

Silent failures: each looked fine in one place and broke in another.
- **A CFrame tween turns the SHORT way round** (sim slerp = TweenService), so a
  260 deg spin turns -100 deg and a 720 deg spin does not turn at all. Spin with
  `{"do":"spin", target, axis:"X|Y|Z", rate:deg/s, time}`; it layers over a tween
  or path on the same part. `fxmore.circle()` uses it now.
- **Preload SurfaceAppearance maps BY ID.** `PreloadAsync` on the instance did not
  fetch the ColorMap: a crater plane drew as a solid tinted square until the map
  streamed in. The kit's `M.preload` now asks for every map and MeshId string too.
- **A fresh upload can say "Asset content representation is being generated" for
  30+ min, and Studio keeps that failure for the session.** Generation seems to
  start on the first request. Save, restart the window, run again.
- **Additive white stacks to a blown-out disc on a BIG orb** (a 5-stud spinning orb, a
  16-stud spirit orb). Size the core glow down, colour the swirls (no white start),
  and use a non-Neon body under a spinning textured shell.
- **A thin textured crescent band vanishes;** a wave wants a real crescent-moon mesh
  in Neon (`crescent_wall` in `sim/mesh/make_meshes.py`).
- **Frame strips must preload meshes**: a mesh was fetched only when its part first
  showed, asynchronously, so a synchronous strip never drew a NEW mesh. `index.html`
  now fetches every MeshId on load. `app.ready()` returns a Promise: await it.
- **Fit the camera to the WHOLE action**: half the sim fixes were framing (caster
  cropped at the edge, a blade poking into the lens, a camera inside a domain
  sphere). Check the first and last frame of every camera cut.
- **Luau allows 200 locals per function**: a kit with ~200 instances (a part-built shrine, a giant
  spirit armour) failed to compile. `studio_kit.js` now keeps template instances in a table (`I[n]`).
- **An emitter under an Attachment ignores its Shape**: a Box aura or an Inward sphere of motes all
  spawn at ONE point (an aura's flames were born inside the caster's torso; a "storm" of cut sprites
  became starbursts). Shaped emitters go straight under the Part.
- **Impact frames** (anime white/black flash with silhouettes): Neon dome + floor + Highlights on caster and
  target. A Highlight on a mesh does NOT fill seen from inside it, and Highlights switch a frame before a
  part shows. A two-tone silhouette impact frame on an extreme close-up draws one giant blob: on a
  close-up use solid colour frames. Measured: impact frames in 4 of 4 ultimates and 0 of 9 ordinary moves.
- Sim/kit actions for the set-piece layer: `{"do":"fov", by, i, o}` (FOV punch), `{"do":"overlay", kind:"lines"|"bars"}`
  (ScreenGui focus lines / letterbox), `{"do":"bloom"}`; Highlight Adornee "Foe" = the target (h.target);
  shake + FOV go through one camera driver that removes last frame's offset (an earlier shake drifted).
- Anchored ropes (tendrils, whips) are NOT path+lag (that slides like a serpent): pin the root and
  animate the rope's points as their own paths.
- Two stacked greyscale CCs inverted chroma in the sim (saturation summed past -1); clamped now.
- **A camera CUT during a running camera tween is lost in Roblox** (the tween keeps writing CFrame until it
  ends; the sim cancelled it): kits now cancel the running camera tween on every camera event.
- Frame review: `sim/snap.js` (`eval(await (await fetch('snap.js')).text()); await snap(file, name, times)`).
- `{"do":"timescale"}` sets every emitter's TimeScale; 0 = time stop, live particles hang, and particles
  Emit()ted while frozen are born frozen, so a frozen FLARE hangs as a white blob: emit only sparks/bursts
  in stopped time, or `clear` the flare. Also `{"do":"target","hide"}`; actor `model` = another rig or
  `"@target"` (a copy of the real target, joints driven, real clothes); key `move` (Motor6D.Transform with
  a translation: limbs float off their joints), `scale` (Model:ScaleTo per frame, re-read C0/C1/Size
  after), `fade` (LocalTransparencyModifier).
- `Enum.EasingStyle["Constant"]` errors in Roblox: the kit's easeV treats Constant as a step key and falls
  back on unknown styles.
- Close-ups must allow for the rig's props: a hat or a 6.8-stud cloak fills a 3-stud close-up; keep end
  shots at 4-5 studs and look away from the sun. Sim-snap every opener: a 2-3 stud close-up at
  FORM/CHANT/POINT puts the lens inside the caster.
- Linger smoke from a slam at the target drifts over end close-ups: cut `linger` on non-ultimates.
- A DARK aura must not glow: an additive glow layer over black flames reads as red candy floss. Give a dark
  aura LightEmission 0, so the envelope is a non-additive black haze.
- A Neon core inside an energy dome must take the dome's most SATURATED colour. A pale mix blooms to white
  on every dome; `"noCore": True` drops it for a black dome or a self-lit body.
- The sim renders ForceField material as additive white glare whatever its colour. Judge ForceField domes
  in Studio only. In Studio a ForceField dome shows its colour only when the colour is SATURATED: a pale
  tint draws as clear glass with a white rim, dark crimson reads as a real shell. The polish pass gives the
  shell the most saturated colour.
- A Ball part's inside is culled. For a sky you stand inside, use a mesh sphere in Neon: self-lit, so the
  inside faces read even though their normals point away.
- A world gone dark makes a darkness move unreadable. Make the WORLD pale and colourless and let the
  darkness be the black.
- A split-the-sky shot needs a DENSE cloud deck (~100 puffs, 9-15 studs). Thirty scattered puffs read as
  nothing torn.
- A Neon mesh carrying a soft-glow SurfaceAppearance reads as a blob. A plain Neon mesh shows its silhouette.
- A `path` step rebuilds the part's rotation from its travel direction every frame and keeps only its
  `offset`: a tilt set on the starting CFrame is thrown away. Put the tilt in `offset` (a shuriken volley
  flew edge-on, a dark sliver, until it was).
- Streak particles on a SPINNING part come out as vertical "rain" sticks in Studio. Put the streak on a
  Trail on a separate carrier part that rides the same path without spinning.
- A creature summon in Neon with a big flame emitter on it reads as a yellow cloud. Plain Neon, a small
  emitter, and a REAL mesh of that creature (a dog mesh standing in for a fox read as a blob; a modelled
  fox with tall ears read at once).
- A SurfaceAppearance can only be parented to a MeshPart: on a plain Part Studio refuses the whole kit.
  Use a MeshPart (a cube mesh) for a textured slab. The Lune build_check catches it (it stubs
  CreateMeshPartAsync), and so does `sim/tools/sa_parent_check.py`.
- A SurfaceAppearance texture can draw untextured (pale) for ~1 s the first time its part shows, even after
  a warm play. Draw the part from t=0 somewhere hidden (under the floor) so the texture is in before its beat.

Character moves (caster animation) in the sim and `studio_kit.js`: `def.rig` keys
drive the real caster's Motor6Ds; `def.actors` = runtime clones of the caster (shadow
clones); key `stretch: {RightArm: k | [k, width]}` lengthens/thickens a limb with
the joint end held (exact in Lune); `{"do":"ghost", parts, keep}` = afterimages of
chosen parts; a Highlight with Adornee "Dummy" wraps the caster; `{"do":"face"}`
calls `h.setFace`; `{"do":"hit", damage, knock, reaction, stun, time, ultimate}` goes
to the game's hit system (knock = a deterministic displacement, so effects can be
placed where the target WILL be).

## Learned on a sim-only showcase (disasters on a toy town, MP4 rendered from the sim)

Worth knowing for any "show the effects without Studio" request.
- **`fxpolish.polish()` turns every fire-shell `lumpy_sphere` into a ForceField shell + Neon core, and the sim
  draws a big ForceField as a WHITE BLOB.** A black hole's shock shell and a meteor's fire dome both rendered as
  white ovals. For a sim-rendered video write two files: `<name>.studio.json` with the full polish (right for
  Studio) and `<name>.json` with every step except `domes()` (`smoke(ghosts(auras(craters(d))))`).
- **`TL.flash()` writes Brightness back to 0** on the grade it flashes. If the scene darkens with a grade tween
  (a storm), every flash undoes the darkness: give flashes their own `grade() | {"name": "Flash"}`.
- **A mesh's Size scales its bounding box**, so parts modelled in one shared space (a body, its jaw, its leg)
  stay aligned only if each is placed with `place(origin, centre * K)` and sized `box_of(mesh, K)`.
- **Ragdoll bodies in the sim:** three meshes per body (stand, panic, flail), swapped by Transparency. Fly the
  flail along a `path` with `spin` (deterministic, so the landing spot is known). On landing, lay it flat, emit
  dizzy stars, then swap back to the stand mesh at the landing point (a get-up).
- **Check every camera position against the scene's buildings** before stripping. Four of six first cuts had
  the lens inside a house or a roof filling the frame. A wide set (a 232-stud wave) needs the side camera
  outside its width.
- **A ground plane at y=0.03 z-fights the sim's own floor** at distance (the grass blinked in chunks). Put it at
  y=0.2 and decals at 0.3+.
- **Video:** `app.captureFrame(t, 1920, 1080, q)` POSTed to `/save` runs about 3 frames/s with the tab fronted,
  much slower in a background tab. Start the loop un-awaited in the page (progress in a window variable), wait
  on the frame count from a background shell loop, then `ffmpeg -framerate 60 -i <name>_%05d.jpg` per effect
  plus title cards, concatenated with `-c copy`. A long render can crash the tab (it did at frame 5,343 of
  5,808), so wait on a loop that flags a stall, and resume from the last frame. Retry each frame's POST: a single
  failed fetch killed the first render. Run ffmpeg from Python with `-nostdin`, `stdin=DEVNULL` and
  `capture_output=True`: with inherited handles in a background shell it crashed.
- **A small creature mesh does not scale to a giant boss.** Its 1024 texture bake went scabby and blurry at 30x.
  Build a jointed block version of the design instead, posed by forward kinematics with CFrame tweens, so
  joints can't fight a `swing`.

## Learned putting 20 disaster effects in a real game (2026-11-02)

Sim sheets first, then a real-game capture of every effect. What only the game showed:
- **Build for the camera the game really starts on.** The effects were judged at zoom 165 and the game opens at 90: a dragon at 58 studs flew above the frame. Either keep tall things inside the frustum or ease the camera out for the effect, then give the view back.
- **A kit source past 200,000 characters will not install.** Stepped keyframes and many one-use carriers get there fast: reuse one carrier for every same-look part instead of one per use.
- **Cel smoke at the sim's default colour reads as black blobs from above.** Keep it above about 0.45 grey, at 0.3 transparency, with low LightInfluence, and cut rates hard. Smoke over a pit or a beam hides the effect.
- **Emissive on a textured sheet blows out to a pale wash.** A lava sheet wants 0.5-0.8, with thin cracks: a noise band picks far more of the map than it looks like it should.
- **Judge the real game with Studio focused and not minimised.** Unfocused it drops to a crawl and stills repeat; minimised, screen capture fails. Hide tutorial cards during a capture, and aim drops at the middle of town, not at the crowd.

## RULE ZERO: no shortcuts, ever

**Every effect is built to the best result possible. If an effect needs a
thing, make the thing.** A spell that is a creature gets a real creature mesh;
a weapon gets a real weapon; a book gets a real book; a new look gets its own
texture. Never substitute an existing generic piece (a beam, a blob, a box, a
reused texture) because it is quicker. Shortcuts are exactly what make effects
boring. This overrides time and token budget.

The failure that set this rule: a water-dragon spell shipped as a layered water
beam with a lumpy sphere for a head, when the spell is an eastern water dragon.
It needed a Blender dragon head, a serpentine segmented body that follows the
head's path, water textures for both, and was rebuilt that way (`sim/mesh/make_dragon.py`).

The audit that followed found the same stand-in in 29 effects, so check these first: craters painted as decals and rocks as flat sprites (use `crater()` + `debris()`), props as boxes (books, swords), a named weapon style with no weapons (a three-sword style needs three swords), a lance that is only a beam, a flower spell with petals but no flowers, a punch barrage whose fists are glow sprites. Sprites are fine as a LAYER (gravel, dust, sparks) on top of the real object, never instead of it.

Before calling any effect done, ask of every visible element: **"is this what
the effect actually IS, or a stand-in for it?"** List each stand-in and replace
it (Blender mesh, programmatic texture, new helper, new sim feature) before
rendering. If the sim cannot show what the effect needs, extend the sim.

A VFX effect is not an asset. It is about thirty numbers per layer plus a texture
reference. That single fact decides this skill's whole architecture: effects are
**definitions you own**, and with the generated textures and meshes, so is everything they draw.

---

## The sim: build and judge effects outside Studio

`sim/` is a browser simulator of Roblox's VFX instances with Roblox's own
property names and value types: ParticleEmitter (every property, flipbooks,
all four orientations, shapes, drag, squash, ZOffset, LightEmission blend),
Beam (Bezier from attachment +X/-X, segments, texture modes, scroll), Trail,
Part/MeshPart (Neon, ForceField, TextureID), PointLight/SpotLight, Highlight,
ColorCorrectionEffect, BloomEffect, plus a timeline (emit / set / tween with
Roblox easing / enable / shake). Deterministic: seek(t) replays at 1/60 s, so
frame N always looks the same.

| Path | What |
|---|---|
| `sim/vfxsim.js` | simulation core, no DOM (runs under node), plus `toLuau()` exporter and `fromRecipe()` importer |
| `sim/vfxrender.js` | three.js r128 renderer, bloom + colour-correction post, `metrics()` (luma / sat / >250 fraction) |
| `sim/index.html` | the workbench page (inspector, timeline, JSON, Luau tabs); lists `sim/effects/index.json` |
| `sim/effects/*.json` | effect definitions (recipe codec values, CFrame = [x,y,z,rxDeg,ryDeg,rzDeg]); yours go here too |
| `sim/effects/build_*.py` | parametric builders, one per effect; three worked examples ship |
| `sim/tex/make_textures.py` | the base textures, generated from maths (white + alpha so Color tints them) |
| `sim/mesh/make_meshes.py` | Blender VFX meshes (U along motion, V across), OBJ shared by sim and Roblox upload |
| `sim/serve.py` | local server; `POST /save?name=x.png` writes a strip to `sim/out/` |

**Cheap check loop:** `python sim/serve.py`, open it in a browser Claude can drive,
then one JavaScript call: `await app.ready(); const s = await
app.strip([3,4,6,8,12].map(f=>f/60)); await fetch('/save?name=s.png',
{method:'POST', body:s.png})` and read ONE strip image plus `s.metrics`.
Judge timing on numbers first (flash frames, luma peak), the image once.

**Behaviour marked CALIBRATE in the code is inferred, not measured:** Drag
(halvings per second), Squash exponent, Disc ShapePartial meaning, flipbook
frame order, beam texture v side, VelocityPerpendicular in-plane axes, bloom
threshold scale. Calibrate each against Studio once (same JSON through
`toLuau`, phase-frozen capture, compare) before trusting fine detail.

## Router: which file to read for which job

| Job | Read |
|---|---|
| The quality bar, the pre-recording gate, a target that must react to hits | *The standard* and *A target that reacts like a body* at the top of this file; `sim/effects/fxpolish.py`; `sim/tools/`; `references/HitSystem.luau` |
| Any new effect with NO reference (the normal case) | `references/DESIGN.md` (brief -> corpus skeleton -> style -> beat -> build -> critic loop) |
| Which look: anime / realistic / game | `references/styles/STYLES.md`, then ONE of `anime_cel.md`, `realistic.md`, `stylised_game.md` |
| Timing/structure for a category (slash, beam, impact, explosion, orb, aura, ultimate, elemental, projectile, dash, pickup) | `references/corpus/CATEGORIES.md` and the measured numbers in `references/corpus/STATS.md` |
| The memorable moment | `references/BEATS.md` |
| Checking a built effect | `python scripts/critic_gate.py sim/effects/<x>.json [--metrics m.json]` + the blind review in DESIGN.md |
| Adding to the corpus (your own teardowns of reference clips) | `references/corpus/SCHEMA.md` + `references/corpus/tools/` |
| Worked examples of a full build | `sim/effects/build_explosion.py` (a 14.5 s sky-circle detonation), `build_eclipse_rend.py` (a no-reference slash), `build_riptide_lance.py` (a no-reference beam, uses prop meshes) |
| Effects WITH character animation | `sim/effects/fxlib.py` (R6 `POSES`, `key()`, blocks); `"rig"` block in the effect JSON, parts with `"Follow": "RightHand"` ride the body (emitters auto `LockedToPart`), `{"do": "ghost"}` afterimages |
| Magic spells, swords, more fighting moves | `sim/effects/fxmore.py` (spinning layered `circle()`, `glyphs()`, `gather()`, `trail_kids()`, `sword()`, `enemy()` + `knock()`, `ring_burst`, `smoke`, `decal`) and `fxlib.rig_point()` (where a hand WILL be at a pose, for circles that must spin). Before any strip or video, render each effect once at several times and `await app.ready()`: a mesh or texture first seen mid-strip is missing from that frame |
| Picking a texture (any effect) | the generated LIBRARY, 2,000+ originals (built by *First run*): `sim/textures/lib/` = sprites (14 categories: rings, slashes, sigils, elements, impacts, specks, shards, flares, swirls, stars, cracks, smoke, shapes, masks), flipbooks (13: shockwaves, impacts, fire, smoke, lightning, slashes, water, wind, shards, specks 8x8, magic, ink, cracks; 4x4 = 16 frames unless named 8x8) and beams (16 strip families, most tile in U). Every shape comes in up to four looks with the SAME silhouette per index: `cel` (hard edge, 3 grey levels), `soft`, `glow` (core + halo, LightEmission 1 layers), `ink` (ragged brush); fire also `hot` (pre-coloured). Search: `python sim/tex/lib/find_tex.py slash glow` -> `sim:lib/...` ids; browse `textures/lib/_sheets/*.jpg`. Regenerate/extend: add a family to `tex/lib/sprites.py|flips.py|beams.py`, run `build_library.py`, then `check_library.py` (empty, edge-touching, static, never-fading, near-duplicate). Run the builder from a FILE: Windows multiprocessing cannot spawn workers from a stdin script and respawns forever |
| Anything the effect IS an object (weapon, book, creature, chain, rock, ice, flower) | `sim/mesh/make_props.py` (Blender kit: 5 rocks, crater_rim, rock_spire, rock_fist, ice_cluster, ice_block, katana, swords, spear, axe, water_spear, wave_blade, book parts, flower bloom stages + stem, fist_arm, chain_link, chain_spike, phoenix body/wings/tail, portal_ring; writes `meshes/props.json` sizes + centres) and `sim/mesh/make_dragon.py`; skins in `sim/tex/make_prop_tex.py`; place with `sim/effects/fxprops.py` (`prop()` by model origin, `held()` weapons in a hand by the grip, `crater()` and `debris()` = REAL ground destruction, never decals or sprite rocks alone) |
| Moving objects | sim actions: `path` (Catmull-Rom by arc length; `lag` for serpents and chains, `offset`/`pivot`, `roll`, `spin`), `hinge` (jaws, wings: `axis` X/Y/Z), `toss` (unanchor with Roblox gravity, bounce, settle: debris), `swing` (rotate about a local pivot: book covers, pages, doors). All export to Luau. Hidden-tab renders: wait with a MessageChannel loop, not setTimeout (Chrome throttles timers in a hidden tab to a crawl) |
| Working with a specific reference video | steps 1-6 below |

## HIGH-QUALITY VFX, every time (the authoring route)

The bar: an effect at the level of a pro showcase or an anime set-piece,
built ENTIRELY from your own assets. Harvested packs are a REFERENCE set to
learn from, never shipped or sampled. Blender meshes and maths-made textures
fill every role. Follow these steps in order; skipping one is how the first
attempts came out "not amazing".

1. **Tear down a reference first.** Download it, measure per-frame luma and
   saturation, cut numbered strips at native fps, and write a phase timeline
   with numbers (durations, growth curve, colour hexes per phase, layer list
   with Roblox technique each). Tools: `references/corpus/tools/` (events.py,
   strip.py, measure.py). Keep the heavy files (downloads, frames, strips) in
   your research folder from `LOCAL.md`, never in the skill. Never author a big
   effect from imagination.
2. **Textures from the measured recipes.** `sim/tex/make_textures.py` (on the
   toolkit `sim/tex/vfxtex.py`) implements the texture rules: hard ~1 px edges
   + separate halo, 2-3 cel grey levels with a darker rim, asymmetric shapes,
   4-11 % padding, flipbooks whose COVERAGE IS SOLVED to the measured template
   (frame 0 small, peak t 0.13-0.33, erode from ~0.4, gone by ~0.85). New
   category = new function there. Magic circles: `sim/tex/magic_circles.py`
   (own rune alphabet, 4 separable layers, baked bloom). Cel fire volumes:
   `sim/blender/volume_flipbook.py` (Blender, procedural).
3. **Meshes in Blender** (`sim/mesh/make_meshes.py`): U along the motion and
   tiling, V across, full 0..1 UV. Mesh textures (`mesh_*`) are laid out in
   UV space, not as radial sprites. Roblox has NO mesh UV scroll: meshes move
   by Size / CFrame / Transparency / SurfaceAppearance.Color tweens.
4. **Build the effect as a parametric builder** (`sim/effects/build_*.py`),
   every number from step 1, scaled from one size parameter (R). Layer roles:
   flash, core, body, secondary strokes, ground, residue, screen grade. Big
   moves get the camera, a 1-frame flash, a held whiteout and a cooling
   ColorCorrection; ordinary moves do not (measured: 4/4 ultimates, 0/9 moves).
   Add the effect to `sim/effects/index.json` so the workbench lists it.
5. **Judge in the sim** with ONE numbered strip at the phase times plus
   `metrics()` (flash frames by luma, peak timing). Fix, re-strip. Only then:
6. **Studio:** `node sim/studio_kit.js effects/<e>.json <out>` writes a Studio
   KIT (`<e>.luau` + `<e>.assets.json`), not the plain `toLuau()` module: a game
   script may not write MeshPart.MeshId or SurfaceAppearance.ColorMap, so the kit
   is `buildTemplate(assets, parent)` (EDIT mode, plugin/command bar: meshes via
   CreateMeshPartAsync, textures set, every property write pcall'd and reported in
   `M.PROP_FAILS`) + `spawn(origin, template)` / `play(h)` (RUNTIME LocalScript:
   clones, applies the origin to every part CFrame, moves grades into Lighting and
   removes them after). Upload textures as Image and meshes as Model (FBX from
   `sim/mesh/obj_to_fbx.py`, never the raw .obj; the Open Cloud key is read from
   the environment variable named in `LOCAL.md`), then insert each model once to
   read its inner MeshId (the kit needs the MESH id).
   Before Studio, run Lune: compile check + buildTemplate against Roblox
   reflection: `lune run sim/tools/lune/compile_check.luau <kit>` and
   `lune run sim/tools/lune/build_check.luau <kit>` (run lune from a folder whose
   `aftman.toml` or `rokit.toml` lists it).
   Not exported: the caster rig animation and ghost afterimages.

Self-review before showing anything (from the theory study): peak in the
first ~25 % of life; layers die at different times; flash 1-4 frames, hard
off; dark copy under every bright stroke; white at the peak, colour at the
rims; one dominant hue + a desaturated accent; residue outlives the event;
greyscale check still reads; nothing symmetric; no linear fades.

First full proof: `effects/explosion_crimson.json` (builder
`build_explosion.py`), a 14.5 s sky-circle detonation on a measured
anime-explosion skeleton, all own assets.

---

## The harvester route

**The harvester is a reference and prototype tool, not a pack.** It ships tooling and no
harvested effects. You build your own library, in this order:

1. **Take free VFX packs into your own Roblox account, by hand.** Find a pack on
   the Creator Store (or in Studio's Toolbox) and press its Get / Add to
   Inventory button while signed in. This step cannot be automated: `insert_asset`
   and `InsertService:LoadAsset` both refuse an asset your account does not own,
   with "User is not authorized to access Asset", **even when the listing says
   free**. Free means free to take, not free to load. (Roblox's own "Particle
   Effects" pack, `228304820`, is the one exception measured: it loads without
   being taken, which makes it the test pack.)
2. **Put the pack in a Studio place** (drag it from your inventory into
   Workspace, in any place you have open).
3. **Run the harvester** (`payload.py harvest` + `recipe_server.py`, below). The
   recipes land in YOUR library folder, outside the skill folder. The path is in
   `LOCAL.md` (`ROBLOX_VFX_LIB`).
4. **Classify, find, curate, emit** from your own library: `classify_lib.py`
   tags it, `find_vfx.py` searches it, `audition.py` compares candidates,
   `curate.py` copies the ones a game uses, `emit_luau.py` writes the
   `VFXKit` ModuleScript (`--compact`, and `--data-dir` once a kit nears Roblox's
   200,000-character Source cap; a bigger file installs as NOTHING).

Keep your library private. Using a free pack's assets in your own game is within
the Creator Store terms; extracting their values and textures and redistributing
them as your own pack is a different act.

**Layout.** The skill and a library are separate on purpose: a library holds
extracted packs, so it lives OUTSIDE the skill directory and every script takes
`--lib` (or reads the `ROBLOX_VFX_LIB` environment variable).

```
<skill>/
  SKILL.md          this file
  LOCAL.md          your machine-specific settings (from LOCAL.template.md)
  scripts/          the harvester tooling (below)
  scripts/luau/     codec + harvest + build bodies, assembled by payload.py
  references/       VFXKit.lua, HitSystem.luau, design + style + corpus notes
  sim/              the simulator, texture and mesh generators, gate tools
  work/             scratch payloads, also served over localhost

<your library folder>/     path set in LOCAL.md, outside the skill folder
  harvested/        raw intake from the harvester. Look at it, then promote.
  recipes/*.json    the recipes you kept
  compositions/     optional: timelines you author over your recipes
  index.json        search index, built by classify_lib.py
  .cache/           texture thumbnails + tag caches, all regenerable
```

**Entry points**, all `--lib`-aware:

| Command | Does |
|---|---|
| `find_vfx.py --lib DIR <words> --layered` | find effects by what they ARE |
| `payload.py build --recipe F --target PATH --out work/b.lua` | assemble a build payload |
| `recipe_server.py` | sink for harvests **and** serves `work/*.lua` over localhost |
| `verify_vfx.py --lib DIR --quiet` | defect checks; `--self-test` proves they can fail |
| `classify_lib.py --lib DIR` | (re)build `index.json`; `--sheet ring` audits labels |
| `payload.py harvest --root PATH --out work/h.lua` | harvest a pack out of Studio |
| `assemble_kit.py`, `contact_grid.py`, `fetch_tex_hires.py` | build a game's kit from many recipes, see a whole kit on one sheet, pull high-res thumbnails of a flipbook |

**Before touching Studio**, confirm your Studio bridge is actually live. A
connected plugin and a working one are different things. With Roblox's official
Studio MCP (recommended), run a trivial `execute_luau` (`return 1`) and take a
`screen_capture`; where this file says `capture_screenshot`, that is the official
server's `screen_capture`. With the older third-party `robloxstudio-mcp` server:

```bash
curl -s localhost:48741/health
```

`"pluginConnected": true` is the only signal that means anything there. If that
looks fine and tools still time out, see *"When the MCP is connected but every call
times out"* below.

**To build and judge effects from a library**, go to *"Previewing a harvested
recipe"*. To add packs to one, go to *"Harvesting a pack"*.

---

## The one idea the harvester is built on

**Do not generate particle parameters. Retrieve them.**

(For shipped, high-quality work this is superseded by the authoring route above: the sim makes
generated parameters verifiable offline, and the generated textures and meshes make every asset yours.
Retrieval stays the fast path for prototypes and placeholders.)

Generating a good emitter from a text prompt is unverifiable offline, because
nothing outside Roblox simulates a ParticleEmitter. Retrieving an effect a human
artist already tuned is trivially verifiable and immediately correct. This is the
same T1/T2 logic that makes Creator Store audio the right answer over generated
SFX.

What makes it a skill rather than copy-paste is the layer on top:

```
free VFX pack in Studio
   -> harvest.lua (explicit property walk)  -> recipe JSON (yours, portable)
   -> tune live in Studio, harvest back     -> recipe JSON (updated)
   -> emit_luau.py                          -> VFXKit ModuleScript
   -> VFXKit.build(name, part, {scale, tint, lifetime_mul, rate_mul, offset})
```

Retrieval gives you an explosion. The transform layer gives you "that explosion,
0.6 scale, tinted green, fired at this attachment on this event".

**This skill is the harvester, not the harvest.** Using free pack assets in your
own game is within the Creator Store terms. Extracting their values and
redistributing them as your own pack is a different act, and the textures are
unambiguously someone else's work. So the skill contains the tooling and each
user builds their own library from packs in their own account.

---

## Read this first: fifteen things that will bite

**1. The MCP's generic property reader sees 18% of a ParticleEmitter.**
`get_instance_properties` and `get_class_info` both return the same nine-field
generic view: `Size`, `Rotation`, `Transparency`, `Color`, `Enabled`,
`Brightness`, Name/ClassName/Parent. **Missing: `Rate`, `Lifetime`, `Speed`,
`SpreadAngle`, `Drag`, `Acceleration`, `Texture`, `LightEmission`,
`EmissionDirection`, `Shape`, `ZOffset`, `Squash`, `FlipbookMode`,
`LockedToPart`** and more. Measured: 6 of 31 real properties. Harvest through
those tools and every recipe looks populated and is three quarters empty,
silently. **Always harvest with `execute_luau` and an explicit property walk**
(`scripts/luau/harvest.lua`). `verify_vfx.py` fails a recipe with a short
property set for exactly this reason.

**2. FIVE stock particle textures exist, and one obvious-looking path is a
trap.** This said "only three" until a real pack was harvested. The first pass
only probed `textures/particles/*.dds` and never looked in `textures/` itself,
so two live paths were being hard-failed as nonexistent. Measured by rendering
each one:

| Path | Looks like | Good for |
|---|---|---|
| `textures/particles/sparkles_main.dds` | soft 8-point star | embers, motes, magic |
| `textures/particles/fire_main.dds` | noisy orange flame | fire bodies, explosions |
| `textures/particles/smoke_main.dds` | soft round puff | smoke, dust, glow cores, auras |
| `textures/explosion.png` | puffy lit explosion cloud | blasts, impacts, cartoon fire |
| `textures/sparkle.png` | hard 8-point star, dark rim | sharp sparks, hit flashes |

**`rbxasset://textures/smoke.png` renders NOTHING** — and Roblox's own
"Particle Effects" pack (`228304820`) ships a Smoke layer pointing straight at
it. A first-party pack contains a permanently invisible emitter. So do
`textures/fire.png` and `textures/particle.png`. Everything under
`textures/particles/` other than the three above (`explosion01_*`,
`light_diffuse`, `smoke_dust`, `burst`, `slash`, `glow`, `star`,
`sparkles_bright`) is also dead.

A wrong texture path is an invisible emitter, not an exception. `verify_vfx.py`
names the three measured-dead paths explicitly rather than reporting them as
generic unknowns, because "not in the stock set" reads like a false positive
when the path came out of a Roblox pack.

**3. An Attachment under a Model or Folder has no world position.** Build targets
must be a `BasePart`. Parent an Attachment anywhere else and the emitters build
silently at the world origin: the effect "works", it is just nowhere near the
thing it belongs to. `VFXKit.build` asserts on this.

**4. A Sphere-shaped emitter on an Attachment spawns from a near-unit volume.**
There is no emitter-size property. On a character that means every particle is
born *inside* the torso and is occluded by it. To surround a character the
particles must either be big enough to overlap the silhouette or be given enough
outward speed to escape it. Use both for an aura.

**5. `capture_screenshot` needs the Studio window FOREGROUNDED, not merely
un-minimised.** A minimised window fails with *"Ensure the Studio viewport is
visible... Known Roblox bug: capture may fail if viewport renders a solid
color."* The message blames the viewport colour. It cost three wrong hypotheses
(backdrop size, `TimeScale`, an over-bright PointLight) before checking
`IsIconic`.

`IsIconic == false` is **not sufficient** — a restored-but-background window
still times out. What reliably works is maximise plus foreground:

```powershell
[W]::ShowWindow($h, 3)          # SW_MAXIMIZE
[W]::SetForegroundWindow($h)
```

The solid-colour failure is real too, so keep some sky or ground in frame rather
than filling it with one flat backdrop.

**6. `execute_luau` silently drops EVERY print if the script yields at all.**
Not just prints after a trailing wait: a script whose *first* statement is a
yielding call (`InsertService:LoadAsset`, `GetKeyframeSequenceAsync`) returns
`success: true` with an EMPTY output array, losing prints that ran long before
the return. "Keep the waits short" does not help when the yield is the work.

The fix is to stop using the return channel for anything that yields: do the
work in `task.spawn`, write progress into a `StringValue`, and read it back in a
**second** `execute_luau` call.

```lua
local sv = Instance.new("StringValue"); sv.Name = "__probe"; sv.Parent = game.ReplicatedStorage
task.spawn(function()
    ...                       -- yields freely
    sv.Value = "DONE :: " .. result
end)
return "spawned"              -- returns immediately, output intact
```

Because it is written on every iteration it also survives a script that dies
half way, which a print does not.

**7. A burst layer with `Rate > 0` bursts AND streams forever.** The commonest
authoring slip, and it reads as "the effect never stops". `VFXKit.build` forces
`Rate = 0` on any layer whose emit mode is `burst`, and the verifier fails it.

**8. Dark smoke on a dark backdrop is invisible, and that is a staging artifact,
not a bug in the effect.** Judge every effect over BOTH a light and a dark
surface before changing a value. A smoke layer was nearly deleted as "not
working" when it was reading perfectly well against the ground.

**9. Real packs parent emitters straight to a Model, where they render
nothing.** Measured on Roblox's own `228304820`: `Model 'Particles'` with three
ParticleEmitters as direct children — no Attachment, no BasePart anywhere. A
ParticleEmitter under a Model has no world position and does not draw at all.
The pack is a *bag of parts* meant to be dragged onto something, not a working
effect. So **an inserted pack looking dead in the viewport tells you nothing
about the recipes inside it**; harvest first and judge after the rebuild.
`harvest.lua` records `parent_class` and `renders_in_place: false`, and the
verifier warns rather than fails, because the values are perfectly good.

**10. Setting `CurrentCamera.CFrame` in edit mode does not stick.** Studio's own
camera controller overwrites it between `execute_luau` calls, so a rig staged at
a fixed world position is often out of frame by the time you capture. Do the
opposite: read `CurrentCamera.CFrame`, then place the rig at
`cf.Position + cf.LookVector * d` and spread it along `cf.RightVector`. Screen
order is then left-to-right in the order you place, which is what makes a
labelled contact sheet trustworthy.

---

**11. `GetFullName()` IS NOT UNIQUE, and using it as a grouping key loses
recipes silently.** Ten sibling Parts all called `Part` under one Folder return
the *same* string. Keying groups on it merges unrelated effects into one giant
recipe AND makes them overwrite each other on write. Measured on a real place:
**366 of 583 recipes vanished**, and what survived included 40- and 55-layer
"effects". Key groups on the **instance itself**, then disambiguate the recorded
path with a `#n` suffix. The sink refuses to overwrite a file whose
`source_path` differs, as a second line of defence.

**12. `PostAsync` refuses a large body, and the fallback print is invisible.** A
1447-recipe pack encodes to ~2MB and the POST throws. The `pcall` catches it,
the code falls back to chunked printing — and if the harvest is running inside
`task.spawn` (which it must be, see trap 6) those prints are dropped too. The
pack reported *"harvested 1447"* and wrote **nothing**. Post in batches of ~40,
and **return the count that reached disk, never the count that was scanned.** A
harvester that reports what it walked rather than what it saved is lying by
construction.

**13. Most pack containers are named `Part`, `Model` or a number.** 61% of
emitters in a real 3100-emitter place. Naming recipes after the nearest
container yields hundreds of files called `Part.json` — complete, verified, and
impossible to search, which is the same as not having harvested it. Climb past
generic names to the nearest ancestor a human actually named, but **never as far
as the harvest root** or the whole pack collapses into one recipe.

**14. Half of what is sold as a "VFX pack" is a TEXTURE LIBRARY.** Shape:
`Part '78'` -> `Attachment` -> `ParticleEmitter 'Images/Lightning'`, one emitter
each, hundreds of them. Single-layer recipes are **correct** here, not a grouping
bug — and the only human-meaningful name is on the **layer**, not the container.
So when the container name is junk and the recipe has one layer, name it from the
layer (`Images/Lightning` -> `Lightning`); when the layer is called `Texture`
too, fall back to the texture asset id, which is at least unique and matches back
to the image. That turned 1660 unfindable files into 1124 human-named ones.

**15. A harvested effect is tuned for the stage it was harvested against, and
`LightEmission = 1` is the trap.** It makes a ParticleEmitter quad ADDITIVE: it
adds to what is behind it instead of covering it. Most packs are shot against a
dark stage, where that reads as glow. Put the same effect over a pale
environment - white stone, snow, an overcast sky - and every quad saturates to
flat white across its whole area the moment it is drawn, because the background
already sits near the top of the range.

Measured in a pale arena map: a finisher hit put **44% of the frame at full
saturation** for a fifth of a second, blanking both fighters at the exact
instant the player needed to see the hit. Two obvious fixes did nothing, and
both were the wrong shape of fix:

| change | frame fully saturated |
|---|---|
| as harvested | 44.1% |
| flash + core quads cut 2.7x | 44.1% |
| spark count 44 -> 24, sizes cut | ~40% |
| pulse lights 9/14 -> 3.0/4.5, ranges halved | 32.5% |
| **`LightEmission` 1 -> 0.35-0.55** | **15.4%** |

Shrinking the quads could not help, because **the saturated area is set by
coverage, not by any single quad's size** - and coverage barely changed.

Two rules fall out of this:

- **Judge a wash by what it is washing.** A floor going evenly white with its
  texture gone is a light or a blend mode. A burst of quads is not even: it has
  edges and spikes. Look at the peak frame at full resolution before changing a
  number, and measure saturation (`fraction of pixels > 250`) rather than
  eyeballing brightness - a pale arena reads as 4% at rest and 44% at peak, and
  the difference between those two is the whole diagnosis.
- **Check the pulse lights against the constant ones in the same file.** One
  build shipped pulse peaks of 9 and 14 alongside constant glows of 2.2 and 3.0. That
  gap was not a decision, it came straight from the harvest. Anything above about
  4 will wash a pale scene on its own.

**16. A harvested LAYER OFFSET can be structure, and the engine scales it.**
Every layer records where its emitter's attachment sat in the pack. For most
packs that is zero or a small tuning nudge; for a BEAM pack it is the far end of
the beam. `Lava-01` layer `#1` (FireSpecs1) sits 6.25 studs out, and
`Lighting-01`'s `Lightning` layer hangs 9.9 up. The engine multiplies layer
offsets by the element's `scale`, so at depth-4 scales the embers of every fire
stream landed **15-27 studs from their own effect** - a detached clump of specks
floating over the caster, which reads as a separate bug and is not.

Two ways out, both used: select a zero-offset twin where the pack has one
(`Lava-01` `#6` is `#1` with offset 0, byte for byte), or set **`centred: true`**
on the recipe element, which builds every layer on its anchor and ignores the
harvested positions. It is opt-in, so existing compositions are unchanged. Worth
writing a small checker that fails on any selected layer more than 0.05 studs off
its anchor, for any composition set that selects layers by hand.

**17. A ring costs `segments` Neon parts, so size its segments by RADIUS.** Rings
are built as a loop of parts, not one mesh. Setting segments by
depth gave a 1.6-stud heal ring the same 66 parts as a 15-stud
shockwave; a regeneration heal that spawned a fresh ring set every beat built
2473 instances for one cast. `24 + 2.4 * radius` (capped at 64) stays smooth at
every size, and a repeating ring should be RE-CUED (show / radius / fade on the
same id) rather than rebuilt - the timeline drops finished tracks, so a later
cue takes over cleanly as long as two uses of one ring do not overlap.

**18. A composition that draws its effect with Parts is not using this skill.**
The engine CAN build Neon rings, part groups and part-segment bolts, and it is
tempting to build the "structure" of an effect (shock rings, pillars, sigils,
bolts, walls) that way and only sprinkle harvested emitters on top. That is
generating, not retrieving. One large effect set did it: 12 of 1813 library
recipes used, 1,696 part-built elements, and all of it was rejected on review. The
rebuild found a harvested effect for every one of those roles once someone
actually looked (flat shockwave textures, magic circles, tornado loops, frost
shells, aura rigs, beam ribbons, toon bolt sprites). Rules that fell out:

- **Survey before you build**: list the library's effects by pack and name
  (index.json is keyed by FILENAME - joining on the display name drops whole
  packs), audition candidates per role side by side, normalised to one size
  (packs are authored from dot-sized to 35 studs), and write the choice down as
  a role map in data.
- **Audit a candidate at SEVERAL phases.** Realistic-Explosion-01 is a white
  flash for three frames and an orange fireball after; judged at 0.3s it went
  into every element's release, and put fireballs over water auras.
- **A harvested floor wave is a FILLED disc**, where a ring was an outline:
  the same radius covers several times the screen. Size them ~1.3r, not 2r.
- **Count, and gate**: harvested elements vs parts per effect; fail the build
  on any visible part that is not an invisible carrier or a copy of the character.

**20. A tint cannot recolour a texture that carries its own colour.** Tint
multiplies the Color property; the texture multiplies after it. WaterBurst's
`ToonLiquidColor` sheet is baked blue, so "gold honey" rendered murky green and
"pink cake" stayed blue, while its grey `ToonLiquidAlpha` twin tinted perfectly.
A layer whose harvested Color is BLACK (Portal-01's `Portal`) cannot be tinted
at all. Measure each kept layer's texture (the `.cache/tex` PNG) before choosing
a tint, and keep only the grey layers of anything you recolour.

**19. A Roblox script Source must be under 200,000 characters.** Assigning a
longer string throws `Unable to assign property Source`. A shipped effect set
with many harvested recipes crosses that fast (54 recipes: 356K). Split data into
child ModuleScripts holding JSON strings and decode them lazily.

### Element kinds (engine.lua)

| kind / field | What |
|---|---|
| `beam` | one harvested **Beam layer** (`recipe`, `layer`) wired between `from`/`to` anchors (+offsets) or moving parts (`parent`/`to_parent`); `width_mul`, `tint`. Before this no harvested Beam could be used at all. |
| Beam layers **inside** a recipe | wired automatically from the `endpoints` offsets the harvester recorded (aura rigs: floor emitter + rising beams). |
| `chain` | one harvested recipe strung at `points` hosts between two anchors, `jitter` - a line drawn by the harvest's own effects (lightning bolts). |
| `centred` | recipe field: build every layer ON its anchor, ignoring harvested layer offsets (trap 16). |
| `rate_mul`, `rate_cap` | stream a harvested effect at a multiple of its OWN pack rate (`harvested_rate` survives a burst harvest), capped. |

---

## Compositions (optional, you author them)

A recipe is one harvested effect on one part. A **composition** is a timeline over
several of YOUR recipes plus simple geometry, for effects like "orb forms in the
hand, swells, pulses, releases". The skill ships the engine, not any compositions:
you write the JSON yourself, against recipes from your own library.

```jsonc
{
  "name": "my_effect",
  "title": "My Effect",                  // on-screen button label (emit_scenes.py)
  "duration": 3.0,
  "elements": [
    {"id": "core", "kind": "recipe", "recipe": "MyRecipe",   // a file name in your library
     "anchor": "A_Hand", "scale": 0.8, "layers": ["Core", "#3"]},
    {"id": "ring", "kind": "ring", "anchor": "A_Ground", "radius": 2, "segments": 32}
  ],
  "timeline": [
    {"t": 0.0, "id": "core", "act": "enable", "on": true},
    {"t": 1.2, "id": "ring", "act": "radius", "from": 1, "to": 12, "time": 0.6}
  ],
  "camera": {"look": "A_Chest", "offset": [-12, 6, -18], "fov": 50}   // edit mode only
}
```

- **Element kinds:** `recipe`, `beam`, `chain`, `ring`, `part`, `light`, `group`,
  `bolt`, `trail`, `clone`/`model` (see the kinds table below and `engine.lua`).
- **Cue acts:** `emit`, `enable`, `show`, `hide`, `destroy`, `regen`, `warp`,
  `scale`, `radius`, `fade`, `light`, `spin`, `fly`, `spiral`, `burst`,
  `stagger`, `move`. Cues take `t`, `id`, `act`, and `time` / `from` / `to` /
  `style` (an easing name) where they animate.
- **Anchors** are a name (`A_Ground`, `A_Feet`, `A_Waist`, `A_Chest`, `A_Head`,
  `A_Air`, `A_Sky`, `A_Hand`, `A_Far`) or a literal `[x, y, z]`. In play mode a
  literal is character space: x right, y up, -z forward, from the floor point
  under the character. The edit stage (`stage.lua`) builds a dummy and the same
  anchors so what you judge in edit mode is what the runtime builds.
- **Edit-mode loop:** `compose.py my_effect.json --lib <lib> --freeze 0.45 --out
  work/s.lua`, run the payload, screenshot, then repeat at other phases.
  `stage.lua` moves the Baseplate and spawn, so run it only in a scratch place.
  `compose.py my_effect.json --self-test` proves the composition checks can
  fail.
- **Shipping:** `emit_scenes.py --lib <lib> --comps <your compositions folder>
  --out-dir work` writes a `VFXScenes` ModuleScript (compositions plus their
  de-duplicated recipes) and a `VFXDemo` LocalScript with one key and button per
  composition (the first eight get keys 1-8).
- Beware trap 18: a composition that draws its effect with Parts is generating,
  not retrieving. Use the engine's part kinds for glue, and harvested recipes
  for the visible effect.

## Scale: harvest wide, ship narrow

A real harvest is bigger than you expect. One afternoon over 13 free packs
produced **1813 recipes / 2238 layers**, all verified, with one genuine failure.

**Do not emit the whole library.** `emit_luau.py` inlines every recipe into one
ModuleScript; at this size that is a projected **4.7MB** of Luau, which is not a
thing you put in a game. The library is an *archive to search*, and `VFXKit` is
the *subset you chose*. Curate to the handful an effect actually needs, then
emit.

Expect the shape of a big harvest to be: a long tail of single-layer texture
entries, a small band of genuinely layered effects (153 of 1813 here), and a
handful of Beams. The layered ones are where the craft is; the tail is a
lookup table.

## The verify loop

Nothing offline simulates particles, so the gate is Studio itself, in **edit
mode** (no Play required, confirmed working).

**Phase-frozen capture is the technique that makes this practical.** A burst
lasts under a second, so a screenshot is a coin flip. Instead: emit, `task.wait`
the exact age you want to inspect, then set `TimeScale = 0` on every emitter.
The simulation freezes and stays frozen until you set it back to 1, so the
capture lands on the phase you asked for, every time.

```lua
for _, e in ipairs(handle.emitters) do e.TimeScale = 1; e:Clear() end
handle.emit(1.0)
task.wait(0.22)                       -- the phase you want to judge
for _, e in ipairs(handle.emitters) do e.TimeScale = 0 end
-- now capture_screenshot
```

Sample at least an early phase (is the flash reading), a mid phase (is the shape
right) and a late phase (does it have a tail, or does it just stop).

**The contact sheet ranks candidates. Your eye decides.** No metric in
`verify_vfx.py` judges whether an effect looks good, and none can. What it
catches is the class of defect a still cannot show you: truncated property sets,
emitters transparent for their whole life, burst layers that stream, texture
paths that render as nothing, sequences that do not span t=0..1, portability
flags that contradict the texture refs.

On harvested recipes it also raises two **warnings that are a work queue, not
defects**: layers whose emit mode was inferred rather than recorded, and layers
the source pack had parented somewhere they could not render. Both are things
only a human can settle.

```bash
python scripts/verify_vfx.py --lib DIR --quiet     # your harvested library
python scripts/verify_vfx.py work/harvested/SomePack.json   # one file
python scripts/verify_vfx.py --self-test  # prove the checks can fail (10/10, no library needed)
```

---

## Files

| Path | What it does |
|---|---|
| `scripts/luau/codec.lua` | Typed round-trip between Roblox values and JSON. One definition, prepended to every payload. |
| `scripts/luau/harvest.lua` | Explicit property walk over a container. The only correct way to read an emitter. |
| `scripts/luau/build.lua` | Recipe to live instances in Studio, with transforms. |
| `scripts/payload.py` | Assembles codec + body + substitutions into one payload. `--sink` sets the POST target. |
| `scripts/recipe_server.py` | Localhost sink AND payload server. Harvests POST here; `GET /payload/<f>.lua` serves `work/` for `loadstring`. |
| `<library>/harvested/` | Raw intake (or `work/harvested/` if no library path is set). Harvests land here, never straight in `recipes/`. Promote by hand after looking. |
| `scripts/emit_luau.py` | Recipe JSON (`--lib DIR`) to the shippable `VFXKit` ModuleScript. |
| `scripts/verify_vfx.py` | The checks, plus the sabotage self-test. `--lib` to point at your own library, `--quiet` for failures only. |
| `scripts/classify_lib.py` | Tags a harvested library so it can be searched: fetches textures, reads motion from values and shape from pixels, writes `index.json`. `--sheet ring` to audit. |
| `scripts/find_vfx.py` | Search the index by what an effect IS. `--layered`, `--portable`, `--tag`, `--json`. |
| `references/VFXKit.lua` | GENERATED by `emit_luau.py`. The copy in the skill is an empty kit; yours holds the recipes you emit. Drop in ReplicatedStorage. |
| `references/CharacterVFX.server.lua` | Worked example: aura on spawn, impact burst on landing. |
| `scripts/compose.py`, `scripts/emit_scenes.py`, `scripts/luau/engine.lua`, `scene.lua`, `runtime.lua`, `stage.lua`, `demo_controller.lua` | The optional composition engine: timelines over recipes you author yourself (see *Compositions* below). |
| `scripts/audition.py` | Candidates for ONE role side by side in ANY place (`--at x,y,z`, empty `Workspace.__VFXStage`), normalised to one size, slot bars counted L->R. Never runs stage.lua. |
| `scripts/curate.py` | Copy the recipes a game uses into the game by role: `NAME=STEM|layers*countmul@burst|@loop`. `@burst`/`@loop` fix the harvested emit mode, because `handle.emit()` fires only burst layers and `setEnabled` only continuous ones (11 of 19 effects were silently dead in one real game). Then `emit_luau.py --lib <game>/vfx/recipes`. |
| `LOCAL.md` | Your machine-specific paths. Never shared. |

---

## Harvesting a pack

**Status: the harvester has been run end to end on a real third-party pack and
the round trip is lossless.** Measured on Roblox's own "Particle
Effects" (`228304820`): harvest -> JSON -> rebuild, then a property-by-property
diff of the rebuilt emitters against the originals — **84 of 84 values
identical** across all 31 properties x 3 layers, plus a side-by-side
phase-frozen capture that is indistinguishable. The remaining unknown is pack
*shape*, not fidelity.

### Getting the pack in front of you

**`search_assets` is a dead end. Do not spend time on it.** Through an MCP it
typically returns

```
{"errors":[{"code":0,"message":"Scope not authorized."}]}   # HTTP 403
```

against `/toolbox-service/v2/assets:search`, and renaming the API-key variable
buys nothing. A new Open Cloud key with Creator Store scope would be needed.

**You do not need one.** The endpoint Studio's own toolbox uses takes **no auth
at all**:

```bash
curl "https://apis.roblox.com/toolbox-service/v1/marketplace/10?limit=20&keyword=vfx%20pack&sortType=3"
```

```bash
curl "https://apis.roblox.com/toolbox-service/v1/items/details?assetIds=ID1,ID2"
```

`marketplace/10` returns asset IDs (10 = Model) with a `nextPageCursor`;
`items/details` returns name, creator, `createdUtc`, `categoryPath`,
`fiatProduct.isFree` and `capabilities.shouldSandbox`. That is everything
`search_assets` would have given you.

**The real blocker is insertion, not discovery.** `insert_asset` and
`InsertService:LoadAsset` both fail on an unowned Creator Store asset with
**"User is not authorized to access Asset"** — and this is true even when
`isFree: true` and `purchasable: true`. Free does not mean loadable. The asset
has to be **taken into your account first**, through the Creator Store or the
Studio toolbox, by you, by hand. No script can do that step for you.

Measured across 33 free VFX packs: exactly one loaded without being acquired —
`228304820`, the Roblox-owned one, the only result in the whole sweep with
`shouldSandbox: false`. **Sort candidates by `shouldSandbox` and expect
everything `true` to need acquiring.** So the honest first step of a real
harvest is: *take the packs into your account*, then harvest.

### The run

1. **Start the sink.** It is the real output path — chunked printing works for
   three recipes and falls over for two hundred, and a truncated recipe looks
   exactly like a valid one.

   ```bash
   python scripts/recipe_server.py          # lands in <ROBLOX_VFX_LIB>/harvested
   ```

   It lands harvests in `harvested/`, not your curated `recipes/` folder, on
   purpose. A sink pointed at `recipes/` makes thirty unlooked-at recipes
   indistinguishable from the ones you chose. Promote by hand.

2. **Assemble the payload.**

   ```bash
   python scripts/payload.py harvest --root Workspace.SomePack --out work/h.lua
   ```

3. **Run it via `loadstring`, not by pasting.** `loadstring` **is** available in
   plugin context (measured), and the sink serves `work/*.lua` over localhost,
   so payload size stops being a constraint entirely:

   ```lua
   local src = game:GetService("HttpService"):GetAsync("http://127.0.0.1:48752/payload/h.lua")
   local fn, err = loadstring(src)
   if not fn then print("COMPILE_ERROR " .. tostring(err)) return end
   return fn()
   ```

   Expect `HARVEST_POSTED recipes=N len=M`. If the sink is down it falls back to
   chunked printing and says so, so a forgotten sink is a slow path, not a
   silent truncation.

4. **Verify, then curate, then promote.**

   ```bash
   python scripts/verify_vfx.py --lib "<your library>/harvested" --quiet
   ```

5. Move the keepers from `harvested/` into `recipes/`, run
   `classify_lib.py --lib <your library>`, then `emit_luau.py --lib
   <your library>/recipes` (or `curate.py` first, for a game-sized subset).

**Harvest at the container level, never the individual emitter.** A real effect
is three or four layers (a fast bright core, a slower body, high-drag sparks, a
brief light). Index single emitters and you get a bag of parts with no memory of
what they belonged to.

### What the harvester infers, and why you must look

A pack records **no emit metadata**. It ships emitters `Enabled = false` with a
live `Rate`, which means "turn me on for a moment" — a one-shot in everything
but name, with the window nowhere in the data. So `harvest.lua` guesses:
`count = clamp(round(Rate * 0.1), 1, 250)`, and marks the layer
`"inferred": true` with `burst_window` and `harvested_rate` both kept so nothing
is silently lost. The verifier **warns** on every inferred layer.

Treat that warning as the curation queue. On `228304820`, `Rate = 1000` became
`count = 100`; whether the artist meant 40 or 400 is not recoverable from the
asset, only from looking at it.

### Pack shapes that break grouping

`containerOf` walks to the nearest `Model` or `BasePart`. Measured and predicted
failures:

| Pack shape | What goes wrong | What to do |
|---|---|---|
| **Emitters parented straight to a Model** (MEASURED on `228304820`) | grouping is right, offsets all read `[0,0,0]`, nothing renders in place | correct, not a bug. `parent_class` + `renders_in_place` are recorded; the rebuild puts them on a BasePart and they come back exactly |
| Ten unrelated effects under one Model | all collapse into one giant recipe | group by the nearest ancestor that has a sibling, or split on Attachment when a Part carries several unrelated ones |
| Emitters parented straight to a Part | offsets all read `[0,0,0]` | correct: a Part-parented emitter has no attachment offset |
| Nested Models (effect inside a prop inside a kit) | recipe named after the wrong ancestor | name from the outermost Model whose descendants are ALL vfx classes |

Only the first row has been seen for real. **Do not theorise about which one you
hit. Dump the tree and look** (`get_descendants` with a `classFilter`, or a Luau
walk printing `ClassName/Name/Parent.ClassName`). The input is fully visible.

**Beam and Trail need structure, not values.** `Attachment0`/`Attachment1` are
instance refs, recorded as `{"Ref": "<full name>"}`. Rebuilding means creating
two attachments on the target and pointing the Beam at them, so a Beam recipe
needs an `endpoints` block naming the two offsets. That block does not exist yet
because no Beam has been harvested. Add it when the first one arrives, do not
design it in advance.

**Decide texture provenance at ingest, and expect most packs to fail it.** Good
packs ship their own uploaded textures, so most harvested recipes will come back
`texture_portable: false`. That is fine for use in your own game and it is the
constraint on giving the library away. Sort by it early so the portable ones are
findable. Note that `texture_portable: true` means only *"every ref is an
`rbxasset://` path"* — it does **not** mean the paths resolve. `228304820`
harvested as portable and one of its two textures is dead.

**Curation is the part that is NOT mechanical.** Harvesting thirty recipes
yields thirty recipes, not thirty good ones. Nothing here judges taste. Capture
a preview per recipe, look at them, and delete the dross before indexing.

**If free-pack quality does not clear the bar, the skill does not die.** It
degrades to authoring and applying recipes by hand in the recipe format below.
Harvesting is the accelerator, not the foundation.

---

## When the MCP is connected but every call times out

Costs an hour if you have not seen it. `/health` says `pluginConnected: true`
and every tool call returns *"Studio plugin connection timeout"*.

**Applies to the third-party `robloxstudio-mcp` server: two copies are running.** The second one does not enter
proxy mode as intended: `listenWithRetry(app, host, 48741, 5)` succeeds on
**48742**, so it believes it is primary and never promotes. Meanwhile the Studio
plugin only ever polls **48741**. Your tools talk to one server; the plugin
talks to the other, and neither reports anything wrong.

```bash
curl -s localhost:48741/health; curl -s localhost:48742/health
```

Two `"status":"ok"` replies with only one showing `pluginConnected: true` is the
signature. Then:

1. Kill the server holding the port the plugin is on — the one your tools are
   NOT attached to. Killing yours ends the session's MCP.
2. **A raw TCP forwarder from 48741 to your port is enough**, because the plugin
   reconnects to whatever answers on 48741.
3. **The plugin will still show as disconnected.** `GET /poll` does *not*
   register an instance — only `POST /ready` does, and the plugin sends that
   once at startup. Register it yourself, using the `instanceId` its polls
   carry:

   ```bash
   curl -X POST http://localhost:<yourport>/ready \
     -H "Content-Type: application/json" \
     -d '{"instanceId":"<from the /poll query string>","role":"edit"}'
   ```

An ESTABLISHED TCP connection and a 200 on `/poll` both look healthy while the
bridge is doing nothing. `pluginConnected` in `/health` is the only signal that
means anything.

## Previewing a harvested recipe

The loop for judging one recipe out of a library. Everything here is measured;
the traps referenced are the numbered ones above.

1. **Sink up, payload assembled.** The sink also serves payloads over localhost.

   ```bash
   python scripts/recipe_server.py --out "<lib>/harvested"
   ```

   ```bash
   python scripts/payload.py build --recipe "<lib>/recipes/X.json" --target "Workspace.__VFXTarget" --out work/b.lua
   ```

2. **Stage a target RELATIVE TO THE CAMERA.** Setting `CurrentCamera.CFrame` in
   edit mode does not stick (trap 14). Read the camera, then place the part at
   `cf.Position + cf.LookVector * d`. The target must be a `BasePart` (trap 3).
   Put a mid-grey backdrop behind it but keep some sky or ground in frame, or the
   capture fails on the solid-colour bug (trap 5).

3. **Run it via `loadstring`,** not by pasting:

   ```lua
   local fn = loadstring(game:GetService("HttpService"):GetAsync("http://127.0.0.1:48752/payload/b.lua"))
   return fn()
   ```

4. **Emit, then phase-freeze, then capture.** Use the emit count the recipe
   carries, not a number you invented:

   ```lua
   for _, e in ipairs(emitters) do e.TimeScale = 1; e:Clear() end
   for _, e in ipairs(emitters) do e:Emit(e:GetAttribute("EmitCount") or 20) end
   task.wait(0.22)                                   -- the phase you want
   for _, e in ipairs(emitters) do e.TimeScale = 0 end
   ```

   Sample early / mid / late. Maximise and foreground the Studio window first
   (trap 5) — `IsIconic == false` is not enough.

**What you are looking for, beyond "does it look nice":**

- **Is the emit count sane?** Almost every harvested recipe is `emit-inferred`:
  the pack recorded no burst window, so the count is a guess from `Rate * 0.1`
  with `harvested_rate` kept beside it. A faithful recipe with an invented count
  can be five times too dense and still pass every check. **This is the single
  most likely reason a harvested effect looks wrong**, and only your eye finds it.
- **Does it read against BOTH a light and a dark surface?** (trap 8)
- **Does it stop?** A burst layer with `Rate > 0` streams forever (trap 7).

Fix by editing the recipe JSON and rebuilding — the JSON is the source of truth,
and `emit_luau.py` reads the same files, so what you tuned and what ships cannot
disagree.

## Finding anything again: classify, then search

**A harvested library is unusable without this, and that is not a small caveat.**
Names come from whatever the pack author typed. Measured on a real 1813-recipe
library, **only 29% of names say anything at all** — the rest are `Part`, `78`, or
a texture id. The harvest was complete, verified and impossible to search, which
is the same as not having it.

```bash
python scripts/classify_lib.py --lib "~/Roblox-VFX-Library"     # -> index.json
python scripts/find_vfx.py    --lib "~/Roblox-VFX-Library" ice ring --layered
```

Three signals, because no one of them is enough:

| Signal | Coverage | What only it can answer |
|---|---|---|
| **Values** — motion and timing from the harvested props | 100% | one-shot vs continuous, expanding, high-drag, glowing, colour |
| **Sprite** — shape from the texture's pixels | 97% | ring / streak / star / soft — the ONLY signal for texture swatches |
| **Name** — what the artist called it | 29% | `RasenShuriken`. Not derivable from pixels or numbers, and it outranks both |

Together: **98%**.

**Why values alone fail.** A texture-swatch entry is deliberately neutral —
white, speed 0, spread 0, size 1 — so the pack can show off the image. 1552 of
1813 recipes classified identically on values. Everything that distinguishes them
is in the pixels.

**Why the sprite pass needs the flipbook layout.** Most particle textures are
sprite **sheets**, not sprites — 1481 of 2180 layers here are `Grid4x4`. Measure
the whole image and you measure the geometry of the tiling: a 4x4 grid of rings
reads as dense, round and not hollow no matter what the frames hold. Crop to one
frame using the layout the recipe declares, and pick the frame with the most ink,
because frame 0 of a `OneShot` flipbook is usually near-empty.

**Audit the labels before you trust them.**

```bash
python scripts/classify_lib.py --lib DIR --sheet ring
```

That writes a contact sheet with each sprite's assigned tags printed under it.
Look at it. The first version of this classifier scored well and was reading
tiling geometry; the sheet is what showed it. A classifier nobody eyeballed is a
classifier that says yes.

Tags are honest about their own confidence: `is:explosion` came from a name,
`maybe:shockwave` is an inference from sprite shape, and `emit-inferred` means the
burst count was a guess. Search weights them in that order.

## Using it in a game

```lua
local VFXKit = require(game.ReplicatedStorage.VFXKit)

-- "MyAura" and "MyImpact" are recipes in YOUR emitted kit (names you chose in curate.py)
local aura = VFXKit.build("MyAura", character.HumanoidRootPart, {
    tint = Color3.fromRGB(255, 120, 40),   -- keeps the luminance ramp, swaps hue
})
aura.setEnabled(true)

local impact = VFXKit.build("MyImpact", character.HumanoidRootPart, {
    offset = Vector3.new(0, -(humanoid.HipHeight + root.Size.Y * 0.5), 0),
})
impact.emit(1.3)     -- multiplier scales particle counts and light peak
```

`opts`: `scale`, `tint`, `lifetime_mul`, `rate_mul`, `offset`, `suffix`.
`handle`: `emit(mult)`, `setEnabled(bool)`, `destroy()`.

Build twice with the same name and it replaces rather than duplicates. Use
`suffix` for a deliberately independent second instance.

**Tint keeps the luminance ramp and replaces only the hue.** A flat colour swap
destroys the bright-core-to-dark-tail arc, which is the thing that reads as fire.

---

## Recipe format

```jsonc
{
  "name": "MyImpact",
  "duration": 1.9,              // longest tail, for previews
  "texture_portable": true,     // decided at ingest, verified against refs
  "texture_refs": ["rbxasset://textures/particles/fire_main.dds"],
  "layers": [{
    "name": "Fire",
    "class": "ParticleEmitter", // or Beam, Trail, PointLight
    "offset": [0, 0, 0],        // attachment offset from the container origin
    "emit": {"mode": "burst", "count": 16},
    "props": { /* all 31, typed */ }
  }]
}
```

A **harvested** layer carries three extra fields recording where the values came
from. They are provenance, not settings, and hand-authored recipes omit them:

```jsonc
"parent_class": "Model",      // what the emitter hung off in the source pack
"renders_in_place": false,    // ...and whether it could draw there at all
"emit": {
  "mode": "burst", "count": 100,
  "inferred": true,           // NOT recorded by the pack. A guess. Look at it.
  "burst_window": 0.1,        // the guess that produced count
  "harvested_rate": 1000      // the original Rate, which burst mode zeroes
}
```

Typed values, same convention as Rojo `.model.json` so nothing has to be guessed
from a bare array: `{"NumberSequence": [[t, value, envelope], ...]}`,
`{"ColorSequence": [[t, [r, g, b]], ...]}`, `{"NumberRange": [min, max]}`,
`{"Vector3": [x, y, z]}`, `{"Enum": "NormalId.Top"}`.

`emit.mode` is one of `burst` (one-shot `:Emit(count)`), `continuous`
(streams at `Rate`), `pulse` (a light that decays from `from` over `seconds`),
`constant` (a light that stays on).

Beam and Trail `Attachment0`/`Attachment1` are instance references, not values.
They are recorded as `{"Ref": "<full name>"}` and are structure to be rebuilt,
never faked as data.

---

## Performance

- `Rate` is per second and continuous emitters cost every frame. Prefer one-shot
  `:Emit(n)` for anything event-driven.
- Set `LightInfluence = 0` on anything meant to glow, or the world's lighting
  drags it toward grey.
- `LightEmission` is free brightness. A real `PointLight` is not. A typical
  impact recipe uses exactly one, pulsed for about 0.3s.
- Long-lived large soft particles are the expensive case: heavy overdraw. Keep
  aura lifetimes under about a second for this reason.


---
## Reference Module: `vfx-review`

# vfx-review (effects review loop)

Why it exists: an effect once went through eight rejected rounds ("stickers", "laggy and choppy", "looks flat",
then "just get rid of it") while self-reviews kept approving. The reviewer saw stills where particles weren't
simulating, knew the intent, and compared with the last round instead of the goal. Each step below fixes one of
those. Roblox facts: `references/roblox_vfx_facts.md`; what was tried before: `vault/Pipelines/VFX and Particles.md`;
look rules: `vault/Style Bible.md` §5; elemental & silhouette laws:
`D:\SharkEmpire\CreatureDesignVault\knowledge\00_MASTER_CREATURE_DESIGN_BIBLE.md` and
`D:\SharkEmpire\CreatureDesignVault\knowledge\05_ELEMENTAL_VFX_AND_DIVERSITY_SYSTEM.md`; where to find textures and
packs: `vault/Pipelines/Asset Library.md`.

1. **Context & Mandatory `CreatureDesignVault` Grounding.**
   - **MUST read** `D:\SharkEmpire\CreatureDesignVault\knowledge\00_MASTER_CREATURE_DESIGN_BIBLE.md` +
     `D:\SharkEmpire\CreatureDesignVault\knowledge\05_ELEMENTAL_VFX_AND_DIVERSITY_SYSTEM.md`, AND **visually inspect**
     reference boards/chains in `D:\SharkEmpire\CreatureDesignVault\images\01_land_100\`, `02_flying_100\`,
     `03_bug_100\`, and `04_underwater_100\` via `read_file`!
   - Look at the subject (`Base`, `Evo1`, `Evo2`, or `Egg_<SpeciesId>`) from the game camera; name the exact articulated
     joint / `_rig_meta.json` `muzzle_offset` the effect originates from (`Jaw`, `HeadL/R`, `Turret`, `CannonL/R`,
     `PectoralFinR` howitzer, `WingMidL/R`, `MandibleL/R`). Read the VFX note and restate the goal in one sentence.
2. **Research as frames, not memory:** the real phenomenon (slow motion), stylized geometric targets (`White-Hot Core →
   Saturated Elemental Mid → Dark Contrast Rim`, `LightEmission = 0.30–0.60`) from `05_ELEMENTAL_VFX_AND_DIVERSITY_SYSTEM.md`
   + inspected `CreatureDesignVault\images\` boards, and Roblox work from the last 12 months (DevForum, YouTube, Creator
   Store packs). Frame strips with `game-research` `strip.py`. Search phrasings: DevForum `site:devforum.roblox.com
   <effect> vfx`; YouTube `roblox <effect> vfx showcase`, `stylized <effect> vfx breakdown`, `<real phenomenon> slow motion`.
3. **Spec + goal board before building:** `references/effect_spec.md` (goal, layers with one job each, anatomical joint
   anchors, per-stage `Base`/`Evo1`/`Evo2` scaling, motion and 3-phase timing `Anticipation → Impact → Recovery`, colour
   over life, density at game distance, budget, MUST / MUST NOT). Enforce Shark Empire combat & asset locks:
   - **`1.5s`-Hold-Only Ranged 3D Projectiles:** Quick taps (`< 1.5s`) remain crisp melee bites/strikes; ranged attacks
     converge inward over the `1.5s` hold at `muzzle_offset` and fire a **real faceted 3D projectile mesh (`Proj_*`,
     `120–650` tris — `0` plain spheres or flat billboard stickers!)** with turret/limb recoil.
   - **Per-Stage (`Base` / `Evo1` / `Evo2`) & Species-Trait Egg Respect:** Choreography adapts to multi-head (`HeadL/R`),
     multi-wing (`WingMidL/R`), and dorsal/shoulder cannons (`Turret`, `CannonL/R`), and **never obscures the creature's
     head/eyes/jaw** or hides the sculpted traits of `Egg_<SpeciesId>`.
4. **Build** one layer at a time (3D projectile/mesh silhouette → core/mid/rim body → flow/trail → accents → aftermath).
   A motion fix that changes a liked look isn't a fix. Pair faceted 3D meshes (`Proj_*` / `VFX_*`) with clean tinted
   flipbooks/particles.
5. **Capture, then a blind review** (`references/vfx_review.md`): Play mode, the game angle and two others, every
   relevant stage (`Base` / `Evo1` / `Evo2`) and animation state (`Swim`, `1.5s Charge`, `Fire/Bite`, `Impact`), time
   strips (slow `TimeScale` for fast effects), in both sunlit Layer 1 and deep-water Layers 2–5. A **fresh reviewer
   subagent** gets only the goal board, the MUST / MUST NOT list and our sheet (never our intent or numbers), describes
   what it sees first, names the effect cold, checks the failure catalogue, returns PASS / FAIL with frame evidence.
6. **Iterate** up to 3 rounds (fix the top finding, new fresh reviewer each time). PASS → show the user a short
   side-by-side clip + the sheet. Still failing → show it with the verdict and the open problems; never call a
   failing effect done.
7. **Record:** a library NOTE per outside asset used; the VFX note gets what worked and what was rejected (the user's
   words); new failure modes go to Lessons Learned.

## Tools (write them the first time in `.claude/skills/vfx-review/scripts/`)
| Script | What it must do |
|---|---|
| `collect_captures.py <dir> --since "<time>" --prefix <state-angle>` | Copy Studio's screenshots taken after a time into the work folder with clear names. |
| `board.py goal <out.jpg> --img <file> "<caption>" …` | A captioned grid of reference frames (also good for any captioned board, e.g. shop screens). |
| `board.py review <sheet.jpg> --goal goal.jpg --row "<label>" <files> … [--crop x0,y0,x1,y1]` | The goal on top, our frames below in rows (one row per camera + state, left to right = time). |
| `board.py clip <out.gif> --ours <frames> --ref <frames> --fps 8` | A side-by-side clip (also an .mp4) for the user. |


---
## Reference Module: `blender-weather-fx`

# Weather FX

The execution model is in `blender-core`. Sky, sun/moon, fog and mood come from `blender-time-of-day`, so run `scene_mood.py` first, then add weather. Rendering settings are in `blender-rendering`.

## One call each
```
scripts/precipitation.py -- --type rain --intensity heavy --ground Street Roofs --wind 2 0
scripts/surface_weather.py -- --objects Street Car Walls --wetness 0.7 --puddles 0.4 --ripples 1 --streaks 0.5
scripts/lightning.py -- --flashes 2 --strokes 3
scripts/precipitation.py -- --type snow --intensity moderate --ground Terrain
scripts/surface_weather.py -- --objects Terrain Roofs --snow 0.8 --snow-depth 0.06
scripts/surface_weather.py -- --objects Street Car Walls --remove     # exact restore
```
A rainy night: `scene_mood.py --time night --fog-visibility 250` → rain → wetness + puddles → lightning. Rain and puddles at night are what sell a wet scene: wet surfaces reflect every practical light.

## precipitation.py (rain, snow, dust, ash, embers)
- Builds a GN modifier on `ENV_Weather_<Type>`. Its box covers what the camera sees across the frame range: world-fixed, so moving cameras don't drag the rain. With no camera, it covers a 18 m box. The floor is the lowest top of `--ground`.
- **Seamless loop with no simulation**: each particle lives N whole times per loop (`Lives`), so the last frame + 1 equals the first frame exactly. It renders any frame on its own and works headless.
- **Real speeds**: rain 7 m/s (9 at heavy/storm), snow 1, ash 0.6, dust 0.15, embers rise at 1.5, combined with `--wind X Y` (m/s).
- **Ground**: a raycast against the `--ground` objects stops particles at the first hit (roofs, awnings, streets). Rain spawns splash crowns lasting 80 ms at each hit, aligned to the surface normal.
- **Streaks, not motion blur**: rain is a 3-sided streak of length = speed × ½ frame (a 180° shutter), aligned to the travel direction. Motion blur off is cheaper and looks the same.
- Particles closer than 1.5 m to the camera are hidden (`Near Clear`), because huge blobs ruin shots. The viewport shows 10% (`Viewport Fraction`), renders show 100%.
- Density per intensity (particles/m³): rain 5/15/40/80, snow 10/30/80/160. Override with `--density`. The count is capped by `--max-count` (400k), and the result warns when it caps.
- All values remain modifier inputs (Count, Speed, Wind, Lives, Particle Size, Streak Length, Sway, Ground, Splash...), so tweak them there instead of re-running.

## surface_weather.py (wet, puddles, ripples, streaks, snow)
- Puts one `ENV_Weather` shader group in front of each Principled BSDF and records the originals on the material. `--remove` restores links and values exactly.
- **Wet** (Lagarde model): porous albedo darkens (up to 55% × `--porosity`), roughness drops, and a water film is added as **Coat**. Use porosity 0.6–0.9 for asphalt, concrete, wood and fabric, and 0.1–0.2 for metal, glass and plastic.
- **Puddles**: domain-warped world-space noise on up-facing faces. Coverage ≈ `--puddles`, feature size `--scale` (m, default 3). Inside a puddle: full coat, mirror coat roughness 0.02, and a flattened base normal, because water fills the cracks.
- **Ripples**: expanding rings, one per ~17 cm cell, driven by a `frame` driver (a simple expression, so it works without auto-run scripts). They only show inside puddles.
- **Streaks**: vertical noise on walls adds coat runs.
- **Snow**: up-facing coverage with a noisy edge, albedo 0.9, roughness 0.6 and a fine bump. `--snow-depth` adds real thickness with the `ENV_SnowCover` GN modifier: up-facing faces are subdivided and extruded upward by a noise height that is never zero, so there's no z-fighting. It uses the `ENV_M_Snow` material with subsurface.
- `--vertex-mask` writes the `ENV_Weather` color attribute (R puddles, G snow, B walls) for engine shaders.

## lightning.py
- A strike is 3 return strokes ~50 ms apart (at least 2 frames apart, so the flicker reads at 24 fps), each a peak followed by a 2-frame decay. `--strokes`, `--flashes` or `--frames` set the timing. The flash is a cool `ENV_Storm_Flash` sun (12° soft) keyed against the scene's key light (×2.5).
- `ENV_Storm_Bolt` is a branching emissive curve (midpoint displacement plus 4 branches), keyed with the flash. By default it is 300 m away, in frame and off-center. The world background strength flashes too (`--no-sky` to skip).
- Keys use LINEAR interpolation (flashes must snap, not ease).

## Rules
- **Rain is visible only when backlit or side-lit** against a darker background: put a practical or bright sky behind it. Front-lit rain disappears.
- Combine layers: fog (atmosphere) + rain streaks (mid) + splashes/ripples (ground) + wet reflections. Any one alone looks fake.
- Real scale is mandatory: speeds, densities and puddle sizes are in meters (`blender-scene-setup`).
- Check with a render at the final resolution. Rain density and streak visibility don't show in the viewport (10% count, no fog).
- Run `blender-asset-qa` on the snow geometry if the asset will be exported.

## Games and real-time
Weather is an engine system (Unreal Niagara, Unity VFX Graph, Roblox ParticleEmitter). From Blender, export the **masks**: the vertex color attribute (`--vertex-mask`) or baked textures (`blender-texture-baking` self-bake of the wet material), plus snow cover meshes. Details are in [references/realtime-engines.md](references/realtime-engines.md). Physical values and the look library are in [references/weather-values.md](references/weather-values.md).

## Gotchas
- GN particles are instances, so `object.data` stays empty. Read results through the evaluated depsgraph (`depsgraph.object_instances`).
- Background (`-b`) evaluation counts as the viewport for the `Is Viewport` node, so a headless test sees 10% of the count. Renders get 100%.
- Ground objects are linked into the `ENV_Weather_<Type>_Ground` collection (linked, not moved).
- `surface_weather` changes shared materials: every object using that material gets wet. Duplicate materials first to limit it.
- Coat appears in both engines. EEVEE needs raytracing on (`eevee.use_raytracing`) for good puddle reflections.


---
## Reference Module: `blender-time-of-day`

# Time of Day & Atmosphere

The execution model is in `blender-core`. Studio and product lighting are in `blender-lighting-lookdev`, render settings in `blender-rendering`, and rain, snow, wetness and lightning in `blender-weather-fx`.

## One call
```
scripts/scene_mood.py -- --time golden                       # sun 6 deg, warm, long shadows
scripts/scene_mood.py -- --time night --fog-visibility 250   # moonlight + stars + haze
scripts/scene_mood.py -- --time noon --overcast 0.8          # soft grey day
scripts/scene_mood.py -- --mood cyberpunk                    # moonless, neon rim pair, fog, bloom
scripts/scene_mood.py -- --time morning --fog-visibility 120 --fog-height 4   # valley fog
```
Times: `noon morning afternoon golden sunrise sunset blue_hour night moonless`. Moods: `cyberpunk horror underwater desert` (each sets defaults that explicit flags override). Override the sun with `--elevation DEG` (negative = below the horizon) and `--heading DEG` (0 = +Y, 90 = +X). If you leave out `--heading`, the sun sits 135° from the camera's view direction, which gives side/back light that shows form. Front light looks flat.

The script builds `ENV_World`, the `ENV_Mood` collection (sun or moon, fog box, accent lights) and, for moods, `ENV_Grade` (a compositor tree). Your objects are untouched, and re-running replaces everything it made. It returns the key light's strength, color and elevation, the exposure, and any warnings.

## How it stays physically right
- **Sky**: `ShaderNodeTexSky` `MULTIPLE_SCATTERING` (5.0+; `SINGLE_SCATTERING` is the legacy "Nishita") with `sun_disc=False` (5.3: an enabled sun disc also **lights** the scene, adding a second sun on top of the lamp). A **Sun lamp** is the sun, because it gives sharp shadows in both engines. The lamp's color and its strength relative to the sky come from a table **measured from Blender 5.2's own sky model** (re-checked on 5.3: within 0.1%) at each elevation (sunset sun ≈ `[1.0, 0.22, 0]`, noon ≈ `[1.0, 0.86, 0.68]`). That keeps the sky and the sun consistent.
- **Scale**: noon gives a sun of ≈ 4 W/m² with a grey card at 0.18 under AgX at exposure 0.
- **Exposure balance**: each preset meters a grey card between the ground and a wall facing the sun, then scales the *environment* lights so the card lands at the preset's brightness (noon 1.0, golden 0.85, sunset 0.7, blue hour 0.35, night 0.2, moonless 0.1). Your practical lights keep their usual wattage and read correctly against it.
- **Physical alternative**: `--use-exposure` puts the difference in `view_settings.exposure` instead. The result returns `practical_scale`: multiply your lamp wattages by it to keep the same look.
- **Night**: the moon is a Sun lamp at 0.3 W/m² before scaling (35°, cool `[0.72, 0.82, 1.0]`; moonlight is physically ~4100 K, and it reads blue because of the Purkinje shift). The night dome is a zenith gradient, a city glow at the horizon (sodium orange; magenta for cyberpunk), and stars visible to camera rays only.
- **Fog**: a box volume around the scene and the camera. Density = **3.912 / visibility** (Koschmieder: visibility in meters → extinction per meter). Add `--fog-height` for an exponential ground fog. Exposure compensates for light lost in fog by up to 4 EV, so fog stays dense instead of just dark. The background seen by the camera is blended toward the fog color.

## Fog and volumetrics
| Look | `--fog-visibility` (m) |
|---|---|
| Clear air / distant haze | 5000–20000 |
| Haze, desert dust | 1000–3000 |
| Mist | 500–1000 |
| Fog | 100–500 |
| Dense fog, horror | 20–60 |
| Underwater (clear → murky) | 30 → 8 |
- **God rays** need four things: a strong key (sun/spot), occluders (windows, trees, a gobo), forward scattering (`--fog-anisotropy 0.6–0.85`), and EEVEE `use_volumetric_shadows` (the script turns it on).
- **Cycles 5.x** renders volumes with **null scattering** by default (unbiased, no step size). `scene.cycles.volume_biased=True` brings back ray marching (`volume_step_rate`). Height fog is a heterogeneous volume and is noisier, so give it more samples or denoise.
- **EEVEE** volumes are froxels: `volumetric_tile_size` 4 → 2 for detail, and `volumetric_end` must cover the fog (the script sets it). Very dense fog close to the camera bands, so prefer Cycles for it.
- Cheap distant haze without volumes: the Mist pass (`view_layer.use_pass_mist`, `world.mist_settings.start/depth`) mixed in the compositor.
- Deeper detail is in [references/fog-volumetrics.md](references/fog-volumetrics.md).

## Rules
- Decide the light direction first (side/back), then the time. Low sun (golden, sunset) = long shadows and warm key against a cool sky fill, which is the most flattering combination.
- Night is not "a blue tint": keep **contrast** (hard moon shadows, pools of warm practicals, dark silhouettes), lower saturation, and add practical sources. See [references/night-and-moods.md](references/night-and-moods.md).
- Practicals use real color temperatures (`light.use_temperature=True`, `light.temperature`): sodium 2000 K, tungsten 2700 K, warm LED 3000 K, neutral LED 4000 K, neon as emissive tubes. Watts and conversions are in [references/light-values.md](references/light-values.md).
- Keep the view transform AgX (the script sets it, along with a mood look like `AgX - Punchy`). `--keep-view` preserves yours.
- Verify every mood with a render, not the viewport: fog, stars and bloom only show in rendered output. Use `blender-rendering` `render_batch.py --preset preview`.

## Gotchas
- Below the horizon the sky texture shows a dark "ground". Extend the ground plane or terrain to the horizon, or keep the horizon out of frame.
- The bloom/glare threshold is **scene-linear, before** the view exposure. With `--use-exposure` the script scales the threshold for you.
- The script won't overwrite a compositor tree that isn't `ENV_Grade`; it reports that instead.
- `SunLight.use_nodes` and light node trees are deprecated in 5.x (removal planned for 6.0). Use light color and `temperature` instead.
- The sky texture's `sun_direction` only applies to the legacy Preetham/Hosek models. `sun_rotation` 0 places the sun toward +Y and 90° toward +X (measured).
- Changing the render engine doesn't need a re-run. The script sets both the EEVEE and Cycles volume settings.


---
## Reference Module: `scenario-roblox-environment`

# Roblox environment (builder, environment artist and lighter)

Target: Roblox Studio (October 2026 build) on macOS, driven through the scenario-roblox-expert
toolkit.

Expert environment work on Roblox means a graybox built from plain parts and composed from the spawn
camera, terrain and materials made from code with their silent failures checked, and light designed
from a mood with the sun aimed first and post effects last. This skill carries those rules from the
sources, corrected by live tests in Studio 0.743 on a village, terrain and interior built for the
purpose, plus kit modules that build, light, measure and audit a scene. If a sibling skill named

schemas and flag the gap.

**REQUIRED BACKGROUND:** scenario-roblox-expert (channels, review loop, toolkit, current-Roblox
traps).

**Status (2026-10-19):** live run 2026-10-19 01:14 passed 14 of 14 in Studio 0.743; offline O1 to O9
pass. Scatter, the streaming test and the overlays are offline-tested only. A later run stalled on a
viewport that stopped drawing (see `references/procedures.md`).

## Stance (the expert delta)

1. **Graybox in plain parts, composed from the spawn camera.** Primitives, one grid MaterialVariant,
   folders with underscores, a ground color distinct from walls (Jalapeno, T--CNfkfBBQ [00:02:01 to
   00:02:35, 00:08:13]). Landmarks as loud placeholders at true size (RoBuilder, eRnnjqVOq7c
   [00:05:20]). Doorways and halls at least 10 studs wide, walls at least 10 tall (Roblox graybox
   tutorial). Compose from where players spawn and time the walk between landmarks (Gino,
   vWx8UTxsi0A [00:11:49, 00:12:21]).
   - Live: the template SpawnLocation faced away from the village, so the first view was a hillside.
     Turn the spawn toward the first landmark.
2. **Parts before CSG; test what collision does to openings.** Cut axis-aligned holes with parts,
   not unions (Kaiwala, x9jg8kjH3Vs [00:04:41]). Each distinct union is its own mesh and collision
   asset (Kaiwala, Ahn2P_4TDrU [00:20:40]). Pick fidelity by whether players pass through or touch
   the shape (Roblox collisions docs).
   - Kaiwala saw Default collision close a hole and switches to PreciseConvexDecomposition; Hull or
     Box are his cheap fix for simple shapes (Ahn2P_4TDrU [00:01:54, 00:02:28]).
   - Live: Hull and Box filled a 10 by 10 doorway; Default and PreciseConvexDecomposition kept it
     open. Probe every opening rather than trusting a fidelity name.
   - `GetPartBoundsInBox` reported every union door as blocked because it compares bounding boxes.
     Test passage with `GetPartsInPart` or a ray.
3. **Terrain from code, checked by reading the voxels.** Block out with parts, convert, then smooth
   (BONES, -DoOf32pkPo [00:04:34, 00:09:57]). Region calls need resolution 4, grid-aligned regions
   and at most 4,194,304 voxels each (Terrain reference).
   - Live: a `FillBlock` whose top sat at y 0 left the walkable surface near y 2.
     `TerrainKit.occupancy` places the surface exactly.
   - Live: a raycast right after a fill returned nothing. `TerrainKit.surfaceY` reads the height
     from the voxels instead.
   - Grass blades poke through parts; paint LeafyGrass there (SmartyRBX, CippiATeZ54 [00:01:40]).
     Live, they grew through every floor set on Grass; `TerrainKit.paintUnder` repaints under
     floors.
4. **Materials link by name, per base material, and terrain needs more.** A rename breaks every part
   using the variant (Roblox materials docs). Terrain uses a variant only through an override, one
   per material: Grass and LeafyGrass separately (SmartyRBX, CippiATeZ54 [00:05:13, 00:05:47]).
   - Live: creating a Basalt variant changed nothing until `SetBaseMaterialOverride`.
   - Live: the override still rendered near black because the terrain material color (Basalt 30,
     30, 37) multiplies the map. Brighten it with `Terrain:SetMaterialColor`, as SmartyRBX does by
     hand [00:02:44].
5. **Decide the mood, then aim the sun, then color.** Mood sentence first, ClockTime next
   (RingWorld, UlvSrWHESwA [00:01:06, 00:01:58]). Aim the sun so light lands where it matters
   (DatBoiEle, aq0Fi0R2FAY [00:02:11]; BONES uses GeographicLatitude as the direction control,
   zAoY8pxJM9c [00:08:36]).
   - Live: at the default latitude the spawn camera faced the sun and saw only shadow sides, tinted
     by Ambient. `Looks.aimSun` finds a ClockTime and GeographicLatitude for any direction, error
     under 1 degree.
6. **Warm light, cool shadow; contrast last, in small steps.** Ambient tints shadows and
   ColorShift_Top tints light; lowering EnvironmentDiffuseScale raises contrast (DatBoiEle
   [00:03:38, 00:05:48]). Realistic first; Atmosphere Density 0.3 to 0.4 with Offset 0; color
   correction last, for contrast (Develuper, vkEXLmRAQgs [00:00:27, 00:01:04, 00:02:16]). Move
   ColorCorrection in 0.05 steps (DatBoiEle [00:08:09]). His Bloom: Threshold about 0.03, a large
   Size, then Intensity lowered to taste [00:07:37].
7. **Night needs a focal light and silhouettes.** BONES' dark recipe works in a corridor: black
   Atmosphere Color and Decay, Density 0.495, Offset 0.25, Haze 5, Glare 0, environment scales 0,
   ExposureCompensation -0.4 (zAoY8pxJM9c [00:03:15 to 00:06:04]). Outdoors, RingWorld lowers
   Brightness, drops glare, tints blue and adds near and far lights (UlvSrWHESwA [00:06:44 to
   00:07:54]).
   - Deciding condition: does the player need the skyline? Live, the corridor recipe turned 96 to
     100 % of the far views black. `night_outdoor` kept every view readable.
8. **Interiors: windows must pass light, then fake the bounce.** Glass casting shadows blocks the
   sun shaft; turn CastShadow off (DatBoiEle [00:09:16]). For window-lit rooms BONES uses Brightness
   44, black ambients, environment scales 0. He adds a PointLight [234, 255, 254], Range 50, Shadows
   on, near the window (zAoY8pxJM9c [00:06:14, 00:07:14]). All three confirmed live.

## Establish first

- Camera and genre: third person (the default) needs larger doors and ceilings than first person.
- Target devices; mobile reach favors Soft lighting and the performance owner's budgets.
- Map size, StreamingEnabled, and which models must always exist on clients.
- One mood sentence per zone and two or three reference images.
- Asset sources: Scenario meshes, textures and skyboxes, or Roblox materials only.
- File pipeline: Rojo or Studio only. Several settings are file-only (Current Roblox notes).

Defaults: Realistic with PrioritizeLightingQuality, graybox grid variant at StudsPerTile 8, doors 10
by 10, the `day_fantasy` look aimed for the spawn view.

## Procedure

Setup: `import rbx_environment as E`, then
`E.run(studio, code, kit=["Graybox", "TerrainKit", "MaterialKit", "Looks", "EnvAudit"])` (it finds
the lead toolkit). Full code and recorded results:
[`references/procedures.md`](references/procedures.md).

1. **Readiness (P1).** Read LightingStyle, overrides and the file-only settings. **GATE:** values as
   intended; anything scripts refuse is set in the place file or the Properties panel.
2. **Graybox (P3).** `Graybox.house`, `wall`, `lantern`, `block` under `map_geo/<area>/<kind>`;
   landmark placeholders; spawn turned toward the first landmark. **GATE:** `Graybox.clearance`
   returns no findings; walk times reported; the spawn capture shows the landmark.
3. **Terrain (P2, P13, P4).** `TerrainKit.heightfield` with a height function, `water`, `fromParts`
   and `smooth`, then `paintUnder` for floors. **GATE:** the spawn ground (`groundY` after a frame,
   or `surfaceY`) sits at the design height; no grass through floors in the spawn and interior
   captures.
4. **Openings and collision (P5).** Openings from parts; any union keeps Default fidelity and the
   `Opening` attribute. **GATE:** a character-sized `GetPartsInPart` probe and a ray pass every
   doorway.
5. **Materials (P6).** `MaterialKit.kit`, `dress` by role, one override per terrain material,
   terrain material colors. **GATE:** `MaterialKit.links` returns 0 broken; each override reads
   back; the dressed captures judged with [`references/critique.md`](references/critique.md).
   - Foliage, rocks and trees: `Scatter.plan` and `Scatter.place`, with collision and LevelOfDetail
     per variant ([`references/foliage.md`](references/foliage.md)).
6. **Light (P7 to P10).** Snapshot, `Looks.apply`, `Looks.aimSun`, capture the same cameras before
   and after, `E.look_metrics`, one contact sheet. **GATE:** metric bands in Quality gates; the
   sheet judged against the mood sentence.
7. **Playtest (P11).** Client Stats, per-model streaming check, walk through a door. **GATE:** the
   character arrives inside; numbers go to the performance owner.
   - Checks that can fail beyond captures: streaming at radius 64, collision and invisible-blocker
     overlays, texture sizes and mesh groups
     ([`references/verification.md`](references/verification.md)).
8. **Audit and hand off (P12).** `EnvAudit.all(game)` in Studio, `E.lune_audit(place)` on the saved
   file. **GATE:** no error or warn.

## Numbers

| Value                               | Number                                                                                                    | Source                                     |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------- | ------------------------------------------ |
| Doorway and hall width; wall height | 10 studs at least                                                                                         | graybox tutorial                           |
| Default WalkSpeed; JumpHeight       | 16 studs/s; 7.2 (the tutorial's 5 is stale)                                                               | Humanoid reference                         |
| One stud                            | about 28 cm; imports are not converted                                                                    | units guide                                |
| Grid variant tile                   | StudsPerTile 8                                                                                            | Jalapeno                                   |
| Terrain region calls                | resolution 4, 4,194,304 voxels                                                                            | Terrain reference                          |
| CSG result                          | 20,000 triangles at most                                                                                  | solid modeling docs                        |
| Light Range                         | clamped to 120 on write (live)                                                                            | deltas                                     |
| Atmosphere Density, Offset (day)    | 0.3 to 0.4, 0                                                                                             | Develuper                                  |
| Dark Atmosphere                     | Density 0.495, Offset 0.25, Haze 5, Glare 0                                                               | BONES                                      |
| ExposureCompensation                | -0.4, move by decimals                                                                                    | BONES                                      |
| Window-lit interior                 | Brightness 44; fake GI [234, 255, 254], Range 50                                                          | BONES                                      |
| ColorCorrection steps               | 0.05; Contrast 0.1                                                                                        | DatBoiEle                                  |
| Streaming baseline                  | MinRadius 64, TargetRadius 1024, PauseOutsideLoadedArea, Opportunistic, Improved                          | streaming docs                             |
| Per-view budget on 2 GB phones      | 500 draw calls, 500k triangles                                                                            | McNeill, cWDNVvOh4o0 (performance owns it) |
| Script clamps (live)                | Atmosphere Glare and Haze 10, Density and Offset 1, ShadowSoftness 1; Brightness and Bloom Size unclamped | Studio 0.743                               |

## Quality gates

Measured (lower half of each capture with `skip_top=0.45`, so the sky does not dominate):

- Day looks: `crushed` under 0.05 in every view; spread wider than the neutral capture.
- Outdoor night: `crushed` under 0.5 in every view; a lit focal point near spawn.
- Interior with sun: the floor patch clips (`clipped` above 0.05) and the fake bounce lifts
  `mean_luma` while the patch stays.
- `Graybox.clearance`, `MaterialKit.links`, `EnvAudit`: zero findings at error or warn.
- Playtest: 60 fps on the dev machine; draw calls and triangles reported per view.

Judged by eye on the contact sheet ([`references/critique.md`](references/critique.md)): mood
matches the sentence; value structure reads in gray; light faces seen from spawn; landmark contrasts
with its background; no plastic or near-black materials; distance haze leaves silhouettes.

## Common mistakes

| Mistake                                                        | Fix                                                                                                                       |
| -------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| `Lighting.Technology = Future` in a script                     | `LightingStyle` plus `PrioritizeLightingQuality`; write `Technology` only in the place file                               |
| Streaming radii or `Terrain.Decoration` set by script          | file-only: Rojo `$properties` or Properties panel (live: "not a valid member")                                            |
| `LevelOfDetail = StreamingMesh` with a small radius            | SLIM for static models; StreamingMesh only with TargetRadius 1000 or more (Andrew, Wwj8EkMWFhI)                           |
| 4 by 8 doors                                                   | 10 by 10 at least                                                                                                         |
| A union door with Hull or Box                                  | parts, or a union with Default fidelity                                                                                   |
| A variant with BaseMaterial Grass, expecting terrain to change | `SetBaseMaterialOverride` for Grass and LeafyGrass, then check the terrain material color                                 |
| Renaming a variant after applying it                           | keep names; audit with `MaterialKit.links`                                                                                |
| ShadowSoftness tuned under Soft, then judged in Realistic      | judge in the style you ship; captures per style                                                                           |
| Tuning colors before the sun is aimed                          | `Looks.aimSun` first                                                                                                      |
| Judging bloom in an Edit capture                               | Bloom at Intensity 3 changed a capture no more than two identical captures differ (live); judge it in play or on a device |
| One far point light                                            | two lights, near and far; Range stops at 120                                                                              |
| Glass with CastShadow on                                       | CastShadow off                                                                                                            |

## Handoffs

| To or from                               | What                                                                                                                                                                          |
| ---------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| local Blender, then scenario-roblox-assets | Scenario meshes are imported and checked there (triangles, collision, SurfaceAppearance); this skill places them, sets fidelity and LevelOfDetail, and lights them            |
| scenario-textures                        | tileable PBR sets become MaterialVariants here (color, normal, roughness, metalness; OpenGL normals); one-mesh texture sets go to scenario-roblox-assets as SurfaceAppearance |
| scenario-skyboxes                        | six faces into `Sky.SkyboxBk/Dn/Ft/Lf/Rt/Up`; uploading needs the user's go; judge the sky with the look, since it colors the scene                                           |
| scenario-game-assets                     | decals and signage placed on surfaces here; UI art goes to scenario-roblox-ui                                                                                                 |
| scenario-roblox-performance              | streaming settings, budgets and device tests: send the P11 Stats and the EnvAudit counts                                                                                      |
| scenario-roblox-vfx-audio                | particles, beams, ambience; send the mood sentence and the light positions                                                                                                    |
| scenario-roblox-gameplay                 | collision groups, hitbox geometry, NPC navigation through the graybox                                                                                                         |
| scenario-roblox-tooling                  | Rojo projects carrying the file-only settings                                                                                                                                 |

## Current Roblox notes

- `Lighting.Technology` is superseded by `LightingStyle` (Soft or Realistic) and
  `PrioritizeLightingQuality`; scripts cannot read Technology.
- Script-refused, file-only (live): `StreamingTargetRadius` and the other streaming settings except
  `StreamingEnabled`, `Terrain.Decoration`, `GrassLength`, `MaterialService.<Material>Name`. Rojo
  7.7.1 writes them all (Lune read-back).
- A place built by Rojo starts with engine defaults: GlobalShadows off, environment scales 0, gray
  ambients, no Sky or Atmosphere (live).
- `GeometryService:SubtractAsync` and siblings replace `BasePart:SubtractAsync`; results come back
  unparented; a `CollisionFidelity` write reads back after the next yield (live).
- `ReadVoxelChannels` returns `Size` on the result table, `ReadVoxels` on the materials array
  (live).
- Terrain `Clouds` live under `Workspace.Terrain` and can be created by script (live).
- `ClockTime` does not advance by itself in a running game (live).

## References

- [`references/procedures.md`](references/procedures.md): P1 to P13, the code the live tests run,
  with results.
- [`references/critique.md`](references/critique.md): how to judge a capture; the findings from this
  skill's own captures.
- [`references/expert-notes.md`](references/expert-notes.md): the expert claims by source,
  agreements, disagreements and live corrections.
- [`references/gui-paths.md`](references/gui-paths.md): GUI-only tools, their code substitutes and
  menu paths.
- [`references/foliage.md`](references/foliage.md): scatter, leaf cards, collision, RenderFidelity
  and LevelOfDetail.
- [`references/verification.md`](references/verification.md): streaming test, overlays, texture and
  batching audit.
- [`references/sources.md`](references/sources.md): every source with its public URL.
- Kit: [`Graybox`](scripts/agentkit/environment/Graybox.luau),
  [`TerrainKit`](scripts/agentkit/environment/TerrainKit.luau),
  [`MaterialKit`](scripts/agentkit/environment/MaterialKit.luau),
  [`Looks`](scripts/agentkit/environment/Looks.luau),
  [`EnvAudit`](scripts/agentkit/environment/EnvAudit.luau),
  [`Scatter`](scripts/agentkit/environment/Scatter.luau),
  [`WorldCheck`](scripts/agentkit/environment/WorldCheck.luau),
  [`lune_env_audit`](scripts/agentkit/environment/lune_env_audit.luau),
  [`rbx_environment.py`](scripts/rbx_environment.py).


---
## Reference Module: `scenario-roblox-vfx-audio`

# Roblox VFX and audio

Target: Roblox Studio (October 2026 build) on macOS, driven through the scenario-roblox-expert
toolkit.

Expert effects read in one glance and get out of the way: layered bursts emitted once, decided by
the server and drawn by each client. Expert audio is a wired graph proven connected and measured
before anyone listens. The agent builds effects as data, freezes and captures them over time, and
checks audio through `Wire.Connected`, `GetAudibilityFor` and analyzers; a person's ear judges the

unattended, proceed from tool schemas and flag the gap.

**REQUIRED BACKGROUND:** scenario-roblox-expert (channels, review loop, toolkit, current-Roblox
traps).

**Status (2026-10-19):** 17 of 17 live tests pass in Studio 0.743 (two on a rerun after MCP
timeouts), with playtests, the copy-ready scripts included; 5 of 5 offline checks pass (`rbx_check`
0 errors on the modules and every snippet, flipbook and audio file checks, Lune arc math). Listening
is left to a person.

## Stance (the expert delta)

1. **Layers emitted once, not one big sprite.** Stack five or more textures (hot spots, a dark
   underlayer) and emit each once from an `EmitCount` attribute (Twist VFX, zlKdwujvP2A
   [00:00:13-00:06:13]; MoldySugar, XXCGWREKpo0 [00:00:29]). Bursts use `Emit`, lingering tails use
   `Enabled` (MoldySugar [00:04:16]).
2. **If you can make out the flash's shape, it lasts too long.** Impact flash Lifetime about 0.05 s,
   slash layers 0.2 to 0.3 s (Twist VFX [00:44:26, 00:00:13]).
3. **Velocity-oriented particles need Speed 0.001 to 0.01, never 0.** "If your speed is zero, it'll
   just disappear" (Twist VFX [00:00:13]). Confirmed: a `VelocityPerpendicular` particle at Speed 0
   drew nothing, at 0.01 it drew.
4. **Beam arcs by rule, not by eye.** A semicircle needs CurveSize = chord x 2/3, both ends turned
   toward the bulge, FaceCamera on, and segments only when it curves (Twist VFX [00:10:55,
   00:56:19]). The midpoint then sits at the radius (Beam docs' Bezier, verified live).
5. **The server decides, every client draws.** Local effects are seen only locally, so impacts need
   the server and its raycast (Develuper, TkNZETIu0CM [00:02:15, 00:04:42]). Send the server's
   decision (name, CFrame, or origin, velocity and server time) to nearby clients and let each clone
   the template [added]: the server holds no effect instances, clients cull by distance.
6. **A silent world is a missing listener.** No AudioListener or AudioDeviceOutput means nothing is
   heard (Cookie Tech, FminS9nvqJg [00:14:59]). A template place kept `DefaultListenerLocation` at
   Default and a playtest had neither (observed). Set Camera once, in Edit.
7. **One Wire per hop, then prove it.** n effects need n + 1 wires (ByteBlox, LAYhd_j-thI
   [00:05:46]; Cookie Tech [00:19:35]). Assert every `Wire.Connected` and that the source reaches an
   `AudioDeviceOutput`; a bad pin name or a cycle reads false (observed).
8. **Footsteps follow the feet.** Use `footstep` animation events with `left` or `right` on contact
   frames and a few material sets, not one looped sound (GnomeCode, PNYtTkMidE8 [00:04:42,
   00:08:23]). The default R15 animations carry no markers and the default character sounds are
   legacy `Sound`s (observed): keep a stride fallback and mute or replace `Running`.

## Establish first

- **Who must see each effect:** the caster only (feedback, drawn at once) or everyone near
  (validated by the server).
- **Devices:** mobile caps each emitter at 100 particles per second and drops flipbooks on low
  memory (particle emitters docs).
- **References:** clips of the look; experts build from references, not from scratch (Twist VFX
  [00:49:09]).
- **Audio stack:** Audio API for new work; legacy `Sound` stays for existing games (not deprecated,
  deltas row 21). Voice chat on or off.
- **Assets:** built-in stand-ins, or uploaded IDs. Uploads are a human step (Asset Manager, from the
  Window menu or the Home tab); the agent prepares and checks files.

Defaults: templates in `ReplicatedStorage.FxLibrary`, a `workspace.Fx` folder for live copies,
`DefaultListenerLocation` Camera, AgentKit modules synced with `sync_runtime`.

## Procedure

Without the kit (an answer, or a game that does not ship it), use the standalone scripts in
[copy-ready.md](references/copy-ready.md): replicator, audio graph, marker footsteps, one-player
post effects, Highlight hit flash, lag test.

1. **Set up the place.** `VA.sync_runtime(studio)` writes VfxKit, AudioKit, FxReplicator and
   Footsteps as ModuleScripts; set `DefaultListenerLocation` to Camera
   ([listener setup](references/procedures.md#10-listener-setup)). GATE: modules present;
   `AudioAudit.audit(game)` reports no `no-listener`.
2. **Build templates as data.** One `VfxKit.build` spec per effect: emitter, beam, trail, light and
   sound layers, timing in attributes
   ([templates](references/procedures.md#2-effect-templates-from-data)). Set LightInfluence and
   textures explicitly. GATE: `VfxAudit` 0 errors, 0 warnings
   ([audit](references/procedures.md#4-audit-an-effect-library)).
3. **Review over time.** `VA.timeline` freezes the effect at chosen times with `TimeScale` 0 and
   captures each; open the contact sheet and judge it with [critique.md](references/critique.md).
   GATE: `image_checks` pass, consecutive frames differ, readable silhouette in the first frame,
   nothing left in the last.
4. **Replicate.** `FxReplicator.server` validates type, cooldown and range, raycasts, and
   broadcasts; `FxReplicator.client` plays and culls
   ([replication](references/procedures.md#11-combat-vfx-replication)). GATE in a playtest: server
   `workspace.Fx` stays at 0 children, client copies return to 0 after `lifetime()`, spam and
   out-of-range requests are rejected, play captures show the projectile and its trail.
5. **Wire the audio.** Buses are AudioFaders into one AudioDeviceOutput; effects go in with
   `AudioKit.chain`; 3D sources are AudioEmitters on Attachments
   ([audio graph](references/procedures.md#7-audio-graph-bus-effect-chain-meter)). GATE: all wires
   connected, `AudioKit.paths` reaches `AudioDeviceOutput`, `IsPlaying` and `TimePosition` move, an
   analyzer reads a level, `GetAudibilityFor` matches the intended curve.
6. **Mix behaviors.** Duck music under hits with an AudioCompressor `Sidechain`
   ([ducking](references/procedures.md#9-ducking-with-a-sidechain)); footsteps by marker or stride
   ([footsteps](references/procedures.md#12-footsteps)). GATE: measured reduction in dB; steps per
   distance and the set per floor material.
7. **Hand the ear pass to a person.** List what only a human can judge (critique.md, ear items) with
   the exact place and timestamps to listen to.

## Numbers

| Value                   | Number                                                                            | Relative to, source                             |
| ----------------------- | --------------------------------------------------------------------------------- | ----------------------------------------------- |
| Emitter rate cap        | 400 per s; 100 per s on mobile                                                    | per emitter (docs)                              |
| Particle lifetime cap   | 20 s                                                                              | engine (docs)                                   |
| Impact flash            | Lifetime about 0.05 s                                                             | Twist VFX                                       |
| Slash layer             | Lifetime 0.2 to 0.3 s, Speed 0.001 to 0.01                                        | Twist VFX                                       |
| ZOffset between layers  | 0.001                                                                             | Twist VFX [00:02:24]                            |
| Beam semicircle         | CurveSize = chord x 2/3 (20-stud chord: 13.33, apex 10)                           | chord length (Twist VFX; live)                  |
| Curved beam segments    | up to about 50; Instance.new gives 10                                             | curvature (Twist VFX; observed)                 |
| Beam texture repeats    | Stretch: TextureLength times; Wrap and Static: length / TextureLength             | beam length (Beams docs)                        |
| Flipbook sheet          | 1024 x 1024; 2x2, 4x4 or 8x8; at most 30 fps                                      | per texture (docs)                              |
| Audio import            | under 20 MB, under 7 min, at most 48 kHz; mp3, ogg, wav, flac                     | per file (docs)                                 |
| AudioCompressor         | Threshold -60 to 0 dB, Ratio 1 to 50, Attack 0.0001 to 0.5 s, Release 0.01 to 5 s | reference                                       |
| AudioFader Volume       | 0 to 3                                                                            | reference                                       |
| Default emitter rolloff | about 4 / distance: 0.133 at 30 studs, 0.044 at 90                                | `GetAudibilityFor` (observed)                   |
| Footstep stride         | about 4.4 studs                                                                   | default R15 run at WalkSpeed 16 (observed)      |
| Footstep volumes        | 0.3 grass, 0.5 default                                                            | per material set (GnomeCode [00:08:23])         |
| Ducking start           | Threshold -30 dB, Ratio 8, Attack 0.01 s, Release 0.3 s                           | [added]; measured -21 dB on the music (test L8) |
| Loudness targets        | music -16 LUFS, true peak -1.5 dB; one-shots peak -1.5 dBFS                       | [added]                                         |

## Quality gates

- **Measurable:** VfxAudit and AudioAudit clean; every `Wire.Connected`; `paths()` reaches the
  output; analyzer `RmsLevel` above 0 while playing; server holds no effect instances; client copies
  back to 0; footstep counts per distance; audio files pass `check_audio`, sheets pass
  `check_flipbook`.
- **Visual:** freeze-frame contact sheets in Edit, play captures over time from a fixed camera,
  judged with [critique.md](references/critique.md). Raise Studio's Editor Quality Level before
  judging (File > Studio Settings > Rendering; MoldySugar, 9dQR7FySSLg;
  [gui-paths.md](references/gui-paths.md)).
- **Ear (human only):** balance, timing against the picture, tone, repetition fatigue, clipping by
  ear.

## Common mistakes

| Mistake                                                               | Symptom                                                          | Fix                                                       |
| --------------------------------------------------------------------- | ---------------------------------------------------------------- | --------------------------------------------------------- |
| Speed 0 on a velocity-oriented emitter                                | the particle never shows                                         | Speed 0.001 to 0.01                                       |
| Brightness raised at LightInfluence 1                                 | no change (observed: 1 and 6 identical)                          | LightInfluence below 1 (TrendyV2, rIXyQ4RAwws [00:02:35]) |
| Emitter made with Instance.new                                        | LightInfluence 0 (observed) while a Studio insert gives 1 (docs) | set LightInfluence explicitly                             |
| Trail or Beam with one attachment                                     | nothing drawn                                                    | set Attachment0 and Attachment1                           |
| Effect cloned on the server                                           | doubled effects, network cost, no culling                        | broadcast, clone on clients                               |
| `Sound` parented to a SoundGroup                                      | group volume ignored                                             | set `Sound.SoundGroup` (docs)                             |
| `AudioPlayer.AssetId`                                                 | deprecated                                                       | `AudioPlayer.Asset`                                       |
| AudioEmitter under a Folder or Model                                  | silent                                                           | parent to an Attachment, a part or the Camera             |
| Listener left at Default                                              | 3D audio silent in play                                          | `DefaultListenerLocation` Camera                          |
| Footsteps from `MoveDirection`                                        | no steps under `Humanoid:MoveTo` (observed)                      | root velocity                                             |
| Built-in `explosion01_smoke_main` or `fire_sparks_main` as a stand-in | layer invisible: the texture is near black (observed)            | `smoke_main.dds`, `SquareParticle.png`                    |
| Editing `ModuleScript.Source` in Edit                                 | old code still runs (observed)                                   | replace the ModuleScript instance                         |

## Handoffs

- **From scenario-game-assets and scenario-sprite-animation:** VFX textures and flipbook frames
  (2x2, 4x4 or 8x8 grids). Pack with `make_flipbook`, check with `check_flipbook`, then a person
  uploads.
- **From scenario-audio and scenario-elevenlabs:** sound effects, music, voice. Run `prepare_audio`
  (trim, 48 kHz, level) and `check_audio`, then a person uploads.
- **From scenario-roblox-animation:** `footstep` and hit-frame markers on animations.
- **From scenario-roblox-gameplay:** hit events, projectile id, origin and velocity; this skill
  draws them.
- **With scenario-roblox-networking:** remote validation and rate limits for effect requests.
- **To scenario-roblox-environment:** ambient beds and the lighting effects read against. Lighting
  recipes live there: warm light with cool shadows (aq0Fi0R2FAY [00:03:38]), Bloom Threshold about
  0.03 (aq0Fi0R2FAY [00:07:37]).
- **To scenario-roblox-performance:** emitter, beam and flipbook counts per scene for the frame
  budget.

## Current Roblox notes

- Audio API is general since 2024-09-10; `AudioPlayer.Asset` replaces `AssetId`; AudioPlayer's
  internal volume doubled in 2025: recheck old levels (deltas row 21).
- The reference property is `SoundService.DefaultListenerLocation` (plugin security: set it in
  Edit).
- `FlipbookIncompatible` reads "Particle texture must be 1024 by 1024 to use flipbooks." with layout
  None and on sheets that animate (observed): a hint, not a status.
- An EditableImage set as a particle's `TextureContent` drew nothing, while the same image drew on a
  Decal (observed): preview sheets on a Decal.
- `Lighting.Technology` is superseded; lighting belongs to scenario-roblox-environment.

## References

- [references/procedures.md](references/procedures.md): toolkit API and every procedure with full
  code, test and result.
- [references/expert-notes.md](references/expert-notes.md): judgment by expert, with sources and
  timestamps.
- [references/critique.md](references/critique.md): the rubric for captures, graphs and the human
  ear pass.
- [references/gui-paths.md](references/gui-paths.md): Studio menus and panels for the same work.
- [references/copy-ready.md](references/copy-ready.md): standalone scripts with plain names, no kit
  needed.
- [references/sources.md](references/sources.md): every source with URL and best timestamps.
- [scripts/rbx_vfx_audio.py](scripts/rbx_vfx_audio.py): runner-side helpers (timeline, flipbooks,
  audio files).
- [scripts/agentkit/vfx-audio/](scripts/agentkit/vfx-audio/): VfxKit, VfxAudit, AudioKit,
  AudioAudit, runtime FxReplicator and Footsteps.
