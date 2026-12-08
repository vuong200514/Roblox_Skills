---
name: roblox-performance-luau-studio
description: >-
  Complete end-to-end Roblox & 3D Game Performance Optimization suite: 120-FPS
  desktop & 60-FPS 2GB low-end mobile runtime optimization, Strict/Native Luau
  (--!strict/--!native), 3D mesh/LOD/draw-call/texture VRAM optimization
  (blender-game-optimization), GPC V12.4 zero-waste surgical code retrieval &
  Ponytail discipline, MicroProfiler/debugging, tooling, Studio MCP safety,
  Open Cloud & publish release gates.
---

# Master 120-FPS Roblox Performance, Native Luau, 3D Mesh Optimization, GPC V12.4 & Studio Suite (`roblox-performance-luau-studio`)

A complete, standalone, Paid-SaaS-Free engineering suite combining **every performance optimization discipline** — **Client 120-FPS & 2 GB Mobile Budgets, `--!strict`/`--!native` Zero-GC Luau, 3D Mesh/LOD/Draw-Call/VRAM Optimization (`blender-game-optimization`), GPC V12.4 Token-Optimal Code Retrieval & Ponytail Clean Code, Profiling/Debugging, Tooling, Roblox Studio MCP Safety, Open Cloud, and Release Gates**.

---

## Progressive-Disclosure Index (Load Only What You Need)

| Topic / Need | Reference / Script |
| :--- | :--- |
| **Full Consolidated 17-Module Performance, Luau, 3D Opt & Studio Manual** | [`references/CONSOLIDATED_CRAFT_MANUAL.md`](references/CONSOLIDATED_CRAFT_MANUAL.md) |
| **Client/Server 120-FPS & 2 GB Phone Performance Profiling** | [`references/scenario-roblox-performance/`](references/scenario-roblox-performance/), [`scripts/scenario-roblox-performance/`](scripts/scenario-roblox-performance/), `CONSOLIDATED_CRAFT_MANUAL.md` (`roblox-performance`) |
| **Strict & Native Luau (`--!strict` / `--!native`, Buffers, Zero-GC Loops)** | [`references/scenario-roblox-luau/`](references/scenario-roblox-luau/), [`scripts/scenario-roblox-luau/`](scripts/scenario-roblox-luau/), `CONSOLIDATED_CRAFT_MANUAL.md` (`roblox-luau`) |
| **3D Mesh, LOD Chains, Triangle, Draw-Call, Vertex-Split & VRAM Optimization** | [`references/blender-game-optimization/SKILL.md`](references/blender-game-optimization/SKILL.md), [`scripts/blender-game-optimization/mesh_stats.py`](scripts/blender-game-optimization/mesh_stats.py), [`scripts/blender-game-optimization/make_lods.py`](scripts/blender-game-optimization/make_lods.py) |
| **Tooling, Linters (`stylua`/`selene`), Debugging & Expert Audit Loop** | [`references/scenario-roblox-tooling/`](references/scenario-roblox-tooling/), [`scripts/scenario-roblox-tooling/`](scripts/scenario-roblox-tooling/), [`references/scenario-roblox-expert/`](references/scenario-roblox-expert/), [`scripts/scenario-roblox-expert/`](scripts/scenario-roblox-expert/), [`scripts/roblox-skills-setup/`](scripts/roblox-skills-setup/) |
| **GPC V12.4 Surgical Retrieval, Studio MCP Safety, Open Cloud & Publish Gates** | `CONSOLIDATED_CRAFT_MANUAL.md` (`gpc-graphify-ponytail`, `ponytail`, `codebase-memory`, `roblox-studio-safety`, `roblox-debugging`, `roblox-studio-mcp`, `roblox-cloud`, `roblox-publish-checklist`) |

---

## 1. Hard Performance Budgets (120-FPS Desktop & 60-FPS 2 GB Phone Worst View)

1. **Runtime Scene Budgets:**
   - **Scene Draw Calls:** `<= 500` (UI included; low-end mobile target `< 150–250`)
   - **Scene Triangles:** `<= 500,000` (low-end mobile visible target `100–300k`)
   - **Client Memory:** `< 1.3 GB` on device | **Instances:** `< 150,000` | **Replication Recv:** `< 50 KB/s`
   - **Frame Time Gate:** Desktop `120 FPS` (`<= 8.33 ms`, Lua hot loops `< 2.5 ms`); mobile `60 FPS` (`p95 <= 20 ms`, worst `<= 33.3 ms`; phone CPU is `~4×` slower than desktop!).
2. **Battle-Tested High-Impact Luau & Engine Patterns:**
   - **`--!strict` + `--!native`:** Enable on numeric, buffer, physics, wave, and bone-sampling modules (`2×–4×` speedup; keep inner loops monomorphic without untyped `any` table lookups).
   - **Pre-Allocated `workspace:BulkMoveTo` (`0` GC Churn):** Reuse module-level `table.create(128)` arrays (`table.clear` per frame) and flush once with `workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)` instead of per-part `.CFrame =` writes (`60–70 ms` -> `6–11 ms`).
   - **Distance + Frustum Animation & VFX Decimation:** Step `120Hz` only for `LocalPlayer`, active combatants, and nearby rigs (`<= 95` studs); decimate mid/far/off-screen rigs (`div 2..6`), skip `SkinAnchor` reads on distant idle rigs, and sleep far background entities.
   - **`os.clock()` Frame-Time Governors:** Cap asset mount queues (`< 2.5 ms`, `<= 4` rigs/frame) and environmental sway loops (`< 1.1 ms`/frame) for zero join/streaming hitches.
   - **Roblox Engine Hard Caps & Leak Traps:**
     - Active `Highlight` cap = `31` scene-wide (budget `<= 14` desktop / `<= 8` mid / `0` low-end).
     - `EditableMesh` / `CreateMeshPartAsync` shares a strict Play-mode per-device memory quota -> ship 3D VFX & skinned rigs as native Cloud `MeshPart`s (`0` `EditableMesh` quota!).
     - Zero server-side cosmetic tweens (`7–10 MB/s` replication -> `12 KB/s` on client!).
     - Disconnect external `RunService`/`Player` connections in `Destroying:Once(...)` (`Instance:Destroy()` does NOT disconnect closures listening to outside signals!).

---

## 2. 3D Asset, LOD, Draw-Call & Texture VRAM Optimization (`blender-game-optimization`)

1. **Measure Before & After (`mesh_stats.py`):** Check tris, estimated draw calls, material slots, texture VRAM, and bones against platform budgets (`roblox`: body `<= 10,742` tris, prop `<= 20k`/MeshPart, `1` `SurfaceAppearance`, `<= 1024` PBR).
2. **Reduction Order (Cheapest Visual Loss First):**
   - Clean degenerate/loose/hidden interior faces (`make_lods.py --cleanup`) -> Limited Dissolve flat loops (`1–5°`) -> reduce over-segmented cylinders -> Decimate (`COLLAPSE` with UV/symmetry protection) -> bake fine detail into OpenGL normals.
3. **Hidden GPU Costs:**
   - **Vertex Splits:** Every UV seam and hard edge duplicates GPU vertices (`1.5–3×` Blender count). Keep hard edges aligned with UV seams (`hard edge = seam`) and drop unused UV/color layers.
   - **Draw Calls & VRAM:** Merge materials into 1–2 atlases/trim sheets (`1k RGBA8+mips ≈ 5.3 MB`, `2k ≈ 21 MB`, `4k ≈ 85 MB`); limit skin weights to `<= 4` influences per vertex (`vertex_group_limit_total(limit=4)`); use simple Box/Hull `CollisionFidelity` for non-walkable meshes (`CanCollide = false`, `CanQuery = false`, `CanTouch = false`, `Massless = true` on pure visuals).

---

## 3. GPC V12.4 Zero-Waste Retrieval & Ponytail Clean-Code Discipline

1. **Follow `[GPC TARGET MAP]` + 1-Shot Omni-Fetch:** Never blind-read `> 350L` files! Batch exact symbols, `Mod:Fn~<kw>` / `path:a-b~<kw>` surgical focus windows, `:sigs[~kw]`, `:outline`, and `xref:` hits into ONE call (`WaitMsBeforeAsync: 10000`):
   ```powershell
   python .gpc/gpc_graphify.py fetch <Mod:Fn[~kw][+types][+callers][+effects]> <path_or_mod:a-b[~kw]> <path_or_mod:sigs[~kw]> xref:<Ident>
   python .gpc/gpc_graphify.py pack "<q1> || <q2>" --raw
   python .gpc/gpc_graphify.py trace --last 20 --waste
   ```
2. **In-Place Surgical Edits & Zero-Turn Auto-Verify:**
   - Always patch existing files in-place (`1–2` line anchors, zero `EDIT_FAT`, zero `*_vXX`/`*_new`/`*_fixed` clones!).
   - Trust `PostToolUse` `[AUTO-VERIFY PASS]` (`stylua + selene` / `py_compile` + caller-breakage + lossless `graph.json` sync) — do NOT re-run linters manually after a pass.

---

## 4. Roblox Studio Safety & Release Gates

1. Always call `get_studio_state` first — **NEVER** stop an active Playtest started by the Owner!
2. Ask Owner before enabling Rojo, modifying Game Settings, bulk deletes, `save_place`, Publishing, or live DataStore writes (Team Create auto-saves irreversibly!).
3. Every Rojo `$path` directory MUST have its own `init.meta.json` (`{ "ignoreUnknownInstances": true }`) because `$ignoreUnknownInstances` is NOT inherited!
4. Schedule `task.delay(2, function() workspace.CurrentCamera.CameraType = Enum.CameraType.Fixed end)` after any Edit-mode camera move or `screen_capture`.
