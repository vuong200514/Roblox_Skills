---
name: gameplay-design-and-feel
description: >-
  Complete server-authoritative Roblox gameplay engineering suite (25 modules):
  combat spatial hitboxes, client-predicted game feel & hitstop, scalable virtual
  NPC AI, networking & anti-exploit security, session-locked DataStore persistence,
  idempotent monetization, map physics prover, camera/input, analytics & build orchestration.
---

# Master Roblox Gameplay Architecture, Game Feel, AI, Networking & Persistence Suite (`gameplay-design-and-feel`)

A complete, standalone, Paid-SaaS-Free gameplay engineering skill package synthesizing **25 production Roblox gameplay modules** covering **Combat & Spatial Hitboxes, Client-Predicted Game Feel, Scalable Virtual NPC AI, Server Authority & Anti-Exploit Security, Session-Locked DataStore Persistence, Monetization, Map/Physics Proving, Camera/Input, Growth/Analytics, and Build Orchestration**.

---

## Progressive-Disclosure Index (Load Only What You Need)

| Topic / Need | Reference / Script / Template |
| :--- | :--- |
| **Full Consolidated 25-Module Gameplay Manual** | [`references/CONSOLIDATED_CRAFT_MANUAL.md`](references/CONSOLIDATED_CRAFT_MANUAL.md) |
| **Combat, Game Feel, Hitboxes, Physics, Camera & Input** | [`references/scenario-roblox-gameplay/`](references/scenario-roblox-gameplay/), [`scripts/scenario-roblox-gameplay/`](scripts/scenario-roblox-gameplay/), `CONSOLIDATED_CRAFT_MANUAL.md` (`roblox-physics`, `roblox-camera`, `roblox-input`) |
| **Architecture, Luau Patterns, Traps & Scaffolding** | [`references/roblox-code/`](references/roblox-code/), [`scripts/roblox-code/`](scripts/roblox-code/), [`references/scenario-roblox-architecture/`](references/scenario-roblox-architecture/), [`scripts/scenario-roblox-architecture/`](scripts/scenario-roblox-architecture/), [`templates/gamedev-setup/`](templates/gamedev-setup/) |
| **Networking & Anti-Exploit Security** | [`references/scenario-roblox-networking/`](references/scenario-roblox-networking/), [`scripts/scenario-roblox-networking/`](scripts/scenario-roblox-networking/), `CONSOLIDATED_CRAFT_MANUAL.md` (`roblox-networking`, `roblox-security`) |
| **Session-Locked DataStore Persistence** | [`references/scenario-roblox-data/`](references/scenario-roblox-data/), [`scripts/scenario-roblox-data/`](scripts/scenario-roblox-data/), `CONSOLIDATED_CRAFT_MANUAL.md` (`roblox-data`) |
| **Monetization, Gamepasses, Receipts, Analytics & Growth** | [`references/scenario-roblox-monetization/`](references/scenario-roblox-monetization/), [`scripts/scenario-roblox-monetization/`](scripts/scenario-roblox-monetization/), `CONSOLIDATED_CRAFT_MANUAL.md` (`roblox-monetization`, `roblox-analytics`, `roblox-growth`, `roblox-text`) |
| **Map Design, Movement Physics Prover & World Building** | [`references/roblox-map/`](references/roblox-map/), [`scripts/roblox-map/`](scripts/roblox-map/), [`templates/roblox-map/`](templates/roblox-map/) (`profiles/`, `specs/`, `themes/`) |
| **Game Research, Full Game Creation & Multi-Stage Orchestration** | [`references/game-research/`](references/game-research/), [`references/create-roblox-game/`](references/create-roblox-game/), [`scripts/create-roblox-game/`](scripts/create-roblox-game/), [`references/roblox-build-orchestrator/`](references/roblox-build-orchestrator/), [`scripts/roblox-build-orchestrator/`](scripts/roblox-build-orchestrator/), [`templates/roblox-build-orchestrator/`](templates/roblox-build-orchestrator/) |

---

## 1. Combat Game Feel & Spatial Hitbox Laws

1. **Client-Predicted Feel, Server-Authoritative Truth:**
   - Client executes swing animations, weapon trails, 3D VFX, audio, and `0.06–0.09s` local hitstop (`timeScale = 0.14`) **immediately on input** (`0` ping sluggishness), while the server owns 100% of damage, scoring, status effects, rewards, and cooldown validation!
2. **Zero Motion-Sickness Camera Feel:**
   - Strict `0.000°` camera roll on movement/turning. Reserve subtle trauma-decayed micro-shake (`trauma^2`, `< 0.18s`, user-toggleable) strictly for heavy finishers/impacts.
3. **Spatial Queries Over `.Touched`:**
   - Never deal authoritative damage from client-owned `.Touched` events! Use server spatial queries (`GetPartBoundsInBox`, `GetPartBoundsInRadius`, `Spherecast`, `Blockcast`) with explicit `ExcludeInstances`.
   - **Critical Roblox Traps:**
     - `Spherecast`/`Blockcast`/`Shapecast` **ignore parts they start inside** — always pair close-range casts with an origin overlap check!
     - `BasePart.CanQuery = false` works **ONLY when `CanCollide = false`**! Visual/VFX meshes MUST set `CanCollide = false`, `CanTouch = false`, `CanQuery = false`, `Massless = true`.
     - Enforce **1 hit per target per swing** (`hitSet[target] = true`) and set server melee cooldown slightly shorter (`~0.85×`) than client swing duration so legitimate chained combos never drop under network jitter.
     - Scale capsule/reach hitboxes directly from actual entity world metrics (never flat hardcoded caps that break on giant or tiny characters).

---

## 2. Scalable Virtual NPC / Entity AI Architecture

1. **Virtual Server Data + Anchored Client `BulkMoveTo` Visuals:**
   - Never spawn hundreds of heavy server `Humanoid`s! Keep NPCs/entities as lightweight server records + compact anchored proxy `BasePart`s updated in staggered `10–20 Hz` buckets, while clients smoothly interpolate/extrapolate and batch-render skinned rigs with one `workspace:BulkMoveTo` call per frame.
2. **Sense / Think / Act Separation with Hysteresis:**
   - Separate decision state from movement actuation; add range hysteresis (`R_enter` vs `R_exit = 1.25 * R_enter`) and aggro/stuck timers so AI never flickers rapidly between states or stalls against walls.

---

## 3. Networking, Security, DataStore & Monetization Hardening

1. **Strict Remote Validation:**
   - Validate `typeof(x)`, finite numbers (`x == x and math.abs(x) < math.huge`), integer/string bounds, and rate limits on **every** `RemoteEvent`, `ProximityPrompt` (re-check server distance & state!), and `ClickDetector`.
   - Never trust client prices, cooldowns, item IDs, or admin flags; never call `RemoteFunction:InvokeClient`.
   - Never send `nil` holes or mixed array/hash keys in replicated tables; pass stable IDs instead of unstreamed `Instance` refs.
2. **Bulletproof Session-Locked Saves & Idempotent Receipts:**
   - Use session-locked `UpdateAsync` + `game:BindToClose` (`< 25s` shutdown budget). **NEVER** create a blank fallback profile when loading fails — kick/retry cleanly so transient outages can never overwrite real progress!
   - Handle Developer Products strictly through one idempotent `MarketplaceService.ProcessReceipt` handler returning `PurchaseGranted` **only after** save/grant succeeds; check `PolicyService:GetPolicyInfoForPlayerAsync` (`ArePaidRandomItemsRestricted`) for any paid random rewards.
