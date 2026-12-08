# ✨ Master VFX, Particles, Trails, 3D Shaders & Lighting Skill Package

> **100% Standalone • Paid-SaaS-Free • Roblox Studio + Blender Production VFX & Lighting Suite**  
> Đóng gói đầy đủ bộ skill làm **VFX hạt (`ParticleEmitter` & Flipbooks)**, **Vệt vũ khí & Dải năng lượng (`Trail` & `Beam`)**, **VFX 3D Mesh & Đạn năng lượng (`ForceField` + `Neon`)**, **Tụ lực `1.5s` 3 pha**, **Ánh sáng / Khí quyển / PostFX / Thời tiết (`Lighting`, `Atmosphere`, `Bloom`, `Weather FX`)**, và **Quy trình Blind VFX Review + QA Studio ở 120 FPS**.

---

## ✨ Điểm nổi bật của gói Skill

1. **Hệ thống Hạt, Flipbook, Trail & Beam chuẩn 120 FPS:**
   - Thiết kế bảng màu 3 sắc độ, kẹp độ sáng chống cháy trắng ban ngày (`Brightness <= 1.38`, `LightEmission <= 0.42`, cấm trắng tinh `#FFFFFF`), cấm 2D sticker chắn camera (`ParticleOrientation.VelocityPerpendicular` cho vòng xung kích).
   - Kỹ thuật vẽ/render flipbook (`2×2`/`4×4`/`8×8`), đúng trục UV cho `Beam` (rộng ngang dải, dài dọc hướng bay), `Trail` bám khớp sống & thu hồi sạch khi bị cancel/stun.
2. **3D Mesh VFX & Đạn Năng Lượng (`ForceField` Fresnel + `Neon` Core):**
   - Cấm tuyệt đối cục `Part` thô & cấm `Neon` tối bẹt lì (`HSV V <= 0.52`) ở vỏ ngoài đạn — dùng vỏ rỗng `ForceField` phát sáng (`V >= 0.88`) bọc lõi `Neon` sắc nét + `CLOUD_YAW_FIX` (`180°` Y) + `0` quota `EditableMesh` ở Play mode.
   - Đồng bộ tụ lực `1.5s` 3 pha (Suction → Helical Beams & Core → `>= 95%` Ready Flash → Release).
   - Tích hợp sẵn **`EmitVFX.luau`** (hệ đồng hồ chung `handle:freeze(0.06)` / `handle:setTimeScale(0.1)` đóng băng đồng thời Hạt + Trail + Light + Mesh Tween).
3. **Lighting, Atmosphere, PostFX & Weather FX:**
   - Công thức căn chỉnh `Lighting` (`Future`/`ShadowMap`), `Atmosphere` (`Density`/`Haze`/`Glare`/`Decay`), `Bloom`, `ColorCorrection`, `SunRays`, `DepthOfField`, chuyển mượt preset Ngày / Đêm / Đấu trường / Boss / Dưới nước (`LightingAndAtmospherePreset.luau`).
   - Bộ script & bảng thông số Weather FX (sét, mưa, tuyết, sương mù, vật liệu ướt) & Time-of-Day từ Blender.
4. **Blind VFX Review & Live Studio QA:**
   - Quy trình kiểm định bằng `effect_spec.md`, xem slow-motion `0.1×`, giữ camera `2–4s` trong live viewport Studio để hạt mô phỏng thật, kiểm soát rò rỉ sau `100` lần spam/cancel.

---

## 🗺️ Pipeline Sản Xuất VFX & Lighting

```mermaid
flowchart LR
    A["1. effect_spec.md\n(3-Value Palette + Timing)"] --> B["2. Textures & 3D Meshes\n(Blender Flipbooks / Cloud MeshParts)"]
    B --> C["3. Layer Assembly\n(Particles + Trails + Beams + 3D Shell + Lights)"]
    C --> D["4. EmitVFX Unified Clock\n(EmitDelay / EmitCount / Hitstop freeze)"]
    D --> E["5. Lighting & Atmosphere\n(Daylight Clamp + Bloom + PostFX)"]
    E --> F["6. Blind VFX Review\n(0.1x Slow-Mo + Live Studio Capture)"]
```

---

## 📁 Cấu trúc thư mục

```text
VFX/
├── SKILL.md                                           # Entry point chuẩn Agent Skill (Antigravity / Claude / Cursor / Codex)
├── README.md                                          # Tài liệu hướng dẫn & kiến trúc tổng quan
├── .gitignore                                         # Quy chuẩn Git sạch
├── references/
│   ├── 01_PARTICLES_TRAILS_BEAMS_FLIPBOOKS_MANUAL.md  # Cẩm nang ParticleEmitter, Flipbook, Trail & Beam chuẩn 120 FPS
│   ├── 02_3D_MESH_VFX_AND_PROJECTILE_SHADERS.md       # Cẩm nang 3D Mesh VFX, ForceField+Neon Projectile & 1.5s Hold-Charge
│   ├── 03_LIGHTING_ATMOSPHERE_POSTFX_MANUAL.md        # Cẩm nang Lighting, Atmosphere, Bloom, ColorCorrection & Weather FX
│   ├── 04_BLIND_VFX_REVIEW_AND_STUDIO_QA.md           # Quy trình Blind VFX Review, 0.1x Slow-Mo & Live Studio Capture QA
│   ├── CONSOLIDATED_CRAFT_MANUAL.md                   # Cẩm nang hợp nhất toàn bộ VFX & Lighting
│   ├── vfx-encyclopedia/                              # 10 tài liệu chuyên sâu: design, craft, motion, mesh-shapes, explosions, textures, flipbooks, camera-world...
│   ├── blender-time-of-day/                           # Bảng thông số light-values, fog-volumetrics, night-and-moods
│   ├── blender-weather-fx/                            # Bảng thông số weather-values, realtime-engines
│   ├── syphodev-roblox-vfx/                           # Thư viện mẫu VFX chuyên nghiệp
│   └── scenario-roblox-vfx-audio/                     # Procedures, critique, expert-notes, traps
├── scripts/
│   ├── syphodev-roblox-vfx/                           # compose.py, find_vfx.py, verify_vfx.py, vfxpaint.py, vfxtex.py, obj_to_fbx.py
│   ├── scenario-roblox-vfx-audio/                     # rbx_vfx_audio.py + AgentKit Luau
│   ├── blender-lighting-lookdev/                      # turntable.py, _bpyx.py
│   ├── blender-time-of-day/                           # scene_mood.py, _bpyx.py
│   ├── blender-weather-fx/                            # lightning.py, precipitation.py, surface_weather.py, _bpyx.py
│   └── blender-simulation/                            # sim_setup.py, _bpyx.py
└── templates/
    └── luau/
        ├── EmitVFX.luau                               # ⭐ Unified-Clock Attribute VFX Player (freeze / setTimeScale / EmitDelay)
        ├── WeaponTrailAndBeamKit.luau                 # ⭐ Kit tạo Trail vũ khí, Beam xoắn ốc, Shockwave VelocityPerpendicular & Light flash
        └── LightingAndAtmospherePreset.luau           # ⭐ Hệ chuyển preset Lighting + Atmosphere + PostFX mượt 120 FPS
```

---

## 🚀 Cài đặt vào dự án AI Agent

```bash
# Antigravity / Universal Agent
cp -r VFX /path/to/your-project/.agents/skills/vfx-particles-trails-lighting

# Claude Code
cp -r VFX /path/to/your-project/.claude/skills/vfx-particles-trails-lighting
```
