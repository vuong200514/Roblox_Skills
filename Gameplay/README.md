# ⚔️ Master Roblox Gameplay Architecture, Game Feel, AI & Security Skill Package

> **100% Standalone • Paid-SaaS-Free • 25-Module Server-Authoritative Gameplay Engineering Suite**  
> Đóng gói trọn bộ **25 module thiết kế & kỹ thuật gameplay Roblox**: **Combat & Hitbox không gian (`Spherecast`/`GetPartBoundsInBox`)**, **Game Feel dự đoán phía Client + Server Authority**, **AI đàn NPC ảo hóa chạy 200+ thực thể ở 120 FPS**, **Bảo mật Remote & Chống Exploit**, **Lưu dữ liệu DataStore Session-Locked**, **Monetization `ProcessReceipt` chuẩn Idempotent**, **Kiểm chứng vật lý bản đồ (`roblox-map`)**, và **Analytics/Growth**.

---

## ✨ Điểm nổi bật của gói Skill

1. **Game Feel Phản Hồi Tức Thì + Server Authority 100%:**
   - Client phát swing, trail, VFX 3D, SFX và hitstop cục bộ (`0.06–0.09s`, `timeScale = 0.14`) ngay lập tức để đạt `0 ms` độ trễ cảm nhận; toàn bộ sát thương, điểm số, thưởng, cooldown kiểm chứng tuyệt đối trên Server.
   - Cấm `.Touched` phía Client để gây sát thương; xử lý triệt để bẫy Roblox (`Spherecast` bỏ qua part bắt đầu bên trong -> phải kẹp overlap gốc; `CanQuery = false` chỉ có tác dụng khi `CanCollide = false`).
2. **AI Ảo Hóa Quy Mô Lớn (Sense / Think / Act + Hysteresis):**
   - Không spam hàng trăm `Humanoid` trên Server — lưu NPC dạng record nhẹ cập nhật theo bucket `10–20 Hz`, client nội suy và đẩy hình bằng duy nhất 1 lệnh `workspace:BulkMoveTo` mỗi frame.
   - Tách riêng quyết định và di chuyển, dùng độ trễ ngưỡng (`R_out = 1.25 * R_in`) chống nhấp nháy trạng thái và có bộ thoát kẹt địa hình.
3. **Bảo Mật Mạng, DataStore Session-Locked & Monetization Chống Mất Tiền:**
   - Kiểm tra chặt `typeof`, số hữu hạn (`NaN`/`Inf`), giới hạn biên, rate-limit cho mọi `RemoteEvent` & `ProximityPrompt`; cấm tuyệt đối `RemoteFunction:InvokeClient`.
   - Lưu dữ liệu qua `UpdateAsync` có khóa phiên + `BindToClose < 25s` (tuyệt đối không tạo profile trắng ghi đè khi lỗi mạng), và cấp vật phẩm Robux qua duy nhất 1 `ProcessReceipt` idempotent + kiểm tra `PolicyService`.
4. **Kiểm Chứng Bản Đồ, Camera/Input, Nghiên Cứu & Điều Phối Build:**
   - Bộ chứng minh toán học khả năng di chuyển bản đồ (`scripts/roblox-map/` + `templates/roblox-map/{profiles,specs,themes}`), chuẩn Camera `0.000°` roll chống say sóng, hỗ trợ đa thiết bị & quy trình build đa pha.

---

## 🗺️ Kiến trúc Gameplay Chuẩn Server-Authoritative

```mermaid
flowchart LR
    A["1. Player Input
(Client Predicted Swing / VFX / Hitstop)"] --> B["2. Remote Contract
(Type / NaN / Bounds / Rate-Limit Gate)"]
    B --> C["3. Server Simulation
(Spatial Hitbox + Virtual AI 10-20Hz)"]
    C --> D["4. State & Economy
(Session-Locked DataStore + ProcessReceipt)"]
    D --> E["5. Delta Replication
(Stable IDs -> Client BulkMoveTo Render)"]
    E --> F["6. Telemetry & QA
(Map Physics Prover + Exploit Audit)"]
```

---

## 📁 Cấu trúc thư mục

```text
Gameplay/
├── SKILL.md                                    # Entry point chuẩn Agent Skill (Antigravity / Claude / Cursor / Codex)
├── README.md                                   # Tài liệu hướng dẫn & kiến trúc tổng quan
├── .gitignore                                  # Quy chuẩn Git sạch
├── references/
│   ├── CONSOLIDATED_CRAFT_MANUAL.md            # Cẩm nang hợp nhất trọn bộ 25 module Gameplay/AI/Net/Data/Map/Monetization
│   ├── roblox-code/                            # Patterns & traps Luau thực chiến
│   ├── roblox-map/                             # Map design & movement-numbers
│   ├── game-research/                          # Checklists phân tích vòng lặp game
│   ├── create-roblox-game/                     # Kiến trúc xây game end-to-end
│   ├── roblox-build-orchestrator/              # Stage briefs & write boundaries
│   └── scenario-roblox-{gameplay,architecture,data,networking,monetization}/
├── scripts/                                    # Prover vật lý map, Luau scaffolding & AgentKit cho mọi miền gameplay
└── templates/
    ├── gamedev-setup/                          # Khung khởi tạo dự án game
    ├── roblox-map/                             # Profiles (default, wallrun), specs (duel_arena, meadow_island, sky_citadel), themes
    ├── roblox-build-orchestrator/              # Sub-briefs cho các pipeline asset (anim, mesh, sfx, ui, vfx, market)
    ├── roblox-code/                            # LOCAL.template.md
    └── create-roblox-game/                     # LOCAL.template.md
```

---

## 🚀 Cài đặt vào dự án AI Agent

```bash
# Antigravity / Universal Agent
cp -r Gameplay /path/to/your-project/.agents/skills/gameplay-design-and-feel

# Claude Code
cp -r Gameplay /path/to/your-project/.claude/skills/gameplay-design-and-feel
```
