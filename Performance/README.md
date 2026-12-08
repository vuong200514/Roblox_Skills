# ⚡ Master 120-FPS Performance, Native Luau, 3D Mesh Optimization & Studio Safety Skill Package

> **100% Standalone • Paid-SaaS-Free • Full-Stack Performance Optimization (Luau + Mobile + 3D Mesh/LOD + Network + GPC V12.4)**  
> Hợp nhất **toàn bộ các skill tối ưu hiệu năng** vào một gói chuẩn duy nhất: **Tối ưu Runtime 120 FPS Desktop / 60 FPS Mobile 2 GB RAM**, **Kỹ thuật Strict & Native Luau (`--!strict` / `--!native`, Zero-GC)**, **Tối ưu Mesh 3D, LOD, Draw-Call, Vertex-Split & Texture VRAM trong Blender (`blender-game-optimization`)**, **Tối ưu Token/Quota GPC V12.4 + Ponytail Clean Code**, **Profiling/Debugging**, và **An toàn Roblox Studio MCP / Open Cloud / Release Gates**.

---

## ✨ Điểm nổi bật của gói Skill

1. **Chuẩn Ngân Sách 120 FPS Desktop & 60 FPS Điện Thoại 2 GB RAM (`roblox-performance`):**
   - Ngưỡng cứng: `Draw Calls <= 500`, `Triangles <= 500,000`, `Client Memory < 1.3 GB`, `Instances < 150,000`, `Replication < 50 KB/s`, Lua hot loops `< 2.5 ms/frame`.
   - Kỹ thuật đã kiểm chứng thực chiến: `workspace:BulkMoveTo` tái sử dụng mảng `table.create` (giảm `60–70 ms` -> `6–11 ms`), decimate bone & VFX theo khoảng cách + frustum (`div 1..6`), bộ giới hạn thời gian frame bằng `os.clock()` (`< 2.5 ms` mount queue), kiểm soát trần `31 Highlight` toàn cảnh, né hạn mức `EditableMesh` bằng Cloud `MeshPart`, cấm tween thẩm mỹ phía Server (`7–10 MB/s` -> `12 KB/s`), và dọn sạch connection ngoài trong `Destroying:Once`.
2. **Tối Ưu Tài Nguyên 3D, LOD & Draw-Call (`blender-game-optimization`):**
   - Đo đạc tự động bằng `mesh_stats.py` (tris, draw calls, material slots, texture VRAM, bone count) theo từng nền tảng (`mobile`, `roblox`, `pc`, `vr`).
   - Dọn mặt thừa & dựng chuỗi LOD bằng `make_lods.py`, giảm tối đa chi phí nhân đôi đỉnh GPU (`hard edge = UV seam`), gộp atlas/trim sheet, giới hạn `<= 4` bone influences/vertex và dùng `CollisionFidelity` Box/Hull đơn giản.
3. **Strict & Native Luau (`--!strict` / `--!native`) & Profiling Chuyên Sâu:**
   - Tối ưu vòng lặp số học/buffer/quaternion/bone bằng `--!native` (`2×–4×` tốc độ), loại bỏ GC churn, hướng dẫn đọc MicroProfiler / ScriptProfiler / MemoryAnalyzer và quy trình debug triệt để.
4. **GPC V12.4 Zero-Waste, Ponytail Clean Code & An Toàn Studio MCP:**
   - Truy xuất mã nguồn phẫu thuật 1-shot (`[GPC TARGET MAP]`, `:sigs[~kw]`, `path:a-b~kw`, `xref:`), chỉnh sửa tại chỗ không đẻ file clone `*_vXX`, quy trình an toàn Studio (không tắt Playtest của Owner, không Save/Publish/Rojo đè map khi chưa hỏi) và Publish Checklist.

---

## 🗺️ Pipeline Tối Ưu Hiệu Năng Toàn Tầng (3D -> Luau -> Network -> Mobile)

```mermaid
flowchart LR
    A["1. Measure & Profile
(MicroProfiler + mesh_stats.py + VRAM)"] --> B["2. 3D Mesh & VRAM Opt
(make_lods + Hard-Edge=Seam + 1 Material)"]
    B --> C["3. Strict & Native Luau
(--!strict/--!native + BulkMoveTo + Zero-GC)"]
    C --> D["4. Distance/Frustum LOD
(Bone/VFX Decimation + os.clock Governor)"]
    D --> E["5. Network & Leak Audit
(0 Server Cosmetics + Destroying:Once)"]
    E --> F["6. Release Gate QA
(120 FPS Desktop + 60 FPS 2GB Phone)"]
```

---

## 📁 Cấu trúc thư mục

```text
Performance/
├── SKILL.md                                    # Entry point chuẩn Agent Skill (Antigravity / Claude / Cursor / Codex)
├── README.md                                   # Tài liệu hướng dẫn & kiến trúc tổng quan
├── .gitignore                                  # Quy chuẩn Git sạch
├── references/
│   ├── CONSOLIDATED_CRAFT_MANUAL.md            # Cẩm nang hợp nhất 17 module: Performance, Luau, 3D Opt, GPC V12.4, Debug, MCP, Publish
│   ├── blender-game-optimization/SKILL.md      # Chuẩn tối ưu 3D Mesh, LOD, Draw-Call, Vertex-Split, VRAM & Rig cost
│   ├── scenario-roblox-performance/            # Critique, expert-notes, procedures, sources tối ưu hiệu năng Roblox
│   ├── scenario-roblox-luau/                   # Kiến thức sâu --!strict, --!native, types & idioms
│   ├── scenario-roblox-tooling/                # Rojo, StyLua, Selene, Wally, toolchain tự động
│   └── scenario-roblox-expert/                 # Vòng lặp review/audit hiệu năng & chất lượng cấp chuyên gia
└── scripts/
    ├── blender-game-optimization/              # ⭐ mesh_stats.py (đo ngân sách 3D), make_lods.py (tạo LOD/cleanup), _bpyx.py
    ├── scenario-roblox-performance/            # Bộ profiler & kịch bản đo hiệu năng AgentKit
    ├── scenario-roblox-luau/                   # Bộ kiểm tra & mẫu Luau chuẩn
    ├── scenario-roblox-tooling/                # Script hỗ trợ tooling & kiểm định
    ├── scenario-roblox-expert/                 # Script audit tổng hợp
    └── roblox-skills-setup/                    # Kiểm tra môi trường cài đặt toolchain
```

---

## 🚀 Cài đặt vào dự án AI Agent

```bash
# Antigravity / Universal Agent
cp -r Performance /path/to/your-project/.agents/skills/roblox-performance-luau-studio

# Claude Code
cp -r Performance /path/to/your-project/.claude/skills/roblox-performance-luau-studio
```
