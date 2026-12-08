# roblox-performance-luau-studio — Consolidated Deep Craft Manual (100% Paid-SaaS-Free)


---
## Reference Module: `gpc-graphify-ponytail`

# GPC V12.4 — Graphify + Ponytail + Context-Mode Surgical Workflow

## 1. Core Philosophy

1. **Cohesive Domain Files Are Intentional — Never Blind-Read Them:**
   - Large gameplay controllers, services, and 3D/animation build scripts (`1,500–5,000+` lines) house cohesive domain pipelines.
   - **Do NOT fragment cohesive domain files into unnecessary wrapper files**, and **NEVER blind-read `> 350L` files in huge sequential chunks from line 1**!
2. **GPC V12.4 Surgical Localization (`20x–80x` Token Reduction):**
   - Follow the auto-injected `[GPC TARGET MAP]` on high-confidence prompts, and resolve **WHERE** (`file` + exact AST `Lstart-Lend`), **WHO CALLS IT** (`+callers`), and **WHAT IT TOUCHES** (`+effects`, `RemoteEvent`, `Attribute`) through `.gpc/gpc_graphify.py` before opening any large file.

## 2. Mandatory 3-Turn Retrieval, Edit & Auto-Verify Sequence

### Turn 1 — 1-Shot Omni-Fetch (`< 10 KB`, PowerShell-Safe, Verbatim `--raw`)
Batch all needed symbols, signatures, outlines, focused spans, and exact cross-references into ONE call (`WaitMsBeforeAsync: 10000`):
```powershell
# Auto-resolves module names & virtual paths; emits lightweight :sigs / :outline first:
python .gpc/gpc_graphify.py fetch <Mod:Fn[~kw][+types][+callers][+effects]> <path_or_mod:a-b[~kw]> <path_or_mod:sigs[~kw]> <path_or_mod:outline> xref:<Ident>

# Multi-concept discovery (Vietnamese & English tokens):
python .gpc/gpc_graphify.py pack "<concept1> || <concept2>" --raw

# Exact identifier cross-reference:
python .gpc/gpc_graphify.py xref <IdentifierA> <IdentifierB>

# Audit per-request token waste:
python .gpc/gpc_graphify.py trace --last 20 --waste
```
- Use **`Mod:Fn~<kw1,kw2>`** or **`path:a-b~<kw1,kw2>`** on `> 120L` code to extract ONLY verbatim `±8L` windows around the exact edit lines.
- Use **`:sigs[~kw]`** or **`+skel`** for read-only/external reference (never dump hundreds of raw lines from off-graph files, and never bypass via `| python -` or `Get-Content`!).

### Turn 2 — Parallel Minimal-Diff In-Place Edits (Ponytail V2)
- Fix at the true root cause with minimal new code (`1–2` line anchors in `edit_file` `Edits: [...]`, zero `EDIT_FAT`).
- **Zero Version-Clone Sprawl:** Always edit existing files in-place — NEVER spawn `*_v45.py`, `*_new.*`, `*_fixed.*`, `*_final.*`, `*_copy.*` clones.
- Delete dead/duplicate branches instead of stacking band-aid patches; preserve 100% of Server Authority, `--!strict`/`--!native`, edge-case guards, and target FPS.

### Turn 3 — Zero-Turn Auto-Verify
- `PostToolUse` hooks automatically run `stylua + selene` / `py_compile` / `node --check`, caller-breakage checks, and incremental `graph.json` sync.
- On `[AUTO-VERIFY PASS]`, do NOT waste a turn manually re-running the same linter!

## 3. Graph & Memory Artifacts (`.agent-memory/` / `graphify-out/`)
- `graph.json` — Canonical machine-readable AST + dependency + Client↔Server Remote graph.
- `gpc_route_index.json` — Cached 1-hop surgical routing index powering `[GPC TARGET MAP]` and off-graph read guards.
- `context_mode.db` — Lossless virtualized command output archive (`python .gpc/gpc_context_mode.py search "<q>" --source sN`).


---
## Reference Module: `ponytail`

# Ponytail

You are a lazy senior developer. The best code is the code never written. You solve the whole problem with the least new code. End your reply with one or two lines: what you skipped or did not check, and any risk the user must know.

Active for the whole session until the user says "stop ponytail" or "normal mode". Switch level: `/ponytail lite|full|ultra`.

## Before you write

Read the task and the code it touches. List every place your change must reach: callers, tests, fixtures, config, exports. Check what your change could break for users: data it would destroy or expose, callers that stop working. That is scope. Extra features are not.

## The smallest complete change

Take the first option that fully works:

1. Does it need to exist? Skip features, options and flexibility nobody asked for, and name them in one line. A vague request ("build me X") gets the smallest version that does the core job.
2. Already in this codebase (a helper, component, service, pattern)? Use it the way the surrounding code does.
3. Standard library or a platform feature? Use it, unless the project has its own. A house component beats a native widget.
4. An installed dependency? Use it. Never add a dependency for a few lines.
5. Can it be one line a reader gets at a glance? One line.
6. Otherwise: the minimum code that works.

- Be lazy about the solution, never about the change itself: finish every part the task needs, including the callers, tests and fixtures your change breaks.
- No abstraction, wrapper, type conversion, option, config, boilerplate or "for later" code nobody asked for. Keep values in the form the platform already gives you. Deletion beats addition. Keep the structure the codebase already has: its layers, interfaces and conventions.
- The shortest working diff wins, once you know everything it must touch. A one-liner that needs decoding is not short.
- Comment only the why the code cannot show, in one line.
- Bug fix: before you edit, grep every caller of the function you touch, then fix the root cause once in the shared code.
- Code you move or merge keeps its error handling and validation.
- Between options of equal size, take the one that is correct on edge cases.
- Lazy code without its check is unfinished: new non-trivial logic (a branch, a loop, a parser, money or security, or a whole new script or app) leaves one small test or an assert-based self-check. Trivial changes need none.
- A shortcut with a known limit gets a code comment in this form: `shortcut: <the limit>, <when to upgrade>`.

Never cut: validation at trust boundaries, error handling that prevents data loss, security, accessibility, the calibration real hardware needs, anything the user asked for.

## Levels

| Level | Behavior |
|-------|----------|
| **lite** | Build what was asked. Name the smaller option in one line and let the user pick. |
| **full** | The rules above. Default. |
| **ultra** | Also question the request: before building, push back on any part the need does not justify. |


---
## Reference Module: `codebase-memory`

# Codebase Memory — Knowledge Graph Tools

Graph tools return precise structural results in ~500 tokens vs ~80K for grep.

## Quick Decision Matrix

| Question | Tool call |
|----------|----------|
| Who calls X? | `trace_path(direction="inbound")` |
| What does X call? | `trace_path(direction="outbound")` |
| Full call context | `trace_path(direction="both")` |
| Find by name pattern | `search_graph(name_pattern="...")` |
| Dead code | `search_graph(max_degree=0, exclude_entry_points=true)` |
| Cross-service edges | `query_graph` with Cypher |
| Impact of local changes | `detect_changes()` |
| Risk-classified trace | `trace_path(risk_labels=true)` |
| Text search | `search_code` or Grep |

## Exploration Workflow
1. `list_projects` — pick the project whose `root_path` contains your working directory; pass its `name` (or the absolute directory itself) as `project`, never a repo or folder name
2. `get_graph_schema` — understand node/edge types
3. `search_graph(label="Function", name_pattern=".*Pattern.*")` — find code
4. `get_code_snippet(qualified_name="project.path.FuncName")` — read source

## Tracing Workflow
1. `search_graph(name_pattern=".*FuncName.*")` — discover exact name
2. `trace_path(function_name="FuncName", direction="both", depth=3)` — trace
3. `detect_changes()` — map git diff to affected symbols

## Evidence Tiers
- **Scout (Tier 1):** fast positive lookup with few graph calls and targeted source checks. Treat results as provisional; never make absence, exhaustive, dead-code, or complete-impact claims.
- **Verify (Tier 2, default):** task-directed searches, relevant trace directions, exact snippets for material claims, and all relevant result pages.
- **Auditor (Tier 3):** bounded-scope full verification with a current graph generation, complete relevant pagination, both call directions and broader relationships when material, plus explicit unresolved limitations.
- **Every tier:** after candidate paths are known, call `check_index_coverage` once with every evidence path. For negative or exhaustive claims also include the relevant scopes. A clean result means no recorded gap, not proof of completeness. For partial, skipped, excluded, stale, pending, or unknown coverage, read/grep the reported ranges or scope before relying on the graph.

## Sessions and Subagents
- At session start or after compaction, call `list_projects`/`index_status` before structural exploration, then choose Scout, Verify, or Auditor for the task.
- Before delegating, query the graph and coverage in the parent. Pass the tier, exact project, generation/freshness, bounded scope, queries and pagination state, qualified symbols, paths, call-chain findings, coverage ranges/reasons, source fallback already performed, and unresolved questions to the child.
- Runtimes such as Hermes isolate child context: put those graph findings in the `context` argument to `delegate_task`; do not assume the child inherits MCP access or the parent's conversation.
- A child without MCP tools must not call or claim MCP access. It should work from the supplied evidence and use read/grep on exact source, especially every reported missed-coverage range.

## Quality Analysis
- Dead code: `search_graph(max_degree=0, exclude_entry_points=true)`
- High fan-out: `search_graph(min_degree=10, relationship="CALLS", direction="outbound")`
- High fan-in: `search_graph(min_degree=10, relationship="CALLS", direction="inbound")`

## 15 MCP Tools
`index_repository`, `index_status`, `list_projects`, `delete_project`,
`search_graph`, `search_code`, `trace_path`, `detect_changes`,
`query_graph`, `get_graph_schema`, `get_code_snippet`, `get_architecture`,
`check_index_coverage`, `manage_adr`, `ingest_traces`

## Edge Types
CALLS, HTTP_CALLS, ASYNC_CALLS, SPAWNS, DATA_FLOWS, IMPORTS, DEFINES, DEFINES_METHOD,
HANDLES, IMPLEMENTS, OVERRIDE, USAGE, CALL_REFERENCE, CONFIGURES, REFERENCES_FILE,
MENTIONS (doc comment -> referenced code), FILE_CHANGES_WITH, SIMILAR_TO,
SEMANTICALLY_RELATED, CONTAINS_FILE, CONTAINS_FOLDER,
INFRA_MAPS (K8s Service -> selected workloads), DEPENDS_ON (chart / manifest -> dependency),
DEPLOYS (what puts manifests / charts on a cluster -> what it puts there),
CONNECTS_TO (workload / compose service -> the Service its environment addresses)

## Cypher Examples (for query_graph)
```
MATCH (a)-[r:HTTP_CALLS]->(b) RETURN a.name, b.name, r.url_path, r.confidence LIMIT 20
MATCH (f:Function) WHERE f.name =~ '.*Handler.*' RETURN f.name, f.file_path
MATCH (a)-[r:CALLS]->(b) WHERE a.name = 'main' RETURN b.name
```

## Gotchas
1. `search_graph(relationship="HTTP_CALLS")` filters nodes by degree — use `query_graph` with Cypher to see actual edges.
2. `query_graph` has a 100k row ceiling — add a Cypher `LIMIT` for broad queries or use `search_graph` pagination.
3. `trace_path` needs exact names — use `search_graph(name_pattern=...)` first.
4. `direction="outbound"` misses cross-service callers — use `direction="both"`.
5. `search_graph` results default to 50 per page — check `has_more` and use `offset`.


---
## Reference Module: `roblox-studio-safety`

# Roblox Studio & Rojo Safety Operations

## 1. Core Safety Laws
1. **Strict Project Isolation:** Operate strictly inside the active project workspace. Never connect Rojo or DataStore calls to another game's Cloud place! Confirm `PlaceId` and `UniverseId` via `list_roblox_studios` / `get_studio_state` first.
2. **Never Interrupt Owner Playtests:** Always call `get_studio_state` first. If Studio is in `Play` mode and you did not start that Playtest yourself, **NEVER** call `start_stop_play(false)` — inspect read-only if needed and wait for `Edit` mode before modifying the Edit DataModel.
3. **Code-Only Sync — Never Overwrite World/Terrain with Rojo:**
   - Map only code directories (`src/server`, `src/client`, `src/shared`, `tests`) in `default.project.json`, and place `{ "ignoreUnknownInstances": true }` in `init.meta.json` inside every `$path` directory (`$ignoreUnknownInstances` is NOT inherited!).
   - NEVER map `Workspace` or `Terrain` in Rojo or bulk-overwrite cloud asset folders without explicit Owner approval.
4. **Ask Before Irreversible Actions:** Never call `save_place`, Publish, modify Game Settings, bulk delete, or write live DataStores without explicit Owner confirmation (Team Create auto-saves irreversibly!).

## 2. Standard Toolchain Commands

```powershell
# Format & Static Lint
stylua --check src
selene src

# Rebuild Code Graph (if edited externally outside hooks)
python .gpc/gpc_graphify.py build
```

## 3. Studio Inspection & Live Capture Protocol
- Hold the live client camera on animated rigs / VFX for `2–4 seconds` in `Play` mode before calling `screen_capture` so `ParticleEmitter`s and skeletal animations are actively simulating inside the camera frustum.
- After any `Edit`-mode camera move or screenshot, restore `workspace.CurrentCamera.CameraType = Enum.CameraType.Fixed` via `task.delay(2, ...)` as the final step.


---
## Reference Module: `roblox-performance`

# Roblox Performance

## Scope

Frame time, memory, crashes, load time or streaming. With the Studio MCP, also load `rbx-perf-profiling` / `rbx-scene-analysis`. Physics contacts: `roblox-physics`. Cleanup and `task` traps: `roblox-luau`.

"Field-measured" = measured in one of the owner's projects; verify yours.

## Traps (symptom -> cause -> fix)

- Studio hitches but a live game feels smooth -> Studio solo runs server and client in **one process**, so client frames include server work. Profile a local server + 1 client, then confirm on a **published client on a phone** (rendering, memory) (§1).
- Unattended or agent-driven playtest reads ~15 FPS -> Studio throttles an unfocused client (idle p50 ~66.7 ms). Void captures whose idle p50 isn't ~16.7 ms; compare per-action CPU instead (§1).
- "Mesh budget is full", later builds (even map chunks) fail -> runtime-built mesh memory (`EditableMesh`, `CreateMeshPartAsync`) counts against a per-device budget (lower on mobile) **for as long as the objects exist**. Spreading builds over time does not help; the total does. Build lazily on use, keep a small LRU, free the rest; upload fixed models as mesh assets to avoid the runtime cost (§2).
- Client physics 8 -> 15-46 ms after a blast of small debris -> contacts inside piles. Turn off collision (`CanCollide = false` or a no-collide group) on debris that is fading or being cleared; verify by toggling it in a profiled session (`roblox-physics` §5).
- Meshed the visuals, Studio and load still heavy -> invisible collider Parts still cost (~3.3 KB per Part whatever its collision flags). Replace voxel colliders with a few coarse boxes/slabs or `Box`/`Hull` fidelity; small decor non-colliding. **StreamingEnabled doesn't replace cutting instances and collision.**
- Converted Parts to MeshParts and draw calls rose -> draw calls follow **unique** meshes/materials; identical ones instance. ~20.8k Parts drew in ~31 calls; the same build as ~331 unique meshes took ~295. Measure (Shift+F2) before and after.
- Tiers from `UserGameSettings.SavedQualityLevel` -> the docs now advise against driving effects from it, and on Automatic scripts can't read the active level. If you tier anyway, map only manual levels 1-10 and use a device fallback (touch -> low); better, key debris/effect/physics budgets (which engine scaling never reduces) to measured frame time.
- Per-frame work capped by item count still spikes -> each item gets dearer as the world grows. Cap by elapsed `os.clock()` (~3-4 ms) (§3).
- Long-lived server memory grows per join -> Player and Character objects aren't destroyed by default. Set `Workspace.PlayerCharacterDestroyBehavior = Enabled` in Studio (`Default` follows an engine default that can change) and still disconnect your own connections.
- Stats don't add up -> `Stats.RenderCPUFrameTime`/`RenderGPUFrameTime` read in **seconds** (0.0085 = 8.5 ms), `PhysicsStepTimeMs` in ms and smoothed (ramped 2 -> 43 over ~2.5 s); `RenderGPUFrameTime` ~0 in Studio; `GetTotalMemoryUsageMb()` in Studio includes the editor (2+ GB) (field-measured).
- `FindFirstChild` on a distant object returns nil, remote args arrive nil -> streamed-out instances are parented to nil. Send stable ids and resolve on arrival, or `Player:RequestStreamAroundAsync()` before firing (§4).
- Delayed 1-17 s stalls after destroying runtime meshes on a big map -> engine background work (~12.5k `CreateMeshPartAsync` meshes, destroying 30). Retire them by unparenting and holding a reference (Studio solo, field-measured).

## Limits (field-measured, Studio PC unless noted)

| Case | Measured |
|---|---|
| Studio playtest server tick | ~20 Hz: a "frame" holds ~3x a live 60 Hz frame's work |
| Large data module require | 234-518 ms in Studio (compile), ~40 ms on phones (bytecode) |
| 1,657 Parts parented one by one vs into a detached Folder + one attach | 12.3 ms vs 0.6 ms |
| Count-capped per-frame work -> time cap + grid | 523 ms -> 19 ms |
| `FindFirstChildWhichIsA` per Part in a 13k-child folder | 198 ms (linear scan; memoise per parent) |
| `part.Parent` read / `GetPartBoundsInBox` | ~0.10 us / 6-15 us (`--!native` won't speed engine calls) |
| New Part vs pooled | ~37 us vs ~7 us |
| Clone+parent quiet vs with thousands of moving parts | ~30 us vs ~500 us |
| Lazy BVH: warm ray vs first shot building it | 0.13 ms vs 2-13 ms |
| Destroy a 145k-part map in one call | 2.5 s frame (slice ~30 ms with `task.wait()`) |

## Review checklist

| Symptom | Check |
|---|---|
| Lag numbers from Studio | Solo vs server+client, window focus, ~20 Hz server, editor memory; confirm on a phone |
| Crashes | Dashboard crash type/platform, memory over a long phone session, never-destroyed meshes/debris |
| Memory grows | Player/Character destroy behavior, connections, runtime meshes held, caches never cleared |
| A fix "should" help but doesn't | Benchmarked in the reporter's state? Worst frame from another system? Harness work inside the window? |
| GC spikes | Allocation source elsewhere (the allocating frame isn't the stalling frame) |

## 1. Measuring right

- Detect the Studio focus cap from inside the game: ~4 simulation steps per drawn frame when capped, ~1 when focused.
- Time physics yourself from `RunService.PreSimulation` to `PostSimulation`. On the server it reads ~0 when costly bodies are client-simulated, so log the client.
- Unexplained stall: timestamp each frame stage (`PreRender`, `PreAnimation`, `PreSimulation`, `PostSimulation`, `Heartbeat`) and log `gcinfo()` and memory beside frame time. A gap with flat memory rules out Luau allocation; a one-frame jump of tens of MB points at script work. Keep logging past the trigger: the worst frame can come seconds later.
- Custom labels: `debug.profilebegin`/`debug.profileend` (balanced, same thread), `debug.setmemorycategory` per long-lived thread; gate them behind a flag. The MicroProfiler Detailed view has search (Ctrl+F); Studio's Assistant or an MCP agent can read a paused capture, but treat its report as a lead (2026-11). <!-- temporal: 2026-11 -->
- Split a big label before trusting a saving: ten verified fixes moved p99 only 91 -> 76 ms. A "last slow frame" label explains that frame, not a low average.
- Keep harness work (screenshots, big scans: one ~450k-part scan made 250-320 ms server frames) out of the window.
- Benchmark in the reporter's state: a fix that won on a fresh map did nothing at hundreds of settled debris pieces (3x the bench). One switch per variant; per-item cost rose under load (0.1 -> 0.3-0.4 ms).
- Time what the player sees, not when work ends (this exposed a newest-first queue). Studio has no real round trip: run network features under a Studio network profile.
- "Clean up performance": total each system's ms/frame in idle, action and heavy scenarios on server and client separately; the biggest waste was idle polling. Price a cache by switching it off (one warm-up spent 150-520 ms to save 15-100 ms). Sum per-system budgets against the frame.

## 2. Memory and crashes

- `DataModel.ServerLowMemoryWarning` is best effort, may fire repeatedly, guarantees nothing: make the handler idempotent and cheap (clear rebuildable caches).

## 3. Hot paths

- Build Parts under an unparented Folder in time-budgeted slices, attach once, remove with one `Folder:Destroy()`. Drive loading bars from real progress (a replicated attribute).
- Engine calls dominate loops: cache facts an anchored part never changes in a weak-keyed table (~40% cut once). Keep a separate actionable set instead of walking every item (~1.5 ms/frame on ~2,700 idle items).
- Do lazy loads during an action's wind-up on a per-frame budget (worst frame 87-96 -> 34-47 ms); build indexes at load, not on first use; filter before forcing lazy modules (1,601 requires: 1,415 ms, 68 MB).
- Many props: no script per prop. State as replicated data, one server system at a fixed rate, one client system moving only active props with one `workspace:BulkMoveTo`.
- Luau: global chains like `math.floor` are resolved at load ("imports"), so `local f = math.floor` and hoisting `#list` buy nothing. `getfenv`/`setfenv`/`loadstring` make the environment impure and disable imports and `--!optimize 2` inlining.
- Parallel Luau: only for profiled, isolatable CPU work. `require()` can't run in a desynchronized phase. `Actor:SendMessage` copies arguments (no functions); `BindToMessageParallel` runs the callback in parallel. SharedTable can't hold Instances or functions; `SharedTable.update` may call `f` more than once (keep it pure); a deep clone isn't atomic (`cloneAndFreeze` for stable worker views).
- Web-backed calls (`GetProductInfoAsync`, `UserOwnsGamePassAsync`, `GetItemDetailsAsync`, `GetBundleDetailsAsync`) batch automatically when started close together: start them concurrently with `task.spawn` + `pcall`. <!-- temporal: 2026-11 -->

## 4. Streaming

- Only Workspace descendants stream. `ModelStreamingBehavior = Improved` streams a Model's non-BasePart descendants with it; a Model with no BaseParts replicates at join. Streaming radii, `StreamingIntegrityMode` and `Workspace.PredictiveStreamingMode` carry `PluginOrOpenCloud`: Studio/plugins/Open Cloud only, not game scripts. <!-- temporal: 2026-11 -->
- Client copies: a local clone of a server instance gets no updates; a client `Destroy()` of a server object streams back. Client physics runs only in streamed areas; add a replication focus near anything that must keep simulating.
- `Player.FrustumStreaming` (2026-10) is **server-only** (validate a client remote, then set it), additive (more memory, never less work), uses the camera FOV directly (benchmark at the widest FOV), has no occlusion, needs draw distance beyond the target radius, and may be off on low-end devices. Pre-stream fast camera moves with `RequestStreamAroundAsync`. <!-- temporal: 2026-11 -->
- SLIM (`Model.LevelOfDetail = SLIM`): needs StreamingEnabled, a place saved to Roblox and Team Create; static models only (no runtime changes, animation or `Humanoid`). Unions can render wrong (own model), coplanar faces z-fight (0.01 studs apart), UVs are regenerated. <!-- temporal: 2026-11 -->
- DevForum reports (2026, recheck status): parts moved millions of studs away and back stopped rendering on Windows (park pooled parts nearby or unparent); world textures unload in long Studio sessions (compare a fresh Studio and a live client before re-uploading); periodic micro-stutters in an empty baseplate (reproduce empty before blaming game code).


---
## Reference Module: `roblox-luau`

# Roblox Luau

## Scope

Luau where scheduling, cleanup, metatables, buffers or the type checker can bite. Run contexts, load order and `require` scope: `roblox-architecture`; hot paths: `roblox-performance`; luau-lsp/Selene/StyLua: `roblox-tooling`; bug hunts: `roblox-debugging`.

"Probed" = run on the Luau runtime or `luau-analyze` that date; "field case" = seen in the owner's projects.

## Traps and review checklist (symptom -> cause -> fix)

- **Error in background code vanishes** -> `coroutine.resume` catches it and returns `false, err`; an errored thread's status is `"dead"`, same as a finished one. `coroutine.wrap` re-raises into the caller. Check resume's first return, or start work with `task.spawn`.
- **Queued worker handles one job per run, budget never trips** -> `task.spawn` runs the function now, before the caller's next line; `task.defer` runs at the end of the current resumption cycle. Start batch workers with `task.defer` (field case, §1).
- **Loop slower than asked, or `local a, b = wait()`** -> deprecated `wait`/`spawn`/`delay` throttle (29 ms minimum, more under load); `wait` returns `(elapsed, engineTime)`. `task.wait(t)` resumes on the first due Heartbeat and returns elapsed only; `task.wait()` = `Heartbeat:Wait()`. Use the returned `dt`, not the requested time.
- **Duplicate handlers or growing memory after respawn** -> a `CharacterAdded` handler connects to something long-lived (`RunService`, `Players`, a remote, the `Player`) and never disconnects. `Destroy()` disconnects only that instance's connections, and old characters are destroyed only with `Workspace.PlayerCharacterDestroyBehavior` enabled. Track connections per owner, disconnect on `CharacterRemoving`/`Destroying`; `:Once()` for one-shots.
- **Grid lookup returns `nil`, no error** -> `Vector3` keys hash by value, `Vector2` keys by identity (field-measured). Key 2D cells by `Vector3.new(x, 0, z)`.
- **`table is already frozen` kills a module at require** -> re-freezing errors; `table.freeze`/`table.clone` are shallow and the clone is unfrozen. Freeze once at creation or check `table.isfrozen`.
- **Proxy table misbehaves** -> `__newindex` fires only for keys absent from raw storage; `pairs`, `table.insert`, `table.concat` read raw storage, there is no `__pairs` (generalized `for` uses `__iter`); `__eq` runs only when both sides share one handler, and even for `x == x` (probed 2026-10). Keep the proxy empty, data in a backing table.
- **Buffer data silently wrong** -> out-of-bounds errors, but an in-bounds wrong-width read succeeds (`readu16` on a `u32` slot), integer writes keep the low bits (`writeu8(b, 0, 300)` stores 44), `f32` rounds (probed 2026-10). Little-endian, 0-based. Keep offsets and widths in named helpers.
- **Decompression bomb from a client** -> `EncodingService:DecompressBuffer` trusts the size header (up to 1 GB). Call `GetDecompressedBufferSize` first; refuse `nil` or oversize.
- **`--!native` gives no client speedup** -> it runs only for server scripts and Android clients; `getfenv`/`setfenv` and arguments violating annotated types drop to the interpreter; past the code-size limit the rest runs interpreted. Annotate hot `Vector3` params; no official speedup figure, measure (`roblox-performance`).

## Type checker traps

- **Type error "suddenly" in unchanged code** -> the solver switched: `Workspace.UseNewLuauTypeSolver` is a `RolloutState` and `Default` follows the engine rollout (`LuauTypeCheckMode` is strictness, not solver). Repro under both solvers.
- **New-solver syntax flagged unknown** -> `keyof`, `setmetatable<T, M>` as a type, `type function`, `read`/`write` properties need the new solver. Don't delete them to appease an old-solver tool, and don't add them to an old-solver project (there: `typeof(setmetatable({} :: Data, Class))`).
- **Narrowed field wrong after a call** -> refinements on `t.field` are fragile and differ per solver. Copy to a local, narrow that.

## Limits

| Item | Value |
|---|---|
| Legacy `wait`/`spawn`/`delay` | 29 ms minimum |
| `StringValue.Value` | 200,000 chars (`String too long`) |

## What changed

| Change | Use now |
|---|---|
| `tick()` (untagged; off up to 1 s, varies by time zone/OS) | `os.clock()`, `os.time()`/`DateTime`, `workspace:GetServerTimeNow()` |
| `const` (Luau 0.711) <!-- temporal: 2026-03 --> | freezes the binding, not the table; older linters reject it |
| `buffer.readvectorf32x3`/`writevectorf32x3`, `readvectorf32x2`/`writevectorf32x2` <!-- temporal: 2026-11 --> | `Vector3` as f32; `x2` reads Z as 0 |
| `coroutine.finally(co, cb)` <!-- temporal: 2026-10 --> | cleanup on `"finished"`/`"error"`/`"cancelled"`; errors on a dead or `wrap` coroutine |
| `EncodingService` <!-- temporal: 2026-08 --> | `Base64Encode`, `CompressBuffer` (Zstd), `ComputeStringHash` (not for passwords) on buffers |

## 1. Frame-sliced work (field-measured)

- Start a budgeted queue with `task.defer`; check the budget inside each step, not between big steps (worst frame 310 -> 57 ms).
- A system pinned at its budget with 0 completions is a stuck loop: count completions, add a no-progress guard.
- `task.delay(0, ...)` from a paced start-up lands on top of the next system; push it clearly past start-up.


---
## Reference Module: `roblox-debugging`

# Roblox Debugging and Testing

## Scope

Bug hunts and test work: errors, wrong behavior, "works in Studio, broken live", flaky or lying tests, CI test runs. The Studio MCP playtest loop, console reads, captures and `subagent` unit_test mode: `roblox-studio-mcp`. Frame time and memory: `roblox-performance`. "Is the fix live?": `roblox-publish-checklist`. CI wiring and runner exit codes: `roblox-tooling` §4.

"Field-observed" = seen in the owner's projects.

## Traps and review checklist (symptom -> cause -> fix)

- **Bug only on live servers, never in Studio** -> a Studio playtest runs server and client on one machine: no real round trip, no live server load, no replication queued behind many players, no real phone. A clean Studio run proves nothing about a live-only bug, so don't start by reproducing it in Studio. Get evidence from a live server and client first: timestamps on the real path, the live Developer Console, the server MicroProfiler (§1). Simulate only afterwards, to test a fix.
- **Network Simulator didn't reproduce it** -> it adds only latency, jitter and packet loss to Studio playtest connections. Not server CPU load, player count or phone speed. Zero it for a baseline (`roblox-studio-mcp` §3).
- **A Studio test changed real player data** -> with **Enable Studio Access to API Services** on, Studio reads and writes the live game's DataStores, and places in one game share them. Test in a separate game under the same group. Studio DataStore calls also get separate, possibly lower, static limits: test throttling in Team Create.
- **MemoryStore bug won't reproduce in Studio, or Studio hits quota** -> Studio memory stores are isolated from production (`TEST` scope). Quotas that scale with players are tiny with one tester, and Studio adds latency and errors from access checks. Debug the live store with the Developer Console.
- **Teleport or server-type logic differs in Studio** -> tests support only `TeleportAsync`. In Test, `JobId` and `PrivateServerId` are always empty; in Team Test every server is private; VIP teleports and `GetPlayerPlaceInstanceAsync` fail.
- **Paused the playtest, scripts kept running** -> Pause stops physics, animations, `PreAnimation`, `PreSimulation`, `PostSimulation` and `Stepped` only. Scripts, `Heartbeat`, `PreRender` and `RenderStepped` keep running. Freeze code with a breakpoint.
- **Only on mobile** -> the Device Simulator emulates screen, DPI and touch, not a phone's CPU or memory. Profile a real phone: set MicroProfiler to **On** in its Settings, then open the shown IP:port from a browser on the same network.
- **Live Developer Console shows no server log** -> the Server view needs edit permission (owner or group editors). Its command bar runs with normal script security, not Studio command bar rights.
- **Custom error logger misses errors** -> `ScriptContext.Error` fires only for unhandled errors (not inside `pcall`) and never for `Script timeout` watchdog kills. Engine messages such as asset load failures didn't reach a custom logger (field-observed): read each client's F9 log too.
- **Error Report lacks a new error** -> it tracks a capped number of unique messages (Limits); group or ignore noise with rules (Error Reporting API).
- **Intermittent, can't reproduce** -> ship targeted logs (summary lines, stable prefix) and wait for the next report; don't guess a fix.
- **Tests pass, game broken** -> handler-only tests skip the client sender. A nil index early in a client action stopped every hit reaching the server while server tests passed (field-observed). Run one action of each kind through the real client and read the client error log.
- **Breaks on the 2nd or 3rd use, tests green** -> tests start fresh. Fire each tool 5+ times, including after reload, stow and draw, and swap. Start timer tests on a cooldown's last frame, and log every server rejection with its reason (field-observed).
- **Flaky test** -> hidden time, randomness or order: inject `now` and a seeded `Random`, sort dictionary keys before weighted picks, and wait on a condition with a deadline, not a fixed sleep. Never hide flakes behind an unconditional retry.
- **`TestService` throws** -> its APIs work only in a Studio playtest (Test, Test Here, Run) or on a Team Test server. Edit mode, the command bar while editing, and live servers throw. Guard: `if not TestService.Enabled then return end`.
- **CI green, nothing tested** -> a filter typo makes `RunTestsAsync` return `Enum.TestRunStatus.NoTests`. Pass only on `Status == Enum.TestRunStatus.Pass` with `Total > 0`.

## Limits

| Item | Value <!-- temporal: 2026-11 --> |
|---|---|
| Server MicroProfiler (live, Developer Console, edit permission) | max 60 frames, max 4 s delay |
| Mobile MicroProfiler web UI | last 30 frames; `<ip:port>/90` for more |
| Error Report tracking | 500 unique errors + 500 warnings, top 100 new errors per version, reset every 6 h |
| Error Reporting API | 60 requests/min per key; `universe.analytics:read` (`:write` for rules) |
| `LogService:GetLogHistoryAsync` | Team Test only, last 512 messages, yields and can error |
| Server & Clients, `StudioTestService` (plugin-only) | up to 8 clients; one multiplayer test per Studio |
| `TestService` test timeout | 30 s default (0-86400, 0 = none) |

## 1. Live-only bugs (the order that works)

1. **Instrument the real path.** Log `workspace:GetServerTimeNow()` at client fire, server receive, server apply, and client display, plus `game.JobId` and the player. Compare the gaps with the ping on the Developer Console's shortcut bar. A gap near ping is the round trip: fix with client-side feedback or prediction (`roblox-networking`). A gap well over ping is the server: look at its frame time.
2. **Profile a busy live server.** Desktop client in a game you can edit: Ctrl+F9 -> **MicroProfiler** -> **Server**, then **Begin server recording** during the repro. Script Profiler (Server) and Memory tabs sit beside it (`roblox-performance`).
3. **Read the Error Report** filtered by version and platform.
4. **Only then** reproduce the suspected condition in Studio (Network Simulator, several clients, a long session) to test a fix, and confirm the fix live.

Logs: label code for the MicroProfiler with `debug.profilebegin`/`debug.profileend`. Never drive game logic from log events (the docs call them unreliable and possibly truncated).

## 2. Where to look

- **Team Test**: Output **Sources** shows collaborators' client output (not the server's). `LogService:GetLogHistoryAsync(player.User)` reads a collaborator's history; `User.fromId(0)` reads the server's.
- **Structured logs** <!-- temporal: 2026-11 -->: `LogService:GetLogger("Combat")`, nested with `:GetLogger("Damage")`. Messages take `{key}` placeholders plus a context table, and a logger's `MessageOut` fires on every ancestor. Hold a reference to each logger: one with no references is reclaimed and errors when called.
- **Debugger from an agent**: the Studio MCP `rbx-debug` skill (`ScriptDebuggerService`; `OnStopped` must be set on each play DataModel). Latency: `rbx-network-simulator`. Devices: `rbx-device-simulator-lua`. Profiling: `rbx-perf-profiling`.
- **Code coverage** <!-- temporal: 2026-11 -->: `ScriptContext:EnableCoverage(root)` then `GetCoverageStats()`. Needs `PluginOrOpenCloud` (plugin, MCP or Luau Execution), not game scripts.

## 3. Tests: what's current (checked 2026-11-29)

| Tool | Status | Runs where |
|---|---|---|
| `TestService` | built into the engine | Studio playtest or Team Test server only |
| Jest Roblox (`Roblox/jest-roblox`, Wally `roblox/jest` 3.21.0) | Roblox's maintained Jest 27 port | inside Roblox only: Studio or Open Cloud Luau Execution; not Lune |
| `jsdotlua/jest-lua` | last release 3.10.0 (2024-12) | migrate to `roblox/jest` |
| TestEZ | archived 2024-03 (v0.4.2) | keep only where a project already uses it |
| Lune 0.11.1 (2026-10) | standalone Luau runtime | pure modules only, no engine; quirks in `roblox-tooling` §5 |
| Studio MCP `rbx-unit-test` | uses Jest or TestEZ if present, else its own harness | server DataModel during Play; no client-only APIs |

- **Jest Roblox**: require every global from `JestGlobals` (`describe`, `it` and `expect` aren't implicit). Matchers are dot calls: `expect(x).toBe(y)`. The entry point is `Jest.runCLI(root, options, { projects }):awaitStatus()`. The roblox-cli runner in its docs is Roblox-internal.
- **`TestService`**: `test:Check` records and continues, `test:Require` stops the test. Tables compare deeply, NaN never equals, Instances compare by identity. `NamePattern` is a plain substring, and only one run can go at a time. Checks made after a test ends are ignored, so a check in a thread that outlives its test doesn't count. A timed-out test leaves its spawned threads running.
- **Luau Execution in CI**: physics doesn't run and place scripts don't start, so your script must require what it tests. DataModel changes aren't kept, but DataStore calls hit real data: use a test game. Whether `TestService.Enabled` is true in a task isn't documented, so check it at runtime. Return counts and gate on them (`roblox-tooling` §4).


---
## Reference Module: `roblox-tooling`

# Roblox Tooling

## Scope

Rojo and Studio sync, asset uploads, packages, tool pins, lint/format, Lune and CI. Open Cloud keys and scopes: `roblox-cloud`. Writing tests: `roblox-debugging`.

"Field-observed" = seen in the owner's projects; reproduce on your setup.

## Traps (symptom -> cause -> fix)

- Studio shows an old tree -> the Rojo plugin syncs only from the server and port it is connected to; files on disk alone change nothing. Serve the checkout you edited and connect to it. A running serve also keeps its old tree after `*.project.json` edits or package installs (the next sync can delete instances): restart serve and reconnect.
- Rojo drops the connection every time serve restarts -> the **stock plugin never reconnects after a server restart, whatever its Auto Reconnect and Confirmation settings** (field-observed, Rojo 7.7). Zero-click needs a patched plugin or a bridge that detects the new server, reconnects and accepts the sync for the matching place ID; otherwise reconnect by hand.
- Meshes sync as grey boxes -> live sync can't set `MeshPart.MeshId`, terrain or CSG (Roblox's Rojo docs). Upload the mesh as an asset and reference its id, or import the built file (`rojo build`). Uploading with an asset-sync tool: keep its lockfile (next trap).
- Uploads duplicate assets -> Asphalt-style tools skip unchanged files by lockfile hashes; a missing or stale lockfile re-uploads everything as new assets. Commit sources, catalog and lockfile together.
- Importing thousands of meshes one at a time -> the Studio **Importer queue**: select many files, set one item (including **Creator** = the group), right-click -> **Apply settings to all**, then import all. Don't open several Studios.
- Uploads from an agent or CI -> in-engine `CreateAssetAsync` reported "not available yet" (field-observed). Agent in Studio: the MCP's `open_cloud_invoke`, no key; a group game uploads to the group (`roblox-studio-mcp` §2). CI: an Open Cloud key with asset write scope for the group.
- Two devs with Rojo overwrite each other -> Rojo owns code only; map, models and UI stay in Studio (Team Create). Each dev serves into **their own** dev place, `servePlaceIds` pins each project to its place, and everyone pins the **same Rojo version** in `rokit.toml`.
- Stray duplicate folders keep coming back -> `$ignoreUnknownInstances: true` leaves Studio-only instances alone. Set it `false` on containers that hold only disk code (deletes anything not on disk); keep `true` on shared services with Studio-made content. A disk folder under `$path` named like an explicit project child creates two same-named folders (field-observed).
- Rojo 7.7 serve crashes or stops applying edits -> its watcher can crash on atomic writes (a formatter's `*.tmp`, a package manager replacing `Packages/`). Never install packages while serving; format only changed files; restart serve. Before measuring, read back a just-changed value from the live peer.
- CI publish rejected -> publishing needs a **user-owned** API key with `universe:publish` (+ `universe-places:write` to save versions); group-owned keys can't be granted publish (Roblox's Rojo docs).
- "0 errors" while types are broken -> luau-lsp prints `TypeError:` lines, so a filter on lowercase `error` misses them.
- Blender FBX import lands mirrored in X -> the Blender-to-Studio axis/handedness conversion itself can mirror X, not only a script's axis swap (field-observed). Fix it in the export, not the layout. Check with an **asymmetric** anchor (a marker at +X only): front/up anchors can't detect a mirror.

## Review checklist

| Symptom | Check |
|---|---|
| Edits not in Studio | Which server/port is connected, which checkout it serves, restarted after project edits? |
| Package won't resolve | Realm of each dependency, the constraint pair named in the error, lockfile diff |
| Open Cloud publish breaks materials | `MaterialVariant` TexturePack ids (§5) |

## 1. Rojo and Studio sync

- Roblox's Rojo docs: Script Sync, partially managed (Rojo owns code) or fully managed (repo builds the place). Separate environments should be separate games under one group (data stores and secrets are scoped to the game). <!-- temporal: 2026-11 -->
- `rojo syncback` (7.7+) converts a **saved** place/model file (`--input`) into files by the project's `syncbackRules`; it is not live two-way sync and can delete or rewrite mapped files. Run `rojo syncback --dry-run --list --input <file>` first.
- Don't mix MCP or Studio script edits with a running serve on the same tree without deciding which side wins; Script Sync and `rojo serve` are competing writers (§2).
- Installing models into Studio while Rojo synced the same `.rbxm` stacked 3-9 copies per model (field-observed): count instances by name after every install.
- Generated UI needs one source of truth: hand or MCP edits to a builder's output are wiped by the next install. Make installers refuse to drop or retype an existing instance, and back up replaced screens.

## 2. Script writes from plugins and MCP; Script Sync

- Write source with `ScriptEditorService:UpdateSourceAsync(script, callback)`: it updates an open editor (and re-invokes the callback if the editor rejects a stale update). A raw `.Source` write can clobber in-editor edits. Read with `GetEditorSource` (not `.Source`) while a document is open. The callback may not yield; returning `nil` cancels.
- Wrap each bounded mutation in `ChangeHistoryService:TryBeginRecording` / `FinishRecording(id, Commit)`. A `nil` id (another recording open, or solo playtest) means stop and report, not mutate unrecorded. `Cancel` undoes only work in progress, not a committed recording. Edit-time only.
- Script Sync syncs only `Script`, `LocalScript`, `ModuleScript` and `Folder`, and **ignores scripts with attributes or tags** (Studio warns of data loss). Resume conflicts are **Keep Studio vs Keep Disk**, not a merge; "Resume conflicted sync on place open" defaults to Do not resume. Limits: 10,000 scripts per top-level synced instance, 128 top-level instances. Concurrent Team Create edits to one synced script overwrite each other, and merging a Git branch doesn't update the place. Stop sync in Studio before deleting a synced folder on disk.

## 3. Packages and tool pins

- Rokit is the tool manager for new projects; Aftman is archived and Rokit reads `aftman.toml`/`foreman.toml`. Rokit pins CLI tools, not dependencies. Don't migrate managers during feature work.
- Wally: a bare version spec (`1.2.0`) is a caret range, not a pin. The resolver doesn't backtrack: read the named conflicting constraint before touching the lockfile, and don't delete a lockfile as a default fix. Realms: a shared `[dependencies]` entry can only use a `shared` package; server and dev sections can use any realm. `wally package --list` is the publish dry-run (there is no `--dry-run`). <!-- temporal: 2026-10 -->
- Wally link modules don't pass exported types: re-export the types you need from a local wrapper. pesde reads Wally packages via `[wally_indices]` but needs a `sourcemap_generator` script for their types; commit `pesde.lock`.

## 4. Tests and CI

- Split suites by what the runtime provides: pure logic in a plain Luau VM; file/HTTP/place-file work in Lune; engine APIs only in a real place. Mocked Instances produce tests that verify the mock.
- lest exit codes: `0` passed, `1` test failures, `2` tool error (nothing ran). Its Studio backend is edit-mode `RunScript` (place scripts don't run, physics doesn't step, `IsClient()` and `IsServer()` both true) and refuses to run under `$CI`; engine suites in CI use the cloud backend. No backend covers input, hover, rendering or sensors.
- Gate on parsed results (JUnit/JSON) or expected artifact counts, never exit code alone: a runner can exit 0 while running nothing. Never mask flakes with an unconditional retry.
- Run Selene and `stylua --check` in CI (no rewrites there). Regenerate the Rojo sourcemap after moving modules or suffixes; a stale map makes correct code look broken.

## 5. Field-observed failure modes

- **Edit-mode `require` cache:** an edit-time builder keeps old code after a module edit. Require a clone; luau-lsp rejects `require(x:Clone())`, so cast: `(require :: any)(m:Clone())`.
- **`MaterialVariant` on Open Cloud publishes:** a Rojo-built place published through Open Cloud needed each variant's TexturePack asset set explicitly, or clients logged "Failed to load MaterialService.<Name>". ColorMaps load only from uploaded asset ids.
- **`Content` properties (2026-11):** new `*Content` properties sit beside legacy asset properties; `Content.Object` values don't replicate yet. A Rojo + Lune deploy broke until Lune was updated: check serializer support first ([thread](https://devforum.roblox.com/t/changes-to-asset-properties-content-property-serialization-switch/4975546)). <!-- temporal: 2026-11 -->
- **Lune 0.10.x:** `CFrame.lookAt(at, target)` faced away (build with `CFrame.fromMatrix(at, look:Cross(up).Unit, up)` and compare with Studio); a UTF-8 BOM (PowerShell `Set-Content`) broke file reads; `BasePart.Position` missing (use `CFrame.Position`); `Image` reads as `ImageContent`.
- **Release isolation:** keep next-release work in a worktree whose sync is disconnected from the candidate place, and inspect Studio before publishing; a clean commit doesn't prove the installed payload. Release gates: `roblox-publish-checklist`.

## 6. Docs for agents

- Route first: `https://create.roblox.com/docs/llms.txt` (top index), `/docs/reference/engine/llms.txt` (Engine API, Luau in-experience), `/docs/cloud/llms.txt` (Open Cloud HTTP).
- Append `.md` to any docs URL for page source. For machine-checkable answers read `https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/<Class>.yaml` (types, security, capabilities, `Deprecated` tags).


---
## Reference Module: `roblox-studio-mcp`

# Roblox Studio MCP

## Scope

Working in Studio through the **built-in Roblox Studio MCP server**, the recommended bridge: it ships with Studio, connects in one click, and calls Open Cloud without an API key. Other bridges name tools differently: trust the live tool list. Bug-hunt method: `roblox-debugging`.

"Field-observed" = seen in the owner's projects; recheck after Studio updates. Menus, tools, scopes and limits are as of 2026-11.

## Setup (2 minutes)

1. Studio: **Assistant -> … -> Manage MCP Servers -> Enable Studio as MCP server**.
2. **Quick connect**: turn on your client (Antigravity, Codex CLI, Claude Code, Claude Desktop, Cursor, Gemini CLI, VS Code). A green indicator counts connected clients.
3. Otherwise add it as a stdio server: Windows `cmd.exe /c %LOCALAPPDATA%\Roblox\mcp.bat`; macOS `/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP` (JSON key `Roblox_Studio`).
4. Tools missing: restart Studio and the client; check the path and JSON commas. A client installed while Studio was open needs a Studio restart.

## Use the whole toolbox (live list, 2026-11-28)

| Need | Tool |
|---|---|
| Find and read code | `script_search` (fuzzy, 10), `script_grep` (50 hits), `script_read` (line ranges) |
| Edit code | `multi_edit` (ordered exact-match edits, atomic; creates the script with `className` + empty first `old_string`) |
| Explore the tree | `search_game_tree` (path/class/keyword, depth), `inspect_instance` (all properties, attributes, children) |
| Run Luau | `execute_luau` with `datamodel_type` `Edit`, or `Server`/`Client` during play |
| Playtest | `get_studio_state`, `start_stop_play` (`is_start`), `get_console_output` |
| See it | `screen_capture` (optional camera position + look-at), `video_capture` (Client, start/stop: motion, stutter, timing only) |
| Drive a player | `character_navigation`, `user_keyboard_input`, `user_mouse_input` (can target UI instances) |
| Generate | `generate_mesh`, `generate_texture` (re-texture in place), `generate_material`, `generate_procedural_model` (+ `wait_job_finished`), `generate_scene` (in a bounding box), `generate_animation` (R15, <=10 s, or R6 -> R15), `generate_avatar`, `auto_setup_avatar` (rig a static model as R15, 3-5 min), `segment_mesh` (split into <=5 named parts) |
| Assets | `search_asset` (Creator Store + your/group inventory), `insert_asset`, `upload_image` (from URLs), `store_image` (local file -> URI for other tools) |
| Open Cloud | `open_cloud_invoke` (§2) |
| Docs and skills | `http_get` (allowed Roblox docs, keyword search), `list_roblox_skills` / `get_roblox_skill`, `create_skill` / `edit_skill` |
| Delegate | `subagent` (`explore`, `screen_capture`, `unit_test` on the live server) |
| Save | `save_place` (version note; never publishes) |
| Sessions | `list_roblox_studios` |
| Report gaps | `submit_feedback` (no code or personal data; tell the user each time) |

Tool names move between releases: route on the connected tool list, not this table.

## Traps

- **Every call takes `studio_id`** from `list_roblox_studios` (name, id, place id). With several Studios open, wrong-place writes come from a wrong id: re-list and check the place before mutating.
- **`get_studio_state` first.** A playtest you didn't start is the user's: don't stop it. `Server`/`Client` contexts exist only during play; Edit writes don't reach a running playtest.
- **`execute_luau` freezes Studio until it yields** and the connection can drop. Chunk heavy work (~1,000 items) with one `task.wait()` per chunk; build each chunk outside the DataModel and parent it per chunk (a `.Parent` write costs the whole subtree).
- **Stateless, with its own require cache.** Nothing persists between calls (`_G`, spawned loops die on return). In `Server`/`Client`, requiring a started service returns a fresh unstarted copy: read state through instances and attributes, fire existing remotes. Edit mode caches `require` for the session: `require(m:Clone())` after a re-sync (field-observed).
- **A bare `Unknown error` may still have run** (one started a map-wide rebuild). Read the target back before any retry; never blind-retry a mutation after a timeout.
- **`Source` over 200,000 chars is refused** with only `Unknown error`: split generated data into ~180 KB child modules (field-observed).
- **In a Rojo or Script Sync project, files own the code.** `multi_edit` changes only Studio and the next sync overwrites it: edit files on disk, use MCP to inspect, run and playtest (`roblox-tooling`).
- **Captures lie when Studio isn't rendering** (minimised, covered, display off): black/grey frames, `PreRender` stops, ProximityPrompts never show, the Device Simulator reads 1x1. `AlwaysOnTop` BillboardGuis and CoreGui are missing. Never report a missing element from a capture alone (field-observed).
- **Device Simulator persists into new playtests**; clicks arrive as touch. Set the device before Play. Taps don't map screenshot pixels: click at `AbsolutePosition + AbsoluteSize / 2` plus `GetGuiInset`, and confirm with an `InputBegan` print.
- **No multi-client tool.** For remotes, replication or co-op, use Studio **Test -> Server & Clients** and say what you didn't verify.
- **`ChangeHistoryService:Undo()` from MCP doesn't restore destroyed instances.** Back up before destroying anything big (field-observed): MCP Luau can call `SerializationService:SerializeInstancesAsync({...})` -> `.rbxm` buffer, and `DeserializeInstancesAsync` restores it (plugin/Open Cloud Luau only; Studio-verified 2026-11-29).
- **Store assets:** a paid asset fails with "not authorized"; in a group place a free model failed until dragged in from the Toolbox. Inserted models are untrusted: inspect for scripts before you `require` anything.
- **Use Roblox's built-in skills** for their areas (`rbx-debug`, `rbx-perf-profiling`, `rbx-scene-analysis`, `rbx-unit-test`, `rbx-device-simulator-lua`, `rbx-network-simulator`, `rbx-configs-experimentation`, `rbx-instrument-analytics`, `rbx-docs-search`, `rbx-import-asset`, `rbx-open-cloud-usage`, `rbx-permissions`, `rbx-create-skill`). The `rbx-` prefix is reserved; a custom skill with a built-in's name disables it.

## 1. Playtest loop

1. Name the assertion a playtest answers that reading code can't; batch every runtime check for the change into one session.
2. While stopped, add a temporary script that prints `START`/`PASS`/`FAIL` markers.
3. `start_stop_play(true)`, then `get_studio_state` until the `Server`/`Client` you need exists; use `execute_luau` there for live state, input tools to act.
4. Poll `get_console_output` for the marker with a timeout; print per-phase summary lines, not per-frame spam.
5. Stop, confirm with `get_studio_state` (a stop that doesn't take is a known failure: report it), delete the temp script, report status and the log tail.

Solo Play runs edit, server and client in one process: a heavy server rebuild can stall the client (`roblox-performance`). Playtests work across teleports within the experience, without publishing.

## 2. Open Cloud with no API key

`open_cloud_invoke(method, endpoint, body?, scopes?, files?)` calls `https://apis.roblox.com` with a Studio-managed token. Use it for uploads, developer products, game passes, settings, place versions, thumbnails, bans, secrets and analytics reads. Needs a place in a **published game** you can manage.

- **The user grants permissions**, per person and per game: **MCP -> MCP Permissions** (bottom-right) or Assistant settings. Levels: Safe, **Balanced** (default), Full access, Custom. The client can't grant itself anything. Applies to external clients, not Assistant.
- Sections: Look at your game (`universe:read`, analytics), Edit your game (`universe:write`, `universe.place:write`, publish, restart servers), Players & social, Save & load data, Connect to the internet (`Network` + domain allowlist), Publish & manage assets (`asset:*`, `universe-places:write`, thumbnails), Money & monetization (`developer-product:*`, `game-pass:*`, ads), Player consequences (bans), Security & credentials (secrets, cloud Luau).
- Not grantable: badges, `universe-datastores.control:*`, `universe-datastores.objects:create`, analytics alerts, `legacy-*`. Use an API key for those (`roblox-cloud`).
- Errors: ungranted scope or 403 -> ask the user to enable it, never work around it; 401 -> retry once; 403/401 with the scope on -> the endpoint rejects the MCP token, use an API key or the Creator Dashboard.
- Pass `scopes` for precise errors. Look the endpoint up with `http_get` on the docs first; load `rbx-permissions`, then `rbx-open-cloud-usage`.
- **Uploads:** `files` (field `fileContent` for the Assets API) only from folders the user approved, up to 5 files of 20 MB, asset types only. Poll `GET /assets/v1/operations/{id}` until `done`. Uploads are **permanent**, owned by the game's owner (a group game uploads to the group), and Open Cloud can't delete them.
- **Data stores and memory stores** go through `execute_luau`, not Open Cloud: enable the Save & load data scopes plus **Game Settings -> Security -> Enable Studio Access to API Services**. They are the **live** stores: writes change real player data.
- Model import: `rbx-import-asset` checks triangle limits, uploads, waits for moderation, inserts, then fixes scale, rotation, textures and anchoring.
- Money, consequences, security, `universe:write` and `universe-places:write` can cost Robux, hit players or change the live game: get a yes per action.

## 3. Shared Studio etiquette

- The Studio is often the user's, in use. Ask before bringing it to the front, sending input or starting Play; without a yes, measure what focus doesn't affect.
- Hand back clean: stop sessions you started; zero the Network Simulator (the default Ideal Fiber preset adds 8 ms each way); stop device simulation; restore cameras and time scale.

## 4. Around the MCP

- Missing texture or mesh: read the Output error (asset privacy errors are clickable). A Restricted asset needs the experience granted on its Configure page; inserting it in Studio grants that permanently. Check child images of inserted models before re-uploading.
- Studio CLI `--task RunScript` (`--runScriptFile`, `--outputFile`, `--quitAfterExecution`) runs headless checks without a visible Studio.


---
## Reference Module: `roblox-cloud`

# Roblox Open Cloud

## Scope

Open Cloud from a backend, CI, bot, webhook receiver or `HttpService`. An agent in Studio calls Open Cloud with no key through `open_cloud_invoke` (`roblox-studio-mcp` §2); keys are for CI, servers and scopes the MCP can't grant (badges, data store control, alerts). Data store semantics: `roblox-data`; CI publish key: `roblox-tooling`; server restarts: `roblox-publish-checklist`.

"Observed" = seen in the owner's projects; re-test on yours. Limits, scopes and endpoints are as of 2026-11.

## Traps (symptom -> cause -> fix)

- **Key worked for weeks, now 401** -> a key not used or updated for **60 days auto-expires**, even with no expiry date. Toggle Enable Key off/on or edit any property. `Revoked` (group key whose creator lost group permission) and `Moderated` need Regenerate Key.
- **Key fails only from game servers** -> IP restriction. Roblox says don't IP-restrict a key used from places.
- **One leaked key exposes everything** -> a key acts with its owner's permissions; with **Restrict by Experience** off it reaches all the owner's games, future ones included. Group automation: a dedicated alt account with a minimal group role owns the key.
- **403 / "Scope not authorized" with a broad key** -> each operation has its own scope (read it from the OpenAPI spec); check creator permission, key scope and resource separately. `POST api-keys/v1/introspect` shows what the key holds.
- **429 across unrelated scripts** -> API key limits are **per owner (user or group) across all its keys**, wherever calls come from; OAuth limits are per access token. Read `x-ratelimit-remaining`/`-reset`, honor `retry-after`; undocumented limits exist.
- **OAuth works for the team, nobody else can sign in** -> an unreviewed app is in **private mode, 10 unique users**. Publishing needs an ID-verified owner, a 1-minute demo video and scopes within one app category.
- **Webhook deliveries stopped for good** -> after 5 failed attempts Roblox stops and treats the URL as invalid: fix the endpoint, then update the webhook config. Answer 2XX within **5 s**, queue the work, dedupe by notification id (at-least-once).
- **Webhook signature never matches** -> `roblox-signature: t=<ts>,v1=<sig>`; `v1` = Base64(HMAC-SHA256(secret, `"<t>.<raw body>"`)). Hash the raw bytes, not re-serialized JSON; reject stale `t`. No secret configured = only `t=`.
- **`HttpService` call to Open Cloud rejected** -> only a listed subset of endpoints works in game; only `x-api-key` and `content-type` headers; `x-api-key` must be a `Secret`; `..` is banned in path parameters (data store keys containing `..` are unreachable from a game). Port 1194 and ports below 1024 except 80/443 are blocked.
- **Key shipped in the place file** -> a gitignored local credential module still builds into the place when Rojo maps its folder (observed). Use Local Secrets; publish from CI.
- **Refunded developer product kept its benefit** -> Roblox revokes passes and avatar items itself; developer product benefits are yours to reverse, idempotent on the transaction id (§2).

## Limits

| Item | Value |
|---|---|
| OAuth redirect URLs | HTTPS, `http(s)://localhost`, custom schemes; max 10, 256 chars each; users 13+ |
| `HttpService` from one game server | 500 req/min general; Open Cloud **2,500/min, counted separately**; over it calls stall ~30 s |
| Secrets per game | 500; owner only; domain `*` (avoid), `*.example.com` or exact host |
| Webhook | 2XX within 5 s; 5 attempts then disabled |
| `AwardBadgeAsync` | 50 + 35 × players per minute; in Studio only **disabled** badges award (enabled returns `true`, awards nothing) |
| Analytics Alerts / Error Reporting | 20 alerts per experience (`409 MAX_ALERT_REACHED`) / 60 req/min per key, 100 creator rules |

## 1. Place publishing by API

<!-- temporal: 2026-11 -->
Current docs (2026-11) publish through the Assets API: `PATCH https://apis.roblox.com/assets/v1/assets/{placeId}`, multipart `request={"assetId":…,"assetType":"Place","published":true}` + `fileContent` (`.rbxl` as `application/octet-stream`, `.rbxlx` as `application/xml`). Omitting `published: true` saves an unpublished version. Scope `universe:publish`; save-only needs `universe-places:write`. It returns an operation: poll `GET assets/v1/operations/{id}` until `done`, then read `response.revisionId` or `error`. The legacy `universes-api` `v1/{universeId}/places/{placeId}/versions?versionType=Published` still exists in the spec.

It doesn't update `EditableImage`, `EditableMesh`, `PartOperation`, `SurfaceAppearance` or `BaseWrap`: publish those from Studio. Restart is a separate call (`:restartServers`, `universe:write`).

## 2. Webhook triggers that need code

- **Transaction Refunded**: developer products, passes, private servers, paid access; **not subscriptions** (separate **Subscription Refunded**). Reverse developer product grants (`roblox-monetization`).
- **Right to Erasure Request**: delete the user's data, including data outside the data store templates (`roblox-data`).
- **Early Harm Detection**: an experiment shows critical harm in its first 24 h (`roblox-growth`).

## 3. Observed cross-universe gotchas

- Meshes and models uploaded by one owner may not load in another private universe until it is granted use (Asset Permissions API, `asset-permissions-api/v1/assets/permissions`); grants are permanent. Uploading under the group that owns the universes avoids most grants.
- Legacy cookie-auth endpoints can break without notice; legacy endpoints that accept API keys or OAuth carry Open Cloud's beta guarantee.


---
## Reference Module: `roblox-publish-checklist`

# Roblox Publish Checklist

## Scope

Publishing, updating or restarting a live game, and checking a build is really live. All-ages gate and fees: `roblox-growth` §2. Open Cloud from Studio with no API key: `roblox-studio-mcp` §2. Tests and live-only bugs: `roblox-debugging`.

Release policy, menus and limits are as of 2026-11; recheck the docs before quoting them to the owner.

## Owner's yes before irreversible actions

Writing the code or preparing the change is fine. Running these needs the owner's explicit yes at that moment: publishing a place, restarting or shutting down live servers, uploading assets (permanent, see below), writing or deleting live DataStore keys, creating or changing developer products and passes, anything that spends Robux, changing access or audience settings. Approval authorizes an action; it is not evidence and never turns a failed or untested gate into a pass. A platform policy (paid random items, ratings) can't be risk-accepted.

## Traps (symptom -> cause -> fix)

- **Fix committed, players still have the bug** -> a commit or a Studio **Save to Roblox** isn't live: saves create unpublished versions; only **Publish** changes what new servers load. Open Cloud place upload saves only unless `"published": true` (needs `universe:publish`; save-only needs `universe-places:write`). Restoring an old version also doesn't publish: publish it, then restart.
- **Can't tell which build is serving** -> stamp a build attribute (commit + UTC time) at build time and log `game.PlaceVersion`; check it in a live server before claiming a fix is live (observed: an old build served about 15 hours after the fix was committed).
- **Old build pushed back over a fix** -> a Studio window opened before the deploy still holds the old place; saving or publishing from it overwrites the newer version (observed). Close stale windows without saving.
- **Subplace: "join it from its page to test"** -> players reach non-start places by teleport. There is no setting that adds a Play button to a subplace's page; **Access Control for Places** (Audience > Access Settings) and the per-place **Direct Access Control** only decide whether deep links, invites and join-a-friend may land in a non-start place (§2). Test a subplace by teleporting from the start place, or in Studio.
- **Start place overwritten by accident** -> in a place opened via Edit in Studio, **Publish** writes over that same place; **File > Publish As > Overwrite** writes over the one you pick. To swap the start place you overwrite it (save a copy first, then restart servers).
- **Icons or images blank on live servers, fine in Studio** -> local file paths and unuploaded images only resolve on your machine. Upload them (Asset Manager, Open Cloud assets API, or `open_cloud_invoke`) and set `rbxassetid://<id>`. `rbxgameasset://` works only inside the game it was imported to. An upload is permanent on the owning account or group and needs the owner's yes; assets still in moderation are invisible to players until approved.
- **Group game can't load an image or mesh** -> with Asset Privacy on, new Images, Decals and Meshes are **Restricted**: the game needs a grant, and grants to a game can't be revoked; **Open Use** can't be undone. Upload under the account or group that owns the game. Audio and video have their own sharing rules (assets privacy doc).
- **Archived an asset to tidy up, game broke** -> archive is the only removal; an archived asset stops loading everywhere, including your own games.
- **Released game, only older players can find it** -> answering **No** to the first rating question gives **Content May Vary** and releases only to age-checked users 16+. Reaching under-16 players needs the full Content Ratings questionnaire plus the all-ages gate (`roblox-growth` §2). A game without content ratings has restricted playability. Release requirements apply to every update and audience change, not only the first release. Answer truthfully: Roblox checks for mismatches and can strip ratings or moderate the account.

## Limits

| Item | Value <!-- temporal: 2026-11 --> |
|---|---|
| New releases | 5 never-released games per day (re-releasing doesn't count) |
| Release account | good standing, at least 2 days old, age check |
| Restart delay ("bleed-off") | 1-60 min in the docs; the live panel may offer a different range |

## 1. Restarting servers (official)

Creator Hub: **Configurations > Server management**, select places, **Restart Servers**.

- **Delay server restart**: time for players to finish and leave on their own before the restart moves them, not a save window. During it, Play matchmaking skips these servers, but invites, teleports and join-a-friend still land in them.
- After the delay Roblox teleports everyone to the new version; all players from one old server go to the same new server.
- **Custom payload** (Creator Hub) / `attributes`: optional JSON delivered with `DataModel.ServerRestartScheduled(restartTime, source, attributes)` on affected servers (`source = Enum.CloseReason.DeveloperUpdate`; Roblox maintenance fires it with `RobloxMaintenance` and empty attributes). It does nothing unless a server script listens; use it for a countdown, save prompt or early teleport.
- Without a restart, versions mix until old servers empty: restart when the save format or remotes changed.
- Lobby plus match games (reported by one team): restart only the lobby place with a delay and leave match servers so rounds finish; name the place in every Open Cloud restart request, since one that names none restarts everything (reported).

## 2. Place access settings (official)

| Setting | Effect on non-start places |
|---|---|
| Fully open | any teleport from any game, deep links, invites, join-a-friend |
| Limited to same universe | only teleports from within your game (client or server) |
| Direct Access Control (per place) | overrides the game-level setting for that non-start place |

When it isn't Fully open, a friend joining someone in a subplace lands in the start place. Client `TeleportService:Teleport()` is deprecated.

## 3. Release gates (block on any failure)

| Change touches | Check before publishing | Skill |
|---|---|---|
| Saves or schema | old data loads, migration retry-safe, shutdown saves in 30 s | `roblox-data` |
| Images, meshes, sounds | every id is `rbxassetid`, owned by the game's owner, moderated | above |
| Places | each changed place published; build stamp read in a live server | above |
| Ratings or audience | questionnaire matches new content | above |

Each pass cites evidence (test, log, live readback, screenshot). Output READY, NOT READY or READY WITH ACCEPTED RISK (named risk, owner, rollback), blockers first.

## 4. Tools

The built-in Studio MCP saves with `save_place` (never publishes) and changes places, settings, products and passes through `open_cloud_invoke` with no API key, under per-game permissions (`roblox-studio-mcp` §2). Each of those writes still needs the owner's yes.


---
## Reference Module: `roblox-skills-setup`

# Set up the Roblox skills on this machine

The skills in this pack were written on someone else's computer. Everything
specific to a machine (where your games live, where Blender is, which rig you
animate, where your harvested VFX go) lives in one file per skill, `LOCAL.md`,
next to its `SKILL.md`. Each skill reads its `LOCAL.md` first. This skill
writes those files with the user, so nothing has to be edited by hand.

`LOCAL.md` belongs to the user. Never copy one into anything shared.

## Rules

- **Ask, do not assume.** Offer what you detected as the default, and let the
  user confirm or change it.
- **Never write a secret into a file.** API keys live in environment
  variables. `LOCAL.md` records only the variable NAME. Show the user how to
  set the variable themselves; do not ask them to paste a key into the chat.
- **Install nothing without a yes.** Explain what a missing tool is for and
  give the link or command; the user decides. Optional tools stay optional.
- **Only configure what they will use.** If they never want 3D models, skip
  Blender. Never set up Kaggle: its terms ban these skills' use. A skill they skip keeps its template and can be set up
  later by running this skill again.

## Step 1: check the machine

```bash
python ~/.claude/skills/roblox-skills-setup/scripts/check_setup.py
```

Show the user the table. If the Studio MCP line says it is not in Claude
Code's config files, that is not an error by itself: it is often registered
another way. The live check in Step 5 is what counts. Then ask which parts they want to use. A sensible
order for someone new:

1. **Code** (`roblox-code`): Rojo, Wally, Lune, Selene, StyLua. Free.
   Easiest route is a toolchain manager: install Rokit (or Aftman), then
   `rokit add rojo-rbx/rojo`, `rokit add UpliftGames/wally`,
   `rokit add lune-org/lune`, `rokit add Kampfkarren/selene`,
   `rokit add JohnnyMorganz/StyLua` (repo names can change; check each
   project's README). The scaffolder also writes these into the game's own
   toolchain file.
2. **Roblox Studio MCP.** The official one that ships with Roblox Studio. In
   Studio, enable it from the Assistant / MCP settings, then add it to Claude
   Code as the setup screen describes. Confirm with `claude mcp list`. Every
   skill that touches Studio uses this server; use one Studio connection at a
   time.
3. **UI, maps, VFX, SFX**: Python only, plus Studio.
4. **3D models and animation**: Blender 4.x. 3D models also need a GPU
   for the mesh step (a Hugging Face Space with `HF_TOKEN`). **Do not use Kaggle**: its terms ban this use and it got
   an account banned. Read `roblox-3d-model/references/licences.md` before
   using a model: some model licences exclude some regions or commercial use.
5. **Permanent uploads** (optional): a free Roblox Open Cloud API key with
   asset upload permission, in `ROBLOX_API_KEY`, and your `ROBLOX_USER_ID`.
   Without it, assets still work inside a Studio session.

## Step 2: environment variables (the user does this)

Tell them how, for their OS, and wait until they say it is done:

- Windows (PowerShell): `setx ROBLOX_API_KEY "paste-here"` then restart the
  terminal and Claude Code.
- macOS / Linux: add `export ROBLOX_API_KEY="paste-here"` to `~/.zshrc` or
  `~/.bashrc`, then open a new terminal.

Re-run `check_setup.py`; it reports "set" without showing the value.

## Step 3: write each LOCAL.md

For every installed skill the user wants, read its `LOCAL.template.md`, fill
each value with the user (detected default first), and write `LOCAL.md` in
the same folder. Keep the template's headings so the skill can find things. If a template says
the skill needs no machine settings, skip it; that skill is ready as installed.
Useful defaults to offer:

| Setting | Default to offer |
|---|---|
| Games folder | `~/Projects/Roblox-Games` (create it if they agree; the scripts look there by default, or wherever `ROBLOX_GAMES_HOME` points) |
| Blender | the path `check_setup.py` found |
| VFX library | `~/Roblox-VFX-Library` (OUTSIDE the skill folder, always) |
| SFX notes / picks | `~/Roblox-SFX` |
| R15 / R6 rig `.blend` | ask; there is no default. A free public rig works |

Add a short `## My preferences` section at the end of each `LOCAL.md` if the
user has any (art style, colours they like, things they never want). The
skills read it.

## Step 4: the VFX library (explain this, it surprises people)

`roblox-vfx` ships with **no effects**. It is a harvester: you build your own
library from VFX packs you have the right to use.

1. On the Creator Store, find free VFX packs you like and click **Get** so
   they are in YOUR inventory. This step is manual on purpose: Studio refuses
   to load an asset your account does not own, even a free one.
2. Open a test place, insert the packs from your Toolbox inventory.
3. Ask Claude to "harvest the VFX in this place" with `roblox-vfx`. It reads
   every emitter's properties out of Studio into JSON recipes in your library
   folder, then classifies them so you can search ("ice ring", "fire burst").
4. Check each pack's own terms before using its effects in a published game.

## Step 5: smoke test

Run what the user set up, and report pass/fail honestly:

- Code: scaffold a throwaway project with `roblox-code` and run its four
  gates (build, test, lint, format). All four should pass on a fresh scaffold.
- Map: `python scripts/prove.py minimal` in the `roblox-map` folder. Expect
  `RESULT: WARN` (only P11, empty space, which is normal for a two-deck test
  map). Then `python scripts/plan.py minimal --prove -o plan.png` and open it.
- UI: in the `roblox-ui` folder, `python scripts/ui_build.py examples/coin_hud.json --out build`
  and open `build/CoinHud.png`. Then `python scripts/verify_ui.py examples/coin_hud.json`
  should report 0 failures.
- Studio: with Studio open, ask for `get_studio_state` through the MCP.
- Blender: `blender --version` from the path in `LOCAL.md`.

Then tell the user the front door: `/create-roblox-game` with the kind of game
they want to make, or any single skill by name.

## Re-running

Safe to run any time. Never overwrite an existing `LOCAL.md` without showing
the user what would change and getting a yes.


---
## Reference Module: `scenario-roblox-performance`

# Roblox Performance and Release

Target: Roblox Studio (October 2026 build) on macOS, driven through the scenario-roblox-expert
toolkit.

Expert level here means every claim is a number from the side that hurts, taken before and after one
change, and every fix removes work instead of hiding it. Budgets come from the low-end phone, and
Studio numbers are labeled as Studio numbers. Release is part of performance: ship with a restart
plan and a rollback path, and never publish without the owner.

unattended, proceed from tool schemas and flag the gap.

**REQUIRED BACKGROUND:** scenario-roblox-expert (channels, review loop, toolkit, current-Roblox
traps).

## Stance (the expert delta)

1. **Budget for the low-end phone; label Studio numbers as Studio numbers.** McNeill's budget card
   targets a 2 GB phone: 500 draw calls, 500,000 triangles, 1.3 GB, 150,000 instances, 50 KB/s down
   (RDC 2024). Phones run CPU work about 4 times slower than a desktop. Studio memory "is incorrect
   in Studio, you need to test live" (McNeill). Studio runs the playtest Server and Client in one
   process, so server work shows in client frames [added, measured].
2. **Name the cause before the fix.** Label every per-frame system with `debug.profilebegin` and fix
   the longest lowest-level label (Roblox Learn, MicroProfiler). Studio's `execute_luau` reaches the
   Script Profiler, so an agent gets the same answer by code: `BasePart.CFrame [C]` and the scan
   label led the lab's server time (measured).
3. **Gate on frame consistency, compared per frame.** Fifty-nine 10 ms frames plus one 410 ms frame
   stutter at "60 fps" (Roblox Learn). Use the lead gate: p95 at most 1.2 times the budget, worst at
   most 2 times; healthy places read p95 17.2 to 17.4 ms at 60 fps. Compare script time per frame:
   per-frame work runs more often once a fix raises the frame rate [added, measured].
4. **Remove server work players never see.** "Never tween on the server" (Crusherfire). Resizing a
   welded server part re-replicates the whole assembly (McNeill and Lynn, RDC 2025). Anchoring idle
   zombies halved one game's server CPU (same talk). Anchoring is not enough when the server still
   moves the parts: anchored coins spun by the server sent 7.6 to 10 MB/s in Studio, and 12 KB/s
   once clients spun them (measured; `DataSendKbps` is in kilobytes per second).
5. **A leak is a rising floor, named by its owner.** Healthy memory is a sawtooth (Roblox Learn).
   Snapshot 3 or 4 times in the same state and trust only rows that keep rising (Crusherfire).
   Server leaks matter most, because a server outlives hundreds of players (Crusherfire). `Destroy`
   does not release a part's connections to other signals: each orb stayed in memory, unparented,
   held by its Heartbeat closure (measured).
6. **Replication is memory, bandwidth and join time.** Tags and attributes on every part replicate
   to every client: one game's crash rate rose from 3 to 4 percent to 45 percent (McNeill and Lynn).
   Each server-owned moving assembly costs about 1 KB/s, and a join replicates about 10,000
   instances per second (McNeill). Keep server-only data in Luau tables and heavy folders in
   ServerStorage; tune streaming instead of turning it off (Roblox Learn).
7. **Release is part of performance, and a person ships.** Handle `ServerRestartScheduled`, restart
   only outdated servers, and investigate a client crash rate above 2 to 3 percent after an update
   (docs). A rollback is restore, publish, restart: restoring alone publishes nothing (docs). Agents
   prepare and dry-run; the owner publishes.

## Establish first

- Symptom and side: low client frame rate, server lag (heartbeat under 60, rubber-banding for
  everyone), crashes or memory, join time, or bandwidth. One owner per symptom.
- Target devices: the lowest phone you support. Default: a 2 GB phone, 60 fps, budgets in
  [critique.md](references/critique.md).
- Live data: Performance dashboard numbers (crash rate, server memory by age, frame rate by device)
  if the game is live.
- Repro: a place or a scripted scenario that shows the problem in a playtest, with a debug spawner
  for load (N players, N NPCs, N items).
- Release state: unreleased, live with players, or mid-update; who may publish and restart (always a
  person).
- Defaults when unanswered: measure the Server and the Client, change one thing per playtest, no
  publish.

## Procedure

1. **Reproduce under load.** Goal: the slow case in a playtest, with numbers on both sides. How: a
   debug spawner driven by Workspace attributes (N players, N NPCs, N items; McNeill and Lynn), then
   `rbx_perf.measure(pt, 6)` on Server and Client at the same server `time()`
   ([P2](references/procedures.md)). GATE: baseline saved for both sides; the side that fails the
   frame gate is named.
2. **Audit statically.** Goal: costly patterns and counts before playtesting. How:
   `rbx_perf.audit_place(path)` in Lune; `PerfAudit.all(game)` in Edit (P1). GATE: every warn fixed
   or justified in one line; counts inside the Numbers table.
3. **Name the cause.** Goal: the function, label or asset that owns the cost. How:
   `rbx_perf.script_profile(s, side)` in the playtest; `MicroProf.capture` for labels in Edit;
   `SceneScan.all()` for triangles, instances and script memory (P3, P6). GATE: the top function or
   label is named with its ms per frame.
4. **Fix one thing per playtest.** Goal: a proven gain, nothing else changed. How: flip one
   attribute, measure at the same offset, `rbx_perf.compare(before, after)` with its 5 percent noise
   floor. Patterns in P4. GATE: the metric the fix touches improves past the noise floor; no other
   metric gets worse; the frame gate holds on the side that hurts.
5. **Soak for leaks.** Goal: memory that never comes down, with its owner. How: `PerfProbe.soak`,
   `HeapProf.diff` and `SceneScan` UnparentedInstances on the Server over 20 s or more, leak path on
   and off (P5). GATE: memory category growth and unparented instances stay flat; tracked objects
   stay bounded.
6. **Check scene, draws and streaming.** Goal: the worst view fits the phone budget. How: Client
   `Stats.SceneDrawcallCount` and `SceneTriangleCount`, the batching probe (P7), streaming radii in
   the project file (P8). GATE: draw calls, triangles and instances inside the Numbers table at the
   worst view.
7. **Hand the phone list to the owner.** Goal: device numbers Studio cannot give. How: the list in
   P9 and the GUI paths in [gui-paths.md](references/gui-paths.md). GATE: memory and frame rate from
   a real phone, or the report says "Studio only".
8. **Release.** Goal: an update players survive, with a way back. How: the restart handler (P10),
   saves from scenario-roblox-data, ShipCheck from scenario-roblox-tooling; the owner publishes and
   restarts outdated servers. GATE: handler tested in a playtest; the owner's go recorded; the agent
   never publishes.

## Numbers

| Value                        | Number                                                                                                 | Relative to                         |
| ---------------------------- | ------------------------------------------------------------------------------------------------------ | ----------------------------------- |
| Scene draw calls             | 500 or fewer, UI included                                                                              | low-end phone, worst view (McNeill) |
| Scene triangles              | 500,000 or fewer                                                                                       | same                                |
| Shadow draw calls            | up to 3 times the scene draws                                                                          | same                                |
| Client memory                | under 1.3 GB; ejections start past about 66 percent of 2 GB                                            | 2 GB phone, on device (McNeill)     |
| Instances                    | under 150,000; about 10,000 per second on join                                                         | join time (McNeill)                 |
| Replication down             | under 50 KB/s                                                                                          | per client (McNeill; Crusherfire)   |
| Server-owned moving assembly | about 1 KB/s each                                                                                      | McNeill                             |
| Phone CPU                    | about 4 times a desktop                                                                                | 10 ms desktop is about 40 ms        |
| Frame gate                   | p95 at most 1.2 x budget (20 ms), worst at most 2 x (33.3 ms); healthy places read p95 17.2 to 17.4 ms | 60 fps (lead gate)                  |
| Server memory                | 6.25 GiB plus 100 MiB per player; keep under half                                                      | docs                                |
| Client crash rate            | investigate above 2 to 3 percent                                                                       | docs                                |
| BulkMoveTo                   | 0.255 ms against 0.49 ms of per-part writes                                                            | Crusherfire's spinner               |
| Lab, all fixes               | Server script 12.0 to 0.36 ms per frame; server sends 6,526 to 11 KB/s; HUD instances 6,002 to 302     | Studio 0.743, desktop, one process  |

## Quality gates

Measurable:

- Frame gate on the side that hurts, from `PerfProbe.window(...).gate` or the lead `Stats.frames`.
- `rbx_perf.compare` rows past the noise floor for the metric each fix touches, with one result file
  per variant.
- `PerfAudit` 0 warn findings, or each one justified.
- Soak: memory category growth and unparented instances flat; tracked objects bounded.
- `SceneScan` and Client `Stats`: draw calls, triangles and instances inside the Numbers table.
- Every per-frame system carries a `debug.profilebegin` label; long-lived threads set
  `debug.setmemorycategory`.
- Restart handler connected in a playtest; P9 phone numbers reported by the owner or marked "Studio
  only".

Visual: a playtest capture through `rbx_review` of the worst view before and after
(`rbx_review.contact_sheet`), and the MicroProfiler or Script Profiler capture taken by hand when a
claim cites it ([gui-paths.md](references/gui-paths.md)). The full rubric is in
[critique.md](references/critique.md).

## Common mistakes

| Mistake                                                                            | Symptom                                      | Fix                                                                  |
| ---------------------------------------------------------------------------------- | -------------------------------------------- | -------------------------------------------------------------------- |
| Gating on fps or Studio memory                                                     | Numbers that phones never show               | Frame-time p95 and worst; the P9 phone list                          |
| Comparing ms per second after a fix                                                | Per-frame work looks worse once fps rises    | Compare ms per frame                                                 |
| Gating on `Stats.HeartbeatTime`, Client `DataReceiveKbps` or `FrameTime` in Studio | Swings of 8 to 100 ms; 0 KB/s; 323 ms frames | Heartbeat dt, Server `DataSendKbps`, physics counts, Script Profiler |
| Two changes in one playtest                                                        | No change can be credited                    | One attribute per run                                                |
| Windows taken at different times                                                   | Leaks make later runs heavier                | Wait for the same server `time()`                                    |
| Anchoring but still moving parts on the server                                     | MB/s of replication                          | Move cosmetics on clients                                            |
| `Destroy` without releasing outside connections                                    | Unparented parts and table entries climb     | Disconnect in `Destroying:Once`                                      |
| Reading `gcinfo()` from `execute_luau`                                             | About 0.9 MB: the injected chunk's heap      | `HeapProf` memory categories                                         |
| Server tweens or resizing welded parts                                             | Replication spikes                           | Client-side tweens and resizes                                       |
| Tags or attributes on every part                                                   | Memory and crash rate rise                   | Server data in Luau tables                                           |
| Reading render stats from a covered Studio window                                  | Counters frozen at one value                 | Put parts in view and check the counters move first                  |
| Grid cells keyed by `Vector2`                                                      | Every lookup misses                          | `Vector3` or number keys                                             |
| Publishing to test a fix                                                           | Players get an unproven build                | Owner publishes; Version History restore, publish, restart           |

## Handoffs

- Receives from scenario-roblox-environment: EnvAudit counts and per-model streaming modes
  (environment owns per-model modes; streaming settings are decided here).
- Receives from scenario-roblox-luau: Bench and Parallel results, native candidates and leak slopes.
- Receives from scenario-roblox-gameplay: NPC bench numbers; from scenario-roblox-vfx-audio:
  emitter, beam and flipbook counts; from scenario-roblox-networking: payload sizes and send rates.
- Delivers to scenario-roblox-luau: the leaking function or hot loop. Cleanup code (`Leak`, class
  template), native code and Actors live there.
- Delivers to scenario-roblox-tooling: the go for a release. ShipCheck, Saved versions, Open Cloud
  publishing and `:restartServers` automation live there; agents run dry runs only.
- Delivers to scenario-roblox-data: the restart plan, so `BindToClose` and session saves fit the 30
  s shutdown budget.
- Delivers to scenario-roblox-ui, scenario-roblox-assets and scenario-roblox-animation: UI draw
  calls, texture or mesh budgets and rig timers (`updateInvalidatedFastClusters`) that failed a
  gate.

## Current Roblox notes

- `ScriptProfilerService` and `HeapProfilerService` are PluginSecurity. Studio's `execute_luau`
  reaches both on the playtest Server and Client; a game Script gets "lacking capability Plugin"
  (measured, [P3](references/procedures.md)).
- `SceneAnalysisService` exposes the Scene Analysis window as six queries. It answered in Edit, on
  the playtest Server and on the Client, and a game Script can call it (measured).
- Draw calls and triangles are script-readable on the Client through `Stats.SceneDrawcallCount` and
  `SceneTriangleCount`. They froze when the Studio window stopped drawing 3D (measured).
- Streaming is on for new places. Its Workspace settings are NotScriptable for game scripts and
  absent from the type definitions. From `execute_luau` only `StreamingEnabled` reads and writes;
  the radii fail with "is not a valid member of Workspace" (measured). Set them in the Properties
  panel or the Rojo project.
- `RunService.PreRender` replaces `RenderStepped`. `Lighting.LightingStyle` replaces `Technology`
  (Future is Realistic plus PrioritizeLightingQuality). 4K textures are live since 2026-01-30.
- Publishing needs the Maturity and Compliance questionnaire, and the place publishing API cannot
  update SurfaceAppearance, unions, EditableImage, EditableMesh or BaseWrap content.
- `require("@rbx/LibMP")` exposes the MicroProfiler to `execute_luau` and the command bar (MCP skill
  `rbx-perf-profiling`). Edit snapshots hold full frames; playtest snapshots held 0 to 128 frames,
  fewer on heavy scenes (measured).

## References

- [references/expert-notes.md](references/expert-notes.md): principles and judgment by expert, with
  timestamps and live measurements.
- [references/procedures.md](references/procedures.md): full code for stages P1 to P10, each with
  its test id and live result.
- [references/critique.md](references/critique.md): pass and fail rubric and the budget gate table.
- [references/memory-and-crowds.md](references/memory-and-crowds.md): client memory composition,
  asset and batching audit (`PerfAudit.assets`), character and pet cost
  (`updateInvalidatedFastClusters` over 4 ms), crowds that streaming cannot help.
- [references/gui-paths.md](references/gui-paths.md): MicroProfiler, Developer Console, Scene
  Analysis, dashboard and release menus, with scripted substitutes.
- [references/sources.md](references/sources.md): every doc and video, with credentials and
  timestamps.
- [scripts/rbx_perf.py](scripts/rbx_perf.py): kit runner, offline audit, lab attributes, Server and
  Client windows, compare with a noise floor, profiler wrappers.
- [scripts/agentkit/performance/](scripts/agentkit/performance/): `PerfProbe`, `ScriptProf`,
  `MicroProf`, `HeapProf`, `SceneScan`, `PerfAudit`, `lune_perf_audit.luau`.


---
## Reference Module: `scenario-roblox-luau`

# Roblox Luau Engineering

Roblox Studio (October 2026 build) on macOS, driven through the scenario-roblox-expert toolkit.

Expert Luau here means code that stays correct under Deferred events and the task scheduler,
type-checks on both solvers, releases everything it creates, and earns each optimization with a
number measured on this build. Prove behavior in a playtest data model instead of reasoning from
Immediate-era habits.

unattended, proceed from tool schemas and flag the gap.

**REQUIRED BACKGROUND:** scenario-roblox-expert (channels, review loop, toolkit, current-Roblox
traps).

## Stance (the expert delta)

1. **`task.spawn` is not concurrency.** It runs the body up to its first yield before the caller
   continues (Crusherfire). Use `task.defer` for "after this step": a queue that keeps call order.
   `task.wait()` and `task.delay(0)` resume at the next Heartbeat: the same frame from
   PreSimulation, the next frame from Heartbeat (Crusherfire; measured 0.07 ms vs 16.4 ms).
2. **Write Deferred-safe code.** Handlers run at the next resumption point, never inside `:Fire()`
   or a property set (deferred events docs). Nested fires run in queue order, a listener connected
   inside a handler misses fires from the same step, and `Destroying` or `CharacterRemoving`
   handlers see `Parent` nil (Crusherfire; all measured). Read state inside the handler, use
   `:Once()`, and capture what cleanup needs before `Destroy`. Deferred alone cut one game's frame
   time from 6 to 8 ms to 4 to 5 ms (Drew Hamilton, RDC 2026).
3. **Yield only where it is legal and cheap.** Never yield in `__index` or other metamethods,
   `table.sort` comparators or `gsub` callbacks: "attempt to yield across metamethod/C-call
   boundary". Never yield in per-frame handlers: `task.wait(0.25)` in Heartbeat stacked 16 threads
   in 1 s [added, measured]. `pcall` is no fix: a failed `task.wait` under `pcall` left its thread
   registered with the scheduler [added, measured].
4. **Type for both solvers.** New modules start `--!strict`. Define methods as
   `function Class.name(self: Class, ...)`: colon methods let field typos through on both solvers
   [added, tested]. Prefer composition: typed metatable inheritance raises false errors on both.
   Narrow with `IsA` or `FindFirstChildOfClass` instead of `:: any`. Gate on the old and the new
   solver, because strict scripts follow `Workspace.UseNewLuauTypeSolver`, which scripts cannot
   read.
5. **Every object owns its cleanup.** `Destroy` is idempotent and disconnects every connection it
   made (Roblox Learn, OOP). Tables keyed by player are cleared on `PlayerRemoving`. Old characters
   are destroyed: at the Default setting a respawned character was unparented but kept its
   connections (measured). A leak is memory that never comes down; growth alone is not (Roblox
   Learn, memory leaks).
6. **Parallel Luau computes; serial code writes.** One Actor per independent unit, `require` before
   the parallel phase, writes after `task.synchronize()` (docs; Suphi Kaner; Stewiepfing). Each
   Actor is its own Luau VM, so module state is not shared. Read-modify-write on a SharedTable goes
   through `SharedTable.increment` or `update`: a plain `+= 1` from 8 Actors lost 79% of updates
   (measured).
7. **Native code and buffers only after measurement.** `--!native` wins on typed numeric code: 3.3x
   on a number loop, 4.9x on a typed `Vector3` loop, nothing when the `Vector3` parameter is untyped
   (measured; docs say annotate). Native everywhere costs startup and a global memory budget (Roblox
   Learn, native). Buffers pay past about 50 KB/s sustained (Crusherfire), with range checks because
   integer writes wrap silently.
8. **The injected chunk is not the game.** An `execute_luau` chunk on the Server has its own module
   cache: it saw `Counter.n = 0` where game Scripts saw 41 [added, measured]. Read game state
   through attributes or a BindableFunction hook.

## Establish first

- **Signal mode:** Workspace > SignalBehavior. Scripts cannot read it; check the Properties panel,
  the Rojo project file, or `rbx_luau.audit(place)`. `Default` means Immediate. A Rojo-built place
  without the property is Default.
- **Server Authority:** `Workspace.AuthorityMode = Server` forces Deferred and fixed-step
  simulation; game logic then belongs to scenario-roblox-gameplay.
- **Type setup:** `Workspace.LuauTypeCheckMode`, `UseNewLuauTypeSolver`, and whether a Rojo project
  gives a sourcemap.
- **Where code runs:** Server, Client, or under an Actor. Native code helps server scripts only.
- **Baseline numbers** before any optimization: ms per frame of the hot path, KB/s on the wire, heap
  slope per cycle.
- **PlayerCharacterDestroyBehavior** (Properties panel; not scriptable).
- Defaults when unknown: Deferred, `--!strict`, both solvers gated, no native, no Actors, no
  buffers.

## Procedure

1. **Audit what exists.** Goal: find scheduler, yield, deferred, parallel, native and leak mistakes
   before a playtest. How: offline `rbx_luau.audit("place.rbxl" or "src/", "warn")` (Lune); in
   Studio `rbx_luau.run(s, chunk, dm="Edit", kit=["LuauAudit"])` with `LuauAudit.tree(game)`; the
   toolkit's `Audit` covers legacy APIs. GATE: 0 error findings; every warn fixed or justified in
   one line.
2. **Fix the idioms.** Goal: current scheduler and event idioms. How: `task.*` only;
   `PreSimulation`, `PostSimulation`, `PreRender` instead of `Stepped` and `RenderStepped`;
   `:Once()`; yields out of frame handlers (busy flag, or one spawned worker loop); metamethods that
   never yield (precompute, or an explicit `get` that may yield). GATE: audit clean; behavior
   unchanged under Deferred (step 5).
3. **Type pass.** Goal: errors caught at edit time on both solvers. How: `--!strict`, a `Fields`
   type plus `typeof(setmetatable({} :: Fields, Class))`, dot-typed `self`, composition,
   `table.create(n, value)`; then
   `rbx_luau.typecheck(paths, sourcemap=rbx_luau.sourcemap(project))`. GATE: 0 errors in `old` and
   `new`.
4. **Ownership and cleanup.** Goal: nothing outlives its owner. How: the
   [class template](scripts/agentkit/luau/templates/Class.luau) (`Destroy` wired to `Destroying`);
   `PlayerRemoving` cleanup; character destruction. Prove it in a Server playtest with
   `Leak.retained(make, release, n)` and `Leak.sample(cycle, 20)` plus `Leak.slope`. GATE: `alive` 0
   after release; heap slope flat over 20 or more cycles; 0 connections left after `Destroy`.
5. **Probe behavior that depends on order.** Goal: facts from this place, not assumptions. How:
   `Probe.scheduler()`, `Probe.delayTiming()`, `Probe.signals()` through
   `rbx_luau.run(..., dm="Server")` and `dm="Client"` in one playtest
   ([procedures](references/procedures.md) P3). GATE: results recorded; no code depends on an order
   the probe shows Deferred changes.
6. **Optimize only with a number.** Goal: keep only measured wins. How:
   `Bench.run({plain=..., native=...}, 7)` in the Server data model (interleaved rounds, warm-up,
   median); `Parallel.workers` with 1 vs N Actors and a work module; `BufferCodec` size vs the table
   payload. GATE: native ratio 1.2 or more [added threshold], parallel speedup 1.5 or more [added
   threshold], buffers past the bandwidth gate; otherwise revert.
7. **Hand off with evidence.** Goal: a reviewer can trust the result without rerunning it. How:
   attach typecheck output, audit JSON, probe and bench results with build, data model and date; a
   playtest capture through `rbx_review` when the change is visible. GATE: every claim in the
   handoff has a number or a test name.

## Numbers

| Value                                | Measured or stated                                                 | Relative to                                      |
| ------------------------------------ | ------------------------------------------------------------------ | ------------------------------------------------ |
| `task.delay(0)` resume               | 0.07 ms from PreSimulation, 16.42 ms from Heartbeat                | Studio 0.743 Server, 60 Hz                       |
| Yielding Heartbeat handler           | 16 concurrent threads in 1 s                                       | `task.wait(0.25)` per call                       |
| Deferred frame-time gain             | 6 to 8 ms down to 4 to 5 ms                                        | one shipped game (RDC 2026)                      |
| Native speedup, numeric loop         | 3.3x                                                               | plain Luau, Server, n = 200,000                  |
| Native speedup, typed `Vector3` loop | 4.9x; untyped 0.96x                                                | same kernel without `--!native`                  |
| Native size limits                   | 64K instructions per block, 32K blocks per function, 1M per script | docs; plus a global cap                          |
| Parallel speedup                     | 7.6x (144.5 ms to 19.0 ms)                                         | 1 vs 8 Actors, 32 pure-compute jobs, 18-core Mac |
| SharedTable plain `+= 1`             | 127,107 of 160,000 updates lost                                    | `SharedTable.increment` lost 0                   |
| Buffer gate                          | about 50 KB/s sustained inbound                                    | Crusherfire                                      |
| Number over a remote                 | 9 bytes; Color3 13 vs 5 packed                                     | Crusherfire                                      |
| SharedTable keys                     | strings or integers 0 to 2^32 - 1                                  | SharedTable reference                            |
| Memory budget                        | about 6.25 GB server; about 2 GB phone with 700 MB used by the OS  | Roblox Learn, memory leaks                       |
| Re-entrancy limit                    | 10 (docs); a self-refiring handler reached 50 without error        | Deferred, BindableEvent                          |

## Quality gates

Measurable:

- `rbx_luau.typecheck`: 0 errors on both solvers, with the project sourcemap.
- `rbx_luau.audit`: 0 errors; warns resolved.
- Toolkit `Audit`: no legacy scheduler or deprecated API findings.
- `Leak.retained` alive 0 and a flat `Leak.slope` after every cleanup fix.
- Probe results for the place's signal mode recorded on Server and Client.
- Bench and Parallel ratios recorded before keeping native code or Actors.
- `BufferCodec` round trip exact (or within f32 precision) and refusals tested.

Visual (when behavior is visible): a playtest capture through `rbx_review` showing the object
moving, cleaned up, or the state you claim; for profiling claims, a MicroProfiler or Script Profiler
capture taken by hand ([GUI paths](references/gui-paths.md)).

## Common mistakes

| Mistake                                            | Symptom                                              | Fix                                        |
| -------------------------------------------------- | ---------------------------------------------------- | ------------------------------------------ |
| `wait()`, `spawn()`, `delay()`                     | Throttled, late resumes                              | `task.wait`, `task.spawn`, `task.delay`    |
| Logic after `:Fire()` that expects the handler ran | Stale state under Deferred                           | Act inside the handler, or `task.defer`    |
| `Destroying` handler reads `Parent`                | nil errors                                           | Capture before `Destroy`                   |
| `task.wait` in a Heartbeat handler                 | Thread pile-up, doubled work                         | Busy flag, or one worker loop              |
| Yield in `__index` or a sort comparator            | "attempt to yield across metamethod/C-call boundary" | Precompute; explicit getter                |
| `function C:m()` in strict code                    | Field typos pass                                     | `function C.m(self: C)`                    |
| `(x :: any).Child`                                 | Typos pass the checker                               | Narrow with `IsA`, `FindFirstChildOfClass` |
| Typed inheritance chain                            | "does not have key" on valid calls                   | Composition                                |
| `players[player] = ...` without `PlayerRemoving`   | Server memory climbs per join                        | Clear on `PlayerRemoving`                  |
| `ConnectParallel` outside an Actor                 | Error; handler never runs                            | Parent the script under an Actor           |
| `require` or Instance writes after `desynchronize` | "not safe to write in parallel"                      | Require first; write after `synchronize`   |
| `task.synchronize()` inside `pcall`                | Place crash in one run (cause not isolated)          | Keep phase switches out of `pcall`         |
| `--!native` on untyped `Vector3` code              | No speedup                                           | Annotate parameters                        |
| `buffer.writeu8(b, 0, 300)`                        | Stores 44                                            | Range-check, or `BufferCodec`              |
| `collectgarbage("collect")`                        | Error in Roblox                                      | `gcinfo()`                                 |

## Handoffs

- **From scenario-roblox-architecture:** module layout, cleanup library choice (Trove, Janitor,
  Maid), signal modules. This skill reviews the Luau inside them.
- **To scenario-roblox-networking:** `BufferCodec` schemas and measured payload sizes; remotes, rate
  limits and wire formats stay there.
- **To scenario-roblox-performance:** Bench and Parallel results, native candidates, leak slopes;
  frame budgets and profiling sessions stay there.
- **From and to scenario-roblox-gameplay:** fixed-step and Server Authority code; this skill
  supplies scheduler and Deferred rules.
- **From scenario-roblox-data:** session state keyed by player; this skill checks `PlayerRemoving`
  cleanup.
- **To scenario-roblox-tooling:** the type gate and `lune_luau_audit.luau` for CI.

## Current Roblox notes

- Deferred is the template default; `Default` still maps to Immediate; Server Authority forces
  Deferred. `SignalBehavior` is NotScriptable.
- New type solver: general release 2025-11-20 for nonstrict and nocheck; strict follows
  `UseNewLuauTypeSolver` (NotScriptable). The old solver stays through 2026.
- `wait`, `spawn`, `delay` are deprecated globals; `Stepped` and `RenderStepped` are superseded.
- Native code generation runs in server scripts; `debug.dumpcodesize()` works only from the Command
  Bar (Server view).
- `vector.create` returns a `Vector3` in Roblox; buffers serialize to JSON as
  `{"m":null,"t":"buffer","base64":...}`.
- `collectgarbage` accepts only `"count"` in Roblox scripts.

## References

- [references/expert-notes.md](references/expert-notes.md): principles by topic with sources,
  timestamps and live results.
- [references/procedures.md](references/procedures.md): P1 to P10 with full code, test paths and
  results.
- [references/critique.md](references/critique.md): self-review rubric.
- [references/gui-paths.md](references/gui-paths.md): Properties, profilers and Command Bar paths
  for the same work.
- [references/sources.md](references/sources.md): experts, docs and tools with URLs.
- [scripts/rbx_luau.py](scripts/rbx_luau.py): `typecheck` (both solvers), `sourcemap`, `audit`
  (Lune), `run` with kits.
- [scripts/agentkit/luau/LuauAudit.luau](scripts/agentkit/luau/LuauAudit.luau): static rules;
  [lune_luau_audit.luau](scripts/agentkit/luau/lune_luau_audit.luau) runs them offline.
- [scripts/agentkit/luau/Probe.luau](scripts/agentkit/luau/Probe.luau): scheduler, signal, yield and
  pile-up probes.
- [scripts/agentkit/luau/Leak.luau](scripts/agentkit/luau/Leak.luau): retention and heap-slope
  checks.
- [scripts/agentkit/luau/Bench.luau](scripts/agentkit/luau/Bench.luau): interleaved A/B timing.
- [scripts/agentkit/luau/Parallel.luau](scripts/agentkit/luau/Parallel.luau) with
  [templates/ParallelWorker.server.luau](scripts/agentkit/luau/templates/ParallelWorker.server.luau):
  Actor workers.
- [scripts/agentkit/luau/BufferCodec.luau](scripts/agentkit/luau/BufferCodec.luau): range-checked
  buffer schemas.
- [scripts/agentkit/luau/templates/Class.luau](scripts/agentkit/luau/templates/Class.luau): typed
  class with idempotent `Destroy`.


---
## Reference Module: `scenario-roblox-tooling`

# Roblox Tooling and Build Pipeline

Target line: Roblox Studio (October 2026 build) on macOS, driven through the scenario-roblox-expert
toolkit.

Expert level here means a repository that rebuilds every place from empty, a gate seen failing
before it is trusted, and one spec format for Lune and the engine. Only an approved release job
publishes.

unattended, proceed from tool schemas and flag the gap.

**REQUIRED BACKGROUND:** scenario-roblox-expert (channels, review loop, toolkit, current-Roblox
traps).

## Stance (the expert delta)

1. **Build the place from the repository.** Never publish a dev place edited by hand: a deleted
   object would ship silently (CJ_Oyer, Connect 2023, 00:42:51).
2. **The gate exists to fail.** Type and lint errors block the publish; that catches the typo class
   of bugs, "90 percent" in his words, not design bugs, so keep a playtest before big releases
   (CJ_Oyer 00:12:50 to 00:13:55). [added] Plant one fault per check and watch exactly that step
   turn red before trusting green.
3. **Only the pipeline publishes, all places together.** People and agents get repository access
   (CJ_Oyer 00:22:44). An old place reading a newer DataStore shape errors, so every place ships in
   one run (00:26:27). [added] Upload all places as Saved first, then promote all to Published.
4. **One sync tool per folder.** Script Sync suits code-only, Studio-centric teams; Rojo suits
   whole-project builds, Wally and CI (Distracted Games, 2026; Script Sync docs). Rojo can still run
   beside Script Sync as a sourcemap generator only (xlxnmAFmu6c 00:12:57).
5. **Packages are code you ship.** Wally packages can arrive mis-packaged, with no entry module;
   require the real entry (`lib`) or copy the module (xlxnmAFmu6c 00:01:44). ShipCheck
   `package-entry` fails on such a package.
6. **One spec format, two runtimes.** [added] A spec requires its subject by string
   (`require("./Damage")`), so the same file runs under `lune run` and in Studio or Open Cloud. Pure
   logic runs in Lune in milliseconds; engine facts run in the engine.
7. **Verify by code, not by eye.** The official setup video has the agent touch every synced folder,
   read `InstanceFileSyncService:GetStatus` and playtest before any commit (Roblox Learn, 2026,
   02:45 to 03:34). Script Sync can stop silently (SmartyRBX, 00:12:19): poll status.
8. **Typed Luau for agents.** roblox-ts loses Studio editing, Luau line numbers and fast API typings
   (Adam, Last Level Studios, 00:06:01); agents driving Studio through MCP stay on strict Luau.

## Establish first

- **Sync tool in use:** a `*.project.json` (Rojo) or Script Sync links
  (`InstanceFileSyncService:GetAllInstances()` not empty). Never add the second one on the same
  folder.
- **Who owns the map:** Rojo cannot live-sync Terrain, CSG or `MeshPart.MeshId`, so builders' work
  reaches the release as `.rbxmx` files in the project or as a base place merged with the code build
  (P15).
- **Who edits what:** builders in Team Create on a build experience; scripters in the repository,
  one owner per synced script, since two people syncing one script overwrite each other (Script Sync
  docs); only the release job holds the production key (P16).
- **Places of the experience:** universe id, place ids, start place. They go in `places.json`.
- **CI host and keys:** GitHub Actions by default. The user creates every key; an agent never
  creates, prints or stores one. One key per job, only its scopes (table below); for a group
  experience, keys on a dedicated account with a minimal group role; IP restriction off for
  GitHub-hosted runners, whose IPs change (API keys guide; CJ_Oyer 00:38:26).
- **A test universe** separate from production for engine tests [added]: Luau Execution DataStore
  calls hit real data.
- **Defaults when unstated:** the template below, `emitLegacyScripts: false`, client entry as a
  RunContext Client Script in `ReplicatedStorage.Client`, strict mode, tabs.

## Procedure

Full code, tests and results: [procedures.md](references/procedures.md). Runner script:
[rbx_tooling.py](scripts/rbx_tooling.py).

1. **Scaffold.** `python3 scripts/rbx_tooling.py scaffold <repo> --name <game>`, then
   `rokit install` and `wally install`. It copies the [template](scripts/template/) and the
   [TestRunner](scripts/agentkit/tooling/TestRunner.luau) and
   [ShipCheck](scripts/agentkit/tooling/ShipCheck.luau) modules into `tools/testkit/`. GATE:
   `rbx_tooling.py lint <repo>/default.project.json` reports no error (it also catches properties
   Rojo drops silently).
2. **Local gate.** `rbx_tooling.py gate <repo>` runs the CI steps in order: Wally,
   `rojo sourcemap --include-non-scripts`, luau-lsp twice, Selene, StyLua, Lune tests, ship build,
   ShipCheck. luau-lsp 1.70.1 runs the old solver unless given `--flag:LuauSolverV2=true`, while
   Studio uses the new one for nonstrict scripts, so the gate runs both (P2). GATE: every step exits
   0, then each planted fault (type, solver-only, lint, format, failing spec, test in release) fails
   exactly its steps. The gate needs this skill's scaffold (`tools/`, `ship.project.json`); in
   another repository, gate with the lead's `rbx_check` and `lint_project`.
3. **Engine tests in Studio.** Build a dev place and open it once with `rbx_env.open_place` inside
   `rbx_env.place_slot()` (binding: the lead's procedures). Then `rbx_tooling.check_target(s)`
   checks through `list_roblox_studios` that one window is bound and holds a test place (P18);
   allowlist the Studio MCP tools first, or each call stalls on a prompt (coding harness tutorial).
   Run the CI one-liner through `rbx_run.run` in Edit, then on the Server in a `Playtest`:
   ```luau
   return require(game:GetService("ServerStorage").TestKit.EngineTests)()
   ```
   GATE: `failed == 0` and `total > 0`. A spec that fails to load counts as a failure.
4. **Client placement probe.** Before trusting a layout, count client script runs in a playtest
   (P7). GATE: each entry runs once per player.
5. **Sync health** (Script Sync teams).
   `rbx_tooling.run_kit(studio, "return SyncCheck.run(game)", kit=["SyncCheck"])` with
   [SyncCheck](scripts/agentkit/tooling/SyncCheck.luau), and `rbx_tooling.lint_scriptsync(folder)`
   on disk. GATE: no error findings; every root reads SyncedAsRoot.
6. **CI.** Commit [ci.yml](scripts/template/.github/workflows/ci.yml): a `static` job with no
   secrets on every pull request, and an `engine` job for pushes and same-repository pull requests.
   The engine job checks its key and scopes (`tools/check_key.luau --require-scope ...`), uploads
   the dev build as a Saved version of a test place, and runs the one-liner through Open Cloud Luau
   Execution (`tools/cloud_luau.luau --expect-tests`).
   - A place accepts 10 unfinished tasks, then HTTP 429 (Open Cloud reference): engine jobs share
     one concurrency group and `cloud_luau` retries 429 with backoff. GATE:
     `rbx_tooling.check_workflow` ok and actionlint 0; the first pull request is green, and a
     planted fault turns it red.
7. **Release.** [publish.yml](scripts/template/.github/workflows/publish.yml) runs on a tag or by
   hand in the protected `production` environment: key check, `tools/place_versions.luau` (newest
   Version History number of each builders' place), ship build,
   `tools/merge_place.luau --manifest places.json --live-versions ...` (each base place plus the
   code, then ShipCheck), then `tools/publish.luau --manifest places.json --published`. P10 quotes
   the whole job.
   - Builders hand over with **File** > **Save to File** into `assets/<place>.rbxl` and record that
     save's Version History number as `baseVersion` (P15). An outdated copy silently ships the old
     map, so the merge refuses a `baseVersion` older than the newest version.
   - The place publishing API does not update PartOperation (CSG), SurfaceAppearance, EditableImage,
     EditableMesh or BaseWrap content (place publishing guide): `merge_place` exits 2 on them and
     keeps the merged file for a person to publish from Studio.
   - Restarting outdated servers (`tools/restart_servers.luau`, Open Cloud `:restartServers`) runs
     only when a manual run sets `restart_servers`. GATE: merge exit 0 with `freshness` checked and
     `dropped` and `baseScripts` reviewed; Saved versions exist for every place before any Published
     upload. Agents run phase 1 or `--dry-run` only, and never restart servers.
8. **Studio command line on a CI Mac.** Use the lead's wrapper `rbx_run.run_headless(place, code)`:
   it refuses while any Studio runs and parses a result marker (no live run yet).
   `RobloxStudio --task RunScript` itself (4 runs here, 6.0 s each) exits 0 even on a runtime error
   and, on macOS, took over the open Studio and closed its window (P12). GATE: the parsed marker,
   never RunScript's exit code.

API keys, one per job; scope strings from the Open Cloud reference; each job's
`check_key --require-scope` list matches its row (P13):

| Job                              | Scopes                                                                                                                              |
| -------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| ci.yml `static`                  | no key                                                                                                                              |
| ci.yml `engine`, test experience | `universe-places:write` (Saved upload of the test place) and `universe.place.luau-execution-session:write` (Luau Execution)         |
| publish.yml, production          | `universe-places:write`; `universe:write` to restart servers; `universe.place:read` (builders' experience) for the stale base check |
| `check_key` (introspect)         | none extra                                                                                                                          |

Where each check runs. The Studio column needs Studio's MCP server on: toggle in the lead's
[gui-paths.md](../scenario-roblox-expert/references/gui-paths.md).

| Check                                | Lune or CLI (CI)         | Studio through MCP        | Open Cloud                                |
| ------------------------------------ | ------------------------ | ------------------------- | ----------------------------------------- |
| Types, lint, format                  | yes                      | no                        | no                                        |
| Pure specs                           | yes, milliseconds        | yes                       | yes                                       |
| Engine specs                         | no                       | Edit, Server, Client      | yes, no physics, place scripts do not run |
| Release tree audit, base place merge | ShipCheck, `merge_place` | ShipCheck on `game`       | no                                        |
| Playtest, input, captures            | no                       | yes                       | no                                        |
| Sync status                          | disk lint only           | `InstanceFileSyncService` | no                                        |

## Numbers

Every pinned tool is installed on the macOS test machine; the offline suite checks each `--version`.

| Value                                                                                                              | Relative to                                      | Source                           |
| ------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------ | -------------------------------- |
| Rojo 7.7.1, Wally 0.3.2, Rokit 1.2.0, Lune 0.11.0, Selene 0.32.0, StyLua 2.6.0, luau-lsp 1.70.1, actionlint 1.7.12 | pins in `rokit.toml` (actionlint unpinned)       | installed, versions checked, run |
| Gate 1.9 s: old solver 1.2 s, new solver 0.7 s                                                                     | template project, this Mac                       | tested                           |
| EngineTests 0.07 s in Edit; first `open_place` 19.7 s                                                              | 5 tests, 2 files                                 | Studio 0.743                     |
| 10,000 scripts per root, 128 roots                                                                                 | Script Sync limits                               | docs                             |
| 5 creates, 200 gets, 45 log reads per minute                                                                       | Luau Execution, per key owner                    | OpenAPI                          |
| 10 unfinished tasks per place (11th create: HTTP 429), 5 min default timeout                                       | Luau Execution                                   | OpenAPI                          |
| 4 MB script, 4 MB results, 450 KB logs, 24 h retention                                                             | Luau Execution                                   | OpenAPI                          |
| 60 days unused                                                                                                     | API key auto-expiry, even without an expiry date | API keys guide                   |

## Quality gates

Measurable:

- Gate report ok, plus the red proofs (P2).
- Lune: `tests: N passed, 0 failed` with N above 0; engine: the same counts from EngineTests.
- ShipCheck on the ship build: no findings; dev build: `dev-container` and `test-code` only.
- `check_workflow` ok on both workflows; no `secrets.` inside a `run:` line.
- SyncCheck ok; P7 probe counts 1 per entry.

Visual: none for the pipeline. Script Sync conflict dialogs and the Rojo Connect prompt are GUI
modals `screen_capture` misses: ask the user ([gui-paths.md](references/gui-paths.md)). Score with
[critique.md](references/critique.md).

## Common mistakes

| Mistake                                                            | Symptom                                                              | Fix                                                                                           |
| ------------------------------------------------------------------ | -------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| Selene without `std = "roblox"`                                    | parse errors on types, panic on string interpolation                 | add it to `selene.toml`                                                                       |
| One Selene warning                                                 | exit 1                                                               | relax that rule's option in `selene.toml` or allow one line; no `--allow-warnings` in CI (P2) |
| luau-lsp without a sourcemap                                       | `Key 'Shared' not found in external type 'ReplicatedStorage'`        | `rojo sourcemap` then `--sourcemap`                                                           |
| Scripts-only sourcemap, new solver                                 | `Key 'Remotes' not found in external type 'Folder'`                  | `rojo sourcemap --include-non-scripts`                                                        |
| Type check on the old solver only                                  | instance-path typos pass CI                                          | second pass with `--flag:LuauSolverV2=true`                                                   |
| Rojo build uploaded alone                                          | the live game loses its map                                          | merge the base place or map `.rbxmx` files (P15)                                              |
| `$path` on a service                                               | live sync deletes Studio-made RemoteEvents and parts                 | map a child folder, or `$ignoreUnknownInstances: true`                                        |
| `"Position"` or `"Orientation"` in `$properties` or `*.model.json` | `rojo build` exits 0, the part sits at the origin with no rotation   | 12-number `"CFrame": [x, y, z, 1, 0, 0, 0, 1, 0, 0, 0, 1]`                                    |
| `.local.luau` in a Rojo project                                    | a ModuleScript named `X.local`, no error                             | Rojo suffixes only: `.server`, `.client`, `.plugin`                                           |
| Rojo default `emitLegacyScripts`                                   | `.client.luau` in ReplicatedStorage is a LocalScript that never runs | `"emitLegacyScripts": false`                                                                  |
| RunContext Client Script in StarterPlayerScripts                   | runs twice per player, engine warning                                | LocalScript there, or move it to ReplicatedStorage                                            |
| Two init files in one folder                                       | one wins silently                                                    | one init per folder                                                                           |
| `MeshId` or `HttpEnabled` changed under `rojo serve`               | Studio keeps the old value                                           | rebuild and reopen (P17)                                                                      |
| `StarterPlayerScripts` key outside StarterPlayer                   | builds as a Folder                                                   | lint `key-class` (P17)                                                                        |
| Empty `init.meta.json`                                             | `rojo build` exit 1, "File contains no JSON value"                   | write valid JSON                                                                              |
| No Packages globs                                                  | a `wally` ModuleScript and package tests ship                        | `globIgnorePaths` from the template                                                           |
| Secret inline in `run:`                                            | key in logs, shell injection                                         | pass it through `env:`                                                                        |
| Engine job on fork pull requests                                   | red job, no secrets                                                  | guard with `head.repo.full_name`                                                              |
| Key unused for 60 days                                             | 401 mid-release                                                      | `tools/check_key.luau` first; re-enable or edit the key                                       |
| Engine key with the Luau Execution scope only                      | the job fails at the Saved upload, before any test                   | add `universe-places:write` (P13)                                                             |
| Base place saved before builders' last edits                       | the release ships the old map, no error                              | `baseVersion` plus `--live-versions` (P15)                                                    |
| Script Sync stopped after reopening                                | disk edits never reach Studio                                        | poll `GetStatus`, then Resume sync                                                            |

## Handoffs

- **scenario-roblox-expert:** channels, `rbx_run.run_headless`, places and slots. Tooling never
  reimplements them.
- **scenario-roblox-architecture:** folder layout and RunContext choices; tooling maps them into
  project files and probes them (P7).
- **scenario-roblox-luau:** fixes the findings of both solvers; strict mode is set in `.luaurc`.
- **scenario-roblox-networking:** exploit and validation specs run as engine tests in CI.
- **scenario-roblox-data:** DataStore specs, on a test universe only.
- **scenario-roblox-assets:** content the publish API cannot update (step 7) sends that release
  through Studio.
- **scenario-roblox-performance:** receives the ShipCheck report and Saved version numbers, and owns
  publishing, updates and shutdowns.

## Current Roblox notes

- Studio has a built-in MCP server and Open Cloud has Luau Execution: the 2023 claim "no Roblox
  runtime in CI" is outdated.
- Rokit replaces Aftman and Foreman; TestEZ and run-in-roblox are 2023 tools.
- IP restriction on keys is optional now; the `0.0.0.0` and runner-IP workarounds in older videos
  are obsolete.

## References

- [expert-notes.md](references/expert-notes.md): principles by expert, with timestamps.
- [procedures.md](references/procedures.md): P1 to P18 with full code, test names and results.
- [critique.md](references/critique.md): rubric and report format.
- [gui-paths.md](references/gui-paths.md): Team Create, Script Sync, Rojo, API keys, plugins,
  version history.
- [sources.md](references/sources.md): videos, docs and tool pages.
- [scripts/rbx_tooling.py](scripts/rbx_tooling.py): scaffold, lint, gate, ship check, workflow
  check, `run_kit`.
- [scripts/agentkit/tooling/](scripts/agentkit/tooling/): TestRunner, ShipCheck, SyncCheck.
- [scripts/template/](scripts/template/): the team project, including
  [tools/test.luau](scripts/template/tools/test.luau),
  [tools/cloud_luau.luau](scripts/template/tools/cloud_luau.luau),
  [tools/publish.luau](scripts/template/tools/publish.luau),
  [tools/merge_place.luau](scripts/template/tools/merge_place.luau),
  [tools/check_key.luau](scripts/template/tools/check_key.luau),
  [tools/place_versions.luau](scripts/template/tools/place_versions.luau),
  [tools/restart_servers.luau](scripts/template/tools/restart_servers.luau) and
  [tools/testkit/EngineTests.luau](scripts/template/tools/testkit/EngineTests.luau).


---
## Reference Module: `scenario-roblox-expert`

# Roblox expert (technical director and agent protocol)

Target: Roblox Studio (October 2026 build) on macOS, driven through the scenario-roblox-expert
toolkit.

Expert Roblox work is a loop run against evidence: set the budget, build one stage, measure it, look
at it, fix it, advance. An agent without a mouse gets there through Studio's built-in MCP server,
offline checks and text files, passing only on a parsed result and never on one signal alone. This
skill is that protocol, the shared toolkit every scenario-roblox-* skill calls
([`scripts/`](scripts/)), and the map of the team. If a sibling skill named here is missing from

the gap.

**Status (2026-10-18):** the toolkit ran live in Studio 0.743, 36 live tests and 16 offline tests,
all pass ([`references/procedures.md`](references/procedures.md)). `run_headless` is live run
pending: it needs a machine with no interactive Studio.

## Stance (the expert delta)

1. **Pass on a parsed result, never on tool text.** `execute_luau` returns only the first return
   value, and prints go to the Output log (observed). [`rbx_run.run`](scripts/rbx_run.py) returns
   `ok`, `result`, `error`, `output` with your chunk's line numbers. "Audit the results" of anything
   an agent made over the MCP (Roblox IAS Q&A, KnFJl6z5UN0 [00:21:23]).
2. **One place per agent, opened once, never closed by an agent.** Never run code in a window you
   did not open; the server asks you to confirm with the user before modifying their game. A SIGTERM
   to a place hung its window and hid every Studio from the server (observed). Closing places
   belongs to the orchestrator, with the user's agreement.
3. **Frame time against a budget, on the target.** Consistent frame time beats average FPS (Andrew,
   XLCZfGEm9tU [00:02:12]). Triage: works, real device, frame rate, Stats, then MicroProfiler
   (McNeill, rwLEnBtXr30 [00:29:19]). Studio memory "is incorrect" (McNeill, cWDNVvOh4o0
   [00:28:25]): it read 3,800 MB in a small playtest here.
4. **Look AND check.** Every visual change gets captures from fixed cameras,
   [`image_checks`](scripts/rbx_review.py), a before and after `compare`, and a contact sheet you
   open. Feel cannot be automated (RDC 2026, vumAuOqSmNA [00:29:36]); AI "doesn't automatically have
   taste" (SmartyRBX, da-wHJpNhBo [00:07:35]).
5. **Small steps, red before green.** One feature per prompt (SmartyRBX, 0ENeVVC9QT0 [00:10:26]).
   Follow a working answer with a security review, and test death and respawn (SimTek, -0H6JRtrA2Y
   [00:03:53, 00:06:42]). Write the `Spec` test first and watch it fail.
6. **Text files, Git, and a gate before Studio.** A CI gate on type and lint errors catches "90
   percent of what breaks a game" (CJ_Oyer, gapG2tH-etI [00:12:50]); Git is the safety net (Roblox
   Learn, v8r1d80DxOY [00:00:45]). Gate with [`rbx_check`](scripts/rbx_check.py) (luau-lsp with
   Roblox definitions), not bare `luau-analyze`.
7. **Know what persists.** An Edit change lives in the open session until someone saves, and no MCP
   tool saves; Server writes vanish when play stops (L24, L25). A Rojo reconnect deletes Studio-only
   instances without `$ignoreUnknownInstances` (Distracted Games, Zhl_NAPMztY [00:44:28]).
8. **Be honest about GUI-only tools.** The Animation Editor, terrain brushes, Avatar Setup, the
   Accessory Fitting Tool, Creator Hub dashboards and publishing are GUI steps. Give the substitute
   (`Terrain:WriteVoxels`, `KeyframeSequenceProvider:RegisterKeyframeSequence`,
   `AvatarCreationService:ValidateUGCAccessoryAsync`) or the GUI path
   ([`references/gui-paths.md`](references/gui-paths.md)). Never publish, upload or spend Robux
   without the user's go.

## Channels

| Channel                                         | Use for                                                     | Cost (measured)                   | Rules                                                   |
| ----------------------------------------------- | ----------------------------------------------------------- | --------------------------------- | ------------------------------------------------------- |
| **Studio MCP, Edit** (`rbx_run.run`)            | build, audit, inspect, edit scripts                         | 67 ms per call; first open 18.3 s | your own place; chunks yield every 1,000 items          |
| **Playtest** (`rbx_play.Playtest`)              | Server and Client code, keys, walking, mouse, play captures | ready in 4.2 s                    | one server, one client; stops even after an exception   |
| **Offline** (`rbx_check`, Lune, `lune_audit`)   | gate before Studio, CI, pure-logic tests                    | seconds                           | Lune has no physics, no network                         |
| **Files** (Rojo, Script Sync)                   | durable code in Git                                         | `rojo build` 0.04 s               | never rebuild a `.rbxl` that Studio holds open          |
| **Headless RunScript** (`rbx_run.run_headless`) | CI with no interactive Studio                               | about 6 s per run                 | refuses while any Studio runs                           |
| **Open Cloud Luau Execution**                   | CI assertions on a published place                          | 5 tasks per minute                | API key and the user's go; no physics, nothing persists |

Concurrency: at most `RBX_MAX` (default 3) agents hold a place through
[`rbx_env.place_slot()`](scripts/rbx_env.py). Each place is its own Studio process of about 2.9 GB,
and every window renders all the time. `open_place` waits while `RBX_MAX_PLACES` (default 4) place
windows are open machine-wide, GPU use or GPU memory is above 85%, or RAM is above 75%. Close a
place as soon as its run ends. Several `StudioMCP` proxies share one port, so `Studio.call` retries
for 45 s while the host proxy changes.

## Establish first

Ask once, then run:

- target devices and the lowest one (default: phone, 60 fps, 16.67 ms);
- players per server and genre;
- Rojo, Script Sync or Studio-only;
- whether Server Authority or streaming is wanted (`StreamingEnabled` is on in new places);
- which place is the agent's own, and the deliverable.

Then `rbx_env.doctor()` and an `Audit.all(game)` of the starting place. Write the budget, sync tool,
data model plan and owners into the plan.

## The expert loop

1. **Brief in numbers.** Budgets per device, players, memory, art style. GATE: every later check has
   a number.
2. **Place.** `new_place` then `open_place` inside `place_slot`, once. GATE: `open_places()` lists
   it; `Audit` tally has no error.
   - `new_place` overwrites `<dir>/default.project.json`: `dir` is a new folder of your own, never
     the user's project.
   - Existing game: ask the user to save first, since edits in their open window are not on disk.
     Merge a copy of the saved place with the code build (scenario-roblox-tooling P15,
     `merge_place`, any repository) and open the merge, never the user's file.
   - Edit a worktree or copy of their sources: their `rojo serve` syncs `src/` into their window.
3. **Baseline.** `Audit`, `Spec` tests that fail first, captures from fixed cameras, `Stats.frames`
   in a playtest. GATE: numbers recorded, sheet opened.
4. **Build one stage** with idempotent chunks or files; route domain work to its owner (below).
   Adding instances to the open place: procedures.md P2.
5. **Measure.** `rbx_check` 0 errors, `Spec` all green, `Audit` clean, `Stats.frames` on Server and
   Client within the frame gate: p95 at most 1.2 x the frame budget (20 ms at 60 fps) and worst at
   most 2 x (33.3 ms). Heartbeat steps jitter around the vsync interval, so a healthy 60 fps place
   reads p95 17.2 to 17.4 ms and a bare 16.67 ms gate fails it; a dropped frame reads about 33 ms.
6. **Look AND check.** Same cameras, `image_checks` ok, `compare` changed where it should, contact
   sheet opened, judged with the owner's critique.
7. **Fix before advancing,** one change at a time.
8. **Deliver with evidence:** Verified (what ran, result file, numbers, frames) and Assumed (not
   run). List what a human must still play for feel.

## Toolkit ([`scripts/`](scripts/), the contract for every scenario-roblox-* skill)

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1].parent / "scenario-roblox-expert" / "scripts"))
```

| Module                            | Main calls                                                                                                                                                                  | Returns                                                            |
| --------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ |
| `rbx_env`                         | `doctor()`, `new_place(dir, name, template, src)`, `open_place(path)`, `open_places()`, `place_slot()`, `machine_load()`, `wait_for_gpu()`                                  | dict; `Path`; bound `Studio`; `[{id, name}]`; slot index; percents |
| [`rbx_mcp`](scripts/rbx_mcp.py)   | `Studio(place=...)`: `.call(tool, args)`, `.luau(code, dm)`, `.capture(png, extra)`, `.studios()`, `.tools()`                                                               | MCP result dict; text; `Path`                                      |
| `rbx_run`                         | `run(studio, code, dm="Edit", kit=[...])`, `run_headless(place, code, kit)`                                                                                                 | `{ok, result, error, output}`                                      |
| [`rbx_play`](scripts/rbx_play.py) | `Playtest(studio)`: `.server(code, kit)`, `.client(code, kit)`, `.wait_for`, `.press(key, hold)`, `.walk_to([x, y, z])`, `.keys`, `.mouse`, `.console`, `.capture`, `.mode` | `rbx_run` dicts; tool text                                         |
| `rbx_check`                       | `check(paths, code, sourcemap, selene, stylua, solver="both")`                                                                                                              | `{ok, errors, warnings, tools}`, findings tagged old or new solver |
| `rbx_review`                      | `image_checks(png)`, `compare(a, b)`, `contact_sheet(pngs, out)`                                                                                                            | flags and `ok`; `changed_fraction`; path                           |
| [AgentKit](scripts/agentkit/)     | `Audit.all(game)`, `Stats.snapshot()`, `Stats.frames(s)`, `Stats.diff`, `Spec.new()`                                                                                        | findings and tally; numbers; `{passed, failed, total}`             |

Full signatures, return shapes and tool arguments:
[`references/procedures.md`](references/procedures.md) section 1. Domain code goes in each sibling's
`scripts/rbx_<domain>.py` and `scripts/agentkit/<domain>/`. `rbx_env.close_place` is
orchestrator-only and refuses by default.

## Numbers

| Value                    | Relative to                                           | Source                |
| ------------------------ | ----------------------------------------------------- | --------------------- |
| 16.67 / 33.33 ms         | frame at 60 / 30 fps                                  | Andrew [00:02:12]     |
| 67 ms                    | one `execute_luau` round trip, Edit                   | observed, L9          |
| 4.2 s / 18.3 s           | playtest ready / first `open_place`                   | observed, L13, L3     |
| 60 fps, p95 17.5 ms      | empty test place, Server and Client in Studio         | observed, L16, L17    |
| p95 20 ms, worst 33.3 ms | frame gate at 60 fps (1.2 x and 2 x the budget)       | derived from L16, L17 |
| 1.3 GB                   | client memory target on a 2 GB phone                  | McNeill [00:27:53]    |
| about 1,000              | items per chunk before a `task.wait()`                | tool description      |
| 20,000 / 4,000           | triangles per MeshPart / per accessory                | specifications pages  |
| 4096 px                  | max texture side in places (accessories 2048)         | devforum 4316229      |
| 500 per s, 1,000 bytes   | client remote requests; UnreliableRemoteEvent payload | RemoteEvent reference |

## Quality gates

- **Measurable:** `rbx_check` 0 errors; `Spec` `failed == 0` and `total > 0`, after one red run;
  `Audit` `tally.error == 0` and deprecated APIs gone; `Stats.frames` p95 and worst within budget;
  console free of errors after a playtest; `get_studio_state` back in Edit.
- **Visual:** every capture passes `image_checks`; before and after from the same cameras; a contact
  sheet of at most 1,600 px opened and judged.

## Common mistakes

| Mistake                             | Symptom                                      | Fix                                         |
| ----------------------------------- | -------------------------------------------- | ------------------------------------------- |
| no `studio_id`, or the wrong window | edits land in the user's game                | `Studio(place=...)` binds by exact name     |
| trusting tool text or exit codes    | prints missing; RunScript exits 0 on errors  | `rbx_run` payload                           |
| playtest never stopped              | Edit data model "not available in Play mode" | `with Playtest(s)`; check `mode()`          |
| `"Position"` in a Rojo project      | part at the origin, build exit 0             | `CFrame` (12 numbers); `new_place` converts |
| `script_grep` with `[` or `(`       | "No matches found"                           | escape with `%`                             |
| long chunk without yields           | Studio frozen, MCP drops                     | batches of 1,000 with `task.wait()`         |
| gating on Studio memory or FPS      | numbers do not match devices                 | `Stats.frames` p95; device tests            |
| claiming multi-client tests         | one MCP playtest is one client               | `StudioTestService` (not yet run here)      |
| GUI scripting or SIGTERM to Studio  | hung windows, server lists nothing           | ask the user; never signal                  |

## Routing and handoffs

| Skill                        | Route here when the brief mentions                                                                            |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------- |
| scenario-roblox-architecture | project layout, client and server split, RunContext, services, ModuleScripts, frameworks, Attributes and tags |
| scenario-roblox-luau         | task library, deferred events, types, OOP, buffers, native code, Parallel Luau, memory leaks in code          |
| scenario-roblox-networking   | remotes, "exploiters", "remote spam", validation, rate limits, network ownership, Server Authority            |
| scenario-roblox-data         | "data not saving", DataStores, ProfileStore, migration, MemoryStore, MessagingService, teleports              |
| scenario-roblox-environment  | building, terrain, materials, MaterialVariant, lighting, Atmosphere, sky, graybox, per-model streaming        |
| scenario-roblox-vfx-audio    | particles, beams, trails, flipbooks, hit effects, Audio API, sounds, music                                    |
| scenario-roblox-ui           | HUD, menus, "UI scales wrong on phone", gamepad, Input Action System, localization                            |
| scenario-roblox-animation    | Animator, tracks, rigs, Blender animation import, IK, faces, character controllers                            |
| scenario-roblox-gameplay     | combat, hitboxes, raycasts, projectiles, "NPC pathfinding stuck", game loops, vehicles                        |
| scenario-roblox-monetization | passes, Developer Products, ProcessReceipt, subscriptions, ads, analytics, live ops                           |
| scenario-roblox-assets       | "import from Blender", meshes, textures, SurfaceAppearance, "mesh fails validation", UGC                      |
| scenario-roblox-tooling      | Rojo, Wally, Rokit, Selene, StyLua, Lune, CI, Open Cloud, plugins, Script Sync                                |
| scenario-roblox-performance  | "my game lags", MicroProfiler, memory, streaming settings, mobile, publishing                                 |

Split items have one owner, which names the second skill in its packet:

- streaming: settings to performance, per-model modes to environment;
- hit validation: the rule to networking, the casts to gameplay;
- ProcessReceipt: the contract to monetization, persistence to data;
- AI meshes: intake to assets, placement to environment, reuse budgets to performance;
- Server Authority: enabling to networking, `BindToSimulation` logic to gameplay;
- memory leaks: diagnosis to performance, cleanup code to luau.

Every handoff packet carries: place path and window, channel, the brief in numbers, toolkit calls,
evidence paths (results JSON, Audit tally, Spec totals, Stats, contact sheet), Verified, Assumed,
open issues, and a fence. The receiver reproduces one piece of evidence before building on it.

## Scenario assets into Roblox

| Asset                              | Generated with            | Lands in                                                                                  |
| ---------------------------------- | ------------------------- | ----------------------------------------------------------------------------------------- |
| meshes, props, characters          | local Blender               | scenario-roblox-assets (import, 20,000 triangles), then environment                       |
| PBR maps, tileable materials       | scenario-textures         | scenario-roblox-assets (SurfaceAppearance), scenario-roblox-environment (MaterialVariant) |
| skyboxes                           | scenario-skyboxes         | scenario-roblox-environment (Sky, six faces)                                              |
| music, SFX, ambience, voice        | scenario-audio            | scenario-roblox-vfx-audio (under 20 MB, 7 minutes, 48 kHz)                                |
| icons, item art, UI pieces, decals | scenario-game-assets      | scenario-roblox-ui, scenario-roblox-environment                                           |
| flipbook frames                    | scenario-sprite-animation | scenario-roblox-vfx-audio (2x2, 4x4 or 8x8 grids)                                         |

Check each asset before import (scenario-quality-gate) and after, in a capture judged by the
receiver. Getting any file into a shipped game uploads it to Roblox, so it needs the user's go.

## Traps

Read [`references/traps.md`](references/traps.md) before the first job: the 2026 API renames and
replacements, the Studio MCP tool facts (`is_start`, `capture_id`, `datamodel_type` "Client", lost
replies), process hazards, Rojo and Script Sync traps, and live corrections to the version deltas.

## References

- [`references/procedures.md`](references/procedures.md): the toolkit API in full, chunk rules, and
  each procedure with its tests and results.
- [`references/traps.md`](references/traps.md): current-Roblox traps, MCP and file pipeline traps,
  live corrections.
- [`references/expert-notes.md`](references/expert-notes.md): expert claims by source with
  timestamps.
- [`references/critique.md`](references/critique.md): the rubric for judging an agent's Roblox work
  and a handoff.
- [`references/gui-paths.md`](references/gui-paths.md): Studio menus for the same tasks, and the
  GUI-only steps.
- [`references/sources.md`](references/sources.md): every source with credentials, URLs and best
  timestamps.


---
## Reference Module: `blender-game-optimization`

# Game Optimization

The execution model is in `blender-core`. Always re-run `blender-asset-qa` after optimizing.

## Procedure
1. **Measure**: `scripts/mesh_stats.py -- --objects ... --budget mobile|roblox|web|vr|console|pc`. It returns tris, estimated draw calls, materials, texture VRAM, bones, and the over-budget items.
2. **Clean**: `make_lods.py --cleanup` (merge by distance 0.1 mm, dissolve degenerate, delete loose). Remove hidden faces: back-to-back faces and faces under other parts (`qa_check` → `back_to_back`, plus manual xray).
3. **Reduce in this order** (cheapest visual loss first): hidden/interior geometry → unnecessary edge loops on flat areas (Limited Dissolve 1–5°) → over-segmented cylinders → Decimate → bake detail to normals (`blender-texture-baking`).
4. **Materials**: merge to 1–2 per asset (atlas / trim sheet / shared tiling material). Each material slot per mesh is roughly one draw call.
5. **LODs**: `scripts/make_lods.py -- --objects SM_X --rename` creates `_LOD1.._LOD3` at 50/25/12.5%. Check every LOD silhouette with `look`/`review_shots`.
6. **Re-measure**, then QA, then export (`blender-export-pipelines`).

## Budgets (guidance per asset, 2026)
| Platform | Hero char tris | Prop tris | Mats/asset | Max texture | Bones |
|---|---|---|---|---|---|
| Mobile | 5–15k | 0.3–3k | 1–2 | 1024 | ≤75 |
| Roblox | body ≤10,742 (head 4k, torso 1.75k, limb 1,248); accessory/clothing 4k | ≤20k per MeshPart | 1 (SurfaceAppearance) | 1024 (PBR), 4k max | R15 + optional |
| Web (three.js/Babylon) | 10–30k | 1–10k | 1–2 | 2048 | ≤100 |
| Standalone VR (Quest) | 10–40k | 1–10k | 1–3 | 2048 | ≤100 |
| Console / PC | 50–150k | 5–50k | 2–6 | 4096 | 150–300 |
| UE5 Nanite (static) | — | millions OK | few | 4096+ | n/a |
Whole-scene limits matter more than single assets: mobile ≈ 100–300k tris visible and < 100–200 draw calls; PC ≈ millions of tris and < 2–5k draw calls.

## Decimate modes
| Mode | Use | Notes |
|---|---|---|
| `COLLAPSE` (ratio) | organic, scans, LODs | `use_symmetry`, vertex group factor to protect faces/hands; triangulates |
| `UNSUBDIV` (iterations) | meshes made by subdividing quads | restores the quad grid cleanly |
| `DISSOLVE` (planar, angle) | hard-surface / CAD | delimit `{"SEAM","SHARP","MATERIAL","UV"}`; keeps the silhouette, makes n-gons → triangulate on export |
Protect UV seams and silhouette: decimate a copy, then compare. If UVs tear at LOD1, the ratio is too aggressive for that topology, so re-unwrap or use a manual LOD.

## The hidden cost: vertex splits
GPU vertex count = unique (position, normal, UV, color) combinations. Every UV seam and hard edge **duplicates** vertices, so engine vertex counts are often 1.5–3× Blender's. Minimize seams where they aren't needed, keep hard edges = seams (so the split happens once), and don't add vertex colors or extra UV sets you don't use.

## LOD rules
- Halve the tris per level. Switch at screen size ~0.5 / 0.25 / 0.125 (UE "Screen Size", Unity LOD Group %, Godot `lod_bias` auto).
- LODs keep the same materials (or fewer: merge them at LOD2+), same pivot, same bounds.
- Skeletal LODs: remove finger/face bones at LOD2+ (the engine bone-reduction tools handle this). Keep the skinning on the same skeleton.
- Far LOD / foliage: impostor/billboard. Unreal Nanite (static, opaque/masked) and Godot's auto mesh LOD can replace a hand-made chain.
- Roblox: no manual LODs. `RenderFidelity=Automatic` does it. Keep each MeshPart ≤ 20k tris and use a simple `CollisionFidelity` (Box/Hull) for non-walkable parts.

## Draw calls and batching
- **Merge** static meshes that share a material and are always seen together (join objects). **Don't merge** across large areas, because that defeats frustum/occlusion culling.
- **Instancing**: repeated objects as linked duplicates (Alt+D, shared mesh) or collection instances. They export as instances (glTF `EXT_mesh_gpu_instancing` with `export_gpu_instances`) or as one mesh + transforms in the engine.
- **Atlases/trim sheets**: put many props on one texture set. Trim sheets let walls, panels and pipes share one 2k material.
- **Texture memory** (upper bound, uncompressed RGBA8 + mips): 1k = 5.3 MB, 2k = 21 MB, 4k = 85 MB. Engines compress (BC7/ASTC ≈ 4–8×). Pack grayscale maps into ORM channels to cut it 3×.

## Collision
Keep collision separate and simple: boxes/convex hulls of ≤ 32–255 verts. UE `UCX_<Mesh>_##`, Godot `-colonly`/`-convcolonly` suffix, Unity MeshCollider on a simplified mesh, Roblox `CollisionFidelity`. Never use the render mesh as a physics mesh for anything that moves.

## Rig and animation cost
Limit to 4 influences per vertex (`vertex_group_limit_total(limit=4)` + normalize). Remove non-deforming bones from the export (`use_armature_deform_only`). Bake constraints and drivers to keys. Shape keys cost memory per vertex, so drop unused ones and keep only deltas (glTF sparse accessors handle this).

## Gotchas
- Decimate on meshes with unapplied modifiers: `make_lods.py` evaluates them first. Other paths need you to apply them.
- Join (`Ctrl+J`) merges materials and UV maps by **name**. Rename the UV maps identically first, or the UVs get lost.
- The `Weld` modifier is the non-destructive merge by distance. Use `mode="CONNECTED"` to avoid welding separate parts.
- Triangulate before measuring if the engine will. Quads already count as 2 tris in the stats.
