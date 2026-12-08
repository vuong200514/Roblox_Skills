# 🦈 Master 3D Creature, Pet, Relic Egg & Asset Modeling Skill Package

> **100% Standalone • Paid-SaaS-Free • Blender (4.x/5.x) + Roblox Studio Production Modeling Suite**  
> Đóng gói đầy đủ bộ skill dựng hình 3D chuyên sâu cho **Creatures & Pets đa Biome (42 loài × Base/Evo1/Evo2 = 126 form)**, **Companion Pets**, **50 Noble Relic Eggs**, **Projectiles**, **Kiến trúc vòm/trạm**, cùng quy trình **Conformal Surface `S(u, θ)`**, **12 Quality Gates**, **Contact Sheet QA** và **Color-Safe Roblox Open Cloud Upload**.

---

## ✨ Điểm nổi bật của gói Skill

1. **Quy trình Conformal Mastercraft V26/V29 & Biome 6 Divine-Craft:**
   - Toàn bộ giáp, vảy, rãnh phát sáng, viền giáp được tính bám khít trên mặt tham số **`S(u, θ) + h·N(u, θ)`** (không dán khối thô lồi lõm lên thân cong).
   - Mọi chi/vây/càng phân rã **3–4 khớp thật** có khớp nối (`Socket Collar` → `Upper` → `Elbow/Knee` → `Forearm` → `Clawed Palm/Paddle`), xuất kèm `limb_chains` và `muzzle` JSON ăn khớp `1:1` với pipeline Rigging Smooth-Skinned V27.
   - Đảm bảo **0% tái sử dụng xuyên loài** và biến hóa hình thái thực sự qua `Base → Evo1 → Evo2` (không phải phóng to đồng đều).
2. **Style Lock chuẩn Roblox Stud + Chiseled Low-to-Mid Poly:**
   - **Flat Clay Golden Rule:** Model phải sắc nét, cơ bắp, đúng giải phẫu ngay ở chế độ đất sét mờ `0%` texture & `0%` VFX.
   - Mắt thú săn mồi hốc sâu (`SocketDark`, mày gườm `18°–25°`), răng nanh 3D riêng biệt, vây cánh bản rộng thủy động lực học (`chord/span >= 0.34–0.58`), cấm aura nhựa gắn cứng vào `.glb`.
   - 3 tầng vật liệu chuẩn Roblox: `ClassicStuddedHide` (da/giáp), `SmoothPlastic` (nanh/móng/kim loại/hốc mắt), `Neon` (`<= 10–15%` diện tích).
3. **12 Quality Gates, Contact Sheet QA & Đồng bộ hệ trục:**
   - Bộ script Blender tự động kiểm tra watertight, backface, floater, ngân sách tam giác và chụp Contact Sheet nhiều góc (`Base | Evo1 | Evo2` + close-up đầu/khớp + clay + backface magenta).
   - Công thức chuẩn hóa hệ trục **`b2r → to_norm_r → r_to_exp_b`** bảo đảm `100%` model hướng đúng `-Z` tiến / `+Y` lên trong Roblox (không bao giờ bơi giật lùi).

---

## 🗺️ Kiến trúc Pipeline Tổng thể

```mermaid
flowchart LR
    A["Style Lock & Concept Vault"] --> B["Conformal Builder (V26/V29 / B6 Divine-Craft)"]
    B --> C["4 Artifacts: .glb + Slim/Full MeshData + _limb_meta.json"]
    C --> D["12-Gate Topology & Contact Sheet QA (Clay/Backface/Budget)"]
    D --> E["Color-Safe Roblox Open Cloud Upload (3 Surface Tiers)"]
    E --> F["Animation Package (V27 Smooth-Skinned 27-50+ Bones & ClipsV3)"]
```

---

## 📁 Cấu trúc thư mục

```text
3DModeling/
├── SKILL.md                                     # Entry point chuẩn Agent Skill (Antigravity / Claude / Cursor / Codex)
├── README.md                                    # Tài liệu hướng dẫn sử dụng & kiến trúc tổng quan
├── .gitignore                                   # Quy chuẩn Git sạch
├── references/
│   ├── BIOME_1_TO_6_PET_MODEL_PLAYBOOK.md       # ⭐ Playbook đầy đủ 42 loài Biome 1-6, API V26/V29/B6, Palettes & Fixers
│   ├── CONSOLIDATED_CRAFT_MANUAL.md             # Cẩm nang kỹ thuật tổng hợp Blender 5.x, Sculpting & Export
│   ├── iconic-creature-design/                  # 400+ design patterns (Land, Flying, Underwater, Bug) & Evolution Playbook
│   ├── mesh-qa/                                 # Checklist topology, anatomy refs & công thức sửa lỗi lưới
│   ├── roblox-3d-model/                         # Quy trình Hard-Surface/Kiln, Studio wiring & traps
│   ├── blender-core/                            # Blender 5.x API changes & bpy patterns
│   ├── blender-sculpting/                       # Forms & bake sources
│   ├── blender-geometry-nodes/                  # Geometry Nodes recipes
│   ├── blender-pbr-materials/                   # PBR values reference
│   ├── blender-texturing/                       # Trims, tiling & painting
│   ├── blender-export-pipelines/                # Export guides cho Roblox, Unity, Unreal, Godot/Web
│   └── scenario-roblox-assets/                  # Procedures, avatar checks, critique & expert notes
├── scripts/
│   ├── blender-asset-qa/                        # qa_check.py, review_shots.py (Contact Sheet QA)
│   ├── mesh-qa/                                 # Topology & anatomical mesh audits
│   ├── roblox-3d-model/                         # Kiln/Hard-surface Roblox pipeline helpers
│   ├── blender-core/                            # env_report.py, run_in_blender.py
│   ├── blender-export-pipelines/                # export_asset.py
│   └── ... (28 bộ script Blender & Roblox Asset Automation)
└── assets/
    └── blender-addon-development/               # Template chuẩn Blender Add-on manifest & UI
```

---

## 🚀 Cài đặt vào dự án AI Agent

```bash
# Antigravity / Universal Agent format
cp -r 3DModeling /path/to/your-project/.agents/skills/roblox-3d-modeling-and-creatures

# Hoặc Claude Code format
cp -r 3DModeling /path/to/your-project/.claude/skills/roblox-3d-modeling-and-creatures
```

---

## 🛠️ Quickstart CLI (Blender Headless QA)

```powershell
# 1. Kiểm tra môi trường Blender
blender -b --factory-startup -P scripts/blender-core/env_report.py

# 2. Chạy Topology & Asset QA Gate
blender -b --factory-startup -P scripts/blender-asset-qa/qa_check.py -- --input my_creature.glb

# 3. Xuất Contact Sheet đa góc (Clay + Color + Closeups) để review hình khối
blender -b --factory-startup -P scripts/blender-asset-qa/review_shots.py -- --input my_creature.glb --out-dir ./qa_views
```

---

## ✅ Checklist QA trước khi Export / Rigging

- [ ] Hình khối đọc rõ và uy lực ngay ở chế độ Flat Clay (`0%` texture, `0%` VFX).
- [ ] `0` lỗ hở (`open_edges = 0`), `0` mặt lật ngược (`backface = 0`), `0` vật thể bay lơ lửng (`floater = 0`).
- [ ] Đúng ngân sách tam giác (`Eggs <= 1,180`, `Pets <= 2,500`, `Base <= 7,500`, `Evo2 <= 12,000`, `single MeshPart < 14,000`).
- [ ] Đủ 4 output artifacts (`.glb`, slim/full `MeshData.luau`, `_limb_meta.json`) và đúng chuẩn hướng `-Z` tiến / `+Y` lên.
- [ ] Tầng vật liệu đúng chuẩn (`ClassicStuddedHide` / `SmoothPlastic` / `Neon <= 15%`), đã xóa `PackageLink` & `SurfaceAppearance` rỗng khi stage.
