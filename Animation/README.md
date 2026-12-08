# 🎬 Master Animation, Smooth-Skinned Rigging & Animation-VFX Sync Skill Package

> **100% Standalone • Paid-SaaS-Free • Blender + Roblox Studio Production Suite**  
> Đóng gói đầy đủ bộ skill làm **Rigging Smooth-Skinned (25–59 xương)**, **Animation 30-FPS `ClipsV3` & R6/R15/`AnimationConstraint`**, cùng **cẩm nang + mã nguồn đồng bộ Animation ↔ VFX chuẩn từng frame (`120 FPS` safe)**.

---

## ✨ Tính năng & Phạm vi gói Skill

1. **Smooth-Skinned Multi-Bone Rigging (`25–59` Bones):**
   - Chuẩn hóa bộ xương theo đúng giải phẫu từng loài (Apex Sharks/Leviathans, Turtles/Reptiles, Medusae/Cephalopods, Crustaceans/Mantis, Humanoids R15/R6).
   - Cơ chế **`[AUTO-ORIENT]`** tự động phát hiện trục tiến (`+Y` Blender → `-Z` Roblox, chống bơi giật lùi/moonwalk).
   - Kỹ thuật **Core-Corridor Bone Z**, **Parent-Pinned Inner `20%` Socket Skinning**, **KDTree Tentacle Weight Transfer**, giới hạn tối đa `4` bone influences/vertex → **`0` rách seam, `0` đứt cổ/khớp**.
2. **Animation Authoring (Blender 4.x/5.x → Roblox Studio):**
   - Pipeline **8-Clip 30-FPS (`ClipsV3`)**: `SwimIdle`, `SwimFast`, `Charge1_5s`, `BiteAttack`, `AttackCombo2`, `AttackCombo3`, `RangedFire`, `SkillCast` + procedural overlays (`EatMeat`, tripod leg gait, hurt flinch).
   - **4-Phase Game-Feel Strike Envelope**: `Anticipation Coil (0–24%)` → `Explosive Snap (22–36%)` → `Hitstop Lock (35–56%)` → `Follow-Through & Recovery (56–100%)`.
   - Hỗ trợ đầy đủ cả **Standard Roblox `Animator` / `KeyframeSequence` / R15 `AnimationConstraint` / R6** và **Custom Native `ClipsV3` Sampler (`--!strict` + `--!native`)**.
3. **Đồng bộ Animation ↔ VFX chuẩn Production (6 Trụ cột):**
   - **Bone-Proxy Spatial Sync (`SkinAnchor_*`):** Cập nhật `Motor6D.C0` trực tiếp từ `Bone.TransformedWorldCFrame` cùng frame với `bone.Transform` + batching `workspace:BulkMoveTo`.
   - **4-Phase Strike Timing Sync:** Đồng bộ chính xác `Trail` theo lưỡi vũ khí/vây, `impactDelay` (`0.06–0.08s`), 3D Cloud Phantom Weapon (`CLOUD_YAW_FIX` + `bodyDim` wide-wingspan clamp), và live callback `getAnchorCF()` bám sát rig đang di chuyển nhanh.
   - **`1.5s` Hold-to-Charge 3-Phase Sync:** Một đồng hồ `chargeRatio` (`0 → 1`) duy nhất điều khiển cả pose gồng, tremor, 3 pha VFX (suction → helical beams + core → `>= 95%` ready flash) và release (normal combo vs 3D projectile / breaker nova).
   - **Unified Hitstop Sync:** Đóng băng đồng thời Animation (`timeScale = 0.14` + micro-shudder) và VFX (`EmitVFX` `handle:freeze(0.06)` đóng băng `ParticleEmitter`, `Trail`, và Mesh tween trên cùng 1 clock).
   - **Marker & Server-Authority Sync:** `GetMarkerReachedSignal()`, cleanup an toàn trên cả `Stopped` & `Ended`, và `RunService:BindToSimulation()` chống lỗi rollback.
   - **Visual Craft & QA Gate:** Kiểm soát contrast dưới ánh sáng ban ngày, cấm 2D sticker che mặt/camera, **`0.000°` camera roll**, và kiểm thử slow-motion `0.1×` + live viewport.

---

## 🗺️ Kiến trúc Pipeline Tổng thể

```mermaid
flowchart LR
    subgraph Blender["1. Blender Headless Pipeline"]
        A["Canonical Mesh (.glb)"] --> B["Auto-Orient (+Y) & 25-59 Bone Rig"]
        B --> C["Continuous Weight & Seam Audit"]
        C --> D1["8-Clip 30-FPS ClipsV3 (.json/.luau)"]
        C --> D2["KeyframeSequence / FBX (R6/R15)"]
    end

    subgraph Runtime["2. Roblox Runtime Animation"]
        D1 --> E1["SkinAnimationSampler.luau (--!native)"]
        D2 --> E2["AnimatorTrackController.luau (Animator)"]
        E1 --> F["SkinAnchor_* Bone-Proxy CFrames"]
        E2 --> G["GetMarkerReachedSignal() Events"]
    end

    subgraph VFXSync["3. Animation ↔ VFX Sync Bridge (120 FPS)"]
        F --> H["AnimationVFXSyncBridge.luau"]
        G --> H
        H --> I1["Live Weapon Trails & Flipbooks"]
        H --> I2["3D Phantom Weapons (CLOUD_YAW_FIX)"]
        H --> I3["1.5s 3-Phase Charge & Muzzle Sync"]
        H --> I4["EmitVFX Unified-Clock Hitstop"]
    end
```

---

## 📁 Cấu trúc thư mục

```text
Animation/
├── SKILL.md                                     # Entry point chuẩn Agent Skill (Antigravity / Claude / Cursor / Codex)
├── README.md                                    # Tài liệu hướng dẫn sử dụng & kiến trúc tổng quan
├── .gitignore                                   # Quy chuẩn Git sạch (không rác cache/blend1/secret)
├── references/
│   ├── 01_SMOOTH_SKINNED_RIGGING_MANUAL.md      # Cẩm nang Rigging Smooth-Skinned 25-59 xương & Zero-Seam
│   ├── 02_ANIMATION_AUTHORING_AND_CLIPSV3.md    # Cẩm nang làm 8-Clip 30-FPS, 4-Phase Envelope & format ClipsV3
│   ├── 03_ANIMATION_VFX_SYNC_PLAYBOOK.md        # ⭐ Cẩm nang ĐỒNG BỘ ANIMATION ↔ VFX ĐẦY ĐỦ (6 trụ cột)
│   ├── 04_TROUBLESHOOTING_AND_TRAPS.md          # Top 20 lỗi production & cách sửa dứt điểm
│   ├── 05_CUSTOM_RIGGING_AND_ANATOMY_DECOMPOSITION_PLAYBOOK.md # ⭐ Lý thuyết & toán học phân tích bộ phận + Custom Rig đa hệ loài/nhân vật/mecha
│   ├── 06_V27_RIGGING_CLIPSV3_SYNC_PLAYBOOK.md  # ⭐ Playbook V27 Rigging 6 Biome (126 form), Bone Regex, 27 SkinAnchor, C_B2R + <7h Binary & Launch Checklist
│   ├── CONSOLIDATED_CRAFT_MANUAL.md             # Tài liệu kỹ thuật đầy đủ Blender + Roblox Headless + Studio
│   ├── roblox-animation/                        # Pose JSON mẫu (punch, roundhouse, wave, uppercut), pose-recipes, studio-binder, traps
│   ├── roblox-animation-vfx/                    # Toàn bộ deep references: character/creature anim, full.md, vfx-design/craft/motion/mesh/explosions/textures/camera
│   └── scenario-roblox-animation/               # Procedures, characters, critique, expert-notes, gui-paths, sources
├── scripts/
│   ├── custom-rigging/                          # custom_auto_rigger_reference.py, tentacle_kdtree_seam_repair.py, quadruped_rig.py
│   ├── blender-character-rigging/               # _bpyx.py, rigify_build.py, bind_mesh.py, rig_check.py, stress_poses.py
│   ├── blender-animation/                       # _bpyx.py, bake_action.py, loop_check.py, retarget.py
│   ├── blender-facial-shapekeys/                # _bpyx.py, shapekeys.py
│   ├── skinned-pipeline/                        # combat_rig_kinematics.py, audit_posed_seams.py, rebuild_clips_v3.py, stage_skinned_v4.py
│   ├── roblox-headless/                         # anim_render.py, calibrate_rig.py, to_roblox.py, r6_clip.py, upload_animation.py, dump_kfs.luau...
│   └── scenario-roblox-animation/               # blender_roblox_anim.py, rbx_animation.py + Luau AgentKit (AnimAudit/Clip/Face/IK/Rig)
└── templates/
    └── luau/
        ├── SkinAnimationSampler.luau            # Runtime 120-FPS Native Sampler cho ClipsV3 + SkinAnchor sync
        ├── AnimationVFXSyncBridge.luau          # ⭐ Module cầu nối đồng bộ Animation ↔ VFX đầy đủ
        ├── EmitVFX.luau                         # Attribute-driven VFX Emitter hỗ trợ Unified-Clock Hitstop (`freeze`/`setTimeScale`)
        └── AnimatorTrackController.luau         # Controller chuẩn cho Roblox Animator + GetMarkerReachedSignal + BindToSimulation
```

---

## 🚀 Cài đặt vào dự án AI Agent (Antigravity / Claude Code / Cursor / Codex)

### Cách 1: Copy trực tiếp vào workspace dự án (Khuyên dùng)
```bash
# Antigravity / Universal Agent format
cp -r Animation /path/to/your-project/.agents/skills/animation-and-vfx-sync

# Hoặc Claude Code format
cp -r Animation /path/to/your-project/.claude/skills/animation-and-vfx-sync
```

### Cách 2: Cài global trên máy cá nhân
```bash
# Antigravity global
cp -r Animation ~/.gemini/config/skills/animation-and-vfx-sync
```

Agent sẽ tự động đọc YAML frontmatter trong `SKILL.md` và mở đúng file trong `references/`, `scripts/`, `templates/` theo cơ chế **Progressive Disclosure** (không tốn token thừa).

---

## 🛠️ Quickstart CLI (Blender & Audit)

```powershell
# 1. Kiểm tra rig (bone hierarchy, unnormalized weights, >4 influences)
blender -b my_rig.blend --python scripts/blender-character-rigging/rig_check.py

# 2. Stress test biến dạng khớp ở các tư thế cực hạn
blender -b my_rig.blend --python scripts/blender-character-rigging/stress_poses.py

# 3. Kiểm tra vòng lặp animation (yêu cầu delta frame 0 vs N < 2e-3)
blender -b my_anim.blend --python scripts/blender-animation/loop_check.py -- --action SwimIdle

# 4. Bake từ Control Rig sang Export Skeleton sạch
blender -b my_anim.blend --python scripts/blender-animation/bake_action.py -- --action BiteAttack

# 5. Audit toàn bộ seam tear & steep pivot trên các model đã rig
blender -b --factory-startup -P scripts/skinned-pipeline/audit_posed_seams.py -- --studio-dir ./studio --build-dir ./build
```

---

## 🔌 Quickstart Luau (Đồng bộ Animation ↔ VFX trong Roblox)

```luau
--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SkinAnimationSampler = require(ReplicatedStorage.Shared.Animation.SkinAnimationSampler)
local AnimationVFXSyncBridge = require(ReplicatedStorage.Shared.Animation.AnimationVFXSyncBridge)
local EmitVFX = require(ReplicatedStorage.Shared.Animation.EmitVFX)

-- 1. Bind smooth-skinned rig + SkinAnchor bone-proxies
SkinAnimationSampler.Bind(rigModel, clipModule, motors, jointParts)

-- 2. Trong RenderStepped (120 FPS): bước animation + đồng bộ SkinAnchor cùng frame
SkinAnimationSampler.Step(motors, phase, speed, attackProgress, variant, isRanged, dt)

-- 3. Kích hoạt đồng bộ Attack Animation ↔ VFX (Trail + Impact Delay + Live Anchor + Hitstop)
local attackSync = AnimationVFXSyncBridge.StartAttackVFX({
    RigModel = rigModel,
    JointParts = jointParts,
    WeaponJoints = { "Jaw", "PectoralFinL" },
    ImpactDelaySec = 0.07,
    OnWindUp = function(anchorCF)
        -- Bật weapon trail bám sống vào SkinAnchor
    end,
    OnImpact = function(getLiveAnchorCF)
        local handle = EmitVFX.play(vfxTemplate, getLiveAnchorCF())
        -- Khi trúng mục tiêu: đồng bộ Hitstop cả Animation + VFX trên 1 clock!
        AnimationVFXSyncBridge.TriggerHitstop(rigModel, handle, 0.075, 0.14)
    end,
})
```

---

## ✅ Checklist QA trước khi Release / Commit

- [ ] `pivot_issues == 0` và `seam_tear_issues == 0` sau khi chạy `audit_posed_seams.py`.
- [ ] Cyclic clips đóng vòng mượt (`loop_check.py` `< 2e-3`).
- [ ] Mọi VFX gắn vào rig chạy bằng `SkinAnchor_*` / `Bone.TransformedWorldCFrame` / live callback `getAnchorCF()` (không bị tách rời khi nhân vật dash/bơi nhanh).
- [ ] Đã test ở tốc độ `0.1×` (slow motion): Trail mở đúng frame vung tay/đớp hàm, Impact VFX nổ khớp `1:1` với frame va chạm, Hitstop đóng băng đồng thời cả xương + particle + trail + mesh.
- [ ] Không có lỗi Console, không có leak instance sau 100 lần cancel combo liên tiếp, `0.000°` camera roll khi di chuyển.
