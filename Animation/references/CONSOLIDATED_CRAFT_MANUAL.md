# se-animation-rigging — Consolidated Deep Craft Manual (100% Paid-SaaS-Free)


---
## Reference Module: `blender-character-rigging`

# Character Rigging

The execution model is in `blender-core`. Faces and shape keys are in `blender-facial-shapekeys`, animation in `blender-animation`.

## Pipeline (scripts chain; each returns JSON)
1. **Prepare the mesh**: scale applied, facing **-Y**, feet at Z=0, centered on X=0, symmetric, in T- or A-pose (A-pose 30–45° deforms shoulders better). Run `blender-asset-qa` first.
2. **Metarig**: `scripts/rigify_build.py -- --add basic_human --fit Body` (`human` adds a full face rig; for games use `--no-face` + shape keys).
3. **Place the joints** (the fit only scales). Edit bones in X-ray against the mesh: joints sit at the **pivot of rotation** (inside the volume, not on the surface). The elbow and knee need a slight bend toward their natural direction (elbow back, knee forward) so the IK solves the right way. Symmetrize: `bpy.ops.armature.symmetrize()`. Check with `look` (`shading="xray"`).
4. **Generate**: `--metarig META_Body --generate` gives `RIG_Body` (control rig: FK/IK, IK/FK snapping, tweak bones, bone collections).
5. **Skin**: `scripts/bind_mesh.py -- --armature RIG_Body --meshes Body`. It uses heat weights, switches to the voxel-proxy transfer automatically when heat fails (non-manifold, kitbashed or AI meshes), then cleans to 4 influences and normalizes.
6. **Stress test**: `scripts/stress_poses.py -- --armature RIG_Body`, then `look(mode="frames", frames=[1,10,20,30,40,50])`. Fix collapsing elbows, candy-wrapped forearms, a sunken shoulder or a hip crease (below).
7. **Engine skeleton**: `rigify_build.py -- --rig RIG_Body --game-skeleton` gives `GAME_RIG_Body` = `root` + DEF bones in a clean hierarchy, with `DEF-` stripped, constrained to the control rig and with the meshes re-targeted. Animate with the control rig, then bake to the game skeleton and export it (`blender-animation` → `blender-export-pipelines`).
8. **Validate**: `scripts/rig_check.py -- --armature GAME_RIG_Body --profile unity|unreal|roblox [--fix]`.

## Bone rules
- **Layers of a production rig**: `DEF` (deforming, the only ones exported), `ORG` (original metarig copy), `MCH` (mechanism helpers), controls (what animators touch). Never weight to control/MCH bones.
- **Naming**: `.L`/`.R` suffixes (mirror tools, Rigify and `rig_check` depend on them). Unique, ASCII. Bone collections (`arm.collections.new("FK")`, `bcoll.assign(bone)`) replace the old bone layers.
- **Roll**: consistent local axes. Y points down the bone; recalc with `armature.calculate_roll(type="GLOBAL_POS_Z")` for limbs, or per chain. Mirrored bones must have mirrored roll (`rig_check` flags this).
- **Chains**: connected parent→child for limbs. Spine 3–5 bones, neck 1–2. Twist bones on the forearm and upper arm (Rigify's `.001` segments) prevent candy-wrapping.
- The root bone sits at the origin, Y-forward, carries no weights, and is used for root motion.
- **Scale**: armature object scale 1, rotation 0. Apply before skinning. Non-uniform bone scale animation breaks engines.

## Weight painting rules (what pros check)
- ≤ 4 influences per vertex (mobile/Roblox), ≤ 8 on PC if the engine supports it. Always normalized. Weights below 0.01 removed.
- **Smooth falloff across joints**: a 50/50 blend at the joint line, fading over ~1–2 edge loops. A hard 1/0 cut shows a crease; too wide gives rubbery limbs.
- **Elbows/knees**: weight the outer side to the upper bone longer so the joint keeps volume. Add a helper/corrective bone or corrective shape for sharp bends.
- **Shoulders**: blend the clavicle, upper arm and spine. Test arms raised above the head (stress frame 10).
- **Hips**: the thigh-pelvis blend in front stays tight (crease) and soft at the back (glutes).
- **Head/neck**: rigid head (100% head bone above the jawline), smooth neck blend. Props (helmets, armor plates) get 100% weight to a single bone, so they stay rigid with no stretching.
- **Mirror**: paint one side, then `object.vertex_group_mirror(all_groups=True, flip_group_names=True, use_topology=False)`, or work with X-mirror on.
- **Tools** (live): Weight Paint mode with auto-normalize on (5.3 default, with Multi-Paint and Mirror Vertex Groups; brushes `Add Weight`/`Set Weight`, plus automasking), the gradient tool, Smooth (`vertex_group_smooth`), Levels, and `object.data_transfer` from a good mesh (clothing gets its weights from the body).

## Correctives (beyond weights)
Corrective shape keys driven by bone rotation fix elbows, knees and shoulders in hero rigs. Sculpt the fix in the posed state (`modifier_apply_as_shapekey` or the Corrective Shape Keys add-on approach), then drive the key value from the bone's local rotation (driver `TRANSFORMS` var `ROT_X` in `LOCAL_SPACE`, mapped from 0 at rest to 1 at full bend). Games: correctives export as blendshapes. Drive them in the engine (UE Pose Driver / Unity script) or bake them into the animation.

## Engine skeleton specifics
- **Unity Humanoid**: Hips → Spine → Chest → Neck → Head, plus limbs. The game skeleton maps automatically (`rig_check --profile unity` shows the mapping). T-pose bind pose recommended.
- **Unreal**: retarget to the UE5 Mannequin with IK Retargeter. Matching names (`pelvis`, `spine_01`, `thigh_l`...) speeds up chain mapping (`--profile unreal` lists the gaps). No leaf bones.
- **Roblox R15**: a fixed hierarchy and names (`LowerTorso`, `UpperTorso`, `LeftUpperArm`...), `Root > HumanoidRootNode > LowerTorso`, no weights on Root, ≤ 4 influences. Build it manually or from Roblox's Blender template rather than Rigify. Details are in `blender-export-pipelines/references/roblox.md`.

## Gotchas
- `rigify_generate` needs the metarig **selected and active** (`temp_override` isn't enough). The scripts handle this.
- "Bone Heat Weighting: failed to find solution" comes from non-manifold, intersecting parts or tiny scale. `bind_mesh.py` falls back to proxy. Fix the scale first.
- Meshes parented with "Keep Transform" but with unapplied scale get a double transform. Apply the scale before parenting.
- Modifier order: Armature should come **after** shape-key-like deforms and **before** Subdivision/Corrective Smooth (Corrective Smooth after Armature reduces collapsing).
- 5.0: `bone.select` is gone. Use `pose_bone.select` or `edit_bone.select`. `bone.hide` affects edit bones too.


---
## Reference Module: `blender-animation`

# Animation

The execution model is in `blender-core` (its `references/bpy-patterns.md` has verified keyframe/driver snippets). Rigs are in `blender-character-rigging`.

## 5.x data model (what changed)
- An **Action** holds **slots** (one per animated ID) and **layers → strips → channelbags → F-curves**. A single action can animate several objects (e.g. a rig and its camera) through different slots.
- Assign: `ob.animation_data.action = act`, then make sure `ob.animation_data.action_slot` is set (picked automatically when a suitable slot exists; otherwise `act.slots.new(id_type="OBJECT", name=ob.name)`).
- F-curves: `cb = anim_utils.action_ensure_channelbag_for_slot(act, slot)`, then `cb.fcurves.ensure(path, index=i, group_name=...)`. `action.fcurves` **no longer exists**.
- The simplest route is still `pb.keyframe_insert("rotation_quaternion", frame=f)`, which creates the action, slot and channelbag.

## Workflow (keyframe animation, studio style)
1. **Blocking**: key poses on every channel (`CONSTANT` interpolation, `bpy.context.preferences.edit.keyframe_new_interpolation_type`) on golden frames (contact, down, passing, up for walks).
2. **Breakdowns**: add in-betweens that define arcs and spacing.
3. **Spline**: switch to `BEZIER`, fix spacing in the Graph Editor, and clean overshoot. Auto-clamped handles avoid overshoot.
4. **Polish**: offsets/overlap (follow-through on hair, tails, cloth bones), arcs, moving holds (never a perfectly frozen character), and contact stability (feet locked with IK).
5. **Review**: Render key frames with `render_batch.py` / Workbench playblast (`blender-rendering`) and inspect the PNGs with `read_file` (or MCP `look` if live).

## Game animation rules
- **One action per clip**, named `<Rig>_<Clip>` or just `<Clip>`, with a fake user so it survives saving.
- **Loops**: first and last frames identical. Export frames 1..N and let the engine drop the duplicate, or exclude the last frame (UE/Unity "loop pose" options). An F-curve `CYCLES` modifier helps preview but **doesn't export**, so bake it. Verify with `scripts/loop_check.py -- --object RIG --action Walk [--root-motion root] [--fix]`: it reports pose **pops** (last ≠ first, per bone, in deg/m) and speed **hitches** across the seam, and `--fix` keys the first-frame values on the last frame (root travel is kept).
- **FPS**: author at 30 (or 24) and let engines resample. Set `scene.render.fps` before importing mocap.
- **Root motion**: the root bone carries the translation (and yaw). The hips keep the bob/sway. `scripts/bake_action.py --root-motion xy` moves the hips' ground motion to the root. In-place clips: the root stays at the origin.
- **Additive/overlay** clips (aim offsets, breathing) are exported as normal clips and marked additive in the engine.
- Keep the bone transform channels the engine expects. **Don't animate bone scale** unless the engine supports it (Roblox and many mobile pipelines don't).

## Bake control rig → export skeleton
```
scripts/bake_action.py -- --list
scripts/bake_action.py -- --source RIG_Body --target GAME_RIG_Body [--actions Walk Run] [--root-motion xy --hips spine]
```
This gives one baked action per clip (`GAME_RIG_Body|Walk`), cleaned, with fake users, plus one muted NLA track per clip (`CLIP_Walk`) so FBX (`bake_anim_use_nla_strips`/all actions) and glTF (`ACTIONS` mode) export every clip. The target's constraints are muted afterward so it plays the baked data; run `--follow` to drive it live again. Self-bake (IK/constraints → keys on the same rig): `--source X --target X`.

## Mocap and retargeting
- Import: `bpy.ops.import_anim.bvh(filepath=..., global_scale=0.01 if cm else 1, rotate_mode="NATIVE", update_scene_fps=True)`, `import_scene.fbx` (Mixamo, `automatic_bone_orientation=True`).
- Retarget: `scripts/retarget.py -- --source Mocap --target GAME_RIG [--map auto|map.json] [--in-place] [--name Walk]`. Each target bone gets the source bone's **world rotation change from rest** on its own rest orientation, so rolls, bone axes, Y-up/cm FBX object transforms and proportions don't matter. The hips travel is scaled by the hips-height ratio. Keys go straight into a new `TARGET|Name` action (quaternion, linear, fake user). Measured on a Mixamo-style rig (Y-up, 0.01 scale, rolled) → Rigify-named rig with 15% longer legs: 17 bones, < 0.1° error.
- The auto map understands Mixamo (`mixamorig:LeftUpLeg`), Rigify `DEF-`/`ORG-`, UE/Unity/BVH-style names, and spine chains of different lengths. Check it first with `--show-map` (`unmapped_key_parts` must be empty), and pass a JSON `{target: source}` for anything custom (fingers, props).
- **Rest poses must match** (T vs A matters most): pose the target's rest like the source's first. Then clean, add root motion, and export with `bake_action.py`.
- Clean mocap: decimate keys (`graph.decimate`, ratio 0.3–0.5), use an F-curve `SMOOTH` modifier or the Butterworth filter (`graph.butterworth_smooth`), and fix foot sliding with IK pins and then bake.
- Production retarget tools: Auto-Rig Pro (paid), Rokoko (free), and the engine-side retargeters (UE IK Retargeter, Unity Humanoid).

## NLA and pose library
- NLA: push actions down as strips (`track.strips.new(name, start, action)`) to layer/blend clips (blend type `REPLACE`/`ADD`/`COMBINE`), and use Tweak mode to edit. Strips need an action slot set when the action has several slots (`strip.action_slot`).
- The pose library (bundled `pose_library`) stores poses as **assets**: `poselib.create_pose_asset(pose_name=...)`, `poselib.apply_pose_asset` / `blend_pose_asset`. Use it for hand shapes, face poses, and a T/A rest pose.

## Shape keys and other properties
Any property can be keyed: `kb.keyframe_insert("value", frame=f)` (shape key), `mat.node_tree.nodes[...].inputs[...].keyframe_insert("default_value")` (materials, which engines usually ignore), custom props `ob.keyframe_insert('["prop"]')`.

## Gotchas
- `pb.matrix = ...` followed by `keyframe_insert` needs the right `scene.frame_set(f)` **first**, or an evaluation overwrites the pose.
- Connected bones (`use_connect`) can't translate. Hips/pelvis must be unconnected from the root.
- `bake_action` with visual keying reads **evaluated** poses, so constraints, IK and drivers are all captured. Mute the target's own constraints afterward (the script does), or they keep overriding the keys.
- Quaternion vs Euler: game bones should use `QUATERNION` (no gimbal lock, smooth slerp). Euler is fine for single-axis controls. Don't mix modes between keys. 5.3 converts existing animation: `pose_bone.convert_rotation_mode("QUATERNION", bake=False)` (also on objects) or `anim.rotation_mode_convert(mode=...)` for the selection.
- glTF sampling: `export_force_sampling` bakes every frame (the safe default). Non-linear F-curve modifiers and drivers only export when sampled.


---
## Reference Module: `blender-facial-shapekeys`

# Facial Rig & Shape Keys

The execution model is in `blender-core`. The body rig is in `blender-character-rigging`.

## Choose the approach
| Approach | Use | Notes |
|---|---|---|
| **Blendshapes (ARKit 52)** | games, VTubers, mocap (iPhone/Live Link Face), web/VRM | the industry interchange set; each shape is sculpted |
| **Bones** (jaw, eyes, lids, brows, lips) | stylized, low memory, mobile | jaw + eyes as bones are almost always right |
| **Hybrid** | most production game heads | jaw/eye/tongue bones + blendshapes for everything soft |
| **Rigify face** (`human` metarig) | film-style keyframe animation inside Blender | 100+ face bones, heavy for engines |

## Procedure (blendshapes)
1. The head mesh needs clean loops around the eyes and mouth (`blender-retopology-uv`), with eyes, teeth and tongue as separate objects parented or weighted to bones.
2. `scripts/shapekeys.py -- --mesh Head --create arkit` (or `--create visemes` for the 15 Oculus visemes) creates empty, correctly named keys.
3. Sculpt each key (live: sculpt mode on the active key, `use_shape_key_edit_mode`). Symmetric expressions can be sculpted once, then `--split eyeBlink` gives `eyeBlinkLeft/Right` with a soft blend across X=0 (`--falloff` m).
4. `--mirror browDownLeft` builds `browDownRight` (topology-independent mirror).
5. `--report` lists unsculpted keys, the max offset per key, and missing ARKit names. A shape is done only when every key moves and nothing is left over.
6. Optional: `--drivers FaceCtrl` adds a controller with 0–1 custom properties driving each key, for keyframing in Blender.
7. Check the extremes and **combinations** (jawOpen + mouthSmile, eyeBlink + eyeSquint) with `look`. Fix them with corrective combination keys driven by the product of two keys.

## Shape key rules
- Shapes are **deltas from Basis**. Never change the Basis topology after creating keys (adding or removing verts destroys every key).
- One action per key. No head or neck movement inside face keys (bones do that). Keep eyelids sliding over the eye surface, not through it (check with `blender-asset-qa` zfighting on lid/eye).
- Range 0–1. `slider_max` can be raised for exaggeration, but engines clamp to 0–1.
- Relative keys (`use_relative=True`, the default) are the only kind that exports.
- Name exactly per spec (case-sensitive): `eyeBlinkLeft`, not `EyeBlink_L`. Engines map by name.
- Keys on meshes with Subdivision: sculpt at level 0, and keep the subdivision modifier **after** the shape keys (they're evaluated first anyway).
- Applying modifiers on a mesh with shape keys fails. Use `modifier_apply_as_shapekey` for deform modifiers, or apply them before creating keys.

## Correctives and combination shapes
- Corrective for a bone pose: sculpt in the posed state, then drive with a `TRANSFORMS` variable (`ROT_X`, `LOCAL_SPACE`, mapped to 0–1).
- Combination: key `jawOpen_mouthSmile` with driver `SCRIPTED` expression `a*b`, from the two key values (`SINGLE_PROP` `key_blocks["jawOpen"].value`). Simple expressions don't need Python auto-run.

## Engine notes
- **Unity**: FBX blendshapes. In the Model importer, set Blend Shape Normals = Calculate (or Import if smoothing was exported). ARKit names map to the AR Foundation face-tracking samples.
- **Unreal**: morph targets ("Import Morph Targets"). Live Link Face / MetaHuman Animator use ARKit names, and the Pose Asset maps the curves. No leaf bones.
- **Roblox dynamic heads**: FACS-based poses with Roblox-specific names, authored as animation frames on a head rig (Creator Hub "Dynamic heads" spec). Build from the official Blender template. ARKit sculpts can be reused by renaming/mapping. Head ≤ 4,000 tris.
- **VRM / web (three-vrm, ReadyPlayerMe-style)**: ARKit 52 + visemes as glTF morph targets (`export_morph=True`). Keep the morph-normal export on only if shading needs it (it doubles the size).
- Drop unused keys before export. Every key costs memory per vertex (glTF sparse accessors help).

## Gotchas
- `ob.shape_key_add(from_mix=False)` copies the Basis. `from_mix=True` bakes the current mix (useful for combos, dangerous by accident).
- `shape_key_mirror(use_topology=False)` needs a mesh symmetric on X. Run it on the **active** key (the script handles this).
- Driver variables on shape keys use the Key ID (`ob.data.shape_keys`), not the mesh: `fc = kb.driver_add("value")`.


---
## Reference Module: `roblox-animation`

# Roblox animation, headless

> **First time on this machine?** Read `LOCAL.md` in this folder. If it does not exist, run the
> `roblox-skills-setup` skill (or copy `LOCAL.template.md` to `LOCAL.md` and fill it in).
> `LOCAL.md` holds your paths and tool locations; it is yours and is never shared.

Author animation as **data** (a JSON spec of poses over time), bake it into a real
Blender Action, render it, and **look at the result** before believing it.

The loop is: **author → render every frame → tile into a contact sheet → look →
correct → repeat.** Everything here exists because some step of that loop caught a
failure that every other check missed.

## Read this first: the trap that wastes the most time

**Most Roblox rigs ship a Blender Action holding their rest pose.** Blender
**re-evaluates that Action during render**. So if you set pose values and then
render:

- every numeric probe reports your pose applied perfectly
- every rendered frame shows the rig's default pose
- the data and the image never reconcile, and there is no error

Clearing the Action does not help either, because **that Action IS the rest pose** —
clear it and the limbs collapse into the torso.

**The fix: insert KEYFRAMES into that same Action**, then `frame_set()` per frame
and render. The animation then *is* the Action, nothing can overwrite it, untouched
bones hold their rest values by constant extrapolation, and you end up with a real
Action — which is what a Roblox export needs anyway. `scripts/anim_render.py`
already does this.

Full list in `references/traps.md` — 28 of them. Read it before debugging anything.

## Author in FK. Not IK.

A Roblox `KeyframeSequence` is **a tree of per-joint rotations**, one per Motor6D.
That is FK. Every R15 rig ships one control bone per joint to match. Drive the
character with IK targets and you are round-tripping through a solver Roblox never
asked for, and paying for it:

- **position-only IK targets leave limb ROLL free**, so blocky Roblox parts present
  whatever face the solver picks and snap between frames. On a textured avatar that
  reads as **colours changing instantly** — the symptom that makes an animation look
  buggy
- **the solver hops between equally-good branches** frame to frame, so limbs pop
  while every frame still verifies perfectly
- it is slow

FK has no branches, no singularities, no roll ambiguity, is exactly 1:1 in degrees,
and exports straight to Roblox.

**Most rigs ship in IK mode**, which makes every `FK_*` bone read as inert. Flip the
switch — do not conclude FK is dead:

```json
"properties": {"ARM_IK_FK.L": 0.0, "ARM_IK_FK.R": 0.0,
               "LEG_IK_FK.L": 0.0, "LEG_IK_FK.R": 0.0}
```

Measured on a free community R15 rig, and pleasantly uniform: every limb rests pointing
straight **down**; on every `FK_*` bone **X negative swings forward, Z positive
swings to the character's right**, 1:1 in degrees, **identical on both sides** — no
mirror inversion. Child angles are relative to the parent.

The general lesson, whatever rig you use: **if a control bone is inert, look for a
switch that disables it before writing it off.** Rigify-style R15 rigs carry
`ARM_IK_FK` / `LEG_IK_FK` custom properties that default to `1.0` (IK). Set them to
`0.0`, key them (so `frame_set` cannot flip them back), and author in FK. The
direction conventions above were measured on one rig; `calibrate_rig.py` and
`sweep_control.py` re-measure them on yours, so run them on any rig you have not used.
Your rig's `.blend` path goes in `LOCAL.md`.

Reach for IK only when a limb must hit an exact world point. Then read traps 12–15.

## Make it look like Roblox, not like the reference

- **30 FPS**, and a combat move runs **0.3–0.7s**. The Animation Editor's default is
  30fps. Real-life timing is far too slow for a game. Take
  the **mechanics** from how the move really works; take the **timing** from Roblox.
- **Five poses**: idle, anticipation, contact, follow-through, recovery.
- **Ease per segment** — `"ease": "in"` to accelerate into the strike, `"out"` to
  settle. A fixed smoothstep decelerates into every keyframe, so the strike eases to
  a stop at its own contact frame and the whole thing reads mushy.
- **Exaggerate.** Real Roblox combat animation goes well past human range and reads
  off the silhouette.
- **Render plain grey** (`"plain": true`). A busy avatar texture turns a blocky rig
  into an unreadable jumble and you end up debugging the costume instead of the pose.
  Real Roblox animations are showcased on a plain dummy for exactly this reason.

**`references/pose-recipes.md` has the actual numbers** — measured angle tables for
guard, anticipation, chamber, contact and follow-through, the timing skeleton, and
the two rules that catch people out (shoulder + elbow must stay under ~120 total;
a high kick needs `UpperLeg X` past −120 or the leg merges with the torso). Start
from those and adjust against the preview. Do not re-derive them.

## Be fast — measured, not guessed

The whole loop is **seconds**. If a pass takes minutes, something is wrong.
Measured on a mid-range PC, one animation of 24–36 frames:

| stage | time | notes |
|---|---|---|
| Blender loads the rig | **0.7s** | startup is never the problem |
| numeric probe (whole FK control map) | **0.1s** | ask the rig questions with numbers |
| preview render (`"preview": true`) | **4–6.5s** | 1 view, 320x240, 1 sample |
| full render, 2 views @ 640x560 | **9–17s** | do this once, at the end |
| GIF encode | **0.3s** | |
| `to_roblox.py` → Luau | **0.1s** | |
| build + verify in Studio | **one `execute_luau` call** | |

**Machine time for a finished, in-Studio animation: well under a minute.** What
actually costs time is *authoring iterations*, so spend them on the preview and
never on the full render. With `references/pose-recipes.md` to start from, a
second move should land in 1–3 previews — the punch in `references/` was right on
the **first** try. The wave example was NOT: it passed every number and still read as a
hand on the head, and it took a human eye to say so (fixed 2026-10-23). Numbers prove the
pose matches the spec; only looking proves the spec is the right move.

`"report": true` prints every joint's position at each beat: when a pose looks
wrong it names the joint in one run instead of five render passes of guessing.

**Do not render to answer a question a probe can answer.**

## Non-negotiables

Each is here because skipping it shipped something broken that looked fine:

1. **Never trust a run that exited 0.** `anim_render.py` asserts rig integrity per
   frame, asserts the frames were written, and hard-exits non-zero otherwise.
2. **Look at the frames.** Every pass.
3. **With a reference, build the side-by-side and judge on that** — never on the
   render alone.
4. **Inspect the finished GIF itself**, not the PNGs you encoded it from.
5. **Never relax a tolerance to turn a red light green.** Fix the spec.

## Workflow

### 1. Calibrate the rig (any rig you have not used)

```bash
blender --background <rig>.blend --enable-autoexec --python scripts/calibrate_rig.py
blender --background <rig>.blend --enable-autoexec --python scripts/sweep_control.py -- FK_UpperLeg.R:rot TORSO:rot
```

`calibrate_rig.py` reports the deform vs control armature, the Action trap, the
**IK/FK switch state**, and which controls actually move something.
`sweep_control.py` gives each axis's direction, sign and usable range — it measures
bone *direction* as well as position, so rotation-only controls are not missed.

If the `FK_*` bones read inert, that is the IK/FK switch, not a dead rig.

### 2. Author the spec

`fps`, `duration`, `w`, `h`, `margin`, `views`, `properties`, `plain`, `preview`,
`report`, and `keyframes[]` of `{t, ease, bones: {Bone: {rot|loc|target|aim}}}`.

`rot` is what you want almost always. `loc` for controls with no end effector
(`ROOT`). `target` / `aim` are the IK escape hatch — see traps 12–15.

Three things that go wrong every time if you forget them:

- **FK child angles compound with the parent.** Shoulder 50° + elbow 70° puts the
  forearm 120° from vertical, pointing up over the shoulder. Keep shoulder + elbow
  under ~110° for a guard.
- **Lean and twist go on `UpTorso`**, which drives only the upper body. `TORSO`
  drives the legs too, so leaning it tips the figure over and slides the planted
  foot. The rig also *amplifies*: `X = +15` swings the head 23°.
- **Counter-rotate the support ankle**, `FK_Foot.X ≈ -(FK_UpperLeg.X +
  FK_LowerLeg.X)`, or the foot tilts with the leg and the character looks like it is
  standing on a slope.

See `references/example-fk-roundhouse.json` (0.8s kick) and
`references/example-fk-punch.json` (0.5s cross), plus `references/pose-recipes.md`.

### 2a. IF A PROP IS IN THE HAND, RESEARCH HOW IT IS REALLY HELD. FIRST.

**This step happens BEFORE you author a keyframe, and it is not optional.** The
moment a clip has a weapon or a tool in it, "does the pose read" stops being a
question about the rig and becomes a question about that object, which is a fact
about the world and not something to infer from a matrix.

The failure this exists to prevent, from a real build: a glaive was authored with
its head DOWN at the wielder's hip. Every downstream stage then did its job
perfectly - the engine reproduced the authored grip, the pose strip matched the
contact sheet frame for frame, grip error 0.000, zero samples of the weapon
inside the body - and the game shipped a polearm carried upside down. **A wrong
pose authored here is invisible to every check after it, because every check
after it is measuring agreement with THIS.** When a human finally
looked, the verdict was that it was upside down. They were right, and the cost was
an entire session downstream of a decision made in ten seconds here.

Before authoring:

1. **Search for how the weapon class is carried and used.** Photographs of
   practitioners, not concept art, not other games. Ten seconds of reading beats
   four rounds of guessing at numbers.
2. **Write the answer into the spec as `_intent`,** as a sentence about the
   weapon: "head up, shaft crossing the lead shoulder", "blade angled up and
   forward from a lowered hand". That sentence is what the contact sheet gets
   judged against - see step 3.
3. **Sanity-check the obvious ones from the list below** before reaching for a
   search.

| class | at rest | in a swing |
|---|---|---|
| polearm, glaive, naginata, spear | **head UP** - shouldered, planted butt-to-ground, or at a guard with the blade at chest height or above. Never hanging at the feet | the head leads the arc; the shaft crosses in front of the body, never in the same vertical plane as the arm |
| sword | angled up and forward from a **lowered** hand, around +35 degrees. Straight down reads as dropped | edge leads; the wrist is not a hinge, the whole arm carries the arc |
| axe, hammer | head up or shouldered, the weight carried high | the head is the mass - it arrives last and it arrives hardest |
| fist weapon, gauntlet | worn, not gripped; a brawler's guard, both fists up | the hips drive it, not the shoulder |

**Hold the prop in a pose the wearer's own body could get into.** A one-handed
carry of anything longer than the character is tall does not sit in the same
plane as the arm, or it clips.

### 3. Render and verify

```bash
blender --background <rig>.blend --enable-autoexec --python scripts/anim_render.py -- spec.json out/
ffmpeg -start_number 0 -i "out/side_%03d.png" -vf "scale=240:-1,tile=6x6" sheet.png
```

The camera frames itself on the **whole animation's** bounds and solves its distance
from the field of view, so nothing leaves frame; `margin` (default 1.10) is the only
knob. Render **at least two angles** — a right-leg kick is invisible from the left.

**Then judge the sheet against the REFERENCE, not against itself.** Open the
`_intent` sentence from step 2a and check the sheet frame by frame against it:
is the head up, is the blade leading, does the shaft cross in front of the body.
A contact sheet only ever proves that the render matches the spec. It cannot tell
you the spec was right, and every stage downstream will treat it as ground truth
- so this is the last point in the pipeline where a wrong pose is cheap to fix.
If the sheet and the reference disagree, the reference wins and the spec changes.

### 4. Deliver a GIF, then check the GIF

```bash
ffmpeg -framerate 30 -start_number 0 -i "out/side_%03d.png" -framerate 30 -start_number 0 -i "out/tq_%03d.png" -filter_complex "[0]scale=420:-1[a];[1]scale=420:-1[b];[a][b]hstack=2,split[s0][s1];[s0]palettegen=stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:bayer_scale=3" -loop 0 anim.gif
```

**Read the sheet ONCE, at the size you need and no larger.** A contact sheet is
the most expensive object in this pipeline: an image is re-sent on every later
tool call in the same context, so a full-resolution sheet read early costs
hundreds of thousands of tokens by the end of a run. Tile it down, crop to the
limb in question when that is the question, and do not re-open it to re-check
something you could have measured. Where a check can be a NUMBER - does the
weapon leave the hand, does it pass through a limb, what angle does it sit at -
make it a number and read one line of text instead.

Then pull frames back out of the finished GIF and look at them — motion reads
differently from stills, and encode settings fail silently:

```bash
ffmpeg -i anim.gif -vf "select='not(mod(n,2))',tile=4x3" -vsync 0 verify.png
```

## An authored clip breaks the ones you did not author

Roblox's default `Animate` script plays idle, walk, run, jump, fall and climb at
**Core** priority. Anything you author and play at `Idle` or above **masks them
on every joint it poses**, for as long as it is playing.

So a full-body idle loop - the correct fix for a character standing there with a
weapon - stops the legs from moving when the player walks, because your clip is
posing the legs at a higher priority than the walk cycle. It looks exactly like
"the walk animation is missing", and it appears only on the character you
authored the idle for, which makes it read as a problem with that character's
weapon.

**Pick one and say which:**

- author the idle at **`Core`** priority, so the default walk still wins; or
- **do not pose the legs** in it - author only the arms and torso and let the
  default locomotion drive everything below the hips; or
- **author the locomotion set too** (walk and run at `Movement`), which is the
  only option if the carry pose has to change how the character walks.

**And check it, per character, in a playtest:** stand still, walk, run, jump,
land. Watch the LEGS. This costs about fifteen seconds per fighter and there is
no static check that can see it - the clip is correct, the rig is correct, and
the defect only exists while two clips are playing at once.

## R15 vs R6

**Prefer R15.** R15 has elbows and knees, so it has a joint for every angle a
reference shows, and FK maps one control bone to each.

**A custom-mesh R6 rig with no .blend** (rigid GLB parts + probed Motor6D C0/C1): author in
joint space with `scripts/r6_clip.py` (renders the real parts through the exact Motor6D chain,
grounds the root per key, reports foot y / stance slip / limb overlaps) and emit Luau with
`scripts/r6_luau.py` (verbatim Pose CFrames, R15 specs too, one replaced-wholesale folder).
Conversion lives in `scripts/r6_joint.py`. See traps 39-40.
A **standard R6 avatar** works the same way (proven 2026-10-22): probe the six Motor6Ds of a
`CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R6)` dummy (they exist in edit
mode), build box GLBs at the real part sizes at the chain's rest centres, and write rig.json;
the clip played in Studio matched the render at the contact key to 0.00002 studs.

R6 limbs are **rigid single blocks with no elbow**. A folded boxing guard is not a
pose R6 can hold at all; asking for it raises the whole arm. Use R6 only when the
game requires it, and expect stiff pose-to-pose motion — which is R6's native look,
not a defect.

## Getting it into Roblox — the full pipeline

Verified end to end, and it needs **no upload**.

```bash
# 1. author + preview until it reads right   ("preview": true)
blender --background <rig>.blend --enable-autoexec --python scripts/anim_render.py -- spec.json out/

# 2. generate the Studio builder for one or many specs
python scripts/to_roblox.py kick.json punch.json wave.json > build.lua
```

2b. **Prove the export before Studio:** `blender --background <rig>.blend --enable-autoexec --python scripts/rbx_axis_check.py -- spec.json --mid`.
   It compares every keyed part's full rotation between the render and the Roblox CFrame chain (traps 35-37).
   `to_roblox.py --folder ReplicatedStorage.X.Y --no-verify` emits a yield-free builder that returns a summary; spec `markers` become KeyframeMarkers.

3. Paste `build.lua` into `execute_luau`. It creates
   `ReplicatedStorage.CustomAnims` with one `KeyframeSequence` per spec, replacing
   any of the same name, then **verifies each one loads at its authored duration**
   and prints a report. Anything other than the durations you authored is a
   failure — do not move on.

4. Copy `references/studio-binder.lua` into a LocalScript under
   `StarterPlayer.StarterPlayerScripts`, edit its `BINDS` table, and you have
   key-triggered animations on the player's character (with respawn handling) and
   optionally mirrored onto a dummy.

Spec fields the exporter reads: `rbx_name` (Studio name), `priority` (default
`Action`, which overrides the stock walk/idle), `loop`.

**No upload:** `KeyframeSequenceProvider:RegisterKeyframeSequence(seq)` returns a
ContentId you assign straight to `Animation.AnimationId`. It needs only the
Animation capability, so a LocalScript can call it at runtime — no asset upload,
no moderation, no account. Only the **bare** string works (`hash://` and
`rbxasset://` both fail). Those ids are **session-local**: fine for testing, but
publishing needs real uploaded asset IDs. **`scripts/upload_animation.py` does that
headless** (2026-10-08): dump the KeyframeSequences from Studio, rebuild each as a
real .rbxm with Rojo, upload as Open Cloud assetType `Animation`, poll, and emit
`apply_ids.luau`, which sets an `AnimationId` attribute on each sequence. Verified
lossless (80/80 poses + markers) and playable on a character, with no
right-click "Save to Roblox" by hand.

Things that will catch you (details in traps 29–34):

- Modern rigs may carry **`AnimationConstraint`**, not `Motor6D` — 15 of them and
  zero Motor6D. Animations still bind by part name and play unchanged.
- `Enum.PoseEasingStyle` has **no `Quad`** — Linear/Constant/Cubic/Elastic/Bounce.
- You **cannot** preview a pose by writing `.Transform` in edit mode; that is the
  animation channel and only the Animator applies it. Verify the axis map by
  forward kinematics through the attachments instead.
- Studio tooling has blind spots: `capture_screenshot` fails while a script tab is
  showing rather than the 3D viewport, and play-mode output may be unreachable —
  so make the runtime script **diagnose itself on screen**, as the binder does.

Coordinate systems differ: **Roblox is +Y up / −Z forward, Blender is +Z up / −Y
forward.**

## Free library fallback

If authoring is not converging, the Creator Store carries free R15 animations and
`search_asset` finds them — free, pre-licensed, no quota, no upload, no moderation,
and already an Animation asset ID. Under an unattended-agent rule, an agent
searching and selecting is not a human intervention.


---
## Reference Module: `scenario-roblox-animation`

# Roblox animation and characters

Target line: Roblox Studio (October 2026 build) on macOS, driven through the scenario-roblox-expert
toolkit.

Expert level here means every clip, layer, IK chain and face is proven in Studio by numbers: which
track wins each joint, when each marker fires, what the server sees, and that the stepped pose
matches its source. An agent cannot drive the Animation Editor, so it builds clips in code, steps
them in Edit, plays them in a playtest and measures joints and tracks before it calls anything done.

unattended, proceed from tool schemas and flag the gap.

**REQUIRED BACKGROUND:** scenario-roblox-expert (channels, review loop, toolkit, current-Roblox
traps).

## Stance (the expert delta)

1. **Avatar joints are `AnimationConstraint`, not `Motor6D`.** The Avatar Joint Upgrade made R15
   `C0` and `C1` read-only (L1, L8). Procedural motion multiplies into `Transform` in PreSimulation,
   which applies as a deferred batch and does not replicate (Suphi Kaner, BRYp2-rdpXQ 00:00:33).
   Code that looks joints up must accept both classes.
2. **Load through the `Animator`, from the side that owns the rig.** The owning client plays its
   character's tracks and the server sees them (L6); the server plays NPC tracks and clients see
   them (L7). `Humanoid:LoadAnimation` is deprecated.
3. **Priority partitions joints; keys claim them.** A higher priority wins only the joints it keys,
   and an identity key still claims its joint (L4). In clips built in code, parent Poses that are
   only on the path need Weight 0, or they override lower tracks [added] (L4).
4. **Time gameplay with markers, never waits.** Use one event name with a parameter (Develuper,
   d5GGIJJyMpg 00:02:52). `GetMarkerReachedSignal` fired within one frame (L6); `KeyframeReached`
   needs named keyframes (BrawlDev, zSK7bOoxuig 00:25:25).
5. **Faces play as clips, not property writes.** On a player's dynamic head, a `FaceControls` write
   or a finished tween reverts to 0 within 0.5 s, even with every track stopped [added] (L10, L16).
   A face clip holds, replicates, and survives the mood animation.
6. **IKControls are created on the server; look-at weight is 0.999.** At weight 1 the neck twists
   when the target passes behind; `IKControl.Priority` orders the solves; `Pole` is set from code
   (Suphi Kaner, 8fV-XOOj6O4 00:18:56, 00:53:00, 00:54:40).
7. **Blender clips are 24 fps, armature only, no scale keys.** Leaf bones, NLA strips and All
   Actions go off; Force Start/End Keying and Simplify 0 stay on (Mykaiju, NI7GXKLwk6U 00:23:45 to
   00:27:07). 60 fps doubles the keys for no gain in gameplay (Nisky, EM9u4gIHoRg 00:07:55).
8. **Temporary ids are test fixtures.** `RegisterKeyframeSequence` hashes and `active://` ids work
   in Studio only; the shipped game references published `rbxassetid://` ids owned by the experience
   owner (Animation Editor docs).

## Establish first

- **Rig kind.** R15 avatar (AnimationConstraint, BallSocket limits), custom part rig (Motor6D),
  skinned mesh (Bones), or AnimationController creature. Run P1 instead of guessing.
- **Who plays what.** Player clips on the client, NPC clips on the server, cosmetic layers locally.
- **Server Authority.** When on, an Animator keeps at most 8 active tracks, and tracks are looked up
  each tick with `GetTrackByAnimationId`, never cached.
- **Character Controller Library.** When on, movement comes from `ControllerManager` and abilities;
  ability callbacks never yield.
- **Faces.** Is there a dynamic head (`Head` has `FaceControls`)?
- **Motion source.** Blender FBX, a custom-authored rig or motion, the Animation Editor, or code.
- **Publishing owner.** User or group; clips must be published under the experience owner.
- Defaults: R15, Action for gameplay clips, Idle and Movement for locomotion, 24 fps, markers named
  after the event with a parameter.

## Procedure

Code for every step is in `references/procedures.md` (P1 to P15), with the test that ran it and its
numbers.

1. **Inspect the rig (P1).** Run `AnimRig.joints`, `AnimRig.tree` and `AnimRig.path` on the model.
   GATE: joint classes are known, every animated part has a path from the root, and an Animator
   exists.
2. **Build or bring the clips (P2, P3, P10).** Code clips use `AnimClip.keyframes` or
   `AnimClip.curves`, are registered with `AnimClip.register` and loaded with `AnimClip.load`, which
   waits for `Length > 0`. Blender clips go through `blender_roblox_anim.py` (audit, export, sample)
   and `AnimClip.fromSamples`. GATE: stepped joint angles match the keys within 0.3 degrees; Blender
   bone tails match within 0.01 studs.
3. **Layer and time (P4).** Set priorities, weights and fades; key only the joints each clip owns;
   put markers on contact frames. GATE: `AnimClip.tracks(animator)` shows the intended winner per
   joint, and each marker fires once per cycle.
4. **Preview in Edit (P5).** Call `AnimClip.settle` first: a clip that ended on its own still blends
   into the next one (P3). `rbx_animation.pose_sheet` steps a track with `Animator:StepAnimations`,
   captures each time and builds one contact sheet. GATE: read the sheet; the frame differences are
   above zero; `AnimRig.reset` leaves no posed joint before the place is saved.
5. **Playtest (P6, P8).** Play player clips from the client and NPC clips from the server; read the
   joints on both sides. GATE: the server finds the client's track, both sides report the same joint
   angle, and a capture shows the pose.
6. **Layers, IK and faces (P9, P12, P7).** Procedural offsets go into `Transform` in PreSimulation
   and skip when `Animator.EvaluationThrottled` is true. IK comes from `AnimIK.reach` and
   `AnimIK.lookAt`; faces from `AnimFace.clip`. GATE: the measured neck yaw, IK gap and face values
   on the server, plus a capture each.
7. **Defaults and audit (P13, P14).** Replace default animations through the `Animate` values; run
   `AnimAudit.all`. GATE: no error or warning finding; after a state change the client plays the new
   clip, checked by `Length` and joint angle, not by id.
8. **Publish list.** List every clip to publish, its priority, loop and markers, and the owner.
   GATE: no temporary id in shipped code (`AnimAudit` rule `temp-animation-id`).

## Numbers

| Value                          | Number                                                                           | Relative to                      |
| ------------------------------ | -------------------------------------------------------------------------------- | -------------------------------- |
| Priority order                 | Core < Idle < Movement < Action < Action2 < Action3 < Action4                    | `Enum.AnimationPriority`         |
| Default Animate tracks         | idle at Core, mood at Idle                                                       | L6, player avatar                |
| Fade                           | `Play(0.4)` ramps weight 0.25 per 0.1 s                                          | L4                               |
| Same-priority blend            | weighted mean: 90 and 60 degrees give 75 at equal weights, 84 at 1 and 0.25      | L4                               |
| Action at weight 0.5 over Idle | 60 degrees between 90 and 30                                                     | L4                               |
| Marker at 0.25 s of playback   | fired at 266 ms, frame 16.3 ms                                                   | L6, speed 2                      |
| Stopped and Ended              | 500 and 816 ms for a 0.5 s playback                                              | L6                               |
| Natural end, then a new clip   | old pose blends in for 0.25 to 0.375 s (31.8 instead of 22.5 degrees at 0.25 s)  | L3                               |
| First load                     | Length 0 at `LoadAnimation`, 14 ms to load in Edit                               | L2                               |
| Neck layer of 45 degrees       | 41.9 degrees on the joint, head 45.5 degrees off the root                        | L8                               |
| IK reach                       | hand 0.20 to 0.23 studs from a reachable target within 0.1 s, same on the client | L9                               |
| IK limits                      | 4.17 studs from an unreachable target; 1.13 at Weight 0.5                        | L9                               |
| IK SmoothTime 0.5              | gap 1.81 to 0.37 studs over 0.6 s                                                | L9                               |
| Look-at                        | Weight 0.999; head within 0.05 degrees of the target                             | L9; Suphi Kaner                  |
| Face write or tween            | back to 0 within 0.5 s                                                           | L10                              |
| Face clip                      | JawDrop 0.55 on client and server; the open mouth shows in the capture           | L10                              |
| Blender to Studio              | worst bone-tail error 0.0002 studs, 10 bones, 25 frames                          | L12                              |
| Skin weights                   | at most 4 influences per vertex                                                  | skinning docs                    |
| Server Authority               | at most 8 active tracks per Animator                                             | Server Authority docs            |
| Dynamic head                   | 4,000 triangles; validation checks 5 animations from 17 FACS poses               | specs; Roblox Learn, OwhkWzSBnf0 |

## Quality gates

Measurable:

- `AnimAudit.all(game)` returns no error and no warning (P14).
- Every track the code plays reports `Length > 0`, the intended priority and `WeightCurrent` 1 at
  rest (`AnimClip.tracks`).
- Each marker the code listens to fires once per cycle at its time, within one frame.
- Server and client report the same joint angles for replicated tracks.
- Blender exports pass `audit` with no finding, and P10's tail error is under 0.01 studs.
- `AnimRig.dirty` is empty on every rig before the place is saved.

Visual (contact sheets of at most 1,600 px, `rbx_review.contact_sheet`):

- Pose sheet of each clip at 4 to 6 times: silhouettes read, arcs, no interpenetration, closed loop.
- Playtest captures: player clip, NPC clip, IK reach with the target visible, face close-up next to
  a neutral capture.
- Judge with `references/critique.md`.

## Common mistakes

| Mistake                                           | Symptom                                                                          | Fix                                                                                       |
| ------------------------------------------------- | -------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| Clip at Core or Idle                              | plays but the default idle wins                                                  | Action for gameplay clips                                                                 |
| Action clip keys the legs                         | legs freeze while walking                                                        | key only the joints the clip owns                                                         |
| Code-built clip with Weight 1 parents             | upper body overrides idle and walk                                               | Weight 0 on path-only Poses (`AnimClip.keyframes`)                                        |
| Playing right after a fresh register              | nothing moves, `Length` 0                                                        | `AnimClip.load` waits for `Length > 0`                                                    |
| `C0` writes on avatar joints                      | "Property is read only"                                                          | multiply into `Transform` in PreSimulation                                                |
| `FindFirstChildOfClass("Motor6D")` on R15         | nil on upgraded avatars                                                          | `AnimRig.joint` accepts both classes                                                      |
| Tweening `FaceControls`                           | expression flashes, then neutral                                                 | `AnimFace.clip` played on the Animator                                                    |
| `task.wait` for hit timing                        | hits drift with speed and lag                                                    | markers with parameters                                                                   |
| Preview left posed in Edit                        | saved place shows the pose                                                       | `AnimRig.reset(rig)`                                                                      |
| `rig.HumanoidRootPart` on a Custom skinned import | nil: the importer names the root `RootPart` (2 x 2 x 1), and bones never collide | `AnimRig.prepareImport`; clips authored before it still bind (`references/characters.md`) |
| Measuring right after another clip ended          | first 0.3 s blends toward the old end pose                                       | `AnimClip.settle` in Edit; deliberate fades in game                                       |
| Checking a replaced default by its id             | id matches while the old clip plays                                              | check `Length` and the joint after a state change                                         |
| 60 fps or scale keys in Blender                   | heavy clips, scale ignored                                                       | 24 fps, rotation and location only                                                        |
| LookAt Weight 1                                   | neck twists when the target is behind                                            | 0.999                                                                                     |
| Shipping a temporary id                           | works in Studio, fails live                                                      | publish under the experience owner                                                        |
| Animator created on a client for a shared rig     | others never see it                                                              | create it on the server                                                                   |

## Handoffs

- **Receives from scenario-roblox-assets:** imported rigs and skinned meshes, including rigged
  characters and motions generated by local Blender. Motions arrive as FBX or Blender files and go
  through P10; rigs arrive as Models that P1 inspects.
- **Delivers to scenario-roblox-gameplay:** clips with markers at contact frames and their
  parameters; gameplay owns the hitboxes, state and NPC behavior that call them.
- **Delivers to scenario-roblox-vfx-audio:** marker names and times for footsteps, impacts and
  trails.
- **Works with scenario-roblox-networking:** look direction replication, Server Authority track
  rules, client-only cosmetic layers.
- **Works with scenario-roblox-performance:** Animator counts, NPC culling (anchor and disable
  Animators out of range, RDC 2025 rwLEnBtXr30 00:09:24), `stepAnimation` cost.
- **Works with scenario-roblox-architecture:** where animation controllers live (client modules for
  player characters, server services for NPCs).
- **Asks the user** to publish the listed clips; agents never upload.

## Current Roblox notes

- Avatar Joint Upgrade: R15 avatars spawn with 15 AnimationConstraint joints and 14
  BallSocketConstraints (L1).
- `Workspace.AuthorityMode` is not readable from plugin-level Luau (RobloxScript capability): ask
  the user whether Server Authority is on.
- Character Controller Library is opt-in. With it off, `require("@rbx/AvatarAbilities")` never
  returns on the client and returns a table on the server (L15).
- Adaptive Animation: `HumanoidRigDescription:AutoRig` needs RobloxScript capability; joint mapping
  and T-pose are set in the Adaptive Animation tool (GUI). Mapping joints from code did not retarget
  a clip onto renamed parts (L14).
- `AnimationGraphDefinition` exists; graphs are edited in the Graph Editor (GUI).
- The Animation Editor opens from Avatar > Clip Editor in the current UI.

## References

- [`references/procedures.md`](references/procedures.md): P1 to P15 with full code, test ids and
  results.
- [`references/characters.md`](references/characters.md): Custom skinned import to a rig, player and
  NPC playback scripts, creature foot planting, dynamic head cages and validation, FBX import
  checks, character cost.
- [`references/expert-notes.md`](references/expert-notes.md): principles by expert, with timestamps.
- [`references/critique.md`](references/critique.md): the rubric for judging animation work.
- [`references/gui-paths.md`](references/gui-paths.md): Animation Editor, import, faces and beta
  toggles for a human or computer-use agent.
- [`references/sources.md`](references/sources.md): every source with credentials and timestamps.
- [`scripts/rbx_animation.py`](scripts/rbx_animation.py): kit inlining, Blender wrapper, sample
  loader, Edit pose sheets.
- [`scripts/blender_roblox_anim.py`](scripts/blender_roblox_anim.py): headless Blender test rig,
  audit, FBX export, re-import and samples.
- [`scripts/agentkit/animation/`](scripts/agentkit/animation/): AnimRig, AnimClip, AnimAudit, AnimIK
  and AnimFace Luau modules.
