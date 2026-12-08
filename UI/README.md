# 🎨 Master Stylized & AAA Crystal-Glass Roblox UI, HUD & Icon Skill Package

> **100% Standalone • Paid-SaaS-Free • AAA Crystal-Glass Real-Artwork Translucent UI + StudUI Kit + Icon Cutout/Upload + 120-FPS HUD Suite**  
> Đóng gói đầy đủ **2 hệ thiết kế chuẩn sản xuất**:
> 1. **Hệ AAA Crystal-Glass / Broadcast Esports (`crystal-glass-aaa/`)**: Tư duy bóc tách concept 10 tiêu chí, quy trình 7 bước, nghệ thuật tạo **ảnh background thật có độ trong suốt quang học (Optical Frosted-Glass Translucency)** riêng từng màn hình, chia **4 góc Retina 512px 4× SSAA** (chống mờ tự động 1024px của Roblox), khóa mask vát góc 1:1 (`PixelLockedShowcase`), đổ bóng chữ (`DarkDrop`/`LightEtch`/`GlowRim`), chống ô vuông tofu `▯`, ẩn HUD nền (`ModalLayer`) và quy trình QA 15 điểm trên Live Studio.
> 2. **Hệ Chunky Stylized Simulator (`stud-ui-clean-roblox/` + `syphodev-roblox-ui/`)**: `StudUI` + `StudMotion`, Kho 42 KB Icon đã kiểm chứng (`CheckUIIcons.luau`), Pipeline tạo/tách nền/upload/verify Icon, dựng UI headless từ 1 spec ra PNG Mockup + `.rbxmx` + Luau, và chuẩn tối ưu 120 FPS (Zero-HarfBuzz Dirty Check + Pooled ViewportFrame).

---

## ✨ Điểm nổi bật của gói Skill

1. **Hệ thống AAA Crystal-Glass & Real-Artwork Translucent UI (`crystal-glass-aaa/`):**
   - **3 bộ Cẩm nang Chuyên sâu (`references/crystal-glass-aaa/`):**
     - `01-design-thinking-and-architecture.md`: Cách tư duy chẩn đoán UI xấu vs AAA, bảng chấm 10 tiêu chí, quy trình 7 pha từ Concept -> Token -> Polygon -> Background -> 4× SSAA -> Luau -> Live QA, cách đổi hệ sang mọi thể loại game (Sports / Sci-Fi / Fantasy / Anime).
     - `02-bespoke-translucent-backgrounds-guide.md`: Toàn tập kỹ năng thiết kế **5 loại ảnh background thật có độ trong suốt đẹp** (Panel 1024×590 EDT alpha `68–94%`, Modal Ambient bokeh radial `56–86%`, Player Showcase 560×840 có fade chữ vùng dưới, Hero Banner 960×240 tối trái/sáng phải, Kính mờ cho Tab/Card) + công thức viết prompt AI image-generator & bộ lọc chặn ảnh lỗi viền thẳng.
     - `03-geometry-ssaa-and-hard-won-bugs.md`: Toàn bộ bí quyết cạnh nét dao cạo (`4× SSAA`, chia 4 góc Retina 512px chống nén 1024px của Roblox, ghép góc bất đối xứng không sticker nổi, khóa mask vát 45° triệt góc vuông đen lòi ra, `DarkDrop`/`LightEtch`, luật chống ô vuông tofu `▯` trên Montserrat, checklist QA 15 điểm).
   - **Engine Python Tái sử dụng (`scripts/crystal-glass-aaa/glass_compositor_kit.py`):** Chạy được cả CLI lẫn import thư viện (`panel`, `ambient`, `showcase`, `banner`, `components`, `qa`) có sẵn preset Kính Sáng (`inventory`, `shop`, `settings`, `lobby`, `stats`) lẫn Kính Tối (`dark_tactical`) và tự xuất Contact Sheet kiểm tra alpha trên nền caro + nền tối trước khi upload.
   - **6 Template Luau `--!strict` (`templates/crystal-glass-aaa/src/`):** `ColorTokens`, `Typography` (`applyTextDepth`), `MotionTokens`, `AssetRegistry` (kèm `PreloadAsync`), `ModalLayer` (ẩn/khôi phục HUD nền + `BlurEffect` + `ModalAmbient`), `AngularPanel` (`attachRetinaCorners` + `createPixelLockedShowcaseShell`).
   - **6 Ảnh Đối chứng Live Studio (`assets/crystal-glass-aaa/references/`):** Chuẩn visual thật đã nghiệm thu trên Play Solo cho Inventory, Shop, Anti-Tofu Category Icons, Settings, Lobby Modal và Contact Sheet trước upload.
2. **Bộ Framework Stud UI & Motion hoàn chỉnh (`StudUI.luau` + `StudMotion.luau`):**
   - Design Tokens, Component Archetypes, 14 ảnh tham chiếu (`assets/stud-ui-clean-roblox/screenshots/`), và 6 mẫu Luau chạy ngay (`Shop`, `HUD`, `Rebirth`, `DailyRewards`, `IndexWithTabs`, `MenuController`).
3. **Hệ sinh thái Icon & Headless Mockup + 4 Cổng QA Tự động (`syphodev-roblox-ui` + `CheckUIIcons`):**
   - Kho icon có sẵn (`icon-catalog.md` 42 KB + `CheckUIIcons.luau` 128 KB), bộ script tạo/tách nền/upload icon, và 4 cổng kiểm định `verify_ui.py`, `verify_labels.py`, `verify_name_contract.py`, `verify_icon_wiring.py`.
4. **Chuẩn Safe-Area Đa thiết bị & Tối ưu 120 FPS:**
   - Bù chuẩn `CoreUISafeInsets`, né Thumbstick/Jump mobile, responsive `UIScale`, Gamepad `SelectedObject`, Dirty-Check số nguyên/bucket `0` HarfBuzz thrash ở 120Hz, và Pooled `ViewportFrame`.

---

## 🗺️ Pipeline Sản Xuất UI AAA Crystal-Glass (7 Pha)

```mermaid
flowchart LR
    P0["0. Concept Audit & Tokens\n(10 tiêu chí, 60/25/10/5)"] --> P1["1. Single-Source Polygons\n(Chassis + Showcase + Tab + Card)"]
    P1 --> P2["2. Bespoke Real Art\n(Ảnh riêng từng màn, duyệt raw)"]
    P2 --> P3["3. Optical Glass Composite\n(1024px, EDT alpha 68-94%, bevel)"]
    P3 --> P4["4. 4x SSAA Retina & QA Sheet\n(4 góc 512px, Tabs, Cards, Checker QA)"]
    P4 --> P5["5. Upload & Luau System\n(AssetRegistry, ModalLayer, TextDepth)"]
    P5 --> P6["6. Live Play-Solo 200% QA\n(Soi góc, anti-tofu, 0 lỗi console)"]
```

---

## 📁 Cấu trúc thư mục

```text
UI/
├── SKILL.md                                    # Entry point chuẩn Agent Skill (Antigravity / Claude / Cursor / Codex)
├── README.md                                   # Tài liệu hướng dẫn & kiến trúc tổng quan
├── .gitignore                                  # Quy chuẩn Git sạch
├── assets/
│   ├── crystal-glass-aaa/references/           # 6 ảnh chuẩn Live Studio V3 + Pre-upload Alpha Contact Sheet
│   └── stud-ui-clean-roblox/screenshots/       # 14 ảnh tham chiếu StudUI HUD, Shop, Index, Daily, Validation
├── references/
│   ├── CONSOLIDATED_CRAFT_MANUAL.md            # Cẩm nang tổng hợp toàn diện
│   ├── crystal-glass-aaa/                      # 01-design-thinking, 02-translucent-backgrounds, 03-geometry-ssaa-and-bugs
│   ├── stud-ui-clean-roblox/                   # design-tokens, components, layouts, icon-catalog (42KB), motion, checklist
│   └── syphodev-roblox-ui/                     # ui-recipes, theme.json, icons.example.json, UIController.client.lua, fonts
├── scripts/
│   ├── crystal-glass-aaa/                      # glass_compositor_kit.py (4x SSAA + EDT translucent bg + Retina corners + QA sheet)
│   └── syphodev-roblox-ui/                     # ui_build, ui_kit, gen_icon_bank, icon_cutout, upload_icons, verify_*
└── templates/
    ├── crystal-glass-aaa/src/                  # DesignSystem/* + Components/AngularPanel.luau (--!strict)
    ├── stud-ui-clean-roblox/                   # StudUI.luau, StudMotion.luau, CheckUIIcons.luau (128KB), 6 examples/*.luau
    └── syphodev-roblox-ui/                     # coin_hud.json, LOCAL.template.md
```

---

## 🚀 Cài đặt vào dự án AI Agent

```bash
# Antigravity / Universal Agent
cp -r UI /path/to/your-project/.agents/skills/roblox-ui-hud

# Claude Code
cp -r UI /path/to/your-project/.claude/skills/roblox-ui-hud
```
